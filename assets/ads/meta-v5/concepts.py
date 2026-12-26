# -*- coding: utf-8 -*-
"""KPI-BOARD Meta ads v5 — the 25-concept test matrix.

5 ICPs x 5 angles. The offer never changes; the first three words always do.
Facts here must trace to .claude/skills/meta-media-buyer/references/offer.md
"""

TRIAL = "14-day trial, $0 due today"
PRICE = "$1,990/mo"
ONCE = "$259 one-off"
PAUSE = "Pause anytime"

ICPS = {
    "ecom":   {"label": "E-commerce / D2C",             "accent": "#F2456A", "order": 1},
    "agency": {"label": "Marketing agency",             "accent": "#8B6CFF", "order": 2},
    "ops":    {"label": "Manufacturing / distribution", "accent": "#FF8A3D", "order": 3},
    "saas":   {"label": "SaaS / subscription",          "accent": "#0ED8A5", "order": 4},
    "cfo":    {"label": "CEO / CFO mid-market",         "accent": "#FFCA3A", "order": 5},
}

ANGLES = {
    "pain":  {"label": "Pain",         "framework": "PAS",  "template": "quote"},
    "proof": {"label": "Before/After", "framework": "BAB",  "template": "split"},
    "price": {"label": "Price",        "framework": "4U",   "template": "compare"},
    "own":   {"label": "Ownership",    "framework": "FAB",  "template": "device"},
    "speed": {"label": "Speed",        "framework": "AIDA", "template": "stat"},
    "offer": {"label": "Two products", "framework": "4U",   "template": "duo"},
}

# --------------------------------------------------------------------------
# image_*  = what is burned into the creative (short, bold, no emoji)
# primary / headline / description = the Ads Manager fields (emoji in headline)
# --------------------------------------------------------------------------

CONCEPTS = [

    # ---------------------------------------------------------------- ECOM
    dict(
        id="ecom-pain", icp="ecom", angle="pain",
        kicker="Monday, 9:04 AM",
        image_hero="Shopify says 27.\nMeta says 61.",
        image_sub="Which number goes to the board?",
        primary=(
            "Shopify says 27 orders. Meta claims 61. Google claims 44. The agency deck says "
            "something else again.\n\n"
            "You are not short of data \u2014 you are short of one number you trust.\n\n"
            "We connect Shopify, Meta, Google Ads, your CRM and your stock into one live "
            "Power BI dashboard, built on your own Microsoft tenant. True blended ROAS. Real CAC. "
            "Stock that does not run out mid-campaign.\n\n"
            f"A full BI team \u2014 not a freelancer \u2014 for {PRICE}. {TRIAL}. {PAUSE}."
        ),
        headline="\U0001F4CA 3 tools, 3 revenue numbers",
        description="One number you can trust",
    ),
    dict(
        id="ecom-proof", icp="ecom", angle="proof",
        kicker="Before / after",
        image_hero="12 tabs\n\u2192 one board",
        image_sub="Shopify \u00b7 Meta \u00b7 Google \u00b7 CRM \u00b7 stock",
        primary=(
            "Before: 12 tabs, a broken VLOOKUP and a revenue figure nobody signs off on.\n\n"
            "After: one live board that pulls Shopify, Meta, Google Ads, Klaviyo and your "
            "warehouse into a single picture \u2014 refreshed while you sleep.\n\n"
            "Built in Microsoft Power BI and Fabric, on your accounts. You own every artefact.\n\n"
            f"{PRICE}. {TRIAL}."
        ),
        headline="\U0001F4C8 From 12 tabs to one board",
        description="Live, not last Friday",
    ),
    dict(
        id="ecom-price", icp="ecom", angle="price",
        kicker="The maths",
        image_hero="The same team.\n93% less.",
        image_sub="$360,000 a year, or $23,880. Your call.",
        primary=(
            "A BI developer, an ETL engineer, a PM and a sysadmin in-house runs about $30,000 a "
            "month in the UK, Netherlands or Germany. That is $360,000 a year before anyone "
            "builds anything.\n\n"
            f"The same team on subscription: {PRICE}. Unlimited dashboards, unlimited data "
            "sources, unlimited revisions, average 48-hour delivery.\n\n"
            f"{TRIAL}. {PAUSE} \u2014 no 12-month contract."
        ),
        headline="\U0001F4B8 $1,990/mo instead of $30,000",
        description="Same team. 93% less.",
    ),
    dict(
        id="ecom-own", icp="ecom", angle="own",
        kicker="Your accounts",
        image_hero="Your tenant.\nYour data.",
        image_sub="We build in it. We do not hold it.",
        primary=(
            "Most dashboard tools copy your store data onto their servers and rent it back to "
            "you. Stop paying and the dashboard goes dark.\n\n"
            "We build inside your Microsoft tenant, on your Power BI and Fabric workspace, "
            "against your own Shopify and ad accounts. Role-based access, row-level security, "
            "every artefact yours.\n\n"
            f"Cancel and you keep the model. {PRICE}. {TRIAL}."
        ),
        headline="\U0001F512 Your data stays on your tenant",
        description="Cancel and keep the model",
    ),
    dict(
        id="ecom-speed", icp="ecom", angle="speed",
        kicker="Average delivery",
        image_stat="48h",
        image_hero="from request\nto dashboard",
        image_sub="Simple fixes 2\u20133 days \u00b7 full builds 1\u20132 weeks",
        primary=(
            "You do not have three months to wait for analytics. Peak season does not wait.\n\n"
            "Average turnaround on a request is 48 hours. Simple updates and fixes in 2\u20133 days. "
            "A full dashboard or Fabric build in 1\u20132 weeks. Unlimited revisions until you sign "
            "it off.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u26A1 Dashboards in days, not months",
        description="48h average turnaround",
    ),

    # -------------------------------------------------------------- AGENCY
    dict(
        id="agency-pain", icp="agency", angle="pain",
        kicker="The last week of every month",
        image_hero="40 client reports.\nBuilt by hand.",
        image_sub="60+ billable hours. Every month.",
        primary=(
            "Reporting week. Someone on your team exports Meta, Google Ads, GA4 and the CRM into "
            "a template, forty times, and bills none of it.\n\n"
            "Then a client finds the error before you do.\n\n"
            "We build the reporting once, in your own Power BI tenant. Fabric pipelines refresh "
            "it, row-level security walls every account off, and it carries your brand, not "
            "ours.\n\n"
            f"{PRICE} for the whole BI team. {TRIAL}."
        ),
        headline="\u23F1\uFE0F Reporting week costs 60 hours",
        description="Automate it. Keep the margin.",
    ),
    dict(
        id="agency-proof", icp="agency", angle="proof",
        kicker="Before / after",
        image_hero="Built by hand.\nOr built once.",
        image_sub="Pipelines refresh it. RLS keeps clients apart.",
        primary=(
            "Before: 40 decks assembled by hand, late, and inconsistent between account managers.\n\n"
            "After: the reporting is built once in Power BI and refreshed by Fabric pipelines. "
            "Row-level security means each client sees only their own rows.\n\n"
            "Looker Studio breaks at fifteen clients. Fabric does not.\n\n"
            f"{PRICE}. Unlimited dashboards and revisions. {TRIAL}."
        ),
        headline="\U0001F4C8 Built once, refreshed by itself",
        description="Not rebuilt every month",
    ),
    dict(
        id="agency-price", icp="agency", angle="price",
        kicker="The maths",
        image_hero="Stop hiring\na BI department.",
        image_sub="Unlimited client dashboards. Pause anytime.",
        primary=(
            "Hiring the BI capability in-house \u2014 developer, ETL engineer, PM, sysadmin \u2014 is about "
            "$30,000 a month. Most agencies cannot justify it, so reporting stays manual.\n\n"
            f"On subscription it is {PRICE}: unlimited client dashboards, unlimited data sources, "
            "average 48-hour delivery, unlimited revisions.\n\n"
            f"{PAUSE} when the roadmap is quiet. {TRIAL}."
        ),
        headline="\U0001F4B8 $1,990/mo for the whole team",
        description="Unlimited client dashboards",
    ),
    dict(
        id="agency-own", icp="agency", angle="own",
        kicker="Your tenant",
        image_hero="Your tenant.\nYour logo.",
        image_sub="Clients never see a third party",
        primary=(
            "Everything is built in your Microsoft tenant, under your brand. Your clients log "
            "into your workspace, see your logo, and never meet a third-party vendor.\n\n"
            "Row-level security keeps every account walled off. You own the model, the pipelines "
            "and the reports \u2014 if you stop the subscription, none of it goes dark.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
        headline="\U0001F512 Your tenant. Your brand. RLS.",
        description="You own the model",
    ),
    dict(
        id="agency-speed", icp="agency", angle="speed",
        kicker="Average delivery",
        image_stat="48h",
        image_hero="client request\n\u2192 live report",
        image_sub="Unlimited revisions until signed off",
        primary=(
            "A client asks for a new view on Tuesday. With an in-house backlog that is a "
            "three-week conversation.\n\n"
            "Average turnaround here is 48 hours, with unlimited revisions until the client "
            "signs it off. Simple changes in 2\u20133 days, a full build in 1\u20132 weeks.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u26A1 Client dashboards in 48 hours",
        description="Unlimited revisions",
    ),

    # ----------------------------------------------------------------- OPS
    dict(
        id="ops-pain", icp="ops", angle="pain",
        kicker="The monthly management meeting",
        image_hero="Your ERP has it.\nNobody can read it.",
        image_sub="And the finance Excel disagrees",
        primary=(
            "The ERP report says one margin. The finance spreadsheet says another. Stock cover is "
            "calculated by one person, and that person is on holiday.\n\n"
            "You are not missing data. You are missing a model that joins the ERP to the "
            "warehouse, the bank and the CRM.\n\n"
            "We build it in Microsoft Fabric and Power BI, on your tenant. Margin by SKU, "
            "customer and region. Stock cover and lost sales. Forecasts on live actuals.\n\n"
            f"{PRICE}. {TRIAL}."
        ),
        headline="\U0001F9E9 Your ERP has it. Nobody reads it.",
        description="One model, every source",
    ),
    dict(
        id="ops-proof", icp="ops", angle="proof",
        kicker="Before / after",
        image_hero="Margin by SKU.\nNot by vibes.",
        image_sub="ERP \u00b7 warehouse \u00b7 finance \u00b7 CRM",
        primary=(
            "Before: an ERP export, three Excel files and an argument about which SKUs actually "
            "make money.\n\n"
            "After: one semantic model in Microsoft Fabric joining ERP, warehouse, finance and "
            "CRM \u2014 margin by SKU, customer and region, stock cover, lost sales, supplier "
            "performance.\n\n"
            f"Built on your tenant. {PRICE}. {TRIAL}."
        ),
        headline="\U0001F4CA Margin by SKU, not by vibes",
        description="ERP + finance in one model",
    ),
    dict(
        id="ops-price", icp="ops", angle="price",
        kicker="The maths",
        image_hero="Three months to hire.\nOr live next week.",
        image_sub="No ramp, no holiday cover, no turnover.",
        primary=(
            "A full in-house BI team \u2014 developer, ETL engineer, PM, sysadmin \u2014 costs around "
            "$30,000 a month in Germany or the Netherlands. Two to three months to hire, and "
            "then they leave.\n\n"
            f"The same capability on subscription: {PRICE}. Unlimited dashboards, unlimited data "
            "sources, unlimited data size, average 48-hour delivery.\n\n"
            f"{PAUSE}. {TRIAL}."
        ),
        headline="\U0001F4B8 A BI team for $1,990/mo",
        description="No hiring. No ramp.",
    ),
    dict(
        id="ops-own", icp="ops", angle="own",
        kicker="On your infrastructure",
        image_hero="Your SQL.\nYour tenant.",
        image_sub="Fabric pipelines, not Zapier glue",
        primary=(
            "Your production and cost data never leaves your infrastructure. We work inside your "
            "Microsoft tenant, against your SQL server, your ERP and your APIs.\n\n"
            "Fabric pipelines and Power Automate \u2014 not Zapier glue. Role-based access and "
            "row-level security so the plant sees the plant and the board sees the board.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
        headline="\U0001F512 Your SQL. Your tenant. Your model.",
        description="Nothing leaves your estate",
    ),
    dict(
        id="ops-speed", icp="ops", angle="speed",
        kicker="Average delivery",
        image_stat="48h",
        image_hero="from request\nto live report",
        image_sub="Full Fabric build in 1\u20132 weeks",
        primary=(
            "A BI project that takes nine months is a BI project that is obsolete on delivery.\n\n"
            "Average turnaround on a request is 48 hours. A full dashboard or Fabric "
            "architecture in 1\u20132 weeks. Unlimited revisions until it matches how you actually "
            "run the plant.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u26A1 Stock and margin, live",
        description="48h average turnaround",
    ),

    # ---------------------------------------------------------------- SAAS
    dict(
        id="saas-pain", icp="saas", angle="pain",
        kicker="Board deck week",
        image_hero="Your MRR lives\nin four tools.",
        image_sub="And none of them agree",
        primary=(
            "MRR comes from Stripe. Churn from the product database. CAC from the ad platforms. "
            "Pipeline from HubSpot.\n\n"
            "Four exports, one analyst-week, and the numbers still do not reconcile with what "
            "finance reported last quarter.\n\n"
            "We build one model in Power BI and Fabric that holds all four \u2014 MRR, NRR, churn "
            "cohorts, CAC payback and LTV:CAC that actually tie out. On your tenant.\n\n"
            f"{PRICE}. {TRIAL}."
        ),
        headline="\U0001F9E9 Your MRR lives in 4 tools",
        description="One model that ties out",
    ),
    dict(
        id="saas-proof", icp="saas", angle="proof",
        kicker="Before / after",
        image_hero="Four exports\n\u2192 one model",
        image_sub="Stripe \u00b7 product \u00b7 CRM \u00b7 ads",
        primary=(
            "Before: four exports, a pivot table and a board deck that takes a week.\n\n"
            "After: Stripe, your product database, HubSpot and the ad platforms in one semantic "
            "model. MRR, NRR, churn cohorts, CAC payback, LTV:CAC \u2014 reconciled, refreshed "
            "nightly, same numbers for finance and growth.\n\n"
            f"Built on your Microsoft tenant. {PRICE}. {TRIAL}."
        ),
        headline="\U0001F4C8 MRR, churn and CAC that reconcile",
        description="One source of truth",
    ),
    dict(
        id="saas-price", icp="saas", angle="price",
        kicker="The maths",
        image_hero="One analyst,\nor the whole team.",
        image_sub="\u20ac90k and three months to hire. Or week one.",
        primary=(
            "A data analyst in Berlin or Amsterdam is \u20ac90k plus payroll, three months to hire, "
            "and gone in eighteen. An in-house BI team is about $30,000 a month.\n\n"
            f"A full BI team on subscription is {PRICE} \u2014 live in week one, unlimited backlog, "
            "average 48-hour delivery, pause anytime when the roadmap is quiet.\n\n"
            f"{TRIAL}."
        ),
        headline="\U0001F4B8 Cheaper than one analyst",
        description="Live in week one",
    ),
    dict(
        id="saas-own", icp="saas", angle="own",
        kicker="Your stack",
        image_hero="Your tenant.\nYour model.",
        image_sub="Stripe \u00b7 Postgres \u00b7 HubSpot \u00b7 ads",
        primary=(
            "Your revenue and product data stays in your accounts. We build in your Microsoft "
            "tenant, against your Stripe, your Postgres, your CRM and your ad platforms.\n\n"
            "No SaaS middleman holding the model hostage. Role-based access and row-level "
            "security. Stop the subscription and you keep everything.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
        headline="\U0001F512 Stripe + product + CRM, one model",
        description="You keep the model",
    ),
    dict(
        id="saas-speed", icp="saas", angle="speed",
        kicker="Average delivery",
        image_stat="48h",
        image_hero="the board deck\nbuilds itself",
        image_sub="Refreshed nightly, one set of numbers",
        primary=(
            "The board meets in ten days and the deck is still four exports away.\n\n"
            "One model, refreshed nightly, that finance and growth both read. New view requested "
            "Tuesday, live Thursday \u2014 48-hour average turnaround, unlimited revisions.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u26A1 The board deck builds itself",
        description="48h average turnaround",
    ),

    # ----------------------------------------------------------------- CFO
    dict(
        id="cfo-pain", icp="cfo", angle="pain",
        kicker="A question you asked on Monday",
        image_hero="A simple question.\nFour days for an answer.",
        image_sub="\u201cAre we making money in Germany?\u201d",
        primary=(
            "You asked a simple question \u2014 are we actually making money on the German accounts? "
            "\u2014 and the answer took four days and three people.\n\n"
            "That is not a reporting problem. That is a decision-speed problem.\n\n"
            "We build one model across finance, sales and operations in Microsoft Power BI and "
            "Fabric, on your own tenant. P&L, cash flow, receivables and the operating picture "
            "in one screen, refreshed without anyone touching a spreadsheet.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u23F1\uFE0F One question. Four days to answer.",
        description="Decide in minutes",
    ),
    dict(
        id="cfo-proof", icp="cfo", angle="proof",
        kicker="Before / after",
        image_hero="P&L, cash and ops.\nOne screen.",
        image_sub="Refreshed daily, no spreadsheets",
        primary=(
            "Before: a month-end pack assembled by hand, three versions of the truth, and a "
            "board that argues about the numbers instead of the business.\n\n"
            "After: P&L, cash flow, receivables, payables and the operating KPIs in one live "
            "board \u2014 with forecasts built on actuals, not on last year plus ten percent.\n\n"
            f"Built in Power BI and Fabric on your tenant. {PRICE}. {TRIAL}."
        ),
        headline="\U0001F4CA P&L, cash and ops in one screen",
        description="Forecasts on live actuals",
    ),
    dict(
        id="cfo-price", icp="cfo", angle="price",
        kicker="The maths",
        image_hero="$336,000 a year\nback on the P&amp;L.",
        image_sub="Same four roles. No hiring, no turnover.",
        primary=(
            "A fully staffed in-house BI team in the UK, Netherlands or Germany costs about "
            "$30,000 a month \u2014 $360,000 a year \u2014 before a single dashboard exists.\n\n"
            f"The same capability on subscription is {PRICE}, or $23,880 a year. Roughly "
            "$336,000 saved, and no hiring, ramp, holiday cover or turnover.\n\n"
            f"{TRIAL}. {PAUSE} \u2014 no twelve-month contract."
        ),
        headline="\U0001F4B8 $30,000/mo in-house. $1,990 here.",
        description="~93% less, same team",
    ),
    dict(
        id="cfo-own", icp="cfo", angle="own",
        kicker="Governance",
        image_hero="You own the model.\nNot us.",
        image_sub="Your tenant \u00b7 RLS \u00b7 revoke anytime",
        primary=(
            "The usual objection to outsourcing analytics is control. Fair.\n\n"
            "Everything is built inside your Microsoft tenant, under your row-level security, "
            "against your own systems. You can revoke our access on any Friday and keep every "
            "dashboard, pipeline and semantic model we built.\n\n"
            f"Microsoft Power BI and Fabric. {PRICE}. {TRIAL}. {PAUSE}."
        ),
        headline="\U0001F512 You own the model. Not us.",
        description="Revoke access, keep the work",
    ),
    dict(
        id="cfo-speed", icp="cfo", angle="speed",
        kicker="Average delivery",
        image_stat="48h",
        image_hero="live numbers,\nnot last Friday",
        image_sub="Daily, weekly or real-time refresh",
        primary=(
            "By the time a monthly pack lands, the month it describes is over. You are steering "
            "with a rear-view mirror.\n\n"
            "Live refresh \u2014 daily, weekly or real time \u2014 delivered to Teams, email or the "
            "workspace. Average 48 hours from request to live report.\n\n"
            f"A dedicated BI team at {PRICE}. {TRIAL}."
        ),
        headline="\u26A1 Live numbers, not last Friday",
        description="Daily or real-time refresh",
    ),

    # ------------------------------------------------- OFFER (two products)
    dict(
        id="ecom-offer", icp="ecom", angle="offer",
        kicker="Two ways in",
        image_hero="A team every month,\nor one report once.",
        image_sub="Start with the one-off. Upgrade when the backlog grows.",
        primary=(
            "Two ways to work with us, and you do not have to guess which one you need.\n\n"
            "One-off \u2014 $259, once. One report or dashboard: blended ROAS across Shopify, "
            "Meta and Google, or whatever single question is costing you money right now. "
            "Up to 5 data sources, unlimited revisions, 5\u20137 days, no subscription.\n\n"
            "Subscription \u2014 $1,990/mo. A whole BI team on your Microsoft tenant: unlimited "
            "dashboards, unlimited backlog, unlimited revisions, 48h average delivery. "
            "14-day trial, $0 due today, pause or cancel anytime.\n\n"
            "Most people start with the one-off and move up once the questions keep coming."
        ),
        headline="\U0001F9FE $259 once, or $1,990/mo",
        description="One report, or the whole team",
    ),
    dict(
        id="agency-offer", icp="agency", angle="offer",
        kicker="Two ways in",
        image_hero="One client report,\nor every client.",
        image_sub="Test us on one account before you hand over the stack.",
        primary=(
            "You do not hand a new partner all forty accounts on day one. So do not.\n\n"
            "One-off \u2014 $259. Pick your messiest client. We build their report in MS Fabric "
            "(Power BI), up to 5 data sources, unlimited revisions, 5\u20137 days. Show it to them "
            "and see what they say.\n\n"
            "Subscription \u2014 $1,990/mo. The reporting for every client, built once in your "
            "own tenant and refreshed by Fabric pipelines, with row-level security so each "
            "account sees only its own data. "
            "Unlimited dashboards and revisions, 48h average delivery, pause anytime.\n\n"
            "14-day trial on the subscription, $0 due today."
        ),
        headline="\U0001F9EA Test us on one client: $259",
        description="Then $1,990/mo for all of them",
    ),
    dict(
        id="ops-offer", icp="ops", angle="offer",
        kicker="Two ways in",
        image_hero="One answer,\nor the whole floor.",
        image_sub="A single report in a week. Or a BI team on tap.",
        primary=(
            "Sometimes you need one number by Friday. Sometimes you need the reporting to stop "
            "being somebody's second job.\n\n"
            "One-off \u2014 $259. One report or dashboard: OEE, stock cover, margin by SKU, "
            "whatever the board keeps asking for. Up to 5 data sources, unlimited revisions, "
            "5\u20137 days.\n\n"
            "Subscription \u2014 $1,990/mo. ERP, WMS, CRM and the spreadsheets pulled into one "
            "live Power BI model on your own tenant. Unlimited dashboards, unlimited backlog, "
            "48h average delivery. 14-day trial, $0 due today, pause anytime.\n\n"
            "No hiring, no ramp, no holiday cover."
        ),
        headline="\U0001F4E6 One report $259 \u00b7 or a team $1,990/mo",
        description="5\u20137 days, or 48h on tap",
    ),
    dict(
        id="saas-offer", icp="saas", angle="offer",
        kicker="Two ways in",
        image_hero="Prove it on one\nboard deck first.",
        image_sub="$259 to see the work. $1,990/mo to stop doing it yourself.",
        primary=(
            "Your analyst is building the board deck again instead of shipping product.\n\n"
            "One-off \u2014 $259. We build one report: MRR, churn, cohorts, net revenue "
            "retention \u2014 the slide that takes your team three days. Up to 5 data sources, "
            "unlimited revisions, 5\u20137 days, no subscription.\n\n"
            "Subscription \u2014 $1,990/mo. Stripe, the product database, HubSpot and the ad "
            "accounts in one live model on your Microsoft tenant, with row-level security. "
            "Unlimited dashboards and revisions, 48h average delivery.\n\n"
            "14-day trial, $0 due today. Pause or cancel anytime."
        ),
        headline="\U0001F680 Try it for $259, not $90k",
        description="Or the full team at $1,990/mo",
    ),
    dict(
        id="cfo-offer", icp="cfo", angle="offer",
        kicker="Two ways in",
        image_hero="$259 to test us.\n$1,990 to keep us.",
        image_sub="No procurement cycle. No headcount request.",
        primary=(
            "Approving a $30,000/mo BI function takes a quarter. Approving $259 takes a card.\n\n"
            "One-off \u2014 $259, once. One report or dashboard in MS Fabric (Power BI), up to 5 "
            "data sources, unlimited revisions, 5\u20137 days. Judge the work before you commit "
            "to anything.\n\n"
            "Subscription \u2014 $1,990/mo. The same four roles an in-house team would cost you "
            "~$30,000/mo for: unlimited dashboards, unlimited backlog, 48h average delivery, "
            "built on your own tenant so the model stays yours.\n\n"
            "14-day trial, $0 due today. Not convinced after a week? 75% back, no questions."
        ),
        headline="\U0001F4B3 $259 to test. $1,990/mo to keep.",
        description="No headcount request needed",
    ),
]

assert len(CONCEPTS) == 30, len(CONCEPTS)
for _c in CONCEPTS:
    _c["template"] = ANGLES[_c["angle"]]["template"]
    _c["framework"] = ANGLES[_c["angle"]]["framework"]
    _c["accent"] = ICPS[_c["icp"]]["accent"]
    _c["icp_label"] = ICPS[_c["icp"]]["label"]
