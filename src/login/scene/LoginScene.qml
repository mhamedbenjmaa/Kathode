// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import "GlobeData.js" as Data

// Backdrop shared by the SDDM theme and the Plasma Login Manager wallpaper.
// Plain QtQuick: SDDM greeters may run without any KDE module.
Rectangle {
    id: root
    // The greeter runs as another user, so the font travels with the scene.
    readonly property string mono: face.status === FontLoader.Ready ? face.font.family : "monospace"
    FontLoader { id: face; source: "JetBrainsMono.ttf" }
    property color accent: "#5fd7e8"
    property color ground: "#05090d"
    property bool showLog: width > height * 1.3
    readonly property real unit: Math.max(9, Math.round(height / 80))
    property date now: new Date()
    color: ground

    readonly property var sun: {
        const d = now.getTime() / 86400000 - 10957.5, rad = Math.PI / 180;
        const g = (357.529 + 0.98560028 * d) * rad;
        const l = (280.459 + 0.98564736 * d + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * rad;
        const e = 23.439 * rad;
        const ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)) / rad;
        const lon = ra - (280.46062 + 360.98564737 * d);
        return {lat: Math.asin(Math.sin(e) * Math.sin(l)) / rad, lon: lon % 360};
    }

    Timer {
        interval: 1000; running: true; repeat: true
        onTriggered: { root.now = new Date(); globe.heading = (globe.heading + 0.75) % 360; globe.requestPaint(); }
    }

    Canvas {
        id: grid
        anchors.fill: parent
        onPaint: {
            const c = getContext("2d"), w = width, h = height, ink = a => Qt.alpha(root.accent, a);
            c.reset();
            c.lineWidth = 1;
            c.strokeStyle = ink(0.05);
            c.beginPath();
            for (let x = Math.round(w / 2) % 40; x < w; x += 40) { c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, h); }
            for (let y = Math.round(h / 2) % 40; y < h; y += 40) { c.moveTo(0, y + 0.5); c.lineTo(w, y + 0.5); }
            c.stroke();
            // Screen brackets
            const m = 20.5, l = 60, k = 14;
            c.strokeStyle = ink(0.6);
            for (const [sx, sy, cut] of [[0, 0, 1], [1, 0, 0], [0, 1, 0], [1, 1, 1]]) {
                const X = v => sx ? w - m - v : m + v, Y = v => sy ? h - m - v : m + v;
                c.beginPath();
                c.moveTo(X(0), Y(l));
                if (cut) { c.lineTo(X(0), Y(k)); c.lineTo(X(k), Y(0)); } else c.lineTo(X(0), Y(0));
                c.lineTo(X(l), Y(0));
                c.stroke();
            }
        }
        Connections {
            target: root
            function onAccentChanged() { grid.requestPaint(); globe.requestPaint(); }
        }
    }

    Canvas {
        id: globe
        property real heading: 10
        width: Math.min(root.width, root.height) * 0.92
        height: width
        anchors.centerIn: parent
        opacity: 0
        NumberAnimation on opacity { to: 1; duration: 1400; easing.type: Easing.OutCubic }
        onPaint: {
            const c = getContext("2d"), rad = Math.PI / 180, R = width / 2 - 14;
            c.reset();
            if (R < 10) return;
            const cl = Math.cos(heading * rad), sl = Math.sin(heading * rad);
            const ct = Math.cos(20 * rad), st = Math.sin(20 * rad);
            const turn = v => {
                const fwd = v[0] * cl + v[1] * sl;
                return [v[1] * cl - v[0] * sl, v[2] * ct - fwd * st, v[2] * st + fwd * ct];
            };
            const trace = lines => {
                c.beginPath();
                for (const line of lines) {
                    let pen = false;
                    for (const p of line) {
                        const q = turn(p);
                        if (q[2] <= 0) { pen = false; continue; }
                        if (pen) c.lineTo(q[0] * R, -q[1] * R); else c.moveTo(q[0] * R, -q[1] * R);
                        pen = true;
                    }
                }
                c.stroke();
            };
            c.translate(width / 2, height / 2);
            c.lineWidth = 1;
            c.strokeStyle = Qt.alpha(root.accent, 0.07);
            trace(Data.graticule);
            c.strokeStyle = Qt.alpha(root.accent, 0.36);
            trace(Data.coast);

            const a = root.sun.lat * rad, o = root.sun.lon * rad;
            const s = turn([Math.cos(a) * Math.cos(o), Math.cos(a) * Math.sin(o), Math.sin(a)]);
            const flat = Math.hypot(s[0], s[1]) || 1e-6, ux = s[0] / flat, uy = s[1] / flat;
            const to = (al, ac) => c.lineTo((al * ux - ac * uy) * R, -(al * uy + ac * ux) * R);
            c.beginPath();
            for (let t = -90; t <= 90; t += 4) to(-Math.cos(t * rad), Math.sin(t * rad));
            for (let t = 90; t >= -90; t -= 4) to(-s[2] * Math.cos(t * rad), Math.sin(t * rad));
            c.closePath();
            c.fillStyle = Qt.alpha(root.ground, 0.6);
            c.fill();

            c.strokeStyle = Qt.alpha(root.accent, 0.4);
            c.beginPath();
            c.arc(0, 0, R, 0, 2 * Math.PI);
            c.stroke();
            // Degree ring
            c.strokeStyle = Qt.alpha(root.accent, 0.28);
            c.beginPath();
            for (let t = 0; t < 360; t += 5) {
                const l = t % 30 ? 4 : 9, x = Math.cos(t * rad), y = Math.sin(t * rad);
                c.moveTo(x * (R + 3), y * (R + 3)); c.lineTo(x * (R + 3 + l), y * (R + 3 + l));
            }
            c.stroke();
        }
    }

    Column {
        id: log
        visible: root.showLog
        x: 48
        y: 48
        property int shown: 0
        readonly property var script: [
            "kathode: login node ready", "display: outputs negotiated", "input: keyboard mapped",
            "input: pointer mapped", "network: link checked", "clock: synchronised",
            "world: terminator computed", "session: locked", "auth: awaiting operator"
        ]
        Timer { interval: 110; running: log.shown < log.script.length; repeat: true; onTriggered: log.shown++ }
        Repeater {
            model: log.shown
            Text {
                required property int index
                text: "[ " + String(index).padStart(2, "0") + " ]  " + log.script[index]
                color: root.accent
                opacity: index === log.script.length - 1 ? 0.95 : 0.45
                font.family: root.mono
                font.pixelSize: root.unit
            }
        }
    }
}
