#!/usr/bin/env python3
"""Make public/og.png — deterministic 1200x630 share card for Bistroquette de Goguette.
Lane make_og.py lineage (ampersand 2026-11-30): PIL draws the real headline; geometry
asserts guarantee the headline fits and no line crosses the bottom margin; ink-ratio
guard blocks an under-filled card. Georgia serif per site design. Identity matches the
site: wine-bar wall gradient, mosaic checker band, brass rules, italic e-acute watermark.
Run: python3 make_og.py  -> public/og.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")

W, H = 1200, 630
WALL_DEEP = (15, 24, 29)     # #0f181d
WALL_END = (36, 53, 61)      # #24353d
BRASS = (178, 143, 82)       # #b28f52
BORDEAUX = (111, 43, 53)     # #6f2b35
CREAM = (242, 236, 221)      # #f2ecdd
MIST = (207, 200, 182)       # #cfc8b6
MOS_LIGHT = (245, 241, 230)
MOS_DARK = (20, 24, 26)

SERIF = ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
         "/System/Library/Fonts/Supplemental/Georgia.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]
SERIF_IT = ["/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"] + SERIF
SANS = ["/System/Library/Fonts/SFNSDisplay.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf"]

def load(paths, size, italic=False):
    ps = (SERIF_IT if italic else []) + list(paths)
    for p in ps:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()

img = Image.new("RGB", (W, H), WALL_DEEP)
d = ImageDraw.Draw(img)

def grad(y):
    t = y / H
    return tuple(int(WALL_DEEP[i] + (WALL_END[i] - WALL_DEEP[i]) * t) for i in range(3))
for y in range(H):
    d.line([(0, y), (W, y)], fill=grad(y))

# giant italic e-acute watermark, right side, low-alpha brass (the site's hero motif)
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
f_wm = load(SERIF, 430, italic=True)
od.text((W - 330, -70), "\u00e9", font=f_wm, fill=BRASS + (46,))
img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
d = ImageDraw.Draw(img)

# brass top rule; bottom mosaic checker band + bordeaux band + brass edge
d.rectangle([0, 0, W, 6], fill=BRASS)
cell = 24
mos_h = 40
mos_y = H - 6 - mos_h
for x in range(0, W, cell):
    d.rectangle([x, mos_y, x + cell - 1, mos_y + cell - 1], fill=MOS_LIGHT)
    d.rectangle([x + cell, mos_y + cell, x + cell * 2 - 1, mos_y + cell * 2 - 1], fill=MOS_LIGHT)
d.rectangle([0, mos_y - 32, W, mos_y - 1], fill=BORDEAUX)
d.rectangle([0, H - 6, W, H], fill=BRASS)

MARGIN = 72

def fit(font_size, text, max_w, serif=True, italic=False):
    f = load(SERIF if serif else SANS, font_size, italic=italic) if serif else load(SANS, font_size)
    bbox = d.textbbox((0, 0), text, font=f)
    return bbox[2] - bbox[0] <= max_w

# kicker
kicker = "HIDDEN WINE BAR \u00b7 SANTA ROSA, CALIFORNIA"
f_kick = load(SANS, 24)
kb = d.textbbox((0, 0), kicker, font=f_kick)
assert (kb[2] - kb[0]) <= W - 2 * MARGIN, "kicker too wide"
y = 72
d.text((MARGIN, y), kicker, font=f_kick, fill=BRASS)
y += (kb[3] - kb[1]) + 32

# headline: "Bistroquette" cream + " de Goguette" brass italic on one line
head_a, head_b = "Bistroquette", "de Goguette"
size = 112
while size > 40 and not fit(size, head_a + " " + head_b, W - 2 * MARGIN):
    size -= 2
f_a = load(SERIF, size)
ab = d.textbbox((0, 0), head_a, font=f_a)
aw, ah = ab[2] - ab[0], ab[3] - ab[1]
f_b = load(SERIF, size, italic=True)
bb = d.textbbox((0, 0), head_b, font=f_b)
bw = bb[2] - bb[0]
assert aw + 14 + bw <= W - 2 * MARGIN, f"headline too wide {aw + 14 + bw}"
d.text((MARGIN, y), head_a, font=f_a, fill=CREAM)
d.text((MARGIN + aw + 14, y), head_b, font=f_b, fill=BRASS)
y += ah + 22

# tagline (serif italic)
tagline = "Twenty-odd seats behind the bakery. No sign on the door."
size2 = 40
while size2 > 24 and not fit(size2, tagline, W - 2 * MARGIN, serif=True, italic=True):
    size2 -= 2
f_tag = load(SERIF, size2, italic=True)
tb = d.textbbox((0, 0), tagline, font=f_tag)
d.text((MARGIN, y), tagline, font=f_tag, fill=MIST)
y += (tb[3] - tb[1]) + 42

# bistro motif: brass double rule (the two rules flanking the room)
py0 = y + 4
d.rectangle([MARGIN, py0, MARGIN + 300, py0 + 4], fill=BRASS)
d.rectangle([MARGIN, py0 + 10, MARGIN + 300, py0 + 14], fill=BRASS)

meta = "Opened October 22, 2026 \u00b7 59 Montgomery Drive \u00b7 Wed\u2013Sat 1:30\u20139"
f_met = load(SANS, 26)
mb = d.textbbox((0, 0), meta, font=f_met)
assert (mb[2] - mb[0]) <= W - 2 * MARGIN, "meta line too wide"
d.text((MARGIN, py0 + 34), meta, font=f_met, fill=CREAM)
max_ink_y = py0 + 34 + (mb[3] - mb[1])

band_txt = "info@goguettebread.com"
f_band = load(SANS, 25)
bb2 = d.textbbox((0, 0), band_txt, font=f_band)
bw2 = bb2[2] - bb2[0]
bx = (W - bw2) // 2
bt, be = mos_y - 32, mos_y - 1
th = bb2[3] - bb2[1]
by = bt + ((be - bt) - th) // 2 - bb2[1]
gt, gb = by + bb2[1], by + bb2[3]
assert gt > bt + 1 and gb < be - 1, f"band text overflow {gt}..{gb} in {bt}..{be}"
d.text((bx, by), band_txt, font=f_band, fill=CREAM)

assert max_ink_y < mos_y - 96, f"copy crosses the bottom band zone ({max_ink_y})"

# ink-ratio guard: card must carry meaningful light ink, not a near-blank wall
light = 0
total = 0
for yy in range(0, H, 6):
    for xx in range(0, W, 6):
        px = img.getpixel((xx, yy))
        total += 1
        if sum(px) > 330:
            light += 1
ratio = light / total
assert ratio > 0.010, f"card too empty: light-ink ratio {ratio:.4f}"

img.save(OUT, "PNG")
print("WROTE", OUT, os.path.getsize(OUT), "bytes; light ratio", round(ratio, 4),
      "| copy ends at y", max_ink_y, "| band zone starts", mos_y - 26)
