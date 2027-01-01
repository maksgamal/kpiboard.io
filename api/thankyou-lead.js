// The Lead the thank-you page reports.
//
// /thankyou.html is where every form on the site ends, and it has always
// fired a Lead from the browser alone. An ad blocker, or Safari dropping the
// request, and the conversion is simply gone.
//
// Arriving from the homepage request form, the page is handed the event id
// that form already reported under, from the browser and from the server, and
// it reuses that id rather than calling here: one conversion, not two. Any
// other way in -- the /bi-team form, an old link -- has not been reported
// anywhere yet, and that is what this endpoint is for.
//
// There is no name or address to send: the page does not know who arrived.
// What it can send is the browser's own identifiers, which is what Meta
// matches a visitor on anyway.

const {
  applyCors,
  hasDisallowedOrigin,
  isRateLimited,
} = require("./_request-security");

const { sendEvent } = require("./_meta");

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
  if (isRateLimited(req, "thankyou-lead", 20)) {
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

  // The browser's own id, whatever shape it came out as: crypto.randomUUID
  // where there is one, a timestamp and a random tail where there is not.
  var eventId = String(body.eventId || "");
  if (!/^[A-Za-z0-9._:-]{8,100}$/.test(eventId)) {
    return res.status(400).json({ message: "An event id is required." });
  }

  var result = await sendEvent(req, {
    name: "Lead",
    eventId: eventId,
    pageUrl: body.pageUrl,
    customData: { content_name: "Thank you page" },
  });

  return res.status(200).json({ metaSent: result.sent });
};
