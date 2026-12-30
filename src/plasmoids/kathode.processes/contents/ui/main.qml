// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.ksysguard.process as Process

PlasmoidItem {
    id: root
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Plasmoid.icon: "view-process-all"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Processes"); order: 6; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 8
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 11
        spacing: Kirigami.Units.smallSpacing * 2

        property var busiest: []
        property int total: 0
        readonly property int rowHeight: Math.round(Kirigami.Units.gridUnit * 0.95)

        Process.ProcessDataModel {
            id: processes
            flatList: true
            enabled: view.visible
            enabledAttributes: ["name", "pid", "usage", "vmPSS"]
        }
        function refresh() {
            const role = Process.ProcessDataModel.Value, shown = Process.ProcessDataModel.FormattedValue;
            const rows = [];
            total = processes.rowCount();
            for (let r = 0; r < total; ++r)
                rows.push([r, processes.data(processes.index(r, 2), role) || 0,
                              processes.data(processes.index(r, 3), role) || 0]);
            rows.sort((a, b) => b[1] - a[1] || b[2] - a[2]);
            const get = (r, c) => String(processes.data(processes.index(r, c), shown) ?? "");
            busiest = rows.slice(0, Math.max(0, Math.floor(list.height / rowHeight)))
                      .map(([r, cpu]) => ({name: get(r, 0), pid: String(processes.data(processes.index(r, 1), role)),
                                           cpu: get(r, 2), memory: get(r, 3), busy: cpu >= 50}));
        }
        Timer { interval: 2000; running: view.visible; repeat: true; triggeredOnStart: true; onTriggered: view.refresh() }

        Header {
            Layout.fillWidth: true
            title: i18n("Processes")
            detail: view.total
        }
        component Cell: Text {
            textFormat: Text.PlainText
            elide: Text.ElideRight
            color: Kirigami.Theme.textColor
            font.family: Kirigami.Theme.fixedWidthFont.family
            font.pixelSize: Kirigami.Units.gridUnit * 0.6
            horizontalAlignment: Text.AlignRight
            verticalAlignment: Text.AlignVCenter
        }
        component Row4: RowLayout {
            id: row
            property var entry
            property bool caption: false
            property color ink: Kirigami.Theme.textColor
            implicitHeight: view.rowHeight
            opacity: caption ? 0.55 : 1
            Cell { text: row.entry.pid; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.4; opacity: 0.7 }
            Cell { text: row.entry.name; Layout.fillWidth: true; horizontalAlignment: Text.AlignLeft; color: row.ink }
            Cell { text: row.entry.cpu; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.4; color: row.ink }
            Cell { text: row.entry.memory; Layout.preferredWidth: Kirigami.Units.gridUnit * 3.6 }
        }
        Row4 {
            Layout.fillWidth: true
            caption: true
            entry: ({pid: "PID", name: i18n("NAME"), cpu: i18n("CPU"), memory: i18n("MEM")})
        }
        Column {
            id: list
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 0
            Layout.preferredHeight: 0
            clip: true
            onHeightChanged: Qt.callLater(view.refresh)
            Repeater {
                model: view.busiest
                delegate: Row4 {
                    required property var modelData
                    width: list.width
                    entry: modelData
                    ink: modelData.busy ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.textColor
                }
            }
        }
    }
}
