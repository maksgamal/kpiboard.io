// Stripe Price IDs configuration
// Update this file manually with Price IDs from Stripe Dashboard

const STRIPE_PRICE_IDS = {
  // Monthly Club — NEW Stripe account (acct_1Uq8hP4fMjfkQFgt)
  'club-monthly': process.env.STRIPE_PRICE_MONTHLY_CLUB || 'price_1Uq8qy4fMjfkQFgt3Gr7oMyU',
  'oneoff': process.env.STRIPE_PRICE_ONEOFF || 'price_1Uq8qz4fMjfkQFgtEELWlvUU',
  // Monthly prices
  'basic-monthly': process.env.STRIPE_PRICE_MONTHLY_CLUB || 'price_1Uq8qy4fMjfkQFgt3Gr7oMyU',
  'pro-monthly': 'price_1SSKW1IjrSulcnnCJgZ5Jg8n',
  'advanced-monthly': 'price_1SSKW2IjrSulcnnCQSxJfNab',
  'enterprise-monthly': 'price_1SSKW3IjrSulcnnCS4WAX35T',
  
  // Quarterly prices
  'basic-quarterly': 'price_1SSKW0IjrSulcnnCVvy5ECF1',
  'pro-quarterly': 'price_1SSKW1IjrSulcnnCdl8MxSCs',
  'advanced-quarterly': 'price_1SSKW2IjrSulcnnCa7r4ks4M',
  'enterprise-quarterly': 'price_1SSKW3IjrSulcnnCbykIieb3',
  
  // Annual prices
  'basic-annual': 'price_1SSKW0IjrSulcnnCkYRvAdKg',
  'pro-annual': 'price_1SSKW1IjrSulcnnCHgXMI1j0',
  'advanced-annual': 'price_1SSKW2IjrSulcnnChkSVkuEF',
  'enterprise-annual': 'price_1SSKW3IjrSulcnnCae4X0Iwa',
};

// Fallback: Price mapping for dynamic creation (if Price IDs not set)
const PRICE_MAP = {
  'club-monthly': 199000, // $1,990
  'oneoff': 25900, // $259
  // Monthly prices (in cents)
  'basic-monthly': 199000,      // $1,990
  'pro-monthly': 550000,        // $5,500
  'advanced-monthly': 1000000,  // $10,000
  'enterprise-monthly': 2000000, // $20,000
  
  // Quarterly prices (10% discount, in cents) - price per quarter
  'basic-quarterly': 810000,     // $2,700/month * 3 = $8,100 per quarter
  'pro-quarterly': 1485000,      // $4,950/month * 3 = $14,850 per quarter
  'advanced-quarterly': 2700000, // $9,000/month * 3 = $27,000 per quarter
  'enterprise-quarterly': 5400000, // $18,000/month * 3 = $54,000 per quarter
  
  // Annual prices (30% discount, in cents) - price per year
  'basic-annual': 2520000,       // $2,100/month * 12 = $25,200 per year
  'pro-annual': 4620000,         // $3,850/month * 12 = $46,200 per year
  'advanced-annual': 8400000,     // $7,000/month * 12 = $84,000 per year
  'enterprise-annual': 16800000, // $14,000/month * 12 = $168,000 per year
};

module.exports = {
  STRIPE_PRICE_IDS,
  PRICE_MAP,
};
