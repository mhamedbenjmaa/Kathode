// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami

// Power-on sequence, played once when the widget loads on the desktop:
// brackets open, a bar fills, then a scan line reveals the content.
Item {
    id: root
    required property Item target
    property string title
    property int order: 0
    property bool active: true
    readonly property color ink: Kirigami.Theme.highlightColor
    readonly property real unit: Kirigami.Units.gridUnit * 0.62
    property real open: 0
    property real load: 0
    property real scan: 0

    parent: target.parent
    x: target.x
    y: target.y
    width: target.width
    height: target.height
    z: 10
    visible: sequence.running
    Kirigami.Theme.inherit: true

    Component.onCompleted: {
        // Respect "Animation speed: instant", and stay out of panel popups.
        if (active && Kirigami.Units.longDuration > 1) {
            target.opacity = 0;
            sequence.start();
        }
    }

    SequentialAnimation {
        id: sequence
        PauseAnimation { duration: 700 + root.order * 210 }
        NumberAnimation { target: root; property: "open"; to: 1; duration: 260; easing.type: Easing.OutExpo }
        NumberAnimation { target: root; property: "load"; to: 1; duration: 420; easing.type: Easing.InOutQuad }
        ParallelAnimation {
            NumberAnimation { target: root; property: "scan"; to: 1; duration: 480; easing.type: Easing.InOutSine }
            NumberAnimation { target: root.target; property: "opacity"; to: 1; duration: 480; easing.type: Easing.InQuad }
        }
        onStopped: root.target.opacity = 1
    }

    // Corner brackets travel from the centre to the corners.
    Repeater {
        model: 4
        Item {
            required property int index
            readonly property bool east: index % 2
            readonly property bool south: index > 1
            readonly property real arm: root.unit * 1.6
            width: arm
            height: arm
            x: (root.width - arm) * (east ? 0.5 + root.open / 2 : 0.5 - root.open / 2)
            y: (root.height - arm) * (south ? 0.5 + root.open / 2 : 0.5 - root.open / 2)
            opacity: Math.min(1, root.open * 2) * (1 - root.scan)
            Rectangle { width: parent.width; height: 2; y: parent.south ? parent.height - 2 : 0; color: root.ink }
            Rectangle { width: 2; height: parent.height; x: parent.east ? parent.width - 2 : 0; color: root.ink }
        }
    }
    Column {
        anchors.centerIn: parent
        spacing: root.unit * 0.8
        opacity: root.open * (1 - root.scan)
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            // Letters decode as the bar fills.
            readonly property string goal: root.title.toUpperCase()
            text: {
                const done = Math.floor(goal.length * Math.min(1, root.load * 1.4)), noise = "#/<>[]=+*%";
                let out = goal.slice(0, done);
                for (let i = done; i < goal.length; i++)
                    out += noise[Math.floor(root.load * 60 + i * 7) % noise.length];
                return out;
            }
            textFormat: Text.PlainText
            color: Kirigami.Theme.textColor
            font.family: Kirigami.Theme.defaultFont.family
            font.pixelSize: root.unit * 1.3
            font.bold: true
            font.letterSpacing: 4
        }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 3
            Repeater {
                model: 16
                Rectangle {
                    required property int index
                    width: root.unit * 0.55
                    height: root.unit * 0.55
                    color: root.ink
                    opacity: index < root.load * 16 ? 1 : 0.15
                }
            }
        }
    }
    Rectangle {
        visible: root.scan > 0
        width: parent.width
        height: root.unit * 3
        y: root.scan * (root.height + height) - height
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.alpha(root.ink, 0) }
            GradientStop { position: 1; color: Qt.alpha(root.ink, 0.35) }
        }
        clip: true
        Rectangle { width: parent.width; height: 2; anchors.bottom: parent.bottom; color: root.ink }
    }
}
