import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
output_dir.mkdir(parents=True, exist_ok=True)

W, H = 1200, 900
img = Image.new("RGB", (W, H), (245, 238, 225))
d = ImageDraw.Draw(img)


def font(size):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


# wall and floor
d.rectangle([0, 620, W, H], fill=(196, 158, 118))
d.line([0, 620, W, 620], fill=(150, 115, 80), width=4)

# sofa body
d.rounded_rectangle([300, 360, 1020, 700], radius=45, fill=(92, 128, 150))
d.rounded_rectangle([330, 300, 990, 520], radius=50, fill=(104, 142, 166))
d.rounded_rectangle([350, 500, 640, 660], radius=30, fill=(116, 154, 178))
d.rounded_rectangle([660, 500, 950, 660], radius=30, fill=(116, 154, 178))
# arms
d.rounded_rectangle([270, 430, 400, 710], radius=45, fill=(82, 116, 138))
d.rounded_rectangle([920, 430, 1050, 710], radius=45, fill=(82, 116, 138))
# legs
for x in (350, 940):
    d.rectangle([x, 700, x + 28, 760], fill=(90, 62, 40))

# scratches on right arm
for i in range(5):
    x = 955 + i * 16
    d.line([x, 470, x - 28, 590], fill=(235, 225, 200), width=5)
    d.line([x + 4, 475, x - 22, 585], fill=(60, 80, 95), width=2)

# rug under sofa and cat
d.ellipse([110, 720, 1100, 880], fill=(214, 180, 150), outline=(180, 140, 105), width=4)
d.ellipse([190, 745, 1020, 855], outline=(190, 150, 115), width=3)

# cotton stuffing scattered
random.seed(7)
for _ in range(28):
    x = random.randint(700, 1120)
    y = random.randint(700, 845)
    r = random.randint(10, 26)
    d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=(255, 252, 245), outline=(220, 210, 195))

# orange cat sitting left of sofa, looking innocent
# tail
d.arc([90, 620, 300, 790], start=200, end=350, fill=(232, 126, 34), width=34)
# body
d.ellipse([130, 540, 330, 790], fill=(244, 145, 48))
# head
d.ellipse([145, 360, 335, 550], fill=(248, 158, 58))
# ears
d.polygon([(165, 390), (180, 300), (235, 365)], fill=(244, 145, 48))
d.polygon([(250, 365), (310, 300), (320, 395)], fill=(244, 145, 48))
d.polygon([(182, 375), (190, 330), (218, 362)], fill=(250, 190, 170))
d.polygon([(272, 360), (300, 330), (305, 378)], fill=(250, 190, 170))
# stripes
for x in (185, 225, 265):
    d.line([x, 375, x - 8, 410], fill=(205, 102, 25), width=7)
# wide innocent eyes looking up sideways
for cx in (200, 280):
    d.ellipse([cx - 26, 430, cx + 26, 482], fill=(255, 255, 255))
    d.ellipse([cx + 2, 442, cx + 22, 470], fill=(35, 35, 35))
    d.ellipse([cx + 12, 445, cx + 19, 453], fill=(255, 255, 255))
# nose, mouth, whiskers
d.polygon([(232, 485), (252, 485), (242, 498)], fill=(220, 110, 120))
d.arc([218, 492, 242, 516], 0, 180, fill=(120, 70, 40), width=3)
d.arc([242, 492, 266, 516], 0, 180, fill=(120, 70, 40), width=3)
for dy in (-8, 4, 16):
    d.line([215, 490 + dy, 140, 482 + dy], fill=(120, 90, 70), width=2)
    d.line([270, 490 + dy, 345, 482 + dy], fill=(120, 90, 70), width=2)
# front paws neatly together
d.ellipse([180, 750, 245, 800], fill=(248, 158, 58), outline=(205, 102, 25), width=3)
d.ellipse([245, 750, 310, 800], fill=(248, 158, 58), outline=(205, 102, 25), width=3)

# torn fabric flaps peeling from the scratched arm
for pts in ([(940, 520), (985, 500), (965, 565)],
            [(990, 580), (1035, 565), (1010, 630)],
            [(945, 640), (990, 625), (970, 685)]):
    d.polygon(pts, fill=(70, 100, 122), outline=(235, 225, 200), width=3)

# white chest, pink cheeks, and one incriminating tuft on a paw
d.ellipse([205, 560, 285, 720], fill=(255, 240, 220))
d.ellipse([168, 485, 205, 512], fill=(250, 185, 165))
d.ellipse([282, 485, 319, 512], fill=(250, 185, 165))
for x, y, r in ((300, 752, 17), (322, 766, 13), (285, 770, 12)):
    d.ellipse([x - r, y - r // 2, x + r, y + r // 2],
              fill=(255, 252, 245), outline=(220, 210, 195))

# paw-print trail from the sofa arm toward the cat
def paw(x, y, s=1.0, color=(150, 110, 75)):
    d.ellipse([x - 13 * s, y - 8 * s, x + 13 * s, y + 12 * s], fill=color)
    for dx, dy in ((-16, -14), (-6, -20), (6, -20), (16, -14)):
        d.ellipse([x + dx * s - 6 * s, y + dy * s - 7 * s,
                   x + dx * s + 6 * s, y + dy * s + 7 * s], fill=color)


for i, (x, y) in enumerate([(900, 800), (790, 835), (670, 805),
                            (555, 840), (445, 810), (360, 845)]):
    paw(x, y, 0.9 if i % 2 else 1.1)

# faint halo: the picture of innocence
d.ellipse([175, 255, 315, 300], outline=(245, 200, 70), width=9)

# framed picture on the wall, slightly crooked
d.polygon([(760, 150), (980, 135), (990, 285), (770, 300)],
          fill=(255, 250, 238), outline=(120, 85, 55), width=8)
d.ellipse([825, 175, 925, 265], fill=(250, 205, 90))
d.polygon([(790, 285), (870, 215), (955, 280)], fill=(120, 165, 130))

# title
title = "I definitely did not touch the sofa."
f = font(44)
bbox = d.textbbox((0, 0), title, font=f)
d.text(((W - (bbox[2] - bbox[0])) / 2, 70), title, font=f, fill=(55, 45, 40))

out = output_dir / "entry.png"
img.save(out)
print(f"{out} {out.stat().st_size} bytes")
