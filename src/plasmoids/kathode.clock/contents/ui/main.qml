// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    property date now: new Date()
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool twelveHour: Plasmoid.configuration.use12Hour
    readonly property string time: {
        const pad = n => String(n).padStart(2, "0");
        const h = now.getHours();
        return pad(twelveHour ? (h % 12 || 12) : h) + ":" + pad(now.getMinutes())
             + (Plasmoid.configuration.showSeconds ? ":" + pad(now.getSeconds()) : "");
    }

    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation
    toolTipMainText: Qt.locale().toString(now, "dddd")
    toolTipSubText: Qt.locale().toString(now, Locale.LongFormat)

    Timer {
        // Re-armed on every tick to stay aligned with the wall clock.
        interval: 1000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            root.now = new Date();
            interval = 1005 - root.now.getMilliseconds();
        }
    }

    compactRepresentation: MouseArea {
        Layout.minimumWidth: digits.units * Math.min(height, Kirigami.Units.gridUnit * 1.4) + Kirigami.Units.largeSpacing * 2
        onClicked: root.expanded = !root.expanded
        SegmentText {
            id: digits
            anchors.centerIn: parent
            width: parent.width - Kirigami.Units.largeSpacing
            height: Math.min(parent.height * 0.6, Kirigami.Units.gridUnit * 1.4)
            text: root.time
            color: Kirigami.Theme.textColor
            glowColor: Kirigami.Theme.highlightColor
        }
    }

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Clock"); order: 0; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 7
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 9
        spacing: Kirigami.Units.smallSpacing * 2

        Sensors.Sensor { id: uptime; sensorId: "os/system/uptime"; updateRateLimit: 10000 }

        Header {
            Layout.fillWidth: true
            title: i18n("Clock")
            detail: root.twelveHour ? (root.now.getHours() < 12 ? Qt.locale().amText : Qt.locale().pmText) : ""
        }
        SegmentText {
            Layout.fillWidth: true
            Layout.fillHeight: true
            text: root.time
            color: Kirigami.Theme.textColor
            glowColor: Kirigami.Theme.highlightColor
        }
        RowLayout {
            Layout.fillWidth: true
            Stat { label: i18n("Day"); value: Qt.locale().toString(root.now, "dddd") }
            Stat { label: i18n("Date"); value: Qt.locale().toString(root.now, Locale.ShortFormat).split(" ")[0] }
            Stat {
                label: i18n("Uptime")
                value: {
                    const m = Math.floor((uptime.value ?? 0) / 60), d = Math.floor(m / 1440);
                    const pad = n => String(n).padStart(2, "0");
                    return (d ? i18nc("days, abbreviated", "%1d", d) + " " : "")
                         + pad(Math.floor(m / 60) % 24) + ":" + pad(m % 60);
                }
            }
        }
    }
}
