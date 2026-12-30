#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Optional login screen. System-wide, so it asks for sudo.
# usage: install.sh [ice|amber|phosphor|crimson] | --uninstall
set -eu
cd "$(dirname "$0")"
share=/usr/local/share
conf=/etc/plasmalogin.conf.d/kathode.conf
home=/var/lib/plasmalogin/.config

if [ "${1:-}" = --uninstall ]; then
    sudo rm -f "$conf"
    sudo test ! -d "$home" || sudo /usr/bin/python3 -I greeter-colors.py "$home" --restore
    sudo rm -rf "$share/plasma/wallpapers/kathode.login" "$share/plasma/desktoptheme/Kathode"
    for p in ice amber phosphor crimson; do sudo rm -rf "/usr/share/sddm/themes/kathode-$p"; done
    echo "Login screen removed. If SDDM was using Kathode, pick another theme in System Settings."
    exit 0
fi

[ -d ../dist/login ] || python3 ../build.py
palette=${1:-$(kreadconfig6 --file kdeglobals --group General --key ColorScheme | sed -n 's/^Kathode//p' | tr '[:upper:]' '[:lower:]')}
palette=${palette:-ice}
case "$palette" in
    ice) name=Ice ;; amber) name=Amber ;; phosphor) name=Phosphor ;; crimson) name=Crimson ;;
    *) echo "Unknown palette: $palette" >&2; exit 2 ;;
esac
found=

if command -v plasmalogin >/dev/null 2>&1; then
    found=1
    sudo install -d "$share/plasma/wallpapers" "$share/plasma/desktoptheme" /etc/plasmalogin.conf.d
    sudo rm -rf "$share/plasma/wallpapers/kathode.login" "$share/plasma/desktoptheme/Kathode"
    sudo cp -R ../dist/login/wallpapers/kathode.login "$share/plasma/wallpapers/"
    sudo cp -R ../dist/plasma/desktoptheme/Kathode "$share/plasma/desktoptheme/"
    printf '[Greeter]\nWallpaperPluginId=kathode.login\n' | sudo tee "$conf" >/dev/null
    if grep -qs '^WallpaperPluginId=' /etc/plasmalogin.conf; then
        echo "Note: /etc/plasmalogin.conf already sets a wallpaper, which may win."
        echo "If so, choose Kathode Login in System Settings > Login Screen."
    fi
    if sudo test -d "$home"; then
        sudo /usr/bin/python3 -I greeter-colors.py "$home" "$(realpath "../dist/color-schemes/Kathode$name.colors")"
    fi
    echo "Plasma Login Manager: Kathode $name is set for the next login."
fi

if [ -d /usr/share/sddm/themes ]; then
    found=1
    for p in ice amber phosphor crimson; do
        sudo rm -rf "/usr/share/sddm/themes/kathode-$p"
        sudo cp -R "../dist/login/sddm/kathode-$p" /usr/share/sddm/themes/
    done
    echo "SDDM: themes installed. Choose one in System Settings > Login Screen (SDDM)."
fi

[ -n "$found" ] || { echo "Neither Plasma Login Manager nor SDDM was found." >&2; exit 1; }
