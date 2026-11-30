"""The skin's colours, in one place: tools/gen_layout.py writes them as the layout's theme_* lines (the renderer's own parts:
frames, knobs, sliders, text), and the generators that draw art/ (meters, dB numbers, filter pictures, the plain Balance knob)
import them, so every picture matches the theme. Change a colour here, then rerun tools/gen_*.py and rebuild.

The five named colours are the brief (2026-11-09); the rest are darker shades of the background for wells, unlit segments and
grid lines, which the brief does not name."""

BG = "370038"          # page background
TEXT = "feb9ff"        # all text: titles, labels, values, numbers, axis ticks
BORDER = "ffffff"      # frame and display borders
KNOB = "8a52e8"        # knob faces (and the selected option of a selector)
POINTER = "ffffff"     # knob pointer line and value arc

WELL = "220023"        # inside of the filter display, meter bars, slider wells, unselected options
UNLIT = "4e1a52"       # unlit meter segments
GRID = "5a2360"        # filter display grid lines, knob track ring
ZERO = "8a4a90"        # the filter display's 0 dB line, the "bypassed" flat line
CLIP = "ff0000"        # a meter's border at full scale (the top frame), a clip light (2026-11-09 skin edit)

# buttons (the user's call, 2026-11-12, from CTRL Giant 1.2.2-1.2.3): the ON/OFF switches are rounded SQUARE buttons reading ON, and
# every other button (option buttons, trigger buttons) has the same look: rounded (BTN_RADIUS, the corners of CTRL Giant's RESET PEAK),
# off a dimmed fill with slightly darker letters, on (selected) a brighter fill with white letters, no gradient, no shadow
BTN_ON = "8a52e8"      # = KNOB: on, selected, and a trigger button at rest
BTN_ON_TEXT = "ffffff"
BTN_OFF = "58217e"     # off / not selected: KNOB dimmed 60 % toward BG
BTN_OFF_TEXT = "c9b6d0"
BTN_PRESS = "a47af0"   # a trigger button while pressed: KNOB a little brighter
BTN_RADIUS = 8
OPTION = "2a002b"      # a menu option's fill (and a closed menu's box): a little darker than BG, the open menu panel's fill


def rgb(hexstr):
    return tuple(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


# ---- ASHEVILLE (2.2.1): CTRL DJ's look (its tools/palette.py DJ_*), for tools/gen_ash_art.py and gen_layout.py's ASHEVILLE skin
DJ_FRAME_ON = ("afb1ba", "e9e8f8", "cac8d3")    # a lit square button's frame, outer edge / middle / inner edge (lavender white)
DJ_FRAME_OFF = ("3c3a46", "5a5868", "4a4856")   # the same, unlit
DJ_FACE = "1c1c1e"                              # the square button's face; ASHEVILLE's boxes and unselected options
DJ_TEXT_ON, DJ_TEXT_OFF = "ececf0", "8c8c94"
DJ_PLATE = "131315"                             # the banks: black faceplate, brushed
DJ_PANEL_EDGE = "d0d2cf"                        # a bank's rounded border and its title bar (light grey)
DJ_TITLE_TEXT = "1c1c1e"                        # the title's letters on the bar (black); a selected option's letters
DJ_SEG_ON = "e9e8f8"                            # a selected option (light, as a lit button's frame)
DJ_PANEL_R, DJ_TITLE_H = 14, 30                 # the banks' corner radius, the title bar's height

