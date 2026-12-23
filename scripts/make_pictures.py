#!/usr/bin/env python3
"""Make the picture textures for the painting and the mantel photo frames (assets/textures/).

merry_christmas.png : festive sign for the painting above the fireplace
photo_ducks.png / photo_kiwi.png / photo_wagon.png : "family photos" cropped from preview renders
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "textures"
OUT.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# ---- painting: night sky, snow, a tree and "Merry Christmas"
W, H = 1200, 1000
im = Image.new("RGB", (W, H))
d = ImageDraw.Draw(im)
for y in range(H):
    k = y / H
    d.line([(0, y), (W, y)], fill=(int(10 + 25 * k), int(25 + 45 * k), int(60 + 60 * k)))
rng = random.Random(4)
for _ in range(220):
    x, y, r = rng.randrange(W), rng.randrange(int(H * 0.75)), rng.choice([1, 1, 2, 2, 3])
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 240))
d.ellipse([-200, int(H * 0.78), W + 200, int(H * 1.4)], fill=(225, 232, 245))
# tree
cx, base = W // 2, int(H * 0.84)
for i, (w, h) in enumerate([(420, 210), (340, 190), (250, 170), (160, 150)]):
    top = base - 110 - i * 100
    d.polygon([(cx, top - h + 40), (cx - w // 2, top + 60), (cx + w // 2, top + 60)], fill=(20, 95 + 10 * i, 45))
d.rectangle([cx - 22, base - 70, cx + 22, base], fill=(90, 50, 20))
for _ in range(40):
    y = rng.randrange(base - 500, base - 60)
    span = (y - (base - 500)) / 440 * 190
    x = cx + rng.uniform(-span, span)
    c = rng.choice([(230, 40, 40), (250, 200, 60), (80, 150, 255), (255, 255, 255)])
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c)
star = [(cx, base - 605), (cx + 14, base - 570), (cx + 50, base - 567), (cx + 22, base - 545), (cx + 32, base - 510),
        (cx, base - 530), (cx - 32, base - 510), (cx - 22, base - 545), (cx - 50, base - 567), (cx - 14, base - 570)]
d.polygon(star, fill=(255, 210, 70))
glow = im.filter(ImageFilter.GaussianBlur(6))
im = Image.blend(im, glow, 0.25)
d = ImageDraw.Draw(im)
f = ImageFont.truetype(FONT, 120)
txt = "Merry Christmas"
tw = d.textlength(txt, font=f)
d.text(((W - tw) / 2 + 4, 44), txt, font=f, fill=(60, 10, 10))
d.text(((W - tw) / 2, 40), txt, font=f, fill=(250, 205, 80))
f2 = ImageFont.truetype(FONT, 52)
t2 = "from the robots"
d.text(((W - d.textlength(t2, font=f2)) / 2, 180), t2, font=f2, fill=(240, 240, 235))
im.save(OUT / "merry_christmas.png")

# ---- photos from preview renders (centre crops), if available
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "output" / "preview2"
for name in ("ducks", "kiwi", "wagon"):
    p = src / f"{name}.png"
    if not p.exists():
        continue
    ph = Image.open(p).convert("RGB")
    w, h = ph.size
    crop = ph.crop((int(w * 0.2), 0, int(w * 0.8), h)).resize((600, 720))
    framed = Image.new("RGB", (640, 760), (245, 243, 236))
    framed.paste(crop, (20, 20))
    framed.save(OUT / f"photo_{name}.png")
print("pictures in", OUT)
