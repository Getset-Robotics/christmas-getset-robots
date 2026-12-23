#!/usr/bin/env python3
"""Get Set Robotics Christmas advert: the Isaac Sim render (christmas_scene.py --cam ad) + the soundtrack
(make_music.py) + titles, a name tag for each robot (with its maker) and the end card.

    python make_ad.py                 # output/ad/christmas_ad.mp4 (+ christmas_ad_clean.mp4 without text)

Run with a Python that has the packages in requirements.txt. The shot times come from the
music's bars: 140 BPM, 19.5 bars (the same constants as christmas_scene.py).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
AD = ROOT / "output" / "ad"
BRAND = ROOT / "assets" / "brand"
VERSION = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SUF = {1: "", 2: "_v2", 3: "_v3"}[VERSION]
RAW = AD / f"christmas_ad{SUF}_raw.mp4"
MUSIC = AD / f"christmas_ad{SUF}_music.wav"
W, H, FPS = 1920, 1080, 30
BPM = 140.0
BAR = 4 * 60.0 / BPM
LENGTH = (30.5 if VERSION == 2 else 19.5) * BAR
GEIST, MONO = str(BRAND / "geist.ttf"), str(BRAND / "geist-mono.ttf")
TEXT, MUTED, ACCENT = (247, 244, 238), (214, 206, 194), (251, 105, 46)
TARGET_LUFS = -14.0


def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def spaced(d, xy, text, f, fill, spacing, shadow=True):
    x, y = xy
    for ch in text:
        if shadow:
            d.text((x + 2, y + 2), ch, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing


def text(d, xy, s, f, fill, shadow=True):
    if shadow:
        d.text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, 160))
    d.text(xy, s, font=f, fill=fill)


def gradient(im, box, direction, alpha):
    """Darken a band so text reads on any background: 'up' = dark at the bottom, 'left' = dark at the left."""
    x0, y0, x1, y1 = box
    g = Image.new("L", (x1 - x0, y1 - y0))
    px = g.load()
    for j in range(y1 - y0):
        for i in range(x1 - x0):
            if direction == "up":
                u = j / (y1 - y0 - 1)
            elif direction == "down":
                u = 1 - j / (y1 - y0 - 1)
            else:
                u = 1 - i / (x1 - x0 - 1)
            px[i, j] = int(alpha * 255 * u ** 1.6)
    dark = Image.new("RGBA", g.size, (8, 6, 4, 255))
    dark.putalpha(g)
    im.alpha_composite(dark, (x0, y0))


def logo(height):
    lg = Image.open(BRAND / "getset-logo-light.png").convert("RGBA")
    return lg.resize((round(lg.width * height / lg.height), height), Image.LANCZOS)


def title_card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if VERSION == 3:                                    # at the top: Cosmo Owl stands at the bottom left here
        gradient(im, (0, 0, W, 330), "down", 0.78)
        d = ImageDraw.Draw(im)
        spaced(d, (110, 48), "GET SET ROBOTICS PRESENTS", font(MONO, 30, 700), ACCENT, 4)
        text(d, (104, 92), "Three robots and a tree", font(GEIST, 92, 650), TEXT)
        return im
    gradient(im, (0, 640, W, H), "up", 0.72)
    d = ImageDraw.Draw(im)
    spaced(d, (110, 836), "GET SET ROBOTICS PRESENTS", font(MONO, 30, 700), ACCENT, 4)
    text(d, (104, 884), "A very robot Christmas", font(GEIST, 92, 650), TEXT)
    return im


def bug():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = logo(44)
    lg.putalpha(lg.getchannel("A").point(lambda a: int(a * 0.9)))
    gradient(im, (0, 0, 520, 150), "left", 0.35)
    im.alpha_composite(lg, (72, 52))
    return im


def name_tag(name, line, kicker=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gradient(im, (0, 780, W, H), "up", 0.62)
    d = ImageDraw.Draw(im)
    y = 900
    if kicker:
        spaced(d, (110, y - 50), kicker, font(MONO, 28, 700), ACCENT, 4)
    text(d, (106, y), name, font(GEIST, 64, 650), TEXT)
    text(d, (110, y + 82), line, font(GEIST, 30, 420), MUTED)
    return im


def end_card():
    """Across the top, so the room's own Get Set signs (left wall, fireplace, rug) stay visible below it."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gradient(im, (0, 0, W, 330), "down", 0.82)
    gradient(im, (0, 800, W, H), "up", 0.82)              # dark enough for the credits and the Solo Tech line
    d = ImageDraw.Draw(im)
    text(d, (100, 36), "Merry Christmas", font(GEIST, 108, 700), TEXT)
    hx = 112 + d.textlength("Merry Christmas", font=font(GEIST, 108, 700)) + 26
    text(d, (hx, 82), "and a happy New Year", font(GEIST, 50, 520), TEXT)
    hy = 168
    text(d, (108, hy), "from all of us at Get Set Robotics, and our robots.", font(GEIST, 32, 420), MUTED)
    spaced(d, (108 + d.textlength("from all of us at Get Set Robotics, and our robots.", font=font(GEIST, 32, 420)) + 34,
                hy - 3), "getsetrobotics.com", font(MONO, 38, 700), ACCENT, 2)
    small = font(GEIST, 19, 420)
    credits = ("Cosmo Owl: Get Set Robotics  ·  Reachy Mini: Pollen Robotics / Hugging Face  ·  MicroDuck: "
               "Pollen Robotics (CC BY-NC-SA 4.0)  ·  LeKiwi: SIGRobotics-UIUC  ·  reBot Arm B601: Seeed Studio")
    if VERSION == 2:
        credits = ("Cosmo Owl: Get Set Robotics  ·  Reachy Mini, MicroDuck (CC BY-NC-SA 4.0): Pollen Robotics  ·  "
                   "LeKiwi: SIGRobotics-UIUC  ·  reBot Arm: Seeed Studio  ·  XLeRobot: Vector-Wangel  ·  SO-101: "
                   "TheRobotStudio  ·  OMX: ROBOTIS  ·  LeLamp (GPL-3.0): Human Computer Lab")
    if VERSION == 3:
        credits = ("Cosmo Owl: Get Set Robotics  ·  Reachy Mini: Pollen Robotics / Hugging Face  ·  MicroDuck: "
                   "Pollen Robotics (CC BY-NC-SA 4.0)")
    lines, line = [], ""
    for part in credits.split("  ·  "):                       # wrap the credits at the separators
        trial = f"{line}  ·  {part}" if line else part
        if d.textlength(trial, font=small) > W - 220 and line:
            lines.append(line)
            line = part
        else:
            line = trial
    lines.append(line)
    y0 = 1020 - 28 * len(lines)
    for i, l in enumerate(lines):
        text(d, (110, y0 + 28 * i), l, small, MUTED)
    if VERSION != 3 and (BRAND / "solo-logo-white.png").exists():
        # our Physical AI partner, Solo Tech (logo from getsolo.tech)
        solo = Image.open(BRAND / "solo-logo-white.png")
        solo = solo.resize((round(solo.width * 44 / solo.height), 44), Image.LANCZOS)
        pf = font(GEIST, 26, 450)
        label = "With our Physical AI partner"
        url = "getsolo.tech"
        uf = font(MONO, 24, 600)
        xt, yb = 108, 222                                       # third line of the top band, under "from all of us"
        text(d, (xt, yb + 8), label, pf, MUTED)
        xl = xt + d.textlength(label, font=pf) + 20
        im.alpha_composite(solo, (round(xl), yb))
        spaced(d, (xl + solo.width + 24, yb + 11), url, uf, (61, 156, 196), 0)
    text(d, (110, 1020), "Rendered in NVIDIA Isaac Sim. " + ("NVIDIA is a trademark" if VERSION == 3 else "NVIDIA and Jetson are trademarks") + " of NVIDIA Corporation. Music: "
                         "Jingle Bells (J. L. Pierpont, 1857), arranged and synthesised for this film.", small, MUTED)
    return im


def bars(b):
    return b * BAR


# (image, start s, end s, fade in, fade out)
OVERLAYS_V1 = [
    ("title", title_card(), 0.35, bars(2) - 0.15, 0.5, 0.35),
    ("bug", bug(), bars(2) + 0.1, bars(14) + 1.0, 0.5, 0.6),
    ("tag_ducks", name_tag("MicroDuck", "Open-source walking robot by Pollen Robotics"), bars(2) + 0.35, bars(4) - 0.3, 0.35, 0.3),
    ("tag_kiwi", name_tag("LeKiwi", "Open-source mobile robot with an SO-101 arm, by SIGRobotics-UIUC"),
     bars(4) + 0.35, bars(6) - 0.3, 0.35, 0.3),
    ("tag_rebot", name_tag("reBot Arm B601", "Robot arm by Seeed Studio, riding the gift wagon"),
     bars(6) + 0.35, bars(8) - 0.3, 0.35, 0.3),
    ("tag_reachy", name_tag("Reachy Mini", "Expressive desktop robot by Pollen Robotics and Hugging Face"),
     bars(8) + 0.35, bars(10) - 0.3, 0.35, 0.3),
    ("tag_cosmo", name_tag("Cosmo Owl", "Our bimanual robot, with two 6-axis arms and jaw grippers",
                           kicker="MADE BY GET SET ROBOTICS"), bars(10) + 0.5, bars(14) - 0.35, 0.4, 0.35),
    ("end", end_card(), bars(16.6), LENGTH, 0.7, 0.0),      # once the finale camera has settled
]
STORE = "IN THE GET SET ROBOTICS STORE"
OVERLAYS_V2 = [
    ("title", title_card(), 0.35, bars(2) - 0.15, 0.5, 0.35),
    ("bug", bug(), bars(2) + 0.1, bars(25) + 1.0, 0.5, 0.6),
    ("tag_ducks", name_tag("MicroDuck", "Open-source walking robot by Pollen Robotics"), bars(2) + 0.35, bars(4) - 0.3, 0.35, 0.3),
    ("tag_kiwi", name_tag("LeKiwi", "Open-source mobile robot with an SO-101 arm, by SIGRobotics-UIUC", kicker=STORE),
     bars(4) + 0.35, bars(6) - 0.3, 0.35, 0.3),
    ("tag_rebot", name_tag("reBot Arm B601", "Robot arm by Seeed Studio, riding the gift wagon"),
     bars(6) + 0.35, bars(8) - 0.3, 0.35, 0.3),
    ("tag_reachy", name_tag("Reachy Mini", "Expressive desktop robot by Pollen Robotics and Hugging Face"),
     bars(8) + 0.35, bars(10) - 0.3, 0.35, 0.3),
    ("tag_xle", name_tag("XLeRobot", "Open-source dual-arm mobile robot by Vector-Wangel", kicker=STORE),
     bars(10) + 0.35, bars(12) - 0.3, 0.35, 0.3),
    ("tag_jetson", name_tag("NVIDIA Jetson", "Thor, AGX Orin and Orin Nano developer kits: AI computers for robots",
                            kicker=STORE), bars(12) + 0.35, bars(14) - 0.3, 0.35, 0.3),
    ("tag_so101", name_tag("SO-101 leader & follower", "Teleoperated arm pair by TheRobotStudio, with LeLamp by Human "
                           "Computer Lab watching", kicker=STORE), bars(14) + 0.4, bars(18) - 0.35, 0.4, 0.35),
    ("tag_omx", name_tag("ROBOTIS OMX", "OMX-F follower and OMX-L leader: factory-calibrated arms for LeRobot",
                         kicker="SOURCED TO ORDER BY GET SET ROBOTICS"), bars(18) + 0.4, bars(21) - 0.35, 0.4, 0.35),
    ("tag_cosmo", name_tag("Cosmo Owl", "Our bimanual robot, with two 6-axis arms and jaw grippers",
                           kicker="MADE BY GET SET ROBOTICS"), bars(21) + 0.5, bars(25) - 0.35, 0.4, 0.35),
    ("end", end_card(), bars(27.6), LENGTH, 0.7, 0.0)
]
OVERLAYS_V3 = [
    ("title", title_card(), 0.35, bars(2) - 0.15, 0.5, 0.35),
    ("bug", bug(), bars(2) + 0.1, bars(14) + 1.0, 0.5, 0.6),
    ("tag_ducks", name_tag("MicroDuck", "Open-source walking robot by Pollen Robotics"), bars(2) + 0.35, bars(4) - 0.2, 0.35, 0.3),
    ("tag_reachy", name_tag("Reachy Mini", "Expressive desktop robot by Pollen Robotics and Hugging Face"),
     bars(6) + 0.35, bars(8) - 0.2, 0.35, 0.3),
    ("tag_cosmo", name_tag("Cosmo Owl", "Our bimanual robot, with two 6-axis arms and jaw grippers",
                           kicker="MADE BY GET SET ROBOTICS"), bars(10) + 0.5, bars(14) - 0.35, 0.4, 0.35),
    ("end", end_card(), bars(16.6), LENGTH, 0.7, 0.0),
]
OVERLAYS = {1: OVERLAYS_V1, 2: OVERLAYS_V2, 3: OVERLAYS_V3}[VERSION]


def loudness_gain(wav):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    return TARGET_LUFS - i, i


def build(out, with_text):
    gain, measured = loudness_gain(MUSIC)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(RAW), "-i", str(MUSIC)]
    fc, last = [], "0:v"
    if with_text:
        for k, (name, im, a, b, fi, fo) in enumerate(OVERLAYS):
            png = AD / f"overlays{SUF}" / f"{name}.png"
            png.parent.mkdir(parents=True, exist_ok=True)
            im.save(png)
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{LENGTH:.3f}", "-i", str(png)]
            f = f"[{k + 2}:v]format=rgba,fade=t=in:st={a:.3f}:d={fi}:alpha=1"
            if fo:
                f += f",fade=t=out:st={b - fo:.3f}:d={fo}:alpha=1"
            fc.append(f + f"[o{k}]")
            fc.append(f"[{last}][o{k}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k}]")
            last = f"v{k}"
    fc.append(f"[{last}]fade=t=out:st={LENGTH - 0.45:.3f}:d=0.45,format=yuv420p[vout]")
    fc.append(f"[1:a]volume={gain:.2f}dB,alimiter=limit=0.89:level=false[aout]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{LENGTH:.3f}",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(f"[ad] {out.name}: music {measured:.1f} LUFS -> {TARGET_LUFS} (gain {gain:+.1f} dB)", flush=True)


if __name__ == "__main__":
    for p in (RAW, MUSIC):
        if not p.exists():
            sys.exit(f"missing {p}: render it first (see README)")
    build(AD / f"christmas_ad{SUF}.mp4", True)
    build(AD / f"christmas_ad{SUF}_clean.mp4", False)
    json.dump({"length_s": round(LENGTH, 3), "bpm": BPM, "overlays": [(n, round(a, 2), round(b, 2)) for n, _, a, b, _, _ in OVERLAYS]},
              open(AD / f"christmas_ad{SUF}_timing.json", "w"), indent=1)
