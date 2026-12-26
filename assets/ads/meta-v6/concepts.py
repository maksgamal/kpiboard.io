# -*- coding: utf-8 -*-
"""KPI-BOARD Meta ads v6 — eight concepts in the house creative style.

Layout language is taken from the three reference creatives the client supplied:
wordmark lock-up on top, one loud headline, a device showing a dashboard, a ring
of data sources, and a large rounded CTA pill at the bottom.

Copy is framework-driven. Every claim traces to the public site or to
.claude/skills/meta-media-buyer/references/offer.md. Nothing here may claim a
template, a white-label resale, a delivery time, or a saving percentage the site
does not state.

  poster_*  : burned into the image. Loud, short, uppercase.
  primary / headline / description : the Ads Manager fields.
"""

PRICE = "$1,990/mo"
ONCE = "$259 one-off"
TRIAL = "14-day trial, $0 due today"
PAUSE = "Pause anytime"

FRAMEWORKS = {
    "AIDA": "Attention \u2192 Interest \u2192 Desire \u2192 Action",
    "PAS": "Problem \u2192 Agitate \u2192 Solve",
    "4U": "Urgent \u00b7 Unique \u00b7 Useful \u00b7 Ultra-specific",
    "BAB": "Before \u2192 After \u2192 Bridge",
    "FAB": "Feature \u2192 Advantage \u2192 Benefit",
    "PPPP": "Picture \u2192 Promise \u2192 Prove \u2192 Push",
}

# Data sources drawn as text chips rather than third-party logos. Using other
# companies' marks in a paid ad implies a partnership that does not exist.
SOURCES = [
    "Shopify", "Meta Ads", "Google Ads", "HubSpot", "Salesforce", "SAP",
    "Stripe", "QuickBooks", "Xero", "SQL Server", "BigQuery", "Excel",
]

CONCEPTS = [

    dict(
        id="01-aida-exec",
        framework="AIDA", icp="CEO / founder",
        theme="dark", device="laptop", sources="ring", dash="sales",
        poster_kicker="",
        poster_hero="BUSINESS\nANALYTICS",
        poster_sub="Microsoft Power BI \u00b7 Microsoft Fabric",
        poster_cta="FREE CONSULTATION",
        headline="\U0001F4CA A BI team, on subscription",
        description="Power BI / Fabric \u00b7 your tenant",
        primary=(
            "You know roughly how last month went. Roughly.\n\n"
            "The data already exists \u2014 in the CRM, the ad accounts, the warehouse "
            "export, somebody's spreadsheet. It has never been put in one place "
            "that updates itself.\n\n"
            "We are a dedicated BI team that builds that place in Power BI and "
            "Microsoft Fabric, on your own Microsoft accounts.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="02-4u-price",
        framework="4U", icp="CEO / CFO",
        theme="gradient", device="laptop", sources="ring", dash="finance",
        poster_kicker="NOT A FREELANCER. NOT A LICENCE.",
        poster_hero="A BI TEAM FOR\n$1,990 / MONTH",
        poster_sub="Modelling, dashboards, integrations and the upkeep after.",
        poster_cta="START 14-DAY TRIAL",
        headline="\U0001F4B6 $1,990/mo for a BI team",
        description="14-day trial \u00b7 $0 today",
        primary=(
            "Not a contractor who disappears mid-project. Not a dashboard tool you "
            "still have to operate yourself.\n\n"
            "A dedicated business intelligence team on subscription: data "
            "modelling, dashboards, integrations and the maintenance afterwards.\n\n"
            f"{PRICE}, or {ONCE} for a single task. Power BI and Microsoft Fabric, "
            "built on your own accounts.\n\n"
            f"{TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="03-pas-manual",
        framework="PAS", icp="Operations / finance",
        theme="light", device="phone", sources="rows", dash="ops",
        poster_kicker="MONDAY, 09:04",
        poster_hero="STOP REBUILDING\nTHAT REPORT",
        poster_sub="Export, pivot, paste, send. Every week. By hand.",
        poster_cta="FREE CONSULTATION",
        headline="\U0001F634 Still rebuilding that report?",
        description="Automate the whole thing",
        primary=(
            "Download the export. Fix the columns. Rebuild the pivot. Paste it into "
            "the deck. Send it. Do it again next Monday.\n\n"
            "That is data entry with a senior salary attached \u2014 and the week the "
            "person doing it is away, the business goes quiet.\n\n"
            "We rebuild it once, properly, in Power BI / Fabric. After that it "
            "refreshes on its own.\n\n"
            f"A full BI team for {PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="04-bab-tabs",
        framework="BAB", icp="SMB owner",
        theme="gradient", device="laptop", sources="ring", dash="sales",
        poster_kicker="BEFORE \u2192 AFTER",
        poster_hero="TWELVE TABS.\nONE BOARD.",
        poster_sub="Sales \u00b7 advertising \u00b7 stock \u00b7 cash \u00b7 people",
        poster_cta="SEE HOW IT WORKS",
        headline="\U0001F5C2\uFE0F 12 tabs \u2192 one board",
        description="Everything in one view",
        primary=(
            "Before: a workbook per department, four versions of the same number, "
            "and an argument every time someone opens one.\n\n"
            "After: a single live board \u2014 sales, advertising, stock, cash, people "
            "\u2014 that everyone reads the same way.\n\n"
            "The bridge is a BI team that connects your sources and keeps the model "
            "honest. Power BI / Fabric, on your accounts.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="05-fab-tenant",
        framework="FAB", icp="IT / security-conscious",
        theme="dark", device="laptop", sources="ring", dash="finance",
        poster_kicker="FEATURE \u2192 BENEFIT",
        poster_hero="ON YOUR\nOWN TENANT",
        poster_sub="Your Microsoft accounts. Your data. Your model.",
        poster_cta="FREE CONSULTATION",
        headline="\U0001F512 Your data stays on your accounts",
        description="Power BI / Fabric \u00b7 your tenant",
        primary=(
            "The feature: we work inside your own Microsoft tenant, with guest "
            "access through Entra ID. No shared passwords, ever.\n\n"
            "The advantage: your data never moves to an agency server, and the "
            "semantic model belongs to you.\n\n"
            "The benefit: if we ever part ways, everything keeps running and "
            "nothing has to be rebuilt.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="06-pppp-trial",
        framework="PPPP", icp="All",
        theme="light", device="phone", sources="rows", dash="ops",
        poster_kicker="PUSH",
        poster_hero="14 DAYS.\n$0 TODAY.",
        poster_sub="Judge the first dashboard, not the pitch.",
        poster_cta="START FREE TRIAL",
        headline="\U0001F193 14 days. $0 today",
        description="Pause anytime",
        primary=(
            "Picture the Monday where the board is already built and nobody stayed "
            "late for it.\n\n"
            "The promise: a dedicated BI team on subscription, working in Power BI "
            "and Microsoft Fabric on your own accounts.\n\n"
            "The proof: start the trial and judge the first dashboard.\n\n"
            f"{TRIAL}. Then {PRICE}. {PAUSE}."
        ),
    ),

    dict(
        id="07-pas-numbers",
        framework="PAS", icp="E-commerce / D2C",
        theme="gradient", device="phone", sources="ring", dash="ecom",
        poster_kicker="THREE TOOLS, THREE ANSWERS",
        poster_hero="27. 61. 44.\nPICK ONE.",
        poster_sub="Your store, Meta and Google disagree about the same week.",
        poster_cta="GET ONE NUMBER",
        headline="\U0001F92F Three tools. Three revenue numbers",
        description="One source of truth",
        primary=(
            "Your store says 27 orders. Meta claims 61 conversions. Google claims "
            "44. The agency deck says something else again.\n\n"
            "You are not short of data. You are short of one number you can take "
            "into a meeting without a caveat.\n\n"
            "We connect your store, ad accounts, CRM and stock into one live Power "
            "BI model on your own tenant \u2014 blended ROAS, real CAC, stock that "
            "does not run out mid-campaign.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),

    dict(
        id="08-4u-hire",
        framework="4U", icp="CEO / COO",
        theme="dark", device="laptop", sources="rows", dash="sales",
        poster_kicker="USEFUL",
        poster_hero="DON'T HIRE A\nBI DEPARTMENT",
        poster_sub="Subscribe to one. Pause it any month.",
        poster_cta="SEE PRICING",
        headline="\U0001F4BC Don't hire a BI department",
        description="Subscribe to one instead",
        primary=(
            "An in-house BI function is not one hire. It is an analyst, an "
            "engineer, someone who owns the model, and a manager for all three \u2014 "
            "plus the months before any of them ship anything.\n\n"
            "Subscribing gets you the same output on an invoice you can pause.\n\n"
            "Power BI and Microsoft Fabric, built on your own Microsoft accounts.\n\n"
            f"{PRICE}. {TRIAL}. {PAUSE}."
        ),
    ),
]
