// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support
import "GlobeData.js" as Data

PlasmoidItem {
    id: root
    readonly property bool inPanel: Plasmoid.formFactor === PlasmaCore.Types.Horizontal
                                 || Plasmoid.formFactor === PlasmaCore.Types.Vertical
    Plasmoid.icon: "globe"
    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground | PlasmaCore.Types.ConfigurableBackground
    preferredRepresentation: inPanel ? compactRepresentation : fullRepresentation

    fullRepresentation: ColumnLayout {
        id: view
        Boot { target: view; title: i18n("World"); order: 5; active: !root.inPanel }
        Layout.minimumWidth: Kirigami.Units.gridUnit * 14
        Layout.minimumHeight: Kirigami.Units.gridUnit * 10
        Layout.preferredWidth: Kirigami.Units.gridUnit * 15
        Layout.preferredHeight: Kirigami.Units.gridUnit * 11
        spacing: Kirigami.Units.smallSpacing * 2

        readonly property bool marked: Plasmoid.configuration.showMarker
        readonly property real markLat: Plasmoid.configuration.latitude
        readonly property real markLon: Plasmoid.configuration.longitude
        property date now: new Date()

        // Traffic: read once, play the arcs, rest ten seconds, start again.
        readonly property bool traffic: Plasmoid.configuration.showTraffic
        property var home: null
        property var links: []
        property int total: 0
        readonly property real homeLat: marked ? markLat : home?.[0] ?? 0
        readonly property real homeLon: marked ? markLon : home?.[1] ?? 0
        readonly property bool homeKnown: marked || home !== null
        property real sway: 0
        onTrafficChanged: {
            links = [];
            total = 0;
            arcs.stop();
            globe.requestPaint();
        }
        Timer {
            id: rest
            interval: 10000
            running: view.visible && view.traffic && !arcs.playing
            repeat: true
            onTriggered: reader.read()
        }
        Timer { interval: 800; running: view.visible && view.traffic; onTriggered: reader.read() }
        P5Support.DataSource {
            id: reader
            engine: "executable"
            function read() {
                const path = decodeURIComponent(Qt.resolvedUrl("../code/traffic.py").toString().replace(/^file:\/\//, ""));
                const command = "python3 -I '" + path.replace(/'/g, "'\\''") + "'";
                if (!connectedSources.includes(command))
                    connectSource(command);
            }
            onNewData: (source, data) => {
                disconnectSource(source);
                if (!view.traffic)
                    return;
                if (data["exit code"] !== 0) {
                    console.warn("kathode.globe:", data["stderr"]);
                    return;
                }
                const found = JSON.parse(data["stdout"]);
                view.home = found.home;
                view.total = found.total;
                view.links = found.links.slice(0, 14);
                globe.requestPaint();
                if (view.homeKnown && view.links.length > 0)
                    arcs.play();
            }
        }

        // Low-precision solar position, good to about a degree.
        readonly property var sun: {
            const d = now.getTime() / 86400000 - 10957.5; // days since J2000
            const rad = Math.PI / 180, g = (357.529 + 0.98560028 * d) * rad;
            const l = (280.459 + 0.98564736 * d + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * rad;
            const e = 23.439 * rad;
            const ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)) / rad;
            const lon = ra - (280.46062 + 360.98564737 * d);
            return {lat: Math.asin(Math.sin(e) * Math.sin(l)) / rad, lon: ((lon % 360) + 540) % 360 - 180};
        }
        function degrees(v: real, plus: string, minus: string): string {
            return Math.abs(v).toFixed(0) + "° " + (v < 0 ? minus : plus);
        }
        function place(lat: real, lon: real): string {
            return degrees(lat, i18nc("north, abbreviated", "N"), i18nc("south, abbreviated", "S")) + " "
                 + degrees(lon, i18nc("east, abbreviated", "E"), i18nc("west, abbreviated", "W"));
        }

        // One step per second, radar style: smooth motion costs ten times the CPU.
        Timer {
            interval: 1000
            running: view.visible
            repeat: true
            triggeredOnStart: true
            onTriggered: {
                view.now = new Date();
                if (Plasmoid.configuration.rotate) {
                    // With traffic the globe sways around home, to keep the arcs in view.
                    if (view.traffic && view.homeKnown) {
                        view.sway += 1.5 / 50;
                        globe.heading = view.homeLon + 50 * Math.sin(view.sway);
                    } else {
                        globe.heading = (globe.heading + 1.5) % 360;
                    }
                }
                globe.requestPaint();
            }
        }

        Header {
            Layout.fillWidth: true
            title: i18n("World")
            detail: "UTC " + view.now.toISOString().slice(11, 19)
        }
        Canvas {
            id: globe
            Layout.fillWidth: true
            Layout.fillHeight: true
            readonly property color accent: Kirigami.Theme.highlightColor
            readonly property color bright: Kirigami.Theme.textColor
            property real heading: view.marked ? view.markLon : 10
            // Arcs rise above the surface and need some room around it.
            readonly property real radius: Math.min(width, height) / 2 / (view.traffic ? 1.15 : 1) - 6
            onPaint: {
                const c = getContext("2d");
                c.reset();
                const rad = Math.PI / 180, R = radius;
                if (R < 10) return;
                const cl = Math.cos(heading * rad), sl = Math.sin(heading * rad);
                const ct = Math.cos(20 * rad), st = Math.sin(20 * rad);
                const vec = (lat, lon) => [Math.cos(lat * rad) * Math.cos(lon * rad),
                                           Math.cos(lat * rad) * Math.sin(lon * rad), Math.sin(lat * rad)];
                const turn = v => {
                    const fwd = v[0] * cl + v[1] * sl;
                    return [v[1] * cl - v[0] * sl, v[2] * ct - fwd * st, v[2] * st + fwd * ct];
                };
                c.translate(width / 2, height / 2);

                c.beginPath();
                c.arc(0, 0, R, 0, 2 * Math.PI);
                c.fillStyle = Qt.alpha(accent, 0.07);
                c.fill();

                c.lineWidth = 1;
                c.strokeStyle = Qt.alpha(accent, 0.17);
                c.beginPath();
                const trace = points => {
                    let pen = false;
                    for (const p of points) {
                        const q = turn(p);
                        if (q[2] <= 0) { pen = false; continue; }
                        if (pen) c.lineTo(q[0] * R, -q[1] * R); else c.moveTo(q[0] * R, -q[1] * R);
                        pen = true;
                    }
                };
                for (const line of Data.graticule) trace(line);
                c.stroke();

                c.strokeStyle = accent;
                c.beginPath();
                for (const line of Data.coast) trace(line);
                c.stroke();

                // Night: the limb facing away from the sun, closed by the terminator.
                const s = turn(vec(view.sun.lat, view.sun.lon));
                const flat = Math.hypot(s[0], s[1]) || 1e-6, ux = s[0] / flat, uy = s[1] / flat;
                const at = (along, across) => [(along * ux - across * uy) * R, -(along * uy + across * ux) * R];
                c.beginPath();
                for (let a = -90; a <= 90; a += 6) {
                    const p = at(-Math.cos(a * rad), Math.sin(a * rad));
                    if (a === -90) c.moveTo(p[0], p[1]); else c.lineTo(p[0], p[1]);
                }
                for (let a = 90; a >= -90; a -= 6) {
                    const p = at(-s[2] * Math.cos(a * rad), Math.sin(a * rad));
                    c.lineTo(p[0], p[1]);
                }
                c.closePath();
                c.fillStyle = Qt.alpha(Kirigami.Theme.backgroundColor, 0.62);
                c.fill();

                c.beginPath();
                c.arc(0, 0, R, 0, 2 * Math.PI);
                c.strokeStyle = Qt.alpha(accent, 0.6);
                c.stroke();

                if (view.traffic) {
                    c.fillStyle = bright;
                    for (const l of view.links) {
                        const q = turn(vec(l.lat, l.lon));
                        if (q[2] > 0)
                            c.fillRect(q[0] * R - 1.5, -q[1] * R - 1.5, 3, 3);
                    }
                }
                if (view.marked || view.traffic && view.homeKnown) {
                    const m = turn(vec(view.homeLat, view.homeLon));
                    if (m[2] > 0) {
                        c.fillStyle = bright;
                        c.strokeStyle = bright;
                        c.fillRect(m[0] * R - 2, -m[1] * R - 2, 4, 4);
                        c.beginPath();
                        c.arc(m[0] * R, -m[1] * R, 8, 0, 2 * Math.PI);
                        c.stroke();
                    }
                }
            }

            TrafficArcs {
                id: arcs
                anchors.fill: parent
                radius: globe.radius
                heading: globe.heading
                homeLat: view.homeLat
                homeLon: view.homeLon
                links: view.links
                outgoing: globe.bright
                incoming: Kirigami.Theme.positiveTextColor
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Stat { label: i18n("Sun overhead"); value: view.place(view.sun.lat, view.sun.lon) }
            Stat { visible: view.traffic; label: i18n("Links"); value: view.total }
            Stat { visible: view.marked; label: i18n("Marker"); value: view.place(view.markLat, view.markLon) }
        }
    }
}
