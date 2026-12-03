#!/usr/bin/env python3
"""Build optimized web assets for the OKSENS site.

Reads original images from <repo>/img and writes WebP/PNG into <repo>/assets/img.
Originals are never modified.

Run from anywhere:  python tools/build_images.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "img"
OUT = ROOT / "assets" / "img"

DARK = (14, 17, 22)
ORANGE = (248, 152, 0)
LIGHT = (233, 237, 243)

# name, source, max width, max height (None = unconstrained), quality, crop-alpha
JOBS = [
    ("hero-encoder", "emcoder1.png", 900, None, 84, False),
    ("product-oem", "OEM.png", 1400, None, 80, False),
    ("app-robot", "CollaborativeRobot.png", 760, None, 82, False),
    ("app-eopod", "eopod.png", 620, 900, 82, True),
    ("app-weapon", "ws.png", 1200, None, 82, True),
    ("app-arm", "3d_arm.png", None, 820, 82, True),
    ("tech-comparison", "Position-sensors-Technology-comparison.jpg", 1400, None, 85, False),
    ("app-mosaic", "image-20211013214820792.png", 1100, None, 84, False),
]


def fit(im: Image.Image, max_w: int | None, max_h: int | None) -> Image.Image:
    w, h = im.size
    scale = 1.0
    if max_w and w > max_w:
        scale = min(scale, max_w / w)
    if max_h and h > max_h:
        scale = min(scale, max_h / h)
    if scale >= 1.0:
        return im
    return im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.Resampling.LANCZOS)


def crop_alpha(im: Image.Image) -> Image.Image:
    """Trim fully transparent borders."""
    if im.mode != "RGBA":
        return im
    box = im.getchannel("A").getbbox()
    return im.crop(box) if box else im


def logo_transparent() -> Image.Image:
    """The logo ships on a solid black rectangle. Flood-fill the outer black to
    transparent so the mark sits cleanly on a dark page, while the black 'Sens'
    letters inside the orange box stay intact."""
    im = Image.open(SRC / "logo.png").convert("RGBA")
    w, h = im.size
    # Paint the outside black with a sentinel colour using flood fill from every
    # border, so interior black text is never touched.
    work = im.convert("RGB")
    sentinel = (255, 0, 255)
    for point in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
        ImageDraw.floodfill(work, point, sentinel, thresh=60)
    # Rebuild alpha: sentinel pixels become transparent.
    px = work.load()
    out = im.copy()
    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == sentinel:
                ap[x, y] = 0
    out.putalpha(alpha)
    return crop_alpha(out)


def rounded_mask(size: tuple[int, int], radius: int, scale: int = 4) -> Image.Image:
    mask = Image.new("L", (size[0] * scale, size[1] * scale), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size[0] * scale - 1, size[1] * scale - 1), radius * scale, fill=255
    )
    return mask.resize(size, Image.Resampling.LANCZOS)


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def radial_glow(size: tuple[int, int], center: tuple[int, int], radius: int, peak: int) -> Image.Image:
    """A soft radial falloff that reaches zero at `radius`, so the page never
    picks up a uniform colour cast the way a blurred ellipse does."""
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


def build_og(hero: Image.Image, logo: Image.Image) -> None:
    W, H = 1200, 630
    canvas = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(canvas)

    glow = radial_glow((W, H), (930, 315), 520, 110)
    canvas.paste(Image.new("RGB", (W, H), ORANGE), (0, 0), glow)

    # product photo, rounded, right side
    pw = 470
    ph = round(hero.height * pw / hero.width)
    prod = hero.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    mask = rounded_mask((pw, ph), 24)
    canvas.paste(prod, (700, (H - ph) // 2), mask)

    # logo
    lw = 250
    lh = round(logo.height * lw / logo.width)
    lg = logo.resize((lw, lh), Image.Resampling.LANCZOS)
    canvas.paste(lg, (80, 68), lg)

    # headline
    d.text((80, 250), "电感式编码器", font=load_font(76), fill=(255, 255, 255))
    d.text((80, 350), "INDUCTIVE ENCODER", font=load_font(30), fill=ORANGE)
    d.text((80, 466), "不惧冲击振动 · 无需轴承 · 7mm 超薄", font=load_font(30, bold=False), fill=LIGHT)
    d.text((80, 524), "源于军工 · 服务工业", font=load_font(28, bold=False), fill=(140, 151, 168))

    canvas.save(OUT / "og.png", optimize=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    total_before = 0
    total_after = 0

    for name, src, mw, mh, q, do_crop in JOBS:
        path = SRC / src
        if not path.exists():
            print(f"  MISSING {src}")
            continue
        im = Image.open(path)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA")
        if do_crop:
            im = crop_alpha(im)
        im = fit(im, mw, mh)
        dest = OUT / f"{name}.webp"
        im.save(dest, "WEBP", quality=q, method=6)
        b0, b1 = path.stat().st_size, dest.stat().st_size
        total_before += b0
        total_after += b1
        print(f"  {name:18s} {im.size[0]:4d}x{im.size[1]:<4d} {b0 // 1024:6d}KB -> {b1 // 1024:4d}KB")

    # logo (transparent) at 1x and 2x
    lg = logo_transparent()
    for suffix, width in (("", 260), ("@2x", 520)):
        scaled = lg if lg.width == width else lg.resize(
            (width, round(lg.height * width / lg.width)), Image.Resampling.LANCZOS
        )
        scaled.save(OUT / f"logo{suffix}.png", optimize=True)
    print(f"  logo               {lg.size[0]}x{lg.size[1]} -> logo.png / logo@2x.png")

    # favicon / touch icon: logo centred on a dark rounded square
    for size, fname in ((180, "icon-180.png"), (512, "icon-512.png")):
        tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        ImageDraw.Draw(tile).rounded_rectangle(
            (0, 0, size - 1, size - 1), round(size * 0.22), fill=DARK + (255,)
        )
        inner_w = round(size * 0.72)
        inner = lg.resize(
            (inner_w, round(lg.height * inner_w / lg.width)), Image.Resampling.LANCZOS
        )
        tile.paste(inner, ((size - inner.width) // 2, (size - inner.height) // 2), inner)
        tile.save(OUT / fname, optimize=True)
        if size == 180:
            ico = [OUT / "favicon.ico", ROOT / "favicon.ico"]
            for path in ico:
                tile.convert("RGBA").save(path, sizes=[(16, 16), (32, 32), (48, 48)])
    print("  icons              icon-180.png / icon-512.png / favicon.ico")

    # WhatsApp-style crisp QR: keep lossless
    qr = Image.open(SRC / "wechat.jpg").convert("RGB")
    qr.save(OUT / "wechat.png", optimize=True)
    print(f"  wechat             {qr.size[0]}x{qr.size[1]} -> wechat.png")

    hero = Image.open(OUT / "hero-encoder.webp").convert("RGB")
    build_og(hero, lg)
    print("  og                 og.png 1200x630")

    print(f"\n  processed source: {total_before // 1024} KB -> {total_after // 1024} KB")
    total = sum(p.stat().st_size for p in OUT.iterdir())
    print(f"  assets/img total: {total // 1024} KB across {len(list(OUT.iterdir()))} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
