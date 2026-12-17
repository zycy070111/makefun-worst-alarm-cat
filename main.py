"""Draw a tiny alarm clock failing to wake a huge sleepy orange cat.

Pure standard library: pixels are painted into a bytearray and encoded
as a 1024x1024 PNG with zlib. No text appears anywhere in the picture.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill(self, color):
        self.px[:] = bytes(color) * (W * H)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def ring(self, cx, cy, rx, ry, width, color):
        for y in range(int(cy - ry - width), int(cy + ry + width) + 1):
            for x in range(int(cx - rx - width), int(cx + rx + width) + 1):
                d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
                if abs(d - 1) * min(rx, ry) <= width / 2:
                    self.set(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(a), int(b) + 1):
                    self.set(x, y, color)

    def arc(self, cx, cy, r, start, end, width, color):
        steps = max(8, int(abs(end - start) * r))
        for s in range(steps + 1):
            a = start + (end - start) * s / steps
            self.ellipse(cx + r * math.cos(a), cy + r * math.sin(a),
                         width / 2, width / 2, color)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        path.write_bytes(png)
        return len(png)


# Palette
NIGHT = (38, 44, 92)
NIGHT_LOW = (70, 62, 120)
FLOOR = (92, 64, 88)
RUG = (150, 72, 96)
RUG_EDGE = (196, 116, 128)
MOON = (250, 226, 150)
STAR = (255, 244, 190)
ORANGE = (244, 140, 48)
ORANGE_DARK = (205, 100, 28)
CREAM = (255, 226, 180)
PINK = (250, 160, 170)
INK = (52, 36, 48)
RED = (222, 64, 72)
RED_DARK = (170, 40, 56)
FACE = (255, 248, 230)
GOLD = (246, 190, 70)
TEAL = (64, 170, 170)
WHITE = (255, 255, 255)


def draw_background(c):
    for y in range(H):
        t = y / H
        color = tuple(int(NIGHT[i] + (NIGHT_LOW[i] - NIGHT[i]) * t)
                      for i in range(3))
        c.rect(0, y, W - 1, y, color)
    # Crescent moon, top right.
    c.ellipse(858, 150, 78, 78, MOON)
    c.ellipse(896, 128, 68, 68, (44, 48, 98))
    # Deterministic stars.
    for i in range(70):
        x = (i * 173 + 41) % 1000 + 12
        y = (i * 97 + 23) % 430 + 16
        r = 3 + (i % 3)
        c.ellipse(x, y, r, r, STAR)
        if i % 5 == 0:
            c.line(x - 11, y, x + 11, y, 3, STAR)
            c.line(x, y - 11, x, y + 11, 3, STAR)
    # Floor and rug.
    c.rect(0, 760, W - 1, H - 1, FLOOR)
    c.ellipse(560, 872, 470, 128, RUG_EDGE)
    c.ellipse(560, 872, 428, 108, RUG)
    c.ring(560, 872, 372, 88, 6, RUG_EDGE)


def draw_cat(c):
    # Tail curling out behind, striped.
    for s in range(61):
        t = s / 60
        x = 800 + 150 * math.sin(t * 2.4)
        y = 800 - 150 * t + 40 * math.sin(t * 5)
        c.ellipse(x, y, 34, 30, ORANGE)
    for s in range(8, 58, 10):
        t = s / 60
        x = 800 + 150 * math.sin(t * 2.4)
        y = 800 - 150 * t + 40 * math.sin(t * 5)
        c.ellipse(x, y, 30, 13, ORANGE_DARK)
    # Sprawled body and cream belly.
    c.ellipse(590, 720, 330, 168, ORANGE)
    c.ellipse(590, 748, 238, 118, CREAM)
    # Back stripes.
    for dx in (-210, -130, -50, 40, 130, 215):
        c.line(590 + dx, 566, 590 + dx - 14, 626, 17, ORANGE_DARK)
    # Hind paw kicked out, front paw draped over the rug.
    c.ellipse(858, 822, 96, 48, ORANGE)
    c.ellipse(906, 826, 52, 42, CREAM)
    for dx in (-24, 0, 24):
        c.line(906 + dx, 800, 906 + dx, 824, 6, PINK)
    c.ellipse(330, 836, 104, 44, ORANGE)
    c.ellipse(268, 842, 56, 40, CREAM)
    for dx in (-22, 0, 22):
        c.line(268 + dx, 818, 268 + dx, 840, 6, PINK)
    # Head resting sideways on the rug, cheek squished.
    c.polygon([(300, 560), (348, 438), (420, 540)], ORANGE)
    c.polygon([(322, 540), (350, 476), (392, 532)], PINK)
    c.polygon([(520, 520), (612, 428), (632, 556)], ORANGE)
    c.polygon([(548, 522), (600, 470), (606, 540)], PINK)
    c.ellipse(468, 640, 196, 158, ORANGE)
    c.ellipse(468, 706, 132, 92, CREAM)
    for dx in (-70, 0, 70):
        c.line(468 + dx, 492, 468 + dx, 548, 16, ORANGE_DARK)
    # Blissfully closed eyes, tiny nose, contented mouth.
    c.arc(392, 628, 42, 0.15 * math.pi, 0.85 * math.pi, 11, INK)
    c.arc(548, 628, 42, 0.15 * math.pi, 0.85 * math.pi, 11, INK)
    c.polygon([(450, 682), (486, 682), (468, 702)], PINK)
    c.arc(444, 700, 26, 0.1 * math.pi, 0.9 * math.pi, 8, INK)
    c.arc(492, 700, 26, 0.1 * math.pi, 0.9 * math.pi, 8, INK)
    c.ellipse(348, 690, 34, 20, PINK)
    c.ellipse(592, 690, 34, 20, PINK)
    # Whiskers drooping with sleep.
    for dy, bend in ((-14, -30), (4, -6), (22, 20)):
        c.line(352, 686 + dy, 238, 700 + dy + bend, 6, WHITE)
        c.line(584, 686 + dy, 698, 700 + dy + bend, 6, WHITE)


def draw_clock(c):
    cx, cy, r = 196, 620, 104
    # Motion arcs: it is ringing with everything it has.
    for rr in (136, 164):
        c.arc(cx, cy, rr, -2.9, -1.9, 9, GOLD)
        c.arc(cx, cy, rr, -1.25, -0.35, 9, GOLD)
    # Legs mid-jump and flailing arms.
    c.line(cx - 44, cy + 92, cx - 86, cy + 168, 20, INK)
    c.line(cx + 44, cy + 92, cx + 92, cy + 150, 20, INK)
    c.ellipse(cx - 92, cy + 176, 34, 16, RED_DARK)
    c.ellipse(cx + 98, cy + 158, 34, 16, RED_DARK)
    c.line(cx - 92, cy + 10, cx - 160, cy - 78, 18, INK)
    c.line(cx + 92, cy + 10, cx + 158, cy - 96, 18, INK)
    c.ellipse(cx - 164, cy - 84, 22, 22, FACE)
    c.ellipse(cx + 162, cy - 102, 22, 22, FACE)
    # Bells and hammer.
    c.line(cx - 58, cy - 78, cx - 96, cy - 128, 14, INK)
    c.line(cx + 58, cy - 78, cx + 96, cy - 128, 14, INK)
    c.ellipse(cx - 112, cy - 140, 52, 34, GOLD)
    c.ellipse(cx + 112, cy - 140, 52, 34, GOLD)
    c.line(cx, cy - 96, cx + 26, cy - 150, 12, INK)
    c.ellipse(cx + 30, cy - 154, 18, 18, RED)
    # Body and face.
    c.ellipse(cx, cy, r, r, RED)
    c.ellipse(cx, cy, r - 18, r - 18, FACE)
    for k in range(12):
        a = k * math.pi / 6
        c.ellipse(cx + 70 * math.cos(a), cy + 70 * math.sin(a), 6, 6, INK)
    # Clock hands pointing at a very early hour.
    c.line(cx, cy, cx - 34, cy - 52, 13, INK)
    c.line(cx, cy, cx + 56, cy - 18, 10, INK)
    # Desperate eyes and shouting mouth drawn over the dial.
    c.ellipse(cx - 34, cy + 22, 17, 21, WHITE)
    c.ellipse(cx + 34, cy + 22, 17, 21, WHITE)
    c.ellipse(cx - 28, cy + 18, 8, 10, INK)
    c.ellipse(cx + 40, cy + 18, 8, 10, INK)
    c.line(cx - 54, cy - 6, cx - 16, cy + 4, 9, INK)
    c.line(cx + 54, cy - 6, cx + 16, cy + 4, 9, INK)
    c.ellipse(cx, cy + 62, 24, 30, INK)
    c.ellipse(cx, cy + 76, 15, 14, PINK)
    # Sweat drops flying off.
    for dx, dy in ((-150, -30), (150, -46), (-128, 70), (136, 54)):
        c.polygon([(cx + dx, cy + dy - 26), (cx + dx - 15, cy + dy + 14),
                   (cx + dx + 15, cy + dy + 14)], TEAL)
        c.ellipse(cx + dx, cy + dy + 12, 15, 13, TEAL)


def draw_failed_props(c):
    """Everything the clock already tried, abandoned around the rug."""
    # Tipped-over coffee cup, puddle spreading, cat unmoved.
    c.ellipse(392, 936, 86, 20, (120, 76, 52))
    c.polygon([(300, 884), (372, 900), (356, 946), (292, 930)], TEAL)
    c.ring(356, 916, 26, 20, 9, TEAL)
    c.ellipse(306, 908, 12, 24, (120, 76, 52))
    # A feather that tickled nothing, drifting by the cat's nose.
    for s in range(25):
        t = s / 24
        x = 646 + 118 * t
        y = 512 - 64 * t
        c.ellipse(x, y, 24 * math.sin(math.pi * (0.12 + 0.76 * t)), 9, WHITE)
    c.line(636, 520, 772, 444, 5, (210, 200, 220))
    # Crashed cymbal, still wobbling, ignored.
    c.ellipse(896, 930, 84, 22, GOLD)
    c.ellipse(896, 922, 30, 14, (214, 156, 44))
    for dx in (-96, 96):
        c.arc(896 + dx, 918, 26, -1.2, 1.2, 6, GOLD)
    # Sound bursts aimed straight at one flicking ear.
    for rr in (40, 68, 96):
        c.arc(322, 540, rr, -0.5, 0.5, 8, GOLD)


def main():
    canvas = Canvas()
    draw_background(canvas)
    # Soft shadows ground the cat and the leaping clock.
    canvas.ellipse(590, 878, 330, 46, (138, 66, 88))
    canvas.ellipse(200, 848, 132, 28, (138, 66, 88))
    draw_cat(canvas)
    draw_clock(canvas)
    draw_failed_props(canvas)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    size = canvas.save_png(out_dir / "entry.png")
    assert size > 10_000
    print(f"entry.png: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
