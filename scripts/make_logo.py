#!/usr/bin/env python3
"""A large, clean colour Get Set Robotics logo for the in-scene signs, from the website's 230x71 logo
(assets/brand/getset-logo-light.png): 8x bicubic, then the edges re-sharpened (alpha re-thresholded) and every
pixel snapped to the logo's flat colours (blue, orange, text). In the renders a sign is at most ~400 px wide, so
the small source has enough detail. Writes assets/brand/getset-logo-hd-light.png (white text) and -dark.png.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
K = 8
src = Image.open(ROOT / "assets" / "brand" / "getset-logo-light.png").convert("RGBA")
Wd, Hd = src.width * K, src.height * K
big = np.asarray(src.resize((Wd, Hd), Image.BICUBIC), float)
a = np.asarray(Image.fromarray(big[..., 3].clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(K * 0.35)), float) / 255
alpha = np.clip((a - 0.45) / 0.16 + 0.5, 0, 1)
alpha = alpha * alpha * (3 - 2 * alpha)
s = np.asarray(src, float)
r, g, b, ac = (np.asarray(Image.fromarray(s[..., i].astype(np.uint8)).resize((Wd, Hd), Image.BICUBIC), float) for i in range(4))
ac = ac / 255
cls = {"orange": (r - b > 70) & (r > 150), "blue": (b - r > 60) & (b > 150), "text": (r > 160) & (g > 160) & (b > 160)}
w = {k: np.asarray(Image.fromarray((m * ac * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(K * 0.6)), float)
     for k, m in cls.items()}
keys = list(w)
label = np.argmax(np.stack([w[k] for k in keys]), axis=0)
for name, text_rgb in (("light", (246, 246, 246)), ("dark", (14, 64, 128))):
    pal = {"orange": (246, 102, 38), "blue": (22, 136, 245), "text": text_rgb}
    rgb = np.zeros((Hd, Wd, 3))
    for i, k in enumerate(keys):
        rgb[label == i] = pal[k]
    p = ROOT / "assets" / "brand" / f"getset-logo-hd-{name}.png"
    Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA").save(p)
    print(p, (Wd, Hd))
