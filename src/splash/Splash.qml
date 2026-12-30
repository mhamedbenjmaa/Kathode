// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick

// Fast machines show this for under two seconds, so the title locks in early
// and the log just pours. Plasma drives `stage` from 1 to 6.
// The widgets carry on the sequence once the desktop is up (Boot.qml).
Rectangle {
    id: root
    property int stage
    readonly property color accent: "@accent@"
    readonly property color bright: "@bright@"
    readonly property real unit: Math.max(10, Math.round(height / 72))
    readonly property var units: ["bus", "drm", "kms", "input", "audio", "net", "sensor", "volume", "theme", "glyph", "shell", "world", "frame", "panel", "session"]
    readonly property var verbs: ["attach", "probe", "map", "link", "verify", "load", "sync", "index", "route", "arm"]
    readonly property int rows: Math.ceil(height / (unit * 1.35)) + 1
    property int tick: 0
    readonly property real progress: Math.min(1, Math.max(stage / 6, tick / 60))
    color: "@bg@"

    // Repeatable pseudo-random numbers, so a line keeps its text as it scrolls.
    function hash(n: int): int {
        let h = Math.imul(n + 1, 2654435761) >>> 0;
        h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0;
        return (h ^ (h >>> 13)) & 0x7fffffff;
    }
    function line(n: int): string {
        const h = hash(n);
        return "0x" + h.toString(16).padStart(8, "0") + "  " + units[h % units.length] + "." + verbs[(h >> 5) % verbs.length]
             + "(" + ((h >> 9) % 4096) + ")" + (h % 7 ? "  ok" : "  ok *");
    }
    Timer { interval: 33; running: true; repeat: true; onTriggered: root.tick++ }

    Canvas {
        anchors.fill: parent
        opacity: 0
        NumberAnimation on opacity { to: 1; duration: 900 }
        onPaint: {
            const c = getContext("2d");
            c.reset();
            c.lineWidth = 1;
            c.strokeStyle = Qt.alpha(root.accent, 0.06);
            c.beginPath();
            for (let x = Math.round(width / 2) % 40; x < width; x += 40) { c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, height); }
            for (let y = Math.round(height / 2) % 40; y < height; y += 40) { c.moveTo(0, y + 0.5); c.lineTo(width, y + 0.5); }
            c.stroke();
        }
    }

    component Log: Column {
        id: log
        property int seed
        property int speed: 2
        Repeater {
            model: root.rows
            Text {
                required property int index
                readonly property int row: index + root.tick * log.speed - root.rows
                text: row < 0 ? " " : root.line(row + log.seed)
                textFormat: Text.PlainText
                color: row % 9 === 0 ? root.bright : root.accent
                opacity: 0.12 + 0.6 * index / root.rows
                font.family: "JetBrains Mono"
                font.pixelSize: root.unit
                lineHeight: root.unit * 1.35
                lineHeightMode: Text.FixedHeight
            }
        }
    }
    Log { x: root.unit * 2; seed: 0 }
    Log { x: root.width - width - root.unit * 2; seed: 50000; speed: 1; visible: root.width > root.height * 1.3 }

    // One soft sweep; no full-screen flashing.
    Rectangle {
        width: parent.width
        height: root.unit * 14
        property real sweep: 0
        y: sweep * (root.height + height) - height
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.alpha(root.accent, 0) }
            GradientStop { position: 1; color: Qt.alpha(root.accent, 0.16) }
        }
        Rectangle { width: parent.width; height: 2; anchors.bottom: parent.bottom; color: root.accent }
        NumberAnimation on sweep { to: 1; duration: 1100; easing.type: Easing.InOutSine }
    }

    Item {
        id: badge
        anchors.centerIn: parent
        width: root.unit * 38
        height: root.unit * 11
        property real open: 0
        SequentialAnimation on open {
            PauseAnimation { duration: 80 }
            NumberAnimation { to: 1; duration: 420; easing.type: Easing.OutExpo }
        }
        onOpenChanged: frame.requestPaint()

        Canvas {
            id: frame
            anchors.fill: parent
            onPaint: {
                const c = getContext("2d");
                c.reset();
                if (badge.open <= 0) return;
                const w = width * badge.open - 2, h = height - 2, k = Math.min(root.unit * 1.4, w / 2);
                c.translate((width - w) / 2, 1);
                c.beginPath();
                c.moveTo(k, 0); c.lineTo(w, 0); c.lineTo(w, h - k); c.lineTo(w - k, h); c.lineTo(0, h); c.lineTo(0, k);
                c.closePath();
                c.fillStyle = Qt.alpha(root.color, 0.9);
                c.fill();
                c.fillStyle = Qt.alpha(root.accent, 0.08);
                c.fill();
                c.strokeStyle = Qt.alpha(root.accent, 0.8);
                c.stroke();
            }
        }
        // Two colour ghosts slide in and lock onto the title.
        Repeater {
            model: [-1, 1, 0]
            Text {
                id: title
                required property int modelData
                property real slip: 1
                anchors.horizontalCenter: parent.horizontalCenter
                anchors.horizontalCenterOffset: font.letterSpacing / 2 + modelData * slip * root.unit * 5
                y: root.unit * 2.4
                text: "KATHODE"
                color: modelData ? root.accent : root.bright
                font.family: "JetBrains Mono"
                font.bold: true
                font.pixelSize: root.unit * 3.4
                font.letterSpacing: root.unit * 1.2
                opacity: modelData ? 0.6 * Math.min(1, slip * 3) * badge.open : 1 - slip
                SequentialAnimation on slip {
                    PauseAnimation { duration: 260 }
                    NumberAnimation { to: 0.35; duration: 160; easing.type: Easing.OutExpo }
                    NumberAnimation { to: 0.6; duration: 60 }
                    NumberAnimation { to: 0; duration: 260; easing.type: Easing.OutBack }
                }
            }
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: root.unit * 7.6
            spacing: root.unit * 0.4
            opacity: badge.open
            Repeater {
                model: 24
                Rectangle {
                    required property int index
                    width: root.unit * 0.9
                    height: root.unit * 0.9
                    color: root.accent
                    opacity: index < root.progress * 24 ? 1 : 0.14
                    Behavior on opacity { NumberAnimation { duration: 180 } }
                }
            }
        }
    }
}
