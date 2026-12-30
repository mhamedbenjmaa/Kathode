#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Optional key sounds. Run as your normal user; asks for sudo where needed.
set -eu
cd "$(dirname "$0")"
lib=/usr/local/lib/kathode-keys
[ "$(id -u)" != 0 ] || { echo "Run this as your normal user, not root." >&2; exit 1; }

case "${1:-}" in
    --uninstall)
        systemctl --user disable --now kathode-keys-player.service 2>/dev/null || true
        sudo systemctl disable --now kathode-keysd.service 2>/dev/null || true
        sudo rm -rf "$lib"
        sudo rm -f /etc/systemd/system/kathode-keysd.service \
                   /etc/systemd/user/kathode-keys-player.service
        sudo systemctl daemon-reload
        systemctl --user daemon-reload
        echo "Key sounds removed."
        exit 0 ;;
    "") ;;
    *) echo "Usage: $0 [--uninstall]" >&2; exit 2 ;;
esac

[ -d ../dist/keys/sounds ] || python3 ../build.py
sudo rm -rf "$lib/sounds"
sudo install -d "$lib/sounds"
sudo install -m 644 kathode-keysd.py kathode-keys-player.py "$lib/"
sudo install -m 644 ../dist/keys/sounds/* "$lib/sounds/"
sudo install -m 644 kathode-keysd.service /etc/systemd/system/
sudo install -D -m 644 kathode-keys-player.service /etc/systemd/user/kathode-keys-player.service
sudo systemctl daemon-reload
systemctl --user daemon-reload
sudo systemctl enable kathode-keysd.service
systemctl --user enable kathode-keys-player.service
sudo systemctl restart kathode-keysd.service
systemctl --user restart kathode-keys-player.service
echo "Key sounds on. Volume: Kathode Keys in the audio mixer (while typing)."
