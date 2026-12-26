/*!
 * Two fixes to the Webflow export that the export itself cannot make.
 *
 * 1. The mobile burger opened nothing. The menu markup is all there and the
 *    content inside it is ~410px tall, but the element carries an inline
 *    `height: 0px` left by a Webflow interaction that never fires, and the
 *    navbar module cannot help because the menu was exported with the class
 *    `nav_menu` instead of `w-nav-menu`. Rather than fight the runtime, this
 *    drives the same inline height the interaction was meant to animate.
 *
 * 2. The booking link went nowhere. The section's id was `calc.com`, and a
 *    dot in an id makes `#calc.com` read as "id calc, class com" in every CSS
 *    selector - including the one Webflow's smooth scroll uses. It matched
 *    nothing and scrolled nowhere. The section is now `#book`; the old hash is
 *    still honoured here so links already sent out keep working.
 */
(function () {
  'use strict';

  var COLLAPSE_AT = 991; // matches data-collapse="medium"

  /* ---------------------------------------------------------- mobile menu */

  function initMenu() {
    var menu = document.querySelector('.nav_menu');
    var button = document.querySelector('.w-nav-button');
    if (!menu || !button) return;

    var inner = menu.querySelector('.nav_inner') || menu;

    function isOpen() {
      return menu.getAttribute('data-open') === 'true';
    }

    function setOpen(open) {
      menu.setAttribute('data-open', open ? 'true' : 'false');
      menu.style.height = open ? inner.scrollHeight + 'px' : '0px';
      button.classList.toggle('w--open', open);
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    function applyWidth() {
      if (window.innerWidth > COLLAPSE_AT) {
        // Desktop lays the menu out on its own; leave no inline height behind.
        menu.style.height = '';
        menu.setAttribute('data-open', 'false');
        button.classList.remove('w--open');
      } else if (!isOpen()) {
        menu.style.height = '0px';
      } else {
        menu.style.height = inner.scrollHeight + 'px';
      }
    }

    menu.style.transition = 'height .32s ease';
    button.setAttribute('role', 'button');
    button.setAttribute('aria-label', 'Menu');
    applyWidth();

    // Capture phase, so Webflow's own handler cannot swallow the click first.
    button.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      setOpen(!isOpen());
    }, true);

    // A tap on any link should close the menu, or the page scrolls behind it.
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a') && window.innerWidth <= COLLAPSE_AT) setOpen(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && isOpen()) setOpen(false);
    });

    var resizeTimer;
    window.addEventListener('resize', function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(applyWidth, 120);
    });
  }

  /* -------------------------------------------------------- booking anchor */

  var LEGACY_HASHES = ['#calc.com', '#calc', '#calcom'];

  function bookingSection() {
    return document.getElementById('book') || document.getElementById('calc.com');
  }

  function navOffset() {
    var nav = document.querySelector('.nav_fixed');
    return (nav ? nav.getBoundingClientRect().height : 0) + 12;
  }

  function scrollToBooking(smooth) {
    var el = bookingSection();
    if (!el) return false;
    var top = window.pageYOffset + el.getBoundingClientRect().top - navOffset();
    window.scrollTo({ top: top, behavior: smooth ? 'smooth' : 'auto' });
    return true;
  }

  /**
   * Everything above the booking section - lazy images, the cal.com iframe -
   * keeps growing for a second or two after the jump, which drags the target
   * back down and leaves the visitor looking at the FAQ. So keep correcting
   * until the section has actually stopped moving, rather than a fixed number
   * of tries that may all land during the reflow.
   */
  function settleOnBooking() {
    var el = bookingSection();
    if (!el) return;
    var steady = 0;
    var started = Date.now();
    var timer = setInterval(function () {
      var off = el.getBoundingClientRect().top - navOffset();
      if (Math.abs(off) < 8) {
        if (++steady >= 2) return clearInterval(timer);
      } else {
        steady = 0;
        window.scrollBy({ top: off, behavior: 'auto' });
      }
      if (Date.now() - started > 6000) clearInterval(timer);
    }, 200);

    // A user who starts scrolling has overruled us.
    ['wheel', 'touchstart', 'keydown'].forEach(function (ev) {
      window.addEventListener(ev, function once() {
        clearInterval(timer);
        window.removeEventListener(ev, once);
      }, { passive: true });
    });
  }

  function initBooking() {
    // Links that still point at the old hash, on this page or from elsewhere.
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href]');
      if (!a) return;
      var href = a.getAttribute('href') || '';
      var hash = href.indexOf('#') >= 0 ? href.slice(href.indexOf('#')) : '';
      if (!hash) return;
      if (LEGACY_HASHES.indexOf(hash) === -1 && hash !== '#book') return;

      // Only hijack links that mean this page.
      var samePage = href.charAt(0) === '#' ||
        href.indexOf(location.origin) === 0 ||
        href.indexOf('kpiboard.io') >= 0;
      if (!samePage || !bookingSection()) return;

      e.preventDefault();
      if (scrollToBooking(true)) {
        history.replaceState(null, '', '#book');
        settleOnBooking();
      }
    });

    // Arriving with the hash already in the URL. The cal.com embed loads late,
    // so the first jump can land short; nudge it once it has height.
    function onArrival() {
      var h = location.hash;
      if (LEGACY_HASHES.indexOf(h) === -1 && h !== '#book') return;
      if (!bookingSection()) return;
      scrollToBooking(false);
      settleOnBooking();
    }

    window.addEventListener('hashchange', onArrival);
    onArrival();
    window.addEventListener('load', onArrival);
  }

  function start() { initMenu(); initBooking(); }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
