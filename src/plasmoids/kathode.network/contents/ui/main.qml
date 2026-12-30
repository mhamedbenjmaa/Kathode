// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Plasmoid.icon: "network-wired"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Network"); order: 4; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 11
        spacing: Kirigami.Units.smallSpacing * 2

        component Live: Sensors.Sensor { updateRateLimit: 1000; enabled: view.visible }
        Live { id: down; sensorId: "network/all/download" }
        Live { id: up; sensorId: "network/all/upload" }
        Live { id: totalDown; sensorId: "network/all/totalDownload" }
        Live { id: totalUp; sensorId: "network/all/totalUpload" }

        Timer {
            interval: 1000
            running: view.visible
            repeat: true
            onTriggered: {
                downGraph.push(down.value ?? 0);
                upGraph.push(up.value ?? 0);
            }
        }

        Header {
            Layout.fillWidth: true
            title: i18n("Download")
            detail: down.formattedValue
        }
        Graph {
            id: downGraph
            Layout.fillWidth: true
            Layout.fillHeight: true
            maximum: 0
            floorMaximum: 10240
        }
        Header {
            Layout.fillWidth: true
            Layout.topMargin: Kirigami.Units.smallSpacing
            title: i18n("Upload")
            detail: up.formattedValue
        }
        Graph {
            id: upGraph
            Layout.fillWidth: true
            Layout.fillHeight: true
            maximum: 0
            floorMaximum: 10240
            lineColor: Kirigami.Theme.positiveTextColor
        }
        RowLayout {
            Layout.fillWidth: true
            Stat { label: i18n("Received"); value: totalDown.formattedValue }
            Stat { label: i18n("Sent"); value: totalUp.formattedValue }
        }
    }
}
