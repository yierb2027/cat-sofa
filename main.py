#!/usr/bin/env python3
"""One image: an orange cat beside a shredded sofa.

The cat definitely didn't touch the sofa.

Pure Python standard library only. A small RGB pixel buffer is drawn
with hand-written primitives (rectangles, ellipses, polygons, thick
lines) and encoded as a 1200x900 PNG with zlib + struct CRC chunks.
No PIL, no numpy, no third-party packages.
"""

import math
import os
import random
import struct
import zlib
from pathlib import Path

W = 1200
H = 900


class Canvas:
    """A tiny RGB frame buffer with simple drawing primitives."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def set_px(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def blend_px(self, x, y, colour, alpha):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha) + colour[k] * alpha)

    def fill_rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        row = bytes(colour) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def fill_ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            if not 0 <= y < self.h:
                continue
            t = (y - cy) / ry if ry else 0
            if abs(t) > 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            self.fill_rect(cx - half, y, cx + half, y + 1, colour)

    def fill_circle(self, cx, cy, r, colour):
        self.fill_ellipse(cx, cy, r, r, colour)

    def fill_polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.fill_rect(nodes[i], y, nodes[i + 1], y + 1, colour)

    def thick_line(self, x0, y0, x1, y1, width, colour):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        r = max(1, width // 2)
        for s in range(steps + 1):
            t = s / steps
            self.fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)

    def rounded_rect(self, x0, y0, x1, y1, r, colour):
        self.fill_rect(x0 + r, y0, x1 - r, y1, colour)
        self.fill_rect(x0, y0 + r, x1, y1 - r, colour)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.fill_circle(cx, cy, r, colour)


def write_png(path, canvas):
    """Encode the RGB buffer as a PNG using only zlib and struct."""

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter type: none
        raw.extend(canvas.px[y * stride:(y + 1) * stride])
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    Path(path).write_bytes(png)


# Palette
WALL = (238, 226, 205)
WALL_DARK = (226, 210, 184)
FLOOR = (176, 132, 92)
FLOOR_DARK = (150, 108, 72)
SOFA = (96, 128, 150)
SOFA_DARK = (72, 100, 122)
SOFA_LIGHT = (122, 156, 180)
COTTON = (250, 248, 240)
COTTON_SHADE = (224, 220, 205)
ORANGE = (240, 140, 48)
ORANGE_DARK = (205, 105, 28)
ORANGE_LIGHT = (252, 180, 96)
CREAM = (255, 240, 214)
PINK = (244, 150, 150)
DARK = (52, 40, 34)


def draw_room(c):
    c.fill_rect(0, 0, W, 620, WALL)
    c.fill_rect(0, 620, W, H, FLOOR)
    for y in range(620, H, 56):
        c.fill_rect(0, y, W, y + 3, FLOOR_DARK)
    c.fill_rect(0, 606, W, 622, WALL_DARK)  # skirting board


def draw_details(c):
    """Rug, soft shadows and a crooked picture: the room tells the story."""
    # Woven rug under sofa and cat.
    c.fill_ellipse(590, 800, 520, 92, (196, 96, 84))
    c.fill_ellipse(590, 800, 478, 78, (214, 128, 104))
    c.fill_ellipse(590, 800, 420, 62, (226, 158, 128))
    # Contact shadows (blended ellipses) ground the furniture and cat.
    for cx, cy, rx, ry in ((445, 738, 360, 34), (945, 832, 165, 28)):
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            half = rx * math.sqrt(max(0.0, 1 - t * t))
            for x in range(int(cx - half), int(cx + half)):
                c.blend_px(x, y, (70, 48, 34), 0.28)
    # A picture frame knocked crooked on the wall above the sofa.
    frame = [(300, 108), (560, 82), (578, 252), (318, 278)]
    c.fill_polygon(frame, (128, 88, 58))
    inner = [(322, 126), (544, 104), (558, 234), (336, 256)]
    c.fill_polygon(inner, (205, 226, 232))
    c.fill_circle(492, 148, 26, (250, 205, 96))          # painted sun
    c.fill_polygon([(336, 256), (430, 176), (500, 238), (558, 234)],
                   (128, 172, 120))                       # painted hills
    # Wall clock, hands at five past chaos.
    c.fill_circle(880, 165, 66, (128, 88, 58))   # wooden rim
    c.fill_circle(880, 165, 60, (250, 248, 240))
    for ang in range(0, 360, 30):
        x = 880 + 50 * math.cos(math.radians(ang))
        y = 165 + 50 * math.sin(math.radians(ang))
        c.fill_circle(x, y, 4, DARK)
    c.thick_line(880, 165, 880, 122, 6, DARK)
    c.thick_line(880, 165, 914, 182, 6, DARK)
    c.fill_circle(880, 165, 7, (196, 96, 84))


def draw_sofa(c):
    # Back, arms and seat: a plain blue-grey sofa, left of centre.
    c.rounded_rect(120, 300, 760, 640, 46, SOFA_DARK)
    c.rounded_rect(150, 330, 730, 560, 40, SOFA)
    c.rounded_rect(105, 470, 245, 700, 42, SOFA)
    c.rounded_rect(640, 470, 780, 700, 42, SOFA)
    c.rounded_rect(235, 545, 655, 665, 34, SOFA_LIGHT)
    c.fill_rect(160, 690, 205, 735, DARK)
    c.fill_rect(680, 690, 725, 735, DARK)
    # Backrest seam, cushion buttons and piping lines.
    c.thick_line(445, 345, 445, 545, 6, SOFA_DARK)
    for cx in (300, 590):
        for cy in (410, 480):
            c.fill_circle(cx, cy, 9, SOFA_DARK)
            c.fill_circle(cx - 3, cy - 3, 3, SOFA_LIGHT)
    c.thick_line(250, 560, 640, 560, 5, SOFA)
    c.thick_line(250, 652, 640, 652, 5, SOFA)
    c.thick_line(140, 500, 215, 500, 5, SOFA_LIGHT)
    c.thick_line(675, 500, 750, 500, 5, SOFA_LIGHT)


def cotton_puff(c, cx, cy, r, rng):
    """One fluffy ball of stuffing: overlapping shaded circles."""
    for _ in range(9):
        ox = rng.uniform(-r * 0.55, r * 0.55)
        oy = rng.uniform(-r * 0.4, r * 0.4)
        rr = rng.uniform(r * 0.45, r * 0.75)
        c.fill_circle(cx + ox, cy + oy + 3, rr, COTTON_SHADE)
    for _ in range(9):
        ox = rng.uniform(-r * 0.55, r * 0.55)
        oy = rng.uniform(-r * 0.45, r * 0.3)
        rr = rng.uniform(r * 0.4, r * 0.7)
        c.fill_circle(cx + ox, cy + oy, rr, COTTON)
    c.fill_circle(cx - r * 0.2, cy - r * 0.25, r * 0.32, (255, 255, 252))


def draw_damage(c):
    """The evidence: a torn seat cushion, stuffing everywhere, claw marks."""
    rng = random.Random(11)
    # Jagged tear across the seat cushion.
    tear = [(330, 575), (405, 552), (455, 592), (530, 560), (590, 600),
            (545, 632), (470, 612), (415, 640), (355, 618), (318, 600)]
    c.fill_polygon(tear, (58, 74, 90))
    inner = [(355, 588), (420, 570), (465, 600), (530, 578), (565, 602),
             (520, 620), (455, 604), (410, 624), (368, 608)]
    c.fill_polygon(inner, COTTON_SHADE)
    # Stuffing bursting out of the tear and spilling over the seat edge.
    for cx, cy, r in ((390, 585, 52), (470, 575, 64), (545, 592, 48),
                      (440, 622, 46), (520, 630, 40), (365, 625, 34),
                      (475, 660, 36), (410, 672, 28)):
        cotton_puff(c, cx, cy, r, rng)
    # A second, smaller rip on the right armrest, facing the cat.
    c.fill_polygon([(655, 520), (715, 505), (745, 545), (700, 575),
                    (660, 560)], (58, 74, 90))
    cotton_puff(c, 700, 540, 38, rng)
    cotton_puff(c, 735, 565, 26, rng)
    # Claw scratches: pale triple lines on the backrest and armrest.
    for base_x, base_y, dx, dy in ((250, 380, 55, 95), (560, 365, 48, 88),
                                   (165, 520, 42, 78), (668, 600, 40, 62)):
        for k in range(3):
            c.thick_line(base_x + k * 17, base_y, base_x + dx + k * 17,
                         base_y + dy, 5, (196, 216, 228))
            c.thick_line(base_x + k * 17 + 3, base_y + 4,
                         base_x + dx + k * 17 + 3, base_y + dy + 4, 2,
                         SOFA_DARK)
    # Loose threads hanging from the tear.
    for x0, y0, x1, y1 in ((380, 620, 365, 685), (500, 625, 520, 695),
                           (700, 575, 690, 640)):
        c.thick_line(x0, y0, (x0 + x1) // 2 + 12, (y0 + y1) // 2, 3,
                     COTTON_SHADE)
        c.thick_line((x0 + x1) // 2 + 12, (y0 + y1) // 2, x1, y1, 3,
                     COTTON_SHADE)
    # Stuffing scattered all over the floor, trailing toward the cat.
    scattered = ((250, 790, 34), (355, 825, 42), (470, 780, 30),
                 (565, 835, 46), (660, 790, 32), (745, 840, 38),
                 (180, 855, 28), (430, 865, 30), (620, 870, 26),
                 (805, 775, 24), (315, 745, 22), (705, 725, 20))
    for cx, cy, r in scattered:
        cotton_puff(c, cx, cy, r, rng)
    for _ in range(46):  # stray wisps
        x = rng.uniform(140, 880)
        y = rng.uniform(715, 885)
        c.fill_ellipse(x, y, rng.uniform(6, 15), rng.uniform(3, 6), COTTON)


def draw_cat(c):
    """Sitting orange cat on the right, facing the viewer, looking innocent."""
    rng = random.Random(23)
    # Tail curling around the right side, tip resting by the front paw.
    tail = [(1055, 760), (1105, 700), (1118, 610), (1102, 535)]
    for i in range(len(tail) - 1):
        c.thick_line(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1],
                     52, ORANGE)
    for x, y in ((1112, 650), (1114, 585)):  # tail stripes
        c.thick_line(x - 24, y, x + 24, y - 8, 13, ORANGE_DARK)
    c.fill_circle(1055, 762, 27, ORANGE_LIGHT)  # pale tail tip
    # Body and cream belly.
    c.fill_ellipse(940, 660, 150, 165, ORANGE)
    c.fill_ellipse(940, 705, 86, 108, CREAM)
    for x, y, dx in ((822, 610, 44), (818, 665, 40), (1058, 610, -44),
                     (1062, 665, -40)):  # flank stripes
        c.thick_line(x, y, x + dx, y + 14, 12, ORANGE_DARK)
    # Ears with pink inners, then the round head over their bases.
    c.fill_polygon([(845, 385), (828, 252), (928, 328)], ORANGE)
    c.fill_polygon([(1035, 385), (1052, 252), (952, 328)], ORANGE)
    c.fill_polygon([(858, 360), (850, 292), (902, 332)], PINK)
    c.fill_polygon([(1022, 360), (1030, 292), (978, 332)], PINK)
    c.fill_circle(940, 432, 128, ORANGE)
    c.fill_ellipse(940, 500, 66, 46, CREAM)  # muzzle
    # Forehead tabby stripes.
    for x in (902, 940, 978):
        c.thick_line(x, 322, x + (x - 940) // 4, 366, 11, ORANGE_DARK)
    for x, y, dx in ((828, 455, 38), (1052, 455, -38)):  # cheek stripes
        c.thick_line(x, y, x + dx, y + 8, 9, ORANGE_DARK)
    # Huge round innocent eyes, glancing up and away from the sofa.
    for cx in (892, 988):
        c.fill_ellipse(cx, 432, 30, 36, (255, 255, 255))
        c.fill_ellipse(cx + 7, 424, 19, 25, DARK)
        c.fill_circle(cx + 13, 412, 7, (255, 255, 255))
        c.fill_circle(cx - 2, 438, 4, (255, 255, 255))
    # Raised worried brows sell the innocence.
    c.thick_line(862, 382, 918, 368, 8, ORANGE_DARK)
    c.thick_line(1018, 382, 962, 368, 8, ORANGE_DARK)
    # Pink nose and a small, very innocent mouth.
    c.fill_polygon([(926, 480), (954, 480), (940, 497)], (232, 110, 120))
    c.thick_line(940, 497, 940, 508, 4, DARK)
    c.thick_line(940, 508, 922, 518, 4, DARK)
    c.thick_line(940, 508, 958, 518, 4, DARK)
    c.fill_ellipse(852, 492, 26, 15, (250, 178, 140))   # blush
    c.fill_ellipse(1028, 492, 26, 15, (250, 178, 140))
    # Whiskers.
    for side in (-1, 1):
        for dy, lift in ((-14, -16), (0, 0), (14, 18)):
            c.thick_line(940 + side * 52, 492 + dy,
                         940 + side * 168, 492 + dy + lift, 3,
                         (255, 252, 244))
    # Front legs and paws, toes suggested with short lines.
    c.rounded_rect(852, 690, 918, 805, 30, ORANGE)
    c.rounded_rect(962, 690, 1028, 805, 30, ORANGE)
    c.fill_ellipse(882, 808, 58, 32, ORANGE_LIGHT)
    c.fill_ellipse(998, 808, 58, 32, ORANGE_LIGHT)
    for cx in (882, 998):
        for dx in (-20, 0, 20):
            c.thick_line(cx + dx, 792, cx + dx, 818, 4, ORANGE_DARK)
    # The giveaway: stuffing stuck to one ear and one paw.
    cotton_puff(c, 848, 300, 26, rng)
    cotton_puff(c, 1006, 792, 24, rng)


def main():
    random.seed(7)
    canvas = Canvas(W, H, WALL)
    draw_room(canvas)
    draw_details(canvas)
    draw_sofa(canvas)
    draw_damage(canvas)
    draw_cat(canvas)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    write_png(out_dir / "entry.png", canvas)


if __name__ == "__main__":
    main()
