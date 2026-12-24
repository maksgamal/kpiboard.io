# -*- coding: utf-8 -*-
"""Render the KPI-BOARD Meta ads v6 pack.

House creative style: wordmark lock-up, one loud headline, a device showing a
dashboard, a ring of data sources, a large rounded CTA pill.

    python build.py              # 8 concepts x 3 formats
    python build.py 02-4u-price  # one concept, all formats

Dashboards are drawn in CSS with generic demo figures. They are deliberately not
screenshots of client data. Data sources are text chips, not third-party logos.

Output: <id>-<format>.jpg next to this file, plus copy-deck.html.
"""
from __future__ import annotations

import base64
import html
import json
import random
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from concepts import CONCEPTS, FRAMEWORKS, SOURCES

ROOT = Path(__file__).resolve().parent
MARKS = ROOT / "marks"

FORMATS = {
    "1x1": (1080, 1080),
    "4x5": (1080, 1350),
    "9x16": (1080, 1920),
}

YELLOW = "#FFCA3A"
LIME = "#C8F531"
MINT = "#06D6A0"
INK = "#2D2D2D"


def data_uri(p: Path) -> str:
    mime = "image/svg+xml" if p.suffix == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


LOGO = data_uri(MARKS / "kpiboard-logo.svg")
PBI = data_uri(MARKS / "powerbi.png")
FABRIC = data_uri(MARKS / "fabric.png")


# ---------------------------------------------------------------- dashboards

def _tile(label: str, value: str, delta: str, up: bool) -> str:
    arrow = "\u25b2" if up else "\u25bc"
    cls = "up" if up else "dn"
    return (
        f'<div class="kpi"><span class="kl">{label}</span>'
        f'<span class="kv">{value}</span>'
        f'<span class="kd {cls}">{arrow} {delta}</span></div>'
    )


def _bars(rnd: random.Random, n: int, colors: list[str]) -> str:
    out = []
    for i in range(n):
        h = rnd.uniform(18, 100)
        c = colors[i % len(colors)]
        out.append(f'<u style="height:{h:.0f}%;background:{c}"></u>')
    return f'<div class="bars">{"".join(out)}</div>'


def _line(rnd: random.Random, n: int = 22) -> str:
    pts = []
    y = rnd.uniform(40, 60)
    for i in range(n):
        y = max(8, min(92, y + rnd.uniform(-16, 18)))
        pts.append(f"{i / (n - 1) * 100:.1f},{100 - y:.1f}")
    d = " ".join(pts)
    return (
        '<svg class="spark" viewBox="0 0 100 100" preserveAspectRatio="none">'
        f'<polyline points="{d}" fill="none" stroke="#2F7BF6" stroke-width="2.5"'
        ' vector-effect="non-scaling-stroke" stroke-linejoin="round"/>'
        f'<polygon points="0,100 {d} 100,100" fill="rgba(47,123,246,.12)"/></svg>'
    )


def _donut(rnd: random.Random, colors: list[str]) -> str:
    segs, acc = [], 0.0
    vals = [rnd.uniform(1, 4) for _ in colors]
    tot = sum(vals)
    for c, v in zip(colors, vals):
        frac = v / tot * 100
        segs.append(f"{c} {acc:.1f}% {acc + frac:.1f}%")
        acc += frac
    return (
        '<div class="donut" style="background:conic-gradient('
        + ",".join(segs)
        + ')"><i></i></div>'
    )


DASH_SPECS = {
    "sales": dict(
        title="Sales performance",
        tiles=[("Revenue", "1 108 799", "12.4%", True),
               ("Orders", "3 268", "8.1%", True),
               ("Avg order", "339", "2.3%", False),
               ("Margin", "32.5%", "4.6%", True)],
        palette=["#2F7BF6", "#19B36B", "#F5A623", "#E8537A"],
    ),
    "finance": dict(
        title="Finance & cash flow",
        tiles=[("Cash in", "845 210", "6.9%", True),
               ("Cash out", "612 004", "3.2%", False),
               ("Net profit", "233 206", "14.8%", True),
               ("Runway", "9.4 mo", "1.1", True)],
        palette=["#1F4FD8", "#06D6A0", "#FFCA3A", "#8B6CFF"],
    ),
    "ops": dict(
        title="Operations overview",
        tiles=[("On time", "94.2%", "2.0%", True),
               ("Backlog", "127", "11.5%", False),
               ("Cycle time", "3.8 d", "0.4", True),
               ("Utilisation", "81%", "5.2%", True)],
        palette=["#2F7BF6", "#FF8A3D", "#19B36B", "#9AA4B2"],
    ),
    "ecom": dict(
        title="E-commerce blended",
        tiles=[("Blended ROAS", "3.41", "0.28", True),
               ("CAC", "28.60", "4.10", True),
               ("Sessions", "184 220", "9.7%", True),
               ("Conv. rate", "2.9%", "0.3%", True)],
        palette=["#E8537A", "#2F7BF6", "#19B36B", "#FFCA3A"],
    ),
}


def dashboard(kind: str, seed: str, compact: bool = False) -> str:
    spec = DASH_SPECS[kind]
    rnd = random.Random(seed)
    pal = spec["palette"]
    tiles = "".join(_tile(*t) for t in spec["tiles"])
    if compact:
        body = (
            f'<div class="panel wide">{_line(rnd)}</div>'
            f'<div class="panel">{_bars(rnd, 7, pal)}</div>'
        )
    else:
        body = (
            f'<div class="panel wide">{_line(rnd)}</div>'
            f'<div class="panel">{_donut(rnd, pal)}</div>'
            f'<div class="panel">{_bars(rnd, 9, pal)}</div>'
            f'<div class="panel wide">{_bars(rnd, 14, pal)}</div>'
        )
    return (
        '<div class="dash">'
        f'<div class="dhead"><b>{spec["title"]}</b><span>Jan 1 \u2013 Mar 31 \u00b7 demo data</span></div>'
        f'<div class="kpis">{tiles}</div>'
        f'<div class="panels{" compact" if compact else ""}">{body}</div>'
        "</div>"
    )


# ------------------------------------------------------------------- devices

def device(kind: str, dash_kind: str, seed: str) -> str:
    if kind == "phone":
        return (
            '<div class="dev phone"><div class="screen">'
            + dashboard(dash_kind, seed, compact=True)
            + '</div><i class="notch"></i></div>'
        )
    return (
        '<div class="dev laptop"><div class="lid"><div class="screen">'
        + dashboard(dash_kind, seed)
        + '</div></div><div class="base"><i></i></div></div>'
    )


# ------------------------------------------------------------------- sources

def sources_ring(fmt: str) -> str:
    """Chips on two side arcs.

    The poles are left empty on purpose: a chip at the top or bottom of the
    ellipse lands on the device screen, which reads as a mistake rather than as
    the overlapping wheel in the reference creatives.
    """
    import math
    rx, ry = {"1x1": (41, 34), "4x5": (40, 37), "9x16": (38, 40)}[fmt]
    items = SOURCES if fmt != "9x16" else SOURCES[:8]
    half = len(items) // 2
    span = 36.0                      # degrees either side of horizontal
    chips = []
    for side, group in ((1, items[:half]), (-1, items[half:])):
        n = max(1, len(group))
        for i, s in enumerate(group):
            t = 0.5 if n == 1 else i / (n - 1)
            deg = -span + t * (2 * span)
            a = math.radians(deg if side == 1 else 180 - deg)
            x = 50 + rx * math.cos(a)
            y = 50 + ry * math.sin(a)
            chips.append(
                f'<span class="chip" style="left:{x:.1f}%;top:{y:.1f}%">'
                f'{html.escape(s)}</span>'
            )
    return '<div class="ring">' + "".join(chips) + "</div>"


def sources_rows(fmt: str) -> str:
    items = SOURCES[:4] if fmt == "9x16" else SOURCES[:6]
    chips = "".join(f'<span class="chip flat">{html.escape(s)}</span>' for s in items)
    return f'<div class="rows">{chips}</div>'


# ----------------------------------------------------------------------- css

def css(fmt: str, theme: str) -> str:
    tall = fmt == "9x16"
    safe_top = "9%" if tall else "0%"
    safe_bot = "13%" if tall else "0%"

    if theme == "gradient":
        bg = (
            "background:linear-gradient(145deg,#3B6FE0 0%,#6C5BD4 42%,"
            "#B84FC4 72%,#E0568F 100%);"
        )
        fg, kick, sub = "#FFFFFF", "rgba(255,255,255,.82)", "rgba(255,255,255,.90)"
        cta_bg, cta_fg = "#6C5BD4", "#FFFFFF"
        hero_wrap = "pill"
        logo_filter = "none"
        chip_bg, chip_fg = "rgba(255,255,255,.94)", "#2D2D2D"
    elif theme == "light":
        bg = "background:#F2F3F5;"
        fg, kick, sub = "#1B46D8", "#6B7280", "#3C4149"
        cta_bg, cta_fg = YELLOW, "#121212"
        hero_wrap = "plain"
        logo_filter = "none"
        chip_bg, chip_fg = "#FFFFFF", "#2D2D2D"
    else:  # dark
        bg = "background:#232629;"
        fg, kick, sub = LIME, "rgba(255,255,255,.60)", "rgba(255,255,255,.88)"
        cta_bg, cta_fg = LIME, "#121212"
        hero_wrap = "plain"
        logo_filter = "invert(1) brightness(2)"
        chip_bg, chip_fg = "rgba(255,255,255,.95)", "#2D2D2D"

    hero_fs = {"1x1": "7.4vw", "4x5": "7.6vw", "9x16": "8.6vw"}[fmt]
    sub_fs = {"1x1": "2.5vw", "4x5": "2.6vw", "9x16": "3.0vw"}[fmt]

    return f"""
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden}}
body{{font-family:'Clash Display','PT Sans',system-ui,sans-serif;
  -webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}}

.ad{{position:relative;width:100%;height:100%;overflow:hidden;{bg}
  display:flex;flex-direction:column;align-items:center;
  padding:calc(4.6vw + {safe_top}) 4.6vw calc(4.6vw + {safe_bot});
  color:{fg};}}

/* texture + decoration -------------------------------------------------- */
.grain{{position:absolute;inset:0;opacity:.22;mix-blend-mode:overlay;
  pointer-events:none;
  background-image:url("data:image/svg+xml;utf8,\
<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'>\
<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/>\
</filter><rect width='180' height='180' filter='url(%23n)'/></svg>");
  background-size:300px 300px}}
.deco{{position:absolute;inset:0;pointer-events:none;overflow:hidden}}
.deco .arc{{position:absolute;border-radius:50%;border:2.2vw solid transparent}}
.deco .diag{{position:absolute;inset:-20%;
  background:repeating-linear-gradient(118deg,rgba(255,255,255,.045) 0 1px,
  transparent 1px 94px)}}
.deco .glow{{position:absolute;width:82vw;height:82vw;border-radius:50%;
  filter:blur(13vw);opacity:.55}}

/* lock-up --------------------------------------------------------------- */
.logo{{height:{"4.3vw" if tall else "4.0vw"};flex:none;
  filter:{logo_filter};margin-bottom:{"3.4vw" if tall else "2.6vw"}}}

.kick{{font-family:'PT Sans',sans-serif;font-weight:700;
  font-size:{"2.3vw" if tall else "2.0vw"};letter-spacing:.14em;
  color:{kick};text-transform:uppercase;margin-bottom:1.5vw;text-align:center}}

.hero{{font-weight:700;font-size:{hero_fs};line-height:1.04;
  letter-spacing:-.004em;word-spacing:.07em;text-transform:uppercase;
  text-align:center;white-space:pre-line;color:{fg}}}
.hero.pill{{background:#6C5BD4;color:#fff;border-radius:3.2vw;
  padding:2.2vw 3.4vw;box-shadow:0 1.4vw 4vw rgba(0,0,0,.18)}}

.sub{{font-family:'PT Sans',sans-serif;font-weight:400;font-size:{sub_fs};
  line-height:1.34;color:{sub};text-align:center;margin-top:2.0vw;
  max-width:84%}}

/* stage ----------------------------------------------------------------- */
.stage{{position:relative;flex:1 1 auto;width:100%;min-height:0;
  display:flex;align-items:center;justify-content:center;
  margin:{"3.2vw" if tall else "2.4vw"} 0}}
.devwrap{{position:relative;height:100%;display:flex;
  align-items:center;justify-content:center;
  width:{"80%" if tall else "72%"}}}
.devwrap.inring{{width:{"46%" if tall else "56%"}}}

/* devices --------------------------------------------------------------- */
.dev{{position:relative}}
.dev.laptop{{height:100%;max-width:100%;display:flex;flex-direction:column;
  align-items:center;justify-content:center}}
.laptop .lid{{background:#15181C;border-radius:1.1vw;padding:.75vw;
  box-shadow:0 2.2vw 5vw rgba(0,0,0,.30);
  height:{"74%" if tall else "82%"};width:auto;aspect-ratio:16/10.4;
  max-width:100%}}
.laptop .screen{{width:100%;height:100%;background:#F7F8FA;
  border-radius:.55vw;overflow:hidden}}
.laptop .base{{align-self:stretch;margin:0 -7%;height:1.5vw;
  background:linear-gradient(#C9CFD6,#9BA3AD);
  border-radius:0 0 .9vw .9vw;display:flex;align-items:flex-start;
  justify-content:center}}
.laptop .base i{{width:14%;height:.42vw;background:#7E8792;border-radius:0 0 .5vw .5vw}}

.dev.phone{{height:{"86%" if tall else "100%"};aspect-ratio:9/18.6;
  max-width:100%;background:#15181C;
  border-radius:4.6vw;padding:.95vw;box-shadow:0 2.2vw 5vw rgba(0,0,0,.32)}}
.phone .screen{{width:100%;height:100%;background:#F7F8FA;
  border-radius:3.9vw;overflow:hidden}}
.phone .notch{{position:absolute;top:1.6vw;left:50%;transform:translateX(-50%);
  width:26%;height:1.5vw;background:#15181C;border-radius:1vw}}

/* dashboard ------------------------------------------------------------- */
.dash{{width:100%;height:100%;padding:1.5%;display:flex;flex-direction:column;
  gap:1.4%;font-family:'PT Sans',sans-serif;color:#1F2429;background:#F7F8FA}}
.dhead{{display:flex;justify-content:space-between;align-items:baseline;
  padding:0 .4%}}
.dhead b{{font-size:1.05vw;font-weight:700;letter-spacing:-.01em}}
.dhead span{{font-size:.68vw;color:#8A929C}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:1.2%}}
.kpi{{background:#fff;border:1px solid #E6E9ED;border-radius:.5vw;
  padding:.75vw .8vw;display:flex;flex-direction:column;gap:.12vw}}
.kl{{font-size:.62vw;color:#8A929C;text-transform:uppercase;letter-spacing:.05em}}
.kv{{font-size:1.32vw;font-weight:700;letter-spacing:-.02em}}
.kd{{font-size:.6vw;font-weight:700}}
.kd.up{{color:#19B36B}} .kd.dn{{color:#E05A5A}}
.panels{{flex:1;display:grid;grid-template-columns:repeat(3,1fr);
  grid-auto-rows:1fr;gap:1.2%;min-height:0}}
.panels.compact{{grid-template-columns:1fr}}
.panel{{background:#fff;border:1px solid #E6E9ED;border-radius:.5vw;
  padding:.7vw;display:flex;align-items:flex-end;min-height:0;overflow:hidden}}
.panel.wide{{grid-column:span 2}}
.panels.compact .panel.wide{{grid-column:span 1}}
.spark{{width:100%;height:100%}}
.bars{{width:100%;height:100%;display:flex;align-items:flex-end;gap:5%}}
.bars u{{flex:1;border-radius:.12vw .12vw 0 0}}
.donut{{width:100%;aspect-ratio:1;border-radius:50%;margin:auto;
  position:relative;max-height:100%}}
.donut i{{position:absolute;inset:27%;background:#fff;border-radius:50%}}

/* sources --------------------------------------------------------------- */
.ring{{position:absolute;inset:0;pointer-events:none;z-index:3}}
.chip{{position:absolute;transform:translate(-50%,-50%);
  background:{chip_bg};color:{chip_fg};
  font-family:'PT Sans',sans-serif;font-weight:700;
  font-size:{"1.45vw" if tall else "1.40vw"};
  padding:.6vw 1.05vw;border-radius:2vw;white-space:nowrap;
  box-shadow:0 .5vw 1.6vw rgba(0,0,0,.16)}}
.rows{{flex:none;display:flex;flex-wrap:wrap;gap:.7vw;justify-content:center;
  width:100%;max-width:100%;margin:1.8vw 0 3.4vw}}
.chip.flat{{position:static;transform:none;box-shadow:none;
  border:1px solid rgba(0,0,0,.08)}}

/* cta ------------------------------------------------------------------- */
.cta{{flex:none;display:flex;align-items:center;justify-content:center;
  gap:2vw;background:{cta_bg};color:{cta_fg};
  border-radius:99vw;padding:{"2.4vw" if tall else "2.2vw"} 4.4vw;
  max-width:100%;white-space:nowrap;
  font-weight:700;font-size:{"3.0vw" if tall else "3.0vw"};
  letter-spacing:.01em;text-transform:uppercase;
  box-shadow:0 1.2vw 3.4vw rgba(0,0,0,.22)}}
.cta .arw{{font-size:.9em;line-height:1}}
.foot{{flex:none;display:flex;align-items:center;justify-content:center;
  gap:1.6vw;margin-top:1.8vw;font-family:'PT Sans',sans-serif;
  font-size:{"1.9vw" if tall else "1.65vw"};color:{sub};font-weight:700}}
.foot img{{height:{"2.4vw" if tall else "2.1vw"}}}
"""


# ---------------------------------------------------------------------- page

def deco(theme: str) -> str:
    if theme == "light":
        return (
            '<div class="deco">'
            '<div class="arc" style="width:116vw;height:116vw;left:-8vw;bottom:-74vw;'
            'border-color:#5B3BD4;opacity:.90"></div>'
            '<div class="arc" style="width:142vw;height:142vw;left:-21vw;bottom:-92vw;'
            'border-color:#8B6CFF;opacity:.45"></div>'
            '<div class="arc" style="width:96vw;height:96vw;left:2vw;bottom:-62vw;'
            'border-color:#FFCA3A;opacity:.95;border-style:dashed"></div>'
            "</div>"
        )
    if theme == "dark":
        return (
            '<div class="deco"><div class="diag"></div>'
            f'<div class="glow" style="right:-26vw;bottom:-30vw;background:{LIME}"></div>'
            "</div>"
        )
    return '<div class="deco"></div>'


def page_html(c: dict, fmt: str) -> str:
    theme = c["theme"]
    hero_cls = "hero pill" if theme == "gradient" else "hero"
    kicker = f'<div class="kick">{html.escape(c["poster_kicker"])}</div>' if c["poster_kicker"] else ""
    ring = c["sources"] == "ring"
    src = sources_ring(fmt) if ring else ""
    rows = "" if ring else sources_rows(fmt)
    wrap_cls = "devwrap inring" if ring else "devwrap"
    grain = '<div class="grain"></div>' if theme == "gradient" else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://api.fontshare.com" crossorigin>
<link href="https://api.fontshare.com/v2/css?f[]=clash-display@600,700&display=block" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=PT+Sans:wght@400;700&display=block" rel="stylesheet">
<style>{css(fmt, theme)}</style></head><body>
<div class="ad">
  {deco(theme)}{grain}
  <img class="logo" src="{LOGO}" alt="KPI BOARD">
  {kicker}
  <div class="{hero_cls}" id="hero">{html.escape(c["poster_hero"])}</div>
  <div class="sub">{html.escape(c["poster_sub"])}</div>
  <div class="stage">
    {src}
    <div class="{wrap_cls}">{device(c["device"], c["dash"], c["id"])}</div>
  </div>
  {rows}
  <div class="cta"><span>{html.escape(c["poster_cta"])}</span><span class="arw">&rarr;</span></div>
  <div class="foot"><img src="{PBI}" alt=""><span>Power BI</span>
    <img src="{FABRIC}" alt=""><span>Microsoft Fabric</span></div>
</div>
<script>
// Shrink the hero until the whole ad fits its frame. Never grow it.
(function () {{
  var ad = document.querySelector('.ad'), hero = document.getElementById('hero');
  var fs = parseFloat(getComputedStyle(hero).fontSize);
  var guard = 0;
  while (ad.scrollHeight > ad.clientHeight + 1 && fs > 12 && guard++ < 90) {{
    fs -= 2; hero.style.fontSize = fs + 'px';
  }}
  window.__overflow = ad.scrollHeight > ad.clientHeight + 2;
}})();
</script></body></html>"""


# --------------------------------------------------------------------- build

def build(only: str | None = None) -> None:
    jobs = [c for c in CONCEPTS if only is None or c["id"] == only]
    if not jobs:
        sys.exit(f"no concept named {only!r}")
    made, bad = 0, []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for c in jobs:
            for fmt, (w, h) in FORMATS.items():
                page = browser.new_page(viewport={"width": w, "height": h},
                                        device_scale_factor=1)
                page.set_content(page_html(c, fmt), wait_until="networkidle")
                page.wait_for_timeout(350)
                if page.evaluate("window.__overflow"):
                    bad.append(f"{c['id']}-{fmt}")
                out = ROOT / f"{c['id']}-{fmt}.jpg"
                page.screenshot(path=str(out), type="jpeg", quality=92)
                page.close()
                made += 1
                print(f"  {out.name}")
        browser.close()
    print(f"\n{made} files")
    if bad:
        print("OVERFLOW: " + ", ".join(bad))


def write_copy() -> None:
    rows = []
    for c in CONCEPTS:
        body = html.escape(c["primary"]).replace("\n", "<br>")
        rows.append(f"""
<article>
  <h2>{html.escape(c['id'])}</h2>
  <p class="meta"><b>{html.escape(c['framework'])}</b> &mdash;
     {html.escape(FRAMEWORKS[c['framework']])} &middot;
     {html.escape(c['icp'])} &middot; {html.escape(c['theme'])}</p>
  <div class="shots">
    <img src="{c['id']}-1x1.jpg"><img src="{c['id']}-4x5.jpg"><img src="{c['id']}-9x16.jpg">
  </div>
  <p class="lab">Headline</p><p class="h">{html.escape(c['headline'])}</p>
  <p class="lab">Description</p><p>{html.escape(c['description'])}</p>
  <p class="lab">Primary text</p><p>{body}</p>
</article>""")
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>KPI-BOARD &mdash; Meta ads v6 copy deck</title>
<link href="https://fonts.googleapis.com/css2?family=PT+Sans:wght@400;700&display=swap" rel="stylesheet">
<style>
body{{font-family:'PT Sans',system-ui,sans-serif;margin:0;background:#17191C;color:#E8EAED;
  padding:40px;line-height:1.5}}
h1{{font-size:28px;margin:0 0 6px}}
.intro{{color:#9AA4B2;max-width:70ch;margin-bottom:34px}}
article{{border-top:1px solid #2C3036;padding:28px 0}}
h2{{font-size:19px;margin:0 0 4px;color:{YELLOW}}}
.meta{{color:#9AA4B2;font-size:13px;margin:0 0 16px}}
.shots{{display:flex;gap:12px;align-items:flex-start;margin-bottom:18px}}
.shots img{{height:300px;border-radius:8px;background:#000}}
.lab{{font-size:11px;letter-spacing:.09em;text-transform:uppercase;
  color:#6E7681;margin:14px 0 3px}}
.h{{font-size:17px;font-weight:700}}
p{{margin:0;max-width:78ch}}
</style></head><body>
<h1>KPI-BOARD &mdash; Meta ads v6</h1>
<p class="intro">Eight concepts, one per copywriting framework pass, in the house
creative style. Dashboards are drawn from generic demo figures, not client data.
Data sources appear as text chips rather than third-party logos, so the ads imply
no partnership that does not exist. Microsoft marks are used only to name the
products the work is built on.</p>
{''.join(rows)}
</body></html>"""
    (ROOT / "copy-deck.html").write_text(doc, encoding="utf-8")
    (ROOT / "copy.json").write_text(
        json.dumps(CONCEPTS, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
    write_copy()
