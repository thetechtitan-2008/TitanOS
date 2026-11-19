#!/usr/bin/env python3
"""Runtime icon-theme test using real GTK3/librsvg, independent of QEMU.

Requires GI + a GTK display. This exercises SVG rasterization at actual 16,
24, 44 and 64 pixel sizes; it does not test hardware rendering or full Xfce.
"""
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

ROOT = Path(__file__).resolve().parents[1]
ICONS = ROOT / "config/includes.chroot/usr/share/icons"
THEME = ICONS / "Titan-Cosmos"
theme = Gtk.IconTheme.new()
theme.append_search_path(str(ICONS))
theme.append_search_path(str(ROOT / "chroot/usr/share/icons"))
theme.set_custom_theme("Titan-Cosmos")
sizes = (16, 24, 44, 64)
count = 0
for path in sorted((THEME / "scalable").glob("*/*.svg")):
    name = path.stem
    assert theme.has_icon(name), f"Missing icon alias: {name}"
    for size in sizes:
        pixbuf = theme.load_icon(name, size, Gtk.IconLookupFlags.FORCE_SIZE)
        assert pixbuf is not None, f"No rasterization for {name} at {size}px"
        assert (pixbuf.get_width(), pixbuf.get_height()) == (size, size), (
            f"Wrong raster size for {name}: expected {size} got "
            f"{pixbuf.get_width()}x{pixbuf.get_height()}"
        )
        count += 1
print(f"PASS: {count} GTK3 vector-icon rasterizations across four logical sizes.")
