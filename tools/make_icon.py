"""Draw the Quiddre Flash icon from geometry, so the repo stays plain text.

Violet gradient field, white Q ring, and the lightning tail folded out of the
ring. Used as the fallback source when assets/*.b64 are absent.

    python tools/make_icon.py            # writes assets/app_256.png + app.ico
    python tools/make_icon.py --out tmp  # write to a different directory
"""

from __future__ import annotations

import argparse
import os

from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024

BG_FAR = (52, 32, 96)
BG_NEAR = (104, 64, 180)
INK = (245, 244, 250)
INK_SHADOW = (18, 10, 34)

CENTER_X = 0.500
CENTER_Y = 0.452
R_OUT = 0.224
R_IN = 0.148
TAIL_WIDTH = 0.068

TAIL_POINTS = [
    (0.657, 0.601),
    (0.778, 0.702),
    (0.714, 0.749),
    (0.874, 0.830),
]


def _lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _background(size: int) -> Image.Image:
    small = Image.new("RGB", (96, 96))
    pixels = small.load()
    for y in range(96):
        for x in range(96):
            t = (x + (95 - y)) / 190.0
            pixels[x, y] = _lerp(BG_FAR, BG_NEAR, t)
    field = small.resize((size, size), Image.BICUBIC)

    # Vignette: keep the middle true to the gradient, sink the corners.
    radial = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(radial)
    draw.ellipse(
        [-size * 0.22, -size * 0.30, size * 1.22, size * 1.18], fill=255
    )
    radial = radial.filter(ImageFilter.GaussianBlur(size * 0.10))
    dark = Image.new("RGB", (size, size), (16, 9, 30))
    return Image.composite(field, dark, radial)


def _mark_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)

    cx = CENTER_X * size
    cy = CENTER_Y * size
    r_out = R_OUT * size
    r_in = R_IN * size

    draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=255)
    draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=0)

    width = int(TAIL_WIDTH * size)
    points = [(px * size, py * size) for px, py in TAIL_POINTS]
    draw.line(points, fill=255, width=width, joint="curve")
    radius = width / 2
    for point in (points[0], points[-1]):
        draw.ellipse(
            [point[0] - radius, point[1] - radius, point[0] + radius, point[1] + radius],
            fill=255,
        )
    return mask


def build(size: int = SIZE) -> Image.Image:
    base = _background(size).convert("RGB")
    mask = _mark_mask(size)

    shadow = mask.filter(ImageFilter.GaussianBlur(size * 0.010)).point(
        lambda value: int(value * 0.24)
    )
    shadow_layer = Image.new("RGB", (size, size), INK_SHADOW)
    base.paste(shadow_layer, (0, int(size * 0.006)), shadow)

    ink_layer = Image.new("RGB", (size, size), INK)
    base.paste(ink_layer, (0, 0), mask)
    return base


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        default=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "assets"
        ),
    )
    args = parser.parse_args()

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    master = build(SIZE)
    png_path = os.path.join(out_dir, "app_256.png")
    ico_path = os.path.join(out_dir, "app.ico")

    master.resize((256, 256), Image.LANCZOS).save(png_path)
    master.resize((256, 256), Image.LANCZOS).save(
        ico_path,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    master.save(os.path.join(out_dir, "app_icon_1024.png"))
    print("wrote %s and %s" % (png_path, ico_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
