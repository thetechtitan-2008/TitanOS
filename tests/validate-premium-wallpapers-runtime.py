#!/usr/bin/env python3
"""Rasterize all five production SVG wallpapers using the actual GdkPixbuf loader."""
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
    print(f"PASS 4K SVG loader: {variant} (raster 960x540)")
