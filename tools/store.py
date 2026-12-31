#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Pack dist/ for the KDE Store: one folder per listing, in upload order.

Each folder holds the file to upload, pictures and the text. The global themes
name the other listings as dependencies, so their store numbers must first be
written in store/ids.json, for example {"colors": 1234567, "icons": 1234568}.
"""
import json
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST, OUT, IMAGES = ROOT / "dist", ROOT / "dist/store", ROOT / "store/images"
HOST = "api.kde-look.org"
SITE = "https://github.com/mhamedbenjmaa/Kathode"
PALETTES = ("Ice", "Amber", "Phosphor", "Crimson")
PART = f"""Part of Kathode, a sci-fi terminal look for KDE Plasma 6.8 and newer.
The Kathode global themes install and turn on all the parts at once.

Source, full installer and issues: {SITE}"""
ASIDE = PART.replace("install and turn on all the parts at once.", "do not include this part: install it as well.")
WIDGETS = {
    "clock": ("Clock", "Plasma 6 Clocks", "Segment clock with the date and uptime. Seconds and 12-hour time are optional."),
    "system": ("System", "Plasma 6 Monitoring", "Processor history, one bar per core, load, frequency, temperature and a memory grid."),
    "network": ("Network", "Plasma 6 Monitoring", "Download and upload graphs with totals."),
    "processes": ("Processes", "Plasma 6 Monitoring", "The busiest processes, by processor and memory use."),
    "files": ("Files", "Various Plasma 6 Improvements", "A small folder browser for the desktop. Double-click opens files and folders."),
    "globe": ("Globe", "Various Plasma 6 Improvements",
              "The Earth with live day and night. Arcs show where your current connections go.\n"
              "Places are worked out on your computer: the widget sends nothing to the network.\n\n"
              "IP Geolocation by DB-IP (https://db-ip.com), CC BY 4.0. Coastlines: Natural Earth."),
    "terminal": ("Terminal", "Various Plasma 6 Improvements",
                 "A terminal with five tabs on your desktop.\n\nNeeds QMLTermWidget for Qt 6:\n"
                 "Fedora: sudo dnf install qmltermwidget\nArch, CachyOS: sudo pacman -S qmltermwidget"),
}


KVANTUM = """HOW TO INSTALL THE KVANTUM STYLE
1. Install Kvantum:
Fedora: sudo dnf install kvantum
Arch, CachyOS: sudo pacman -S kvantum
2. Download Kathode-kvantum.tar.gz, then in a terminal:
mkdir -p ~/.config/Kvantum
tar xf ~/Downloads/Kathode-kvantum.tar.gz -C ~/.config/Kvantum
kvantummanager --set KathodeIce
3. System Settings > Colors & Themes > Application Style: choose kvantum.

KDE neon users: neon currently packages Kvantum for Qt 5 only, so Plasma 6 applications keep the Breeze style. Everything else works, except the terminal widget, which also needs a Qt 6 package that neon does not have yet."""
GLOBAL = """A sci-fi terminal HUD for Plasma 6.8 and newer, inspired by eDEX-UI. Four palettes: Ice, Amber, Phosphor and Crimson.

HOW TO INSTALL
1. System Settings > Colors & Themes > Global Theme > Get New: search for Kathode and install it.
2. Select it and tick "Desktop and window layout" to get the ready-made desktop. This REPLACES your current panels and widgets. Without it, only colors and style change.
3. Wait 30 seconds before logging out, so that Plasma saves the widget positions.

For the terminal widget, also install QMLTermWidget for Qt 6:
Fedora: sudo dnf install qmltermwidget
Arch, CachyOS: sudo pacman -S qmltermwidget

INSTALLED AUTOMATICALLY
{parts}

RECOMMENDED, TO INSTALL YOURSELF
{extra}

{kvantum}

EVERYTHING AT ONCE
The GitHub version has all of this, plus the fonts, key sounds and lock screen:
git clone https://github.com/mhamedbenjmaa/Kathode && cd Kathode && ./install.sh"""
SOUNDS = """43 short synthetic sounds for notifications, dialogs, devices, battery and session, all from one voice.

HOW TO INSTALL
1. Download Kathode-sounds.tar.gz. Do not unpack it.
2. System Settings > Colors & Themes > System Sounds > Install from File: choose the file.
3. Select Kathode and apply."""
LOGIN = """Login screen with a globe showing live day and night, and a segment clock. Four palettes: Ice, Amber, Phosphor and Crimson.

HOW TO INSTALL
1. System Settings > Colors & Themes > Login Screen (SDDM) > Get New: search for Kathode and install it.
2. Select a Kathode palette and apply.

Needs SDDM with Qt 6. Some distributions now use Plasma Login Manager instead: the GitHub version has a backdrop and colors for it, and a lock screen.

Coastlines: Natural Earth. Font: JetBrains Mono, under the OFL."""
FIRST = "1.0.0\n- First release"
CHANGES = {  # newest first; listings not named here have not changed since FIRST
    "widget-terminal": "1.0.1\n- Fix: the Kathode zsh prompt was missing when installed from the KDE Store\n\n" + FIRST,
    "icons": "1.0.1\n- Fix: the icon for PowerPoint (.pptx) files was missing when installed from the KDE Store\n\n" + FIRST,
    "kvantum": "1.0.1\n- First release on the KDE Store",
    "sounds": "1.0.1\n- First release on the KDE Store",
    "login": "1.0.1\n- First release on the KDE Store",
    "global": "1.0.1\n- First release on the KDE Store",
}


def clean(info):
    """Same archive for everyone: no user name, no group."""
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return None if "__pycache__" in info.name else info


def tar(target, *sources):
    with tarfile.open(target, "w:gz", format=tarfile.GNU_FORMAT) as archive:
        for source in sources:
            archive.add(source, source.name, filter=clean)
            if source.is_dir():
                archive.add(ROOT / "LICENSE", f"{source.name}/LICENSE", filter=clean)


def plasmoid(target, source):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(source.rglob("*")):
            if file.is_file() and "__pycache__" not in file.parts:
                archive.write(file, file.relative_to(source))
        archive.write(ROOT / "LICENSE", "LICENSE")


def listings():
    """key, title, category, knsrc for dependencies, file name, sources, pictures, text"""
    every = lambda pattern: [DIST / pattern.format(p) for p in PALETTES]
    yield ("colors", "Kathode Colors", "Plasma Color Schemes", "colorschemes", "Kathode-colors.tar.gz",
           every("color-schemes/Kathode{}.colors"), ["apps"], "Four dark palettes: Ice, Amber, Phosphor and Crimson.")
    yield ("style", "Kathode", "Plasma Themes", "plasma-themes", "Kathode-plasma-style.tar.gz",
           [DIST / "plasma/desktoptheme/Kathode"], ["style"],
           "Panel, popups and fields with cut corners, bright brackets and a soft halo. It follows your color scheme.")
    yield ("decoration", "Kathode Window Decorations", "Plasma 6 Window Decorations", "window-decorations",
           "Kathode-window-decorations.tar.gz", every("aurorae/themes/Kathode{}"), ["decoration"],
           "Cut corner, thin glowing edge and hexagonal buttons, in four palettes.")
    yield ("icons", "Kathode Icons", "Full Icon Themes", "icons", "Kathode-icons.tar.gz", [DIST / "icons/Kathode"], ["icons"],
           "Line icons for KDE applications, settings, folders, common files and popular programs. They follow your "
           "color scheme.\n\nDrawings of third-party programs are not official logos; Kathode is not affiliated with them.")
    for p in PALETTES:
        yield (f"pointers-{p.lower()}", f"Kathode {p} Cursors", "Cursors", "xcursor", f"Kathode{p}-cursors.tar.gz",
               [DIST / f"cursors/Kathode{p}"], [f"pointers-{p.lower()}"],
               "Angular pointers with a spinning hexagon while waiting. Scalable on Plasma Wayland; 24 to 64 px elsewhere.")
    yield ("wallpaper", "Kathode Wallpaper", "Plasma 6 Wallpaper Plugins", "wallpaperplugin", "kathode.wallpaper.tar.gz",
           [DIST / "plasma/wallpapers/kathode.wallpaper"], ["wallpaper"],
           "A quiet animated grid that follows your color scheme.")
    for key, (name, category, text) in WIDGETS.items():
        yield (f"widget-{key}", f"Kathode {name}", category, "plasmoids", f"kathode.{key}.plasmoid",
               [DIST / f"plasma/plasmoids/kathode.{key}"], [f"widget-{key}", "ice"], text)
    yield ("konsole", "Kathode Konsole Colors", "Konsole Color Schemes", None, "Kathode-konsole.tar.gz",
           every("konsole/Kathode{}.colorscheme"), ["konsole"],
           "Four palettes for Konsole.\n\nUnpack the files in ~/.local/share/konsole, then choose one in Konsole: "
           "Settings > Edit Current Profile > Appearance.")
    for p in PALETTES:
        yield (f"global-{p.lower()}", f"Kathode {p}", "Global Themes (Plasma 6)", None, f"kathode.{p.lower()}.tar.gz",
               [DIST / f"plasma/look-and-feel/kathode.{p.lower()}"], [p.lower(), "apps"],
               GLOBAL)
    # Last, so that the numbers of the other folders stay the same; upload it before the global themes.
    yield ("kvantum", "Kathode Kvantum", "Kvantum", None, "Kathode-kvantum.tar.gz", every("Kvantum/Kathode{}"),
           ["kvantum", "apps"], "Buttons, menus, tabs and fields with cut corners, for Qt and KDE applications. Four "
           "palettes: Ice, Amber, Phosphor and Crimson.\n\n" + KVANTUM)
    yield ("sounds", "Kathode Sounds", "System Sounds", None, "Kathode-sounds.tar.gz", [DIST / "sounds/Kathode"], ["sounds"], SOUNDS)
    yield ("login", "Kathode Login", "SDDM Login Themes", None, "Kathode-login.tar.gz",
           [DIST / f"login/sddm/kathode-{p.lower()}" for p in PALETTES], ["login", "logins"], LOGIN)


def guide(ids, palette):
    """Description of a global theme: parts, then how to install them."""
    page = lambda key, name: f"- {name}: https://store.kde.org/p/{ids[key]}/" if key in ids else f"- {name}: {SITE}"
    parts = [("style", "Plasma style"), ("colors", "Colors"), ("decoration", "Window decorations"), ("icons", "Icons"),
             (f"pointers-{palette}", "Cursors"), ("wallpaper", "Wallpaper"),
             *((f"widget-{key}", f"{name} widget") for key, (name, *_) in WIDGETS.items())]
    extra = [("kvantum", "Kvantum application style"), ("sounds", "System sounds"), ("login", "SDDM login screen"),
             ("konsole", "Konsole colors")]
    return GLOBAL.format(parts="\n".join(page(*x) for x in parts), extra="\n".join(page(*x) for x in extra),
                         kvantum=KVANTUM.replace("KathodeIce", f"Kathode{palette.title()}"))


def dependencies(ids, palette):
    """(kns addresses, missing keys) for one global theme."""
    found, missing = [], []
    for key, _, _, knsrc, *_ in listings():
        if not knsrc or key.startswith("pointers-") and key != f"pointers-{palette}":
            continue
        if key in ids:
            found.append(f"kns://{knsrc}.knsrc/{HOST}/{ids[key]}")
        else:
            missing.append(key)
    return found, missing


def main():
    subprocess.run([sys.executable, ROOT / "build.py"], check=True, stdout=subprocess.DEVNULL)
    ids = json.loads((ROOT / "store/ids.json").read_text())
    version, waiting = (ROOT / "VERSION").read_text().strip(), set()
    for number, (key, title, category, _, file, sources, pictures, text) in enumerate(listings(), 1):
        folder = OUT / f"{number:02}-{key}"
        folder.mkdir(parents=True)
        if key.startswith("global-"):
            meta = sources[0] / "metadata.json"
            data = json.loads(meta.read_text())
            data["X-KPackage-Dependencies"], missing = dependencies(ids, key.removeprefix("global-"))
            waiting.update(missing)
            meta.write_text(json.dumps(data, indent=4) + "\n")
            text = guide(ids, key.removeprefix("global-"))
        (plasmoid if file.endswith(".plasmoid") else tar)(folder / file, *sources)
        for i, name in enumerate(pictures, 1):
            shutil.copy(IMAGES / f"{name}.jpg", folder / f"picture-{i}.jpg")
        (folder / "listing.txt").write_text(
            f"Title:    {title}\nCategory: {category}\nVersion:  {version}\nLicense:  GPLv3 or later\nSource:   {SITE}\n"
            f"File:     {file}\n\n{text}\n\n{ASIDE if key in ('konsole', 'kvantum', 'sounds', 'login') else PART}\n\n"
            f"--- Changelog (its own field on the store) ---\n{CHANGES.get(key.split('-')[0], CHANGES.get(key, FIRST))}\n", encoding="utf-8")
    print(f"{number} listings in {OUT}")
    if waiting:
        print("Do not upload the global themes yet. Missing in store/ids.json:", ", ".join(sorted(waiting)))


if __name__ == "__main__":
    main()
