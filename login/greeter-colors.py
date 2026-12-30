#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Merge a .colors file into the Plasma Login Manager greeter's kdeglobals.

usage: greeter-colors.py CONFIG_DIR SCHEME.colors | greeter-colors.py CONFIG_DIR --restore
"""
import configparser
import os
import shutil
import sys
from pathlib import Path

FILES = ("kdeglobals", "plasmarc")


def load(path):
    c = configparser.RawConfigParser(strict=False, delimiters=("=",), comment_prefixes=("#",),
                                     interpolation=None, default_section="\0")
    c.optionxform = str
    if path.exists():
        c.read(path, encoding="utf-8")
    return c


def save(conf, path, owner):
    tmp = path.with_name(path.name + ".kathode-new")
    with open(tmp, "w", encoding="utf-8") as f:
        conf.write(f, space_around_delimiters=False)
    os.chown(tmp, owner.st_uid, owner.st_gid)
    os.chmod(tmp, 0o600)
    tmp.replace(path)


def main():
    folder, scheme = Path(sys.argv[1]), sys.argv[2]
    owner = folder.stat()
    for name in FILES:
        path, backup = folder / name, folder / f"{name}.kathode-backup"
        if scheme == "--restore":
            if backup.exists():
                # An empty backup means that the file did not exist before.
                backup.replace(path) if backup.stat().st_size else (path.unlink(missing_ok=True),
                                                                    backup.unlink())
        elif not backup.exists():
            shutil.copy2(path, backup) if path.exists() else backup.touch()
            os.chown(backup, owner.st_uid, owner.st_gid)
    if scheme == "--restore":
        return

    globs, colors = load(folder / "kdeglobals"), load(Path(scheme))
    for section in colors.sections():
        if not globs.has_section(section):
            globs.add_section(section)
        for key, value in colors.items(section):
            globs.set(section, key, value)
    globs.remove_option("General", "ColorSchemeHash")
    save(globs, folder / "kdeglobals", owner)

    plasma = load(folder / "plasmarc")
    if not plasma.has_section("Theme"):
        plasma.add_section("Theme")
    plasma.set("Theme", "name", "Kathode")
    save(plasma, folder / "plasmarc", owner)


main()
