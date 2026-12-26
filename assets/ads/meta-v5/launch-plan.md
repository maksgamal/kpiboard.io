# KPI-BOARD | Meta | EU | $15/day — launch plan

## The problem with the campaign that is live now

`Leads KPI-BOARD | EU | ABO | eng` (`120251551537100277`) runs **$15/day across 5 ad sets**.

| | |
|---|---|
| Per ad set | $3.00/day = $21/week |
| At a $8 CPL | ~2.6 leads per ad set per week |
| Meta needs to exit learning | ~50 events per ad set per week |

Five ad sets at $3 each never exit learning, so Meta never optimises and the
five audiences never produce a readable result. The ICP split is also hidden
inside interest stacks, where you cannot see which message won — only which
interest list did.

**The fix: one ad set, the whole $15, and carry the ICPs as creatives.**
Each ad is one ICP x one angle. The winner tells you both which ICP bites and
which angle bites, on a single pooled budget that actually learns.

---

## Structure

```
Campaign   KPI-BOARD | Leads | EU | CBO | eng
           OUTCOME_LEADS · AUCTION · CBO $15.00/day · no special ad category

  Ad set   TOF | EEA | broad | A+A
           Destination  WEBSITE -> https://www.kpiboard.io/
           Goal         LANDING_PAGE_VIEWS   (see note below)
           Billing      IMPRESSIONS
           Geo          EEA country group, home + recent
           Age          28-65   Genders  all
           Languages    English (UK + US)   locales [6, 24]
           Devices      mobile AND desktop       <- the live campaign is mobile only
           Placements   Advantage+ (all)
           Audience     Advantage+ Audience on, no interest stack
           Attribution  7-day click + 1-day view   <- the live campaign uses 1-day click

    Ads    6 of the 25, one per ICP/angle (see launch-copy.md)
```

### Why LANDING_PAGE_VIEWS and not conversions

The pixel (`1455970695151297`) has no lead-event history. `OFFSITE_CONVERSIONS`
on an event Meta has never seen stalls at $15/day. The sequence is:

1. **Now** — LPV. Cheap, fast, reads creative within days, and fills the pixel
   and the retargeting pool.
2. **Once ~20 site leads/week exist** — switch the ad set to
   `OFFSITE_CONVERSIONS` on the Lead event, keep the winning creatives.
3. **Then** — add a retargeting ad set on site visitors + video viewers.

If you would rather have lead volume now and accept lower quality, the
alternative is `LEAD_GENERATION` with an instant form, which is what the live
campaign uses. That is 2-4x cheaper per lead and roughly half the show rate.

---

## Creative rotation

30 creatives cannot all run at once on $15/day — six active ads is already the
ceiling before each one starves. The rotation:

| Week | Live | Rule |
|---|---|---|
| 1 | 6 ads (round 1) | Kill any ad under 0.6% outbound CTR after 2,000 impressions |
| 2 | Winners + 4 new | Keep the top 2, bring in the next ICP/angle pair |
| 3 | Winners + 4 new | Same |
| 4 | Scale | Winner gets its own ad set; raise budget 20%/day, no more |

Round 1 deliberately covers all five ICPs and five of the six angles, so one
week tells you which ICP to go deep on.

### The two products

The `offer` angle carries both prices side by side: the **BI team subscription**
at $1,990/mo (list $2,995, 14-day trial, $0 due today, pause anytime) and the
**one-off task** at $259 (list $390, one report or dashboard, 5-7 days, up to 5
data sources, no subscription). It is the lowest-friction entry in the pack --
$259 clears on a card where $1,990/mo needs a conversation -- so it belongs in
round 1 and, on past form, should carry the cheapest cost per lead.

| # | Ad | ICP | Angle |
|---|---|---|---|
| 1 | `ecom-pain` | E-commerce owner | pain |
| 2 | `agency-pain` | Agency owner | pain |
| 3 | `cfo-price` | CFO / finance lead | price |
| 4 | `ops-proof` | Ops / COO | proof |
| 5 | `saas-own` | SaaS founder | ownership |
| 6 | `cfo-offer` | CFO / finance lead | two products |

---

## Why there is no dashboard screenshot in the pack

A screenshot of a Power BI report is the product, not the hook. At feed size it
reads as a grey rectangle with unreadable numbers, and it answers a question
nobody scrolling has asked yet. Every creative here leads with the pain in type
large enough to read at thumbnail size, and the dashboard shows up only after
the click.

The texture under the headline is a drift of tilted spreadsheets -- green tab
bar, grey header row, a few cells gone red -- drawn in CSS from a per-concept
seed, not photographed and not generated. The spreadsheet is the thing every
one of these headlines is arguing with, so it is the right texture: it carries
the mess without competing with the words, and it re-renders identically every
time. The pieces sit on a jittered grid rather than a free scatter, so no
corner of the band is ever left bare.

Templates:

| Angle | Template | What carries it |
|---|---|---|
| pain | `quote` | Caps headline on a dark poster, texture band below |
| proof | `split` | Same, on paper |
| price | `compare` | Caps headline plus the two cost cards |
| own | `device` | Caps headline plus three proof chips, no browser frame |
| speed | `stat` | One number at 26vw, then the caps line |
| offer | `duo` | Caps headline plus the two product cards |

---

## Kill / scale rules

| Signal | Action |
|---|---|
| Outbound CTR < 0.6% after 2,000 impr | Kill the ad |
| CPC > $2.00 after $20 spent | Kill the ad |
| Frequency > 2.5 in 7 days | Refresh creative, do not raise budget |
| CPL < $10 over 7 days | Keep, raise campaign budget 20% |
| Ad set still "Learning" after 7 days | Budget is too thin — consolidate, do not split |

---

## Compliance notes

- **DSA.** EEA targeting requires `dsa_beneficiary` and `dsa_payor`. Both are
  auto-filled from the ad account's business name unless set explicitly.
- **Microsoft marks.** Power BI and Fabric icons are the official Microsoft
  files, used as a small "BUILT IN" badge. Microsoft's icon terms allow the
  marks in materials that describe the products, and forbid using them to
  represent your own product. The badge sits in a corner and is never the
  subject of the creative — keep it that way.
- **No special ad category.** B2B software is not employment, housing, credit
  or politics. Setting one would silently strip the targeting.
