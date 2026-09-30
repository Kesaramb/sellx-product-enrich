#!/usr/bin/env python3
"""
Stamp the Sell-X logo onto product photos and prepare them for upload.

    python3 brand_images.py <input_dir> <output_dir> --slug <product-slug>
        [--logo assets/sellx-logo.png] [--scale 0.14] [--max 1600] [--quality 86]

For every image in <input_dir> (sorted by filename, so name the hero shot first):
  * transparent/PNG backgrounds are flattened onto white (SellX cards are white),
  * the long edge is fitted to --max pixels (never enlarged),
  * the logo is placed bottom-right at --scale of the image width, with a soft
    white halo so it stays legible on dark or busy photos,
  * output is <slug>-<n>.jpg plus <slug>-<n>.b64 (base64 of the JPEG) for the
    sellx-cms `uploadMedia` tool.

Requires Pillow (pip install pillow).
"""
from __future__ import annotations

import argparse
import base64
import sys
from pathlib import Path

try:
    from PIL import Image, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("Pillow is required: pip install pillow")

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".bmp", ".tif", ".tiff"}


def flatten(im: Image.Image) -> Image.Image:
    """RGBA/P/LA → RGB on white."""
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        return bg.convert("RGB")
    return im.convert("RGB")


def fit(im: Image.Image, max_edge: int) -> Image.Image:
    w, h = im.size
    longest = max(w, h)
    if longest <= max_edge:
        return im
    ratio = max_edge / longest
    return im.resize((round(w * ratio), round(h * ratio)), Image.LANCZOS)


def stamp(im: Image.Image, logo: Image.Image, scale: float, opacity: float) -> Image.Image:
    """Logo bottom-right with a blurred white halo behind it."""
    w, h = im.size
    target_w = max(96, int(w * scale))
    ratio = target_w / logo.width
    logo = logo.resize((target_w, max(1, int(logo.height * ratio))), Image.LANCZOS)

    margin = int(w * 0.03)
    x = w - logo.width - margin
    y = h - logo.height - margin

    canvas = im.convert("RGBA")

    # Halo: the logo's alpha, dilated and blurred, painted white at low opacity.
    pad = int(logo.height * 0.45)
    halo = Image.new("L", (logo.width + pad * 2, logo.height + pad * 2), 0)
    halo.paste(logo.split()[-1], (pad, pad))
    halo = halo.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(pad * 0.6))
    halo = halo.point(lambda v: int(v * 0.85))
    halo_layer = Image.new("RGBA", halo.size, (255, 255, 255, 0))
    halo_layer.putalpha(halo)
    canvas.alpha_composite(halo_layer, (x - pad, y - pad))

    if opacity < 1:
        alpha = logo.split()[-1].point(lambda v: int(v * opacity))
        logo.putalpha(alpha)
    canvas.alpha_composite(logo, (x, y))
    return canvas.convert("RGB")


def main() -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_dir")
    ap.add_argument("output_dir")
    ap.add_argument("--slug", required=True, help="product slug used for output filenames")
    ap.add_argument("--logo", default=str(here.parent / "assets" / "sellx-logo.png"))
    ap.add_argument("--scale", type=float, default=0.14, help="logo width as a fraction of image width")
    ap.add_argument("--opacity", type=float, default=0.92)
    ap.add_argument("--max", type=int, default=1600, help="longest edge in pixels")
    ap.add_argument("--quality", type=int, default=86)
    args = ap.parse_args()

    src = Path(args.input_dir)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    logo = Image.open(args.logo).convert("RGBA")

    files = sorted(p for p in src.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    if not files:
        sys.exit(f"no images found in {src}")

    print(f"{'#':<3}{'source':<38}{'output':<28}{'size':<12}{'kb':>6}")
    for n, path in enumerate(files, start=1):
        try:
            im = Image.open(path)
            im.load()
        except Exception as exc:  # noqa: BLE001
            print(f"{n:<3}{path.name[:37]:<38}SKIPPED ({exc})")
            continue
        im = stamp(fit(flatten(im), args.max), logo, args.scale, args.opacity)
        name = f"{args.slug}-{n}.jpg"
        dest = out / name
        im.save(dest, "JPEG", quality=args.quality, optimize=True, progressive=True)
        (out / f"{args.slug}-{n}.b64").write_text(base64.b64encode(dest.read_bytes()).decode("ascii"))
        print(f"{n:<3}{path.name[:37]:<38}{name:<28}{im.width}x{im.height:<7}{dest.stat().st_size // 1024:>6}")

    print(f"\n{len(files)} image(s) → {out}  (upload each .b64 with uploadMedia; keep this order)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
