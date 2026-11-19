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
# Verify the icon resolver picks our visually simplified 16/24px artwork,
# not the complex 128-unit scalable app badges at tiny panel sizes.
compact_names = ("titanos", "org.xfce.filemanager", "org.xfce.webbrowser",
                 "org.xfce.terminalemulator", "org.xfce.settings.manager",
                 "org.xfce.appfinder", "org.xfce.mousepad", "titanos-software")
for name in compact_names:
    for size in (16, 24):
        found = theme.lookup_icon(name, size, Gtk.IconLookupFlags.FORCE_SIZE)
        assert found is not None, f"Icon theme could not resolve {name}"
        expected = THEME / f"{size}x{size}/apps/{name}.svg"
        chosen = Path(found.get_filename())
        assert chosen == expected, f"{name} at {size}px uses {chosen}, expected {expected}"
print(f"PASS: {count} GTK3 vector rasterizations; 16 compact icon resolver checks.")
