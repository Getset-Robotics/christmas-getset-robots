#!/usr/bin/env python3
"""Get Set Robotics branding for the room (assets/textures/):

brand_lightbox.png : the lit Christmas sign above the fireplace (replaces the painting's canvas), 1200x1000
brand_wall_sign.png: the big lit logo sign on the left wall above the couch, 2400x740
brand_rug.png      : the round rug in front of the tree (transparent outside the circle), 1600x1600
brand_decal.png    : the logo decal on the reBot wagon's sides, 1200x380

Uses assets/brand/getset-logo-hd-*.png (scripts/make_logo.py) and the Geist font.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "assets" / "brand"
OUT = ROOT / "assets" / "textures"
GEIST = str(B / "geist.ttf")
LIGHT = Image.open(B / "getset-logo-hd-light.png")
DARK = Image.open(B / "getset-logo-hd-dark.png")
NAVY_TOP, NAVY_BOT = (9, 18, 42), (16, 36, 78)
GOLD = (236, 196, 112)


def font(size, weight):
    f = ImageFont.truetype(GEIST, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def logo(im, width, cx, cy, dark=False):
    lg = DARK if dark else LIGHT
    lg = lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (round(cx - lg.width / 2), round(cy - lg.height / 2)))


def navy(W, H):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(NAVY_TOP, NAVY_BOT)) + (255,))
    return im


def snow(im, n, seed, area=1.0):
    rng = random.Random(seed)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rng.randrange(im.width), rng.randrange(int(im.height * area))
        r = rng.choice([1, 2, 2, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 245, rng.randrange(90, 220)))


def flake(d, cx, cy, r, fill, width=4):
    for k in range(6):
        a = k * math.pi / 3
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (x, y)], fill=fill, width=width)
        for s in (0.55, 0.8):
            bx, by = cx + s * r * math.cos(a), cy + s * r * math.sin(a)
            for da in (0.6, -0.6):
                d.line([(bx, by), (bx + 0.25 * r * math.cos(a + da), by + 0.25 * r * math.sin(a + da))], fill=fill,
                       width=width)


def centred(d, y, text, f, fill, W):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def border(d, W, H, inset, fill, width):
    d.rounded_rectangle([inset, inset, W - inset, H - inset], radius=inset * 1.5, outline=fill, width=width)


# ---- lightbox above the fireplace (canvas 0.60 x 0.50 m)
W, H = 1200, 1000
im = navy(W, H)
snow(im, 260, 4)
d = ImageDraw.Draw(im)
border(d, W, H, 34, GOLD + (255,), 6)
logo(im, 860, W / 2, 330)
centred(d, 560, "Merry Christmas", font(124, 700), (255, 255, 255, 255), W)
centred(d, 718, "& a happy New Year", font(58, 500), GOLD + (255,), W)
for x in (150, 1050):
    flake(d, x, 860, 46, (220, 232, 255, 230), 5)
centred(d, 836, "getsetrobotics.com", font(46, 500), (200, 214, 240, 255), W)
im.convert("RGB").save(OUT / "brand_lightbox.png")

# ---- big wall sign (1.5 x 0.46 m)
W, H = 2400, 740
im = navy(W, H)
snow(im, 220, 9)
d = ImageDraw.Draw(im)
border(d, W, H, 30, (255, 236, 200, 255), 8)
logo(im, 1500, 1010, H / 2)
for (x, y, r) in [(2010, 240, 70), (2190, 470, 52), (1950, 560, 38)]:
    flake(d, x, y, r, (220, 232, 255, 235), 7)
im.convert("RGB").save(OUT / "brand_wall_sign.png")

# ---- round rug (felt: cream centre, red and green rings, the logo)
S = 1600
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
c = S / 2
for r, col in [(c - 4, (150, 20, 24)), (c - 70, (246, 238, 222)), (c - 96, (22, 92, 52)), (c - 122, (246, 238, 222))]:
    d.ellipse([c - r, c - r, c + r, c + r], fill=col + (255,))
for k in range(28):                                      # little white dots on the red ring
    a = 2 * math.pi * k / 28
    x, y = c + (c - 37) * math.cos(a), c + (c - 37) * math.sin(a)
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(250, 246, 236, 255))
logo(im, 1080, c, c - 40, dark=True)
centred(d, c + 210, "MERRY CHRISTMAS", font(78, 650), (150, 20, 24, 255), S)
felt = Image.effect_noise((S, S), 18).convert("L").filter(ImageFilter.GaussianBlur(1.2))
rgb = Image.merge("RGB", [Image.blend(ch, felt, 0.06) for ch in im.convert("RGB").split()])
rgb.putalpha(im.getchannel("A"))
rgb.save(OUT / "brand_rug.png")

# ---- wagon decal
W, H = 1200, 380
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
logo(im, 1100, W / 2, H / 2)
im.save(OUT / "brand_decal.png")
print("[brand] textures written to", OUT)
