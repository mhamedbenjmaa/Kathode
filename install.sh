#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Per-user install; never needs root and never changes the active theme.
set -eu
cd "$(dirname "$0")"
data="${XDG_DATA_HOME:-$HOME/.local/share}"

remove() {
    rm -rf "$data/plasma/desktoptheme/Kathode" "$data/plasma/wallpapers/kathode.wallpaper"
    rm -rf "$data/icons/Kathode" "$data/sounds/Kathode" "$data/fonts/kathode"
    for id in clock system network processes files globe terminal keys; do rm -rf "$data/plasma/plasmoids/kathode.$id"; done
    for p in Ice Amber Phosphor Crimson; do
        low=$(echo "$p" | tr '[:upper:]' '[:lower:]')
        rm -rf "$data/plasma/look-and-feel/kathode.$low" "$data/aurorae/themes/Kathode$p" "$HOME/.icons/Kathode$p"
        rm -f "$data/color-schemes/Kathode$p.colors" \
              "$data/konsole/Kathode$p.colorscheme" "$data/konsole/Kathode $p.profile"
    done
}

case "${1:-}" in
    --uninstall)
        [ ! -e "$data/kathode/follow-palette.sh" ] || ./apps/install.sh --uninstall
        remove
        rm -rf "${XDG_CACHE_HOME:-$HOME/.cache}/kathode"
        echo "Kathode removed. If it was active, pick another theme in System Settings."
        exit 0 ;;
    "") ;;
    *) echo "Usage: $0 [--uninstall]" >&2; exit 2 ;;
esac

version=$(plasmashell --version 2>/dev/null | awk '{print $2}')
if [ -n "$version" ] && [ "$(printf '6.8\n%s\n' "$version" | sort -V | head -n1)" != 6.8 ]; then
    echo "Kathode needs Plasma 6.8 or newer (found $version)." >&2
    exit 1
fi
python3 build.py
remove
mkdir -p "$data"
for d in plasma color-schemes konsole aurorae icons sounds fonts; do cp -R "dist/$d" "$data/"; done
# Plasma only looks for personal pointer themes here.
mkdir -p "$HOME/.icons"
cp -R dist/cursors/. "$HOME/.icons/"
# Only refreshed here; ./apps/install.sh turns it on.
[ ! -e "$data/kathode/follow-palette.sh" ] || ./apps/install.sh --refresh
command -v fc-cache >/dev/null 2>&1 && fc-cache "$data/fonts" || true
echo "Kathode installed. Open System Settings > Colors & Themes > Global Theme."
echo "System sounds: choose Kathode in System Settings > Sounds > System Sounds."
echo "When updating, log out and back in so Plasma reloads the widgets."
