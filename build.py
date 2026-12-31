#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build every Kathode package into dist/. Standard library only.

dist/ mirrors $XDG_DATA_HOME, so installing is a plain copy.
"""
import json
import math
import random
import re
import shutil
import struct
import wave
from pathlib import Path

import cursors
import icons
import kvantum
import sounds

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
VERSION = (ROOT / "VERSION").read_text().strip()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    """Blend a towards b by t, returned as r,g,b."""
    return ",".join(str(round(x + (y - x) * t)) for x, y in zip(rgb(a), rgb(b)))


# ---------------------------------------------------------------- Plasma style

STYLE = """<style id="current-color-scheme" type="text/css">
.ColorScheme-Text{color:#d9faff}.ColorScheme-Background{color:#05090d}
.ColorScheme-Highlight{color:#5fd7e8}.ColorScheme-NegativeText{color:#ff5c6c}
</style>"""


class Svg:
    """Frame SVG writer. Fills only: strokes would grow the element bounds
    that KSvg uses to slice the nine pieces."""

    def __init__(self, style=STYLE):
        self.style = style
        self.parts = []
        self.y = 0

    def cell(self, name, x, y, w, h, shapes):
        """One named piece; an invisible rect pins its exact size."""
        body = f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'
        for pts, cls, op in shapes:
            if op <= 0:
                continue
            p = " ".join(f"{a:g},{b:g}" for a, b in pts)
            body += (f'<polygon points="{p}" class="ColorScheme-{cls}" '
                     f'style="fill:currentColor;fill-opacity:{op:.3f}"/>')
        self.parts.append(
            f'<g id="{name}" transform="translate({x:g},{self.y + y:g})">{body}</g>')

    def hint(self, name, w, h):
        self.parts.append(f'<rect id="{name}" x="200" y="{self.y}" width="{w:g}" '
                          f'height="{h:g}" fill="#000" fill-opacity="0"/>')

    def margins(self, prefix, m):
        for side in ("top", "bottom", "left", "right"):
            self.hint(f"{prefix}hint-{side}-margin", m, m)

    def frame(self, prefix="", c=10, bg=.85, line=.45, bracket=1.0, cut=("topleft", "bottomright"),
              margin=None, bgcls="Background", linecls="Highlight", fill=None):
        """Nine pieces: hairline border, bright corner brackets, chamfers."""
        s = 16  # length of the stretchable middle
        fill = fill or []

        def under(pts):
            return [(pts, bgcls, bg)] + [(pts, k, o) for k, o in fill]

        def rect(x, y, w, h):
            return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

        self.cell(prefix + "center", c, c, s, s, under(rect(0, 0, s, s)))
        for name, x, y, w, h, ln in (
            ("top", c, 0, s, c, rect(0, 0, s, 1)),
            ("bottom", c, c + s, s, c, rect(0, c - 1, s, 1)),
            ("left", 0, c, c, s, rect(0, 0, 1, s)),
            ("right", c + s, c, c, s, rect(c - 1, 0, 1, s)),
        ):
            self.cell(prefix + name, x, y, w, h,
                      under(rect(0, 0, w, h)) + [(ln, linecls, line)])

        for name, x, y, fx, fy in (("topleft", 0, 0, 0, 0), ("topright", c + s, 0, 1, 0),
                                   ("bottomleft", 0, c + s, 0, 1),
                                   ("bottomright", c + s, c + s, 1, 1)):
            def m(pts):  # drawn as top-left, mirrored into place
                return [((c - a) if fx else a, (c - b) if fy else b) for a, b in pts]
            if name in cut:
                t = 2 ** .5
                shapes = under(m([(0, c), (c, 0), (c, c)]))
                shapes.append((m([(0, c), (c, 0), (c, t), (t, c)]), linecls, bracket))
            else:
                shapes = under(m(rect(0, 0, c, c)))
                shapes.append((m([(0, 0), (c, 0), (c, 1), (1, 1), (1, c), (0, c)]),
                               linecls, bracket))
            self.cell(prefix + name, x, y, c, c, shapes)
        if margin is not None:
            self.margins(prefix, margin)
        self.y += 2 * c + s + 10

    def glow(self, c=10, g=12, strength=.16, cut=("topleft", "bottomright")):
        """Accent halo that follows the chamfers. The pieces reach c pixels under
        the frame, because a halo cut at its bounds would draw a right angle."""
        s, t = 16, g + c
        steps = [(i, strength * (1 - i / g) ** 2) for i in range(g)]

        def place(pts, fx, fy):  # drawn at the top left, from the frame's corner
            return [((c - a) if fx else a + g, (c - b) if fy else b + g) for a, b in pts]
        for side, x, y, w, h in (("top", t, 0, s, t), ("bottom", t, t + s, s, t),
                                 ("left", 0, t, t, s), ("right", t + s, t, t, s)):
            shapes = []
            for o, a in steps:
                n, f = (g - o - 1, g - o) if side in ("top", "left") else (c + o, c + o + 1)
                band = [(0, n), (s, n), (s, f), (0, f)]
                shapes.append((band if side in ("top", "bottom") else [(q, p) for p, q in band],
                               "Highlight", a))
            self.cell("shadow-" + side, x, y, w, h, shapes)
        for name, x, y, fx, fy in (("topleft", 0, 0, 0, 0), ("topright", t + s, 0, 1, 0),
                                   ("bottomleft", 0, t + s, 0, 1), ("bottomright", t + s, t + s, 1, 1)):
            k = c if name in cut else 0
            self.cell("shadow-" + name, x, y, t, t,
                      [(place(ring(o, k, c, c), fx, fy), "Highlight", a) for o, a in steps])
        self.cell("shadow-center", t, t, s, s, [])
        self.margins("shadow-", g)
        self.y += 2 * t + s + 10

    def save(self, path):
        write(path, f'<svg xmlns="http://www.w3.org/2000/svg" width="260" height="{self.y}" '
                    f'viewBox="0 0 260 {self.y}">{self.style}\n' + "\n".join(self.parts) + "\n</svg>\n")


def build_style():
    out = DIST / "plasma/desktoptheme/Kathode"
    # Plasma asks for these variants by folder, and would fall back to Breeze.
    for variant, bg in (("", .86), ("translucent/", .66), ("solid/", 1), ("opaque/", 1)):
        for name, margin, c in (("dialogs/background", 8, 10), ("widgets/background", 12, 12),
                                ("widgets/panel-background", 4, 8), ("widgets/tooltip", 8, 8)):
            svg = Svg()
            svg.frame(c=c, bg=bg, margin=margin)
            svg.frame("mask-", c=c, bg=1, line=0, bracket=0)
            svg.glow(c)
            if name.endswith("panel-background"):
                svg.margins("thick-", 8)
                svg.hint("thick-center", 8, 8)
            svg.save(out / f"{variant}{name}.svg")
    svg = Svg()
    svg.frame(c=12, bg=.45, line=.3, margin=12)
    svg.save(out / "widgets/translucentbackground.svg")

    svg = Svg()
    for state, tint, line, bracket in (("normal", 0, 0, 0), ("hover", .10, .25, .9),
                                       ("selected", .18, .45, 1), ("selected+hover", .26, .6, 1)):
        svg.frame(state + "-", c=6, bg=0, line=line, bracket=bracket, margin=4,
                  fill=[("Highlight", tint)])
    svg.save(out / "widgets/viewitem.svg")

    svg = Svg()
    for state, tint, line, bracket, cls in (
            ("normal", .04, .15, .4, "Highlight"), ("minimized", 0, .08, .2, "Highlight"),
            ("hover", .14, .35, 1, "Highlight"), ("focus", .22, .55, 1, "Highlight"),
            ("progress", .30, 0, 0, "Highlight"), ("attention", .28, .7, 1, "NegativeText")):
        svg.frame(state + "-", c=6, bg=0, line=line, bracket=bracket, margin=4,
                  linecls=cls, fill=[(cls, tint)])
    svg.save(out / "widgets/tasks.svg")

    # Same shapes as the Kvantum style, so Plasma and the applications match.
    svg = Svg()
    svg.hint("hint-focus-over-base", 2, 2)
    for state, bg, tint, line, margin in (("base", 1, .02, .4, 6), ("hover", 0, 0, .8, 0),
                                          ("focus", 0, 0, 1, 0), ("focusframe", 0, 0, 1, 0)):
        svg.frame(state + "-", c=6, bg=bg, line=line, bracket=line, margin=margin or .001,
                  fill=[("Highlight", tint)])
    svg.save(out / "widgets/lineedit.svg")

    svg = Svg()
    for state, bg, tint, line, margin in (
            ("normal", 1, .11, .5, 6), ("hover", 0, .1, 1, 0), ("focus", 0, .06, 1, 0),
            ("pressed", 1, .36, 1, 6), ("toolbutton-hover", 0, .12, .6, 4),
            ("toolbutton-focus", 0, 0, 1, 0), ("toolbutton-pressed", 0, .3, 1, 4)):
        svg.frame(state + "-", c=6, bg=bg, line=line, bracket=line, margin=margin or .001,
                  fill=[("Highlight", tint)])
    svg.frame("mask-normal-", c=6, bg=1, line=0, bracket=0)
    svg.save(out / "widgets/button.svg")

    svg = Svg()
    for prefix, a in (("groove-", .22), ("groove-highlight-", 1)):
        for name, x, y in (("topleft", 0, 0), ("top", 2, 0), ("topright", 4, 0), ("left", 0, 2),
                           ("center", 2, 2), ("right", 4, 2), ("bottomleft", 0, 4), ("bottom", 2, 4),
                           ("bottomright", 4, 4)):
            svg.cell(prefix + name, x, y, 2, 2, [([(0, 0), (2, 0), (2, 2), (0, 2)], "Highlight", a)])
        svg.y += 16
    for way in ("horizontal", "vertical"):
        for name, shapes in (
                ("handle", [(hexagon(10, 10, 9), "Background", 1), (hexagon(10, 10, 9, 1.3), "Highlight", 1),
                            (hexagon(10, 10, 3), "Highlight", 1)]),
                ("hover", [(hexagon(10, 10, 9, 1.8), "Text", 1), (hexagon(10, 10, 3.6), "Text", 1)]),
                ("focus", [(hexagon(10, 10, 9, 1.8), "Text", 1)])):
            svg.cell(f"{way}-slider-{name}", 0, 0, 20, 20, shapes)
            svg.y += 30
    svg.hint("hint-handle-size", 20, 20)
    svg.save(out / "widgets/slider.svg")

    write(out / "metadata.json", json.dumps({"KPlugin": {
        "Id": "Kathode", "Name": "Kathode", "Version": VERSION, "License": "GPL-3.0-or-later",
        "Description": "Sci-fi terminal HUD style. Follows the active color scheme.",
        "Authors": [{"Name": "Kathode contributors"}]},
        "KPackageStructure": "Plasma/Theme", "X-Plasma-API": "5.0"}, indent=4) + "\n")
    write(out / "plasmarc", "[AdaptiveTransparency]\nenabled=true\n\n"
                            "[BlurBehindEffect]\nenabled=true\n")


# ----------------------------------------------------------- Window decoration

GLOW, SIDE, BAR, CUT, STRETCH = 12, 14, 30, 11, 16


def hexagon(x, y, r, line=0):
    """Point-up hexagon like the logo; line gives only its outline, that thick."""
    def ring(r):
        return [(x + r * math.sin(math.pi * i / 3), y - r * math.cos(math.pi * i / 3)) for i in range(7)]
    return ring(r) + ring(r - line)[::-1] if line else ring(r)[:6]


def outline(o, cut, w, h):
    """Top-left corner path of a chamfered frame grown outwards by o pixels."""
    k = cut - .4142 * o
    return [(-o, h), (-o, k), (k, -o), (w, -o)]


def ring(o, cut, w, h):
    """The band between o and o + 1 pixels outside that path."""
    return outline(o + 1, cut, w, h) + outline(o, cut, w, h)[::-1]


def frame_pieces(svg, prefix, bg, line, bar_line, glow, bad=None):
    """Aurorae frame: glow in the padding, chamfered title bar, thin sides."""
    g, s = GLOW, STRETCH
    steps = [(i, glow * (1 - i / g) ** 2) for i in range(g)] if glow else []

    def corner(name, x, y, w, h, cut, fx, fy, bar):
        shapes = [(ring(o, cut, w, h), "Highlight", a) for o, a in steps]
        shapes.append(([(0, h), (0, cut), (cut, 0), (w, 0), (w, h)], "Background", bg))
        shapes.append((ring(-1, cut, w, h), "Highlight", line))
        if bar:
            shapes.append(([(1, h - 1), (w, h - 1), (w, h), (1, h)], "Highlight", bar_line))
        W, H = w + g, h + g

        def put(pts):
            return [((W - a - g) if fx else a + g, (H - b - g) if fy else b + g) for a, b in pts]
        svg.cell(prefix + name, x, y, W, H, [(put(p), c, a) for p, c, a in shapes])

    def edge(name, x, y, w, h, depth, side, bar=False):
        """depth runs inwards from the outer end of the glow."""
        def band(a, b):
            return {"top": [(0, a), (w, a), (w, b), (0, b)],
                    "bottom": [(0, h - a), (w, h - a), (w, h - b), (0, h - b)],
                    "left": [(a, 0), (b, 0), (b, h), (a, h)],
                    "right": [(w - a, 0), (w - b, 0), (w - b, h), (w - a, h)]}[side]
        shapes = [(band(g - o - 1, g - o), "Highlight", a) for o, a in steps]
        shapes += [(band(g, depth), "Background", bg), (band(g, g + 1), "Highlight", line)]
        if bar:
            shapes.append((band(depth - 1, depth), "Highlight", bar_line))
        svg.cell(prefix + name, x, y, w, h, shapes)

    a, b, c = g + SIDE, g + BAR, g + SIDE  # left/right, top, bottom thickness
    corner("topleft", 0, 0, SIDE, BAR, CUT, 0, 0, True)
    edge("top", a, 0, s, b, b, "top", True)
    corner("topright", a + s, 0, SIDE, BAR, 0, 1, 0, True)
    edge("left", 0, b, a, s, a, "left")
    svg.cell(prefix + "center", a, b, s, s, [([(0, 0), (s, 0), (s, s), (0, s)], "Background", bg)])
    edge("right", a + s, b, a, s, a, "right")
    corner("bottomleft", 0, b + s, SIDE, SIDE, 0, 0, 1, False)
    edge("bottom", a, b + s, s, c, c, "bottom")
    corner("bottomright", a + s, b + s, SIDE, SIDE, 0, 1, 1, False)
    svg.y += b + s + c + 10


def stroke(x1, y1, x2, y2, t=1.3):
    """A line as a filled quad."""
    d = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / d * t / 2, (x2 - x1) / d * t / 2
    return [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]


def path(*pts, closed=False, t=1.3):
    pts = list(pts) + ([pts[0]] if closed else [])
    return [stroke(*a, *b, t) for a, b in zip(pts, pts[1:])]


GLYPHS = {  # on a 20 px square
    "close": path((6.9, 6.9), (13.1, 13.1)) + path((13.1, 6.9), (6.9, 13.1)),
    "minimize": path((6, 10), (14, 10), t=1.6),
    "maximize": [hexagon(10, 10, 4.6, 1.3)],
    "restore": [hexagon(10, 10, 3.6)],
    "alldesktops": path((10, 5.5), (14.5, 10), (10, 14.5), (5.5, 10), closed=True),
    "keepabove": path((5.5, 11.5), (10, 7), (14.5, 11.5)) + path((5.5, 14), (14.5, 14)),
    "keepbelow": path((5.5, 8.5), (10, 13), (14.5, 8.5)) + path((5.5, 6), (14.5, 6)),
    "shade": path((5.5, 6.5), (14.5, 6.5)) + path((6.5, 13.5), (10, 10), (13.5, 13.5)),
    "help": path((7, 7.5), (8.5, 5.5), (11.5, 5.5), (13, 7.5), (10, 10), (10, 12)) + path((10, 13.5), (10, 15)),
    "appmenu": path((5.5, 6.5), (14.5, 6.5)) + path((5.5, 10), (14.5, 10)) + path((5.5, 13.5), (14.5, 13.5)),
}


def build_decoration(name, p):
    # Literal colors, one theme per palette: Aurorae does not follow the scheme.
    style = (f"<style type=\"text/css\">.ColorScheme-Text{{color:{p['bright']}}}"
             f".ColorScheme-Background{{color:rgb({mix(p['bg'], p['accent'], .05)})}}"
             f".ColorScheme-Highlight{{color:{p['accent']}}}"
             f".ColorScheme-NegativeText{{color:{p['bad']}}}</style>")
    out = DIST / f"aurorae/themes/Kathode{name}"
    svg = Svg(style)
    frame_pieces(svg, "decoration-", 1, .85, .4, .2)
    frame_pieces(svg, "decoration-inactive-", 1, .3, .15, .06)
    frame_pieces(svg, "mask-", 1, 1, 0, 0)
    box = [(0, 0), (16, 0), (16, BAR), (0, BAR)]
    rule = [(0, BAR - 1), (16, BAR - 1), (16, BAR), (0, BAR)]
    for prefix, a in (("decoration-maximized-", .5), ("decoration-maximized-inactive-", .2)):
        svg.cell(prefix + "center", 0, 0, 16, BAR, [(box, "Background", 1), (rule, "Highlight", a)])
        svg.y += BAR + 10
    svg.save(out / "decoration.svg")

    # The three main buttons are the cells of the logo; the others stay plain signs.
    shift = lambda pts: [(x + 1, y + 1) for x, y in pts]  # glyphs are drawn on 20 px
    cell, rim = hexagon(11, 11, 10.5), hexagon(11, 11, 10.5, 1.2)
    main = ("close", "minimize", "maximize", "restore")
    for button, lines in GLYPHS.items():
        svg = Svg(style)
        warm = "NegativeText" if button == "close" else "Highlight"
        for state, ink, a, fill in (("active", "Highlight", .95, 0), ("inactive", "Highlight", .4, 0),
                                    ("hover", "Text", 1, .34), ("pressed", "Text", 1, .6),
                                    ("deactivated", "Highlight", .2, 0)):
            shapes = [(cell, warm, fill)] + [(shift(l), ink, a) for l in lines]
            if button in main:
                shapes.append((rim, warm if fill else ink, 1 if fill else a * .55))
            svg.cell(f"{state}-center", 0, 0, 22, 22, shapes)
            svg.y += 30
        svg.save(out / f"{button}.svg")

    write(out / f"Kathode{name}rc", f"""[General]
ActiveTextColor={mix(p['accent'], p['bright'], .75)}
InactiveTextColor={mix(p['accent'], p['bg'], .45)}
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=120
Shadow=true

[Layout]
BorderLeft=3
BorderRight=3
BorderBottom=3
TitleEdgeTop=4
TitleEdgeBottom=4
TitleEdgeLeft=12
TitleEdgeRight=6
TitleEdgeTopMaximized=4
TitleEdgeBottomMaximized=4
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=6
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight=22
ButtonWidth=22
ButtonHeight=22
ButtonSpacing=4
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop={GLOW}
PaddingBottom={GLOW}
PaddingLeft={GLOW}
PaddingRight={GLOW}
""")
    # Aurorae still reads the old desktop format, not metadata.json.
    write(out / "metadata.desktop", f"""[Desktop Entry]
Name=Kathode {name}
Comment=Sci-fi terminal HUD window frame
X-KDE-PluginInfo-Author=Kathode contributors
X-KDE-PluginInfo-Name=Kathode{name}
X-KDE-PluginInfo-Version={VERSION}
X-KDE-PluginInfo-License=GPL-3.0-or-later
""")


# ------------------------------------------------------- Color schemes, Konsole

def build_palette(name, p):
    acc, hi, bg = p["accent"], p["bright"], p["bg"]
    text = mix(acc, hi, .75)
    common = {
        "ForegroundNormal": text, "ForegroundActive": mix(acc, acc, 0),
        "ForegroundInactive": mix(acc, bg, .38), "ForegroundLink": mix(acc, hi, .25),
        "ForegroundVisited": mix(acc, hi, .5), "ForegroundNegative": mix(p["bad"], hi, .1),
        "ForegroundNeutral": mix(p["warn"], hi, .1), "ForegroundPositive": mix(p["good"], hi, .1),
        "DecorationFocus": mix(acc, acc, 0), "DecorationHover": mix(acc, hi, .3)}
    out = []

    def section(title, values):
        out.append(f"[{title}]\n" + "".join(f"{k}={v}\n" for k, v in values.items()))

    section("ColorEffects:Disabled", {
        "Color": mix(bg, acc, .2), "ColorAmount": 0, "ColorEffect": 0, "ContrastAmount": .6,
        "ContrastEffect": 1, "IntensityAmount": 0, "IntensityEffect": 0})
    section("ColorEffects:Inactive", {
        "ChangeSelectionColor": "false", "Color": mix(bg, acc, .2), "ColorAmount": 0,
        "ColorEffect": 0, "ContrastAmount": .15, "ContrastEffect": 1, "Enable": "false",
        "IntensityAmount": 0, "IntensityEffect": 0})
    for group, base, alt in (("View", .02, .05), ("Window", .055, .09), ("Button", .11, .16),
                             ("Tooltip", .06, .1), ("Complementary", .03, .07), ("Header", .04, .08)):
        section(f"Colors:{group}", {"BackgroundNormal": mix(bg, acc, base),
                                    "BackgroundAlternate": mix(bg, acc, alt), **common})
    dark = mix(bg, bg, 0)
    section("Colors:Selection", {
        **common, "BackgroundNormal": mix(acc, bg, .12), "BackgroundAlternate": mix(acc, bg, .3),
        **{k: dark for k in ("ForegroundNormal", "ForegroundActive", "ForegroundInactive",
                             "ForegroundLink", "ForegroundVisited", "ForegroundNegative",
                             "ForegroundNeutral", "ForegroundPositive")}})
    section("General", {"ColorScheme": f"Kathode{name}", "Name": f"Kathode {name}",
                        "shadeSortColumn": "true"})
    section("KDE", {"contrast": 4})
    section("WM", {"activeBackground": mix(bg, acc, .06), "activeBlend": mix(acc, acc, 0),
                   "activeForeground": text, "inactiveBackground": mix(bg, acc, .03),
                   "inactiveBlend": mix(acc, bg, .6), "inactiveForeground": mix(acc, bg, .45)})
    write(DIST / f"color-schemes/Kathode{name}.colors", "\n".join(out))

    # Terminal: real ANSI hues (tools rely on them) pulled towards the accent.
    ansi = ["#1c2329", p["bad"], p["good"], p["warn"], "#5b9dff", "#c792ea", "#4fd6d6", hi]
    ground = mix(bg, acc, .07)  # opaque and tinted, like the terminal widget
    k = [f"[General]\nDescription=Kathode {name}\nOpacity=1\nBlur=false\nWallpaper=\n",
         f"[Background]\nColor={ground}\n", f"[BackgroundIntense]\nColor={mix(bg, acc, .12)}\n",
         f"[BackgroundFaint]\nColor={ground}\n", f"[Foreground]\nColor={text}\n",
         f"[ForegroundIntense]\nColor={mix(hi, hi, 0)}\nBold=true\n",
         f"[ForegroundFaint]\nColor={mix(acc, bg, .4)}\n"]
    for i, col in enumerate(ansi):
        lift = "#8fa3ad" if i == 0 else "#ffffff"
        k += [f"[Color{i}]\nColor={mix(col, acc, .12)}\n",
              f"[Color{i}Intense]\nColor={mix(col, lift, .35)}\n",
              f"[Color{i}Faint]\nColor={mix(col, bg, .4)}\n"]
    write(DIST / f"konsole/Kathode{name}.colorscheme", "\n".join(k))
    write(DIST / f"konsole/Kathode {name}.profile", f"""[Appearance]
ColorScheme=Kathode{name}

[Cursor Options]
CursorShape=0
CustomCursorColor={mix(acc, acc, 0)}
UseCustomCursorColor=true

[General]
Name=Kathode {name}
Parent=FALLBACK/
TerminalMargin=12

[Scrolling]
ScrollBarPosition=2

[Terminal Features]
BlinkingCursorEnabled=true
""")

    lnf = DIST / f"plasma/look-and-feel/kathode.{name.lower()}"
    shutil.copytree(SRC / "look-and-feel", lnf)
    write(lnf / "metadata.json", json.dumps({"KPlugin": {
        "Id": f"kathode.{name.lower()}", "Name": f"Kathode {name}", "Version": VERSION,
        "License": "GPL-3.0-or-later", "Description": "Sci-fi terminal HUD for Plasma",
        "Authors": [{"Name": "Kathode contributors"}]},
        "KPackageStructure": "Plasma/LookAndFeel",
        "X-Plasma-APIVersion": "2"}, indent=4) + "\n")
    write(lnf / "contents/defaults",
          f"[kdeglobals][General]\nColorScheme=Kathode{name}\n\n"
          "[kdeglobals][KDE]\nwidgetStyle=Breeze\n\n[plasmarc][Theme]\nname=Kathode\n\n"
          "[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\n"
          f"theme=__aurorae__svg__Kathode{name}\n\n"
          f"[kdeglobals][Icons]\nTheme=Kathode\n[kcminputrc][Mouse]\ncursorTheme=Kathode{name}\n"
          "[kdeglobals][General]\nfont=Chakra Petch,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\nmenuFont=Chakra Petch,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\ntoolBarFont=Chakra Petch,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\nsmallestReadableFont=Chakra Petch,8,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\nfixed=JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1\n"
          # Plasma before 6.8.4 only applies fonts if this key is (wrongly) in General.
          "activeFont=Chakra Petch,10,-1,5,600,0,0,0,0,0,0,0,0,0,0,1\n"
          "[kdeglobals][WM]\nactiveFont=Chakra Petch,10,-1,5,600,0,0,0,0,0,0,0,0,0,0,1\n"
          f"[ksplashrc][KSplash]\nTheme=kathode.{name.lower()}\n")
    splash = (SRC / "splash/Splash.qml").read_text(encoding="utf-8")
    for key in ("accent", "bright", "bg"):
        splash = splash.replace(f"@{key}@", p[key])
    write(lnf / "contents/splash/Splash.qml", splash)
    shots = SRC / "previews" / name.lower()
    if shots.is_dir():
        shutil.copytree(shots, lnf / "contents/previews")
    build_decoration(name, p)
    kv = DIST / f"Kvantum/Kathode{name}"
    write(kv / f"Kathode{name}.svg", kvantum.build_svg(p, mix))
    write(kv / f"Kathode{name}.kvconfig", kvantum.build_config(name, p, mix))


# ----------------------------------------------------------------- Translations

def compile_po(po, mo):
    """Minimal .po to .mo: singular messages, multi-line strings allowed."""
    msgs, cur, key = {}, {}, None

    def flush():
        # The header is kept even when fuzzy; other untranslated entries fall back.
        if "msgid" in cur and cur.get("msgstr"):
            ident = cur["msgid"]
            if "msgctxt" in cur:
                ident = cur["msgctxt"] + "\x04" + ident
            msgs[ident.encode()] = cur["msgstr"].encode()

    for line in po.read_text(encoding="utf-8").splitlines() + [""]:
        m = re.match(r'(msgctxt|msgid|msgstr)?\s*(".*")$', line.strip())
        if not m:
            continue
        if m[1]:
            if m[1] == "msgctxt" or (m[1] == "msgid" and key != "msgctxt"):
                flush()
                cur = {}
            key = m[1]
            cur[key] = ""
        cur[key] += json.loads(m[2])
    flush()

    items = sorted(msgs.items())
    n = len(items)
    pos = 28 + 16 * n
    tables, blob = [[], []], b""
    for col in (0, 1):
        for it in items:
            tables[col].append(struct.pack("<II", len(it[col]), pos + len(blob)))
            blob += it[col] + b"\0"
    mo.parent.mkdir(parents=True, exist_ok=True)
    mo.write_bytes(struct.pack("<7I", 0x950412de, 0, n, 28, 28 + 8 * n, 0, 28 + 16 * n)
                   + b"".join(tables[0] + tables[1]) + blob)


# ------------------------------------------------------------------- Key sounds

def tone(ms, start, end, gain, decay, delay=0):
    """Sine gliding from start to end Hz, exponentially damped."""
    n, skip, phase, out = int(48 * ms), int(48 * delay), 0.0, []
    for i in range(n):
        t = i / n
        phase += 2 * math.pi * (start + (end - start) * t) / 48000
        fade = min(1, i / 24, (n - i) / 96)  # no clicks at either end
        out.append(gain * fade * math.exp(-decay * t) * math.sin(phase))
    return [0.0] * skip + out


def tick(rng, ms, gain, smooth):
    """Damped noise burst; higher smooth gives a duller tick."""
    n, last, out = int(48 * ms), 0.0, []
    for i in range(n):
        last += (rng.uniform(-1, 1) - last) * (1 - smooth)
        out.append(gain * last * math.exp(-6 * i / n))
    return out


def build_key_sounds():
    rng = random.Random(1982)  # fixed seed: identical files on every build
    keys = {}
    keys["space-0"] = [tick(rng, 14, .34, .65), tone(55, 1150, 760, .24, 6)]
    keys["back-0"] = [tick(rng, 9, .28, .4), tone(50, 1500, 820, .20, 5)]
    keys["enter-0"] = [tick(rng, 12, .32, .45), tone(60, 1250, 1300, .22, 4),
                         tone(110, 1880, 1900, .24, 5, delay=45)]
    out = DIST / "keys/sounds"
    out.mkdir(parents=True)
    for f in (SRC / "sounds").iterdir():  # letters: from eDEX-UI, see CREDITS.md
        shutil.copy(f, out / f.name)
    for name, layers in keys.items():
        mixed = [sum(l[i] for l in layers if i < len(l)) for i in range(max(map(len, layers)))]
        with wave.open(str(out / f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(48000)
            w.writeframes(b"".join(struct.pack("<h", round(max(-1, min(1, v)) * 32767))
                                   for v in mixed))


# --------------------------------------------------------------------- Packages

def package(src, dest, domain):
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__"))
    # Packages cannot import each other, so each one ships its own copy.
    for f in sorted((SRC / "shared").glob("*.qml")):
        if not (dest / "contents/ui" / f.name).exists():
            shutil.copy(f, dest / "contents/ui" / f.name)
    meta = json.loads((dest / "metadata.json").read_text(encoding="utf-8"))
    meta["KPlugin"]["Version"] = VERSION
    write(dest / "metadata.json", json.dumps(meta, indent=4, ensure_ascii=False) + "\n")
    for po in sorted((ROOT / "po").glob("*.po")):
        compile_po(po, dest / f"contents/locale/{po.stem}/LC_MESSAGES/{domain}.mo")


def build_login():
    """System-wide login screens, kept apart from the per-user packages."""
    login, out = SRC / "login", DIST / "login"
    globe = SRC / "plasmoids/kathode.globe/contents/ui/GlobeData.js"
    digits = SRC / "plasmoids/kathode.clock/contents/ui/SegmentText.qml"
    scene = login / "scene/LoginScene.qml"

    font = SRC / "fonts/jetbrains-mono"
    for source, name in (("plasmalogin", "kathode.login"), ("lock", "kathode.lock")):
        wall = out / "wallpapers" / name
        shutil.copytree(login / source, wall)
        for f in (scene, globe):
            shutil.copy(f, wall / "contents/ui")
        shutil.copy(font / "JetBrainsMono[wght].ttf", wall / "contents/ui/JetBrainsMono.ttf")
        shutil.copy(font / "OFL.txt", wall / "contents/ui/JetBrainsMono-OFL.txt")

    for name, p in json.loads((ROOT / "palettes.json").read_text()).items():
        theme = out / f"sddm/kathode-{name.lower()}"
        shutil.copytree(login / "sddm", theme)
        for f in (scene, globe, digits):
            shutil.copy(f, theme)
        shutil.copy(font / "JetBrainsMono[wght].ttf", theme / "JetBrainsMono.ttf")
        shutil.copy(font / "OFL.txt", theme / "JetBrainsMono-OFL.txt")
        write(theme / "theme.conf", f"[General]\naccent={p['accent']}\ntext={p['bright']}\n"
                                    f"background={p['bg']}\nerror={p['bad']}\n")
        write(theme / "metadata.desktop", f"""[SddmGreeterTheme]
Name=Kathode {name}
Description=Sci-fi terminal login screen
Author=Kathode contributors
License=GPL-3.0-or-later
Type=sddm-theme
Version={VERSION}
MainScript=Main.qml
ConfigFile=theme.conf
Theme-Id=kathode-{name.lower()}
Theme-API=2.0
QtVersion=6
""")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    build_style()
    build_key_sounds()
    for name, p in json.loads((ROOT / "palettes.json").read_text()).items():
        build_palette(name, p)
    for src in sorted((SRC / "plasmoids").iterdir()):
        package(src, DIST / "plasma/plasmoids" / src.name, f"plasma_applet_{src.name}")
    package(SRC / "wallpaper", DIST / "plasma/wallpapers/kathode.wallpaper",
            "plasma_wallpaper_kathode.wallpaper")
    build_login()
    shutil.copytree(SRC / "fonts", DIST / "fonts/kathode")
    palettes = json.loads((ROOT / "palettes.json").read_text())
    ice = palettes["Ice"]
    print(cursors.build(DIST / "cursors", palettes, mix, write), "pointers")
    print(icons.build(DIST / "icons/Kathode", ice, write), "icons,",
          sounds.build(DIST / "sounds/Kathode", write), "sounds")
    print(f"Kathode {VERSION} built in {DIST}")


if __name__ == "__main__":
    main()
