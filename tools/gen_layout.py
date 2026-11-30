#!/usr/bin/env python3
"""Generate layout.conf (the MPC touchscreen pages) and skin.css (the renderer's colours) so every coordinate and colour lives
in one place.

    tools/gen_layout.py           write layout.conf and skin.css
    tools/gen_layout.py --check   exit 1 if either is out of date

Four pages (INPUT, FILTER, OUTPUT, and UTILITY since 2.0.2). Rules the pages follow (see docs/DECISIONS.md):
  * (2.1.1, the user's layout) INPUT is STEREO | TRANSIENT | GATE and OUTPUT is COMPRESSOR | meters | MAXIMIZER. In STEREO,
    TRANSIENT and COMPRESSOR every row is a knob with its button to the RIGHT of it (pair(): the knob PAIR_DX left of the
    column's centre, the button PAIR_DX right of it, level with the knob): the knobs make the column the Q-Links drive (their
    ring encloses the knobs alone), the buttons are touchscreen only. The page pictures' titles: tools/gen_page_art.py;
  * every page is three columns of controls stacked VERTICALLY, because the Q-Links are a vertical column of four: one column
    on the screen = one Q-Link bank (A, B, C), top control = Q-Link 1 ... fourth = Q-Link 4. Switches (bypass, invert) are
    NOT on the Q-Links (2026-11-10): their place in a page's qlinks line is "-", they are touchscreen only; the picture/selector
    that heads a filter column is not on a Q-Link either. (2.2.8, the user) Each filter's slope is a SLOPE knob (lp_slope /
    hp_slope) as CTRL Ogre's: picture, SLOPE, CUTOFF, RESONANCE, level with the DJ EQ's EQ / ISOLATOR, HIGH, MID, LOW (until 2.2.7
    a 3 x 2 grid of 12..BRICK buttons, their Q-Link lp_crv / hp_crv);
  * every switch is a TAP toggle (2.0.1: a tap turns it on or off; until 2.0.0 it was a slider dragged up or down); since 2.0.2 (the
    user's call, as CTRL Giant's) a rounded square button reading ON, art/switch_on.png (bright, white letters) and
    art/switch_off.png (dimmed), drawn by tools/gen_switch_art.py; every "_on" switch is on while its stage processes and off
    while it is bypassed, labelled "... ON/OFF" (it was "... BYPASS"). The switch at the bottom of each INPUT
    and FILTER column sits at one height, SW_BOTTOM_TOP, on both pages;
  * the DJ EQ knobs (HIGH, MID, LOW: 0 dB in the middle) use the house centre knob, art/knob_center_strip.png: a dot at
    12 o'clock, an arc growing left or right of it (tools/gen_knob_dots.py: since 2026-11-29 the user's dot ring, a line at 12 o'clock);
  * INPUT and FILTER: the input AND output meters stand side by side at the far LEFT (the input meter is the page's own:
    INPUT after the gain knob, before the phase invert; FILTER after balance, before the DJ EQ), so both stay visible while MPC's Q-Link
    overlay covers the right of the screen; under every meter pair its dB number (the peak, held 1 s: two filmstrips side by
    side, tools/gen_readout_strip.py), because MPC only redraws plain text on a full screen update;
  * column titles are centred over the controls (a frame without a title, plus a centred text line);
  * the Balance knob is drawn without the value ring (a knob look with no arc);
  * OUTPUT (the gate and the maximizer): GATE | the maximizer's meters | MAXIMIZER, so the meters sit between the two stages they
    measure: input (after the gate, before the maximizer), reduction (from 2 dB before limiting), output; no title over them and no far meters on
    this page. The maximizer stays on Q-Link bank B;
  * colours: tools/palette.py, written here as the layout's theme_* lines and as skin.css (art_css=);
  * the page backgrounds (panels, titles, the meter labels) and the knobs are the user's own pictures (2026-11-09 skin edit):
    art/page_<tab>.png, each the whole 1280 x 628 plugin area, and art/knob_strip.png / art/knob_plain_strip.png, 128 frames of
    78 x 78. With PAGE_ART on, the layout draws no frames or static text of its own (they are in the pictures); set it False
    to draw them from this file again. Strip knobs use r=35 so the renderer's knob box (2r + 8) is 78 px: the frames are
    drawn at their own size, not resampled.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palette as P  # noqa: E402
import ash_art as A  # noqa: E402
import mgr_meters  # noqa: E402  (2026-11-27: the skins' colour names; the drawing of ASHEVILLE stays tools/gen_ash_art.py's)
import types  # noqa: E402

# (2026-11-27) the MANAGER skin's colours for the renderer's own parts (theme_* lines, the css): CTRL Manager's (its tools/palette.py),
# under the house palette's names; ASHEVILLE and BETA use the house palette itself. C is the one in use (configure()).
MGR_P = types.SimpleNamespace(**{k: getattr(P, k) for k in dir(P) if k.isupper()})
MGR_P.__dict__.update(BG="0b121f", TEXT="ffffff", BORDER="4b2869", KNOB="b44be1", POINTER="ffd23f", GRID="4b2869", WELL="0f1724",
                      OPTION="1a2332", UNLIT="1a2332", ZERO="4b2869", SWITCH_ON="3e2359", BTN_ON="b44be1", BTN_ON_TEXT="ffffff",
                      BTN_OFF="3e2359", BTN_OFF_TEXT="a4b1cd", BTN_PRESS="d28cf0")
C = P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "layout.conf")
CSS = os.path.join(ROOT, "skin.css")

# plugin area: x 0..1280, y 86..714 (tools/shadow_skin.py: Y_OFF = 86, H = 628)
TOP, BOT = 86, 714
METER_W, METER_H, METER_S_H = 36, 540, 520      # must equal tools/gen_meter_strip.py
METER_CY = 392                                  # 122..662: the "IN"/"OUT" label above, the dB number below
READOUT_INT_W, READOUT_DEC_W, READOUT_H = 44, 42, 22   # must equal tools/gen_readout_strip.py
READOUT_INT_FRAMES, READOUT_DEC_FRAMES = 87, 11        # src/dsp/dj_readout.h
READOUT_CY = 682                                # under the full-height meters
STRIP_FRAMES = 21                               # DJ_METER_FRAMES
_VIEW = open(os.path.join(ROOT, "src", "dsp", "dj_view.h"), encoding="utf-8").read()
VIEW_W, VIEW_H = (int(re.search(r"#define\s+DJ_VIEW_%s\s+(\d+)" % n, _VIEW).group(1)) for n in ("W", "H"))
# The FILTER page (2.2.8, the user: the slope a knob, as CTRL Ogre's): each filter's curve picture at the top, then SLOPE level
# with the EQ's HIGH knob, CUTOFF with its MID, RESONANCE with its LOW; the EQ / ISOLATOR buttons as wide as the picture.
VIEW_CY = 144 + 22                                              # 138..194: under the banks' 30 px title bars (y 96..126), above
                                                                # SLOPE's knob box (top 196, its ring from 200)
EQ_HIGH_TOP = 144 + 52                                          # the EQ HIGH knob's box top (BODY_Y + 52)
EQ_MID_TOP = 144 + 52 + 128                                     # the EQ MID knob's box top (BODY_Y + 52 + 128: cy 363)
FILTER_DY = 10                                                  # (2.3.0, the user) the FILTER page's knobs and ON/OFF buttons this much lower
EQ_SW = (VIEW_W - 2) // 2                                       # 2 x 109 + 1 gap = 220
# Q-Link rings (tools/qlink_rings.py): the FILTER page's columns also take in the grids above their knobs
RING_EXTRA = {"FILTER": {2: ("eq_mode",)}}
# (2.1.5, the user's call) a tap on a button selects its column's Q-Link bank, as a touch on a knob does: tools/qlink_follow.py,
# by position (no QLINK_BUTTONS table needed: it gives every page's buttons the column they stand in)
# (2.1.1) a knob and its button side by side: the knob this far left of the column's centre, the button this far right. The
# knob's value text (130 px box) and the widest button name (BASS MONO ON/OFF, 136 px) then clear each other and the panel edges.
PAIR_DX = 80
# (2.1.1) the OUTPUT page's middle panel: four meter pairs, (x from the panel's centre, label, its two bars (key, art), dB number)
# (2.1.2, the user's spacing) each pair is 76 px (two 36 px bars, 4 px apart), 18 px from the next pair and 18 px from the panel's
# border on either side: 18 + 4 x 76 + 3 x 18 + 18 = 394 = the panel inside its two 1 px borders
OUT_SET_W, OUT_SET_GAP = 76, 18
OUT_METERS = tuple((int((i - 1.5) * (OUT_SET_W + OUT_SET_GAP)), lab, bars, rd) for i, (lab, bars, rd) in enumerate((
    ("IN", (("mx_in_l", "meter_s"), ("mx_in_r", "meter_s")), "mxi"),
    ("COMP", (("cp_gr", "meter_gr_s"), ("cp_gr", "meter_gr_s")), "cgr"),
    ("MAX", (("mx_gr", "meter_gr_s"), ("mx_gr", "meter_gr_s")), "gr"),
    ("OUT", (("m_out_l", "meter_s"), ("m_out_r", "meter_s")), "out"))))
VIEW_FRAMES = int(re.search(r"#define\s+DJ_VIEW_STEPS\s+(\d+)", _VIEW).group(1)) * int(re.search(r"#define\s+DJ_VIEW_RES\s+(\d+)", _VIEW).group(1)) + 1
SLOPES = ["12", "18", "24", "30", "36", "48", "72", "96", "BRICK"]       # the lp_sview / hp_sview option labels (2.2.8)

COL_W, COL_Y, COL_H = 336, 96, 608
COL_X_METERS = (200, 552, 904)                  # INPUT, FILTER: the meters take x 12..182 at the left
COL_X_PLAIN = (90, 442, 854)                    # OUTPUT: no side meters, the three columns centred; (2.1.2) the middle one is
OUT_MID_W = 396                                 # 60 px wider than the others (30 px from each outer margin) for its four meters
assert 2 * OUT_SET_GAP + 4 * OUT_SET_W + 3 * OUT_SET_GAP == OUT_MID_W - 2
BODY_Y = 144                                    # below the frame title rule
TITLE_CY = COL_Y + 20                           # a column title, centred on the column
PAGE_ART = {"INPUT": "art/page_input.png", "FILTER": "art/page_filter.png", "OUTPUT": "art/page_output.png",
            "UTILITY": "art/page_utility.png"}   # (2.0.2: tools/gen_utility_art.py, from page_input.png)
R = 35                                          # knob radius: 2R + 8 = 78, the size of the knob strips' frames
KNOB_STRIP = "art/knob_strip.png"               # the user's knob (value ring), 128 frames
KNOB_FRAMES = 128
SW_W, SW_H = 56, 56                             # a switch picture (art/switch_*.png); its name below it
# control names are the page's own text, placed and sized as MPC's own name label was (mpc-vst-plugins shadow_skin.py: the knob's
# name box starts KNOB_NAME_Y below the knob box's top, NAME_H tall, 17 px; a switch's NAME_H box 4 px below the picture, 15 px)
NAME_H, KNOB_NAME_Y, KNOB_NAME_PX = 20, 2 * R + 5 + 2, 17
SW_NAME_DY, SW_NAME_PX = SW_H // 2 + 4 + NAME_H // 2, 15
ART_LABEL = "ff00ff"                            # the labels' colour in the page pictures (IN / REDUCTION / OUT on OUTPUT)
BAL_STRIP = "art/knob_center_strip.png"         # (2.2.5) centre-focused: the centre dot ring (it was the knob without a ring)
KNOB_CENTER = "art/knob_center_strip.png"       # the house centre knob (EQ bands): a dot at 12 o'clock, arc left or right
SW_BOTTOM_TOP = 582                             # top of the bottom switch in every INPUT / FILTER column (slider cy = 610):
                                                # the DJ EQ column's height, the lowest that clears its LOW knob's value text

# UTILITY (2.0.2): readouts as CTRL Giant's BETA TEST bank (a readout's centre, its name above it), the ABOUT bank as CTRL Giant's
UT_ROW0, UT_PITCH = 186, 86
ABOUT_LOGO_W, ABOUT_LOGO_H, ABOUT_LOGO_Y = 178, 240, 150


def version_text():
    import json
    v = json.load(open(os.path.join(ROOT, "vst.json"), encoding="utf-8"))["version"]
    return "%d.%d.%d" % (v // 1000, v // 100 % 10, v // 10 % 10)


# INPUT / FILTER side meters: IN pair, then OUT pair, at the far left
IN_CX, OUT_CX = 50, 144                         # pair centres; bars 20 px either side


def theme():
    """The renderer's colour variables (tools/html_art.py THEME; shadow_skin.py's Python-drawn parts read the same lines)."""
    t = {"bg": C.BG, "panel": C.BG, "line": C.BORDER, "ink": C.TEXT, "ink_dim": C.TEXT, "ink_faint": C.TEXT,
         "accent": C.TEXT, "accent_hi": C.TEXT, "knob_face": C.KNOB, "knob_ring": C.GRID, "knob_dot": C.POINTER,
         "lcd": C.OPTION, "box": C.OPTION, "seg_active": C.BTN_ON, "seg_inactive": C.BTN_OFF, "seg_active_tx": C.BTN_ON_TEXT,
         "btn_on": C.BTN_PRESS}   # (the flat, rounded buttons and menus of 2026-11-12: tools/palette.py BTN_*, OPTION)
    if SKIN != "beta":   # (2.2.1) CTRL DJ's look: boxes the buttons' dark face, a selected option light grey with black letters
        t.update({"lcd": A.FACE, "box": A.FACE, "seg_active": A.SEG_ON, "seg_inactive": A.FACE,
                  "seg_active_tx": A.TITLE_TEXT})
    # (2026-11-13, house style from CTRL Giant) MPC rings the Q-Link column in use: one rectangle per column; tools/skin_post.py
    # sizes them (tools/qlink_rings.py)
    return ["theme_%s=%s" % kv for kv in t.items()] + ["art_css=%s" % os.path.basename(CSS), "qlink_bounds=column"]


def css():
    return ("/* generated by tools/gen_layout.py from tools/palette.py -- edit those, not this file.\n"
            " * Loaded after the renderer's default.css (layout art_css=): colours the parts the theme_* lines do not reach. */\n"
            ".slider-well { fill: #%s; stroke: #%s; stroke-width: 1; }\n"
            ".slider-fill { fill: #%s; }\n"
            ".slider-thumb { fill: #%s; stroke: #%s; stroke-width: 1.5; }\n"
            ".knob-pointer, .knob-arc { stroke: #%s; }\n"
            ".text { fill: #%s; }\n"
            "/* buttons and menus (the user's calls, 2026-11-12, from CTRL Giant): flat, no sheen or shadow; every button rounded; a button\n"
            " * not selected (fill BTN_OFF) has slightly darker letters, a selected one and a trigger button white letters; a menu's\n"
            " * options OPTION on the panel's BG, set apart by the gaps, the panel outlined; a closed menu (and a readout) a rounded\n"
            " * dark box, no border */\n"
            ":root { --sheen: 0; --shadow: none; }\n"
            ".seg-sheen, .button-sheen { display: none; }\n"
            ".seg-bg { rx: %dpx; ry: %dpx; }\n"
            ".seg[style*=\"--fill:#%s\"] .seg-tx { fill: #%s; }\n"
            ".button-tx { fill: #%s; }\n"
            ".tile { fill: #%s; }\n"
            ".tile-border { stroke: #%s; }\n"
            ".box { stroke: none; rx: %dpx; ry: %dpx; }\n") % (C.WELL, C.BORDER, C.KNOB, C.KNOB, C.POINTER, C.POINTER, C.TEXT,
                                                                C.BTN_RADIUS, C.BTN_RADIUS, A.FACE if SKIN != "beta" else C.BTN_OFF,
                                                                A.TEXT_OFF if SKIN != "beta" else C.BTN_OFF_TEXT, C.BTN_ON_TEXT, C.BG,
                                                                C.BORDER, C.BTN_RADIUS, C.BTN_RADIUS)


def tab(name):
    """A page header and, with PAGE_ART, its background picture (drawn first, so everything else is on top of it)."""
    L = ["[tab %s]" % name]
    if PAGE_ART:
        L.append("art file=%s fit=stretch" % PAGE_ART[name])
    return L


def label(cx, cy, text):
    """Static text, unless the page picture already has it (BETA's pictures do; ASHEVILLE's have only the banks)."""
    return [] if PAGE_ART and SKIN == "beta" else ['text cx=%d cy=%d label="%s"' % (cx, cy, text)]


def frame(x, title):
    """A column box; its title is a separate centred text line (the renderer draws frame titles left-aligned).
    Nothing with PAGE_ART: the page picture has the boxes and titles."""
    if SKIN != "beta":   # (2.2.1) the bank and its title bar are the page picture; the title is written on the bar in black
        return ['text cx=%d cy=%d label="%s" size=1.8 weight=700 spacing=1 color=%s' % (x + COL_W // 2, COL_Y + A.TITLE_H // 2 + 1, title,
                                                                                       A.TITLE_TEXT)] if title else []
    if PAGE_ART:
        return []
    L = ['frame x=%d y=%d w=%d h=%d title=""' % (x, COL_Y, COL_W, COL_H)]
    if title:
        L.append('text cx=%d cy=%d label="%s" size=2 weight=700 spacing=1' % (x + COL_W // 2, TITLE_CY, title))
    return L


def knob(cx, cy, key, label, strip=None):
    """A knob and its name. The name is the page's own text, not MPC's (ns=0): MPC's name label shows the VST parameter's name,
    the page shows only what the knob does (house rule since 2026-11-11, PluginTemplate). The parameter keeps its full name for
    MPC's Q-Link and automation lists and the OLED screens. vy= keeps the value box where it was under MPC's name."""
    strip = strip or KNOB_STRIP
    return ['knob cx=%d cy=%d r=%d label="%s" key=%s strip=%s frames=%d ns=0 vy=%d' % (cx, cy, R, label, key, strip, KNOB_FRAMES, NAME_H + 2),
            'text cx=%d cy=%d label="%s" size=%g weight=600' % (cx, cy - (2 * R + 10) // 2 + KNOB_NAME_Y + NAME_H // 2, label,
                                                                KNOB_NAME_PX / 10)]


def switch(cx, top, key, label, word=None):
    """An ON/OFF switch: a tap toggle, touchscreen only (its place in the page's qlinks line is "-"). Its name is the page's own text, as knob()'s.
    word (2.1.2, the user's call): the button reads that word (-3DB, RMS ...) instead of ON, and has no name under it
    (art/switch_<slug>_*.png, tools/gen_switch_art.py)."""
    cy = top + SW_H // 2
    art = ART + ("switch" if word is None else "switch_" + word.lower().replace("-", "m"))
    L = ['toggle cx=%d cy=%d w=%d h=%d label="%s" key=%s img=%s_off.png img_on=%s_on.png ns=0' % (
        cx, cy, SW_W, SW_H, label, key, art, art)]
    if word is None:
        L.append('text cx=%d cy=%d label="%s" size=%g weight=600' % (cx, cy + SW_NAME_DY, label, SW_NAME_PX / 10))
    return L


def readout(cx, cy, key):
    """The dB number centred on cx: the whole-dB strip (right-aligned) and the tenth + "dB" strip (left-aligned) side by side."""
    left = cx - (READOUT_INT_W + READOUT_DEC_W) // 2
    return ["meter cx=%d cy=%d w=%d h=%d key=%s_db_i strip=art/readout_int.png frames=%d"
            % (left + READOUT_INT_W // 2, cy, READOUT_INT_W, READOUT_H, key, READOUT_INT_FRAMES),
            "meter cx=%d cy=%d w=%d h=%d key=%s_db_t strip=art/readout_dec.png frames=%d"
            % (left + READOUT_INT_W + READOUT_DEC_W // 2, cy, READOUT_DEC_W, READOUT_H, key, READOUT_DEC_FRAMES)]


def meters(inp="in"):
    """Input pair and output pair side by side at the far left, full height; their dB numbers below.
    inp: the input meter's key stem: "in" (INPUT page: after the gain stage, before the phase invert) or "fin" (FILTER page:
    after balance, before the DJ EQ)."""
    L = []
    for pcx, keys in ((IN_CX, ("m_%s_l" % inp, "m_%s_r" % inp)), (OUT_CX, ("m_out_l", "m_out_r"))):
        for dx, key in zip((-20, 20), keys):
            L.append("meter cx=%d cy=%d w=%d h=%d key=%s strip=art/meter.png frames=%d" % (pcx + dx, METER_CY, METER_W, METER_H, key, STRIP_FRAMES))
    # always drawn: the INPUT and FILTER pictures have no labels over these meters; in the pictures' label colour
    for cx, t in ((IN_CX, "IN"), (OUT_CX, "OUT")):
        L.append('text cx=%d cy=104 label="%s"%s' % (cx, t, " color=%s" % ART_LABEL if PAGE_ART and SKIN == "beta" else ""))
    L += readout(IN_CX, READOUT_CY, inp) + readout(OUT_CX, READOUT_CY, "out")
    return L


def stack(cx, placed):
    """placed: [(top, item)] with item ('knob', key, label[, strip]) | ('sw', key, label) | ('enum', key, sw, sh).
    A knob's touch box is 136 px tall (ring + name + value text, tools/shadow_skin.py), a switch slider's SW_H + 56."""
    L = []
    for top, it in placed:
        if it[0] == "knob":
            L += knob(cx, top + 39, it[1], it[2], *it[3:])           # box = cy-39 .. cy+97
        elif it[0] == "sw":
            L += switch(cx, top, it[1], it[2])
        elif it[0] == "enum":
            L.append("enum_h cx=%d cy=%d sw=%d sh=%d key=%s" % (cx, top + it[3] // 2, it[2], it[3], it[1]))
    return L


def pair(cx, top, kn, sw_key=None, sw_label=None, word=None):
    """(2.1.1) A knob (kn: ('knob', key, label[, strip])) with its button to the right, level with the knob's ring (none: sw_key None)."""
    cy = top + 39
    L = knob(cx - PAIR_DX, cy, kn[1], kn[2], *kn[3:])
    return L + (switch(cx + PAIR_DX, cy - SW_H // 2, sw_key, sw_label, word) if sw_key else [])


def pairs(cx, rows):
    """Four (knob, button key, button label[, word]) rows at the house pitch (138, from BODY_Y); (knob,) = a knob alone."""
    L = []
    for i, row in enumerate(rows):
        L += pair(cx, BODY_Y + i * 138, *row)
    return L


def even(first_top, pitch, items):
    return list(zip([first_top + i * pitch for i in range(len(items))], items))


def build():
    L = ["# generated by tools/gen_layout.py -- edit that, not this file"] + theme()

    # ---------------------------------------------------------------- INPUT
    cols = COL_X_METERS
    cxs = [x + COL_W // 2 for x in cols]
    L += tab("INPUT")
    # (2.1.1, the user's layout) STEREO | TRANSIENT | GATE. GAIN is always on and PHASE INVERT works alone (in_on, ph_on: not shown)
    L += frame(cols[0], "STEREO")
    L += pairs(cxs[0], [(("knob", "in_gain", "GAIN"), "ph_inv", "PHASE INVERT"), (("knob", "width", "WIDTH"), "wd_on", "WIDTH ON/OFF"),
                        (("knob", "bm_freq", "BASS FREQ"), "bm_on", "BASS MONO ON/OFF"),
                        (("knob", "balance", "BALANCE", BAL_STRIP), "bal_on", "BALANCE ON/OFF")])
    L += frame(cols[1], "TRANSIENT")
    L += pairs(cxs[1], [(("knob", "ts_att", "ATTACK", KNOB_CENTER), "ts_clip", "CLIP"), (("knob", "ts_pump", "PUMP"), "ts_m3", "-3 DB", "-3DB"),
                        (("knob", "ts_sus", "SUSTAIN", KNOB_CENTER), "ts_m6", "-6 DB", "-6DB"), (("knob", "ts_speed", "SPEED"), "ts_on", "ON/OFF")])
    L += frame(cols[2], "GATE")                     # (2.1.1: from the OUTPUT page; in the sound after the transient shaper)
    # (2.1.2) its ON/OFF beside RELEASE; the knobs where the other columns' are
    L += pairs(cxs[2], [(("knob", "gt_thr", "THRESHOLD"),), (("knob", "gt_att", "ATTACK"),), (("knob", "gt_hold", "HOLD"), "gt_flip", "FLIP", "FLIP"),
                        (("knob", "gt_rel", "RELEASE"), "gt_on", "ON/OFF")])
    L += meters()
    L.append('qlinks "INPUT" = in_gain,width,bm_freq,balance,ts_att,ts_pump,ts_sus,ts_speed,gt_thr,gt_att,gt_hold,gt_rel')

    # ---------------------------------------------------------------- FILTER (low-pass | high-pass | EQ: as CTRL Duck, the user's call 2.0.4)
    L += tab("FILTER")
    for i, (p, name) in enumerate((("lp", "LOW-PASS"), ("hp", "HIGH-PASS"))):
        L += frame(cols[i], name)
        # the response curve: one filmstrip per slope, the one for the current slope shown (when=); the engine picks the frame
        # from cutoff and resonance (src/dsp/dj_view.h). Same picture size and frame count as tools/gen_filter_strips.py.
        for sl in SLOPES:
            L.append("meter cx=%d cy=%d w=%d h=%d key=%s_view strip=%sflt_%s_%s.png frames=%d when=%s_sview:%s"
                     % (cxs[i], VIEW_CY, VIEW_W, VIEW_H, p, ART, p, sl.lower(), VIEW_FRAMES, p, sl))
        # (2.2.8, the user) SLOPE, CUTOFF, RESONANCE level with the EQ's HIGH, MID, LOW; the column's Q-Links follow them
        L += stack(cxs[i], [(EQ_HIGH_TOP + FILTER_DY, ("knob", p + "_slope", "SLOPE")), (EQ_MID_TOP + FILTER_DY, ("knob", p + "_cut", "CUTOFF")),
                            (EQ_MID_TOP + 128 + FILTER_DY, ("knob", p + "_res", "RESONANCE")),
                            (SW_BOTTOM_TOP + FILTER_DY, ("sw", p + "_on", "%s ON/OFF" % p.upper()))])
    L += frame(cols[2], "DJ EQ")
    L.append("enum_h cx=%d cy=%d sw=%d sh=40 key=eq_mode" % (cxs[2], BODY_Y + 24, EQ_SW))   # (as wide as the curve pictures)
    L += stack(cxs[2], even(BODY_Y + 52 + FILTER_DY, 128, [("knob", "eq_high", "HIGH", KNOB_CENTER), ("knob", "eq_mid", "MID", KNOB_CENTER),
                                                    ("knob", "eq_low", "LOW", KNOB_CENTER)]) + [(SW_BOTTOM_TOP + FILTER_DY, ("sw", "eq_on", "EQ ON/OFF"))])
    L += meters("fin")
    L.append('qlinks "FILTER" = lp_slope,lp_cut,lp_res,-,hp_slope,hp_cut,hp_res,-,eq_high,eq_mid,eq_low,-')

    # ---------------------------------------------------------------- OUTPUT: COMPRESSOR | meters | MAXIMIZER (2.1.1, the user's layout)
    cols = COL_X_PLAIN
    cxs = [cols[0] + COL_W // 2, cols[1] + OUT_MID_W // 2, cols[2] + COL_W // 2]
    L += tab("OUTPUT")
    L += frame(cols[0], "COMPRESSOR")
    L += pairs(cxs[0], [(("knob", "cp_thr", "THRESHOLD"), "cp_clip", "CLIP"), (("knob", "cp_att", "ATTACK"), "cp_rms", "RMS", "RMS"),
                        (("knob", "cp_rel", "RELEASE"), "cp_peak", "PEAK", "PEAK"), (("knob", "cp_ratio", "RATIO"), "cp_on", "ON/OFF")])
    L += frame(cols[1], "")                         # the meters' box, no title: what they show is plain from their labels
    # IN (after the filters, before the compressor), COMP and MAX (each from 2 dB before it acts, then its reduction), OUT
    mcy = 132 + METER_S_H // 2                      # 132..652, label above, dB number below
    for dx, lab, bars, rd in OUT_METERS:
        cx = cxs[1] + dx
        L += label(cx, 116, lab)
        for ddx, (key, art) in zip((-20, 20), bars):
            L.append("meter cx=%d cy=%d w=%d h=%d key=%s strip=art/%s.png frames=%d" % (cx + ddx, mcy, METER_W, METER_S_H, key, art, STRIP_FRAMES))
        L += readout(cx, mcy + METER_S_H // 2 + 22, rd)
    L += frame(cols[2], "MAXIMIZER")
    # (2.1.3) its ON/OFF beside OUTPUT (in the sound: after the maximizer, before OUTPUT); the knobs where the COMPRESSOR's are
    L += pairs(cxs[2], [(("knob", "mx_thr", "THRESHOLD"),), (("knob", "mx_att", "ATTACK"),), (("knob", "mx_rel", "RELEASE"),),
                        (("knob", "mx_out", "OUTPUT"), "mx_on", "ON/OFF")])
    L.append('qlinks "OUTPUT" = cp_thr,cp_att,cp_rel,cp_ratio,mx_thr,mx_att,mx_rel,mx_out')

    # ---------------------------------------------------------------- UTILITY (2.0.2, the user's layout): the IN / OUT meters at the far
    # left (as INPUT's), DSP | SIGNAL | ABOUT; the ABOUT bank as CTRL Giant's (the logo, the name, CREATED BY over TonyAlonso.Tech,
    # the version, at the same heights). The panels and titles are in art/page_utility.png.
    cols = COL_X_METERS
    cxs = [x + COL_W // 2 for x in cols]
    L += tab("UTILITY")
    for c, title in enumerate(("DSP", "SIGNAL", "ABOUT")):
        L += frame(cols[c], title)
    rw = COL_W - 60
    for c, rows, (bkey, blab) in ((0, (("DSP LOAD", "dsp_load"), ("DSP PEAK", "dsp_peak"), ("OVERLOADS", "overloads"), ("BUILD", "build")),
                                   ("diag_rst", "RESET PEAK")),
                                  (1, (("INPUT PEAK", "in_peak"), ("OUTPUT PEAK", "out_peak"), ("CLIPS", "clips"), ("MAX REDUCTION", "max_gr")),
                                   ("sig_rst", "RESET PEAKS"))):
        for i, (name, key) in enumerate(rows):
            L.append('readout cx=%d cy=%d w=%d h=40 label="%s" key=%s' % (cxs[c], UT_ROW0 + i * UT_PITCH, rw, name, key))
        if SKIN != "beta":   # (2.2.1) CTRL DJ's square buttons (tools/gen_ash_art.py)
            L.append('button cx=%d cy=%d w=150 h=36 label="" key=%s img=%sbtn_%s_off.png img_on=%sbtn_%s_on.png' % (
                cxs[c], BOT - 32, bkey, ART, bkey, ART, bkey))
        else:
            L.append('button cx=%d cy=%d w=150 h=36 label="%s" key=%s color=%s' % (cxs[c], BOT - 32, blab, bkey, P.BTN_ON))
    ax = cxs[2]
    L.append("art file=art/logo_about.png x=%d y=%d w=%d h=%d fit=contain" % (ax - ABOUT_LOGO_W // 2, ABOUT_LOGO_Y, ABOUT_LOGO_W, ABOUT_LOGO_H))
    L.append('text cx=%d cy=%d label="CTRL MixBus" size=3 weight=700 spacing=2' % (ax, 430))
    L.append('text cx=%d cy=%d label="CREATED BY" size=1.3 weight=600 spacing=1' % (ax, 472))
    L.append('text cx=%d cy=%d label="TonyAlonso.Tech" size=1.7 weight=600' % (ax, 498))
    L.append('text cx=%d cy=%d label="VERSION %s" size=1.5' % (ax, 542, version_text()))
    # (2.2.1, the user's spec) the SKIN menu under the version, level with the RESET buttons; the same menu in both skins (their
    # menus must match: each adds a hidden "<key>__open" parameter, numbered in layout order). A pick shows from the next insert.
    L.append('text cx=%d cy=%d label="SKIN" size=1.2 weight=600 spacing=1' % (ax, BOT - 32 - SKIN_H // 2 - 14))
    # (2.2.2, the user's call) after a pick, until the project is reloaded (the engine's skin_note): what to do
    for i, line in enumerate(("SAVE YOUR PROJECT, THEN RELOAD IT", "TO SEE THE NEW SKIN")):
        L.append('text cx=%d cy=%d label="%s" size=1.3 weight=700 spacing=1 color=%s when=skin_note:1' % (ax, 584 + i * 22, line,
                                                                                                         A.TEXT_ON))
    if SKIN != "beta":
        L.append("art file=%smenu_field.png x=%d y=%d w=%d h=%d" % (ART, ax - SKIN_W // 2, BOT - 32 - SKIN_H // 2, SKIN_W, SKIN_H))
        L.append('popup cx=%d cy=%d w=%d h=%d label="" key=skin cw=%d cols=1 field=none accent=%s img=%smenu_list.png' % (
            ax, BOT - 32, SKIN_W, SKIN_H, SKIN_W - 2 * POP_PAD, A.TEXT_ON, ART))
    else:
        L.append('popup cx=%d cy=%d w=%d h=%d label="" key=skin cw=%d cols=1' % (ax, BOT - 32, SKIN_W, SKIN_H, SKIN_W - 2 * POP_PAD))
    L += meters()
    L.append('qlinks "UTILITY" = -,-,-,-,-,-,-,-,-,-,-,-')
    return "\n".join(narrow_popup(x) for x in L) + "\n"


POP_PAD = 6                                     # the renderer's padding round a menu's options (shadow_skin.py POP_PAD)
SKIN_W, SKIN_H = 200, 36                        # (2.2.1) the SKIN menu's field (as tall as the RESET buttons)


def narrow_popup(line):
    """A plain menu (no groups) opens no wider than its field (the user's call, 2026-11-12, from CTRL Giant): one column of options
    the field's width less the list's padding."""
    if not line.startswith("popup ") or " groups=" in line or " cw=" in line:
        return line
    w = int(re.search(r" w=(\d+)", line).group(1))
    return re.sub(r" cols=\d+", "", line) + " cw=%d cols=1" % (w - 2 * POP_PAD)


# ---------------------------------------------------------------- the two skins (2.2.1, the user's spec)
# ASHEVILLE (the default: layout.conf, which vst.json builds) is CTRL DJ's look: the user's dark brushed page background, black
# brushed banks with rounded corners and a light grey title bar (black titles), the user's knobs, CTRL DJ's square buttons
# (tools/gen_ash_art.py draws art/ash/). BETA (layout_beta.conf) is the skin up to 2.2.0, unchanged but for the SKIN menu.
# tools/skin_post.py builds BETA beside the main build and makes the skin set (mpc-vst-plugins tools/make_skinset.py).
# MANAGER (layout_manager.conf; 2.2.3, the user's request 2026-11-27) is ASHEVILLE's layout in CTRL Manager's colours with metal
# knobs (tools/ash_art.py use("manager"), tools/mgr_knob.py, drawn by tools/gen_ash_art.py into art/mgr/). Every "SKIN != 'beta'"
# here is ASHEVILLE and MANAGER alike.
SKINS = ("asheville", "beta", "manager", "ogre")        # = src/engine/dj_params.def SKIN options, the folder names
DEFAULT_SKIN = "manager"                        # (the user, 2026-11-27) a fresh install shows MANAGER (tools/skinset.py ACTIVE)
MGR_METERS = "art/mgr/"                 # MANAGER's copies of the meter, bar and dB-number strips (tools/mgr_meters.py)
ASH_TITLES = {"INPUT": ("STEREO", "TRANSIENT", "GATE"), "FILTER": ("LOW-PASS", "HIGH-PASS", "DJ EQ"),
              "UTILITY": ("DSP", "SIGNAL", "ABOUT")}
_BETA = {"PAGE_ART": dict(PAGE_ART), "KNOB_STRIP": KNOB_STRIP, "BAL_STRIP": BAL_STRIP, "KNOB_CENTER": KNOB_CENTER,
         "COL_X_METERS": COL_X_METERS, "IN_CX": IN_CX, "OUT_CX": OUT_CX, "ART": "art/", "OUT": OUT, "CSS": CSS}
_ASH = {"PAGE_ART": {t: "art/ash/page_%s.png" % t.lower() for t in PAGE_ART}, "KNOB_STRIP": "art/ash/knob_strip.png",
        "BAL_STRIP": "art/ash/knob_center_strip.png", "KNOB_CENTER": "art/ash/knob_center_strip.png",
        # the meters' bank 10..194 with the meters in its middle, then the three banks evenly to 1268
        "COL_X_METERS": (216, 574, 932), "IN_CX": IN_CX + 5, "OUT_CX": OUT_CX + 5, "ART": "art/ash/",
        "OUT": OUT, "CSS": os.path.join(ROOT, "skin_asheville.css")}
_BETA["OUT"] = os.path.join(ROOT, "layout_beta.conf")
_MGR = {k: (v.replace("art/ash/", "art/mgr/") if isinstance(v, str) else v) for k, v in _ASH.items()}
_MGR.update(PAGE_ART={t: f.replace("art/ash/", "art/mgr/") for t, f in _ASH["PAGE_ART"].items()},
            OUT=os.path.join(ROOT, "layout_manager.conf"), CSS=os.path.join(ROOT, "skin_manager.css"))
MET_BANK = (10, 184)                            # ASHEVILLE: the side meters' bank (x, w)


def panels(page):
    """ASHEVILLE: the banks of a page as (x, w, title), for tools/gen_ash_art.py's page pictures."""
    if page == "OUTPUT":
        return ((COL_X_PLAIN[0], COL_W, "COMPRESSOR"), (COL_X_PLAIN[1], OUT_MID_W, ""), (COL_X_PLAIN[2], COL_W, "MAXIMIZER"))
    return ((MET_BANK[0], MET_BANK[1], ""),) + tuple((x, COL_W, t) for x, t in zip(_ASH["COL_X_METERS"], ASH_TITLES[page]))


# (2026-11-29, the user: every plugin) OGRE, CTRL Ogre's skin: MANAGER's layout with art/ogre/'s pictures (tools/ash_art.py "ogre",
# tools/ogre_knob.py), the renderer's own parts in OGRE's colours
def _to_ogre(v):
    if isinstance(v, str):
        return v.replace("art/mgr/", "art/ogre/").replace("mgr_", "ogre_").replace("layout_manager", "layout_ogre").replace(
            "skin_manager", "skin_ogre")
    if isinstance(v, dict):
        return {k: _to_ogre(x) for k, x in v.items()}
    return v


_OGR = {k: _to_ogre(v) for k, v in _MGR.items()}
OGR_P = types.SimpleNamespace(**{k: getattr(P, k) for k in dir(P) if k.isupper()})
OGR_P.__dict__.update(BG="0a0a0b", TEXT="ffffff", BORDER="5a5a60", KNOB="2a2a2e", POINTER="ffffff", GRID="5a5a60", WELL="101012",
                      OPTION="1c1c1f", UNLIT="1c1c1f", ZERO="5a5a60", SWITCH_ON="3a3a40", BTN_ON="e8e8ec", BTN_ON_TEXT="0a0a0b",
                      BTN_OFF="2a2a2e", BTN_OFF_TEXT="b8b8c0", BTN_PRESS="ffffff")


def configure(skin):
    """Point the module's settings at one skin (the functions above read them when called)."""
    global SKIN, C
    SKIN = skin
    globals().update({"asheville": _ASH, "beta": _BETA, "manager": _MGR, "ogre": _OGR}[skin])
    C = MGR_P if skin == "manager" else OGR_P if skin == "ogre" else P
    A.use(skin if skin in ("manager", "ogre") else "asheville")


configure(os.environ.get("SKIN") or os.environ.get("MIXBUS_SKIN", "asheville"))   # (SKIN: tools/skinset.py, as the other plugins)


def main():
    # (2026-11-27, the user) MANAGER's meters, bars and dB numbers: recoloured copies of art/'s (tools/mgr_meters.py)
    stale = mgr_meters.sync(ROOT, os.path.join(ROOT, os.path.dirname(MGR_METERS)), "--check" in sys.argv, os.path.basename(MGR_METERS))
    stale += mgr_meters.sync(ROOT, os.path.join(ROOT, os.path.dirname(_to_ogre(MGR_METERS))), "--check" in sys.argv,
                             os.path.basename(_to_ogre(MGR_METERS)), mgr_meters.OGRE_MAP)   # (OGRE's greys)
    if "--check" in sys.argv and stale:
        sys.exit("%s out of date (run tools/gen_layout.py)" % ", ".join(stale))
    outs = {}
    for skin in SKINS:
        configure(skin)
        outs[OUT] = mgr_meters.rewrite(build(), MGR_METERS) if SKIN == "manager" else \
            mgr_meters.rewrite(build(), _to_ogre(MGR_METERS)) if SKIN == "ogre" else build()   # (MANAGER's meters, dB numbers)
        outs[CSS] = css()
    configure("asheville")
    if "--check" in sys.argv:
        bad = [os.path.basename(p) for p, t in outs.items() if not os.path.exists(p) or open(p, encoding="utf-8").read() != t]
        if bad:
            sys.exit("%s out of date (run tools/gen_layout.py)" % ", ".join(bad))
        print("layout.conf, layout_beta.conf, layout_manager.conf and their css up to date")
        return
    for p, t in outs.items():
        open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("wrote layout.conf (ASHEVILLE), layout_beta.conf (BETA), layout_manager.conf (MANAGER) and their css")


if __name__ == "__main__":
    main()
