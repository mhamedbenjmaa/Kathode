#!/usr/bin/python3 -I
# SPDX-License-Identifier: GPL-3.0-or-later
"""Play a sound for each byte sent by kathode-keysd. Runs in the user session.

The volume is the one of "Kathode Keys" in Plasma's mixer.
"""
import array
import ctypes
import random
import select
import socket
import sys
import time
import wave
from pathlib import Path

SOCKET = "/run/kathode-keys/events"
RATE = 48000
CHUNK = RATE // 200       # 5 ms
IDLE = RATE * 3 // CHUNK  # chunks of silence before the stream is closed

pulse = ctypes.CDLL("libpulse-simple.so.0")


class SampleSpec(ctypes.Structure):
    _fields_ = [("format", ctypes.c_int), ("rate", ctypes.c_uint32), ("channels", ctypes.c_uint8)]


class BufferAttr(ctypes.Structure):
    _fields_ = [(n, ctypes.c_uint32) for n in
                ("maxlength", "tlength", "prebuf", "minreq", "fragsize")]


pulse.pa_simple_new.restype = ctypes.c_void_p
pulse.pa_simple_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                                ctypes.c_char_p, ctypes.POINTER(SampleSpec), ctypes.c_void_p,
                                ctypes.POINTER(BufferAttr), ctypes.POINTER(ctypes.c_int)]
pulse.pa_simple_write.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_int)]
pulse.pa_simple_free.argtypes = [ctypes.c_void_p]


def open_stream():
    spec = SampleSpec(3 if sys.byteorder == "little" else 4, RATE, 1)  # S16
    unset = 0xFFFFFFFF
    attr = BufferAttr(unset, CHUNK * 2 * 4, CHUNK * 2 * 2, CHUNK * 2, unset)  # about 20 ms
    return pulse.pa_simple_new(None, b"Kathode Keys", 1, None, b"Key sounds",
                               ctypes.byref(spec), None, ctypes.byref(attr), None)


def load(folder):
    sounds = {}
    for path in sorted(folder.glob("*.wav")):
        with wave.open(str(path)) as w:
            data = array.array("h", w.readframes(w.getnframes()))
        if sys.byteorder == "big":
            data.byteswap()
        sounds.setdefault(path.stem.split("-")[0], []).append(data)
    return sounds


def serve(conn, sounds):
    names = {ord("k"): "key", ord("e"): "enter", ord("s"): "space", ord("b"): "back"}
    pending = array.array("h")
    stream, silent = None, 0
    try:
        while True:
            if stream is None or select.select([conn], [], [], 0)[0]:
                data = conn.recv(64)
                if not data:
                    return
                for byte in data[-6:]:
                    sound = random.choice(sounds[names.get(byte, "key")])
                    if len(pending) < len(sound):
                        pending.extend([0] * (len(sound) - len(pending)))
                    for i, v in enumerate(sound):
                        pending[i] = max(-32768, min(32767, pending[i] + v))
                if stream is None:
                    stream = open_stream()
                    if not stream:  # no sound server right now: stay quiet
                        stream = None
                        pending = array.array("h")
                        continue
            chunk, pending = pending[:CHUNK], pending[CHUNK:]
            silent = 0 if chunk else silent + 1
            raw = chunk.tobytes().ljust(CHUNK * 2, b"\0")
            if silent > IDLE or pulse.pa_simple_write(stream, raw, len(raw), None) < 0:
                pulse.pa_simple_free(stream)
                stream, silent, pending = None, 0, array.array("h")
    finally:
        if stream:
            pulse.pa_simple_free(stream)


def main():
    sounds = load(Path(__file__).resolve().parent / "sounds")
    while True:
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
                conn.connect(SOCKET)
                serve(conn, sounds)
        except OSError:
            pass
        time.sleep(3)  # service restarting, or our session is not active


if __name__ == "__main__":
    main()
