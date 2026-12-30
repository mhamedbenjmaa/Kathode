# SPDX-License-Identifier: GPL-3.0-or-later
"""System sound theme, synthesised with the standard library only.

All sounds share one voice (a soft sine with a little FM shimmer) and one
scale (A minor pentatonic), so that they sound like a single machine.
"""
import array
import math
import random
import sys
import wave

RATE = 44100
NOTES = {"A3": 220.0, "C4": 261.63, "D4": 293.66, "E4": 329.63, "G4": 392.0, "A4": 440.0, "C5": 523.25,
         "D5": 587.33, "E5": 659.25, "G5": 783.99, "A5": 880.0, "C6": 1046.5, "D6": 1174.66, "E6": 1318.51,
         "G6": 1567.98, "A6": 1760.0, "A2": 110.0, "E3": 164.81, "D3": 146.83, "A#3": 233.08}


def tone(at, note, length, level=1.0, shimmer=1.2, to=None, attack=0.004):
    return ("tone", at, NOTES[note], NOTES[to or note], length, level, shimmer, attack)


def tick(at, level=0.4, length=0.012):
    return ("tick", at, length, level)


def sweep(at, low, high, length, level=0.5):
    """Smooth glide without the shimmer, for power-up and power-down."""
    return ("tone", at, NOTES[low], NOTES[high], length, level, 0.3, length * 0.35)


def run(at, notes, step, length, level=0.8):
    return [tone(at + i * step, n, length, level) for i, n in enumerate(notes.split())]


# name: (peak level, echo amount, events)
SOUNDS = {
    "desktop-login": (0.42, 0.45, [sweep(0, "A3", "A4", 0.9, 0.5), *run(0.25, "A4 C5 E5 A5", 0.11, 0.55),
                                   tone(0.72, "E6", 0.9, 0.5), tick(0), tick(0.12), tick(0.2)]),
    "desktop-logout": (0.38, 0.45, [*run(0, "A5 E5 C5 A4", 0.11, 0.45), sweep(0.3, "A4", "A2", 0.8, 0.6)]),
    "service-login": (0.3, 0.3, run(0, "E5 A5", 0.08, 0.3)),
    "service-logout": (0.3, 0.3, run(0, "A5 E5", 0.08, 0.3)),
    "bell": (0.32, 0.25, [tick(0), tone(0, "A5", 0.22)]),
    "bell-window-system": (0.32, 0.25, [tick(0), tone(0, "A5", 0.22)]),
    "audio-volume-change": (0.28, 0.0, [tick(0, 0.5), tone(0, "E5", 0.07, 0.8)]),
    "button-pressed": (0.22, 0.0, [tick(0, 0.8), tone(0, "A5", 0.035, 0.5)]),
    "button-pressed-modifier": (0.22, 0.0, [tick(0, 0.8), tone(0, "E5", 0.05, 0.5)]),
    "message-new-instant": (0.36, 0.35, run(0, "E5 A5", 0.09, 0.38)),
    "message-sent-instant": (0.26, 0.2, run(0, "A5 E6", 0.05, 0.14)),
    "message-new-email": (0.36, 0.35, run(0, "A4 E5 A5", 0.09, 0.4)),
    "message-attention": (0.4, 0.3, run(0, "E5 E5 A5", 0.12, 0.25)),
    "message-highlight": (0.36, 0.3, run(0, "G5 C6", 0.08, 0.3)),
    "message-contact-in": (0.28, 0.25, run(0, "C5 G5", 0.07, 0.22)),
    "message-contact-out": (0.28, 0.25, run(0, "G5 C5", 0.07, 0.22)),
    "dialog-information": (0.36, 0.3, [tick(0), *run(0, "A5 E5", 0.1, 0.35)]),
    "dialog-question": (0.36, 0.3, [tick(0), *run(0, "E5 G5", 0.13, 0.35)]),
    "dialog-warning": (0.42, 0.25, run(0, "D5 D5", 0.15, 0.24)),
    "dialog-warning-auth": (0.4, 0.25, run(0, "D5 A5 D5", 0.1, 0.22)),
    "dialog-error": (0.42, 0.2, [tick(0, 0.7), tone(0, "D4", 0.2, 0.9, 2.5), tone(0.14, "A#3", 0.38, 1.0, 2.5)]),
    "dialog-error-serious": (0.46, 0.2, [tick(0, 0.7), *[tone(0.16 * i, "A#3", 0.13, 1.0, 3.0) for i in range(3)]]),
    "dialog-error-critical": (0.5, 0.25, [tick(0, 0.7), *[tone(0.16 * i, n, 0.15, 1.0, 3.0)
                                                         for i, n in enumerate(("A#3", "D4") * 3)]]),
    "completion-success": (0.38, 0.35, run(0, "C5 E5 A5", 0.08, 0.4)),
    "completion-partial": (0.34, 0.25, run(0, "C5 D5", 0.1, 0.3)),
    "completion-fail": (0.38, 0.25, run(0, "E4 D4 A3", 0.12, 0.32)),
    "completion-rotation": (0.24, 0.1, [tick(0), tone(0, "C6", 0.06, 0.6)]),
    "outcome-success": (0.38, 0.35, run(0, "E5 A5 C6", 0.08, 0.4)),
    "outcome-failure": (0.38, 0.25, run(0, "D4 A#3", 0.14, 0.35)),
    "complete-media-burn": (0.38, 0.35, run(0, "A4 C5 E5 A5", 0.08, 0.4)),
    "complete-media-error": (0.38, 0.25, run(0, "E4 D4 A#3", 0.12, 0.32)),
    "device-added": (0.38, 0.25, [tick(0, 0.6), *run(0.02, "A4 E5", 0.09, 0.26)]),
    "device-removed": (0.38, 0.25, [tick(0, 0.6), *run(0.02, "E5 A4", 0.09, 0.26)]),
    "power-plug": (0.38, 0.3, [sweep(0, "A3", "A4", 0.35, 0.8), tone(0.26, "E5", 0.35, 0.8)]),
    "power-unplug": (0.38, 0.3, [tone(0, "E5", 0.2, 0.8), sweep(0.1, "A4", "A3", 0.4, 0.8)]),
    "battery-low": (0.4, 0.25, run(0, "G4 E4", 0.18, 0.34)),
    "battery-caution": (0.44, 0.25, run(0, "G4 E4 C4", 0.18, 0.34)),
    "battery-full": (0.34, 0.35, run(0, "E5 G5 C6", 0.09, 0.4)),
    "trash-empty": (0.36, 0.2, [*[tick(0.022 * i, 0.9 - 0.06 * i, 0.016) for i in range(12)],
                                sweep(0, "A4", "A2", 0.34, 0.5)]),
    "media-insert-request": (0.36, 0.3, run(0, "A4 A5 A4", 0.12, 0.26)),
    "alarm-clock-elapsed": (0.5, 0.25, [tone(g + 0.11 * i, "A5", 0.09, 1.0) for g in (0, 0.7, 1.4) for i in range(4)]),
    "phone-incoming-call": (0.46, 0.3, [t for g in (0, 1.1, 2.2) for t in run(g, "A4 E5 A5 E5 A5", 0.11, 0.22)]),
    "theme-demo": (0.42, 0.45, [sweep(0, "A3", "A4", 0.6, 0.5), *run(0.1, "A4 C5 E5 A5 E6", 0.1, 0.5)]),
}


def render(events, echo):
    end = max(e[1] + (e[4] if e[0] == "tone" else e[2]) for e in events)
    size = int((end + 0.05 + (0.55 if echo else 0)) * RATE)
    out = [0.0] * size
    noise = random.Random(7)  # same bytes on every build
    for e in events:
        start = int(e[1] * RATE)
        if e[0] == "tick":
            count, previous = int(e[2] * RATE), 0.0
            for i in range(count):
                white = noise.uniform(-1, 1)
                out[start + i] += (white - previous) * 0.5 * e[3] * (1 - i / count) ** 3
                previous = white
            continue
        _, _, low, high, length, level, shimmer, attack = e
        count, phase = int(length * RATE), 0.0
        for i in range(count):
            t = i / RATE
            x = i / count
            phase += 2 * math.pi * low * (high / low) ** x / RATE
            body = min(1.0, t / attack) * (math.exp(-4.5 * x) if attack < 0.05 else (1 - x)) * min(1.0, (count - i) / 200)
            out[start + i] += level * body * math.sin(phase + shimmer * math.exp(-9 * x) * math.sin(2 * phase))
    if echo:
        for delay, gain in ((0.083, 0.5), (0.131, 0.32), (0.197, 0.2)):
            step = int(delay * RATE)
            for i in range(step, size):
                out[i] += out[i - step] * echo * gain
    tail = min(size, 1500)
    for i in range(tail):
        out[size - 1 - i] *= i / tail
    return out


def build(dest, write):
    """Write the theme to dest; returns the number of sounds."""
    write(dest / "index.theme", "[Sound Theme]\nName=Kathode\nComment=One machine, one voice\n"
          "Comment[fr]=Une seule machine, une seule voix\nInherits=ocean,freedesktop\nDirectories=stereo\n"
          "Example=theme-demo\n\n[stereo]\nOutputProfile=stereo\n")
    (dest / "stereo").mkdir(parents=True, exist_ok=True)
    for name, (level, echo, events) in SOUNDS.items():
        data = render(events, echo)
        scale = level * 32767 / max(map(abs, data))
        pcm = array.array("h", (int(v * scale) for v in data))
        if sys.byteorder == "big":
            pcm.byteswap()
        with wave.open(str(dest / "stereo" / f"{name}.wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes(pcm.tobytes())
    return len(SOUNDS)
