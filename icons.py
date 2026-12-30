# SPDX-License-Identifier: GPL-3.0-or-later
"""Icon theme: line glyphs on a 24 unit grid, framed like the rest of Kathode.

Every glyph is drawn here. Colors are CSS classes that KDE replaces with the
active color scheme, so one icon theme serves every palette. Anything missing
falls back to Breeze, whose small symbolic icons follow the scheme too.

KDE shortens a missing name at its dashes, and tries audio-x-generic for any
audio-*, before it asks Breeze. So names such as "battery", "printer" or
"audio-x-generic" are left out: they would replace battery levels and volume.
"""


import brands


def ring(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


PAGE = "M6 3h9l4 4v14h-13z M15 3v4h4"

G = {
    "logo": "M12 2l9 5v10l-9 5-9-5v-10z" + ring(12, 12, 0.7),
    "terminal": "M4 6l6 6-6 6 M12 18h8",
    "folder": "M3 5h6l2 3h10v11h-16l-2-2z",
    "globe": ring(12, 12, 9) + "M3 12h18 M12 3c-5 5-5 13 0 18c5-5 5-13 0-18",
    "mail": "M3 6h18v12h-18z M3 6l9 7 9-7",
    "gear": ring(12, 12, 6) + ring(12, 12, 2) + "M12 6v-3 M12 18v3 M6 12h-3 M18 12h3 "
            "M7.800 7.800l-2.100-2.100 M16.200 7.800l2.100-2.100 M7.800 16.200l-2.100 2.100 M16.200 16.200l2.100 2.100",
    "sliders": "M4 7h9 M17 7h3 M4 17h3 M11 17h9 M13 4.5h4v5h-4z M7 14.5h4v5h-4z",
    "music": "M9 17.5v-12l10-2v12" + ring(6.8, 17.5, 2.2) + ring(16.8, 15.5, 2.2),
    "video": "M3 5h18v14h-18z M10 9l5 3-5 3z",
    "film": "M3 5h18v14h-18z M7 5v14 M17 5v14 M3 12h18",
    "image": "M3 5h18v14h-18z M3 16l5-5 4 4 3-3 6 5" + ring(16, 8.8, 1.4),
    "camera": "M3 7h4l2-3h6l2 3h4v12h-18z" + ring(12, 13, 3.5),
    "page": PAGE + "M9 12h7 M9 16h7",
    "text": "M4 6h16 M4 10h16 M4 14h10 M4 18h13",
    "edit": "M4 20l1.2-4.6 11-11 3.4 3.4-11 11z M13.5 7l3.4 3.4",
    "brush": "M20 4l-9 9 M9 12l3 3c0 4-4 5-8 5c2-1 1-7 5-8z",
    "calculator": "M5 3h14v18h-14z M8 6h8v3h-8z M8 13h1.5 M14.5 13h1.5 M8 17h1.5 M14.5 17h1.5",
    "calendar": "M4 5h16v15h-16z M4 10h16 M8 3v4 M16 3v4 M8 14h3 M8 17h6",
    "user": ring(12, 8, 4) + "M4 21v-3l3-3h10l3 3v3",
    "users": ring(9, 8, 3.5) + "M2 20v-3l3-3h8l3 3v3 M15 4.8a3.5 3.5 0 0 1 0 6.4 M18 14l4 3v3",
    "lock": "M5 11h14v10h-14z M8 11v-4a4 4 0 0 1 8 0v4 M12 15v2.5",
    "key": ring(8, 8, 4.2) + "M11 11l9 9 M16 16l3-3",
    "shield": "M12 3l8 3v6c0 5-4 8-8 9c-4-1-8-4-8-9v-6z M8.5 12l2.5 2.5 4.5-5",
    "bluetooth": "M7 7l10 10-5 4.5v-19l5 4.5-10 10",
    "wifi": "M2.5 9c5-5.500 14-5.500 19 0 M6 13c3.500-3.500 8.500-3.500 12 0 M9.300 16.700c1.700-1.500 3.700-1.500 5.400 0 M12 19.700v.6",
    "network": "M9 3h6v5h-6z M3 16h6v5h-6z M15 16h6v5h-6z M12 8v4 M6 16v-4h12v4",
    "monitor": "M3 4h18v12h-18z M8 20h8 M12 16v4",
    "laptop": "M5 5h14v10h-14z M2 19h20l-3-4h-14z",
    "drop": "M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z M12 17a3 3 0 0 0 3-3",
    "font": "M4 20l8-16 8 16 M7.500 14h9",
    "speaker": "M4 9h4l5-4v14l-5-4h-4z M16 9c1.500 2 1.500 4 0 6 M18.500 6.500c3 3.500 3 7.500 0 11",
    "microphone": "M9 4h6v9h-6z M5 11v3l3 3h8l3-3v-3 M12 17v4 M8 21h8",
    "keyboard": "M2 7h20v11h-20z M5 10.500h1.500 M9 10.500h1.500 M13 10.500h1.500 M17 10.500h1.500 M7 14.500h10",
    "mouse": "M7 9a5 5 0 0 1 10 0v6a5 5 0 0 1-10 0z M12 4v6",
    "touchpad": "M3 5h18v14h-18z M3 15h18 M12 15v4",
    "tablet": "M5 3h14v18h-14z M11 18h2",
    "phone": "M7 2h10v20h-10z M11 19h2",
    "power": "M12 3v9 M7 6a8 8 0 1 0 10 0",
    "battery": "M3 8h15v8h-15z M21 10.500v3 M6.500 11v2 M10 11v2",
    "printer": "M7 9v-6h10v6 M4 9h16v8h-3 M7 17h-3v-8 M7 14h10v7h-10z",
    "clock": ring(12, 12, 9) + "M12 7v5l4 2.500",
    "bell": "M6 17v-6a6 6 0 0 1 12 0v6l2 1.500h-16z M10 21.500h4",
    "search": ring(10, 10, 6) + "M14.500 14.500l6 6",
    "download": "M12 3v12 M7 10l5 5 5-5 M4 20h16",
    "bag": "M4 8h16v13h-16z M8 11v-4a4 4 0 0 1 8 0v4",
    "refresh": "M19.500 8a8.500 8.500 0 1 0 1 5.500 M20.500 3v5.500h-5.500",
    "disk": "M4 4h16v16h-16z M4 14h16 M15.500 17h1.500" + ring(12, 9, 2),
    "usb": "M7 10h10v11h-10z M9.500 10v-6h5v6 M12 14v3",
    "card": "M6 3h9l4 4v14h-13z M9 6v3 M12 6v3 M15 7v2",
    "disc": ring(12, 12, 9) + ring(12, 12, 2.5),
    "chart": "M3 3v18h18 M6 15l4-5 3 3 6-8",
    "chip": "M6 6h12v12h-12z M10 10h4v4h-4z M9 3v3 M15 3v3 M9 18v3 M15 18v3 M3 9h3 M3 15h3 M18 9h3 M18 15h3",
    "box": "M12 3l9 4.500v9l-9 4.500-9-4.500v-9z M3 7.500l9 4.500 9-4.500 M12 12v9",
    "code": "M8 7l-5 5 5 5 M16 7l5 5-5 5 M13.500 5l-3 14",
    "chat": "M3 4h18v13h-11l-5 4v-4h-2z M7 9h10 M7 12.500h6",
    "window": "M3 4h18v16h-18z M3 8.500h18 M16 6.300h2",
    "windows": "M3 3h13v11h-13z M8 14v7h13v-11h-5 M3 6.500h13",
    "grid": "M3 3h7.500v7.500h-7.500z M13.500 3h7.500v7.500h-7.500z M3 13.500h7.500v7.500h-7.500z M13.500 13.500h7.500v7.500h-7.500z",
    "help": ring(12, 12, 9) + "M9 9.500a3 3 0 1 1 4.200 2.700c-1 .5-1.200 1-1.200 2 M12 16.800v.7",
    "info": ring(12, 12, 9) + "M12 11v6 M12 7v.7",
    "warning": "M12 3l10 18h-20z M12 9.500v5.500 M12 17.500v.7",
    "error": "M8 3h8l5 5v8l-5 5h-8l-5-5v-8z M9 9l6 6 M15 9l-6 6",
    "game": "M6 7h12l3.500 11h-4l-2.500-3h-6l-2.500 3h-4z M8.500 9.500v3.500 M6.700 11.200h3.600 M15.500 11.200h1.500",
    "person": ring(12, 4.8, 2) + "M4 9h16 M12 9v6 M8 21.500l4-6.500 4 6.500",
    "flag": "M5 21.500v-18.500h14l-3 4.500 3 4.500h-14",
    "cursor": "M5 3l14 8-6 2-3 6.500z",
    "bug": "M8 9h8v7a4 4 0 0 1-8 0z M9 9a3 3 0 0 1 6 0 M4 7l4 3.500 M20 7l-4 3.500 M4 20l4-3 M20 20l-4-3 M3 13.500h5 M16 13.500h5",
    "home": "M3 12l9-8.500 9 8.500 M6 10v10.500h12v-10.500 M10 20.500v-6h4v6",
    "trash": "M4 7h16 M9 7v-3.500h6v3.500 M6.500 7l1 14h9l1-14",
    "trash-full": "M4 7h16 M9 7v-3.500h6v3.500 M6.500 7l1 14h9l1-14 M10 11v6 M14 11v6",
    "cloud": "M7 19a4.500 4.500 0 0 1-.5-9a6 6 0 0 1 11.500 1.500a3.800 3.800 0 0 1-.5 7.500z",
    "wallet": "M3 6h17v13h-17z M13 10.500h8v4h-8z",
    "eye": "M2 12c5-8 15-8 20 0c-5 8-15 8-20 0z" + ring(12, 12, 3),
    "star": "M12 3l2.700 6 6.300.6-4.800 4.200 1.500 6.200-5.700-3.400-5.700 3.400 1.500-6.200-4.800-4.200 6.300-.6z",
    "spark": "M13 2l-8 12h6l-1 8 9-13h-7z",
    "table": PAGE + "M9 11h7v7h-7z M9 14.500h7 M12.500 11v7",
    "slides": "M3 4h18v12h-18z M12 16v2 M8 21l4-3 4 3 M7 12v-2 M11 12v-4 M15 12v-3",
    "camcorder": "M3 7h12v10h-12z M15 11l6-3.500v9l-6-3.500",
    "plus": "M12 4v16 M4 12h16",
    "headphones": "M4 15v-3a8 8 0 0 1 16 0v3 M3 14h4v6h-4z M17 14h4v6h-4z",
}

G.update(brands.GLYPHS)

# Icon names by the glyph they use. Framed tiles.
APPS = {
    "logo": "start-here-kde-plasma start-here-kde start-here plasma plasmashell kde kde-frameworks",
    "terminal": "utilities-terminal org.kde.konsole konsole yakuake org.kde.yakuake Alacritty kitty xterm",
    "folder": "system-file-manager org.kde.dolphin dolphin",
    "globe": "internet-web-browser web-browser org.kde.falkon falkon konqueror applications-internet applications-network map-globe",
    "mail": "internet-mail kmail kontact org.kde.kontact ktnef sieveeditor kontact-import-wizard",
    "gear": "preferences-system systemsettings applications-system preferences-other preferences-desktop org.kde.systemsettings",
    "sliders": "preferences-desktop-theme-applications preferences-system-tweaks applications-other kmenuedit",
    "music": "elisa org.kde.elisa juk amarok applications-audio",
    "video": "dragonplayer org.kde.dragonplayer haruna org.kde.haruna applications-multimedia multimedia-video-player",
    "image": "gwenview org.kde.gwenview applications-graphics preferences-desktop-wallpaper",
    "camera": "spectacle org.kde.spectacle kamoso accessories-camera applets-screenshooter",
    "page": "okular org.kde.okular skanpage org.kde.skanpage applications-office",
    "text": "kwrite org.kde.kwrite accessories-text-editor klipper",
    "edit": "kate org.kde.kate",
    "brush": "kolourpaint org.kde.kolourpaint preferences-desktop-theme preferences-desktop-theme-global preferences-desktop-plasma-theme",
    "calculator": "accessories-calculator kcalc org.kde.kcalc",
    "calendar": "korganizer org.kde.korganizer preferences-system-calendar office-calendar",
    "user": "system-users preferences-desktop-user kaddressbook preferences-desktop-user-password",
    "users": "preferences-system-users preferences-online-accounts",
    "lock": "preferences-desktop-screensaver system-lock-screen preferences-system-login",
    "key": "kleopatra org.kde.kleopatra dialog-password pinentry preferences-desktop-cryptography",
    "shield": "preferences-security preferences-system-firewall firewall-config security-high",
    "bluetooth": "preferences-system-bluetooth",
    "wifi": "preferences-system-network-wireless network-wireless-hotspot",
    "network": "preferences-system-network preferences-system-network-proxy preferences-system-network-remote network-vpn krdc krfb",
    "monitor": "preferences-desktop-display-randr preferences-desktop-display video-display computer preferences-desktop-display-color",
    "laptop": "computer-laptop",
    "drop": "preferences-desktop-color",
    "font": "preferences-desktop-font kfontview preferences-desktop-font-installer accessories-character-map",
    "speaker": "preferences-desktop-sound audio-card multimedia-volume-control",
    "microphone": "audio-input-microphone krecorder",
    "keyboard": "preferences-desktop-keyboard preferences-desktop-keyboard-shortcut preferences-desktop-virtual-keyboard ibus",
    "mouse": "preferences-desktop-mouse ",
    "touchpad": "preferences-desktop-touchpad ",
    "tablet": "preferences-desktop-tablet preferences-desktop-touchscreen",
    "phone": "kdeconnect smartphone",
    "power": "preferences-system-power-management system-shutdown preferences-system-session-services",
    "printer": "preferences-devices-printer",
    "clock": "preferences-system-time clock kclock",
    "bell": "preferences-desktop-notification preferences-desktop-notification-bell",
    "search": "preferences-desktop-search kfind krunner plasma-search preferences-desktop-baloo",
    "download": "ktorrent org.kde.ktorrent kget",
    "bag": "plasmadiscover org.kde.discover system-software-install applications-all",
    "refresh": "system-software-update",
    "disk": "partitionmanager org.kde.partitionmanager drive-harddisk drive-harddisk-root preferences-system-disks",
    "disc": "k3b media-optical media-optical-audio media-optical-video",
    "usb": "drive-removable-media drive-removable-media-usb org.fedoraproject.MediaWriter",
    "card": "media-flash media-flash-sd-mmc",
    "chart": "utilities-system-monitor org.kde.plasma-systemmonitor ksysguard preferences-desktop-feedback",
    "chip": "hwinfo org.kde.kinfocenter kinfocenter preferences-devices cpu",
    "box": "ark org.kde.ark applications-utilities",
    "code": "applications-development kdevelop org.kde.kdevelop applications-engineering",
    "chat": "org.kde.neochat applications-chat internet-chat konversation",
    "window": "preferences-system-windows preferences-desktop-theme-windowdecorations",
    "windows": "preferences-system-windows-actions preferences-system-tabbox",
    "grid": "preferences-desktop-virtual preferences-desktop-activities preferences-desktop-icons",
    "help": "help-browser khelpcenter system-help",
    "bug": "tools-report-bug kdebugsettings org.freedesktop.GnomeAbrt",
    "game": "applications-games preferences-desktop-gaming input-gaming",
    "person": "preferences-desktop-accessibility applications-accessibility",
    "flag": "preferences-desktop-locale applications-education",
    "cursor": "preferences-desktop-cursors",
    "cloud": "folder-cloud-app applications-webservices",
    "wallet": "kwalletmanager org.kde.kwalletmanager5 kwalletmanager5",
    "eye": "preferences-desktop-effects preferences-desktop-default-applications",
    "spark": "preferences-desktop-animations preferences-system-splash preferences-desktop-launch-feedback",
    "star": "get-hot-new-stuff favorites",
    "headphones": "audio-headphones audio-headset",
    "camcorder": "camera-web org.kde.kdenlive",
    "battery": "preferences-system-power-battery",
}

# Folders: badge glyph, or None for the plain folder.
PLACES = {
    None: "folder inode-directory",
    "monitor": "user-desktop folder-desktop",
    "page": "folder-documents folder-document",
    "download": "folder-download folder-downloads",
    "music": "folder-music folder-sound",
    "image": "folder-pictures folder-image folder-images",
    "video": "folder-videos folder-video",
    "window": "folder-templates",
    "users": "folder-publicshare folder-public",
    "home": "user-home folder-home",
    "network": "folder-remote folder-network",
    "cloud": "folder-cloud",
    "star": "folder-favorites folder-bookmark",
    "code": "folder-development folder-git",
    "lock": "folder-locked",
    "terminal": "folder-script folder-scripts",
    "game": "folder-games",
    "clock": "folder-recent folder-temp",
    "box": "folder-tar",
    "search": "folder-saved-search",
}
BARE = {
    "trash": "user-trash trash-empty",
    "trash-full": "user-trash-full",
    "network": "network-workgroup network-server",
}

# Documents: badge glyph.
MIMES = {
    "text": " text-plain unknown application-octet-stream text-x-readme text-x-log",
    "font": " application-x-font-ttf application-x-font-otf font-ttf font-otf",
    "page": "application-pdf application-epub+zip application-postscript",
    "edit": "x-office-document application-vnd.oasis.opendocument.text application-msword text-markdown "
            "application-vnd.openxmlformats-officedocument.wordprocessingml.document application-rtf",
    "calculator": "x-office-spreadsheet application-vnd.oasis.opendocument.spreadsheet application-vnd.ms-excel text-csv "
                  "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "slides": "x-office-presentation application-vnd.oasis.opendocument.presentation application-vnd.ms-powerpoint "
              "application-vnd.openxmlformats-officedocument.presentationml.presentation",
    "image": " image-jpeg image-png image-gif image-webp image-svg+xml image-bmp image-tiff",
    "music": " audio-mpeg audio-ogg audio-flac audio-x-wav audio-x-flac audio-mp4",
    "film": " video-mp4 video-x-matroska video-webm video-mpeg video-x-msvideo",
    "box": " application-zip application-x-tar application-x-compressed-tar application-x-7z-compressed "
           "application-gzip application-x-xz-compressed-tar application-vnd.rar application-x-rpm application-x-deb",
    "terminal": "text-x-script application-x-shellscript application-x-executable application-x-sharedlib",
    "code": "text-x-python text-x-csrc text-x-c++src text-x-chdr text-x-java text-x-qml application-javascript "
            "application-json text-css application-x-php text-x-rust text-x-go application-x-yaml text-x-makefile",
    "globe": "text-html application-xml application-xhtml+xml",
    "disc": "application-x-cd-image application-x-iso9660-image application-vnd.efi.iso",
    "gear": "application-x-desktop text-x-ini application-toml",
    "disk": "application-x-sqlite3 application-vnd.sqlite3 application-x-raw-disk-image",
    "key": "application-pgp-keys application-pgp-signature application-x-x509-ca-cert",
    "calendar": "text-calendar",
    "user": "text-vcard text-x-vcard",
}
DIALOGS = {
    "info": ("dialog-information", "Accent"),
    "warning": ("dialog-warning", "NeutralText"),
    "error": ("dialog-error", "NegativeText"),
    "help": ("dialog-question", "Accent"),
}

FOLDER = "M4 12h18l6 7h32v31l-6 6h-50z"
FOLDER_BACK = "M8 12v-4h18l6 7h24v4"
SHEET = "M12 4h28l12 12v44h-34l-6-6z M40 4v12h12"


def sheet(p, size, body):
    colors = {"Text": p["bright"], "Accent": p["accent"], "Highlight": p["accent"], "Background": p["bg"],
              "NegativeText": p["bad"], "NeutralText": p["warn"], "PositiveText": p["good"]}
    css = "".join(f".ColorScheme-{k}{{color:{v};}}" for k, v in colors.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<defs><style type="text/css" id="current-color-scheme">{css}</style></defs>{body}</svg>\n')


def fill(d, cls, opacity):
    return f'<path class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{opacity}" d="{d}"/>'


def line(d, cls, width, opacity=1, transform=""):
    move = f' transform="{transform}"' if transform else ""
    return (f'<path class="ColorScheme-{cls}" fill="none" stroke="currentColor" stroke-width="{width}" '
            f'stroke-opacity="{opacity}" stroke-linejoin="miter" stroke-linecap="square"{move} d="{d}"/>')


def glyph(name, cls, x, y, scale, width):
    return line(G[name], cls, round(width / scale, 3), 1, f"translate({x} {y}) scale({scale})")


def large_tile(name):
    tile = "M13 3h48v48l-10 10h-48v-48z"
    return (fill(tile, "Background", 0.9) + fill(tile, "Accent", 0.13) + line(tile, "Accent", 2)
            + line("M3 24v-11l10-10h11 M61 40v11l-10 10h-11", "Text", 2.4) + glyph(name, "Text", 12.8, 12.8, 1.6, 2.8))


def large_folder(badge):
    out = line(FOLDER_BACK, "Accent", 2, 0.6) + fill(FOLDER, "Background", 0.9) + fill(FOLDER, "Accent", 0.24)
    out += line(FOLDER, "Accent", 2.2) + line("M4 25h22l5-6h29", "Accent", 1.6, 0.55)
    return out + (glyph(badge, "Text", 20.500, 27, 0.96, 2.2) if badge else line("M47 49h7", "Text", 2.4))


def large_page(badge):
    outline = SHEET.split(" M40")[0]
    return (fill(outline, "Background", 0.9) + fill(outline, "Accent", 0.1) + line(SHEET, "Accent", 2)
            + glyph(badge, "Text", 17.600, 23, 1.2, 2.5))


# Small icons use the text color: it is the one KDE swaps on selected rows.
def small(name, cls="Text"):
    return glyph(name, cls, -0.500, -0.500, 0.96, 1.3)


def small_folder(badge):
    if not badge:
        return fill(G["folder"], "Text", 0.2) + line(G["folder"], "Text", 1.3)
    if badge in ("home", "monitor"):
        return small(badge)
    return (line("M2.500 17.500v-13.500h6l2 3h9v2", "Text", 1.3, 0.75) + glyph(badge, "Text", 7.500, 8.500, 0.6, 1.2))


def small_page(badge):
    return line("M4.500 9v-7h9l4 4v3", "Text", 1.3, 0.75) + glyph(badge, "Text", 4, 7.500, 0.62, 1.2)


def build(dest, palette, write):
    """Write the theme to dest; returns the number of icon names."""
    names = 0

    def put(folder, listing, big, little):
        nonlocal names
        for name in listing.split():
            write(dest / folder / "scalable" / f"{name}.svg", sheet(palette, 64, big))
            write(dest / folder / "small" / f"{name}.svg", sheet(palette, 22, little))
            names += 1

    for key, listing in APPS.items():
        put("apps", listing, large_tile(key), small(key))
    for key, listing in brands.APPS.items():
        put("apps", listing, large_tile(key), small(key))
    # Tray states that KDE would otherwise shorten to the plain icon.
    dot = "M17 2h3v3h-3z"
    unread = small("telegram") + fill(dot, "NegativeText", 1) + line(dot, "NegativeText", 1)
    muted = small("telegram") + line("M3 3l16 16", "NegativeText", 1.5)
    put("apps", "org.telegram.desktop-attention-symbolic", f'<g transform="scale(2.909)">{unread}</g>', unread)
    put("apps", "org.telegram.desktop-mute-symbolic", f'<g transform="scale(2.909)">{muted}</g>', muted)
    for name in ("folder-new", "folder-add"):
        put("places", name, large_folder("plus"), small_folder("plus"))
    for key, listing in PLACES.items():
        put("places", listing, large_folder(key), small_folder(key))
    put("places", "folder-open", large_folder(None), small_folder(None))
    for key, listing in BARE.items():
        put("places", listing, glyph(key, "Accent", 3.200, 3.200, 2.4, 2.6), small(key))
    for name in ("start-here-kde-symbolic", "start-here-kde-plasma-symbolic", "start-here-symbolic"):
        put("apps", name, glyph("logo", "Text", 3.200, 3.200, 2.4, 3.4), small("logo"))
    for key, listing in MIMES.items():
        put("mimetypes", listing, large_page(key), small_page(key))
    for key, (name, cls) in DIALOGS.items():
        put("status", name, glyph(key, cls, 3.200, 3.200, 2.4, 3), small(key, cls))

    contexts = {"apps": "Applications", "places": "Places", "mimetypes": "MimeTypes", "status": "Status"}
    folders = [f"{c}/{s}" for c in contexts for s in ("scalable", "small")]
    index = ("[Icon Theme]\nName=Kathode\nComment=Line icons that follow the color scheme\n"
             "Comment[fr]=Icônes filaires qui suivent le jeu de couleurs\nInherits=breeze-dark,breeze,hicolor\n"
             "Example=folder\nFollowsColorScheme=true\nDisplayDepth=32\n"
             "DesktopDefault=48\nDesktopSizes=16,22,32,48,64,128,256\nToolbarDefault=22\nToolbarSizes=16,22,32,48\n"
             "SmallDefault=16\nSmallSizes=16,22,32,48\nPanelDefault=48\nPanelSizes=16,22,32,48,64,128,256\n"
             f"Directories={','.join(folders)}\n")
    for f in folders:
        context, size = f.split("/")
        span = "Size=64\nMinSize=28\nMaxSize=512" if size == "scalable" else "Size=22\nMinSize=8\nMaxSize=27"
        index += f"\n[{f}]\nContext={contexts[context]}\nType=Scalable\n{span}\n"
    write(dest / "index.theme", index)
    return names
