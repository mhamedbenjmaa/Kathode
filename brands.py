# SPDX-License-Identifier: GPL-3.0-or-later
"""Glyphs for popular third-party programs.

Our own line drawings that evoke each program; no official artwork is used,
and no affiliation is implied. Names must not be a prefix of an unrelated icon
("code", "zoom"): KDE shortens names at dashes, so "zoom" would catch "zoom-in".
"""


def ring(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


GLYPHS = {
    "firefox": "M12 3a9 9 0 1 0 9 9c0-3.200-1.500-5.700-3.800-7.200c.6 2 .2 3.200-.8 3.800c-.4-2.600-2-4.700-4.400-5.600z"
               + ring(11.5, 13, 3.6) + "M4.500 7.500l1-3.500 3 1.500",
    "chrome": ring(12, 12, 9) + ring(12, 12, 3.6) + "M12 8.400h8.200 M8.900 13.800l-4.200-7.100 M15.100 13.800l-4.200 7.100",
    "edge": "M3 12.500a9 9 0 0 1 18-1c0 3-2 4.500-4.500 4.500c-2 0-3-1-2.500-2.500a3.600 3.600 0 1 0-5.500 3.500"
            "c1.500 2.500 5 3.700 8.500 2.700 M3 12.500c0 5 4 8.500 9 8.500",
    "brave": "M7 3h10l2.500 3-.5 2.500-2.500 8.500-4.500 4-4.500-4-2.500-8.500-.5-2.500z M8 9l4 1.500 4-1.500 M12 10.500v5 M9.500 14l2.500 2 2.500-2",
    "opera": ring(12, 12, 9) + "M12 6c-2.300 0-3.700 2.700-3.700 6s1.400 6 3.700 6 3.700-2.700 3.700-6-1.400-6-3.700-6z",
    "vivaldi": "M7 3h14v14l-4 4h-14v-14z M7.500 8.500l4.500 7.500 4.500-7.500",
    "tor": ring(12, 12, 9) + "M12 3v18 M12 6.500a5.500 5.500 0 0 1 0 11 M12 10a2 2 0 0 1 0 4",
    "vscode": "M16.500 2.500l4.500 2v15l-4.500 2-9.500-9.500z M16.500 8l-4.500 4 4.500 4z M7 10l-3-2.500-1.500 1 3.800 3.500-3.800 3.500 1.500 1 3-2.500",
    "ide": "M3 3h18v18h-18z M6 17.500h6 M6.500 6.500h3 M8 6.500v6 M6.500 12.500h3 M13 6.500h4v4.500a2 2 0 0 1-4 .5",
    "vim": "M3 4h6 M6 4v16l13-14.500v-1.500h-6 M12 4v7",
    "neovim": "M5 6.500v14.500 M5 3l14 18v-18",
    "sublime": "M19 4l-14 5v3.500l14 4.500-14 4 M19 4v4l-9 3.500",
    "zed": "M4 4h16l-16 16h16",
    "git": "M12 2l10 10-10 10-10-10z M9 6l6.500 6.500 M11 8.500v7.500" + ring(11, 16, .8) + ring(15.5, 12.5, .8),
    "docker": "M2 12.500h16.500c.8-1.800 2-2.300 3.500-2.300c0 2-1 3.300-3 3.800c-1 3.700-4 6-8.500 6c-5 0-8-2.500-8.500-7.500z "
              "M4.500 12.500v-3.500h9v3.500 M7.500 12.500v-6.500h3v6.500",
    "discord": "M7.500 5c3-.8 6-.8 9 0c2.300 3.300 3.800 7 4 11.500c-1.500 1.300-3 2-5 2.500l-1.300-2.300c-1.500.4-3 .4-4.400 0l-1.300 2.300"
               "c-2-.5-3.500-1.200-5-2.500c.2-4.500 1.700-8.200 4-11.500z" + ring(9, 12, 1.2) + ring(15, 12, 1.2),
    "slack": "M9 3v18 M15 3v18 M3 9h18 M3 15h18",
    "telegram": "M21 3.500l-18.500 7.500 6 2.500 2.500 6.500 3.500-4.500 4 3z M8.500 13.500l12.500-10",
    "signal": ring(12, 11.5, 8.5) + "M6 18l-2.500 3.500 5-1.200 M8.500 11.500h7",
    "whatsapp": ring(12, 11.5, 8.5) + "M6 18l-2.500 3.500 5-1.200 M9 8c0 4 2.500 6.500 6.500 6.500l.5-2-2-.8-1 1c-1.200-.6-2-1.400-2.500-2.500l1-1-.8-2z",
    "matrix": "M6.500 3h-3.500v18h3.500 M17.500 3h3.500v18h-3.500 M8 16v-6.500 M8 11l2-1.500 2 1.500v5 M12 11l2-1.500 2 1.500v5",
    "spotify": ring(12, 12, 9) + "M7 9.300c3.500-1 7-.6 10.200 1 M7.500 12.700c3-.8 6-.5 8.500.9 M8 15.900c2.300-.6 4.600-.4 6.500.7",
    "vlc": "M10 3h4l4.500 14h-13z M8.700 8h6.600 M7.200 12.500h9.600 M3 17h18v4h-18z",
    "mpv": ring(12, 12, 9) + "M10 8l6.500 4-6.500 4z",
    "obs": ring(12, 12, 9) + ring(12, 7.8, 2.2) + ring(8.3, 14.2, 2.2) + ring(15.7, 14.2, 2.2),
    "steam": ring(16, 8.5, 4.5) + ring(16, 8.5, 1.8) + ring(8, 16.5, 3.2) + "M2.500 13.500l3 1.200 M10.500 14.500l2.500-2.500",
    "gimp": "M3.500 4l5.500 4h6l5.500-4-1.500 10-4 5.500h-6l-4-5.500z M12 15.500v.5" + ring(9.2, 12, 1) + ring(14.8, 12, 1),
    "inkscape": "M12 2.500l9.500 9.500-4 3.500h-11l-4-3.500z M7.500 19h9 M10 21.500h4 M8 9l2 2 2-2 2 2 2-2",
    "blender": ring(14.5, 13.5, 5.5) + ring(14.5, 13.5, 1.9) + "M9.500 11l-7 5.500 M2.500 9h11 M12 3.500l6 5.500",
    "sigma": "M18 6v-2h-12l6.500 8-6.500 8h12v-2",
    "obsidian": "M9 2.500l7 3.500 3 7-4 8.500-8-2-3-6z M9 2.500l1 8-3 9 M10 10.500l9 2.500 M10 10.500l5 11",
    "wireshark": "M2.500 18.500c6 0 7-14 18-14c-4.500 5-3.500 10 1 14z",
    "nextcloud": ring(12, 12, 4) + ring(4.8, 12, 2.4) + ring(19.2, 12, 2.4),
    "wine": "M7 3h10c.3 6-1.200 10-5 10s-5.300-4-5-10z M12 13v7.500 M8 20.500h8 M7 7.500h10",
}

# Keys not listed above come from the main glyph set.
APPS = {
    "firefox": "firefox org.mozilla.firefox firefox-esr firefox-developer-edition firefox-nightly librewolf "
               "io.gitlab.librewolf-community zen-browser app.zen_browser.zen floorp waterfox",
    "chrome": "google-chrome com.google.Chrome google-chrome-beta google-chrome-unstable chromium "
              "chromium-browser org.chromium.Chromium ungoogled-chromium io.github.ungoogled_software.ungoogled_chromium",
    "edge": "microsoft-edge microsoft-edge-stable microsoft-edge-beta microsoft-edge-dev com.microsoft.Edge",
    "brave": "brave brave-browser brave-desktop com.brave.Browser",
    "opera": "opera com.opera.Opera",
    "vivaldi": "vivaldi vivaldi-stable com.vivaldi.Vivaldi",
    "tor": "torbrowser tor-browser org.torproject.torbrowser-launcher",
    "vscode": "vscode visual-studio-code com.visualstudio.code code-oss com.visualstudio.code-oss vscodium codium "
              "com.vscodium.codium cursor-ide windsurf",
    "ide": "intellij-idea idea com.jetbrains.IntelliJ-IDEA-Community com.jetbrains.IntelliJ-IDEA-Ultimate pycharm "
           "com.jetbrains.PyCharm-Community com.jetbrains.PyCharm-Professional webstorm com.jetbrains.WebStorm phpstorm "
           "com.jetbrains.PhpStorm clion com.jetbrains.CLion rustrover com.jetbrains.RustRover goland "
           "com.jetbrains.GoLand jetbrains-toolbox android-studio com.google.AndroidStudio",
    "vim": "vim gvim org.vim.Vim",
    "neovim": "nvim neovim io.neovim.nvim neovide",
    "sublime": "sublime-text com.sublimetext.three sublime_text",
    "zed": "zed dev.zed.Zed",
    "git": "github-desktop io.github.shiftey.Desktop gitkraken com.axosoft.GitKraken org.kde.kommit git-gui git-cola",
    "docker": "docker docker-desktop io.podman_desktop.PodmanDesktop podman-desktop",
    "discord": "discord com.discordapp.Discord vesktop dev.vencord.Vesktop webcord",
    "slack": "slack com.slack.Slack",
    "telegram": "org.telegram.desktop telegram-desktop",
    "signal": "signal-desktop org.signal.Signal",
    "whatsapp": "whatsapp com.rtosta.zapzap whatsapp-desktop",
    "matrix": "element-desktop im.riot.Riot nheko im.nheko.Nheko",
    "camcorder": "Zoom us.zoom.Zoom teams-for-linux com.github.IsmaelMartinez.teams_for_linux",
    "mail": "thunderbird org.mozilla.Thunderbird net.thunderbird.Thunderbird org.mozilla.thunderbird",
    "spotify": "spotify com.spotify.Client spotify-client",
    "vlc": "vlc org.videolan.VLC",
    "mpv": "mpv io.mpv.Mpv smplayer io.github.celluloid_player.Celluloid",
    "obs": "com.obsproject.Studio obs-studio",
    "steam": "steam com.valvesoftware.Steam",
    "game": "lutris net.lutris.Lutris com.heroicgameslauncher.hgl heroic org.prismlauncher.PrismLauncher "
            "minecraft-launcher retroarch org.libretro.RetroArch org.godotengine.Godot godot",
    "gimp": "gimp org.gimp.GIMP",
    "inkscape": "inkscape org.inkscape.Inkscape",
    "blender": "blender org.blender.Blender",
    "brush": "krita org.kde.krita org.kde.Krita",
    "headphones": "audacity org.audacityteam.Audacity tenacity",
    "page": "libreoffice-writer libreoffice-startcenter libreoffice-main org.libreoffice.LibreOffice calibre "
            "calibre-gui com.calibre_ebook.calibre org.onlyoffice.desktopeditors",
    "table": "libreoffice-calc",
    "slides": "libreoffice-impress",
    "image": "libreoffice-draw darktable org.darktable.Darktable",
    "disk": "libreoffice-base dbeaver io.dbeaver.DBeaverCommunity",
    "sigma": "libreoffice-math",
    "obsidian": "obsidian md.obsidian.Obsidian",
    "text": "logseq com.logseq.Logseq joplin net.cozic.joplin_desktop",
    "key": "keepassxc org.keepassxc.KeePassXC keepassxc-dark 1password",
    "shield": "bitwarden com.bitwarden.desktop",
    "box": "virtualbox virt-manager org.virt_manager.virt-manager org.gnome.Boxes gnome-boxes",
    "download": "qbittorrent org.qbittorrent.qBittorrent transmission com.transmissionbt.Transmission deluge",
    "wireshark": "wireshark org.wireshark.Wireshark",
    "network": "filezilla org.filezillaproject.Filezilla remmina org.remmina.Remmina anydesk teamviewer",
    "nextcloud": "Nextcloud nextcloud com.nextcloud.desktopclient.nextcloud",
    "refresh": "syncthing syncthing-gtk",
    "cloud": "dropbox com.dropbox.Client",
    "camera": "flameshot org.flameshot.Flameshot",
    "wine": "wine bottles com.usebottles.bottles",
    "terminal": "com.mitchellh.ghostty org.wezfurlong.wezterm foot tilix com.gexperts.Tilix terminator htop btop",
    "code": "postman com.getpostman.Postman insomnia rest.insomnia.Insomnia",
}
