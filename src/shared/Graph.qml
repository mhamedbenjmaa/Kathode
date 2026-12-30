// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// Scrolling history. maximum <= 0 scales to the visible peak.
Canvas {
    id: root
    property int capacity: 60
    property real maximum: 100
    property real floorMaximum: 1
    property color lineColor: Kirigami.Theme.highlightColor
    property var samples: []
    readonly property real peak: Math.max(floorMaximum, ...samples)

    function push(v: real) {
        const next = samples.slice(1 - capacity);
        next.push(isFinite(v) ? Math.max(0, v) : 0);
        samples = next;
    }
    onSamplesChanged: requestPaint()
    onLineColorChanged: requestPaint()

    onPaint: {
        const c = getContext("2d");
        c.reset();
        c.lineWidth = 1;
        c.strokeStyle = Qt.alpha(lineColor, 0.13);
        c.beginPath();
        for (let i = 0; i <= 4; ++i) {
            const y = Math.round(i * (height - 1) / 4) + 0.5;
            c.moveTo(0, y); c.lineTo(width, y);
        }
        for (let i = 0; i <= 10; ++i) {
            const x = Math.round(i * (width - 1) / 10) + 0.5;
            c.moveTo(x, 0); c.lineTo(x, height);
        }
        c.stroke();

        const n = samples.length;
        if (n < 2)
            return;
        const top = maximum > 0 ? maximum : peak;
        const step = width / (capacity - 1);
        const px = i => width - (n - 1 - i) * step;
        const py = i => height - 1.5 - Math.min(1, samples[i] / top) * (height - 4);

        c.beginPath();
        c.moveTo(px(0), height);
        for (let i = 0; i < n; ++i) c.lineTo(px(i), py(i));
        c.lineTo(px(n - 1), height);
        c.closePath();
        c.fillStyle = Qt.alpha(lineColor, 0.16);
        c.fill();

        c.beginPath();
        for (let i = 0; i < n; ++i) i ? c.lineTo(px(i), py(i)) : c.moveTo(px(i), py(i));
        c.lineWidth = 1.5;
        c.strokeStyle = lineColor;
        c.stroke();
        c.fillStyle = lineColor;
        c.fillRect(px(n - 1) - 3, py(n - 1) - 1.5, 3, 3);
    }
}
