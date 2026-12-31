# SPDX-License-Identifier: GPL-3.0-or-later
"""Mouse pointers: SVG for Plasma on Wayland, Xcursor images for everything else.

Shapes are drawn on a 32 px square for the nominal size of 24, like Breeze.
The images are computed here from distances to the outlines, so that building
needs nothing but Python.
"""
import json
import math
import os
import struct

SIZES = (24, 32, 48, 64)
FRAMES, DELAY = 12, 60
WIDTH, RIM = 1.6, 1.1  # outline, and dark edge that keeps it visible on light windows


def item(*pts, closed=True, fill="fill", line="line", width=WIDTH):
    return pts, closed, fill if closed else None, line, width


def lines(*paths, line="line", width=WIDTH):
    return [item(*p, closed=False, line=line, width=width) for p in paths]


def turn(items, degrees, x=16, y=16):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return [(tuple((x + (a - x) * c - (b - y) * s, y + (a - x) * s + (b - y) * c) for a, b in pts), *rest)
            for pts, *rest in items]


def flip(items):
    return [(tuple((32 - a, b) for a, b in pts), *rest) for pts, *rest in items]


def ring(x, y, r, start=0):
    return [(x + r * math.sin(math.radians(start + 60 * i)),
             y - r * math.cos(math.radians(start + 60 * i))) for i in range(6)]


def spinner(x, y, r, step, width):
    p = ring(x, y, r, 120 * step / FRAMES)
    sides = [((p[i], p[(i + 1) % 6]), i % 2) for i in range(6)]
    return ([item(*p, line=None, width=0)] + [item(*s, closed=False, line="dim", width=width) for s, odd in sides if odd]
            + [item(*s, closed=False, width=width) for s, odd in sides if not odd]
            + [item(*ring(x, y, r * .3), fill="line", line=None, width=0)])


ARROW = [item((4, 4), (21.5, 11), (21.5, 13.2), (14.2, 14.2), (13.2, 21.5), (11, 21.5))]
BADGE = [item(*ring(23, 23, 6.6))]
POINT_UP = [item((16, 4), (23, 12), (23, 13.5), (18, 13.5), (18, 26), (14, 26), (14, 13.5), (9, 13.5), (9, 12))]
DOUBLE = [item((3.5, 16), (10, 9.5), (11, 9.5), (11, 14.4), (21, 14.4), (21, 9.5), (22, 9.5),
               (28.5, 16), (22, 22.5), (21, 22.5), (21, 17.6), (11, 17.6), (11, 22.5), (10, 22.5))]
SPLIT = lines(((14, 6), (14, 26)), ((18, 6), (18, 26))) + [
    item((3.5, 16), (9, 10.5), (10, 10.5), (10, 21.5), (9, 21.5)),
    item((28.5, 16), (23, 10.5), (22, 10.5), (22, 21.5), (23, 21.5))]
SIDE = lines(((7, 5.5), (25, 5.5)), width=2.2) + [
    item((16, 9), (22.5, 15.5), (22.5, 16.5), (17.6, 16.5), (17.6, 26), (14.4, 26), (14.4, 16.5), (9.5, 16.5), (9.5, 15.5))]
CORNER = lines(((5.5, 19), (5.5, 5.5), (19, 5.5)), width=2.2) + [
    item((9, 9), (18, 9), (18.8, 9.8), (15.4, 13.2), (22.7, 20.5), (20.5, 22.7), (13.2, 15.4), (9.8, 18.8), (9, 18))]
IBEAM = lines(((11.5, 5), (14, 5), (16, 7), (18, 5), (20.5, 5)), ((16, 7), (16, 25)),
              ((11.5, 27), (14, 27), (16, 25), (18, 27), (20.5, 27)))
HAND = [item((11, 5), (12, 4), (14, 4), (15, 5), (15, 12), (18, 12), (18.5, 13), (21.2, 13), (21.7, 14), (24, 14.3),
             (24.6, 15.3), (24.6, 21), (22, 25), (22, 27.5), (12.5, 27.5), (12.5, 25), (6.3, 18.6), (6.3, 16.4),
             (8.5, 15.4), (11, 17.6))] + lines(((15, 12), (15, 17)), ((18.5, 13), (18.5, 17)), ((21.7, 14), (21.7, 17)), width=1.1)
OPEN = [item((9, 16.5), (9, 8), (10, 7), (11.5, 7), (12.5, 8), (12.5, 6), (13.5, 5), (15, 5), (16, 6), (16, 7), (17, 6),
             (18.5, 6), (19.5, 7), (19.5, 10), (20.5, 9), (22, 9), (23, 10), (23, 20.5), (20.5, 25), (20.5, 27.5),
             (11.5, 27.5), (11.5, 25), (5, 18.5), (5, 16.5), (7, 15))] + lines(
    ((12.5, 8), (12.5, 15)), ((16, 7), (16, 15)), ((19.5, 10), (19.5, 15)), width=1.1)
CLOSED = [item((9, 17), (9, 12.5), (10, 11.5), (12.5, 11.5), (13.3, 10.7), (18.7, 10.7), (19.5, 11.7), (22, 12), (23, 13),
               (23, 20.5), (20.5, 25), (20.5, 27.5), (11.5, 27.5), (11.5, 25), (6.5, 20), (6.5, 18))] + lines(
    ((12.5, 11.5), (12.5, 16)), ((16, 10.7), (16, 16)), ((19.5, 11.7), (19.5, 16)), width=1.1)
SLASH = [item(*ring(16, 16, 10.5), line="bad", width=2.4)] + lines(((10.5, 10.5), (21.5, 21.5)), line="bad", width=2.4)
CROSS = lines(((16, 4), (16, 12)), ((16, 20), (16, 28)), ((4, 16), (12, 16)), ((20, 16), (28, 16)))
LENS = [item(*ring(13.5, 13.5, 8.8))] + lines(((20.2, 20.2), (27, 27)), width=3)
PENCIL = [item((4, 28), (6, 21), (20.5, 6.5), (22.5, 6.5), (25.5, 9.5), (25.5, 11.5), (11, 26))] + lines(
    ((17.5, 9.5), (22.5, 14.5)), ((6, 21), (11, 26)), width=1.1)
MOVE = [item(*[p for a in range(4) for p in turn([item((14.5, 14.5), (14.5, 8.5), (11.5, 8.5), (11.5, 7.5), (16, 3),
                                                       (20.5, 7.5), (20.5, 8.5), (17.5, 8.5))], 90 * a)[0][0]])]
X = [item(*[p for a in range(4) for p in turn([item((14.2, 14.2), (14.2, 5.5), (17.8, 5.5))], 90 * a + 45)[0][0]])]


def badge(*paths, line="line"):
    ring_only = [(BADGE[0][0], True, "fill", line, WIDTH)]
    return ARROW + ring_only + lines(*paths, line=line, width=1.5)


PLUS = (((20, 23), (26, 23)), ((23, 20), (23, 26)))
# name: (hot spot, shapes); the two animated ones are lists of frames
CURSORS = {
    "default": ((4, 4), ARROW), "right_ptr": ((28, 4), flip(ARROW)),
    "pointer": ((13, 4), HAND), "openhand": ((16, 16), OPEN), "dnd-move": ((16, 16), CLOSED),
    "text": ((16, 16), IBEAM), "vertical-text": ((16, 16), turn(IBEAM, 90)),
    "crosshair": ((16, 16), CROSS + [item(*ring(16, 16, 1.6), fill="line", line=None, width=0)]),
    "color-picker": ((16, 16), CROSS + [item(*ring(16, 16, 5.5), fill=None)]),
    "cell": ((16, 16), [item(*[p for a in range(4) for p in turn(
        [item((14, 14), (14, 6), (18, 6))], 90 * a)[0][0]])]),
    "help": ((4, 4), badge(((21, 21.4), (22, 20), (24, 20), (25, 21.4), (23, 23.4)), ((23, 25.6), (23, 26.2)))),
    "copy": ((4, 4), badge(*PLUS)),
    "alias": ((4, 4), badge(((20.6, 25.4), (25.2, 20.8)), ((21.8, 20.8), (25.2, 20.8), (25.2, 24.2)))),
    "context-menu": ((4, 4), badge(((20.5, 21), (25.5, 21)), ((20.5, 23), (25.5, 23)), ((20.5, 25), (25.5, 25)))),
    "no-drop": ((4, 4), badge(((20.4, 20.4), (25.6, 25.6)), line="bad")),
    "not-allowed": ((16, 16), SLASH), "pirate": ((16, 16), [(X[0][0], True, "fill", "bad", WIDTH)]),
    "x-cursor": ((16, 16), X), "pencil": ((4, 28), PENCIL),
    "size_hor": ((16, 16), DOUBLE), "size_ver": ((16, 16), turn(DOUBLE, 90)),
    "size_fdiag": ((16, 16), turn(DOUBLE, 45)), "size_bdiag": ((16, 16), turn(DOUBLE, -45)),
    "col-resize": ((16, 16), SPLIT), "row-resize": ((16, 16), turn(SPLIT, 90)), "fleur": ((16, 16), MOVE),
    "up-arrow": ((16, 4), POINT_UP), "right-arrow": ((28, 16), turn(POINT_UP, 90)),
    "down-arrow": ((16, 28), turn(POINT_UP, 180)), "left-arrow": ((4, 16), turn(POINT_UP, -90)),
    "top_side": ((16, 5.5), SIDE), "right_side": ((26.5, 16), turn(SIDE, 90)),
    "bottom_side": ((16, 26.5), turn(SIDE, 180)), "left_side": ((5.5, 16), turn(SIDE, -90)),
    "top_left_corner": ((5.5, 5.5), CORNER), "top_right_corner": ((26.5, 5.5), turn(CORNER, 90)),
    "bottom_right_corner": ((26.5, 26.5), turn(CORNER, 180)), "bottom_left_corner": ((5.5, 26.5), turn(CORNER, -90)),
    "zoom-in": ((13.5, 13.5), LENS + lines(((10, 13.5), (17, 13.5)), ((13.5, 10), (13.5, 17)))),
    "zoom-out": ((13.5, 13.5), LENS + lines(((10, 13.5), (17, 13.5)))),
    "wait": ((16, 16), [spinner(16, 16, 10.5, i, 2.6) for i in range(FRAMES)]),
    "progress": ((4, 4), [ARROW + spinner(23, 23, 6.6, i, 2) for i in range(FRAMES)]),
}

ALIASES = {
    "default": "arrow left_ptr top_left_arrow size-bdiag size-fdiag size-hor size-ver wayland-cursor",
    "pointer": "hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
    "openhand": "grab", "text": "ibeam xterm", "crosshair": "cross tcross", "cell": "plus",
    "dnd-move": "closedhand grabbing move dnd-none 4498f0e0c1937ffe01fd06f973665830 "
                "9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff",
    "help": "left_ptr_help question_arrow whats_this 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "copy": "dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8",
    "alias": "link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
    "no-drop": "forbidden dnd-no-drop", "not-allowed": "circle crossed_circle 03b6e0fcb3499374a867c041f52298f0",
    "pencil": "draft", "fleur": "size_all all-scroll", "up-arrow": "center_ptr",
    "size_hor": "e-resize w-resize ew-resize h_double_arrow sb_h_double_arrow 028006030e0e7ebffc7f7070c0600140",
    "size_ver": "n-resize s-resize ns-resize v_double_arrow sb_v_double_arrow 00008160000006810000408080010102",
    "size_fdiag": "nw-resize se-resize nwse-resize", "size_bdiag": "ne-resize sw-resize nesw-resize",
    "col-resize": "split_h", "row-resize": "split_v", "wait": "watch",
    "progress": "half-busy left_ptr_watch 00000000000000020006000e7e9ffc3f "
                "08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599",
}


def frames(shapes):
    """Lists of shapes: one per frame."""
    return shapes if isinstance(shapes[0], list) else [shapes]


def distance(x, y, segments, closed):
    """Distance to a path, negative inside a closed one."""
    best, inside = 1e9, False
    for ax, ay, dx, dy, length in segments:
        px, py = x - ax, y - ay
        t = (px * dx + py * dy) / length
        t = 0 if t < 0 else 1 if t > 1 else t
        ex, ey = px - t * dx, py - t * dy
        d = ex * ex + ey * ey
        if d < best:
            best = d
        if closed and (ay > y) != (ay + dy > y) and px < dx * (y - ay) / dy:
            inside = not inside
    best = math.sqrt(best)
    return -best if inside else best


def paint(items, scale, side):
    """Pixels as tuples of (color, coverage in 1/16) layers, shared by all palettes."""
    shapes = []
    for pts, closed, fill, line, width in items:
        q = [(a * scale, b * scale) for a, b in pts]
        ends = q[1:] + q[:1] if closed else q[1:]
        seg = [(ax, ay, bx - ax, by - ay, max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9))
               for (ax, ay), (bx, by) in zip(q, ends)]
        reach = (width / 2 + RIM) * scale + 1
        shapes.append((seg, closed, fill, line, width * scale / 2, RIM * scale,
                       min(a for a, _ in q) - reach, max(a for a, _ in q) + reach,
                       min(b for _, b in q) - reach, max(b for _, b in q) + reach))
    cover = lambda d: max(0, min(16, round((d + .5) * 16)))
    pixels = []
    for row in range(side):
        y = row + .5
        for col in range(side):
            x, rim, layers = col + .5, 0, []
            for seg, closed, fill, line, half, edge, x0, x1, y0, y1 in shapes:
                if x < x0 or x > x1 or y < y0 or y > y1:
                    continue
                d = distance(x, y, seg, closed)
                near = d if fill else abs(d)
                rim = max(rim, cover(half + edge - near))
                if fill and (c := cover(-d)):
                    layers.append((fill, c))
                if line and (c := cover(half - abs(d))):
                    layers.append((line, c))
            pixels.append((("rim", rim), *layers) if rim else ())
    return pixels


def svg(items, colors):
    def shape(pts, closed, fill, line, width):
        p = " ".join(f"{a:.2f},{b:.2f}" for a, b in pts)
        return (f'<{"polygon" if closed else "polyline"} points="{p}" fill="{fill}" stroke="{line}" '
                f'stroke-width="{width:g}" stroke-linejoin="round" stroke-linecap="round"/>')
    rim = "".join(shape(p, c, colors["rim"] if f else "none", colors["rim"], w + 2 * RIM) for p, c, f, _, w in items)
    top = "".join(shape(p, c, colors[f] if f else "none", colors[l] if l else "none", w) for p, c, f, l, w in items)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
            f'<g opacity=".7">{rim}</g>{top}</svg>\n')


def build(out, palettes, mix, write):
    """palettes: name -> colors of palettes.json. Returns the number of names per theme."""
    images = {}
    for name, (_, shapes) in CURSORS.items():
        images[name] = [(size, paint(frame, size / 24, math.ceil(32 * size / 24)))
                        for size in SIZES for frame in frames(shapes)]
    for title, p in palettes.items():
        def tone(a, b, t):
            return "#%02x%02x%02x" % tuple(map(int, mix(a, b, t).split(",")))
        colors = {"rim": p["bg"], "fill": tone(p["bg"], p["accent"], .16), "line": tone(p["accent"], p["bright"], .25),
                  "dim": tone(p["bg"], p["accent"], .45), "bad": p["bad"]}
        values = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in colors.items()}
        known = {}

        def pixel(layers):
            r = g = b = a = 0.0
            for color, c in layers:
                k = c / 16 * (.7 if color == "rim" else 1)
                cr, cg, cb = values[color]
                r, g, b, a = cr * k + r * (1 - k), cg * k + g * (1 - k), cb * k + b * (1 - k), k + a * (1 - k)
            return round(a * 255) << 24 | round(r) << 16 | round(g) << 8 | round(b)

        theme = out / f"Kathode{title}"
        (theme / "cursors").mkdir(parents=True)
        for name, ((hx, hy), shapes) in CURSORS.items():
            head, body = [], []
            at = 16 + 12 * len(images[name])
            for size, pixels in images[name]:
                side, scale = math.ceil(32 * size / 24), size / 24
                data = [known[k] if k in known else known.setdefault(k, pixel(k)) for k in pixels]
                delay = DELAY if len(frames(shapes)) > 1 else 0
                chunk = struct.pack("<9I", 36, 0xFFFD0002, size, 1, side, side, int(hx * scale), int(hy * scale), delay)
                chunk += struct.pack(f"<{len(data)}I", *data)
                head.append(struct.pack("<3I", 0xFFFD0002, size, at))
                body.append(chunk)
                at += len(chunk)
            (theme / "cursors" / name).write_bytes(
                b"Xcur" + struct.pack("<3I", 16, 0x10000, len(head)) + b"".join(head + body))
            meta = []
            for i, frame in enumerate(frames(shapes)):
                file = f"{name}-{i + 1:02}.svg" if len(frames(shapes)) > 1 else f"{name}.svg"
                write(theme / "cursors_scalable" / name / file, svg(frame, colors))
                meta.append({"filename": file, "hotspot_x": hx, "hotspot_y": hy, "nominal_size": 24}
                            | ({"delay": DELAY} if len(frames(shapes)) > 1 else {}))
            write(theme / "cursors_scalable" / name / "metadata.json", json.dumps(meta, indent=1) + "\n")
            for alias in ALIASES.get(name, "").split():
                for folder in ("cursors", "cursors_scalable"):
                    os.symlink(name, theme / folder / alias)
        write(theme / "index.theme", f"[Icon Theme]\nName=Kathode {title}\n"
              "Comment=Sci-fi terminal mouse pointers\nInherits=breeze_cursors\n")
    return len(CURSORS) + sum(len(v.split()) for v in ALIASES.values())
