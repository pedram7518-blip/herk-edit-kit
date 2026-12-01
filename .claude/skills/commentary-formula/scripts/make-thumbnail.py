#!/usr/bin/env python3
"""Commentary thumbnail: host face strip on the left, subject on the right, no text.

Example:
  python3 make-thumbnail.py --host host.jpg --host-box 2355,600,1560 --mirror-host \
      --subject subject.jpg --subject-box 48,190,1060 --strip 0.24 --out renders/thumbnail
"""
import argparse

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

W, H = 1920, 1080


def grade(im, saturation=1.18, contrast=1.10, brightness=1.03):
    im = ImageEnhance.Color(im).enhance(saturation)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Brightness(im).enhance(brightness)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def ints(s, n):
    vals = [int(float(v)) for v in s.split(",")]
    if len(vals) != n:
        raise SystemExit(f"expected {n} comma-separated numbers, got {s!r}")
    return vals


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", required=True, help="photo/frame of the commentary creator")
    ap.add_argument("--host-box", required=True, help="cx,y0,y1 face crop in host pixels")
    ap.add_argument("--mirror-host", action="store_true", help="flip so the side-eye points at the subject")
    ap.add_argument("--subject", required=True, help="frame of the person being reacted to")
    ap.add_argument("--subject-box", required=True, help="x,y,h crop in subject pixels")
    ap.add_argument("--strip", type=float, default=0.24, help="host strip width as a fraction (0.20-0.33)")
    ap.add_argument("--out", required=True, help="output path without extension")
    a = ap.parse_args()

    sw = int(W * a.strip)
    cx, y0, y1 = ints(a.host_box, 3)
    host = ImageOps.exif_transpose(Image.open(a.host)).convert("RGB")
    cw = int(sw * (y1 - y0) / H)
    strip = host.crop((cx - cw // 2, y0, cx + cw // 2, y1)).resize((sw, H), Image.LANCZOS)
    if a.mirror_host:
        strip = ImageOps.mirror(strip)

    sx, sy, sh = ints(a.subject_box, 3)
    subject = ImageOps.exif_transpose(Image.open(a.subject)).convert("RGB")
    rw = W - sw
    right = subject.crop((sx, sy, sx + int(sh * rw / H), sy + sh)).resize((rw, H), Image.LANCZOS)

    out = Image.new("RGB", (W, H))
    out.paste(grade(right), (sw, 0))
    out.paste(grade(strip), (0, 0))
    ImageDraw.Draw(out).rectangle((sw - 3, 0, sw + 3, H), fill=(12, 12, 12))
    out.save(f"{a.out}-1920.jpg", quality=95)
    out.resize((1280, 720), Image.LANCZOS).save(f"{a.out}.jpg", quality=92)
    print(f"wrote {a.out}.jpg and {a.out}-1920.jpg")


if __name__ == "__main__":
    main()
