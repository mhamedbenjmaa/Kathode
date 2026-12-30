// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick

// Seven-segment digits drawn as vectors, so no font has to be installed.
// Plain QtQuick: also used by the SDDM theme.
Canvas {
    id: root
    property string text
    property color color: "white"
    property color glowColor: "white"
    readonly property real units: {
        let u = 0;
        for (const ch of text) u += ch === ":" ? 0.32 : 0.72;
        return Math.max(0.1, u - 0.14);
    }
    readonly property real digitHeight: Math.min(height, width / units)

    onTextChanged: requestPaint()
    onColorChanged: requestPaint()
    onGlowColorChanged: requestPaint()

    onPaint: {
        const c = getContext("2d");
        c.reset();
        const h = digitHeight, w = h * 0.58, t = h * 0.095, g = h * 0.012;
        let x = (width - units * h) / 2;
        const y = (height - h) / 2;
        const lit = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
                     "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"};
        const horizontal = (cx, cy) => {
            const l = w / 2 - t / 2 - g;
            c.moveTo(cx - l, cy); c.lineTo(cx - l + t / 2, cy - t / 2);
            c.lineTo(cx + l - t / 2, cy - t / 2); c.lineTo(cx + l, cy);
            c.lineTo(cx + l - t / 2, cy + t / 2); c.lineTo(cx - l + t / 2, cy + t / 2);
            c.closePath();
        };
        const vertical = (cx, cy) => {
            const l = h / 4 - t / 4 - g;
            c.moveTo(cx, cy - l); c.lineTo(cx + t / 2, cy - l + t / 2);
            c.lineTo(cx + t / 2, cy + l - t / 2); c.lineTo(cx, cy + l);
            c.lineTo(cx - t / 2, cy + l - t / 2); c.lineTo(cx - t / 2, cy - l + t / 2);
            c.closePath();
        };
        for (const ch of text) {
            if (ch === ":") {
                c.fillStyle = glowColor;
                c.fillRect(x + h * 0.09 - t / 2, y + h * 0.30, t, t);
                c.fillRect(x + h * 0.09 - t / 2, y + h * 0.62, t, t);
                x += h * 0.32;
                continue;
            }
            const l = x + t / 2, r = x + w - t / 2, m = x + w / 2;
            const up = y + h / 4 + t / 4, down = y + h * 3 / 4 - t / 4;
            const place = {
                a: () => horizontal(m, y + t / 2), g: () => horizontal(m, y + h / 2),
                d: () => horizontal(m, y + h - t / 2), f: () => vertical(l, up),
                b: () => vertical(r, up), e: () => vertical(l, down), c: () => vertical(r, down)
            };
            const on = lit[ch] ?? "";
            for (const seg of "abcdefg") {
                c.beginPath();
                place[seg]();
                c.fillStyle = on.includes(seg) ? color : Qt.alpha(glowColor, 0.07);
                c.fill();
            }
            x += h * 0.72;
        }
    }
}
