// What was actually paid, for the conversion that is reported.
//
// The payment page used to tell Meta a Purchase of 1990 USD, a Subscribe of
// 1990 USD and a StartTrial of 0, hard-coded, on every single checkout; a rule
// in Events Manager added a second Purchase of a flat 259 USD on top. Nobody
// paid any of those numbers on purpose. Stripe is the only place that knows
// the real one, so the page asks here and this endpoint reads the session.
//
// Two things fall out of reading it rather than guessing:
//
//   * A checkout that starts a free trial has amount_total 0. Reporting that
//     as a Purchase of 0 is worse than useless for optimisation, so a trial is
//     reported as StartTrial carrying the amount the subscription will charge
//     when the trial ends.
//   * Subscribe is dropped. It was a third name for the same checkout, and
//     nothing is bidding on it.
//
// The event is sent from here through the Conversions API and the page sends
// the same one from the browser under a shared event_id, so Meta keeps one.

const crypto = require("crypto");

const {
  applyCors,
  hasDisallowedOrigin,
  isRateLimited,
} = require("./_request-security");

const META_DATASET_ID = process.env.META_DATASET_ID || "1455970695151297";
const META_API_VERSION = "v21.0";

function hashed(value) {
  if (!value) return undefined;
  return crypto.createHash("sha256").update(String(value).trim().toLowerCase()).digest("hex");
}

function cookie(req, name) {
  var header = req.headers.cookie || "";
  var match = header.match(new RegExp("(?:^|;\\s*)" + name + "=([^;]*)"));
  return match ? decodeURIComponent(match[1]) : undefined;
}

function clientIp(req) {
  var forwarded = req.headers["x-forwarded-for"];
  if (forwarded) return String(forwarded).split(",")[0].trim();
  return (req.socket && req.socket.remoteAddress) || undefined;
}

/**
 * Reads the checkout session and works out what to report.
 *
 * Returns { event, value, currency, email } or null when the session cannot
 * be read or has not been paid for, in which case nothing is reported at all.
 */
async function conversionFromStripe(sessionId) {
  var key = process.env.STRIPE_SECRET_KEY;
  if (!key) return null;

  var stripe = require("stripe")(key);
  var session = await stripe.checkout.sessions.retrieve(sessionId, {
    expand: ["line_items.data.price", "subscription"],
  });

  // "unpaid" covers a session that was abandoned, and a trial reads as "paid"
  // with nothing taken, which is the case the next branch is for.
  if (!session || session.status !== "complete") return null;

  var currency = String(session.currency || "usd").toUpperCase();
  var paid = typeof session.amount_total === "number" ? session.amount_total : 0;
  var email =
    (session.customer_details && session.customer_details.email) || undefined;

  if (paid > 0) {
    return { event: "Purchase", value: paid / 100, currency: currency, email: email };
  }

  // Nothing was taken today. If that is a trial, the subscription already
  // carries the price it will charge, and that is the number worth bidding on.
  var item =
    session.line_items && session.line_items.data && session.line_items.data[0];
  var unit = item && item.price && item.price.unit_amount;
  var quantity = (item && item.quantity) || 1;
  var trialing =
    session.subscription &&
    (session.subscription.status === "trialing" || session.subscription.trial_end);

  if (trialing && unit) {
    return {
      event: "StartTrial",
      value: (unit * quantity) / 100,
      currency: currency,
      email: email,
    };
  }

  return null;
}

async function sendToMeta(req, conversion, eventId, pageUrl) {
  var token = process.env.META_CAPI_TOKEN;
  if (!token) return { sent: false, reason: "META_CAPI_TOKEN is not set" };

  var payload = {
    data: [
      {
        event_name: conversion.event,
        event_time: Math.floor(Date.now() / 1000),
        event_id: eventId,
        event_source_url: pageUrl,
        action_source: "website",
        user_data: {
          em: [hashed(conversion.email)].filter(Boolean),
          client_ip_address: clientIp(req),
          client_user_agent: req.headers["user-agent"],
          fbp: cookie(req, "_fbp"),
          fbc: cookie(req, "_fbc"),
        },
        custom_data: {
          value: conversion.value,
          currency: conversion.currency,
        },
      },
    ],
  };

  var testCode = process.env.META_TEST_EVENT_CODE;
  if (testCode) payload.test_event_code = testCode;

  var url =
    "https://graph.facebook.com/" +
    META_API_VERSION +
    "/" +
    META_DATASET_ID +
    "/events?access_token=" +
    encodeURIComponent(token);

  var response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    return { sent: false, reason: "Meta replied " + response.status };
  }
  return { sent: true };
}

module.exports = async (req, res) => {
  const origin = applyCors(req, res, ["POST", "OPTIONS"]);

  if (req.method === "OPTIONS") {
    if (!origin || hasDisallowedOrigin(req)) return res.status(403).end();
    return res.status(204).end();
  }
  if (req.method !== "POST") {
    return res.status(405).json({ message: "Method not allowed." });
  }
  if (hasDisallowedOrigin(req)) {
    return res.status(403).json({ message: "This request origin is not allowed." });
  }
  if (isRateLimited(req, "purchase", 20)) {
    return res.status(429).json({ message: "Too many requests." });
  }

  var body =
    typeof req.body === "string"
      ? (() => {
          try {
            return JSON.parse(req.body);
          } catch (_) {
            return {};
          }
        })()
      : req.body || {};

  var sessionId = String(body.sessionId || "");
  if (!/^cs_[A-Za-z0-9_]+$/.test(sessionId)) {
    return res.status(400).json({ message: "A checkout session id is required." });
  }

  var conversion;
  try {
    conversion = await conversionFromStripe(sessionId);
  } catch (error) {
    console.error("purchase: could not read the checkout session", {
      type: (error && error.type) || "unknown",
      code: (error && error.code) || "unknown",
    });
    return res.status(502).json({ message: "Could not read the payment." });
  }

  // Nothing to report is a normal answer, not a failure: a reload of the page,
  // or a session that was never completed, both land here.
  if (!conversion) return res.status(200).json({ report: null });

  var eventId = crypto.randomUUID();
  var meta = { sent: false, reason: "not attempted" };
  try {
    meta = await sendToMeta(req, conversion, eventId, body.pageUrl);
  } catch (error) {
    meta = { sent: false, reason: "request failed" };
  }

  return res.status(200).json({
    report: {
      event: conversion.event,
      value: conversion.value,
      currency: conversion.currency,
      eventId: eventId,
    },
    metaSent: meta.sent,
  });
};
