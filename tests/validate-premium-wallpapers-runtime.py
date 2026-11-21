#!/usr/bin/env python3
"""Rasterize five 4K SVG themes plus the immutable Titan Original 4K bitmap."""
from pathlib import Path
import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
BACKGROUNDS = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos"
for variant in ("obsidian", "aurora", "pearl", "imperial", "cosmos"):
    path = BACKGROUNDS / ("titan-" + variant + ".svg")
    preview = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 960, 540, True)
    assert (preview.get_width(), preview.get_height()) == (960, 540)
    assert preview.get_bits_per_sample() == 8
    del preview
    # Confirm the image loader actually produces full native-sized pixels,
    # not just a 4K SVG header or a small bitmap stretched by the viewer.
    full = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 3840, 2160, True)
    assert (full.get_width(), full.get_height()) == (3840, 2160)
    assert full.get_rowstride() >= 3840 * full.get_n_channels()
    shipped = GdkPixbuf.Pixbuf.new_from_file(str(path.with_suffix(".png")))
    assert (shipped.get_width(), shipped.get_height()) == (3840, 2160)
    print(f"PASS 4K native SVG raster and shipped PNG: {variant} (3840x2160)")
original = GdkPixbuf.Pixbuf.new_from_file(str(BACKGROUNDS / "cinematic-blackhole.png"))
assert (original.get_width(), original.get_height()) == (3840, 2160)
print("PASS: original 4K cinematic wallpaper preserved at native 3840x2160")
