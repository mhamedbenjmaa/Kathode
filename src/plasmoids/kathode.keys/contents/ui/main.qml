// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property string unit: "kathode-keys-player.service"
    property bool installed: false
    property bool on: false

    // Out of the way when the optional key sounds are not installed.
    Plasmoid.status: installed ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    preferredRepresentation: compactRepresentation
    toolTipMainText: i18n("Key sounds")
    toolTipSubText: !installed ? i18n("Not installed: run keys/install.sh")
                               : on ? i18n("On. Click to turn off.") : i18n("Off. Click to turn on.")

    function run(action) {
        shell.connectSource((action ? "systemctl --user " + action + " --now " + unit + "; " : "")
            + "systemctl --user show -P LoadState -P ActiveState " + unit);
    }

    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source);
            const state = String(data.stdout).trim().split(/\s+/);
            root.installed = state[0] === "loaded";
            root.on = state[1] === "active";
        }
    }

    Timer { // it can also be changed from outside
        interval: 60000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: root.run("")
    }

    compactRepresentation: MouseArea {
        hoverEnabled: true
        Accessible.role: Accessible.CheckBox
        Accessible.name: root.toolTipMainText
        Accessible.checked: root.on
        // "enable" and "disable" rather than start and stop: the choice survives a logout.
        onClicked: root.run(root.on ? "disable" : "enable")

        Kirigami.Icon {
            anchors.fill: parent
            source: Qt.resolvedUrl(root.on ? "on.svg" : "off.svg")
            isMask: true
            color: Kirigami.Theme.textColor
            opacity: root.on ? 1 : 0.55
            active: parent.containsMouse
        }
    }
    fullRepresentation: Item {}
}
