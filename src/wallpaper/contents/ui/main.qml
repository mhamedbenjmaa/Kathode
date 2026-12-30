// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

// Painted once, then static: no animation, no idle GPU or CPU cost.
WallpaperItem {
    id: root
    Rectangle {
        anchors.fill: parent
        Kirigami.Theme.inherit: false
        Kirigami.Theme.colorSet: Kirigami.Theme.View
        color: Kirigami.Theme.backgroundColor

        Canvas {
            id: grid
            anchors.fill: parent
            readonly property color accent: Kirigami.Theme.highlightColor
            readonly property int spacing: Math.max(16, root.configuration.Spacing)
            readonly property real strength: root.configuration.Intensity / 50
            onAccentChanged: requestPaint()
            onSpacingChanged: requestPaint()
            onStrengthChanged: requestPaint()
            onPaint: {
                const c = getContext("2d");
                c.reset();
                const w = width, h = height, ink = a => Qt.alpha(accent, Math.min(1, a * strength));
                const x0 = Math.round(w / 2) % spacing, y0 = Math.round(h / 2) % spacing;

                const glow = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, Math.hypot(w, h) / 2);
                glow.addColorStop(0, ink(0.10));
                glow.addColorStop(0.7, ink(0.02));
                glow.addColorStop(1, ink(0));
                c.fillStyle = glow;
                c.fillRect(0, 0, w, h);

                c.lineWidth = 1;
                c.strokeStyle = ink(0.055);
                c.beginPath();
                for (let x = x0; x < w; x += spacing) { c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, h); }
                for (let y = y0; y < h; y += spacing) { c.moveTo(0, y + 0.5); c.lineTo(w, y + 0.5); }
                c.stroke();

                // Registration crosses every fourth line, counted from the centre.
                const major = spacing * 4;
                c.strokeStyle = ink(0.34);
                c.beginPath();
                for (let x = Math.round(w / 2) % major; x < w; x += major)
                    for (let y = Math.round(h / 2) % major; y < h; y += major) {
                        c.moveTo(x - 3, y + 0.5); c.lineTo(x + 4, y + 0.5);
                        c.moveTo(x + 0.5, y - 3); c.lineTo(x + 0.5, y + 4);
                    }
                c.stroke();
            }
        }
    }
}
