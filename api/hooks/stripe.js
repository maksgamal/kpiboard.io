// Stripe -> ClickUp. Turns a payment into a working client portal.
//
// Point a Stripe webhook endpoint at https://kpiboard.io/api/hooks/stripe and
// subscribe it to:
//   checkout.session.completed
//   customer.subscription.updated
//   customer.subscription.deleted
//   invoice.payment_failed
//
// Env: STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, CLICKUP_API_TOKEN,
//      CLICKUP_CLIENT_FOLDER_TEMPLATE_ID, and optionally OWNER_USER_ID.
//
// Two rules shape this file. First, the money has already moved by the time we
// run, so no ClickUp failure may turn into a non-2xx: Stripe would retry the
// whole thing and we would duplicate the client. Anything that breaks is
// written down as a task for a human instead. Second, every write is keyed on
// the Stripe customer id, so a replayed event finds what the first delivery
// created rather than making a second copy.

const cfg = require('../_lib/config');
const cu = require('../_lib/clickup');

module.exports.config = { api: { bodyParser: false } };

function getStripe() {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return null;
  return require('stripe')(key);
}

function readRawBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    req.on('data', (c) => chunks.push(Buffer.isBuffer(c) ? c : Buffer.from(c)));
    req.on('end', () => resolve(Buffer.concat(chunks)));
    req.on('error', reject);
  });
}

/** Everything a human needs to finish the job by hand, in one task. */
async function raiseForHuman(title, body) {
  try {
    const task = await cu.createTask(cfg.LIST.leads, {
      name: title,
      description: body,
      priority: 1,
    });
    if (process.env.OWNER_USER_ID) {
      await cu.put(`/task/${task.id}`, { assignees: { add: [Number(process.env.OWNER_USER_ID)] } });
    }
    return task;
  } catch (err) {
    console.error('could not even raise the fallback task:', err.message);
    return null;
  }
}

async function findAccountTask(stripeCustomerId) {
  return cu.findTaskByField(cfg.SPACE.portal, cfg.FIELD.stripeCustomerId, stripeCustomerId);
}

async function setPlan(stripeCustomerId, planOptionId, note) {
  const task = await findAccountTask(stripeCustomerId);
  if (!task) {
    console.warn(`no account task for ${stripeCustomerId}; nothing to update`);
    return null;
  }
  await cu.setField(task.id, cfg.FIELD.plan, planOptionId);
  if (note) await cu.comment(task.id, note);
  return task;
}

/** A payment arrived. Build the folder, the account task and the invite. */
async function onCheckoutCompleted(stripe, session) {
  const customerId = session.customer;
  if (!customerId) {
    await raiseForHuman(
      'Payment with no Stripe customer',
      `Checkout session ${session.id} completed without a customer id, so no portal was built. ` +
      'Open it in Stripe and set the client up by hand.'
    );
    return;
  }

  const existing = await findAccountTask(customerId);
  if (existing) {
    await cu.comment(existing.id, `Stripe sent checkout.session.completed again (${session.id}). No second portal was created.`);
    return;
  }

  const customer = await stripe.customers.retrieve(customerId);
  const email =
    (session.customer_details && session.customer_details.email) ||
    customer.email ||
    '';
  const company =
    (customer.name && customer.name.trim()) ||
    (email ? email.split('@')[1].split('.')[0] : '') ||
    'New client';

  const isSubscription = session.mode === 'subscription';
  let planOption = isSubscription ? cfg.PLAN.subscription : cfg.PLAN.oneOff;
  if (isSubscription && session.subscription) {
    const sub = await stripe.subscriptions.retrieve(session.subscription);
    if (sub.status === 'trialing') planOption = cfg.PLAN.trial;
  }

  if (!cfg.CLIENT_FOLDER_TEMPLATE_ID) {
    await raiseForHuman(
      `Set up the portal for ${company}`,
      `${company} paid (${customerId}, ${email}) but CLICKUP_CLIENT_FOLDER_TEMPLATE_ID is not set, ` +
      'so the folder could not be cloned. Save "[Template] Client" as a folder template, put its id ' +
      'in the Vercel env var, then build this one by hand.'
    );
    return;
  }

  let folder;
  try {
    folder = await cu.createFolderFromTemplate(cfg.SPACE.portal, cfg.CLIENT_FOLDER_TEMPLATE_ID, company);
  } catch (err) {
    await raiseForHuman(
      `Could not clone the portal folder for ${company}`,
      `${company} paid (${customerId}, ${email}). ClickUp said: ${err.message}`
    );
    return;
  }

  const folderId = folder.id || (folder.folder && folder.folder.id);
  const lists = await cu.listsInFolder(folderId);
  const onboarding = lists.find((l) => /onboarding/i.test(l.name)) || lists[0];

  const account = await cu.createTask(onboarding.id, {
    name: `Account - ${company}`,
    description:
      'Everything the automation needs about this client lives on this task. ' +
      'The Stripe fields are written by the webhook; do not edit them by hand.',
    priority: 2,
  });

  await cu.setField(account.id, cfg.FIELD.stripeCustomerId, customerId);
  await cu.setField(account.id, cfg.FIELD.plan, planOption);
  await cu.setField(account.id, cfg.FIELD.accessStatus, cfg.ACCESS.notStarted);
  if (email) {
    await cu.setField(account.id, cfg.FIELD.billingEmail, email);
    await cu.setField(account.id, cfg.FIELD.portalContact, email);
  }

  if (email) {
    try {
      await cu.inviteGuestToFolder(email, folderId, 'read');
      await cu.setField(account.id, cfg.FIELD.accessStatus, cfg.ACCESS.inviteSent);
      await cu.comment(account.id, `Guest invite sent to ${email} with read access to this folder.`);
    } catch (err) {
      // ClickUp restricts the guest endpoints to the Enterprise plan, so this
      // is the expected path on anything below it - not an error worth failing on.
      await cu.comment(
        account.id,
        `Could not invite ${email} through the API (${err.message}). ` +
        'Invite them from the folder\u2019s Share menu and set Access status to Invite sent.'
      );
      await raiseForHuman(
        `Invite ${email} to the ${company} portal`,
        'The API could not add the guest - ClickUp allows that only on the Enterprise plan. ' +
        `Open the ${company} folder, use Share, invite ${email} with view access, ` +
        'then set Access status on the Account task to Invite sent.'
      );
    }
  }

  // Close the loop on the pipeline: a lead that just paid is won.
  try {
    const lead = email
      ? await cu.findTaskByField(cfg.SPACE.pipeline, cfg.LEAD_FIELD.email, email)
      : null;
    if (lead) {
      await cu.put(`/task/${lead.id}`, { status: 'Won' });
      await cu.comment(lead.id, `Paid on ${new Date().toISOString().slice(0, 10)}. Portal: ${company}.`);
    }
  } catch (err) {
    console.warn('could not mark the lead won:', err.message);
  }
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const stripe = getStripe();
  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  if (!stripe || !secret) {
    console.error('Stripe keys are missing; refusing the delivery so Stripe retries later');
    return res.status(500).json({ error: 'Stripe is not configured' });
  }

  let event;
  try {
    const raw = await readRawBody(req);
    event = stripe.webhooks.constructEvent(raw, req.headers['stripe-signature'], secret);
  } catch (err) {
    // A bad signature is the one case worth rejecting outright.
    console.error('signature check failed:', err.message);
    return res.status(400).json({ error: `Webhook signature verification failed: ${err.message}` });
  }

  try {
    switch (event.type) {
      case 'checkout.session.completed':
        await onCheckoutCompleted(stripe, event.data.object);
        break;

      case 'customer.subscription.updated': {
        const sub = event.data.object;
        const map = {
          trialing: cfg.PLAN.trial,
          active: cfg.PLAN.subscription,
          past_due: cfg.PLAN.pastDue,
          unpaid: cfg.PLAN.pastDue,
          canceled: cfg.PLAN.cancelled,
        };
        const option = map[sub.status];
        if (option) await setPlan(sub.customer, option, `Subscription is now ${sub.status}.`);
        break;
      }

      case 'customer.subscription.deleted': {
        const sub = event.data.object;
        const task = await setPlan(sub.customer, cfg.PLAN.cancelled, 'Subscription cancelled.');
        if (task) {
          await raiseForHuman(
            'Decide what happens to a cancelled client\u2019s access',
            `A subscription was cancelled (${sub.customer}). Their portal and Power BI access are ` +
            'still live on purpose - decide how long to keep them, then set Access status to Revoked.'
          );
        }
        break;
      }

      case 'invoice.payment_failed': {
        const invoice = event.data.object;
        await setPlan(
          invoice.customer,
          cfg.PLAN.pastDue,
          'A payment failed. Stripe will retry; nothing has been switched off.'
        );
        break;
      }

      default:
        // Everything else is acknowledged and ignored.
        break;
    }
  } catch (err) {
    // The payment is already taken. Swallow the failure, write it down, and
    // return 200 so Stripe does not replay the event into a duplicate client.
    console.error(`handling ${event.type} failed:`, err);
    await raiseForHuman(
      `Stripe webhook failed on ${event.type}`,
      `Event ${event.id} could not be processed: ${err.message}\n\n` +
      'The payment went through. Set this client up by hand and check the Vercel logs.'
    );
  }

  return res.status(200).json({ received: true });
};
