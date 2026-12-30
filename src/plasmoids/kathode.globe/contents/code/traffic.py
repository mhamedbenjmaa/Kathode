#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print where this computer's current connections go, as JSON.

Everything is local: connections come from /proc/net, positions from the
bundled table, and home from the time zone. No address is printed or sent.
"""
import ipaddress
import json
import lzma
import mmap
import os
import re
import struct
import sys
from pathlib import Path

NONE = 65535
LISTEN, ESTABLISHED, TIME_WAIT = "0A", "01", "06"
PACKED = Path(__file__).resolve().parent.parent / "data/geo.bin.xz"


def table():
    """Memory-map the table, unpacking it into the cache the first time."""
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "kathode"
    info = PACKED.stat()
    path = cache / f"geo-{info.st_size}.bin"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        for old in cache.glob("geo-*"):
            old.unlink(missing_ok=True)
        tmp = cache / f"geo-{os.getpid()}.tmp"
        tmp.write_bytes(lzma.decompress(PACKED.read_bytes()))
        tmp.replace(path)
    with open(path, "rb") as f:
        return mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)


def locate(geo, address):
    n4, n6 = struct.unpack_from("<II", geo, 4)
    six = address.version == 6
    key = int(address) >> (80 if six else 8)
    base, size, kind, count = (12 + 4 * n4, 8, "<Q", n6) if six else (12, 4, "<I", n4)
    low, high = 0, count
    while low < high:
        mid = (low + high) // 2
        if struct.unpack_from(kind, geo, base + mid * size)[0] <= key:
            low = mid + 1
        else:
            high = mid
    if not low:
        return None
    cells = 12 + 4 * n4 + 8 * n6 + (2 * n4 if six else 0)
    cell = struct.unpack_from("<H", geo, cells + 2 * (low - 1))[0]
    return None if cell == NONE else (cell // 180 * 2 - 89, cell % 180 * 2 - 179)


def parse(text):
    host, port = text.split(":")
    raw = b"".join(int(host[i:i + 8], 16).to_bytes(4, sys.byteorder) for i in range(0, len(host), 8))
    address = ipaddress.ip_address(raw)
    return getattr(address, "ipv4_mapped", None) or address, int(port, 16)


def connections(proc):
    """Yield (remote address, incoming) for each current or just closed link."""
    rows, listening = [], set()
    for name in ("tcp", "tcp6", "udp", "udp6"):
        try:
            lines = (proc / name).read_text().splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            _, local, remote, state = line.split()[:4]
            port = int(local.split(":")[1], 16)
            if state == LISTEN and name.startswith("tcp"):
                listening.add(port)
            elif state == ESTABLISHED or state == TIME_WAIT:
                rows.append((name[:3], port, parse(remote)[0]))
    for kind, port, address in rows:
        if address.is_global and not address.is_multicast:
            yield address, kind == "tcp" and port in listening


def home():
    zone = os.environ.get("TZ", "").lstrip(":") or os.path.realpath("/etc/localtime").partition("zoneinfo/")[2]
    try:
        for line in Path("/usr/share/zoneinfo/zone.tab").read_text().splitlines():
            part = line.split("\t")
            if not line.startswith("#") and part[2] == zone:
                found = re.fullmatch(r"([+-]\d{4,6})([+-]\d{5,7})", part[1])
                return [angle(found[1], 2), angle(found[2], 3)]
    except (OSError, IndexError, TypeError):
        pass
    return None


def angle(text, digits):
    value = int(text[1:1 + digits]) + int(text[1 + digits:3 + digits]) / 60
    return round(-value if text[0] == "-" else value, 1)


def main():
    proc = Path(sys.argv[1] if len(sys.argv) > 1 else "/proc/net")
    places, total, geo = {}, 0, table()
    for address, incoming in connections(proc):
        total += 1
        where = locate(geo, address)
        if where:
            key = (*where, incoming)
            places[key] = places.get(key, 0) + 1
    links = [{"lat": a, "lon": o, "in": i, "n": n}
             for (a, o, i), n in sorted(places.items(), key=lambda p: -p[1])]
    print(json.dumps({"home": home(), "total": total, "links": links}))


if __name__ == "__main__":
    main()
