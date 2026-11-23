#!/usr/bin/env python3
"""Verify actual 4K QEMU exterior wallpaper pixels, not just a saved theme ID.

The slow non-GL Virtio software guest previously passed app-launch QA while
still visibly showing Original after selecting Imperial. This test rejects
that false positive. It does not claim GPU acceleration or 60 FPS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos"
EXPECTED_ORIGINAL_SHA256 = "4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d"
SIZE = (3840, 2160)
# Far from the centered Welcome window, dock, panel and any test app.
EXTERIOR = tuple((x, y) for x in (120, 420, 3170, 3580)
                 for y in (150, 470, 1060, 1770))


def pixels(image, x, y):
    o = y * image.get_rowstride() + x * image.get_n_channels()
    return tuple(image.get_pixels()[o:o + 3])


def expected_background(theme):
    if theme == "original":
        file = ART / "cinematic-blackhole.png"
        if hashlib.sha256(file.read_bytes()).hexdigest() != EXPECTED_ORIGINAL_SHA256:
            raise AssertionError("Original artwork changed")
    else:
        entries = json.loads((ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json")
                             .read_text())["themes"]
        chosen = next((item for item in entries if item["id"] == theme), None)
        if chosen is None:
            raise AssertionError("Unknown wallpaper selection")
        name = chosen["wallpaper"]
        if Path(name).name != name or not name.endswith(".png"):
            raise AssertionError("Unexpected or unsafe wallpaper name")
        file = ART / name
    source = GdkPixbuf.Pixbuf.new_from_file(str(file))
    if (source.get_width(), source.get_height()) != SIZE:
        source = source.scale_simple(*SIZE, GdkPixbuf.InterpType.BILINEAR)
    return source


def verify(image, background, theme):
    if (image.get_width(), image.get_height()) != SIZE:
        raise AssertionError("Not a real 3840x2160 framebuffer")
    samples = [
        (x, y, pixels(image, x, y), pixels(background, x, y))
        for x, y in EXTERIOR
    ]
    errors = [
        sum(abs(a - b) for a, b in zip(actual, expected)) / 3
        for _, _, actual, expected in samples
    ]
    mae = sum(errors) / len(errors)
    if mae > 3:
        # The Actions account may exhaust its screenshot artifact quota.
        # Include actionable, bounded actual-vs-expected RGB samples in the
        # normal job log without weakening the strict repaint acceptance.
        worst = sorted(zip(errors, samples), key=lambda item: item[0], reverse=True)[:6]
        details = "; ".join(
            f"({x},{y}) actual={actual} expected={expected} delta={delta:.1f}"
            for delta, (x, y, actual, expected) in worst
        )
        raise AssertionError(
            f"Saved {theme} wallpaper did not repaint in 4K: exterior MAE {mae:.2f}; "
            f"worst samples: {details}"
        )
    return mae


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("png", type=Path)
    parser.add_argument("--theme", required=True, choices=("original","imperial"))
    args = parser.parse_args()
    try:
        image = GdkPixbuf.Pixbuf.new_from_file(str(args.png))
        value = verify(image, expected_background(args.theme), args.theme)
    except (AssertionError, OSError, ValueError, GLib.Error) as exc:
        print("NOT ACCEPTED:", exc, file=sys.stderr)
        return 1
    print(f"PASS: real 4K {args.theme} exterior wallpaper MAE {value:.2f}; not a GPU FPS benchmark")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
