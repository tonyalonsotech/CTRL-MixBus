#!/usr/bin/env python3
"""Draw the ASHEVILLE skin's pictures (art/ash/, 2.2.1, the user's spec: CTRL MixBus in CTRL DJ's look). The drawing is CTRL DJ's
(its tools/gen_dj_art.py square(), faceplate(), background()), colours in tools/palette.py DJ_*.

    tools/gen_ash_art.py [--check]

  page_<tab>.png        each page: the user's dark brushed background (art/ash/src/page_bg_src.png, scaled to cover), and each bank
                        (tools/gen_layout.py panels()) black brushed metal with rounded corners, a light grey border and, when it
                        has a title, a light grey title bar (the layout writes the title on it in black).
  switch_<word>_off/_on.png    the ON/OFF switches and the word buttons (FLIP, -3DB, -6DB, RMS, PEAK), SW_W x SW_H: CTRL DJ's
                        square button (a dark face, its word inside; lit = a lavender-white frame and white letters).
  btn_diag_rst_*, btn_sig_rst_*  RESET PEAK, RESET PEAKS (150 x 36), the same button.
  menu_list.png         the SKIN menu's open list (behind its two options).
  menu_field.png        the SKIN menu's closed field: the same button unlit, a small down arrow at the right (the text is MPC's).
  flt_<lp|hp>_<slope>.png   the filter curves, recoloured from art/flt_*.png (the purple to dark grey; the curves, white, kept).
  knob_strip.png, knob_center_strip.png, knob_plain_strip.png   the user's knobs (copied in, from CTRL DJ's knobs/): not drawn.
Drawn 4x larger and scaled down. Deterministic: a rerun is byte-identical.

The MANAGER skin's pictures (art/mgr/, 2.2.3, the user's request 2026-11-27): the same list, drawn by the shared tools/ash_art.py in its
"manager" palette (CTRL Manager's colours, flat), the filter curves recoloured to its blues and purples, and its knobs drawn by
tools/mgr_knob.py.
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palette as P  # noqa: E402
import gen_layout as G  # noqa: E402
from font_path import font  # noqa: E402

import ash_art as A  # noqa: E402
import mgr_knob  # noqa: E402
import ogre_knob  # noqa: E402   (2026-11-29: the OGRE skin, CTRL Ogre's)

G.configure("asheville")
ROOT = G.ROOT
ASH = os.path.join(ROOT, "art", "ash")
MGR = os.path.join(ROOT, "art", "mgr")
OGR = os.path.join(ROOT, "art", "ogre")


def skins_n():
    import json
    return len(next(p["options"] for p in json.load(open(os.path.join(ROOT, "params.json"), encoding="utf-8"))["params"]
                    if p["key"] == "skin"))
SS = 4
WORDS = {"switch": "ON", "switch_flip": "FLIP", "switch_m3db": "-3DB", "switch_m6db": "-6DB", "switch_rms": "RMS",
         "switch_peak": "PEAK"}
# the filter pictures' colours (tools/gen_filter_strips.py: WELL, GRID, ZERO, the cyan and amber curves, white): an affine map, so
# every blend of them maps as the blend of their maps. Least squares on BG -> dark grey, GRID and ZERO -> greys, the curves and
# white kept (within 2-6 levels).
RECOLOUR = ((0.8587279914231655, 0.331929246095288, -0.16575361880130304, -9.35710081126411),
            (0.1806782799974995, 0.6183459656316997, 0.20584890909351972, 4.402571706033316),
            (-0.15073407949761372, 0.34485087535695513, 0.8244023136200227, -8.28278546231372))


def lerp(a, b, t):
    a, b = (P.rgb(a) if isinstance(a, str) else a), (P.rgb(b) if isinstance(b, str) else b)
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def square(word, t, w, h, px=None):
    """CTRL DJ's square button, lit by t (0 unlit .. 1 lit)."""
    W, H = w * SS, h * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 10 * SS
    rings = [lerp(a, b, t) for a, b in zip(P.DJ_FRAME_OFF, P.DJ_FRAME_ON)]
    d.rounded_rectangle((0, 0, W - 1, H - 1), r, fill=(18, 18, 20, 255))
    for inset, c in zip((1.0, 2.5, 4.5), rings):
        k = int(inset * SS)
        d.rounded_rectangle((k, k, W - 1 - k, H - 1 - k), r - k // 2, fill=c + (255,))
    k = int(6.5 * SS)
    d.rounded_rectangle((k, k, W - 1 - k, H - 1 - k), max(SS, r - k), fill=P.rgb(P.DJ_FACE) + (255,))
    if word:
        px = px or (15 if len(word) <= 4 else 12)
        f = ImageFont.truetype(font("TitilliumWeb-Bold.ttf"), px * SS)
        d.text((W / 2, H / 2 + SS), word, font=f, fill=lerp(P.DJ_TEXT_OFF, P.DJ_TEXT_ON, t) + (255,), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


def menu_field(w, h):
    im = square("", 0.0, w, h)
    d = ImageDraw.Draw(im)
    x, y = w - 18, h // 2
    d.polygon([(x - 6, y - 3), (x + 6, y - 3), (x, y + 4)], fill=P.rgb(P.DJ_TEXT_ON) + (255,))
    return im


def menu_list(w, h):
    """The SKIN menu's open list behind its options: the black faceplate in a thin grey frame (not the house purple)."""
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), 8 * SS, fill=P.rgb(P.DJ_PLATE) + (255,),
                                         outline=P.rgb(P.DJ_FRAME_OFF[1]) + (255,), width=2 * SS)
    return im.resize((w, h), Image.LANCZOS)


def background(W, H):
    src = Image.open(os.path.join(ASH, "src", "page_bg_src.png")).convert("RGB")
    k = max(W / src.width, H / src.height)
    im = src.resize((max(W, round(src.width * k)), max(H, round(src.height * k))), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H)).convert("RGBA")


def faceplate(panels):
    W, H = 1280, 628
    page = background(W, H)
    rnd = random.Random(2026)
    sw, sh = W // 16, H
    streak = Image.new("L", (sw, sh))
    streak.putdata([128 + int(rnd.gauss(0, 5)) for _ in range(sw * sh)])
    streak = streak.resize((W, H), Image.BILINEAR)
    grain = Image.new("L", (W, H))
    grain.putdata([128 + int(rnd.gauss(0, 3)) for _ in range(W * H)])
    base = P.rgb(P.DJ_PLATE)
    plate = Image.merge("RGB", [Image.eval(Image.blend(streak, grain, 0.5), lambda v, b=b: max(0, min(255, b + (v - 128))))
                                for b in base])
    edge, r, th = P.rgb(P.DJ_PANEL_EDGE), P.DJ_PANEL_R, P.DJ_TITLE_H
    for x, w, title in panels:
        y, h = G.COL_Y - G.TOP, G.COL_H
        big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        ImageDraw.Draw(big).rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), r * SS, fill=edge + (255,))
        mask = Image.new("L", (w * SS, h * SS), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((2 * SS, (th if title else 2) * SS, w * SS - 1 - 2 * SS, h * SS - 1 - 2 * SS), (r - 2) * SS, fill=255)
        if title:
            md.rectangle((2 * SS, th * SS, w * SS - 1 - 2 * SS, (th + r) * SS), fill=255)
        panel = big.resize((w, h), Image.LANCZOS)
        panel.paste(plate.crop((x, y, x + w, y + h)), (0, 0), mask.resize((w, h), Image.LANCZOS))
        page.alpha_composite(panel, (x, y))
    return page.convert("RGB")


def recolour(path):
    im = Image.open(path).convert("RGBA")
    res = im.convert("RGB").convert("RGB", tuple(v for row in RECOLOUR for v in row)).convert("RGBA")   # the affine map (Pillow clamps)
    res.putalpha(im.getchannel("A"))
    return res


def outputs():
    o = {}
    for tab in G.PAGE_ART:
        o["page_%s.png" % tab.lower()] = faceplate(G.panels(tab))
    for stem, word in WORDS.items():
        o["%s_off.png" % stem] = square(word, 0.0, G.SW_W, G.SW_H)
        o["%s_on.png" % stem] = square(word, 1.0, G.SW_W, G.SW_H)
    for key, word in (("diag_rst", "RESET PEAK"), ("sig_rst", "RESET PEAKS")):
        o["btn_%s_off.png" % key] = square(word, 0.0, 150, 36, px=13)
        o["btn_%s_on.png" % key] = square(word, 1.0, 150, 36, px=13)
    o["menu_field.png"] = menu_field(G.SKIN_W, G.SKIN_H)
    o["menu_list.png"] = menu_list(G.SKIN_W, skins_n() * 42 - 2 + 2 * G.POP_PAD)   # the open list: options of 40 + 2, the padding
    for p in ("lp", "hp"):
        for sl in G.SLOPES:
            name = "flt_%s_%s.png" % (p, sl.lower())
            o[name] = recolour(os.path.join(ROOT, "art", name))
    return o


# (2.3.0, the user) MANAGER's on/off buttons in OGRE's framed look, in MANAGER's colours: the ring the Manager purple (outer / middle /
# inner, shaded as OGRE's silver ring) when on, the same dimmed when off, around the Manager's dark field blue; the letters as before
MGR_SWITCH = (("8a3bb0", "c870f0", "a654d0"), ("2c1a40", "4b2869", "3a2154"), "0f1724")


def outputs_manager(skin="manager"):
    """MANAGER (2.2.3): the same pictures, in tools/ash_art.py's "manager" palette; (2026-11-29) OGRE's in its "ogre" one."""
    G.configure(skin)
    o = {}
    for tab in G.PAGE_ART:
        o["page_%s.png" % tab.lower()] = A.faceplate(G.panels(tab), None, G.COL_Y - G.TOP, G.COL_H)
    fr = MGR_SWITCH if skin == "manager" else None
    for stem, word in WORDS.items():
        o["%s_off.png" % stem] = A.square(word, 0.0, G.SW_W, G.SW_H, font, framed=fr)
        o["%s_on.png" % stem] = A.square(word, 1.0, G.SW_W, G.SW_H, font, framed=fr)
    for key, word in (("diag_rst", "RESET PEAK"), ("sig_rst", "RESET PEAKS")):
        o["btn_%s_off.png" % key] = A.square(word, 0.0, 150, 36, font, px=13)
        o["btn_%s_on.png" % key] = A.square(word, 1.0, 150, 36, font, px=13)
    o["menu_field.png"] = A.menu_field(G.SKIN_W, G.SKIN_H, font)
    o["menu_list.png"] = A.menu_list(G.SKIN_W, skins_n() * 42 - 2 + 2 * G.POP_PAD)
    for p in ("lp", "hp"):
        for sl in G.SLOPES:
            name = "flt_%s_%s.png" % (p, sl.lower())
            o[name] = A.recolour(os.path.join(ROOT, "art", name))
    for kind, name in (("ring", "knob_strip.png"), ("plain", "knob_plain_strip.png"), ("center", "knob_center_strip.png")):
        o[name] = (mgr_knob if skin == "manager" else ogre_knob).strip(kind)
    G.configure("asheville")
    return o


def main():
    bad = A.save_all(outputs_manager(), MGR, "--check" in sys.argv)
    bad = [os.path.join("mgr", b) for b in bad]
    bad += [os.path.join("ogre", b) for b in A.save_all(outputs_manager("ogre"), OGR, "--check" in sys.argv)]
    os.makedirs(ASH, exist_ok=True)
    for name, im in outputs().items():
        path = os.path.join(ASH, name)
        if "--check" in sys.argv:
            if not os.path.exists(path) or Image.open(path).convert("RGBA").tobytes() != im.convert("RGBA").tobytes():
                bad.append(name)
            continue
        im.save(path, optimize=False)
    if "--check" in sys.argv:
        if bad:
            sys.exit("%s out of date (run tools/gen_ash_art.py)" % ", ".join(bad))
        print("art/ash/, art/mgr/, art/ogre/ up to date")
    else:
        print("wrote the ASHEVILLE pictures to art/ash/, the MANAGER pictures to art/mgr/, the OGRE pictures to art/ogre/")


if __name__ == "__main__":
    main()
