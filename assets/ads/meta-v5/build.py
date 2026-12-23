# -*- coding: utf-8 -*-
"""Render the KPI-BOARD Meta ads v5 pack.

HTML/CSS -> Chromium -> JPG, so typography and the real Microsoft marks stay sharp.

    python build.py            # all 25 concepts x 3 formats
    python build.py ecom-pain  # one concept, all formats

Output: <id>-<format>.jpg next to this file, plus copy-deck.html and copy.json.
"""
from __future__ import annotations

import json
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


# --------------------------------------------------------------------------- css


def css(fmt: str, accent: str) -> str:
    tall = fmt == "9x16"
    # 9:16 needs Meta's safe zones kept clear: ~14% top, ~20% bottom.
    safe_top = "13%" if tall else "0%"
    safe_bot = "17%" if tall else "0%"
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
.compare-hero{{font-size:6.2vw}}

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
.duo-hero{{font-size:6vw}}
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
    dash = furl(SRC / "screen-meta.png")
    return f"""<div class="ad dark">
<div class="glow"></div>
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <h1 class="hero">{c['image_hero']}</h1>
  <span class="rule"></span>
  <p class="sub">{c['image_sub']}</p>
</main>
<div class="strip"><img src="{dash}"></div>
{cta_row()}
</div>"""


SHEET = """
<div class="sheet">
  <div class="tabs">Revenue_FINAL_v7_USE_THIS<s>|</s>Ads_export<s>|</s>CRM_dump<s>|</s>Copy of Copy of P&amp;L</div>
  <table>
    <tr><th style="width:13%">Date</th><th style="width:12%">Source</th>
        <th style="width:15%">Campaign</th><th style="width:11%">Spend</th>
        <th style="width:10%">Clicks</th><th style="width:10%">Leads</th>
        <th style="width:14%">Revenue</th><th style="width:15%">Notes</th></tr>
    <tr><td>2026-12-01</td><td>Meta</td><td>TOFU_all</td><td class="err">#REF!</td>
        <td>120</td><td class="err">?</td><td>see tab 4</td><td>wrong pixel</td></tr>
    <tr><td>2026-12-01</td><td>Google</td><td>PMax EU</td><td>1 840</td>
        <td class="err">???</td><td>12</td><td class="err">#DIV/0!</td><td>dup leads</td></tr>
    <tr><td>2026-12-02</td><td>Shopify</td><td>&ndash;</td><td>&ndash;</td>
        <td>&ndash;</td><td>&ndash;</td><td>18 440</td><td>csv export 2</td></tr>
    <tr><td>2026-12-02</td><td>Sheets</td><td>manual</td><td>paste</td>
        <td>paste</td><td>paste</td><td>DONT TOUCH</td><td>vlookup broke</td></tr>
    <tr><td>2026-12-03</td><td>Meta</td><td>retarget</td><td>612</td>
        <td>88</td><td class="err">?</td><td>ask Ira</td><td>missing UTM</td></tr>
  </table>
  <div class="note"><b>Which number is real??</b>
    CRM says 40 leads<br>Sheets says 27<br>Ads says 61<br><br>Need this for Monday</div>
</div>"""


def tpl_split(c, fmt) -> str:
    dash = furl(SRC / "screen-meta.png")
    return f"""<div class="ad dark">
{brand_row()}
<main style="gap:1.8vw">
  <div class="midband">
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero split-hero" style="margin-top:1.4vw">{c['image_hero']}</h1>
  </div>
  <div class="split">
    <div class="panel before"><span class="tag">Before</span>{SHEET}</div>
    <div class="panel after"><span class="tag">After</span><img src="{dash}"></div>
  </div>
  <p class="sub" style="font-size:2.1vw;max-width:100%">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_compare(c, fmt) -> str:
    return f"""<div class="ad paper">
{brand_row()}
<main>
  <div>
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero compare-hero" style="margin-top:1.6vw">{c['image_hero']}</h1>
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
    dash = furl(SRC / "screen-google.png")
    return f"""<div class="ad dark">
<div class="glow"></div>
{brand_row()}
<main>
  <div>
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero device-hero" style="margin-top:1.5vw">{c['image_hero']}</h1>
  </div>
  <div class="browser">
    <div class="bar"><u></u><u></u><u></u>
      <span class="url">app.powerbi.com &middot; your tenant</span></div>
    <img src="{dash}">
  </div>
  <div class="chips">
    <span class="chip on">Your tenant</span>
    <span class="chip on">Row-level security</span>
    <span class="chip">You own the model</span>
  </div>
  <p class="sub" style="font-size:2.15vw;max-width:100%">{c['image_sub']}</p>
</main>
{cta_row()}
</div>"""


def tpl_stat(c, fmt) -> str:
    dash = furl(SRC / "screen-meta.png")
    return f"""<div class="ad dark">
<div class="glow"></div>
{brand_row()}
<main>
  <span class="kicker">{c['kicker']}</span>
  <div class="stat">{c.get('image_stat','48h')}</div>
  <h1 class="hero stat-hero">{c['image_hero']}</h1>
  <p class="sub">{c['image_sub']}</p>
</main>
<div class="strip"><img src="{dash}"></div>
{cta_row()}
</div>"""


def tpl_duo(c, fmt) -> str:
    return f"""<div class="ad paper">
{brand_row()}
<main>
  <div>
    <span class="kicker">{c['kicker']}</span>
    <h1 class="hero duo-hero" style="margin-top:1.6vw">{c['image_hero']}</h1>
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
