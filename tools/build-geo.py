#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shrink the DB-IP City Lite CSV (CC BY 4.0) to the coarse table used by the globe.

usage: build-geo.py dbip-city-lite-YYYY-MM.csv.gz OUTPUT

Format, little endian: "GLG1", u32 n4, u32 n6, then n4 u32 starts (IPv4 >> 8),
n6 u64 starts (IPv6 >> 80), n4 + n6 u16 cells. A cell is a 2 degree square,
row * 180 + column; 65535 means unknown.
"""
import csv
import gzip
import ipaddress
import struct
import sys
from array import array

NONE = 65535


def cell(lat, lon):
    lat, lon = float(lat), float(lon)
    if lat == 0 and lon == 0:
        return NONE
    return min(89, int((lat + 90) / 2)) * 180 + min(179, int((lon + 180) / 2))


def main():
    starts, cells = (array("I"), array("Q")), (array("H"), array("H"))
    with gzip.open(sys.argv[1], "rt", encoding="utf-8", newline="") as f:
        for row in csv.reader(f):
            first = ipaddress.ip_address(row[0])
            six = first.version == 6
            # Round up: a block belongs to whoever owns its first address.
            shift = 80 if six else 8
            key = (int(first) + (1 << shift) - 1) >> shift
            place = cell(row[-2], row[-1])
            s, c = starts[six], cells[six]
            if s and s[-1] == key:
                c[-1] = place
                if len(c) > 1 and c[-2] == place:
                    s.pop(), c.pop()
            elif not c or c[-1] != place:
                s.append(key), c.append(place)
    if sys.byteorder == "big":
        for a in (*starts, *cells):
            a.byteswap()
    with open(sys.argv[2], "wb") as out:
        out.write(b"GLG1" + struct.pack("<II", len(starts[0]), len(starts[1])))
        for a in (*starts, *cells):
            a.tofile(out)
    print(f"{len(starts[0])} IPv4 and {len(starts[1])} IPv6 ranges")


main()
