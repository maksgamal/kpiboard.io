// The homepage request form.
//
// Separate from api/lead.js on purpose: that one belongs to the /bi-team/
// landing page and signs people up to a Brevo double opt-in list. This one
// takes the short "tell us what you need" form on the homepage and puts the
// person straight into the Leads list in ClickUp, where the pipeline already
// lives.
//
// The ids below are the live ones in the Pipeline > Inbound > Leads list. They
// are not secret, and keeping them here rather than in a shared config module
// keeps this endpoint readable on its own.

const {
  applyCors,
  hasDisallowedOrigin,
  isRateLimited,
} = require("./_request-security");

const CLICKUP_BASE = "https://api.clickup.com/api/v2";
const LEADS_LIST_ID = "1500550000117106";

const FIELD = {
  source: "b03c6324-0bf8-4bc0-8e9c-f3b6b62c9f9a",
  email: "6132f384-484b-443f-b16c-cbe87bea154b",
  phone: "2460d709-f019-4c7e-8627-aee7d405a44c",
};

// The "site contact form" option on the Source dropdown.
const SOURCE_SITE_FORM = "8e6117e0-8369-430e-afc3-029dcf483bc4";

const CONTACT_EMAIL = "hello@kpiboard.io";

function parseBody(req) {
  if (typeof req.body === "string") {
    try {
      return JSON.parse(req.body);
    } catch (_) {
      return {};
    }
  }
  return req.body && typeof req.body === "object" ? req.body : {};
}

function cleanText(value, maxLength) {
  return typeof value === "string"
    ? value.replace(/\s+/g, " ").trim().slice(0, maxLength)
    : "";
}

function isEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value) && value.length <= 254;
}

async function clickup(method, path, body) {
  const token = process.env.CLICKUP_API_TOKEN;
  const res = await fetch(`${CLICKUP_BASE}${path}`, {
    method,
    headers: { Authorization: token, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await res.text();
  if (!res.ok) {
    const error = new Error(`ClickUp ${res.status} on ${path}: ${text.slice(0, 300)}`);
    error.status = res.status;
    throw error;
  }
  return text ? JSON.parse(text) : null;
}

module.exports = async function requestHandler(req, res) {
  applyCors(req, res, ["POST", "OPTIONS"]);

  if (req.method === "OPTIONS") {
    return hasDisallowedOrigin(req) ? res.status(403).end() : res.status(204).end();
  }
  if (req.method !== "POST") {
    return res.status(405).json({ message: "Method not allowed." });
  }
  if (hasDisallowedOrigin(req)) {
    return res.status(403).json({ message: "This request origin is not allowed." });
  }
  if (isRateLimited(req, "request-form", 8)) {
    return res.status(429).json({ message: "Too many attempts. Try again in 15 minutes." });
  }

  const body = parseBody(req);
  const name = cleanText(body.name, 120);
  const email = cleanText(body.email, 254).toLowerCase();
  const phone = cleanText(body.phone, 60);
  const message = cleanText(body.message, 1500);
  const where = cleanText(body.source, 40) || "homepage";
  const locale = cleanText(body.locale, 8) || "en";

  // A field no person can see. Filled in means a bot: answer as though it
  // worked, and store nothing.
  if (cleanText(body.company, 200)) {
    return res.status(202).json({ ok: true });
  }

  if (!name || !isEmail(email)) {
    return res.status(400).json({
      message: "Enter your name and a valid email address.",
    });
  }

  if (!process.env.CLICKUP_API_TOKEN) {
    console.error("Request form: CLICKUP_API_TOKEN is not set, so the lead was not recorded.", {
      email,
      where,
    });
    return res.status(503).json({
      message: `We could not record your request. Please email us at ${CONTACT_EMAIL}.`,
    });
  }

  const description = [
    message && `What they need:\n${message}`,
    `Where: ${where} (${locale})`,
    phone && `Phone: ${phone}`,
  ]
    .filter(Boolean)
    .join("\n\n");

  try {
    const task = await clickup("POST", `/list/${LEADS_LIST_ID}/task`, {
      name: `${name}, site form`,
      description,
      status: "new",
    });

    // Custom fields are set one call at a time by the API. A failure here
    // leaves the task in place with the details still in its description,
    // which is why these are not allowed to fail the request.
    const fields = [
      [FIELD.source, SOURCE_SITE_FORM],
      [FIELD.email, email],
      phone ? [FIELD.phone, phone] : null,
    ].filter(Boolean);

    for (const [fieldId, value] of fields) {
      try {
        await clickup("POST", `/task/${task.id}/field/${fieldId}`, { value });
      } catch (error) {
        console.error("Request form: could not set a field on the new lead.", {
          taskId: task.id,
          fieldId,
          message: error.message,
        });
      }
    }

    return res.status(201).json({ ok: true });
  } catch (error) {
    console.error("Request form: ClickUp refused the lead.", {
      email,
      where,
      message: error instanceof Error ? error.message : "Unknown error",
    });
    return res.status(502).json({
      message: `We could not record your request. Please email us at ${CONTACT_EMAIL}.`,
    });
  }
};
