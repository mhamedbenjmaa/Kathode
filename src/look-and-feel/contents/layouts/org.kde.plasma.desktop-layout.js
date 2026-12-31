// SPDX-License-Identifier: GPL-3.0-or-later
// Applied only when the user ticks "Desktop and window layout".
loadTemplate("org.kde.plasma.desktop.defaultPanel");

// From the KDE Store, a widget may be missing: leave its place empty.
const has = id => knownWidgetTypes.includes(id);

// The default launchers include Discover, which not every distribution installs.
const launchers = ["systemsettings.desktop", "org.kde.discover.desktop"]
    .filter(id => applicationExists(id)).map(id => "applications:" + id)
    .concat("preferred://filemanager", "preferred://browser");
for (const panel of panels()) {
    for (const tasks of panel.widgets("org.kde.plasma.icontasks")) {
        tasks.currentConfigGroup = ["General"];
        tasks.writeConfig("launchers", launchers);
    }
    // Hidden unless the optional key sounds are installed.
    const order = panel.widgets().map(w => w.id);
    const tray = panel.widgets("org.kde.plasma.systemtray")[0];
    const keys = has("kathode.keys") ? panel.addWidget("kathode.keys") : null;
    if (tray && keys) { // an index set this early is ignored
        order.splice(order.indexOf(tray.id), 0, keys.id);
        panel.currentConfigGroup = ["General"];
        panel.writeConfig("AppletOrder", order.join(";"));
    }
}

const cell = 16; // Plasma snaps desktop widgets to this grid
const snap = v => Math.floor(v / cell) * cell;

for (const desktop of desktopsForActivity(currentActivity())) {
    desktop.wallpaperPlugin = "kathode.wallpaper";
    if (desktop.screen !== 0)
        continue;
    const place = (id, ...area) => has(id) && desktop.addWidget(id, ...area);
    const geo = screenGeometry(desktop.screen);
    const gap = cell;
    const w = snap(Math.min(gridUnit * 20, Math.max(gridUnit * 16, geo.width * 0.24)));
    const usable = snap(geo.height - gridUnit * 5); // leaves room for the panel
    const clockH = snap(usable * 0.29);
    place("kathode.clock", gap, gap, w, clockH);
    place("kathode.system", gap, clockH + gap * 2, w, usable - clockH - gap);

    const right = snap(geo.width - w - gap);
    const third = snap((usable - gap * 2) / 3);
    place("kathode.network", right, gap, w, third);
    place("kathode.globe", right, third + gap * 2, w, third);
    place("kathode.processes", right, (third + gap) * 2 + gap, w, usable - (third + gap) * 2);

    const middle = snap(geo.width - (w + gap * 2) * 2);
    const filesH = snap(usable * 0.27);
    if (middle >= gridUnit * 20) {
        place("kathode.terminal", w + gap * 2, gap, middle, usable - filesH - gap);
        place("kathode.files", w + gap * 2, usable + gap - filesH, middle, filesH);
    }
}
