#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Optional application style, drawn by Kvantum. Per user; never needs root.
set -eu
cd "$(dirname "$0")"
[ "$(id -u)" != 0 ] || { echo "Run this as your normal user, not root." >&2; exit 1; }
config="${XDG_CONFIG_HOME:-$HOME/.config}"
data="${XDG_DATA_HOME:-$HOME/.local/share}/kathode"
kvconfig="$config/Kvantum/kvantum.kvconfig"
units="$config/systemd/user"

copy_themes() {
    mkdir -p "$config/Kvantum"
    for theme in ../dist/Kvantum/*; do
        rm -rf "$config/Kvantum/${theme##*/}"
        cp -R "$theme" "$config/Kvantum/"
    done
}

case "${1:-}" in
    --uninstall)
        systemctl --user disable --now kathode-apps.path 2>/dev/null || true
        rm -f "$units/kathode-apps.path" "$units/kathode-apps.service"
        systemctl --user daemon-reload || true
        old_theme=$(cat "$data/previous-kvantum" 2>/dev/null || true)
        old_style=$(cat "$data/previous-style" 2>/dev/null || true)
        case "$(kreadconfig6 --file "$kvconfig" --group General --key theme)" in Kathode*)
            if [ -n "$old_theme" ]; then
                kwriteconfig6 --file "$kvconfig" --group General --key theme "$old_theme"
            else
                kwriteconfig6 --file "$kvconfig" --group General --key theme --delete
            fi
            case "$(kreadconfig6 --file kdeglobals --group KDE --key widgetStyle)" in kvantum*)
                kwriteconfig6 --notify --file kdeglobals --group KDE --key widgetStyle "${old_style:-Breeze}"
                dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0 ;;
            esac ;;
        esac
        for p in Ice Amber Phosphor Crimson; do rm -rf "$config/Kvantum/Kathode$p"; done
        [ -s "$kvconfig" ] || rm -f "$kvconfig"
        rmdir "$config/Kvantum" 2>/dev/null || true
        rm -f "$data/follow-palette.sh" "$data/apps-palette" "$data/previous-kvantum" "$data/previous-style"
        rmdir "$data" 2>/dev/null || true
        echo "Application style removed."
        exit 0 ;;
    --refresh) copy_themes; cp follow-palette.sh "$data/"; exit 0 ;; # called by ../install.sh
    "") ;;
    *) echo "Usage: $0 [--uninstall]" >&2; exit 2 ;;
esac

if ! command -v kvantummanager >/dev/null 2>&1; then
    echo "This needs Kvantum. Install it first:" >&2
    echo "  Fedora: sudo dnf install kvantum" >&2
    echo "  Arch, CachyOS: sudo pacman -S kvantum" >&2
    echo "  KDE neon only packages the Qt 5 version, which Plasma 6 applications cannot use." >&2
    exit 1
fi
python3 ../build.py
mkdir -p "$data" "$units"
if [ ! -e "$data/follow-palette.sh" ]; then # remember what to restore
    old=$(kreadconfig6 --file "$kvconfig" --group General --key theme)
    case "$old" in Kathode*) old= ;; esac
    echo "$old" > "$data/previous-kvantum"
    style=$(kreadconfig6 --file kdeglobals --group KDE --key widgetStyle)
    case "$style" in kvantum*) [ -n "$old" ] || style=Breeze ;; esac
    echo "$style" > "$data/previous-style"
fi
copy_themes
cp follow-palette.sh "$data/"
for unit in kathode-apps.path kathode-apps.service; do
    sed "s|@CONFIG@|$config|; s|@DATA@|$data|" "$unit" > "$units/$unit"
done
systemctl --user daemon-reload
systemctl --user enable kathode-apps.path
systemctl --user restart kathode-apps.path
sh "$data/follow-palette.sh" now
echo "Application style installed. It follows the Kathode palette you choose."
echo "Reopen applications that still show the old style."
