/**
 * Recreate KPI BOARD catalog on the NEW Stripe account and print IDs + Payment Links.
 *
 * Uses STRIPE_SECRET_KEY_NEW (live) by default. Pass --test to use STRIPE_SECRET_KEY__TEST_NEW.
 *
 *   node --env-file=.env.local scripts/migrate-stripe-account.mjs
 *   node --env-file=.env.local scripts/migrate-stripe-account.mjs --test
 */
import Stripe from "stripe";

const useTest = process.argv.includes("--test");
const secret = useTest
  ? process.env.STRIPE_SECRET_KEY__TEST_NEW
  : process.env.STRIPE_SECRET_KEY_NEW;

if (!secret) {
  console.error(
    useTest
      ? "Missing STRIPE_SECRET_KEY__TEST_NEW in .env.local"
      : "Missing STRIPE_SECRET_KEY_NEW in .env.local"
  );
  process.exit(1);
}

const stripe = new Stripe(secret, { apiVersion: "2024-06-20" });

function findByLookup(list, lookupKey) {
  return (list || []).find((p) => p.lookup_key === lookupKey);
}

async function ensureProduct({ name, description, metadata }) {
  const existing = await stripe.products.search({
    query: `name~"${name.replace(/"/g, "")}" AND active:"true"`,
    limit: 5,
  }).catch(async () => {
    const listed = await stripe.products.list({ active: true, limit: 100 });
    return {
      data: listed.data.filter((p) => p.name === name),
    };
  });

  const match = existing.data && existing.data.find((p) => p.name === name);
  if (match) {
    return stripe.products.update(match.id, { description, metadata, active: true });
  }
  return stripe.products.create({ name, description, metadata });
}

async function ensureRecurringPrice({ productId, unitAmount, lookupKey, nickname, trialDays }) {
  const prices = await stripe.prices.list({
    product: productId,
    active: true,
    type: "recurring",
    limit: 100,
  });
  const byLookup = findByLookup(prices.data, lookupKey);
  if (byLookup && byLookup.unit_amount === unitAmount) return byLookup;

  const same = prices.data.find(
    (p) =>
      p.unit_amount === unitAmount &&
      p.currency === "usd" &&
      p.recurring &&
      p.recurring.interval === "month" &&
      p.recurring.interval_count === 1
  );
  if (same) return same;

  return stripe.prices.create({
    product: productId,
    currency: "usd",
    unit_amount: unitAmount,
    recurring: { interval: "month" },
    nickname,
    lookup_key: lookupKey,
    transfer_lookup_key: true,
    metadata: trialDays ? { trial_period_days: String(trialDays) } : {},
  });
}

async function ensureOneTimePrice({ productId, unitAmount, lookupKey, nickname }) {
  const prices = await stripe.prices.list({
    product: productId,
    active: true,
    type: "one_time",
    limit: 100,
  });
  const byLookup = findByLookup(prices.data, lookupKey);
  if (byLookup && byLookup.unit_amount === unitAmount) return byLookup;
  const same = prices.data.find(
    (p) => p.unit_amount === unitAmount && p.currency === "usd"
  );
  if (same) return same;
  return stripe.prices.create({
    product: productId,
    currency: "usd",
    unit_amount: unitAmount,
    nickname,
    lookup_key: lookupKey,
    transfer_lookup_key: true,
  });
}

async function ensurePaymentLink({ priceId, mode, trialDays, afterCompletionUrl }) {
  const links = await stripe.paymentLinks.list({ active: true, limit: 100 });
  const match = links.data.find((link) => {
    const line = link.line_items && link.line_items.data && link.line_items.data[0];
    return line && line.price && line.price.id === priceId;
  });
  if (match) return match;

  const params = {
    line_items: [{ price: priceId, quantity: 1 }],
    after_completion: {
      type: "redirect",
      redirect: { url: afterCompletionUrl },
    },
    allow_promotion_codes: false,
  };

  if (mode === "subscription" && trialDays) {
    params.subscription_data = { trial_period_days: trialDays };
  }

  return stripe.paymentLinks.create(params);
}

async function main() {
  const account = await stripe.accounts.retrieve();
  console.log("Stripe account:", account.id, account.email || "", useTest ? "(TEST)" : "(LIVE)");

  const team = await ensureProduct({
    name: "KPI BOARD BI Team Subscription",
    description:
      "Dedicated BI team subscription. Unlimited dashboards, one active request, pause or cancel anytime. Data stays in the customer's Microsoft accounts.",
    metadata: { plan: "club", billingCycle: "monthly", site: "kpiboard.io" },
  });

  const oneOff = await ensureProduct({
    name: "KPI BOARD One-off task",
    description:
      "One scoped report or dashboard on the customer's Microsoft Fabric tenant. One-time payment, no subscription.",
    metadata: { plan: "oneoff", site: "kpiboard.io" },
  });

  const teamPrice = await ensureRecurringPrice({
    productId: team.id,
    unitAmount: 199000,
    lookupKey: "club-monthly-1990",
    nickname: "BI Team $1,990/mo",
    trialDays: 14,
  });

  const oneOffPrice = await ensureOneTimePrice({
    productId: oneOff.id,
    unitAmount: 25900,
    lookupKey: "oneoff-259",
    nickname: "One-off task $259",
  });

  const successUrl = "https://kpiboard.io/payment-success?session_id={CHECKOUT_SESSION_ID}";
  const thankYouUrl = "https://kpiboard.io/thankyou";

  const teamLink = await ensurePaymentLink({
    priceId: teamPrice.id,
    mode: "subscription",
    trialDays: 14,
    afterCompletionUrl: successUrl,
  });

  const oneOffLink = await ensurePaymentLink({
    priceId: oneOffPrice.id,
    mode: "payment",
    afterCompletionUrl: thankYouUrl,
  });

  console.log(
    JSON.stringify(
      {
        mode: useTest ? "test" : "live",
        teamProductId: team.id,
        teamPriceId: teamPrice.id,
        teamPaymentLink: teamLink.url,
        oneOffProductId: oneOff.id,
        oneOffPriceId: oneOffPrice.id,
        oneOffPaymentLink: oneOffLink.url,
      },
      null,
      2
    )
  );
}

main().catch((err) => {
  console.error("Migration failed:", err && err.message ? err.message : err);
  if (err && err.type) console.error("type:", err.type, "code:", err.code);
  process.exit(1);
});
