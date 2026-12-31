#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Gives applications the Kvantum theme of the active Kathode palette.
# Started by kathode-apps.path whenever the KDE settings file changes.
set -eu
config="${XDG_CONFIG_HOME:-$HOME/.config}"
state="${XDG_DATA_HOME:-$HOME/.local/share}/kathode/apps-palette"

[ "${1:-}" = now ] || sleep 1 # let Plasma finish writing the new global theme
scheme=$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)
[ "${1:-}" = now ] || [ "$scheme" != "$(cat "$state" 2>/dev/null)" ] || exit 0
echo "$scheme" > "$state"

# Any other color scheme: leave the application style to the user.
case "$scheme" in Kathode*) ;; *) exit 0 ;; esac
[ -d "$config/Kvantum/$scheme" ] || exit 0
kwriteconfig6 --file "$config/Kvantum/kvantum.kvconfig" --group General --key theme "$scheme"
kwriteconfig6 --notify --file kdeglobals --group KDE --key widgetStyle kvantum
# "Style changed", so running applications reload it.
dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0
