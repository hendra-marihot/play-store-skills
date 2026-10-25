#!/usr/bin/env python3
"""Work out how many pixels to crop off a raw screencap to remove the system bars.

Usage: adb shell dumpsys window displays | insets.py [--density DPI]

Prints "<top> <bottom>" in device pixels: the height of the status bar inset
(clock, cutout) and of the navigation bar inset (gesture pill or 3-button bar),
read from the window manager's InsetsSource lines. The three spellings Android
has printed since 11 are understood:

    InsetsSource: {mType=ITYPE_STATUS_BAR, mFrame=[0,0][1080,136], mVisible=true}
    InsetsSource: {7f7a0001 mType=statusBars mFrame=[0,0][1080,145] mVisible=true}
    InsetsSource id=c2700000 type=statusBars frame=[0,0][1080,63] visible=true

When a bar is missing from the dump (older Android, a different dumpsys layout)
its margin falls back to the value the templates were tuned on, 100 / 70 px at
420 dpi, scaled by --density, and a warning goes to stderr. The exit status is
always 0 so capture.sh keeps going; CROP_TOP / CROP_BOTTOM there override
whatever this prints.
"""
import argparse
import re
import sys

REF_DENSITY = 420
REF_TOP = 100
REF_BOTTOM = 70

FRAME = r"m?[Ff]rame=\[(\d+),(\d+)\]\[(\d+),(\d+)\]"
STATUS_BAR = re.compile(r"(?:statusBars|ITYPE_STATUS_BAR)\b[^\n]*?" + FRAME)
NAVIGATION_BAR = re.compile(r"(?:navigationBars|ITYPE_NAVIGATION_BAR)\b[^\n]*?" + FRAME)


def bar_height(pattern: re.Pattern, dump: str) -> int | None:
    """Height of the first horizontal, non-empty inset frame; None if there is none."""
    for match in pattern.finditer(dump):
        left, top, right, bottom = (int(v) for v in match.groups())
        height, width = bottom - top, right - left
        if 0 < height < width:
            return height
    return None


def scaled(reference_px: int, density: int) -> int:
    return round(reference_px * density / REF_DENSITY)


def insets(dump: str, density: int = REF_DENSITY) -> tuple[int, int, list[str]]:
    """Return (top, bottom, warnings) for a `dumpsys window` dump."""
    warnings: list[str] = []
    top = bar_height(STATUS_BAR, dump)
    bottom = bar_height(NAVIGATION_BAR, dump)
    if top is None:
        top = scaled(REF_TOP, density)
        warnings.append(f"status bar inset not found in dumpsys; using {top} px ({REF_TOP} px @ {REF_DENSITY} dpi scaled to {density} dpi)")
    if bottom is None:
        bottom = scaled(REF_BOTTOM, density)
        warnings.append(f"navigation bar inset not found in dumpsys; using {bottom} px ({REF_BOTTOM} px @ {REF_DENSITY} dpi scaled to {density} dpi)")
    return top, bottom, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--density", type=int, default=REF_DENSITY, help="display dpi from `adb shell wm density`, used only for the fallback")
    args = parser.parse_args(argv)
    top, bottom, warnings = insets(sys.stdin.read(), args.density)
    for warning in warnings:
        print(f"insets.py: {warning}; set CROP_TOP / CROP_BOTTOM if the crop is off", file=sys.stderr)
    print(f"{top} {bottom}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
