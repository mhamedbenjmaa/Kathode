// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Plasmoid.icon: "utilities-terminal"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Terminal"); order: 2; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 18
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        Layout.preferredWidth: Kirigami.Units.gridUnit * 32
        Layout.preferredHeight: Kirigami.Units.gridUnit * 20
        spacing: Kirigami.Units.smallSpacing * 2

        property int current: 0
        readonly property var shell: shells.count ? shells.itemAt(current) : null

        function open(index: int) {
            const from = shell?.item?.directory() ?? "";
            const target = shells.itemAt(index);
            if (!target.active) {
                target.startIn = from;
                target.active = true;
            }
            current = index;
            target.item?.focusTerminal();
        }
        function openNext() {
            for (let i = 0; i < shells.count; ++i)
                if (!shells.itemAt(i).active)
                    return open(i);
        }
        // The shell in this tab ended: free the tab, fall back to a live one.
        function release(index: int) {
            shells.itemAt(index).active = false;
            if (index !== current)
                return;
            for (let i = shells.count - 1; i >= 0; --i)
                if (shells.itemAt(i).active)
                    return open(i);
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 4
            Repeater {
                model: 5
                Item {
                    id: tab
                    required property int index
                    readonly property var slot: shells.count > index ? shells.itemAt(index) : null
                    readonly property bool live: slot?.active ?? false
                    readonly property bool selected: view.current === index
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    implicitHeight: Kirigami.Units.gridUnit * 1.35
                    Accessible.role: Accessible.PageTab
                    Accessible.name: label.text
                    Accessible.onPressAction: view.open(index)

                    Rectangle {
                        anchors.fill: parent
                        color: Qt.alpha(Kirigami.Theme.highlightColor, tab.selected ? 0.2 : mouse.containsMouse ? 0.1 : 0.03)
                    }
                    Rectangle {
                        width: parent.width
                        height: tab.selected ? 2 : 1
                        anchors.bottom: parent.bottom
                        color: Kirigami.Theme.highlightColor
                        opacity: tab.selected ? 1 : 0.35
                    }
                    Text {
                        id: label
                        anchors.fill: parent
                        anchors.leftMargin: 6
                        anchors.rightMargin: 6
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        elide: Text.ElideRight
                        textFormat: Text.PlainText
                        text: tab.live ? (tab.slot.item?.label || i18n("SHELL"))
                                       : tab.index === 0 ? i18n("MAIN SHELL") : i18n("EMPTY")
                        color: tab.selected ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
                        opacity: tab.live || tab.selected ? 1 : 0.45
                        font.family: Kirigami.Theme.defaultFont.family
                        font.bold: tab.selected
                        font.pixelSize: Kirigami.Units.gridUnit * 0.6
                        font.letterSpacing: 1
                    }
                    MouseArea {
                        id: mouse
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.MiddleButton
                        onClicked: event => {
                            if (event.button === Qt.LeftButton)
                                view.open(tab.index);
                            else if (tab.live)
                                tab.slot.item?.hangUp();
                        }
                    }
                }
            }
        }

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Repeater {
                id: shells
                model: 5
                Loader {
                    required property int index
                    property string startIn: ""
                    anchors.fill: parent
                    active: index === 0
                    visible: view.current === index
                    source: "Shell.qml"
                    onLoaded: {
                        item.start(startIn, index === 0 ? i18n("MAIN SHELL") : "");
                        item.ended.connect(() => Qt.callLater(view.release, index));
                        item.newTab.connect(view.openNext);
                        item.switchTo.connect(view.open);
                        if (index > 0)
                            item.focusTerminal();
                    }
                }
            }
            Text {
                anchors.centerIn: parent
                width: parent.width - Kirigami.Units.gridUnit * 2
                visible: view.shell !== null && view.shell.status !== Loader.Ready
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.Wrap
                textFormat: Text.PlainText
                // Loading fails only when the terminal component is not installed.
                text: view.shell?.status === Loader.Error
                      ? i18n("Install the package “qmltermwidget” (Qt 6 version) to use this widget, then log in again.")
                      : i18n("Shell closed. Click its tab to start a new one.")
                color: Kirigami.Theme.textColor
                opacity: 0.7
                font.family: Kirigami.Theme.fixedWidthFont.family
                font.pixelSize: Kirigami.Units.gridUnit * 0.7
            }
        }
    }
}
