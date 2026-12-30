// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import SddmComponents 2.0 as Sddm

LoginScene {
    id: root
    width: 1280
    height: 720
    accent: config.accent
    ground: config.background
    readonly property color bright: config.text
    readonly property color bad: config.error
    property int session: sessionModel.lastIndex
    property bool busy: false
    property string message: ""

    function submit() {
        if (busy || user.text === "")
            return;
        busy = true;
        message = "";
        sddm.login(user.text, password.text, session);
    }

    Sddm.TextConstants { id: words }
    Connections {
        target: sddm
        function onLoginFailed() {
            root.busy = false;
            root.message = words.loginFailed;
            password.text = "";
            password.forceActiveFocus();
            shake.restart();
        }
        function onLoginSucceeded() { root.message = words.loginSucceeded; }
    }

    component Label: Text {
        color: root.accent
        font.family: root.mono
        font.pixelSize: root.unit
        font.letterSpacing: 1
        textFormat: Text.PlainText
    }

    component Field: Item {
        id: field
        property alias text: input.text
        property alias input: input
        property string caption
        width: parent.width
        height: root.unit * 4.6
        function forceActiveFocus() { input.forceActiveFocus(); }
        Label { text: field.caption.toUpperCase(); opacity: 0.7; font.pixelSize: root.unit * 0.85 }
        Rectangle {
            width: parent.width
            height: root.unit * 2.8
            anchors.bottom: parent.bottom
            color: Qt.alpha(root.accent, input.activeFocus ? 0.12 : 0.05)
            border.color: Qt.alpha(root.accent, input.activeFocus ? 1 : 0.4)
            TextInput {
                id: input
                anchors.fill: parent
                anchors.margins: root.unit * 0.8
                verticalAlignment: TextInput.AlignVCenter
                clip: true
                color: root.bright
                selectionColor: root.accent
                selectedTextColor: root.ground
                font.family: root.mono
                font.pixelSize: root.unit * 1.2
                activeFocusOnTab: true
                enabled: !root.busy
                Accessible.name: field.caption
            }
        }
    }

    component Key: Rectangle {
        id: key
        property string text
        signal clicked()
        width: caption.implicitWidth + root.unit * 2.4
        height: root.unit * 2.6
        activeFocusOnTab: true
        color: Qt.alpha(root.accent, area.pressed ? 0.45 : area.containsMouse || activeFocus ? 0.25 : 0.07)
        border.color: Qt.alpha(root.accent, area.containsMouse || activeFocus ? 1 : 0.45)
        Accessible.role: Accessible.Button
        Accessible.name: text
        Accessible.onPressAction: clicked()
        Keys.onReturnPressed: clicked()
        Keys.onEnterPressed: clicked()
        Keys.onSpacePressed: clicked()
        Label { id: caption; anchors.centerIn: parent; text: key.text.toUpperCase(); color: root.bright }
        MouseArea { id: area; anchors.fill: parent; hoverEnabled: true; onClicked: key.clicked() }
    }

    Item {
        id: ui
        anchors.fill: parent
        visible: primaryScreen

        SegmentText {
            id: clock
            anchors.horizontalCenter: parent.horizontalCenter
            y: panel.y - height - root.unit * 6
            width: root.unit * 32
            height: root.unit * 8
            color: root.bright
            glowColor: root.accent
            text: Qt.formatTime(root.now, "HH:mm:ss")
        }
        Label {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: clock.bottom
            anchors.topMargin: root.unit * 1.4
            text: Qt.locale().toString(root.now, "dddd d MMMM yyyy").toUpperCase()
            font.letterSpacing: 3
        }

        Item {
            id: panel
            width: root.unit * 36
            height: form.height + root.unit * 4.4
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.horizontalCenterOffset: shift
            y: Math.round((parent.height - height) / 2 + root.unit * 5)
            property real shift: 0
            SequentialAnimation {
                id: shake
                loops: 2
                NumberAnimation { target: panel; property: "shift"; to: 9; duration: 45 }
                NumberAnimation { target: panel; property: "shift"; to: -9; duration: 90 }
                NumberAnimation { target: panel; property: "shift"; to: 0; duration: 45 }
            }

            Canvas {
                anchors.fill: parent
                onPaint: {
                    const c = getContext("2d"), w = width - 1, h = height - 1, k = root.unit * 1.4;
                    c.reset();
                    c.translate(0.5, 0.5);
                    c.beginPath();
                    c.moveTo(k, 0); c.lineTo(w, 0); c.lineTo(w, h - k); c.lineTo(w - k, h); c.lineTo(0, h); c.lineTo(0, k);
                    c.closePath();
                    c.fillStyle = Qt.alpha(root.ground, 0.86);
                    c.fill();
                    c.strokeStyle = Qt.alpha(root.accent, 0.8);
                    c.lineWidth = 1;
                    c.stroke();
                }
            }

            Column {
                id: form
                x: root.unit * 2.2
                y: root.unit * 2.2
                width: parent.width - x * 2
                spacing: root.unit * 1.4

                Label {
                    width: parent.width
                    elide: Text.ElideRight
                    font.bold: true
                    text: (sddm.hostName || "Kathode").toUpperCase()
                    font.letterSpacing: 3
                }
                Rectangle { width: parent.width; height: 1; color: Qt.alpha(root.accent, 0.4) }
                Field {
                    id: user
                    caption: words.userName
                    text: userModel.lastUser
                    input.onAccepted: password.forceActiveFocus()
                }
                Field {
                    id: password
                    caption: words.password
                    input.echoMode: TextInput.Password
                    input.passwordCharacter: "■"
                    input.onAccepted: root.submit()
                }
                Item {
                    width: parent.width
                    height: root.unit * 2.6
                    Label {
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width - go.width - root.unit
                        wrapMode: Text.WordWrap
                        text: root.message || (keyboard.capsLock ? words.capslockWarning : "")
                        color: root.bad
                    }
                    Key { id: go; anchors.right: parent.right; text: words.login; onClicked: root.submit() }
                }
            }
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height - height - root.unit * 4
            spacing: root.unit
            Repeater {
                id: names // keeps session names reachable by index
                model: sessionModel
                Item { required property string name; visible: false }
            }
            Key {
                visible: names.count > 1
                text: words.session + ": " + (names.count ? (names.itemAt(root.session)?.name ?? "") : "")
                onClicked: root.session = (root.session + 1) % names.count
            }
            Key { visible: sddm.canSuspend; text: words.suspend; onClicked: sddm.suspend() }
            Key { visible: sddm.canReboot; text: words.reboot; onClicked: sddm.reboot() }
            Key { visible: sddm.canPowerOff; text: words.shutdown; onClicked: sddm.powerOff() }
        }
    }

    Component.onCompleted: if (primaryScreen) (user.text === "" ? user : password).forceActiveFocus()
}
