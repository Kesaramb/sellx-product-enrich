#!/usr/bin/env python3
"""
Download candidate product images and report which ones are usable.

    python3 fetch_images.py <workdir> <source> [<source> ...] [--min-edge 700] [--referer URL]

Each <source> may be an image URL, a local image file, or a folder of images
(e.g. one a team member saved from the manufacturer's site or a press kit).
Saves originals to <workdir>/raw/NN-<name>.<ext> (numbered in the order given, so
put the hero shot first) and prints one row per image: dimensions, kilobytes,
aspect ratio and a background guess. Rows marked "drop" were not saved.

Rules applied (why): long edge < --min-edge px → too small for a 1600px listing
photo; aspect wider than 2.2:1 → a banner, not a product shot; near-uniform
(blank PDF page, placeholder) → nothing to sell; not decodable → skipped.
Everything else is kept for a human look.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import urllib.request
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Pillow is required: pip install pillow")

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".bmp", ".tif", ".tiff"}
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"


def background_guess(im: Image.Image) -> str:
    """Sample the four corners: white / transparent / other."""
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        alpha = im.convert("RGBA").split()[-1]
        w, h = alpha.size
        corners = [alpha.getpixel((0, 0)), alpha.getpixel((w - 1, 0)), alpha.getpixel((0, h - 1)), alpha.getpixel((w - 1, h - 1))]
        if max(corners) < 16:
            return "transparent"
    rgb = im.convert("RGB")
    w, h = rgb.size
    pts = [rgb.getpixel((2, 2)), rgb.getpixel((w - 3, 2)), rgb.getpixel((2, h - 3)), rgb.getpixel((w - 3, h - 3))]
    if all(min(p) > 240 for p in pts):
        return "white"
    if all(max(p) < 40 for p in pts):
        return "black"
    return "other"


def is_blank(im: Image.Image) -> bool:
    """Near-uniform images (blank PDF pages, placeholder tiles) carry no product."""
    from PIL import ImageStat

    small = im.convert("L").resize((64, 64))
    return ImageStat.Stat(small).stddev[0] < 6


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir")
    ap.add_argument("sources", nargs="+", help="image URLs, local files, or folders")
    ap.add_argument("--min-edge", type=int, default=700)
    ap.add_argument("--referer", default=None, help="some CDNs require the product page as Referer")
    args = ap.parse_args()

    raw = Path(args.workdir) / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    # Expand folders into their image files, keeping the given order.
    expanded: list[str] = []
    for src in args.sources:
        p = Path(src)
        if p.is_dir():
            expanded += [str(f) for f in sorted(p.iterdir()) if f.suffix.lower() in IMAGE_EXTS]
        else:
            expanded.append(src)

    print(f"{'#':<3}{'status':<8}{'size':<12}{'kb':>6}  {'ratio':<7}{'bg':<12}file")
    kept = 0
    for n, url in enumerate(expanded, start=1):
        local = Path(url)
        if local.is_file():
            data = local.read_bytes()
        else:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Referer": args.referer} if args.referer else {})})
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = resp.read()
            except Exception as exc:  # noqa: BLE001
                print(f"{n:<3}{'error':<8}{'':<12}{'':>6}  {'':<7}{'':<12}{url[:70]} ({exc})")
                continue
        try:
            im = Image.open(io.BytesIO(data))
            im.load()
        except Exception:  # noqa: BLE001
            print(f"{n:<3}{'drop':<8}{'not an image':<12}{len(data)//1024:>6}  {'':<7}{'':<12}{url[:70]}")
            continue

        w, h = im.size
        ratio = w / h if h else 0
        reason = None
        if max(w, h) < args.min_edge:
            reason = "small"
        elif ratio > 2.2 or ratio < 0.35:
            reason = "banner"
        elif is_blank(im):
            reason = "blank"

        base = re.sub(r"[^a-z0-9]+", "-", Path(url.split("?")[0]).stem.lower()).strip("-")[:40] or "image"
        ext = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp", "GIF": "gif", "AVIF": "avif"}.get(im.format or "", "img")
        name = f"{n:02d}-{base}.{ext}"
        status = "drop" if reason else "kept"
        if not reason:
            (raw / name).write_bytes(data)
            kept += 1
        print(f"{n:<3}{status:<8}{f'{w}x{h}':<12}{len(data)//1024:>6}  {ratio:<7.2f}{background_guess(im):<12}{name if not reason else reason + ' · ' + url[:60]}")

    print(f"\n{kept} kept in {raw}. Review them (Read the files) before branding; rename to control order.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
