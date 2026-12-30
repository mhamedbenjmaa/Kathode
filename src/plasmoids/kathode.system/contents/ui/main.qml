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
    Plasmoid.icon: "cpu"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("Processor"); order: 1; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 17
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 19
        spacing: Kirigami.Units.smallSpacing * 2

        property var coreLoads: []

        component Live: Sensors.Sensor { updateRateLimit: 1000; enabled: view.visible }
        Live { id: cpu; sensorId: "cpu/all/usage" }
        Live { id: frequency; sensorId: "cpu/all/averageFrequency" }
        Live { id: temperature; sensorId: "cpu/all/averageTemperature" }
        Live { id: load; sensorId: "cpu/loadaverages/loadaverage1" }
        Live { id: memUsed; sensorId: "memory/physical/used" }
        Live { id: memTotal; sensorId: "memory/physical/total" }
        Live { id: memCache; sensorId: "memory/physical/cache" }
        Live { id: swapUsed; sensorId: "memory/swap/used" }

        // Each core that answers makes us probe the next one, so any CPU works.
        ListModel { id: coreModel; ListElement { probed: false } }
        Instantiator {
            id: cores
            model: coreModel
            delegate: Live {
                required property int index
                sensorId: "cpu/cpu" + index + "/usage"
                onStatusChanged: {
                    if (status === Sensors.Sensor.Ready && index === coreModel.count - 1)
                        coreModel.append({probed: false});
                }
            }
        }

        Timer {
            interval: 1000
            running: view.visible
            repeat: true
            triggeredOnStart: true
            onTriggered: {
                if (cpu.value !== undefined)
                    history.push(cpu.value);
                const loads = [];
                for (let i = 0; i < cores.count; ++i) {
                    const s = cores.objectAt(i);
                    if (s && s.status === Sensors.Sensor.Ready) loads.push(s.value ?? 0);
                }
                view.coreLoads = loads;
                bars.requestPaint();
            }
        }

        Header {
            Layout.fillWidth: true
            title: i18n("Processor")
            detail: view.coreLoads.length ? i18n("Threads: %1", view.coreLoads.length) : ""
        }
        Graph {
            id: history
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: Kirigami.Units.gridUnit * 2
        }
        Canvas {
            id: bars
            Layout.fillWidth: true
            Layout.preferredHeight: Kirigami.Units.gridUnit * 2
            readonly property color accent: Kirigami.Theme.highlightColor
            readonly property color hot: Kirigami.Theme.negativeTextColor
            onPaint: {
                const c = getContext("2d");
                c.reset();
                const n = view.coreLoads.length, cells = 8;
                if (!n) return;
                const slot = width / n, gap = Math.min(4, slot * 0.25), ch = height / cells;
                for (let i = 0; i < n; ++i) {
                    const lit = Math.round(view.coreLoads[i] / 100 * cells);
                    for (let k = 0; k < cells; ++k) {
                        c.fillStyle = k < lit ? (k >= cells - 2 ? hot : accent) : Qt.alpha(accent, 0.1);
                        c.fillRect(i * slot, height - (k + 1) * ch + 1, slot - gap, ch - 1.5);
                    }
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Stat { label: i18n("Load"); value: (cpu.value ?? 0).toFixed(0) + " %" }
            Stat { label: i18n("Average"); value: (load.value ?? 0).toFixed(2) }
            Stat { label: i18nc("CPU frequency, abbreviated", "Freq"); value: frequency.value ? frequency.formattedValue : "—" }
            Stat {
                // Virtual machines and some boards report no temperature.
                label: i18n("Temp")
                value: temperature.value > 0 ? temperature.value.toFixed(0) + " °C" : "—"
                valueColor: temperature.value >= 85 ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.textColor
            }
        }

        Header {
            Layout.fillWidth: true
            Layout.topMargin: Kirigami.Units.smallSpacing
            title: i18n("Memory")
            detail: i18nc("used of total", "%1 of %2", memUsed.formattedValue, memTotal.formattedValue)
        }
        Canvas {
            id: dots
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: Kirigami.Units.gridUnit * 2
            readonly property color accent: Kirigami.Theme.highlightColor
            // Per-mille steps: repaint only when the picture would change.
            readonly property int usedShare: memTotal.value ? Math.round(memUsed.value / memTotal.value * 1000) : 0
            readonly property int cacheShare: memTotal.value ? Math.round((memCache.value ?? 0) / memTotal.value * 1000) : 0
            onUsedShareChanged: requestPaint()
            onCacheShareChanged: requestPaint()
            onAccentChanged: requestPaint()
            onPaint: {
                const c = getContext("2d");
                c.reset();
                const total = memTotal.value ?? 0;
                if (!total) return;
                const pitch = Math.max(6, Math.min(12, width / 40));
                const cols = Math.floor(width / pitch), rows = Math.floor(height / pitch), n = cols * rows;
                const used = usedShare / 1000 * n, cached = used + cacheShare / 1000 * n;
                // Scatter the cells: a stride coprime with n visits each one once.
                const gcd = (a, b) => b ? gcd(b, a % b) : a;
                let stride = Math.max(1, Math.floor(n * 0.618));
                while (gcd(stride, n) !== 1) ++stride;
                const dim = Qt.alpha(accent, 0.13), mid = Qt.alpha(accent, 0.4);
                const size = pitch * 0.42, ox = (width - cols * pitch) / 2 + (pitch - size) / 2;
                for (let i = 0; i < n; ++i) {
                    const p = (i * stride) % n;
                    c.fillStyle = i < used ? accent : i < cached ? mid : dim;
                    c.fillRect(ox + (p % cols) * pitch, Math.floor(p / cols) * pitch + (pitch - size) / 2, size, size);
                }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Stat { label: i18n("Used"); value: memUsed.formattedValue }
            Stat { label: i18n("Cache"); value: memCache.formattedValue }
            Stat { label: i18n("Swap"); value: swapUsed.formattedValue }
        }
    }
}
