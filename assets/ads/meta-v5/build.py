# -*- coding: utf-8 -*-
"""Render the KPI-BOARD Meta ads v5 pack.

HTML/CSS -> Chromium -> JPG, so typography and the real Microsoft marks stay sharp.

    python build.py            # all 25 concepts x 3 formats
    python build.py ecom-pain  # one concept, all formats

Output: <id>-<format>.jpg next to this file, plus copy-deck.html and copy.json.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from concepts import CONCEPTS, ICPS, ANGLES

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
BUILD = ROOT / "_build"
BUILD.mkdir(exist_ok=True)

FORMATS = {
    "1x1": (1080, 1080),
    "4x5": (1080, 1350),
    "9x16": (1080, 1920),
}

INK = "#0A0E13"
PAPER = "#F6F3EA"
YELLOW = "#FFCA3A"


def furl(p: Path) -> str:
    return p.resolve().as_uri()



# --------------------------------------------------------------------------- art

def art_band(seed: str, density: int = 20) -> str:
    """A drift of tilted spreadsheets, drawn in CSS.

    Deterministic per concept, so a re-render is stable. This is what replaces
    the dashboard screenshot: the thing the headline is arguing with, as
    texture - never a product shot competing with the words.
    """
    rnd = random.Random(seed)
    cols = 5
    rows = -(-density // cols)          # ceil
    slots = [(c, r) for r in range(rows) for c in range(cols)]
    if len(slots) > density:            # drop spares at random, never a whole corner
        slots = rnd.sample(slots, density)
    rnd.shuffle(slots)                  # jitter the stacking order, not the cover
    out = []
    for col, row in slots:
        # a jittered grid, so the band has no holes and no clumps
        x = -10 + col * (112 / cols) + rnd.uniform(-4.5, 4.5)
        y = -8 + row * (92 / rows) + rnd.uniform(-4, 4)
        rot = rnd.uniform(-12, 12)
        w = rnd.uniform(14, 27)
        h = w * rnd.uniform(.60, .82)
        gc = rnd.randint(4, 6)
        gr = rnd.randint(4, 6)
        cells = []
        for r in range(gr):
            for c in range(gc):
                if r == 0 or c == 0:
                    cells.append('<u class="h"></u>')
                elif rnd.random() < .09:
                    cells.append('<u class="e"><s></s></u>')
                elif rnd.random() < .58:
                    cells.append(f'<u><s style="width:{rnd.uniform(36, 88):.0f}%"></s></u>')
                else:
                    cells.append("<u></u>")
        out.append(
            f'<b style="left:{x:.1f}%;top:{y:.1f}%;width:{w:.1f}vw;'
            f'height:{h:.1f}vw;transform:rotate({rot:.1f}deg)"><i></i>'
            f'<div class="grid" style="grid-template-columns:repeat({gc},1fr);'
            f'grid-template-rows:repeat({gr},1fr)">{"".join(cells)}</div></b>'
        )
    return '<div class="art">' + "".join(out) + "</div>"


def caps(text: str) -> str:
    """*word* inside a hero becomes an accent-coloured run."""
    parts = text.split("*")
    return "".join(p if i % 2 == 0 else f"<em>{p}</em>" for i, p in enumerate(parts))


# --------------------------------------------------------------------------- css


def css(fmt: str, accent: str) -> str:
    tall = fmt == "9x16"
    # 9:16 needs Meta's safe zones kept clear: ~14% top, ~20% bottom.
    safe_top = "13%" if tall else "0%"
    safe_bot = "17%" if tall else "0%"
    art_h = {"1x1": "46%", "4x5": "50%", "9x16": "34%"}[fmt]
    return f"""
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden}}
body{{
  font-family:'Inter',system-ui,sans-serif;
  -webkit-font-smoothing:antialiased;
  text-rendering:geometricPrecision;
}}
.ad{{
  position:relative;width:100%;height:100%;overflow:hidden;
  display:flex;flex-direction:column;
  --accent:{accent};
  --pad:6.2vw;
  padding:calc(var(--pad) + {safe_top}) var(--pad) calc(var(--pad) + {safe_bot});
}}
.ad.dark{{background:{INK};color:#fff}}
.ad.paper{{background:{PAPER};color:{INK}}}

/* ---- brand row ---- */
.brand{{display:flex;align-items:center;justify-content:space-between;gap:2vw;flex:0 0 auto}}
.lockup{{display:flex;align-items:center;gap:1.5vw}}
.bars{{display:flex;align-items:flex-end;gap:.52vw;height:4.4vw}}
.bars i{{display:block;width:1.15vw;border-radius:.18vw}}
.bars i:nth-child(1){{height:72%;background:#FFC83D}}
.bars i:nth-child(2){{height:60%;background:#FFD97A}}
.bars i:nth-child(3){{height:46%;background:#F2456A}}
.bars i:nth-child(4){{height:100%;background:#0ED8A5}}
.bars i:nth-child(5){{height:88%;background:#0ED8A5}}
.wordmark{{font-weight:800;font-size:3.35vw;letter-spacing:-.045em}}
.ad.dark .wordmark{{color:#fff}}
.ad.paper .wordmark{{color:{INK}}}

.stack{{display:flex;align-items:center;gap:1.15vw;
        background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);
        border-radius:99vw;padding:1vw 1.7vw}}
.ad.paper .stack{{background:rgba(10,14,19,.05);border-color:rgba(10,14,19,.1)}}
.stack .lab{{
  font-size:1.12vw;font-weight:700;letter-spacing:.15em;text-transform:uppercase;
  opacity:.5;line-height:1.15;text-align:right;white-space:nowrap;
}}
.stack img{{height:3.5vw;width:auto;display:block}}
.stack .pbi{{height:3.9vw}}
.stack .div{{width:1px;height:3vw;background:currentColor;opacity:.18}}

/* ---- shared type ---- */
.kicker{{
  display:inline-flex;align-items:center;gap:.9vw;
  font-size:1.65vw;font-weight:800;letter-spacing:.14em;text-transform:uppercase;
  color:var(--accent);
}}
.kicker::before{{content:'';width:2.6vw;height:.42vw;background:var(--accent);border-radius:.3vw}}
.hero{{
  font-weight:800;letter-spacing:-.042em;line-height:1.06;
  white-space:pre-line;font-size:8.4vw;padding-bottom:.12em;
}}
.sub{{font-size:2.5vw;font-weight:500;line-height:1.32;opacity:.68;max-width:78%}}
.ad.paper .sub{{opacity:.62}}

main{{flex:1 1 auto;display:flex;flex-direction:column;justify-content:center;
     gap:2.6vw;min-height:0;padding:3vw 0}}

/* ---- cta ---- */
.cta{{display:flex;align-items:center;gap:2vw;flex:0 0 auto}}
.pill{{
  background:{YELLOW};color:{INK};font-weight:800;font-size:2.35vw;
  padding:1.65vw 3.4vw;border-radius:99vw;white-space:nowrap;letter-spacing:-.01em;
}}
.terms{{font-size:1.72vw;font-weight:500;line-height:1.35;opacity:.55}}

/* ---- quote (pain) ---- */
.glow{{
  position:absolute;width:85vw;height:85vw;border-radius:50%;
  background:var(--accent);filter:blur(28vw);opacity:.17;
  top:-28vw;right:-32vw;pointer-events:none;
}}
.rule{{width:14vw;height:.7vw;background:var(--accent);border-radius:1vw}}
.strip{{
  position:relative;height:21vw;border-radius:1.6vw;overflow:hidden;flex:0 0 auto;
  border:1px solid rgba(255,255,255,.14);margin-bottom:3vw;
}}
.strip img{{width:100%;height:100%;object-fit:cover;object-position:50% 18%;
            filter:saturate(1.02) contrast(1.02)}}
.strip::after{{content:'';position:absolute;inset:0;
  background:linear-gradient(to bottom,rgba(10,14,19,0) 30%,rgba(10,14,19,.92) 100%)}}

/* ---- split (before / after) ---- */
.split{{display:flex;flex-direction:column;gap:1.4vw;flex:1 1 auto;min-height:0}}
.panel{{position:relative;flex:1 1 0;border-radius:1.8vw;overflow:hidden;min-height:0}}
.panel img{{width:100%;height:100%;object-fit:cover;object-position:50% 12%;display:block}}
.panel.before img{{filter:grayscale(.72) contrast(1.05) brightness(.85);object-position:0 0}}
.panel.before::after{{content:'';position:absolute;inset:0;background:#F2456A;opacity:.17}}

/* the "before" panel, drawn rather than screenshotted */
.sheet{{position:relative;width:100%;height:100%;background:#fff;overflow:hidden;
       font-family:'Inter',sans-serif;color:#202124}}
.sheet .tabs{{display:flex;align-items:center;gap:1.2vw;background:#188038;color:#fff;
             padding:.85vw 1.4vw;font-size:1.28vw;font-weight:600;white-space:nowrap}}
.sheet .tabs s{{opacity:.6;text-decoration:none;font-weight:500}}
.sheet table{{width:100%;border-collapse:collapse;font-size:1.22vw;table-layout:fixed}}
.sheet td,.sheet th{{border:1px solid #E3E5E8;padding:.5vw .7vw;text-align:left;
                    overflow:hidden;white-space:nowrap;text-overflow:ellipsis}}
.sheet th{{background:#F1F3F4;font-weight:700;font-size:1.18vw}}
.sheet .err{{color:#D93025;font-weight:700}}
.sheet .note{{position:absolute;right:2vw;top:5.6vw;width:23vw;background:#FFF8C5;
             border:1px solid #E6DA8A;border-radius:.5vw;padding:1.3vw 1.5vw;
             font-size:1.3vw;line-height:1.45;box-shadow:0 1vw 2.4vw rgba(0,0,0,.14);
             transform:rotate(-1.4deg)}}
.sheet .note b{{display:block;margin-bottom:.5vw;font-size:1.38vw}}
.panel.before .sheet{{filter:grayscale(.25) contrast(1.02)}}
.panel.after{{border:.28vw solid var(--accent)}}
.tag{{
  position:absolute;left:1.5vw;bottom:1.5vw;z-index:2;
  font-size:1.45vw;font-weight:800;letter-spacing:.16em;text-transform:uppercase;
  padding:.75vw 1.6vw;border-radius:99vw;background:rgba(10,14,19,.82);color:#fff;
  backdrop-filter:blur(6px);
}}
.panel.after .tag{{background:var(--accent);color:{INK}}}
.midband{{flex:0 0 auto;padding:.4vw 0 .2vw}}
.split-hero{{font-size:6.6vw}}

/* ---- compare (price) ---- */
.cards{{display:flex;gap:1.8vw;flex:0 0 auto}}
.card{{
  flex:1 1 0;border-radius:2vw;padding:2.8vw 2.4vw;
  display:flex;flex-direction:column;gap:1.1vw;
}}
.card.old{{background:rgba(10,14,19,.055);border:1px solid rgba(10,14,19,.12)}}
.ad.dark .card.old{{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.12)}}
.card.new{{background:{INK};color:#fff;border:.3vw solid var(--accent)}}
.card h4{{font-size:1.6vw;font-weight:800;letter-spacing:.13em;text-transform:uppercase;opacity:.5}}
.card .big{{font-size:5.6vw;font-weight:800;letter-spacing:-.045em;line-height:1}}
.card.new .big{{color:var(--accent)}}
.card .per{{font-size:1.75vw;font-weight:600;opacity:.55;margin-top:-.5vw}}
.card ul{{list-style:none;display:flex;flex-direction:column;gap:.72vw;margin-top:.6vw}}
.card li{{font-size:1.72vw;font-weight:500;line-height:1.3;opacity:.78;
         padding-left:2.2vw;position:relative}}
.card li::before{{content:'';position:absolute;left:0;top:.62vw;width:1.1vw;height:1.1vw;
                 border-radius:50%;background:currentColor;opacity:.3}}
.card.new li::before{{background:var(--accent);opacity:1}}
.card.old li{{text-decoration:line-through;text-decoration-thickness:.1vw;opacity:.5}}
.compare-hero{{font-size:6.2vw;line-height:.96}}

/* ---- device (ownership) ---- */
.browser{{
  border-radius:1.6vw;overflow:hidden;background:#11161d;flex:0 0 auto;
  box-shadow:0 3vw 7vw rgba(0,0,0,.5);border:1px solid rgba(255,255,255,.12);
}}
.ad.paper .browser{{box-shadow:0 2.4vw 6vw rgba(10,14,19,.22);border-color:rgba(10,14,19,.1)}}
.bar{{display:flex;align-items:center;gap:.8vw;padding:1.1vw 1.4vw;background:#1A212B}}
.bar u{{width:1.05vw;height:1.05vw;border-radius:50%;background:#394455;display:block}}
.bar .url{{
  margin-left:1vw;flex:1;background:#0E131A;border-radius:99vw;padding:.72vw 1.6vw;
  font-size:1.35vw;color:#8C98A8;font-weight:500;
}}
.browser img{{width:100%;display:block;height:30vw;object-fit:cover;object-position:50% 12%}}
.chips{{display:flex;gap:1vw;flex-wrap:wrap;flex:0 0 auto}}
.chip{{
  font-size:1.72vw;font-weight:700;padding:1.1vw 2.1vw;border-radius:99vw;
  border:1px solid currentColor;opacity:.55;
}}
.chip.on{{opacity:1;color:var(--accent);border-color:var(--accent)}}
.device-hero{{font-size:6.4vw}}

/* ---- stat (speed) ---- */
.stat{{font-weight:800;font-size:23vw;line-height:.86;letter-spacing:-.06em;color:var(--accent)}}
.stat-hero{{font-size:5.6vw;font-weight:700;opacity:.92}}

/* ---- poster: the headline is the creative ---- */
.hero.cap{{
  white-space:pre;text-transform:uppercase;font-weight:900;font-size:12.6vw;
  line-height:.93;letter-spacing:-.048em;padding-bottom:.06em;
}}
.hero.cap em{{font-style:normal;color:var(--accent)}}
.ad.paper .hero.cap em{{color:#D62B52}}
.tall .hero.cap{{font-size:13.4vw}}
.poster main{{justify-content:center;gap:2.2vw;padding:3.4vw 0}}
.poster.band main{{padding-bottom:calc({art_h} - 6vw)}}
.tall.poster main{{gap:3vw}}
.tall.poster.band main{{padding-bottom:calc({art_h} - 2vw)}}
.poster .sub{{max-width:84%;font-weight:600;opacity:.75}}
.poster .cta{{position:relative;z-index:3}}
.poster .brand{{position:relative;z-index:3}}
.poster main{{position:relative;z-index:2}}

/* the textured band that replaces the screenshot */
.art{{position:absolute;left:0;right:0;bottom:0;height:{art_h};z-index:1;overflow:hidden}}
.art b{{position:absolute;display:flex;flex-direction:column;background:#fff;
       border-radius:.55vw;overflow:hidden;box-shadow:0 1.4vw 3.4vw rgba(0,0,0,.34)}}
.art b i{{flex:0 0 1.5vw;background:#0F9D58}}
.art .grid{{flex:1;display:grid}}
.art .grid u{{border-right:1px solid #E3E8ED;border-bottom:1px solid #E3E8ED;
             display:flex;align-items:center;padding:0 .22vw;text-decoration:none}}
.art .grid u.h{{background:#EDF1F5}}
.art .grid u.e{{background:#FBDCDC}}
.art .grid s{{display:block;width:62%;height:.24vw;border-radius:.2vw;
             background:#A9B5C3;text-decoration:none}}
.art .grid u.e s{{width:70%;background:#D93B33}}
.art::after{{content:'';position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(to bottom,{INK} 0%,rgba(10,14,19,.16) 28%,
             rgba(10,14,19,.55) 62%,rgba(10,14,19,.93) 86%,{INK} 100%)}}
.ad.paper .art::after{{background:linear-gradient(to bottom,{PAPER} 0%,
  rgba(246,243,234,.14) 20%,rgba(246,243,234,.52) 66%,
  rgba(246,243,234,.9) 88%,{PAPER} 100%)}}
.ad.paper .art b{{box-shadow:0 1vw 2.6vw rgba(10,14,19,.20)}}
.ad.paper .art .grid u{{border-color:#D3DAE2}}
/* 9:16 puts the CTA far above the frame bottom - fade the band out before it */
.tall .art::after{{background:linear-gradient(to bottom,{INK} 0%,rgba(10,14,19,.14) 20%,
  rgba(10,14,19,.50) 42%,rgba(10,14,19,.95) 60%,{INK} 70%)}}
.tall.paper .art::after{{background:linear-gradient(to bottom,{PAPER} 0%,
  rgba(246,243,234,.12) 20%,rgba(246,243,234,.48) 42%,
  rgba(246,243,234,.95) 60%,{PAPER} 70%)}}

.poster .chips{{position:relative;z-index:3;margin-top:.6vw}}
.poster .stat{{font-size:26vw;line-height:.84}}
.tall.poster .stat{{font-size:30vw}}

/* ---- duo (two products) ---- */
.cards.duo .card{{gap:.75vw}}
.card.plan{{background:{INK};color:#fff;border:.3vw solid var(--accent)}}
.card.once{{background:rgba(10,14,19,.055);border:1px solid rgba(10,14,19,.14)}}
.ad.dark .card.once{{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.14)}}
.card .was{{font-size:2vw;font-weight:600;opacity:.45;text-decoration:line-through;
           text-decoration-thickness:.1vw;margin-bottom:-.3vw}}
.card.plan .big{{color:var(--accent)}}
.cards.duo .big{{font-size:5vw}}
.cards.duo .big em{{font-style:normal;font-size:2.1vw;font-weight:700;opacity:.65;
                   letter-spacing:0;margin-left:.15em}}
.cards.duo .per{{font-size:1.6vw;font-weight:600;opacity:.6;margin-top:0}}
.cards.duo li{{font-size:1.62vw;opacity:.82}}
.card.plan li::before{{background:var(--accent);opacity:1}}
.duo-hero{{font-size:6vw;line-height:.96}}
.tall .duo-hero{{font-size:7vw}}
.tall .cards.duo .big{{font-size:5.6vw}}
.tall .cards.duo li{{font-size:1.9vw}}

/* ---- 9:16 scale-up ---- */
.tall main{{gap:3.6vw}}
.tall .hero{{font-size:9.6vw}}
.tall .split-hero{{font-size:7.4vw}}
.tall .device-hero,.tall .compare-hero{{font-size:7.2vw}}
.tall .stat-hero{{font-size:6.2vw}}
.tall .stat{{font-size:27vw}}
.tall .sub{{font-size:2.9vw}}
.tall .strip{{height:30vw}}
.tall .browser img{{height:44vw}}
.tall .kicker{{font-size:1.95vw}}
.tall .pill{{font-size:2.7vw}}
.tall .terms{{font-size:2vw}}
.tall .card .big{{font-size:6.4vw}}
.tall .card li{{font-size:2vw}}
.tall .chip{{font-size:2vw}}
"""


# ------------------------------------------------------------------- templates


def brand_row() -> str:
    pbi = furl(SRC / "powerbi.svg")
    fab = furl(SRC / "fabric.svg")
    return f"""
<header class="brand">
  <div class="lockup">
    <span class="bars"><i></i><i></i><i></i><i></i><i></i></span>
    <span class="wordmark">KPI BOARD</span>
  </div>
  <div class="stack">
    <span class="lab">Built<br>in</span>
    <img class="pbi" src="{pbi}" alt="Power BI">
    <span class="div"></span>
    <img src="{fab}" alt="Microsoft Fabric">
  </div>
</header>"""


def cta_row(variant: str = "trial") -> str:
    if variant == "duo":
        return """
<footer class="cta">
  <span class="pill">Pick your lane</span>
  <span class="terms">$1,990/mo &middot; $0 due today &middot; pause anytime<br>or $259 once, no subscription</span>
</footer>"""
    label = "Start 14-day trial" if variant == "trial" else "See how it works"
    return f"""
<footer class="cta">
  <span class="pill">{label}</span>
  <span class="terms">$1,990/mo &middot; $0 due today<br>Pause or cancel anytime</span>
</footer>"""


def tpl_quote(c, fmt) -> str:
    """Pain. The headline is the whole creative."""
    return f"""<div class="ad dark poster band">
<div class="glow"></div>
{art_band(c['id'])}
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <h1 class="hero cap">{caps(c['image_hero'])}</h1>
  <p class="sub">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_split(c, fmt) -> str:
    """Before / after, told in words rather than two screenshots."""
    return f"""<div class="ad paper poster band">
{art_band(c['id'], density=24)}
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <h1 class="hero cap">{caps(c['image_hero'])}</h1>
  <p class="sub">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_compare(c, fmt) -> str:
    return f"""<div class="ad paper">
{brand_row()}
<main>
  <div>
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero cap compare-hero" style="margin-top:1.4vw">{caps(c['image_hero'])}</h1>
  </div>
  <div class="cards">
    <div class="card old">
      <h4>In-house team</h4>
      <div class="big">$30,000</div>
      <div class="per">per month</div>
      <ul>
        <li>BI developer</li><li>ETL engineer</li>
        <li>Project manager</li><li>Sysadmin + overhead</li>
        <li>2&ndash;3 months to hire</li>
      </ul>
    </div>
    <div class="card new">
      <h4>KPI-BOARD</h4>
      <div class="big">$1,990</div>
      <div class="per">per month</div>
      <ul>
        <li>The same four roles</li><li>Unlimited dashboards</li>
        <li>Unlimited revisions</li><li>48h average delivery</li>
        <li>Live in week one</li>
      </ul>
    </div>
  </div>
  <p class="sub" style="max-width:100%">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_device(c, fmt) -> str:
    """Ownership. No browser chrome, no screenshot - a claim and three proofs."""
    return f"""<div class="ad dark poster">
<div class="glow"></div>
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <h1 class="hero cap">{caps(c['image_hero'])}</h1>
  <div class="chips">
    <span class="chip on">Your tenant</span>
    <span class="chip">Row-level security</span>
    <span class="chip">You own the model</span>
  </div>
  <p class="sub">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_stat(c, fmt) -> str:
    """Speed. One number, big enough to stop a thumb."""
    return f"""<div class="ad dark poster band">
<div class="glow"></div>
{art_band(c['id'], density=15)}
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <div class="stat">{c['image_stat']}</div>
  <h1 class="hero cap" style="font-size:6.6vw">{caps(c['image_hero'])}</h1>
  <p class="sub">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""

def tpl_duo(c, fmt) -> str:
    return f"""<div class="ad paper">
{brand_row()}
<main>
  <div>
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero cap duo-hero" style="margin-top:1.4vw">{caps(c['image_hero'])}</h1>
  </div>
  <div class="cards duo">
    <div class="card plan">
      <h4>BI team subscription</h4>
      <div class="was">$2,995</div>
      <div class="big">$1,990<em>/mo</em></div>
      <div class="per">14-day trial &middot; $0 due today</div>
      <ul>
        <li>Unlimited dashboards</li>
        <li>Unlimited backlog, one active request</li>
        <li>Unlimited revisions, sources, users</li>
        <li>48h average delivery</li>
        <li>Pause or cancel anytime</li>
      </ul>
    </div>
    <div class="card once">
      <h4>One-off task</h4>
      <div class="was">$390</div>
      <div class="big">$259<em> once</em></div>
      <div class="per">One time &middot; no subscription</div>
      <ul>
        <li>1 report or dashboard</li>
        <li>Typical 5&ndash;7 day delivery</li>
        <li>Unlimited revisions</li>
        <li>Up to 5 data sources</li>
        <li>No monthly commitment</li>
      </ul>
    </div>
  </div>
  <p class="sub" style="max-width:100%">{c['image_sub']}</p>
</main>
{cta_row("duo")}
</div>"""


TEMPLATES = {
    "quote": tpl_quote,
    "split": tpl_split,
    "compare": tpl_compare,
    "device": tpl_device,
    "stat": tpl_stat,
    "duo": tpl_duo,
}

FIT_JS = """
(() => {
  const fit = (el, min) => {
    if (!el) return;
    let size = parseFloat(getComputedStyle(el).fontSize);
    const room = () => {
      const p = el.parentElement;
      const ad = document.querySelector('.ad');
      return p.scrollHeight <= p.clientHeight + 1 &&
             ad.scrollHeight <= ad.clientHeight + 2 &&
             el.scrollWidth <= el.clientWidth + 1;
    };
    let guard = 0;
    while (!room() && size > min && guard++ < 120) {
      size -= 1.5;
      el.style.fontSize = size + 'px';
    }
  };
  document.querySelectorAll('.hero').forEach(el => fit(el, 22));
  document.querySelectorAll('.stat').forEach(el => fit(el, 40));
  // last resort: shrink the whole main block
  const m = document.querySelector('main');
  let g = 0;
  while (m && m.scrollHeight > m.clientHeight + 1 && g++ < 40) {
    document.querySelectorAll('.sub,.card li,.chip,.terms').forEach(e => {
      const s = parseFloat(getComputedStyle(e).fontSize);
      e.style.fontSize = (s - 1) + 'px';
    });
  }
  const ad = document.querySelector('.ad');
  return ad.scrollHeight <= ad.clientHeight + 2;
})();
"""


def page_html(c, fmt) -> str:
    body = TEMPLATES[c["template"]](c, fmt)
    if fmt == "9x16":
        body = body.replace('class="ad ', 'class="ad tall ', 1)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=block" rel="stylesheet">
<style>{css(fmt, c['accent'])}</style></head><body>{body}</body></html>"""


def build(only: str | None = None) -> None:
    todo = [c for c in CONCEPTS if only is None or c["id"] == only]
    if not todo:
        sys.exit(f"no concept matching {only!r}")

    overflow = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for c in todo:
            for fmt, (w, h) in FORMATS.items():
                html = page_html(c, fmt)
                tmp = BUILD / f"{c['id']}-{fmt}.html"
                tmp.write_text(html, encoding="utf-8")
                page = browser.new_page(viewport={"width": w, "height": h},
                                        device_scale_factor=1)
                page.goto(tmp.as_uri())
                page.wait_for_function("document.fonts.ready.then(()=>true)")
                page.wait_for_timeout(180)
                ok = page.evaluate(FIT_JS)
                if not ok:
                    overflow.append(f"{c['id']}-{fmt}")
                out = ROOT / f"{c['id']}-{fmt}.jpg"
                page.screenshot(path=str(out), type="jpeg", quality=92)
                page.close()
                print(f"  {out.name}")
        browser.close()

    if only is None:
        write_copy()
    if overflow:
        print("\nOVERFLOW:", ", ".join(overflow))
    print(f"\n{len(todo)} concepts x {len(FORMATS)} formats = {len(todo)*len(FORMATS)} files")


# --------------------------------------------------------------------- copy out


def write_copy() -> None:
    payload = [
        {k: c[k] for k in
         ("id", "icp", "icp_label", "angle", "framework", "template",
          "headline", "primary", "description")}
        for c in CONCEPTS
    ]
    (ROOT / "copy.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    rows = []
    for c in CONCEPTS:
        primary = c["primary"].replace("\n", "<br>")
        rows.append(f"""
<article data-icp="{c['icp']}" data-angle="{c['angle']}">
  <div class="shots">
    <img src="{c['id']}-1x1.jpg" alt="1:1">
    <img src="{c['id']}-4x5.jpg" alt="4:5">
    <img src="{c['id']}-9x16.jpg" alt="9:16">
  </div>
  <div class="body">
    <div class="tags">
      <span class="tag icp">{c['icp_label']}</span>
      <span class="tag">{ANGLES[c['angle']]['label']}</span>
      <span class="tag">{c['framework']}</span>
      <span class="tag mono">{c['id']}</span>
    </div>
    <dl>
      <dt>Primary text</dt><dd>{primary}</dd>
      <dt>Headline <span class="len">{len(c['headline'])} ch</span></dt><dd class="hl">{c['headline']}</dd>
      <dt>Description <span class="len">{len(c['description'])} ch</span></dt><dd>{c['description']}</dd>
      <dt>Destination</dt><dd class="mono">https://www.kpiboard.io/</dd>
    </dl>
  </div>
</article>""")

    filters = "".join(
        f'<button data-f="{k}">{v["label"]}</button>' for k, v in ICPS.items())
    afilters = "".join(
        f'<button data-a="{k}">{v["label"]}</button>' for k, v in ANGLES.items())

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>KPI-BOARD &mdash; Meta ads v5 copy deck</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--ink:#0A0E13;--paper:#F6F3EA;--y:#FFCA3A}}
*{{box-sizing:border-box}}
body{{font-family:Inter,system-ui,sans-serif;margin:0;background:#0A0E13;color:#E8EAED}}
header{{padding:36px 32px 28px;border-bottom:3px solid var(--y);background:#11161d}}
h1{{margin:0 0 10px;font-size:1.5rem;letter-spacing:-.02em}}
.note{{max-width:900px;color:#9AA4B2;line-height:1.55;font-size:.92rem}}
.note b{{color:#E8EAED}}
.bar{{display:flex;gap:8px;flex-wrap:wrap;padding:18px 32px;background:#11161d;
     position:sticky;top:0;z-index:5;border-bottom:1px solid #222a35}}
.bar button{{background:#1A212B;color:#9AA4B2;border:1px solid #2A3341;border-radius:99px;
            padding:7px 16px;font:inherit;font-size:.82rem;font-weight:600;cursor:pointer}}
.bar button:hover{{color:#fff}}
.bar button.on{{background:var(--y);color:#0A0E13;border-color:var(--y)}}
.bar .sep{{width:1px;background:#2A3341;margin:0 6px}}
main{{display:flex;flex-direction:column;gap:22px;padding:24px 32px 60px}}
article{{background:#11161d;border:1px solid #222a35;border-radius:18px;overflow:hidden;
        display:grid;grid-template-columns:minmax(380px,1fr) 1.15fr}}
@media(max-width:1100px){{article{{grid-template-columns:1fr}}}}
.shots{{display:flex;gap:8px;padding:16px;background:#0D1218;align-items:flex-start}}
.shots img{{width:calc((100% - 16px)/3);border-radius:8px;border:1px solid #222a35;
           cursor:zoom-in;transition:transform .15s}}
.shots img:hover{{transform:scale(1.02)}}
.body{{padding:20px 22px 24px}}
.tags{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}}
.tag{{font-size:.68rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase;
     padding:4px 10px;border-radius:99px;background:#1A212B;color:#9AA4B2}}
.tag.icp{{background:var(--y);color:#0A0E13}}
.tag.mono,.mono{{font-family:ui-monospace,Menlo,Consolas,monospace;text-transform:none;letter-spacing:0}}
dl{{margin:0}}
dt{{color:var(--y);font-weight:700;font-size:.72rem;letter-spacing:.09em;
   text-transform:uppercase;margin-top:14px}}
dt:first-child{{margin-top:0}}
.len{{color:#5B6675;font-weight:600;letter-spacing:0;text-transform:none}}
dd{{margin:5px 0 0;color:#C9D1DB;font-size:.88rem;line-height:1.5}}
dd.hl{{font-size:1.02rem;font-weight:700;color:#fff}}
dialog{{border:0;background:transparent;max-width:96vw;max-height:96vh;padding:0}}
dialog::backdrop{{background:rgba(5,8,11,.92)}}
dialog img{{max-width:96vw;max-height:96vh;border-radius:10px;display:block}}
</style></head><body>
<header>
  <h1>Meta ads v5 &mdash; 25 concepts &times; 3 formats</h1>
  <p class="note">
    <b>5 ICPs &times; 5 angles.</b> Each row is one concept, rendered 1:1 / 4:5 / 9:16 from the same
    HTML so type stays sharp at every size. Official Microsoft <b>Power BI</b> and <b>Fabric</b>
    marks, used as a small &ldquo;built in&rdquo; stack badge only.<br>
    Offer facts are fixed across the pack: <b>$1,990/mo &middot; 14-day trial, $0 due today &middot;
    pause anytime</b>. Copy below is paste-ready for Ads Manager.
  </p>
</header>
<div class="bar">
  <button data-f="all" class="on">All ICPs</button>{filters}
  <span class="sep"></span>
  <button data-a="all" class="on">All angles</button>{afilters}
</div>
<main>{''.join(rows)}</main>
<dialog id="lb"><img></dialog>
<script>
const arts=[...document.querySelectorAll('article')];
let fIcp='all', fAng='all';
const apply=()=>arts.forEach(a=>{{
  const ok=(fIcp==='all'||a.dataset.icp===fIcp)&&(fAng==='all'||a.dataset.angle===fAng);
  a.style.display=ok?'':'none';
}});
document.querySelectorAll('.bar button').forEach(b=>b.onclick=()=>{{
  const grp=b.dataset.f!==undefined?'f':'a';
  document.querySelectorAll(`.bar button[data-${{grp}}]`).forEach(x=>x.classList.remove('on'));
  b.classList.add('on');
  if(grp==='f') fIcp=b.dataset.f; else fAng=b.dataset.a;
  apply();
}});
const lb=document.getElementById('lb');
document.querySelectorAll('.shots img').forEach(i=>i.onclick=()=>{{
  lb.querySelector('img').src=i.src; lb.showModal();
}});
lb.onclick=()=>lb.close();
</script>
</body></html>"""
    (ROOT / "copy-deck.html").write_text(html, encoding="utf-8")
    print("  copy-deck.html + copy.json")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
