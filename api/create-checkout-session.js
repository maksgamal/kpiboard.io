const { STRIPE_PRICE_IDS, PRICE_MAP } = require('./stripe-prices');
const {
  applyCors,
  getSafeSiteOrigin,
  hasDisallowedOrigin,
  isRateLimited,
} = require('./_request-security');

function getStripe() {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) {
    return null;
  }
  return require('stripe')(key);
}

// Plan names mapping
const PLAN_NAMES = {
  'club': 'Monthly Club',
  'basic': 'Basic',
  'pro': 'Pro',
  'advanced': 'Advanced',
  'enterprise': 'Enterprise',
};

// Billing cycle names
const BILLING_CYCLES = {
  'monthly': 'Monthly',
  'quarterly': 'Quarterly (10% Off)',
  'annual': 'Annual (30% Off)',
};

module.exports = async (req, res) => {
  const origin = applyCors(req, res, ['POST', 'OPTIONS']);

  if (req.method === 'OPTIONS') {
    if (!origin || hasDisallowedOrigin(req)) return res.status(403).end();
    return res.status(204).end();
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  if (hasDisallowedOrigin(req)) {
    return res.status(403).json({ error: 'This request origin is not allowed' });
  }

  if (isRateLimited(req, 'checkout', 10)) {
    return res.status(429).json({ error: 'Too many checkout attempts. Try again later.' });
  }

  const stripe = getStripe();
  if (!stripe) {
    const msg = 'Stripe is not configured (missing STRIPE_SECRET_KEY).';
    return res.status(500).json({ error: msg, message: msg });
  }

  const parsedBody =
    typeof req.body === 'string'
      ? (() => {
          try {
            return JSON.parse(req.body);
          } catch (_) {
            return {};
          }
        })()
      : (req.body || {});

  const { plan, billingCycle, promotionCode } = parsedBody;

  if (!plan || !billingCycle) {
    return res.status(400).json({ error: 'Missing plan or billingCycle' });
  }

  const priceKey = `${plan}-${billingCycle}`;
  const priceId =
    STRIPE_PRICE_IDS[priceKey] ||
    (plan === 'club' ? STRIPE_PRICE_IDS['club-monthly'] : '');
  const amount = PRICE_MAP[priceKey] || (plan === 'club' ? PRICE_MAP['club-monthly'] : undefined);

  if (!amount && !priceId) {
    return res.status(400).json({ error: 'Invalid plan or billing cycle' });
  }

  try {
    const safeOrigin = getSafeSiteOrigin(req);

    let discounts = [];
    if (promotionCode && typeof promotionCode === 'string') {
      const normalizedPromotionCode = promotionCode.trim().toUpperCase();
      if (!/^[A-Z0-9_-]{1,40}$/.test(normalizedPromotionCode)) {
        return res.status(400).json({ error: 'Invalid promotion code format' });
      }
      // Attempt to find matching promotion code in Stripe.
      // If it's not found, we still allow customer to apply a promotion code manually (see allow_promotion_codes).
      const promoList = await stripe.promotionCodes.list({
        code: normalizedPromotionCode,
        active: true,
        limit: 1,
      });

      if (promoList && promoList.data && promoList.data.length > 0) {
        const promo = promoList.data[0];
        discounts = [{ promotion_code: promo.id }];
      }
    }

    // Prepare line items - use Price ID if available, otherwise use price_data
    let lineItems;
    
    if (priceId) {
      // Use existing Price ID from Stripe
      lineItems = [
        {
          price: priceId,
          quantity: 1,
        },
      ];
    } else {
      // Create price dynamically using price_data
      lineItems = [
        {
          price_data: {
            currency: 'usd',
            product_data: {
              name: `${PLAN_NAMES[plan]} Plan - ${BILLING_CYCLES[billingCycle]}`,
              description: `KPI Board Business Intelligence Service - ${PLAN_NAMES[plan]} Plan`,
            },
            unit_amount: amount,
            recurring: billingCycle === 'monthly' 
              ? { interval: 'month' }
              : billingCycle === 'quarterly'
              ? { interval: 'month', interval_count: 3 }
              : { interval: 'year' },
          },
          quantity: 1,
        },
      ];
    }

    // Stripe: never send both `discounts` and `allow_promotion_codes` (even `false` counts).
    const sessionOptions = {
      adaptive_pricing: { enabled: false },
      line_items: lineItems,
      mode: 'subscription',
      success_url: `${safeOrigin}/payment-success?session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${safeOrigin}/#Pricing`,
      metadata: {
        plan: plan,
        billingCycle: billingCycle,
        ...(promotionCode ? { promotionCode: promotionCode } : {}),
      },
    };
    if (plan === 'club' || priceKey === 'club-monthly' || priceKey === 'basic-monthly') {
      sessionOptions.subscription_data = { trial_period_days: 14 };
    }

    if (discounts.length > 0) {
      sessionOptions.discounts = discounts;
    } else {
      sessionOptions.allow_promotion_codes = true;
    }

    const session = await stripe.checkout.sessions.create(sessionOptions);

    return res.status(200).json({ sessionId: session.id, url: session.url });
  } catch (error) {
    console.error('Stripe checkout error:', {
      type: error && error.type ? error.type : 'unknown',
      code: error && error.code ? error.code : 'unknown',
    });
    return res.status(500).json({
      error: 'Checkout could not be started',
      message: 'Checkout could not be started. Try again or contact hello@kpiboard.io.',
    });
  }
}

