// Stripe Checkout Integration for KPI BOARD Subscription ($1,990/mo)
(function() {
  const EUROZONE = {
    AT: 1, BE: 1, CY: 1, DE: 1, EE: 1, ES: 1, FI: 1, FR: 1, GR: 1, HR: 1,
    IE: 1, IT: 1, LT: 1, LU: 1, LV: 1, MT: 1, NL: 1, PT: 1, SI: 1, SK: 1,
  };
  const EURO_TZ = /Europe\/(Amsterdam|Andorra|Athens|Berlin|Bratislava|Brussels|Busingen|Dublin|Helsinki|Lisbon|Ljubljana|Luxembourg|Madrid|Malta|Monaco|Paris|Rome|San_Marino|Tallinn|Vatican|Vienna|Vilnius)/;
  const inEurozone = () => {
    const tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || '');
    if (EURO_TZ.test(tz)) return true;
    const langs = [navigator.language].concat(navigator.languages || []);
    for (let i = 0; i < langs.length; i++) {
      const m = String(langs[i] || '').match(/-([A-Za-z]{2})$/);
      if (m && EUROZONE[m[1].toUpperCase()]) return true;
    }
    return false;
  };
  if (inEurozone()) {
    document.querySelectorAll('a.pricing-cta-btn[data-stripe-eur-link]').forEach((a) => {
      a.setAttribute('href', a.getAttribute('data-stripe-eur-link'));
      const eurPrice = a.getAttribute('data-stripe-eur-price-id');
      if (eurPrice) a.setAttribute('data-stripe-price-id', eurPrice);
    });
  }

  const checkoutButton = document.getElementById('stripe-checkout-btn');
  if (!checkoutButton) {
    console.warn('Stripe checkout button not found');
    return;
  }

  if (typeof Stripe !== 'function') {
    alert('Stripe is not loaded. Please try again in a moment.');
    return;
  }

  const STRIPE_PLAN = 'club';
  const STRIPE_BILLING_CYCLE = 'monthly';

  const STRIPE_PUBLISHABLE_KEY =
    window.STRIPE_PUBLISHABLE_KEY ||
    'pk_live_51Uq8hP4fMjfkQFgt595t2DrNqbR9SNHINTa4h1LYsbn1CqFAxwjkxuFfZOzf3HT3P1CQg9IF5cu3SlILrgP1Dr2900Go8aWPOJ';

  const stripe = Stripe(STRIPE_PUBLISHABLE_KEY);
  checkoutButton.setAttribute('data-stripe-type', 'checkout-session');

  const extractApiError = async (response) => {
    const raw = await response.text().catch(() => '');
    if (!raw) return `Request failed with status ${response.status}`;
    try {
      const data = JSON.parse(raw);
      return data.message || data.error || `Request failed with status ${response.status}`;
    } catch (_) {
      return raw.slice(0, 240);
    }
  };

  checkoutButton.addEventListener('click', async function(e) {
    const href = checkoutButton.getAttribute('href');
    if (href && /^https?:\/\//i.test(href)) {
      return;
    }

    e.preventDefault();

    checkoutButton.disabled = true;
    const originalText = checkoutButton.innerHTML;
    checkoutButton.innerHTML =
      '<span class="icon"><svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg></span>Processing...';
    checkoutButton.style.opacity = '0.6';
    checkoutButton.style.cursor = 'not-allowed';

    try {
      const response = await fetch('/api/create-checkout-session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          plan: STRIPE_PLAN,
          billingCycle: STRIPE_BILLING_CYCLE,
        }),
      });

      if (!response.ok) {
        const apiError = await extractApiError(response);
        throw new Error(apiError);
      }

      const session = await response.json();
      if (session && session.url) {
        window.location.assign(session.url);
        return;
      }
      const sessionId = session && (session.sessionId || session.id);
      if (!sessionId) throw new Error('Invalid session response');

      const result = await stripe.redirectToCheckout({ sessionId: sessionId });
      if (result && result.error) throw new Error(result.error.message);
    } catch (error) {
      console.error('Stripe Checkout Error:', error);
      const details =
        error && error.message
          ? `\n\nDetails: ${error.message}`
          : '';
      alert(
        'Unable to start checkout. Please try again or contact support at hello@kpiboard.io' +
          details
      );

      checkoutButton.disabled = false;
      checkoutButton.innerHTML = originalText;
      checkoutButton.style.opacity = '1';
      checkoutButton.style.cursor = 'pointer';
    }
  });
})();
