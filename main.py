#!/usr/bin/env python3
"""Draw a cat who definitely did not touch the sofa."""

import os
import random

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1200, 900
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")


def font(size, bold=False):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in names:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), (243, 231, 211))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(7)

    # Wall, floor, and rug.
    d.rectangle([0, 0, WIDTH, 610], fill=(243, 231, 211))
    d.rectangle([0, 610, WIDTH, HEIGHT], fill=(176, 124, 84))
    for x in range(0, WIDTH, 150):
        d.line([x, 610, x - 90, HEIGHT], fill=(150, 102, 66), width=3)
    d.ellipse([90, 690, 1110, 875], fill=(196, 84, 72))
    d.ellipse([135, 715, 1065, 850], fill=(222, 126, 96))
    d.ellipse([190, 738, 1010, 828], fill=(238, 172, 120))

    # A crooked picture frame on the wall: more evidence.
    d.rectangle([120, 120, 330, 285], fill=(255, 250, 238), outline=(105, 72, 45), width=10)
    d.ellipse([185, 155, 265, 235], fill=(246, 190, 90))
    d.polygon([(135, 270), (220, 205), (315, 270)], fill=(122, 160, 120))

    # Sofa body.
    d.rounded_rectangle([150, 360, 800, 735], radius=55, fill=(74, 116, 140))
    d.rounded_rectangle([185, 300, 765, 540], radius=60, fill=(88, 134, 158))
    d.rounded_rectangle([205, 330, 455, 545], radius=42, fill=(101, 150, 172))
    d.rounded_rectangle([480, 330, 740, 545], radius=42, fill=(96, 143, 166))
    d.rounded_rectangle([180, 525, 470, 665], radius=38, fill=(112, 164, 184))
    d.rounded_rectangle([475, 525, 765, 665], radius=38, fill=(106, 157, 178))
    # Armrests.
    d.rounded_rectangle([120, 440, 255, 725], radius=55, fill=(63, 102, 126))
    d.rounded_rectangle([700, 440, 835, 725], radius=55, fill=(63, 102, 126))
    d.ellipse([135, 430, 250, 515], fill=(82, 128, 152))
    d.ellipse([705, 430, 825, 515], fill=(82, 128, 152))
    # Legs and cushion seams.
    d.rectangle([205, 725, 240, 785], fill=(90, 58, 38))
    d.rectangle([710, 725, 745, 785], fill=(90, 58, 38))
    d.line([472, 340, 472, 650], fill=(70, 112, 134), width=5)

    # The evidence: fresh scratch marks on the right armrest and cushion.
    for i in range(5):
        x = 728 + i * 18
        d.line([x, 500 + (i % 2) * 14, x - 26, 625], fill=(226, 238, 240), width=6)
        d.line([x + 4, 502 + (i % 2) * 14, x - 20, 622], fill=(48, 78, 98), width=2)
    for i in range(4):
        x = 560 + i * 34
        d.line([x, 565, x - 42, 645], fill=(232, 242, 243), width=5)
    # A torn patch with stuffing escaping.
    d.polygon([(618, 470), (690, 455), (705, 520), (640, 540), (610, 505)],
              fill=(52, 86, 108))
    for cx, cy, r in [(640, 490, 30), (672, 478, 24), (658, 515, 26),
                      (625, 518, 18), (690, 508, 17)]:
        d.ellipse([cx - r, cy - r * 0.72, cx + r, cy + r * 0.72],
                  fill=(255, 252, 245))
    # Cotton fluff scattered across the rug and floor.
    for _ in range(46):
        cx = rng.randint(180, 980)
        cy = rng.randint(700, 845)
        r = rng.randint(7, 22)
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6],
                  fill=(255, 253, 248, 235))
        d.arc([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6],
              start=200, end=340, fill=(214, 205, 190), width=2)
    # A few tell-tale paw prints leading away from the sofa.
    for px, py in [(850, 800), (895, 768), (940, 800), (985, 766)]:
        d.ellipse([px - 13, py - 10, px + 13, py + 12], fill=(120, 82, 56, 160))
        for dx in (-16, -6, 5, 15):
            d.ellipse([px + dx - 5, py - 24, px + dx + 5, py - 12],
                      fill=(120, 82, 56, 160))

    # The suspect, sitting beside the sofa, radiating innocence.
    # Tail curled neatly around, tip twitching.
    d.arc([905, 640, 1145, 830], start=300, end=165, fill=(232, 138, 60), width=34)
    for tx, ty in [(1095, 700), (1118, 745), (1105, 790)]:
        d.line([tx - 16, ty - 12, tx + 16, ty + 12], fill=(196, 102, 38), width=9)
    # Body and chest.
    d.ellipse([905, 545, 1095, 810], fill=(243, 158, 74))
    d.ellipse([950, 600, 1055, 795], fill=(255, 226, 188))
    for sx in (925, 955, 1045, 1072):
        d.arc([sx - 28, 580, sx + 28, 760], start=80, end=280,
              fill=(214, 116, 44), width=8)
    # Front legs and very clean, very innocent paws.
    d.rounded_rectangle([955, 665, 995, 805], radius=20, fill=(243, 158, 74))
    d.rounded_rectangle([1010, 665, 1050, 805], radius=20, fill=(243, 158, 74))
    d.ellipse([940, 785, 1005, 822], fill=(255, 238, 214))
    d.ellipse([1000, 785, 1065, 822], fill=(255, 238, 214))
    for px in (962, 982, 1022, 1042):
        d.line([px, 792, px, 812], fill=(206, 150, 105), width=3)
    # Head with ears.
    d.polygon([(930, 470), (945, 385), (1000, 440)], fill=(243, 158, 74))
    d.polygon([(1070, 470), (1055, 385), (1000, 440)], fill=(243, 158, 74))
    d.polygon([(945, 452), (953, 408), (985, 440)], fill=(250, 183, 170))
    d.polygon([(1055, 452), (1047, 408), (1015, 440)], fill=(250, 183, 170))
    d.ellipse([915, 425, 1085, 600], fill=(248, 170, 86))
    d.ellipse([950, 520, 1050, 598], fill=(255, 232, 200))
    for sx in (965, 1000, 1035):
        d.line([sx, 432, sx, 468], fill=(214, 116, 44), width=8)
    # Wide eyes looking pointedly away from the sofa.
    for ex in (962, 1038):
        d.ellipse([ex - 24, 488, ex + 24, 536], fill=(255, 255, 255))
        d.ellipse([ex + 2, 498, ex + 22, 528], fill=(58, 92, 58))
        d.ellipse([ex + 9, 503, ex + 16, 524], fill=(30, 30, 30))
        d.ellipse([ex + 11, 505, ex + 16, 511], fill=(255, 255, 255))
    d.line([938, 480, 985, 472], fill=(160, 92, 40), width=5)
    d.line([1062, 480, 1015, 472], fill=(160, 92, 40), width=5)
    # Nose, small mouth, whiskers -- plus one suspicious bit of fluff.
    d.polygon([(990, 540), (1010, 540), (1000, 553)], fill=(232, 120, 130))
    d.arc([978, 545, 1000, 568], start=10, end=150, fill=(150, 90, 60), width=4)
    d.arc([1000, 545, 1022, 568], start=30, end=170, fill=(150, 90, 60), width=4)
    for wy, tilt in [(532, -14), (548, 0), (564, 14)]:
        d.line([945, wy, 862, wy + tilt], fill=(255, 255, 255), width=4)
        d.line([1055, wy, 1138, wy + tilt], fill=(255, 255, 255), width=4)
    d.ellipse([1018, 556, 1052, 578], fill=(255, 253, 248))
    # A tiny halo, because of course.
    d.ellipse([945, 345, 1055, 385], outline=(250, 205, 70), width=10)

    # Title.
    title = "I definitely did not touch the sofa."
    f = font(46, bold=True)
    box = d.textbbox((0, 0), title, font=f)
    tw = box[2] - box[0]
    d.rounded_rectangle([(WIDTH - tw) / 2 - 28, 34, (WIDTH + tw) / 2 + 28, 112],
                        radius=24, fill=(255, 252, 244, 235))
    d.text(((WIDTH - tw) / 2, 48), title, font=f, fill=(52, 44, 40))

    img.save(OUT)
    print(f"{OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
