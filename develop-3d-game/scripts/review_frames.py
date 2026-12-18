#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=10.1"]
# ///
"""Compare aligned renders or check a known range of numbered, display-referred frames."""
import argparse
import math
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat, ImageOps


def label_font(custom):
    if custom:
        return ImageFont.truetype(custom, 18)
    for path in ("/System/Library/Fonts/Hiragino Sans GB.ttc",
                 "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                 "C:/Windows/Fonts/msyh.ttc", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, 18)
        except OSError:
            pass
    return ImageFont.load_default(size=18)


def compare(args):
    if len(args.frames) < 2:
        raise ValueError("provide at least two LABEL=FILE entries")
    font = label_font(args.font)
    size = None
    labels = set()
    for index, item in enumerate(args.frames):
        label, sep, src = item.partition("=")
        if not sep or not src or not label or label in labels:
            raise ValueError("use unique, nonempty LABEL=FILE entries")
        labels.add(label)
        with Image.open(src) as raw:
            frame = ImageOps.exif_transpose(raw).convert("RGB")
        if size and frame.size != size:
            raise ValueError(f"{src} is {frame.size}, expected {size}. Align cameras before comparison.")
        size = frame.size
        if args.crop:
            x, y, w, h = args.crop
            if min(x, y) < 0 or min(w, h) <= 0 or x+w > size[0] or y+h > size[1]:
                raise ValueError("crop outside frame")
            frame = frame.crop((x, y, x+w, y+h))
        if index == 0:
            base = frame
            w, h = frame.size
            cols = min(len(args.frames), args.cols)
            rows = math.ceil(len(args.frames) / cols)
            sheet = Image.new("RGB", (cols*(w+8)+8, rows*(h+40)+8), "#121619")
            draw = ImageDraw.Draw(sheet)
        if draw.textlength(label, font=font) > w:
            raise ValueError(f"label {label!r} wider than tile. Shorten it or enlarge crop.")
        x, y = 8+(index % cols)*(w+8), 8+(index // cols)*(h+40)
        draw.text((x, y+2), label, font=font, fill="#e3ebf1")
        sheet.paste(frame, (x, y+32))
        diff = ImageChops.difference(base, frame)
        peak = diff.convert("HSV").getchannel("V")
        changed = w*h - peak.histogram()[0]
        print(f"{label}  RGB-MAE[0..255]={sum(ImageStat.Stat(diff).mean)/3:.8f}"
              f"  pixels={changed}/{w*h}  max={peak.getextrema()[1]}  bbox={diff.getbbox()}")
    with args.output.open("xb") as out:
        sheet.save(out, format="PNG")
    print(args.output)
    return 0


def sequence(args):
    expected = tuple(args.size) if args.size else None
    failed = checked = warnings = 0
    prev = None
    for i in range(args.start, args.start + args.count):
        path = args.folder / f"{args.prefix}{i:0{args.digits}d}{args.suffix}"
        try:
            with Image.open(path) as im:
                im.verify()
            with Image.open(path) as im:
                im.load()
                expected = expected or im.size
                if im.size != expected:
                    raise ValueError(f"size {im.size}, expected {expected}")
                bright = ImageStat.Stat(im.convert("L")).mean[0] / 255
        except (OSError, ValueError, SyntaxError) as exc:
            print(f"ERROR {path}: {exc}", file=sys.stderr)
            failed += 1
            prev = None
            continue
        checked += 1
        if prev is not None and abs(bright-prev) > args.jump:
            print(f"REVIEW {i-1}->{i}: mean luma {prev:.3f}->{bright:.3f}")
            warnings += 1
        prev = bright
    print(f"checked={checked} failed={failed} jumps={warnings} size={expected}")
    return int(bool(failed))


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("expected positive integer")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(required=True)
    ab = modes.add_parser("compare", help="make a 1:1 PNG contact sheet")
    ab.add_argument("frames", nargs="+", metavar="LABEL=FILE")
    ab.add_argument("--output", "-o", required=True, type=Path)
    ab.add_argument("--crop", nargs=4, metavar=("X", "Y", "W", "H"), type=int)
    ab.add_argument("--font")
    ab.add_argument("--cols", type=positive, default=2)
    ab.set_defaults(run=compare)
    seq = modes.add_parser("sequence", help="decode frames in [start, start + count)")
    seq.add_argument("folder", type=Path)
    seq.add_argument("--start", type=int, required=True)
    seq.add_argument("--count", type=positive, required=True)
    seq.add_argument("--digits", type=positive, default=6)
    seq.add_argument("--prefix", default="")
    seq.add_argument("--suffix", default=".png")
    seq.add_argument("--size", type=positive, nargs=2, metavar=("W", "H"))
    seq.add_argument("--jump", type=float, default=0.12, help="absolute adjacent luma delta in [0,1]")
    seq.set_defaults(run=sequence)
    args = parser.parse_args()
    if hasattr(args, "jump") and not 0 <= args.jump <= 1:
        parser.error("--jump must lie in [0,1]")
    try:
        return args.run(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
