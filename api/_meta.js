// Sending an event to Meta's Conversions API.
//
// Every endpoint that reports a conversion needs the same four things: the
// personal fields normalized and hashed, the cookies and address that Meta
// matches on, an event id shared with the copy the browser sends, and the
// dataset to send to. They were being written out again in each file.

const crypto = require("crypto");

const DATASET_ID = process.env.META_DATASET_ID || "1455970695151297";
const API_VERSION = "v21.0";

/** Normalized and hashed, so Meta can match the person without ever receiving
 * the address itself. */
function hashed(value) {
  if (!value) return undefined;
  return crypto.createHash("sha256").update(String(value).trim().toLowerCase()).digest("hex");
}

function hashedPhone(value) {
  var digits = String(value || "").replace(/\D/g, "");
  if (!digits) return undefined;
  return crypto.createHash("sha256").update(digits).digest("hex");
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
 * Sends one event. `event` is { name, eventId, pageUrl, userData, customData };
 * userData is merged over the fields taken from the request itself.
 *
 * Returns { sent, reason } and never throws: a conversion that cannot be
 * reported must not take the page down with it.
 */
async function sendEvent(req, event) {
  var token = process.env.META_CAPI_TOKEN;
  if (!token) return { sent: false, reason: "META_CAPI_TOKEN is not set" };

  var userData = Object.assign(
    {
      client_ip_address: clientIp(req),
      client_user_agent: req.headers["user-agent"],
      fbp: cookie(req, "_fbp"),
      fbc: cookie(req, "_fbc"),
    },
    event.userData || {}
  );

  var payload = {
    data: [
      {
        event_name: event.name,
        event_time: Math.floor(Date.now() / 1000),
        event_id: event.eventId,
        event_source_url: event.pageUrl,
        action_source: "website",
        user_data: userData,
        custom_data: event.customData || {},
      },
    ],
  };

  // Events Manager has a Test events tab with its own code. Setting
  // META_TEST_EVENT_CODE puts arriving events there so they can be watched;
  // it is meant to be set for a check and then blanked again.
  var testCode = process.env.META_TEST_EVENT_CODE;
  if (testCode) payload.test_event_code = testCode;

  var url =
    "https://graph.facebook.com/" +
    API_VERSION +
    "/" +
    DATASET_ID +
    "/events?access_token=" +
    encodeURIComponent(token);

  try {
    var response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) return { sent: false, reason: "Meta replied " + response.status };
    return { sent: true };
  } catch (error) {
    return { sent: false, reason: "request failed" };
  }
}

module.exports = { hashed, hashedPhone, cookie, clientIp, sendEvent, DATASET_ID };
