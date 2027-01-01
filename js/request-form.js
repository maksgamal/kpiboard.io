/*
 * The request form on the homepage.
 *
 * The export already carries everything this needs. Five copies of the form
 * sit in the page inside `.pop_up`, which the stylesheet styles as a finished
 * modal: fixed, dark backdrop, centred card, a cross and a click-away layer.
 * What is missing is the part Webflow kept on its own servers, so nothing
 * opens them and nothing is listening when one is submitted. The markup has
 * been dead weight in a 645 KB page.
 *
 * So this file does three small things:
 *   1. the "Book a call" links, which scrolled down to the calendar, open the
 *      form instead;
 *   2. the form opens and closes like a dialog, with Escape and a click away;
 *   3. a submission goes to /api/request, which puts it into ClickUp, rather
 *      than to Webflow's form endpoint, where submissions from an exported
 *      site land in a panel nobody opens.
 *
 * Webflow's own submit handler is stopped rather than left to race ours: with
 * both running, the page would redirect to /thankyou.html mid-request and the
 * person would be told it worked whether or not it had.
 */
(function () {
  "use strict";

  var BOOKING_HREFS = ["#calc.com", "#book"];

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  ready(function () {
    var copies = document.querySelectorAll(".pop_up");
    var dialog = copies[0];
    if (!dialog) return;

    var form = dialog.querySelector("form");
    if (!form) return;

    // The page carries five copies of the same form. One is enough, and the
    // rest are not merely spare: they repeat the ids name-2, Email-2 and
    // Phone-2, so every label on the page points at the first copy and
    // getElementById can only ever reach one of them. Take them out.
    Array.prototype.slice.call(copies, 1).forEach(function (copy) {
      copy.parentNode.removeChild(copy);
    });

    // `position: fixed` is measured against the nearest transformed ancestor,
    // and this sits inside animated hero markup. At the end of <body> it can
    // only ever be measured against the viewport.
    document.body.appendChild(dialog);

    dialog.setAttribute("role", "dialog");
    dialog.setAttribute("aria-modal", "true");
    dialog.setAttribute("aria-hidden", "true");

    var card = dialog.querySelector(".form_blok") || dialog;
    var done = card.querySelector(".w-form-done");
    var fail = card.querySelector(".w-form-fail");
    var submit = form.querySelector('[type="submit"]');
    var submitLabel = submit ? submit.value : "Submit";
    var lastFocused = null;

    // A field no person can see or tab into. Filled in means a bot.
    var honeypot = document.createElement("input");
    honeypot.type = "text";
    honeypot.name = "company";
    honeypot.tabIndex = -1;
    honeypot.autocomplete = "off";
    honeypot.setAttribute("aria-hidden", "true");
    honeypot.style.cssText =
      "position:absolute;left:-9999px;width:1px;height:1px;opacity:0";
    form.appendChild(honeypot);

    function show(el, on) {
      if (el) el.style.display = on ? "block" : "none";
    }

    function open(event) {
      if (event) event.preventDefault();
      lastFocused = document.activeElement;
      // Webflow's interactions engine may have left an opacity behind.
      dialog.style.opacity = "1";
      dialog.style.display = "flex";
      dialog.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      var first = form.querySelector("input:not([type=submit]):not([tabindex])");
      if (first) first.focus();
    }

    function close() {
      dialog.style.display = "none";
      dialog.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      if (lastFocused && lastFocused.focus) lastFocused.focus();
    }

    BOOKING_HREFS.forEach(function (href) {
      var links = document.querySelectorAll('a[href="' + href + '"]');
      Array.prototype.forEach.call(links, function (link) {
        link.addEventListener("click", open);
      });
    });

    var cross = dialog.querySelector(".cross_icon");
    var backdrop = dialog.querySelector(".closing_div");
    if (cross) cross.addEventListener("click", close);
    if (backdrop) backdrop.addEventListener("click", close);
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && dialog.style.display === "flex") close();
    });

    function value(selector) {
      var field = form.querySelector(selector);
      return field ? field.value.trim() : "";
    }

    // Capture phase, so this runs before Webflow's jQuery handler and can stop
    // it: otherwise the page leaves for /thankyou.html before we know anything.
    form.addEventListener(
      "submit",
      function (event) {
        event.preventDefault();
        event.stopImmediatePropagation();

        show(done, false);
        show(fail, false);
        if (submit) {
          submit.disabled = true;
          submit.value = submit.getAttribute("data-wait") || "Please wait...";
        }

        // Webflow's own failure text is "Oops! Something went wrong", which
        // tells the person nothing they can act on. The endpoint always sends
        // a sentence worth reading, so show that one instead.
        function failWith(message) {
          var line = fail ? fail.querySelector("div") || fail : null;
          if (line && message) line.textContent = message;
          show(fail, true);
        }

        // One id for both copies of this conversion. The server sends the
        // same Lead through the Conversions API, and Meta keeps one of the
        // pair rather than counting the request twice.
        var eventId =
          window.crypto && window.crypto.randomUUID
            ? window.crypto.randomUUID()
            : String(Date.now()) + "-" + Math.random().toString(16).slice(2);

        if (typeof window.fbq === "function") {
          window.fbq("track", "Lead", { content_name: "Request form" }, { eventID: eventId });
        }

        fetch("/api/request", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            name: value('[name="name-2"]'),
            email: value('[name="Email-2"]'),
            phone: value('[name="Phone-2"]'),
            source: "homepage",
            locale: document.documentElement.lang || "en",
            eventId: eventId,
            pageUrl: window.location.href,
            company: honeypot.value,
          }),
        })
          .then(function (response) {
            if (response.ok) {
              // The form ends on /thankyou.html, the way it did before the
              // export. The event id rides along so the Lead that page fires
              // is this same conversion, not a third one.
              window.location.assign(
                "/thankyou.html?eid=" + encodeURIComponent(eventId)
              );
              return;
            }
            return response
              .json()
              .catch(function () {
                return {};
              })
              .then(function (payload) {
                failWith(payload.message);
              });
          })
          .catch(function () {
            failWith(
              "We could not send your request. Please check your connection, or email us at hello@kpiboard.io."
            );
          })
          .then(function () {
            if (submit) {
              submit.disabled = false;
              submit.value = submitLabel;
            }
          });
      },
      true
    );
  });
})();
