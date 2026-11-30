#!/usr/bin/env python3
"""Draw the BETA skin's ON/OFF switch: art/switch_off.png and art/switch_on.png (since 2.3.0 the framed look, BETA_SWITCH; until 2.2.8
the house flat button below, button()).

    tools/gen_switch_art.py [--check]

Since 2026-11-12 (the user's call; CTRL Giant 1.2.2) a switch is a rounded SQUARE button, as tall as the old switch (56 px), always reading
ON: off = a dimmed fill (palette BTN_OFF) with slightly darker letters (BTN_OFF_TEXT), on = the brighter fill (BTN_ON) with white
letters; corners as RESET PEAK's (BTN_RADIUS). Still a TAP toggle, touchscreen only (never on a Q-Link); tools/gen_layout.py
toggle() places it (its name, "... ON/OFF" etc., under it); its parameter is an SW (or an OFF|ON option) in params.def.
Drawn 4x larger and scaled down (smooth edges). Deterministic: a rerun is byte-identical.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palette as P  # noqa: E402
from font_path import font  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 56, 56                             # = tools/gen_layout.py SW_W, SW_H
TEXT_PX = 17
SS = 4


# (2.1.2, the user's call) buttons that read their value instead of ON, with no name under them: art/switch_<slug>_on/off.png,
# the same size and colours (tools/gen_layout.py switch(word=...))
WORDS = ("-3DB", "-6DB", "RMS", "PEAK", "FLIP")


def slug(word):
    return word.lower().replace("-", "m")


def button(on, fill=None, ink=None, word="ON"):
    w, h = W * SS, H * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill = fill or (P.BTN_ON if on else P.BTN_OFF)
    ink = ink or (P.BTN_ON_TEXT if on else P.BTN_OFF_TEXT)
    d.rounded_rectangle((0, 0, w - 1, h - 1), P.BTN_RADIUS * SS, fill=P.rgb(fill) + (255,))
    f = ImageFont.truetype(font(), TEXT_PX * SS)
    tw = d.textlength(word, font=f)
    d.text((w / 2 - tw / 2, h / 2), word, font=f, fill=P.rgb(ink) + (255,), anchor="lm")
    return im.resize((W, H), Image.LANCZOS)


# (2.3.0, the user) the BETA skin's on/off buttons in OGRE's framed look: a ring in the knob's purple (outer / middle / inner) when on, the
# same dimmed when off, around a dark plum face (the banks' darkest), white letters on, a pale lilac off (tools/ash_art.py square())
BETA_SWITCH = (("8e44b0", "d08af5", "b064dc"), ("3a1846", "5e2a72", "4a2058"), "1a0820")


def framed(on, word="ON"):
    import ash_art as A
    A.use("beta")   # its letters: white on, c9b6d0 off
    return A.square(word, 1.0 if on else 0.0, W, H, font, framed=BETA_SWITCH)


def main():
    outs = {"switch_off.png": framed(False), "switch_on.png": framed(True)}
    for wd in WORDS:
        outs["switch_%s_off.png" % slug(wd)] = framed(False, word=wd)
        outs["switch_%s_on.png" % slug(wd)] = framed(True, word=wd)
    bad = []
    for name, im in outs.items():
        path = os.path.join(ROOT, "art", name)
        if "--check" in sys.argv:
            if not os.path.exists(path) or Image.open(path).convert("RGBA").tobytes() != im.tobytes():
                bad.append(name)
            continue
        im.save(path, optimize=False)
        print("wrote %s (%dx%d)" % (path, im.width, im.height))
    if "--check" in sys.argv:
        if bad:
            sys.exit("%s out of date (run tools/gen_switch_art.py)" % ", ".join(bad))
        print("art/switch_*.png up to date")


if __name__ == "__main__":
    main()
