# Portal webhooks

Two Vercel functions that turn a payment or a lead into something in ClickUp.
No Make, no Zapier: they run on the same deployment as the site.

| Route | Fired by | What it does |
|---|---|---|
| `/api/hooks/stripe` | Stripe | Clones the client folder, writes the Account task, invites the guest, keeps **Plan** in step with the subscription |
| `/api/hooks/meta-lead` | Meta lead ads | Writes the lead into Pipeline → Leads with its answers, source and a first-pass **Fit** |

## Before they can work

Four things have to exist, and none of them can be created through the API.

**1. The folder template.** In ClickUp, right-click `🏢 [Template] Client` →
Template → Save as Template. Open the template and copy the id from its URL.
Without it the Stripe hook raises a task instead of building a portal.

**2. Environment variables** in Vercel → Settings → Environment Variables:

| Name | Where it comes from |
|---|---|
| `STRIPE_SECRET_KEY` | Stripe → Developers → API keys (the new account) |
| `STRIPE_WEBHOOK_SECRET` | shown once when the endpoint is created |
| `CLICKUP_API_TOKEN` | ClickUp → Settings → Apps → API token |
| `CLICKUP_CLIENT_FOLDER_TEMPLATE_ID` | step 1 |
| `OWNER_USER_ID` | optional; ClickUp numeric user id, so fallback tasks get an assignee |
| `META_VERIFY_TOKEN` | any string you also type into the Meta app |
| `META_APP_SECRET` | Meta app → Settings → Basic |
| `META_PAGE_ACCESS_TOKEN` | a long-lived page token for the page that owns the form |

Claude never sees these. Add them yourself.

**3. The Stripe endpoint.** `https://kpiboard.io/api/hooks/stripe`, subscribed to
`checkout.session.completed`, `customer.subscription.updated`,
`customer.subscription.deleted`, `invoice.payment_failed`.

**4. The Meta webhook.** Callback `https://kpiboard.io/api/hooks/meta-lead`,
verify token as above, then subscribe the page to the `leadgen` field.

## Two things that are not automatic, on purpose

**Guest invites need the Enterprise plan.** ClickUp documents both
`Invite Guest To Workspace` and `Add Guest To Folder` as Enterprise-only. The
hook tries anyway and, when it is refused, leaves a comment on the Account task
and raises a task telling you to invite from the folder's Share menu. On a
lower plan that is the normal path, not a failure.

**Power BI access is never granted by code.** Entra B2B guest invites and
workspace roles stay a human step: the blast radius of an automated mistake
there is somebody else's tenant.

## Why they always answer 200

By the time either hook runs, the money has moved or the lead has been
captured. A non-2xx makes the sender replay the event, and a replay that gets
further than the first attempt creates a second client. So every failure below
the signature check is written down as a ClickUp task and acknowledged.

Signature failures are the exception and are rejected outright.

## Repeat deliveries

Both senders retry. The Stripe hook looks the client up by **Stripe customer
ID** before creating anything; the Meta hook scans Leads for the `leadgen_id`
it keeps inside *Campaign / ad set*. Neither depends on the delivery arriving
exactly once.
