# Kathode

![The Kathode desktop changing from Ice to Amber, Phosphor and Crimson](docs/palettes.webp)

**[Watch the video](https://www.youtube.com/watch?v=bT4op4VmxWU)** (37 seconds, with sound)

A sci-fi terminal HUD for KDE Plasma, built from native parts: a Plasma style,
color schemes, Konsole profiles, a wallpaper and desktop widgets.
Inspired by the look of [eDEX-UI](https://github.com/GitSquared/edex-ui); its key
sound is reused in the optional key sounds ([credits](src/sounds/CREDITS.md)).

- **Four palettes:** Ice, Amber, Phosphor, Crimson. Widgets, panel and wallpaper follow the active one.
- **Window frames, splash screen and mouse pointers** for each palette.
- **Widgets:** clock, processor and memory, network, processes, files, terminal, and a globe
  with live day and night. None of them goes online.
- **Icons, system sounds and fonts included** (Chakra Petch and JetBrains Mono, both under the OFL).

![Kathode Ice](docs/ice.jpg)

| Amber | Phosphor | Crimson |
|---|---|---|
| ![Kathode Amber](docs/amber.jpg) | ![Kathode Phosphor](docs/phosphor.jpg) | ![Kathode Crimson](docs/crimson.jpg) |

## Install

Targets Plasma 6.8 or newer; tested on Fedora 45, CachyOS and KDE neon. Building needs Python 3 only.

```sh
./install.sh
```

To update: `git pull && ./install.sh`, then log out and back in.

Then pick a Kathode theme in System Settings → Global Theme. Tick **Desktop and
window layout** to get the ready-made desktop: **this replaces your current panels
and widgets.** Without it, only colors and style change.

Wait about 30 seconds before logging out: Plasma saves the widget positions with
a delay, and logging out too early leaves them piled up in the top left corner.

### Terminal

The terminal widget has five tabs, like eDEX-UI. It needs the Qt 6 version of
[QMLTermWidget](https://github.com/Swordfish90/qmltermwidget) (Fedora:
`sudo dnf install qmltermwidget`, Arch and CachyOS: `sudo pacman -S qmltermwidget`; KDE neon has no Qt 6 package yet);
without it the widget only shows a hint, and
everything else works.

Click an empty tab or press Ctrl+Shift+T to open a shell, Ctrl+Shift+1…5 to switch,
Ctrl+Shift+W or middle-click to close, Ctrl+Shift+C / V to copy and paste.

If zsh is installed, the widget uses it with a framed prompt after the *jonathan*
theme of [Oh My Zsh](https://ohmyz.sh). Your `.zshrc` is loaded if you have one,
otherwise Oh My Zsh if present; neither is ever modified. Powerlevel10k
is set aside in this widget only. The widget settings can turn
this off to get your normal shell.

Its shells run inside Plasma: they end if Plasma restarts. Use a regular terminal
for long jobs; in Konsole, pick a Kathode profile in Settings → Manage Profiles.

### Globe

Arcs show where your current connections go, and in green the ones that come in.
Everything is worked out on your computer: no address is sent anywhere. Places
are approximate, and with a VPN you mostly see the VPN server. Your own position
comes from the time zone; you can set it by hand or turn the arcs off in the
widget settings.

## Application style (optional)

Buttons, menus, tabs and fields with the same cut corners as the windows, drawn by
[Kvantum](https://github.com/tsujan/Kvantum). Without it, applications keep the
Breeze shapes in the Kathode colors.

```sh
sudo dnf install kvantum        # Arch, CachyOS: sudo pacman -S kvantum
./apps/install.sh               # as your normal user
./apps/install.sh --uninstall   # restores the previous style
```

A small systemd user unit watches the KDE settings file and switches the style
when you pick another Kathode palette. If you re-apply the palette already in use,
Plasma goes back to Breeze: choose kvantum again in System Settings > Colors &
Themes > Application Style. KDE neon only packages Kvantum for Qt 5, so this part
does not work there.

## Key sounds (optional)

```sh
./keys/install.sh              # as your normal user; asks for sudo
./keys/install.sh --uninstall
```

Wayland rightly stops applications from watching the keyboard, so this needs a
small system service. What it does, and does not do:

- `kathode-keysd` reads input devices as an unprivileged, sandboxed, throwaway
  user with no network access.
- It passes on one of four signals: key, Enter, space or backspace. It never
  passes on which key, and stores or logs nothing.
- Only the user of the active session can listen. Programs running as that user
  can therefore see the *timing* of key presses, including while a password is typed.
- Letters use the eDEX-UI key sound by IceWolf; the others are synthesized by `build.py`. Adjust **Kathode Keys** in the audio mixer.

The **Kathode Key Sounds** widget turns them on and off from the panel, and remembers
your choice. While they are off, the keyboard is not read at all. The ready-made
desktop includes it; otherwise, right-click the panel and choose *Add Widgets*. It
stays hidden when the key sounds are not installed.

Needs systemd, Python 3 and PipeWire or PulseAudio (`libpulse-simple`).

### Icons, fonts and system sounds

Icons and fonts come with the global theme. System sounds have to be chosen once
in System Settings > Colors & Themes > System Sounds.

The icon theme covers KDE applications, settings, folders and common file types,
and follows the color scheme. Popular programs (browsers, editors, chat, media,
games...) get our own line drawings: these are not official logos, and Kathode is
not affiliated with those projects. Anything else keeps its own icon.

Switching to another global theme may leave the Kathode fonts in place: reset
them in System Settings > Text & Fonts.

## Login screen (optional)

The login screen belongs to the system, so it has its own installer:

```sh
./login/install.sh              # follows your current palette; asks for sudo
./login/install.sh amber        # or ice, phosphor, crimson
./login/install.sh --uninstall
```

- **Lock screen** (also shown after sleep): the same globe behind the password field.
- **SDDM**: a complete theme per palette. Choose it in System Settings afterwards.
- **Plasma Login Manager**: animated backdrop and colors. Its form is built into
  the program and cannot be themed, so its layout stays the standard one. The
  previous colors are backed up and restored on uninstall.

To preview the SDDM theme without logging out:
`sddm-greeter-qt6 --test-mode --theme dist/login/sddm/kathode-ice`

## Develop

`palettes.json` holds the colors, `src/` the widgets and wallpaper, `po/` the
translations. `build.py` writes ready-to-copy packages to `dist/`.

## Credits

- [IP Geolocation by DB-IP](https://db-ip.com), IP to City Lite, CC BY 4.0, reduced by `tools/build-geo.py`.

Coastlines: [Natural Earth](https://www.naturalearthdata.com), public domain.
Fonts: [Chakra Petch](https://github.com/m4rc1e/Chakra-Petch) and
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), SIL Open Font License 1.1.
Icons, pointers and system sounds are original, made by `icons.py`, `cursors.py` and `sounds.py`.
Key sound: IceWolf, from eDEX-UI ([details](src/sounds/CREDITS.md)).

## License

GPL-3.0-or-later.
