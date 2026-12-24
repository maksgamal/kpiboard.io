"""Swap the invented Microsoft marks in the meta-ai-v4 posters for the official ones.

The v4 pack is AI-generated raster art, so the marks are painted into the pixels.
For each one we erase its rectangle with a Coons patch built from the four
surrounding edges - that follows the local gradient instead of flattening it -
and draw the official Power BI and Fabric SVGs in the cleared space.

Nothing else in the artwork is touched. Run from this folder:  python relogo.py
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, "..", "meta-ai-v4"))
MARKS = os.path.normpath(os.path.join(HERE, "marks"))
OUT = HERE

# box = the rectangle the fake mark occupies, measured against the local
# background; kind = what replaces it.
SPEC = {
    # file: [(box the fake mark occupies, what replaces it, erase padding)]
    "v4-01-feed-aida-excel.jpg":      [((729,  75, 980, 188), "pair",    .05)],
    "v4-02-feed-pas-tabs.jpg":        [((724,  47, 975, 165), "pair",    .05)],
    "v4-03-feed-4u-price.jpg":        [((680, 136, 891, 234), "pair",    .05)],
    "v4-05-feed-fab-stack.jpg":       [((153, 224, 897, 626), "pair",    .05)],
    "v4-06-feed-trial-zero.jpg":      [((385, 655, 630, 760), "pair",    .06)],
    # the captions "Power BI" / "Fabric" sit just below: keep the erase tight
    "v4-07-tall-aida-silos.jpg":      [((608,  44, 805, 132), "pair",    .04)],
    "v4-08-tall-pas-ads.jpg":         [((205, 270, 660, 505), "pair",    .05)],
    "v4-09-tall-4u-hire.jpg":         [((126, 430, 784, 752), "pair",    .04)],
    "v4-10-tall-compare-hire.jpg":    [((572,  78, 829, 208), "pair",    .02)],
    "v4-11-tall-data-yours.jpg":      [((601,  39, 832, 145), "pair",    .05)],
    # a Meta tile had no business being in this ad at all
    "v4-12-tall-pause.jpg":           [((582, 173, 705, 296), "fabric",  .06)],
    "v4-13-reels-stop-reporting.jpg": [((39,  700, 170, 844), "powerbi", .05),
                                       ((552, 701, 686, 844), "fabric",  .05)],
    "v4-14-reels-ugc-excel.jpg":      [((419, 263, 573, 336), "pair",    .05)],
    "v4-16-shorts-price-team.jpg":    [((52,  632, 360, 783), "pair",    .05)],
    "v4-17-stories-three-cards.jpg":  [((459, 348, 675, 473), "pair",    .04),
                                       ((458, 558, 675, 678), "pair",    .04),
                                       ((457, 771, 675, 883), "pair",    .04)],
    # three tiles become the two real marks
    "v4-18-reels-kinetic-ceo.jpg":    [((114, 805, 615, 956), "pair",    .05)],
    "v4-19-reels-realtime.jpg":       [((34,  449, 159, 563), "powerbi", .05),
                                       ((548, 436, 685, 563), "fabric",  .05)],
    "v4-20-shorts-stop-hiring.jpg":   [((152, 412, 577, 618), "pair",    .05)],
}
# v4-04 and v4-15 carry the motif only inside a drawn dashboard, as one tile
# among many. Repainting it there would mean repainting the illustration, so
# those two are copied through untouched.
PASSTHROUGH = ["v4-04-feed-bab-split.jpg", "v4-15-reels-pain-solution.jpg"]


def coons_fill(a, box):
    """Erase box by interpolating the four edges just outside it."""
    x0, y0, x1, y1 = box
    H, W = a.shape[:2]
    xa, xb = max(0, x0 - 1), min(W - 1, x1)
    ya, yb = max(0, y0 - 1), min(H - 1, y1)
    w, h = x1 - x0, y1 - y0
    top = a[ya, x0:x1].astype(np.float64)          # (w,3)
    bot = a[yb, x0:x1].astype(np.float64)
    lft = a[y0:y1, xa].astype(np.float64)          # (h,3)
    rgt = a[y0:y1, xb].astype(np.float64)
    u = np.linspace(0, 1, w)[None, :, None]
    v = np.linspace(0, 1, h)[:, None, None]
    horiz = (1 - u) * lft[:, None, :] + u * rgt[:, None, :]
    vert = (1 - v) * top[None, :, :] + v * bot[None, :, :]
    c00, c10 = a[ya, xa].astype(np.float64), a[ya, xb].astype(np.float64)
    c01, c11 = a[yb, xa].astype(np.float64), a[yb, xb].astype(np.float64)
    corners = ((1 - u) * (1 - v) * c00 + u * (1 - v) * c10
               + (1 - u) * v * c01 + u * v * c11)
    a[y0:y1, x0:x1] = np.clip(horiz + vert - corners, 0, 255).astype(np.uint8)


def grow(box, size, frac, floor=8):
    """Pad the erase rectangle so its edges land on clean background."""
    x0, y0, x1, y1 = box
    W, H = size
    px = max(floor, int((x1 - x0) * frac))
    py = max(floor, int((y1 - y0) * frac))
    return (max(0, x0 - px), max(0, y0 - py), min(W, x1 + px), min(H, y1 + py))


def place(img, box, kind, pb, fa):
    """Draw the official mark(s) centred in box."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    marks = {"pair": [pb, fa], "powerbi": [pb], "fabric": [fa]}[kind]
    h = bh * 0.92
    gap = h * 0.20
    def total(h):
        return sum(h * m.width / m.height for m in marks) + gap * (len(marks) - 1)
    if total(h) > bw * 0.96:
        h *= bw * 0.96 / total(h)
        gap = h * 0.20
    sized = [m.resize((max(1, int(round(h * m.width / m.height))), int(round(h))),
                      Image.LANCZOS) for m in marks]
    span = sum(m.width for m in sized) + gap * (len(sized) - 1)
    x = x0 + (bw - span) / 2.0
    y = y0 + (bh - h) / 2.0
    for m in sized:
        img.alpha_composite(m, (int(round(x)), int(round(y))))
        x += m.width + gap


def main():
    pb = Image.open(os.path.join(MARKS, "powerbi.png")).convert("RGBA")
    fa = Image.open(os.path.join(MARKS, "fabric.png")).convert("RGBA")
    n = 0
    for name, jobs in sorted(SPEC.items()):
        im = Image.open(os.path.join(SRC, name)).convert("RGB")
        a = np.array(im)
        for box, _, pad in jobs:
            coons_fill(a, grow(box, im.size, pad))
        img = Image.fromarray(a).convert("RGBA")
        for box, kind, _ in jobs:
            place(img, box, kind, pb, fa)
        img.convert("RGB").save(os.path.join(OUT, name), quality=94, subsampling=0)
        n += 1
        print(f"  {name}  {len(jobs)} mark slot(s)")
    for name in PASSTHROUGH:
        Image.open(os.path.join(SRC, name)).convert("RGB").save(
            os.path.join(OUT, name), quality=94, subsampling=0)
        print(f"  {name}  untouched")
    print(f"\n{n} relogoed, {len(PASSTHROUGH)} copied through")


if __name__ == "__main__":
    main()
