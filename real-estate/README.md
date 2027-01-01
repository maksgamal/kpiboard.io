# KPI Board Real Estate Intelligence — Jan 1, 2027
An independent, browser-based prototype for a real estate analytics vertical under KPI Board. **All facts are synthetic.** No live data connection, authentication or tenant enforcement is implemented in the demo. The code is separate from the existing 30-report portfolio. The home page and production files are unchanged on its feature branch.

## What we sell
A managed reporting service for brokerages with 5–50 agents, multiple offices/portals and active marketing spend. A narrower test market: bilingual cross-border agencies in Spain (Costa del Sol, Costa Blanca), then Italy, Switzerland, US. Not a CRM replacement or a property valuation engine. Core promise: see which portals, properties, agents and campaigns produce real retained commission; spot aged listings and slow lead response; send owners useful property performance reports. Sell a one-off setup and ongoing support; do not silently change the actual KPI Board pricing ($259 one-off eligible scope, $1,990 managed subscription after trial; licenses separate). Future standardized $149–299/month is merely a test hypothesis after real pilots, not a published offer.

## Primary research / competitive positioning
| Company | Existing product | What we learn |
|---|---|---|
| [Idealista tools](https://www.idealista.com/tools/centrodeayuda/en/articulos/everything-about-statistics/) | Own portal views, actions, contact stats, rankings | Agency wants portal-level cost and performance joined to closed deals |
| [Idealista team reports](https://www.idealista.com/tools/centrodeayuda/en/articulos/get-monthly-team-reports/) | Activity & closed transactions/cancellations Excel reports | Excel-first reliable pilot, agents/visits/fees/closed deals |
| [Inmovilla](https://www.inmovilla.com/academy/docs/estatisticas) | Spanish CRM, stats per agent, property/contact/activity exports | Existing workflows; do not replace CRM |
| [Inmovilla customer feature request](https://colabora.inmovilla.com/p/estadistica-api-eU2uv4) | Customer requests consolidated stats for portal, advertising and website | Concrete qualitative pain signal, not representative demand survey |
| [Zillow Premier Agent](https://www.zillow.com/pro/track-your-teams-performance/) | Lead volume, agent answer rates, connection status | Response & follow-up indicators matter before sale |
| [Follow Up Boss](https://www.followupboss.com/features/reporting) | Lead source, agent appointments, pipeline, commission | Keep CRM; build cross-source finance layer |
| [RealSynch](https://www.realsynch.com/pricing/) + [FUB integration](https://help.followupboss.com/hc/en-us/articles/8895437557271-RealSynch) | Agent accountability, lead-source ROI, dashboards | Direct competitor validates product category |
| [Sisu CEO dashboard](https://sisu.co/articles/ceo-dashboard) / [team dashboard](https://kb-app.sisu.co/en/articles/9546744-team-dashboard-overview) | Agent goals, commissions, pipeline, P&L | Closest management product; UK/EU workflows need local data support |
| [AccountTECH](https://accounttech.com/analytics) | Brokerage accounting, commission and performance | Net commission vs actual receipts, costs, budgets |
| [Lone Wolf BrokerMetrics](https://www.lwolf.com/optimize/analytics) | MLS benchmark, office/agent performance, inventory | True market share needs licensed full market data; our demo uses agency only |
| [CASAFARI](https://www.casafari.com/faq/) | Market intelligence, valuation, CRM, licensed property data | Avoid competing head-on in valuation and scraping |
| [Immobiliare.it Insights](https://www.immobiliare.it/insights/en/api/) | Commercial market/property APIs | Distinguish market-data API and account reporting |
| [Immomig](https://www.immomig.ch/en), [Realforce](https://www.realforce.ch/en/crm/) | Swiss CRM, owners, syndication, stats | Cross-border local integrations vary by contract |
| [SwissMLS](https://www.swissmls.ch/en) | Centralizes portal enquiries under one source for some CRM configurations | Do not claim exact channel split if source collapsed |
| [Guesty](https://help.guesty.com/hc/en-gb/articles/41502975634845-Advanced-analytics-on-guesty-hq) | Vacation rental portfolio, occupancy, owner revenue | Optional PMS segment: rental nights not property-sale units |

## Ten dashboards and measures
1. Executive — GCI, brokerage contribution, lead volume, marketing spend, sales closings, avg commission.
2. Listing portfolio — as-of active inventory and asking value, exclusivity, >90d aging, avg DOM, new listing flow, property-level filter; owner summary/drill-down.
3. CRM funnel & SLA — created lead cohort, first response, qualification, viewings, offer, contract, closings by selected cutoff. Recent cohorts immature.
4. Portal marketing — views, favorites, inquiries, spend, CPL, cohort realized GCI/spend (not causal ROI). Exact source not claimed when CRM lacks it.
5. Agent scorecard — date-of-close GCI/earned split/bonus and cohort leads/conversion/response, segmented by team/market/agent.
6. Pipeline forecast — open qualified/viewing/offer/contract opportunities at period end, assumed fee, stage weights, stale stage >30 days. Multiple prospects may reference one property. Not audited revenue.
7. Commission & payout — GCI - splits - referrals - earned bonuses = retained brokerage GCI. Paid vs unpaid within closing cohort, not whole A/R ledger.
8. Brokerage contribution P&L — plan vs actual GCI, retained brokerage commission, spend, overhead, contribution, margin; plan and costs only by market/agent.
9. Local prices — agency closed value, price/m² weighted by area, close/ask, DOM. Sale separated from monthly long-term lease; fixed artificial FX to USD. Not true market prices or valuation.
10. Vacation rentals — booked/bookable nights, occupancy, ADR, RevPAN (revenue/bookable night), channel fees, modeled owner proceeds by stay date.

## Canonical model + proof
`engine.js` deterministic normalized synthetic facts: property listings (900), CRM leads (9,135), closed transactions derived from winning leads (~564 total including future outcomes for historical tests, cut at 2026-12-31 in reports), portal activity (18,270), costs/plan (8,760), property-night (23,360); 60,425 unique canonical fact rows excluding derived deal subset. Dates 2025-01-01 to 2026-12-31. Four markets, 12 agents, two currencies EUR/CHF and USD, fixed fictional FX. Data generated in browser for repeatable demonstration, no client data or credentials. Actual production use approved source grants and tenant-specific storage; financial data flows only through a server-side API. 
- Fact labels, unique keys, read-only raw layer, daily refresh with dedup/late updates.
- Real-life model needs separate `dim_property` (shared actual reference), `fact_listing` (one listing per provider/mandate), `fact_listing_event`, `fact_lead` (one CRM lead, separate source-event IDs), `fact_stage_event`, `fact_deal`, `fact_commission_allocation`, `fact_payment`, `fact_portal_day`, `fact_spend_day`, `fact_rental_night`, `fact_operating_cost`, `fact_budget`. Agent assignments versioned. Multi-agent co-broker allocations must reconcile to deal; no double counting.
- Report queries must aggregate at their grain before combining. Ratios re-compute numerator/denominator, no summing stock across dates, no fabricated exact attribution. Missing inputs status unavailable, not zero; synthetic zero is known zero.
- Import client-provided CSV/XLSX or authorized CRM SQL/API before adding vendor integrations. [Idealista Search API](https://developers.idealista.com/access-request?action=main) requires application and focuses on listings; it does not establish availability of account analytics. For FUB, register the app per [docs](https://docs.followupboss.com/reference/getting-started), request minimum authorized scopes; [deal GET](https://docs.followupboss.com/reference/deals-get) available; [appointments GET](https://docs.followupboss.com/reference/appointments-get) has ownership/calendar restrictions. MLS via [RESO Web API standard](https://www.reso.org/reso-web-api/) needs licensed access to the specific provider. No scraping/republishing portal data.
- V1: paid proof of value using agency-owned reports, bookings/transactions export and weekly email review. Then build ingestion source adapter abstraction (dlt or native API), PostgreSQL tenant isolation, audit/forecast QA; one shared application core across verticals, separate branded package and tenant-specific reports/security; no full CRM and no buyer/seller personal data in public analytics demo.

## Run / test
`python build.py` produces self-contained `index.html` with embedded JS and CSS. Open file in modern browser; hash navigation. `node test.cjs` verifies 1,371 assertion groups across dates/segments and reconciliation. The true interactive prototype supports date scope, prior/YoY matched windows, cross-filter charts and table cells, additional charts, pivot, conditional formatting, detailed source records/search/export, metric passport and light/dark. Production storage/security is NOT implemented. No external JS requests or paid dependencies.
