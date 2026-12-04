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

    # WhatsApp-style crisp QR: keep lossless
    qr = Image.open(SRC / "wechat.jpg").convert("RGB")
    qr.save(OUT / "wechat.png", optimize=True)
    print(f"  wechat             {qr.size[0]}x{qr.size[1]} -> wechat.png")

    print(f"\n  processed source: {total_before // 1024} KB -> {total_after // 1024} KB")
    total = sum(p.stat().st_size for p in OUT.iterdir())
    print(f"  assets/img total: {total // 1024} KB across {len(list(OUT.iterdir()))} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
