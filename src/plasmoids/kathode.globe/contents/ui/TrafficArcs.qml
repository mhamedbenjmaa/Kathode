// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick

// Arcs between home and the places it talks to. Only repaints while playing.
Canvas {
    id: root
    property real radius
    property real heading
    property real homeLat
    property real homeLon
    property var links: []
    property color outgoing
    property color incoming
    readonly property bool playing: clock.running
    property real elapsed: 0
    property var paths: []

    readonly property int stagger: 260
    readonly property int flight: 1500
    readonly property int fade: 1100

    function vec(lat: real, lon: real): var {
        const a = lat * Math.PI / 180, o = lon * Math.PI / 180;
        return [Math.cos(a) * Math.cos(o), Math.cos(a) * Math.sin(o), Math.sin(a)];
    }
    // Great circle from one point to the other, lifted in the middle.
    function route(from: var, to: var): var {
        const dot = Math.max(-1, Math.min(1, from[0] * to[0] + from[1] * to[1] + from[2] * to[2]));
        const angle = Math.acos(dot), points = [];
        if (angle < 0.01 || angle > 3.13)
            return points;
        const lift = 0.04 + 0.17 * angle / Math.PI, steps = 40;
        for (let i = 0; i <= steps; i++) {
            const t = i / steps, h = 1 + lift * Math.sin(Math.PI * t);
            const p = h * Math.sin((1 - t) * angle) / Math.sin(angle), q = h * Math.sin(t * angle) / Math.sin(angle);
            points.push([p * from[0] + q * to[0], p * from[1] + q * to[1], p * from[2] + q * to[2]]);
        }
        return points;
    }
    function play() {
        const home = vec(homeLat, homeLon);
        paths = links.map(l => {
            const far = vec(l.lat, l.lon);
            return {points: l.in ? route(far, home) : route(home, far), color: l.in ? incoming : outgoing};
        }).filter(p => p.points.length > 0);
        elapsed = 0;
        clock.last = Date.now();
        clock.running = paths.length > 0;
    }
    function stop() {
        clock.running = false;
        paths = [];
        requestPaint();
    }

    Timer {
        id: clock
        property real last: 0
        interval: 40
        repeat: true
        onTriggered: {
            const now = Date.now();
            // A hidden or suspended desktop resumes where it left off.
            root.elapsed += Math.min(120, now - last);
            last = now;
            if (root.elapsed > root.paths.length * root.stagger + root.flight + root.fade)
                root.stop();
            else
                root.requestPaint();
        }
    }

    onPaint: {
        const c = getContext("2d");
        c.reset();
        const R = radius;
        if (R < 10 || paths.length === 0) return;
        const rad = Math.PI / 180;
        const cl = Math.cos(heading * rad), sl = Math.sin(heading * rad);
        const ct = Math.cos(20 * rad), st = Math.sin(20 * rad);
        const turn = v => {
            const fwd = v[0] * cl + v[1] * sl;
            return [v[1] * cl - v[0] * sl, v[2] * ct - fwd * st, v[2] * st + fwd * ct];
        };
        const seen = q => q[2] > 0 || q[0] * q[0] + q[1] * q[1] > 1;
        c.translate(width / 2, height / 2);
        paths.forEach((path, index) => {
            const age = elapsed - index * stagger;
            if (age <= 0 || age > flight + fade) return;
            const x = Math.min(1, age / flight), head = x * x * (3 - 2 * x);
            const last = path.points.length - 1, reach = head * last;
            const left = age > flight ? 1 - (age - flight) / fade : 1;
            const flat = path.points.slice(0, Math.floor(reach) + 1).map(turn);
            const a = path.points[Math.floor(reach)], b = path.points[Math.min(last, Math.floor(reach) + 1)];
            const f = reach % 1, tip = turn(a.map((v, i) => v + (b[i] - v) * f));
            flat.push(tip);

            const draw = (from, alpha, wide) => {
                c.strokeStyle = Qt.alpha(path.color, alpha * left);
                c.lineWidth = wide;
                c.beginPath();
                let pen = false;
                for (let i = from; i < flat.length; i++) {
                    if (!seen(flat[i])) { pen = false; continue; }
                    if (pen) c.lineTo(flat[i][0] * R, -flat[i][1] * R); else c.moveTo(flat[i][0] * R, -flat[i][1] * R);
                    pen = true;
                }
                c.stroke();
            };
            draw(0, 0.5, 1);
            draw(Math.max(0, flat.length - 9), 0.25, 5);
            draw(Math.max(0, flat.length - 9), 1, 1.6);
            if (!seen(tip)) return;
            if (age < flight) {
                c.fillStyle = path.color;
                c.beginPath();
                c.arc(tip[0] * R, -tip[1] * R, 2.4, 0, 2 * Math.PI);
                c.fill();
            } else {
                c.strokeStyle = Qt.alpha(path.color, left);
                c.lineWidth = 1.2;
                c.beginPath();
                c.arc(tip[0] * R, -tip[1] * R, 2 + 11 * (1 - left), 0, 2 * Math.PI);
                c.stroke();
            }
        });
    }
}
