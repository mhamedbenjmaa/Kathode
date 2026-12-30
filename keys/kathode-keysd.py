#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tell the active desktop user that *a* key went down, never which one.

Runs as a throwaway system user with read access to input devices. Each key
press becomes one byte on a Unix socket: k(ey), e(nter), s(pace), b(ackspace).
Nothing is stored or logged. Only the user of the active session on seat0 may
listen, and keyboards are opened only while someone does.
"""
import ctypes
import fcntl
import os
import selectors
import socket
import struct
import time

SOCKET = os.path.join(os.environ.get("RUNTIME_DIRECTORY", "/run/kathode-keys"), "events")
EVENT = struct.Struct("llHHi")  # struct input_event
EV_KEY = 1
KINDS = {28: b"e", 96: b"e", 57: b"s", 14: b"b", 111: b"b"}  # default: b"k"
KEY_A, KEY_ENTER, FIRST_BUTTON, LAST_BUTTON = 30, 28, 0x100, 0x15F
KEY_BYTES = 96
EVIOCGBIT_KEY = (2 << 30) | (KEY_BYTES << 16) | (ord("E") << 8) | (0x20 + EV_KEY)
RESCAN = 3.0

libsystemd = ctypes.CDLL("libsystemd.so.0")


def active_uid():
    uid = ctypes.c_uint32()
    ok = libsystemd.sd_seat_get_active(b"seat0", None, ctypes.byref(uid)) >= 0
    return uid.value if ok else None


def peer_uid(conn):
    raw = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    return struct.unpack("iII", raw)[1]


def open_keyboard(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC)
    except OSError:
        return None
    try:
        bits = fcntl.ioctl(fd, EVIOCGBIT_KEY, bytes(KEY_BYTES))
        if all(bits[k // 8] >> (k % 8) & 1 for k in (KEY_A, KEY_ENTER)):
            return fd
    except OSError:
        pass
    os.close(fd)
    return None


class Daemon:
    def __init__(self):
        self.sel = selectors.DefaultSelector()
        self.clients = {}    # socket -> uid
        self.keyboards = {}  # path -> fd
        self.ignored = set()
        self.server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM | socket.SOCK_NONBLOCK)
        if os.path.exists(SOCKET):
            os.unlink(SOCKET)
        self.server.bind(SOCKET)
        os.chmod(SOCKET, 0o666)  # access is decided by peer uid, not by mode
        self.server.listen(8)
        self.sel.register(self.server, selectors.EVENT_READ, self.accept)

    def accept(self):
        conn, _ = self.server.accept()
        uid = peer_uid(conn)
        if uid != active_uid() or len(self.clients) >= 8:
            conn.close()
            return
        conn.setblocking(False)
        self.clients[conn] = uid
        self.sel.register(conn, selectors.EVENT_READ, lambda: self.hangup(conn))

    def hangup(self, conn):
        """Clients never speak: readable means closed or misbehaving."""
        if self.clients.pop(conn, None) is not None:
            self.sel.unregister(conn)
            conn.close()

    def scan(self):
        try:
            found = {f"/dev/input/{n}" for n in os.listdir("/dev/input") if n.startswith("event")}
        except OSError:
            found = set()
        self.ignored &= found
        for path in found - self.ignored - self.keyboards.keys():
            fd = open_keyboard(path)
            if fd is None:
                # May be a node whose permissions udev has not set yet.
                if os.access(path, os.R_OK):
                    self.ignored.add(path)
                continue
            self.keyboards[path] = fd
            self.sel.register(fd, selectors.EVENT_READ, lambda p=path: self.read(p))

    def drop(self, path):
        fd = self.keyboards.pop(path)
        self.sel.unregister(fd)
        os.close(fd)

    def read(self, path):
        try:
            data = os.read(self.keyboards[path], EVENT.size * 64)
        except BlockingIOError:
            return
        except OSError:  # unplugged
            self.drop(path)
            return
        for *_, kind, code, value in EVENT.iter_unpack(data):
            # value 1 is a press; 2 is auto-repeat, 0 a release
            if kind == EV_KEY and value == 1 and not FIRST_BUTTON <= code <= LAST_BUTTON:
                self.send(KINDS.get(code, b"k"))

    def send(self, byte):
        uid = active_uid()
        for conn, owner in list(self.clients.items()):
            if owner != uid:
                continue
            try:
                conn.send(byte)
            except BlockingIOError:
                pass
            except OSError:
                self.hangup(conn)

    def run(self):
        due = 0.0
        while True:
            if self.clients and time.monotonic() >= due:
                self.scan()
                due = time.monotonic() + RESCAN
            elif not self.clients and self.keyboards:
                for path in list(self.keyboards):
                    self.drop(path)
            if not self.clients:
                due = 0.0
            timeout = max(0.0, due - time.monotonic()) if self.clients else None
            for key, _ in self.sel.select(timeout):
                # An earlier callback of this batch may have dropped it.
                if self.sel.get_map().get(key.fd) is key:
                    key.data()


if __name__ == "__main__":
    Daemon().run()
