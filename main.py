#!/usr/bin/env python3
"""Draw a small scene: a cat beside a sofa, claiming innocence."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
W, H = 1200, 900


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        try:
            return ImageFont.truetype(base + name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main():
    img = Image.new("RGB", (W, H), (247, 240, 226))
    d = ImageDraw.Draw(img)

    # Wall and floor
    d.rectangle([0, 640, W, H], fill=(214, 183, 148))
    d.line([0, 640, W, 640], fill=(190, 158, 120), width=4)
    # Framed picture of a fish, hanging very slightly crooked
    d.rounded_rectangle([96, 238, 292, 372], radius=8, fill=(255, 252, 244),
                        outline=(150, 112, 76), width=10)
    d.ellipse([140, 282, 238, 332], fill=(240, 168, 92))
    d.polygon([(232, 307), (268, 282), (268, 332)], fill=(222, 126, 110))
    d.ellipse([158, 298, 172, 312], fill=(60, 52, 46))
    # Rug under sofa and cat
    d.ellipse([110, 668, 1110, 842], fill=(196, 112, 104))
    d.ellipse([150, 684, 1070, 826], fill=(214, 142, 128))
    # A trail of tiny paw prints leading away from the sofa
    for px, py in ((858, 742), (902, 770), (946, 742)):
        d.ellipse([px - 11, py - 8, px + 11, py + 10], fill=(170, 100, 92))
        for dx in (-14, 0, 14):
            d.ellipse([px + dx - 5, py - 20, px + dx + 5, py - 10],
                      fill=(170, 100, 92))

    # Sofa body
    d.rounded_rectangle([180, 360, 820, 650], radius=45, fill=(92, 140, 170))
    d.rounded_rectangle([150, 470, 280, 680], radius=40, fill=(76, 122, 152))
    d.rounded_rectangle([720, 470, 850, 680], radius=40, fill=(76, 122, 152))
    d.rounded_rectangle([290, 500, 490, 630], radius=28, fill=(112, 160, 190))
    d.rounded_rectangle([510, 500, 710, 630], radius=28, fill=(112, 160, 190))
    for x in (230, 770):
        d.rectangle([x, 680, x + 24, 720], fill=(90, 64, 44))

    # Cat sitting beside the sofa (to the right, on the floor)
    cx, cy = 960, 620
    d.ellipse([cx - 85, cy - 20, cx + 85, cy + 130], fill=(238, 154, 74))  # body
    d.ellipse([cx - 70, cy - 150, cx + 70, cy - 10], fill=(245, 168, 92))  # head
    d.polygon([(cx - 62, cy - 128), (cx - 48, cy - 190), (cx - 14, cy - 140)], fill=(245, 168, 92))
    d.polygon([(cx + 62, cy - 128), (cx + 48, cy - 190), (cx + 14, cy - 140)], fill=(245, 168, 92))
    # Wide innocent eyes looking away from the sofa
    for ex in (cx - 28, cx + 28):
        d.ellipse([ex - 15, cy - 98, ex + 15, cy - 62], fill=(255, 255, 255))
        d.ellipse([ex + 2, cy - 88, ex + 14, cy - 70], fill=(40, 36, 34))
    d.polygon([(cx - 7, cy - 56), (cx + 7, cy - 56), (cx, cy - 46)], fill=(214, 110, 120))
    d.arc([cx - 22, cy - 52, cx, cy - 30], 0, 120, fill=(90, 60, 50), width=3)
    d.arc([cx, cy - 52, cx + 22, cy - 30], 60, 180, fill=(90, 60, 50), width=3)
    # Front paws held neatly together
    d.ellipse([cx - 48, cy + 108, cx - 4, cy + 138], fill=(250, 205, 160))
    d.ellipse([cx + 4, cy + 108, cx + 48, cy + 138], fill=(250, 205, 160))

    # Suspicious evidence on the sofa arm: claw marks and a tuft of stuffing
    for i in range(3):
        x = 196 + i * 22
        d.line([x, 520, x - 14, 600], fill=(58, 96, 122), width=6)
    d.ellipse([168, 492, 214, 528], fill=(250, 248, 240))
    d.ellipse([188, 478, 228, 512], fill=(255, 253, 246))
    # One cushion sits crooked, as if nobody at all had been there
    d.rounded_rectangle([560, 392, 700, 500], radius=24, fill=(232, 180, 96))
    d.rounded_rectangle([316, 404, 446, 502], radius=24, fill=(222, 126, 110))

    # Cat details: curled tail, whiskers, chest patch
    d.arc([cx + 40, cy + 30, cx + 175, cy + 150], 300, 140, fill=(238, 154, 74), width=26)
    d.ellipse([cx - 34, cy + 18, cx + 34, cy + 112], fill=(252, 222, 186))
    for side in (-1, 1):
        for dy in (-52, -42, -32):
            d.line([cx + side * 34, cy + dy, cx + side * 96, cy + dy - 8],
                   fill=(150, 120, 100), width=3)

    # Caption
    d.text((W // 2, 90), "I definitely did not", font=font(58, bold=True),
           fill=(60, 52, 46), anchor="mm")
    d.text((W // 2, 160), "touch the sofa.", font=font(58, bold=True),
           fill=(60, 52, 46), anchor="mm")
    d.text((W // 2, 848), "— a very innocent cat, probably",
           font=font(30), fill=(110, 84, 66), anchor="mm")

    img.save(OUT, format="PNG")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
