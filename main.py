#!/usr/bin/env python3
"""The cat who definitely didn't do it.

Pure Python standard library only. Draws a 1200x900 PNG with a
hand-written pixel buffer and PNG encoder (zlib + struct CRC).
An orange cat sits innocently beside a scratched sofa, cotton everywhere.
"""
import math
import os
import random
import struct
import zlib
from pathlib import Path

W, H = 1200, 900
random.seed(20261230)

# ---------- pixel buffer ----------
buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def blend(x, y, color, alpha):
    """Alpha 0..1 over existing pixel."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        a = max(0.0, min(1.0, alpha))
        buf[i] = int(buf[i] * (1 - a) + color[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + color[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + color[2] * a)


def fill_rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = color


def fill_ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not (0 <= y < H):
            continue
        dy = (y - cy) / ry if ry else 0
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, color)


def fill_circle(cx, cy, r, color):
    fill_ellipse(cx, cy, r, r, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    fill_rect(x0 + r, y0, x1 - r, y1, color)
    fill_rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(cx, cy, r, color)


def fill_polygon(points, color):
    """Scanline fill for a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, color)


def draw_line(x0, y0, x1, y1, color, width=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for i in range(steps + 1):
        x = int(x0 + (x1 - x0) * i / steps)
        y = int(y0 + (y1 - y0) * i / steps)
        fill_circle(x, y, r, color)


def shadow_ellipse(cx, cy, rx, ry, alpha=0.22):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry if ry else 0
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, (70, 45, 25), alpha)


def cotton_puff(cx, cy, r):
    """Fluffy cotton: overlapping circles with a soft grey underside."""
    fill_ellipse(cx, cy + r // 3, r, int(r * 0.55), (226, 220, 208))
    for dx, dy, rr in [(-0.55, 0.1, 0.62), (0.0, -0.28, 0.78),
                       (0.55, 0.08, 0.6), (-0.25, 0.28, 0.55),
                       (0.3, 0.3, 0.52)]:
        fill_circle(int(cx + dx * r), int(cy + dy * r), max(3, int(rr * r)), COTTON)
    fill_circle(int(cx - r * 0.2), int(cy - r * 0.35), max(2, r // 4),
                (255, 255, 255))


# ---------- PNG encoder ----------
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw.extend(buf[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(png)
    return len(png)


# ---------- palette ----------
WALL_TOP = (250, 238, 214)
WALL_BOT = (243, 214, 178)
FLOOR = (196, 144, 96)
FLOOR_DARK = (172, 122, 78)
SOFA = (92, 140, 150)
SOFA_DARK = (70, 112, 122)
SOFA_LIGHT = (118, 166, 174)
COTTON = (255, 252, 245)
CAT = (244, 150, 58)
CAT_LIGHT = (252, 196, 120)
CREAM = (255, 238, 210)
DARK = (52, 40, 34)
PINK = (244, 150, 150)


def draw():
    # wall gradient
    for y in range(0, 620):
        t = y / 620
        c = tuple(int(WALL_TOP[i] * (1 - t) + WALL_BOT[i] * t) for i in range(3))
        fill_rect(0, y, W, y + 1, c)
    # floor
    fill_rect(0, 620, W, H, FLOOR)
    for i, y in enumerate(range(650, H, 42)):
        fill_rect(0, y, W, y + 3, FLOOR_DARK)

    # wall picture (a fish, obviously) + skirting board
    fill_rect(0, 598, W, 622, (255, 246, 228))
    rounded_rect(430, 92, 700, 262, 10, (122, 84, 52))
    fill_rect(448, 110, 682, 244, (214, 238, 240))
    fill_ellipse(548, 178, 62, 30, (240, 140, 70))       # fish body
    fill_polygon([(606, 178), (656, 146), (656, 210)], (240, 140, 70))
    fill_circle(522, 168, 6, DARK)
    for bx, by in [(478, 140), (492, 122), (640, 128)]:
        fill_circle(bx, by, 7, (255, 255, 255))

    # rug under sofa and cat
    shadow_ellipse(560, 812, 520, 78, 0.16)
    fill_ellipse(560, 800, 520, 82, (178, 92, 84))
    fill_ellipse(560, 800, 468, 68, (198, 112, 100))
    fill_ellipse(560, 800, 410, 54, (214, 140, 122))
    for ang in range(0, 360, 18):
        x = int(560 + 438 * math.cos(math.radians(ang)))
        y = int(800 + 61 * math.sin(math.radians(ang)))
        fill_circle(x, y, 5, (250, 226, 190))

    # sofa: back, seat, arms, legs
    shadow_ellipse(490, 706, 400, 34, 0.25)
    rounded_rect(150, 300, 820, 560, 48, SOFA_DARK)      # back
    rounded_rect(175, 325, 795, 545, 40, SOFA)
    rounded_rect(130, 500, 850, 650, 36, SOFA)           # seat base
    rounded_rect(185, 485, 470, 575, 28, SOFA_LIGHT)     # left cushion
    rounded_rect(490, 485, 790, 575, 28, SOFA_LIGHT)     # right cushion
    rounded_rect(105, 420, 215, 660, 42, SOFA_DARK)      # left arm
    rounded_rect(765, 420, 875, 660, 42, SOFA_DARK)      # right arm
    fill_rect(180, 650, 215, 700, (90, 62, 40))
    fill_rect(770, 650, 805, 700, (90, 62, 40))

    # cushion seams / buttons
    draw_line(480, 492, 480, 570, SOFA_DARK, 4)
    for bx in (300, 620):
        fill_circle(bx, 405, 9, SOFA_DARK)
        fill_circle(bx - 2, 402, 3, SOFA_LIGHT)

    # THE damage: big jagged tear on the right cushion, cotton bursting out
    fill_polygon([(552, 512), (612, 494), (668, 508), (728, 498), (742, 532),
                  (690, 556), (622, 548), (566, 560), (540, 534)], (52, 80, 88))
    for px, py, pr in [(592, 518, 30), (648, 508, 38), (704, 522, 28),
                       (624, 542, 30), (678, 544, 26), (648, 486, 22)]:
        cotton_puff(px, py, pr)
    # torn fabric flap hanging over the seat edge
    fill_polygon([(600, 556), (690, 550), (672, 622), (632, 596), (606, 628)],
                 SOFA_DARK)
    fill_polygon([(612, 560), (678, 555), (666, 606), (634, 584), (618, 610)],
                 SOFA)
    # claw scratches: pale parallel gouges on left arm and backrest
    for i in range(4):
        draw_line(128 + i * 18, 452, 118 + i * 18, 560, (214, 228, 228), 5)
        draw_line(128 + i * 18, 452, 118 + i * 18, 560, (240, 246, 246), 2)
    for i in range(3):
        draw_line(262 + i * 22, 352, 238 + i * 22, 452, (200, 220, 220), 5)
    # small rip on the left cushion too
    fill_polygon([(252, 522), (322, 510), (352, 532), (300, 550), (258, 542)],
                 (58, 88, 96))
    cotton_puff(300, 526, 24)
    cotton_puff(332, 538, 17)
    # loose threads
    for tx, ty in [(566, 556), (726, 540), (352, 540)]:
        draw_line(tx, ty, tx + 14, ty + 26, (240, 246, 246), 2)
        draw_line(tx + 14, ty + 26, tx + 4, ty + 44, (240, 246, 246), 2)

    # cat sitting to the right of the sofa, facing viewer, VERY innocent
    cx = 985
    shadow_ellipse(cx, 828, 132, 26, 0.25)
    # tail curling around the front, striped tip
    for i in range(46):
        t = i / 45
        ang = math.radians(160 - 190 * t)
        tx = int(cx + 118 * math.cos(ang))
        ty = int(792 + 34 * math.sin(ang) + 18 * t)
        fill_circle(tx, ty, 17, CAT if (i // 6) % 2 == 0 else (214, 112, 38))
    fill_ellipse(cx, 700, 105, 122, CAT)                 # body
    fill_ellipse(cx, 728, 58, 84, CREAM)                 # belly
    # haunches + front legs + paws (one paw still dusted with cotton!)
    fill_ellipse(cx - 84, 768, 42, 52, CAT)
    fill_ellipse(cx + 84, 768, 42, 52, CAT)
    rounded_rect(cx - 52, 700, cx - 14, 812, 17, CAT)
    rounded_rect(cx + 14, 700, cx + 52, 812, 17, CAT)
    fill_ellipse(cx - 34, 818, 30, 17, CAT_LIGHT)
    fill_ellipse(cx + 34, 818, 30, 17, CAT_LIGHT)
    for px in (cx - 44, cx - 34, cx - 24, cx + 24, cx + 34, cx + 44):
        draw_line(px, 810, px, 826, (190, 96, 34), 3)
    cotton_puff(cx + 62, 806, 15)                        # evidence on the paw
    # ears with pink inners, slightly flattened (guilty? no. innocent.)
    fill_polygon([(cx - 88, 512), (cx - 76, 428), (cx - 18, 478)], CAT)
    fill_polygon([(cx + 88, 512), (cx + 76, 428), (cx + 18, 478)], CAT)
    fill_polygon([(cx - 74, 500), (cx - 68, 452), (cx - 36, 482)], PINK)
    fill_polygon([(cx + 74, 500), (cx + 68, 452), (cx + 36, 482)], PINK)
    fill_circle(cx, 548, 94, CAT)                        # head
    fill_ellipse(cx, 584, 52, 38, CREAM)                 # muzzle
    # forehead + cheek stripes
    for sx in (-30, 0, 30):
        draw_line(cx + sx, 464, cx + sx, 494, (214, 112, 38), 8)
    for sx, sy in [(-86, 548), (-82, 578), (86, 548), (82, 578)]:
        draw_line(cx + sx, sy, cx + sx - (18 if sx < 0 else -18), sy + 6,
                  (214, 112, 38), 7)
    # huge eyes gazing up and away from the sofa: who, me?
    for ex in (cx - 38, cx + 38):
        fill_ellipse(ex, 540, 20, 26, (255, 255, 255))
        fill_ellipse(ex + 6, 530, 12, 16, (96, 150, 70))  # green iris, up-right
        fill_ellipse(ex + 7, 530, 6, 11, DARK)
        fill_circle(ex + 3, 522, 4, (255, 255, 255))
        fill_circle(ex + 11, 538, 2, (255, 255, 255))
    # raised brows, tiny nose, small 'o' mouth, blush
    draw_line(cx - 58, 500, cx - 24, 492, (170, 84, 28), 5)
    draw_line(cx + 24, 492, cx + 58, 500, (170, 84, 28), 5)
    fill_polygon([(cx - 10, 568), (cx + 10, 568), (cx, 580)], (232, 110, 120))
    fill_ellipse(cx, 598, 11, 9, DARK)
    fill_ellipse(cx, 600, 7, 6, (168, 80, 84))
    for bx in (cx - 66, cx + 66):
        for y in range(578, 600):
            for x in range(bx - 18, bx + 19):
                if ((x - bx) / 18) ** 2 + ((y - 589) / 11) ** 2 <= 1:
                    blend(x, y, (248, 160, 140), 0.45)
    # whiskers
    for wy, tilt in [(574, -10), (588, 0), (602, 12)]:
        draw_line(cx - 44, wy, cx - 118, wy + tilt, (255, 250, 240), 3)
        draw_line(cx + 44, wy, cx + 118, wy + tilt, (255, 250, 240), 3)
    # one cotton tuft stuck on top of the head. Definitely not evidence.
    cotton_puff(cx + 30, 452, 17)

    # cotton EVERYWHERE: trail from sofa tear across rug to the cat
    trail = [(640, 668, 30), (560, 700, 24), (700, 716, 34), (470, 736, 20),
             (790, 752, 26), (380, 706, 18), (860, 724, 20), (300, 762, 26),
             (620, 792, 22), (210, 716, 20), (520, 828, 28), (740, 828, 20),
             (160, 800, 24), (900, 800, 16), (420, 806, 17), (660, 640, 18)]
    for px, py, pr in trail:
        cotton_puff(px, py, pr)
    for _ in range(22):                                  # small stray bits
        x = random.randint(120, 940)
        y = random.randint(650, 862)
        cotton_puff(x, y, random.randint(6, 13))
    # a few tufts still floating in the air
    for px, py, pr in [(520, 430, 13), (760, 392, 11), (880, 470, 12),
                       (360, 452, 10)]:
        cotton_puff(px, py, pr)


def main():
    draw()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out = out_dir / "entry.png"
    size = write_png(out)
    print(f"wrote {out} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
