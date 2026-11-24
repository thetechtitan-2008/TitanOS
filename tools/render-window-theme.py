#!/usr/bin/env python3
"""Source-only contact sheet of original Xfwm4 TitanOS window decorations.

A GTK/GdkPixbuf composition of real PNG theme files, not a guest desktop
screenshot or proof of live Xfwm4 theme loading.
"""
from pathlib import Path
import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "config/includes.chroot/usr/share/themes/Titan-Cosmos/xfwm4"
OUT = ROOT / "docs/evidence/stage3-cosmos-original-window-theme-source-20261120.png"
WIDTH, HEIGHT = 1100, 390

def block(color, w, h):
    pix = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, True, 8, w, h)
    pix.fill(color)
    return pix

def paste(dst, src, x, y):
    src.copy_area(0, 0, src.get_width(), src.get_height(), dst, x, y)

def image(name):
    return GdkPixbuf.Pixbuf.new_from_file(str(BASE / name))

def window(sheet, start_x, active):
    state = "active" if active else "inactive"
    y, w, h = 33, 492, 318
    paste(sheet, block(0x121b31ff if active else 0x111625ff, w, h), start_x, y)
    title = image(f"title-1-{state}.png")
    for x in range(start_x+6, start_x+w-6, 5):
        paste(sheet, title, x, y)
    paste(sheet, image(f"top-left-{state}.png"), start_x, y)
    paste(sheet, image(f"top-right-{state}.png"), start_x+w-6, y)
    for xx in range(start_x, start_x+w):
        pass
    for yy in range(y+32, y+h-6, 16):
        paste(sheet, image(f"left-{state}.png"), start_x, yy)
        paste(sheet, image(f"right-{state}.png"), start_x+w-5, yy)
    footer = image(f"bottom-{state}.png")
    for x in range(start_x+6, start_x+w-6, 16):
        paste(sheet, footer, x, y+h-5)
    paste(sheet, image(f"bottom-left-{state}.png"), start_x, y+h-6)
    paste(sheet, image(f"bottom-right-{state}.png"), start_x+w-6, y+h-6)
    for index, kind in enumerate(("hide", "maximize", "close")):
        paste(sheet, image(f"{kind}-{state}.png"),
              start_x+w-100+index*31, y+1)
    # Quiet mock content panels — palette test, not a representation of apps.
    paste(sheet, block(0x1a2945ff, w-62, 65), start_x+31, y+62)
    paste(sheet, block(0x203355ff, 195, 120), start_x+31, y+146)
    paste(sheet, block(0x172640ff, 205, 120), start_x+256, y+146)
    paste(sheet, block(0x70d1d5ff, 108, 4), start_x+45, y+82)

sheet = block(0x090f1dff, WIDTH, HEIGHT)
window(sheet, 35, True)
window(sheet, 570, False)
OUT.parent.mkdir(parents=True, exist_ok=True)
sheet.savev(str(OUT), "png", [], [])
print(f"PASS: composed source window-theme preview {OUT}")
