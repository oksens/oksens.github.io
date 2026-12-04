#!/usr/bin/env python3
"""Build the OKSENS brand assets.

Wordmark: OKSENS in DIN (Bahnschrift), all caps. The O is drawn as a true circle
(not the font's oval) so it doubles as an encoder stator ring. "OK" carries the
brand orange, "SENS" stays white.

Outputs (into assets/img/):
  logo.png / logo@2x.png      transparent wordmark for the site header
  favicon.ico                 ring + K badge, 16/32/48
  icon-180.png / icon-512.png badge on a dark rounded tile
  og.png                      1200x630 share card
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
PHOTOS = ROOT / "assets" / "img"

S = 4
DARK = (10, 12, 16)
ORANGE = (248, 152, 0)
WHITE = (233, 237, 243)
MUTED = (140, 151, 168)
FONT = r"C:\Windows\Fonts\bahnschrift.ttf"

TRACK = 13          # letter spacing at the reference size (112pt)
REF_SIZE = 112


def face(size: float) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT, int(size * S))
    f.set_variation_by_name("Bold")
    return f


def wordmark(width_px: int | None = None) -> Image.Image:
    """Transparent-background OKSENS wordmark, tightly cropped."""
    f = face(REF_SIZE)
    cap = -f.getbbox("K", anchor="ls")[1] / S
    kw = f.getlength("K") / S

    canvas_w, canvas_h = 1400, 300
    im = Image.new("RGBA", (canvas_w * S, canvas_h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = canvas_h / 2
    R = cap * 0.475                     # ring O, sized to the letter's cap height
    sw = cap * 0.205                    # stroke matches the DIN stems
    cx = 40 + R
    baseline = cy + cap / 2

    d.ellipse([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S],
              outline=ORANGE + (255,), width=int(sw * S))

    kx = cx + R + 6
    d.text((kx * S, baseline * S), "K", font=f, fill=ORANGE + (255,), anchor="ls")

    x = kx + kw + TRACK
    for ch in "SENS":
        d.text((x * S, baseline * S), ch, font=f, fill=WHITE + (255,), anchor="ls")
        x += f.getlength(ch) / S + TRACK

    im = im.crop(im.getbbox())
    if width_px:
        h = round(im.height * width_px / im.width)
        im = im.resize((width_px, h), Image.Resampling.LANCZOS)
    return im


def badge(size: int, k_ratio: float = 0.52) -> Image.Image:
    """Ring + K icon on a dark rounded tile."""
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size * S - 1, size * S - 1],
                        radius=round(size * S * 0.22), fill=DARK + (255,))

    R = size * 0.355
    sw = size * 0.088
    c = size / 2
    d.ellipse([(c - R) * S, (c - R) * S, (c + R) * S, (c + R) * S],
              outline=ORANGE + (255,), width=int(sw * S))

    f = ImageFont.truetype(FONT, int(size * k_ratio * S))
    f.set_variation_by_name("Bold")
    cap = -f.getbbox("K", anchor="ls")[1] / S
    kw = f.getlength("K") / S
    d.text(((c - kw / 2) * S, (c + cap / 2) * S), "K", font=f, fill=WHITE + (255,), anchor="ls")
    return im.resize((size, size), Image.Resampling.LANCZOS)


def radial_glow(size, center, radius, peak) -> Image.Image:
    w, h = size
    small = (max(2, w // 8), max(2, h // 8))
    cx, cy, r = center[0] / 8, center[1] / 8, radius / 8
    mask = Image.new("L", small, 0)
    px = mask.load()
    for y in range(small[1]):
        for x in range(small[0]):
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if dist < r:
                t = 1 - dist / r
                px[x, y] = int(peak * t * t)
    return mask.resize(size, Image.Resampling.BICUBIC)


def rounded_mask(size, radius):
    m = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] * 4 - 1, size[1] * 4 - 1), radius * 4, fill=255)
    return m.resize(size, Image.Resampling.LANCZOS)


def _font(path: str, size: int, bold_var: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold_var:
        f.set_variation_by_name("Bold")
    return f


def build_og(logo: Image.Image, hero: Image.Image) -> None:
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), DARK)
    canvas.paste(Image.new("RGB", (W, H), ORANGE), (0, 0), radial_glow((W, H), (930, 315), 520, 110))
    d = ImageDraw.Draw(canvas)

    lw = 300
    lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.Resampling.LANCZOS)
    canvas.paste(lg, (80, 66), lg)

    d.text((80, 244), "电感式编码器", font=_font(r"C:\Windows\Fonts\msyhbd.ttc", 76), fill=(255, 255, 255))
    d.text((80, 350), "INDUCTIVE ENCODER", font=_font(FONT, 32, True), fill=ORANGE)
    d.text((80, 462), "不惧冲击振动 · 无需轴承 · 7mm 超薄", font=_font(r"C:\Windows\Fonts\msyh.ttc", 28), fill=WHITE)
    d.text((80, 522), "源于军工 · 服务工业", font=_font(r"C:\Windows\Fonts\msyh.ttc", 26), fill=MUTED)

    pw = 470
    ph = round(hero.height * pw / hero.width)
    prod = hero.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    canvas.paste(prod, (700, (H - ph) // 2), rounded_mask((pw, ph), 24))
    canvas.save(OUT / "og.png", optimize=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)

    # header wordmark — 1x / 2x
    w1 = wordmark()
    target_h = 40
    w1 = w1.resize((round(w1.width * target_h / w1.height), target_h), Image.Resampling.LANCZOS)
    w1.save(OUT / "logo.png", optimize=True)
    w2 = wordmark()
    w2 = w2.resize((w1.width * 2, target_h * 2), Image.Resampling.LANCZOS)
    w2.save(OUT / "logo@2x.png", optimize=True)
    print(f"  logo.png   {w1.width}x{w1.height}   logo@2x.png {w2.width}x{w2.height}")

    # icons
    badge(180).save(OUT / "icon-180.png", optimize=True)
    badge(512).save(OUT / "icon-512.png", optimize=True)
    ico = badge(180)
    for p in (OUT / "favicon.ico", ROOT / "favicon.ico"):
        ico.save(p, sizes=[(16, 16), (32, 32), (48, 48)])
    print("  favicon.ico / icon-180 / icon-512")

    # share card
    hero = Image.open(PHOTOS / "hero-encoder.webp").convert("RGB")
    build_og(w1, hero)
    print("  og.png     1200x630")
    return 0


if __name__ == "__main__":
    sys.exit(main())
