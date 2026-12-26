// Meta lead ads -> ClickUp Pipeline.
//
// Set this as the callback URL on the Meta app's leadgen webhook and subscribe
// the page to the leadgen field. Meta verifies the endpoint with a GET before
// it will send anything.
//
// Env: META_VERIFY_TOKEN (any string you also type into the Meta app),
//      META_PAGE_ACCESS_TOKEN, CLICKUP_API_TOKEN.
//
// The webhook payload carries only an id. The answers have to be fetched from
// the Graph API, which is why a page token is needed and why a lead that fails
// to fetch still gets written down with its id rather than dropped.

const crypto = require('crypto');
const cfg = require('../_lib/config');
const cu = require('../_lib/clickup');

module.exports.config = { api: { bodyParser: false } };

const GRAPH = 'https://graph.facebook.com/v21.0';

function readRawBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on('data', (c) => chunks.push(Buffer.isBuffer(c) ? c : Buffer.from(c)));
    req.on('end', () => resolve(Buffer.concat(chunks)));
    req.on('error', reject);
  });
}

/** Meta signs the body with the app secret. Reject anything that fails. */
function signatureIsValid(raw, header) {
  const appSecret = process.env.META_APP_SECRET;
  if (!appSecret) return true; // nothing to check against
  if (!header) return false;
  const expected = 'sha256=' + crypto.createHmac('sha256', appSecret).update(raw).digest('hex');
  const a = Buffer.from(expected);
  const b = Buffer.from(header);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

async function fetchLead(leadgenId) {
  const token = process.env.META_PAGE_ACCESS_TOKEN;
  if (!token) throw new Error('META_PAGE_ACCESS_TOKEN is not set');
  const res = await fetch(
    `${GRAPH}/${leadgenId}?fields=created_time,field_data,campaign_name,adset_name,ad_name&access_token=${encodeURIComponent(token)}`
  );
  const body = await res.json();
  if (!res.ok) throw new Error(`Graph API ${res.status}: ${JSON.stringify(body)}`);
  return body;
}

/** field_data is a list of {name, values}; flatten it into something readable. */
function flatten(fieldData) {
  const out = {};
  for (const f of fieldData || []) {
    out[f.name] = (f.values || []).join(', ');
  }
  return out;
}

function pick(answers, candidates) {
  for (const key of Object.keys(answers)) {
    if (candidates.some((c) => key.toLowerCase().includes(c))) return answers[key];
  }
  return '';
}

/**
 * A first guess at whether the lead is worth a call. Deliberately crude: it
 * only separates the obviously worthless from everything else, and a person
 * still decides. A catch-all address or a one-character answer is the pattern
 * the junk entries have shared so far.
 */
function guessFit(answers, email, phone) {
  // Fit is about the business, not about how easy they are to reach: a good
  // lead with a missing email is still a good lead, just a harder one to work.
  if (!email && !phone) return cfg.LEAD_FIT.junk;

  const local = (email || '').split('@')[0].toLowerCase();
  const isRole = ['info', 'admin', 'office', 'contact', 'hello', 'sales'].includes(local);

  // Measure only what the person typed. The contact fields are prefilled by
  // Meta, so counting them would make every form look substantial.
  const typed = Object.entries(answers)
    .filter(([k]) => !/email|phone|number/i.test(k))
    .map(([, v]) => v)
    .join(' ')
    .trim();
  const thin = typed.length < 12;

  if (isRole && thin) return cfg.LEAD_FIT.junk;
  return cfg.LEAD_FIT.unknown;
}

/**
 * Has this lead already been written down?
 *
 * The leadgen id is kept inside the "Campaign / ad set" text rather than as
 * the whole value, so an equality filter would never match it. The Leads list
 * is small, so reading it and looking is both simpler and more reliable than
 * depending on which operators the custom-field filter supports.
 */
async function alreadyRecorded(leadgenId) {
  const data = await cu.get(`/list/${cfg.LIST.leads}/task?include_closed=true&subtasks=true`);
  return (data.tasks || []).some((t) =>
    (t.custom_fields || []).some(
      (f) => f.id === cfg.LEAD_FIELD.campaign && String(f.value || '').includes(leadgenId)
    )
  );
}

module.exports = async (req, res) => {
  // Meta's one-time endpoint verification.
  if (req.method === 'GET') {
    const q = req.query || {};
    if (q['hub.mode'] === 'subscribe' && q['hub.verify_token'] === process.env.META_VERIFY_TOKEN) {
      return res.status(200).send(q['hub.challenge']);
    }
    return res.status(403).json({ error: 'Verification failed' });
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  let payload;
  try {
    const raw = await readRawBody(req);
    if (!signatureIsValid(raw, req.headers['x-hub-signature-256'])) {
      return res.status(401).json({ error: 'Bad signature' });
    }
    payload = JSON.parse(raw.toString('utf8'));
  } catch (err) {
    return res.status(400).json({ error: `Unreadable payload: ${err.message}` });
  }

  const changes = [];
  for (const entry of payload.entry || []) {
    for (const change of entry.changes || []) {
      if (change.field === 'leadgen' && change.value && change.value.leadgen_id) {
        changes.push(change.value);
      }
    }
  }

  for (const value of changes) {
    try {
      // Meta retries; a lead already in the list must not be written twice.
      if (await alreadyRecorded(value.leadgen_id)) continue;

      let lead = null;
      try {
        lead = await fetchLead(value.leadgen_id);
      } catch (err) {
        await cu.createTask(cfg.LIST.leads, {
          name: `Meta lead ${value.leadgen_id} - could not be read`,
          description:
            `Meta announced this lead but the Graph API refused it: ${err.message}\n\n` +
            'Open it in Meta Ads Manager under the form\u2019s leads and copy the answers in by hand.',
          priority: 1,
        });
        continue;
      }

      const answers = flatten(lead.field_data);
      const email = pick(answers, ['email']);
      const phone = pick(answers, ['phone', 'number']);
      const name = pick(answers, ['full_name', 'name']) || email || value.leadgen_id;
      const stack = pick(answers, ['data source', 'crm', 'erp', 'stack']);

      const task = await cu.createTask(cfg.LIST.leads, {
        name,
        description:
          Object.entries(answers).map(([k, v]) => `**${k}**: ${v}`).join('\n') +
          `\n\nForm answered ${lead.created_time}.`,
        status: 'New',
      });

      await cu.setField(task.id, cfg.LEAD_FIELD.source, cfg.LEAD_SOURCE.metaLeadForm);
      await cu.setField(task.id, cfg.LEAD_FIELD.fit, guessFit(answers, email, phone));
      if (email) await cu.setField(task.id, cfg.LEAD_FIELD.email, email);
      if (phone) await cu.setField(task.id, cfg.LEAD_FIELD.phone, phone);
      if (stack) await cu.setField(task.id, cfg.LEAD_FIELD.stack, stack);

      // The leadgen id doubles as the de-duplication key, so it has to be stored.
      const campaign = [lead.campaign_name, lead.adset_name].filter(Boolean).join(' / ');
      await cu.setField(
        task.id,
        cfg.LEAD_FIELD.campaign,
        campaign ? `${campaign} [${value.leadgen_id}]` : `[${value.leadgen_id}]`
      );
    } catch (err) {
      console.error(`lead ${value.leadgen_id} failed:`, err);
      // Meta retries for 36 hours, but a retry storm helps nobody: acknowledge
      // and leave the error in the logs.
    }
  }

  return res.status(200).json({ received: changes.length });
};

// Exported so the pure helpers can be exercised without a live webhook.
module.exports._internals = { flatten, pick, guessFit };
