# SPDX-License-Identifier: GPL-3.0-or-later
"""Kvantum application style: one SVG and one settings file per palette.

Kvantum builds every control from named SVG pieces: a centre plus eight frame
parts. Shapes are plain fills, never strokes, so pieces meet on whole pixels.
Rules: Theme-Making.pdf and Theme-Config.pdf in Kvantum's doc folder.
"""
import math

STATES = ("normal", "focused", "pressed", "toggled")
CUT, SQUARE = "cut", "square"


class Sheet:
    def __init__(self):
        self.items, self.x, self.y = [], 0, 0

    def add(self, ident, w, h, body=""):
        """One piece; the invisible rectangle fixes its bounds."""
        if self.x + w > 900:
            self.x, self.y = 0, self.y + 48
        self.items.append(f'<g id="{ident}" transform="translate({self.x} {self.y})">'
                          f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>{body}</g>')
        self.x += w + 4

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="940" height="{self.y + 48}">\n'
                + "\n".join(self.items) + "\n</svg>\n")


def poly(points, color, alpha=1.0):
    pts = " ".join(f"{x:g},{y:g}" for x, y in points)
    return f'<polygon points="{pts}" fill="{color}" fill-opacity="{alpha:g}"/>'


def box(x, y, w, h, color, alpha=1.0):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color, alpha)


def frame(s, name, fill=None, line=None, n=6, shape=CUT, sides="tblr", weight=1):
    """fill and line are (color, alpha) or None; cut corners: top left, bottom right."""
    def flat(w, h):
        return box(0, 0, w, h, *fill) if fill else ""

    s.add(name, 12, 12, flat(12, 12))
    edge = {"top": (12, n, 0, 0, 12, weight, "t"), "bottom": (12, n, 0, n - weight, 12, weight, "b"),
            "left": (n, 12, 0, 0, weight, 12, "l"), "right": (n, 12, n - weight, 0, weight, 12, "r")}
    for side, (w, h, x, y, lw, lh, key) in edge.items():
        s.add(f"{name}-{side}", w, h, flat(w, h) + (box(x, y, lw, lh, *line) if line and key in sides else ""))
    for corner in ("topleft", "topright", "bottomleft", "bottomright"):
        top, left = "top" in corner, "left" in corner
        if shape == CUT and corner in ("topleft", "bottomright"):
            flip = (lambda p: p) if top else (lambda p: [(n - a, n - b) for a, b in p])
            body = poly(flip([(n, 0), (n, n), (0, n)]), *fill) if fill else ""
            if line:
                d = 1.42 * weight
                body += poly(flip([(n, 0), (n, d), (d, n), (0, n)]), *line)
        else:
            body = flat(n, n)
            if line:
                if ("t" if top else "b") in sides:
                    body += box(0, 0 if top else n - weight, n, weight, *line)
                if ("l" if left else "r") in sides:
                    y = weight if top and "t" in sides else 0
                    h = n - y - (weight if not top and "b" in sides else 0)
                    body += box(0 if left else n - weight, y, weight, h, *line)
        s.add(f"{name}-{corner}", n, n, body)


def chevron(way, color, alpha=1.0, size=12):
    p = [(2, 4), (6, 8), (10, 4), (10, 5.6), (6, 9.6), (2, 5.6)]
    turn = {"down": lambda x, y: (x, y), "up": lambda x, y: (x, 12 - y),
            "right": lambda x, y: (y, x), "left": lambda x, y: (12 - y, x)}[way]
    return poly([turn(x, y) for x, y in p], color, alpha)


def hexagon(c, r, color, alpha=1.0):
    return poly([(c + r * math.sin(k * math.pi / 3), c - r * math.cos(k * math.pi / 3)) for k in range(6)],
                color, alpha)


def notched(x, y, w, cut, color, alpha=1.0):
    return poly([(x + cut, y), (x + w, y), (x + w, y + w - cut), (x + w - cut, y + w), (x, y + w), (x, y + cut)],
                color, alpha)


def cross(color, alpha=1.0):
    return (poly([(3, 4), (4, 3), (9, 8), (8, 9)], color, alpha)
            + poly([(8, 3), (9, 4), (4, 9), (3, 8)], color, alpha))


def tone(mix):
    """build.py blends to 'r,g,b'; SVG and Kvantum want #rrggbb."""
    return lambda a, b, t: "#%02x%02x%02x" % tuple(map(int, mix(a, b, t).split(",")))


def build_svg(p, mix):
    mix = tone(mix)
    acc, hi, bg = p["accent"], p["bright"], p["bg"]
    view, window, header = mix(bg, acc, .02), mix(bg, acc, .055), mix(bg, acc, .04)
    text, dim = mix(acc, hi, .75), mix(acc, bg, .38)
    s = Sheet()
    # Their presence lets thin frames keep corners as large as frame.expansion / 2.
    for name in ("button", "combo", "tbutton", "lineedit", "itemview", "menuitem"):
        s.add(f"expand-{name}-normal", 12, 12, box(0, 0, 12, 12, bg))
    # Keyboard focus is drawn on the outline itself, not as a box around the text.
    for name in ("button", "tbutton", "combo"):
        s.add(f"expand-{name}-focus", 12, 12, box(0, 0, 12, 12, bg))
        frame(s, f"{name}-focus", None, (hi, 1), weight=2)
    frame(s, "tab-focus", None, (hi, .9), n=4, shape=SQUARE)
    frame(s, "label-focus", None, (acc, .8), n=4)
    frame(s, "group-focus", None, (acc, .8), n=5)
    for name in ("button", "combo"):
        frame(s, f"{name}-normal", (mix(bg, acc, .11), 1), (acc, .5))
        frame(s, f"{name}-focused", (mix(bg, acc, .2), 1), (acc, 1))
        frame(s, f"{name}-pressed", (mix(bg, acc, .42), 1), (hi, 1))
        frame(s, f"{name}-toggled", (mix(bg, acc, .32), 1), (acc, 1))
    frame(s, "tbutton-normal")
    frame(s, "tbutton-focused", (acc, .12), (acc, .6))
    frame(s, "tbutton-pressed", (acc, .35), (acc, 1))
    frame(s, "tbutton-toggled", (acc, .22), (acc, .8))
    s.add("button-default-indicator", 6, 6, poly([(6, 0), (6, 6), (0, 6)], acc))
    frame(s, "lineedit-normal", (view, 1), (acc, .35))
    frame(s, "lineedit-focused", (view, 1), (acc, 1))
    frame(s, "itemview-focused", (acc, .13), (acc, .35), n=4)
    # Dark fill: Dolphin writes the selected place in the normal, light text color.
    frame(s, "itemview-pressed", (mix(bg, acc, .36), 1), (acc, 1), n=4)
    frame(s, "itemview-toggled", (mix(bg, acc, .27), 1), (acc, .7), n=4)
    frame(s, "menu-normal", (mix(bg, acc, .07), 1), (acc, .7), n=5)
    for state in ("pressed", "toggled"):
        frame(s, f"menuitem-{state}", (mix(acc, bg, .12), 1), None, n=4)
        frame(s, f"menubaritem-{state}", (acc, .25), (acc, 1), n=2, shape=SQUARE, sides="b", weight=2)
    frame(s, "menubar-normal", (header, 1), None, n=2, shape=SQUARE)
    frame(s, "toolbar-normal", (header, 1), (acc, .3), n=2, shape=SQUARE, sides="b")
    frame(s, "tooltip-normal", (mix(bg, acc, .08), 1), (acc, .8), n=5)
    frame(s, "common-normal", None, (acc, .28), n=5)
    frame(s, "common-focused", None, (acc, .8), n=5)
    frame(s, "group-normal", (acc, .03), (acc, .3), n=5)
    frame(s, "dock-normal", None, (acc, .2), n=2, shape=SQUARE)
    for state, a in (("normal", .06), ("focused", .16), ("pressed", .3), ("toggled", .2)):
        frame(s, f"header-{state}", (mix(bg, acc, a), 1), (acc, .3), n=2, shape=SQUARE, sides="br")
    frame(s, "tab-normal", (acc, .04), (acc, .35), n=4, shape=SQUARE, sides="b")
    frame(s, "tab-focused", (acc, .12), (acc, .7), n=4, shape=SQUARE, sides="b")
    frame(s, "tab-toggled", (acc, .22), (acc, 1), n=4, shape=SQUARE, sides="b", weight=2)
    frame(s, "tabframe-normal", None, (acc, .28), n=2, shape=SQUARE)
    frame(s, "tabbarframe-normal", n=2)
    frame(s, "progress-normal", (acc, .08), (acc, .35), n=2, shape=SQUARE)
    # Segments, like the boot sequence: the centre is tiled, not stretched.
    for state, a in (("normal", 1), ("disabled", .4)):
        s.add(f"progress-pattern-{state}", 8, 12, box(0, 0, 6, 12, acc, a))
    frame(s, "slider-normal", (acc, .22), None, n=1, shape=SQUARE)
    frame(s, "slider-toggled", (acc, 1), None, n=1, shape=SQUARE)
    s.add("slider-tick-normal", 5, 1, box(0, 0, 5, 1, acc, .5))
    for state, a in (("normal", .35), ("focused", .7), ("pressed", 1)):
        frame(s, f"scrollbarslider-{state}", (acc, a), None, n=2, shape=SQUARE)
    s.add("scrollbargroove-normal", 12, 12)
    frame(s, "focus", None, (acc, .8), n=2, shape=SQUARE)
    s.add("menuitem-separator", 20, 10, box(0, 5, 20, 1, acc, .3))
    s.add("menuitem-tearoff-normal", 20, 8, box(4, 4, 12, 1, acc, .5))
    s.add("header-separator", 2, 12, box(1, 0, 1, 12, acc, .3))

    colors = {"normal": text, "focused": hi, "pressed": hi, "toggled": hi, "disabled": dim}
    for state, col in colors.items():
        a = .5 if state == "disabled" else 1
        for way in ("up", "down", "left", "right"):
            s.add(f"arrow-{way}-{state}", 12, 12, chevron(way, col, a))
            s.add(f"flat-arrow-{way}-{state}", 12, 12, chevron(way, col, a))
            if way in ("left", "right"):  # on the solid highlight
                s.add(f"menuitem-{way}-{state}", 12, 12,
                      chevron(way, bg if state in ("focused", "pressed", "toggled") else col, a))
        c = col
        for way in ("up", "down"):
            s.add(f"spin-{way}-{state}", 12, 12, chevron(way, c, a))
        s.add(f"spin-minus-{state}", 12, 12, box(2, 5.5, 8, 1, c, a))
        s.add(f"spin-plus-{state}", 12, 12, box(2, 5.5, 8, 1, c, a) + box(5.5, 2, 1, 8, c, a))
        s.add(f"carrow-{state}", 12, 12, chevron("down", c, a))
        s.add(f"tree-plus-{state}", 12, 12, chevron("right", c, a))
        s.add(f"tree-minus-{state}", 12, 12, chevron("down", c, a))
        s.add(f"tab-close-{state}", 12, 12, cross(p["bad"] if state in ("focused", "pressed") else c, a))
        rim = notched(2, 2, 8, 2, c, a) + notched(3, 3, 6, 1.6, window)
        s.add(f"mdi-close-{state}", 12, 12, cross(c, a))
        s.add(f"mdi-maximize-{state}", 12, 12, rim)
        s.add(f"mdi-restore-{state}", 12, 12, rim + box(4, 4, 4, 4, c, a))
        s.add(f"mdi-minimize-{state}", 12, 12, box(2, 8, 8, 1.2, c, a))
        s.add(f"mdi-shade-{state}", 12, 12, chevron("up", c, a))
        s.add(f"mdi-menu-{state}", 12, 12, "".join(box(2, y, 8, 1, c, a) for y in (3, 6, 9)))
        s.add(f"slidercursor-{state}", 18, 18, hexagon(9, 9, dim if state == "disabled" else acc)
              + hexagon(9, 7.8, mix(bg, acc, .42 if state == "pressed" else .15)) + hexagon(9, 2.6, c, a))
    for state, edge, inner in (("normal", (acc, .6), (view, 1)), ("focused", (acc, 1), (mix(bg, acc, .16), 1))):
        square = notched(0, 0, 16, 3.5, edge[0], edge[1]) + notched(1, 1, 14, 3.1, *inner)
        hexa = hexagon(8, 8, *edge) + hexagon(8, 6.9, *inner)
        for pre in ("", "item-", "menu-"):
            s.add(f"{pre}checkbox-{state}", 16, 16, square)
            s.add(f"{pre}checkbox-checked-{state}", 16, 16, square + notched(4, 4, 8, 2, acc))
            s.add(f"{pre}checkbox-tristate-{state}", 16, 16, square + box(4, 7, 8, 2, acc))
            if pre != "item-":
                s.add(f"{pre}radio-{state}", 16, 16, hexa)
                s.add(f"{pre}radio-checked-{state}", 16, 16, hexa + hexagon(8, 3.8, acc))
    for state, a in (("normal", .3), ("focused", .8), ("pressed", 1)):
        s.add(f"splitter-grip-{state}", 5, 32, box(2, 0, 1, 32, acc, a))
    s.add("resize-grip-normal", 12, 12, poly([(12, 4), (12, 5.5), (5.5, 12), (4, 12)], acc, .5)
          + poly([(12, 8), (12, 9.5), (9.5, 12), (8, 12)], acc, .5))
    s.add("toolbar-handle", 8, 8, box(3, 1, 1, 6, acc, .4))
    s.add("toolbar-separator", 8, 8, box(4, 0, 1, 8, acc, .3))
    s.add("titlebar-normal", 12, 12, box(0, 0, 12, 12, header))
    s.add("titlebar-focused", 12, 12, box(0, 0, 12, 12, mix(bg, acc, .12)))
    s.add("dial", 40, 40, hexagon(20, 20, acc, .6) + hexagon(20, 18.8, mix(bg, acc, .11)))
    s.add("dial-handle", 8, 8, hexagon(4, 4, acc))
    s.add("dial-notches", 40, 40)
    return s.svg()


def build_config(name, p, mix):
    mix = tone(mix)
    acc, hi, bg = p["accent"], p["bright"], p["bg"]
    text, dim = mix(acc, hi, .75), mix(acc, bg, .38)
    dark = bg
    general = dict(
        author="Kathode contributors", comment=f"Kathode {name}, a sci-fi terminal style", x11drag="none",
        alt_mnemonic="true", left_tabs="true", attach_active_tab="false", mirror_doc_tabs="true",
        group_toolbar_buttons="false", toolbar_item_spacing=2, toolbar_interior_spacing=3,
        spread_progressbar="true", spread_menuitems="false", composite="true", menu_shadow_depth=0,
        tooltip_shadow_depth=0, scroll_width=10, scroll_arrows="false", scroll_min_extent=40,
        transient_scrollbar="false", slider_width=4, slider_handle_width=18, slider_handle_length=18,
        tickless_slider_handle_size=18, center_toolbar_handle="true", check_size=16,
        textless_progressbar="false", progressbar_thickness=10, menubar_mouse_tracking="true",
        toolbutton_style=1, click_behavior=0, translucent_windows="false", blurring="false",
        popup_blurring="false", vertical_spin_indicators="false", inline_spin_indicators="true",
        inline_spin_separator="true", spin_button_width=24, fill_rubberband="false",
        merge_menubar_with_toolbar="true", small_icon_size=16, large_icon_size=32, button_icon_size=16,
        toolbar_icon_size=22, combo_as_lineedit="false", square_combo_button="false", combo_menu="true",
        hide_combo_checkboxes="true", combo_focus_rect="false", spread_header="true", layout_spacing=6,
        layout_margin=9, submenu_overlap=0, animate_states="true", tree_branch_line="false",
        no_inactiveness="true", respect_DE="true", scrollable_menu="false", submenu_delay=150)
    colors = {
        "window.color": mix(bg, acc, .055), "base.color": mix(bg, acc, .02), "alt.base.color": mix(bg, acc, .05),
        "button.color": mix(bg, acc, .11), "light.color": mix(bg, acc, .3), "mid.light.color": mix(bg, acc, .2),
        "dark.color": bg, "mid.color": mix(bg, acc, .15), "highlight.color": mix(bg, acc, .4),
        "inactive.highlight.color": mix(bg, acc, .4), "text.color": text, "window.text.color": text,
        "button.text.color": text, "disabled.text.color": mix(acc, bg, .55), "tooltip.text.color": text,
        "highlight.text.color": hi, "inactive.highlight.text.color": hi, "link.color": mix(acc, hi, .25), "link.visited.color": mix(acc, hi, .5),
        "progress.indicator.text.color": text}
    hacks = dict(transparent_ktitle_label="true", transparent_dolphin_view="false", transparent_menutitle="true",
                 transparent_arrow_button="true", respect_darkness="true", force_size_grip="false",
                 iconless_pushbutton="false", iconless_menu="false", disabled_icon_opacity=40,
                 normal_default_pushbutton="true", single_top_toolbar="false", middle_click_scroll="false")

    def edges(key, *v):
        t, b, l, r = v * 4 if len(v) == 1 else v
        return {f"{key}.top": t, f"{key}.bottom": b, f"{key}.left": l, f"{key}.right": r}

    def words(normal, focus=None, press=None, toggle=None):
        return {"text.normal.color": normal, "text.focus.color": focus or normal,
                "text.press.color": press or focus or normal, "text.toggle.color": toggle or press or focus or normal}

    def element(ident):
        return {"frame.element": ident, "interior.element": ident}

    root = "PanelButtonCommand"
    parts = {
        root: {"frame": "true", "interior": "true", **element("button"), **edges("frame", 3),
               **edges("text.margin", 2, 2, 5, 5), "text.margin": 1, "text.iconspacing": 5, "text.shadow": 0, "focusFrame": "true",
               "indicator.element": "arrow", "indicator.size": 11, "frame.expansion": 12,
               "min_width": "+0.3font", "min_height": "+0.3font", **words(text, hi, hi, hi)},
        "PanelButtonTool": {},
        "ToolbarButton": {**element("tbutton"), "indicator.element": "flat-arrow"},
        "Dock": {"frame.expansion": 0, **element("dock"), "interior": "false", **edges("frame", 1)},
        "DockTitle": {"frame": "false", "interior": "false", "text.bold": "true", **words(acc)},
        "IndicatorSpinBox": {**element("lineedit"), "indicator.element": "spin", "indicator.size": 11},
        "RadioButton": {"frame.element": "label", **edges("frame", 4), "frame.expansion": 0, "interior.element": "radio", **edges("text.margin", 2, 2, 3, 3)},
        "CheckBox": {"frame.element": "label", **edges("frame", 4), "frame.expansion": 0, "interior.element": "checkbox", **edges("text.margin", 2, 2, 3, 3)},
        "GenericFrame": {"frame.expansion": 0, **element("common"), "interior": "false", **edges("frame", 2)},
        "LineEdit": {**element("lineedit"), **edges("text.margin", 2, 2, 3, 3)},
        "ComboBox": {**element("combo"), "indicator.element": "carrow"},
        "DropDownButton": {"indicator.element": "arrow-down"},
        "IndicatorArrow": {"indicator.element": "arrow", "indicator.size": 11},
        "ToolboxTab": {"frame.expansion": 0, **element("tab"), **edges("frame", 4)},
        "Tab": {"frame.expansion": 0, **element("tab"), **edges("frame", 4), **edges("text.margin", 2, 2, 8, 8),
                "indicator.element": "tab", "indicator.size": 12, **words(dim, text, acc, acc)},
        "TabFrame": {"frame.expansion": 0, **element("tabframe"), "interior": "false", **edges("frame", 2)},
        "TabBarFrame": {"frame": "false", "interior": "false"},
        "TreeExpander": {"frame": "false", "interior": "false", "indicator.element": "tree", "indicator.size": 11},
        "HeaderSection": {"frame.expansion": 0, **element("header"), **edges("frame", 2), **edges("text.margin", 2, 2, 4, 4),
                          "text.bold": "true", **words(acc, hi, hi, hi)},
        "SizeGrip": {"indicator.element": "resize-grip"},
        "Toolbar": {**element("toolbar"), "indicator.element": "toolbar", "indicator.size": 5,
                    **edges("frame", 0, 1, 0, 0), **words(text)},
        "Slider": {"focusFrame": "false", "frame.expansion": 0, **element("slider"), **edges("frame", 1)},
        "SliderCursor": {"frame": "false", "interior.element": "slidercursor"},
        "Progressbar": {"frame.expansion": 0, **element("progress"), **edges("frame", 2), "text.margin": 0, "text.bold": "true",
                        **words(text)},
        "ProgressbarContents": {"frame.expansion": 0, "frame": "false", "interior.element": "progress-pattern",
                                "interior.x.patternsize": 8, "interior.y.patternsize": 0},
        "ItemView": {**element("itemview"), **edges("frame", 3), "frame.expansion": 8, **edges("text.margin", 1, 1, 3, 3),
                     "min_height": 0, **words(text, hi, hi, hi)},
        "Splitter": {"frame": "false", "interior": "false", "indicator.element": "splitter-grip", "indicator.size": 32},
        "Scrollbar": {"indicator.element": "arrow", "indicator.size": 8},
        "ScrollbarSlider": {**element("scrollbarslider"), **edges("frame", 2)},
        "ScrollbarGroove": {"frame": "false", "interior": "false"},
        "Menu": {"frame.expansion": 0, **element("menu"), **edges("frame", 5), **words(text)},
        "MenuItem": {**element("menuitem"), **edges("frame", 3), "frame.expansion": 8, **edges("text.margin", 2, 2, 5, 5),
                     "indicator.element": "menuitem", "min_height": 0, **words(text, dark, dark, dark)},
        "MenuBar": {**element("menubar"), "frame": "false", **words(text)},
        "MenuBarItem": {"frame.expansion": 0, **element("menubaritem"), **edges("frame", 2), **edges("text.margin", 2, 2, 5, 5),
                        **words(text, hi, hi, hi)},
        "TitleBar": {"frame": "false", "interior.element": "titlebar", "indicator.element": "mdi",
                     "indicator.size": 12, "text.bold": "true", **words(dim, acc)},
        "GroupBox": {"frame.expansion": 0, **element("group"), **edges("frame", 5), "text.bold": "true", **words(acc)},
        "ToolTip": {"frame.expansion": 0, **element("tooltip"), **edges("frame", 5), **words(text)},
        "StatusBar": {"frame": "false", "interior": "false"},
        "Window": {"frame": "false", "interior": "false"},
        "Focus": {"frame": "true", "frame.element": "focus", **edges("frame", 2), "frame.expansion": 0},
    }
    out = []
    for title, values in [("%General", general), ("GeneralColors", colors), ("Hacks", hacks), *parts.items()]:
        inherit = [f"inherits={root}"] if title in parts and title != root else []
        out.append("\n".join([f"[{title}]", *inherit, *(f"{k}={v}" for k, v in values.items())]))
    return "\n\n".join(out) + "\n"
