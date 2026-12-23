# EU / Eurozone targeting

## Which "Europe" to buy

Meta offers a `worldgroup` value **`europe`** (all of Europe, ~50 countries incl. non-EU) and a
country-group **`eea`**. Neither is what you want for a $15/day B2B test: they pull in low-CPM
markets that drain budget on cheap, unqualified clicks.

Buy a **named country list**, tiered by what a BI subscription at $1,990/mo can actually close.

### Tier 1 — buy first (highest ARPU, Power BI penetration, English-tolerant)

```
DE  Germany          NL  Netherlands      SE  Sweden
AT  Austria          BE  Belgium          DK  Denmark
CH  Switzerland*     IE  Ireland          FI  Finland
                     LU  Luxembourg       NO  Norway*
```

\* CH and NO are not EU/eurozone. Keep them if the brief is "Europe"; drop them if the brief is
strictly "eurozone".

**Strict eurozone list** (20 members, use when the brief says єврозона):
`AT BE HR CY EE FI FR DE GR IE IT LV LT LU MT NL PT SK SI ES`

### Tier 2 — add once Tier 1 has a winning creative

```
FR  France      IT  Italy      ES  Spain      PT  Portugal
PL  Poland      CZ  Czechia    EE  Estonia    LT  Lithuania
```

France, Italy and Spain convert noticeably worse on **English** creative. Only add them with
localised copy, or accept a higher CPL.

### Do not buy on a test budget

Romania, Bulgaria, Greece, Croatia, Hungary, Slovakia, Cyprus, Malta, Latvia, Slovenia — cheap CPM
pulls delivery there and starves Tier 1. Exclude explicitly if you use a broad group.

---

## Recommended targeting spec (Tier 1, English)

```json
{
  "geo_locations": {
    "countries": ["DE","NL","AT","CH","BE","SE","DK","IE","FI","NO","LU"],
    "location_types": ["home", "recent"]
  },
  "age_min": 28,
  "age_max": 60,
  "locales": [6, 24],
  "targeting_automation": { "advantage_audience": 1 },
  "publisher_platforms": ["facebook", "instagram"],
  "facebook_positions": ["feed", "video_feeds", "story", "instream_video", "marketplace"],
  "instagram_positions": ["stream", "story", "reels", "explore"],
  "device_platforms": ["mobile", "desktop"]
}
```

Notes on each choice:

- **`location_types: ["home","recent"]`** — excludes travellers. Business decision-makers on
  holiday in Spain should not count as Spanish traffic.
- **`age_min: 28`** — below 28 almost nobody signs a $1,990/mo contract. This one change
  typically cuts CPL by a third on B2B.
- **`locales: [6, 24]`** — English (UK) and English (US). This is the lever that makes English
  creative work in DE/NL/SE: it targets people whose Facebook interface language is English, who
  are disproportionately the senior, international, tech-literate segment you want.
- **`advantage_audience: 1`** — let Meta expand beyond the interest set. At low budget, hard
  interest walls starve delivery. Keep age and geo as the real constraints.
- **Placements** — leave broad. Manual placement exclusion at $15/day removes auction liquidity
  and raises CPM. Audience Network is the one worth excluding if quality is poor after 2 weeks.

---

## Language and creative

| Market | Creative language | Note |
|---|---|---|
| DE, NL, SE, DK, FI, NO, IE, CH, AT, BE, LU | **English** | Works. Business English is the default in these markets. |
| FR, IT, ES, PT | Local | English CPL runs 1.5–2× higher. Translate or skip. |
| PL, CZ, EE, LT | English OK | Tech/agency buyers read English fine. |

Keep **one language per ad set**. Mixed-language ad sets confuse delivery and make results
unreadable.

---

## Compliance in the EU

- **GDPR / consent.** The pixel fires only after consent on kpiboard.io. Expect 20–40 % event loss
  versus clicks; this is normal and is why CAPI matters.
- **Conversions API.** Strongly recommended before scaling past $50/day. The dataset
  (`1455970695151297`) already shows server events firing — verify with `ads_get_dataset_quality`.
- **Lead forms in the EU** must carry a privacy policy URL. kpiboard.io needs one linked in the
  form or the form is rejected.
- **DSA transparency.** EU ads show the payer. The Business must have verified business details.
- **Currency.** The account bills in USD while the audience is in EUR markets. Reported CPM/CPL are
  USD; when comparing to EUR benchmarks, convert.

---

## CPM expectations (EU, B2B audience, English)

| Market | Typical CPM | Note |
|---|---|---|
| CH, NO, DK, SE | $18–30 | Expensive, high intent |
| DE, NL, AT, IE, FI, BE | $12–22 | The sweet spot |
| FR, IT, ES | $8–15 | Cheaper, worse English conversion |
| PL, CZ, Baltics | $4–9 | Cheap clicks, long sales cycle |

If the campaign's blended CPM comes back under $8 on a Tier 1 list, delivery has drifted into the
cheap end — check the country breakdown with `breakdowns: ["country"]`.
