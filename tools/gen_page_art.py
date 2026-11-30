#!/usr/bin/env python3
"""Draw the BETA skin's four page pictures (2.3.0, the user's pictures and spec), art/page_<input|filter|output|utility>.png, each
the whole 1280 x 628 plugin area:
  * behind the banks: art/src/beta_page_bg.png (the user's betabg), scaled to cover the page and filtered to the banks' plum (plum());
  * the banks where the layout's columns are (tools/gen_layout.py COL_X_METERS / COL_X_PLAIN, COL_W, OUT_MID_W; y 10..617), each
    filled with art/src/beta_bank_bg.png (the user's betabankbg) scaled to cover it, a 1 px light border, a slight shadow on the
    inside of the border (the user) and a soft shadow outside it (as the pictures up to 2.2.8);
  * the titles in Titillium Web Bold as before (tools/gen_utility_art.py title_font: capitals 14 px tall at y 24, the same letter
    spacing and magenta), and the OUTPUT page's meter labels IN, COMP, MAX, OUT over the four meter pairs (OUT_METERS).
Up to 2.2.8 these were the user's 2026-11-09 pictures (flat purple, flat banks) with their titles repainted here.

    tools/gen_page_art.py [--check]

Deterministic.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font_path import font  # noqa: E402
import gen_layout as G  # noqa: E402
G.configure("beta")   # (2.2.1) these pictures are the BETA skin's
import gen_utility_art as U  # noqa: E402

W, H = 1280, 628
BANK_Y0, BANK_Y1 = 10, 618                       # the banks' rows (picture y): COL_Y - TOP .. + COL_H
BG_SRC = os.path.join(G.ROOT, "art", "src", "beta_page_bg.png")
BANK_SRC = os.path.join(G.ROOT, "art", "src", "beta_bank_bg.png")
BORDER = (214, 214, 214)
BG_RAMP = ((6, 2, 8), (34, 9, 42), (84, 24, 103), (160, 70, 190), (236, 190, 246))   # the background's plum: its lightness, dark .. light
BG_KEEP, BG_DIM = 0.20, 0.80                     # the user's pick (2.3.0, "medium"): 20 % of the picture's own colour, then 80 % as bright
BANK_COLOURS = ((20, 6, 25), (50, 15, 62), (84, 24, 103), (134, 39, 165))   # dark .. light: a deep plum, hue 285 (the user's pick,
                                                                            # 2.3.0: the knob's purple, 291, much darker; was indigo)
SHEEN = (104, 66)                                # the face's level at the top and at the bottom of a bank (0..255 of BANK_COLOURS)
GRAIN = 2.8                                      # the brush grain's strength
BRUSH = 14                                       # the grain smoothed over this many px along the brush
INNER_SHADOW = (5, 2, 150)                       # the shadow inside the border: offset down (px), blur (px), darkness (0..255)
OUTER_SHADOW = (3, 9, 150)                       # the shadow outside: offset down, blur, darkness
LABEL_CAP, LABEL_TOP, LABEL_REF = 10, 28, ("REDUCTION", 80)    # the OUTPUT page's meter labels (picture y)

M3 = (G.COL_X_METERS, (G.COL_W,) * 3)
PAGES = {   # page picture: (bank x, bank widths, titles); None: no title (the OUTPUT meters' bank has its labels instead)
    "page_input.png": M3 + (("STEREO", "TRANSIENT", "GATE"),),
    "page_filter.png": M3 + (("LOW-PASS", "HIGH-PASS", "DJ EQ"),),
    "page_output.png": (G.COL_X_PLAIN, (G.COL_W, G.OUT_MID_W, G.COL_W), ("COMPRESSOR", None, "MAXIMIZER")),
    "page_utility.png": M3 + (U.TITLES,),
}


def cover(src, w, h):
    """`src` scaled to cover w x h, centred, cropped."""
    k = max(w / src.width, h / src.height)
    im = src.resize((round(src.width * k + 0.4999), round(src.height * k + 0.4999)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def lut(ramp):
    """A 3 x 256 table: grey level -> the colour at that place along `ramp` (dark .. light), for Image.point on an RGB grey picture."""
    out = []
    for c in range(3):
        for v in range(256):
            t = v / 255.0 * (len(ramp) - 1)
            i = min(int(t), len(ramp) - 2)
            f = t - i
            out.append(round(ramp[i][c] + (ramp[i + 1][c] - ramp[i][c]) * f))
    return out


def plum(bg):
    """(2.3.0, the user: the background to match the banks) the picture behind the banks in plum: its lightness through BG_RAMP, BG_KEEP of
    its own colour mixed back, then BG_DIM as bright."""
    lum = bg.convert("L")
    tinted = Image.merge("RGB", (lum, lum, lum)).point(lut(BG_RAMP))
    return Image.blend(tinted, bg, BG_KEEP).point(lambda v: round(v * BG_DIM))


def label_font():
    for size in range(8, 30):
        f = ImageFont.truetype(font("TitilliumWeb-Bold.ttf"), size * U.SS)
        b = f.getbbox("H")
        if (b[3] - b[1]) / U.SS >= LABEL_CAP - 0.25:
            break
    t, w = LABEL_REF
    return f, (w * U.SS - U.text_width(f, t, 0)) / (len(t) - 1)


def words(im, x0, x1, f, sp, cap_top, items):
    """Draw each (text, centre x) on the band x0..x1 (picture y U.BAND), over what is there (drawn 4x, then shrunk, as before)."""
    bw, bh = (x1 - x0) * U.SS, (U.BAND[1] - U.BAND[0]) * U.SS
    mask = Image.new("L", (bw, bh), 0)
    d = ImageDraw.Draw(mask)
    top = (cap_top - U.BAND[0]) * U.SS - f.getbbox("H")[1]
    for t, cx in items:
        x = (cx - x0) * U.SS - U.text_width(f, t, sp) / 2
        for ch in t:
            d.text((x, top), ch, font=f, fill=255)
            x += f.getlength(ch) + sp
    mask = mask.resize((x1 - x0, U.BAND[1] - U.BAND[0]), Image.LANCZOS)
    im.paste(Image.new("RGB", mask.size, U.INK), (x0, U.BAND[0]), mask)


def brushed(tex, w, h):
    """The bank's face, w x h: the grain of the user's brushed metal (beta_bank_bg.png) in the page background's colours. Only the
    picture's fine detail is kept (its broad light and dark patches taken out), smoothed along the brush (horizontally: the
    cross-hatch's other lines fade), at GRAIN of the range; a soft light from the top (SHEEN); then coloured from BANK_COLOURS,
    dark to light, the indigos and violets of beta_page_bg.png (the user: the banks to match it)."""
    lum = cover(tex, w, h).convert("L")
    detail = ImageChops.subtract(lum, lum.filter(ImageFilter.GaussianBlur(24)), 1.0, 128)
    grain = detail.resize((max(1, w // BRUSH), h), Image.BOX).resize((w, h), Image.BICUBIC)
    fine = detail.filter(ImageFilter.GaussianBlur(0.6))
    grain = Image.blend(grain, fine, 0.25)
    val = Image.new("L", (w, h))
    gp, vp = grain.load(), val.load()
    for y in range(h):
        light = SHEEN[0] + (SHEEN[1] - SHEEN[0]) * y / (h - 1)
        for x in range(w):
            vp[x, y] = max(0, min(255, round(light + GRAIN * (gp[x, y] - 128))))
    return Image.merge("RGB", (val, val, val)).point(lut(BANK_COLOURS))


def bank(x, w, tex):
    """One bank, w x (BANK_Y1 - BANK_Y0): the brushed face, the shadow inside its border, the border."""
    h = BANK_Y1 - BANK_Y0
    im = brushed(tex, w, h)
    dy, blur, dark = INNER_SHADOW
    # the inside shadow: a dark frame round the bank, moved down by dy and blurred, seen only inside the border
    frame = Image.new("L", (w + 4 * blur, h + 4 * blur), 255)
    ImageDraw.Draw(frame).rectangle((2 * blur + 1, 2 * blur + 1 + dy, 2 * blur + w - 2, 2 * blur + h - 2 + dy), fill=0)
    frame = frame.filter(ImageFilter.GaussianBlur(blur)).crop((2 * blur, 2 * blur, 2 * blur + w, 2 * blur + h))
    im.paste(Image.new("RGB", (w, h), (0, 0, 0)), (0, 0), frame.point(lambda v: v * dark // 255))
    ImageDraw.Draw(im).rectangle((0, 0, w - 1, h - 1), outline=BORDER)
    return im


def page(xs, ws, titles):
    im = plum(cover(Image.open(BG_SRC).convert("RGB"), W, H))
    tex = Image.open(BANK_SRC).convert("RGB")
    dy, blur, dark = OUTER_SHADOW
    sh = Image.new("L", (W, H), 0)
    for x, w in zip(xs, ws):
        ImageDraw.Draw(sh).rectangle((x, BANK_Y0 + dy, x + w - 1, BANK_Y1 - 1 + dy), fill=dark)
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(blur)))
    f, sp = U.title_font()
    for x, w, t in zip(xs, ws, titles):
        im.paste(bank(x, w, tex), (x, BANK_Y0))
        if t:
            words(im, x + 2, x + w - 2, f, sp, U.TITLE_TOP, [(t, x + w // 2)])
    if titles[1] is None:   # OUTPUT: the meter labels over the middle bank's four meter pairs
        lf, lsp = label_font()
        x, w = xs[1], ws[1]
        words(im, x + 2, x + w - 2, lf, lsp, LABEL_TOP, [(t, x + w // 2 + dx) for dx, t, _, _ in G.OUT_METERS])
    return im


def main():
    bad = []
    for name, (xs, ws, titles) in PAGES.items():
        path = os.path.join(G.ROOT, "art", name)
        im = page(xs, ws, titles)
        if "--check" in sys.argv:
            if not os.path.exists(path) or Image.open(path).convert("RGB").tobytes() != im.tobytes():
                bad.append(name)
            continue
        im.save(path, optimize=False)
        print("wrote art/%s" % name)
    if "--check" in sys.argv:
        if bad:
            sys.exit("%s out of date (run tools/gen_page_art.py)" % ", ".join(bad))
        print("art/page_*.png up to date")


if __name__ == "__main__":
    main()
