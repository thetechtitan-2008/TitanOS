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
# Every user-selectable icon family must resolve real files for dock/launcher
# and render correct device pixels, not silently fall back to another theme.
themed_checks = 0
for name in ("Titan-Obsidian", "Titan-Aurora", "Titan-Pearl", "Titan-Imperial"):
    variant = Gtk.IconTheme.new()
    variant.append_search_path(str(ICONS))
    variant.append_search_path(str(ROOT / "chroot/usr/share/icons"))
    variant.set_custom_theme(name)
    for icon in compact_names:
        for size in (16, 24):
            found = variant.lookup_icon(icon, size, Gtk.IconLookupFlags.FORCE_SIZE)
            assert found is not None
            expected = ICONS / name / f"{size}x{size}/apps/{icon}.svg"
            assert Path(found.get_filename()) == expected, (name, icon, size)
            themed_checks += 1
    for icon in ("system-file-manager", "utilities-terminal", "web-browser",
                 "multimedia-video-player", "image-x-generic",
                 "accessories-calculator", "x-office-calendar",
                 "parole", "ristretto", "galculator", "gsimplecal"):
        pixbuf = variant.load_icon(icon, 64, Gtk.IconLookupFlags.FORCE_SIZE)
        assert (pixbuf.get_width(), pixbuf.get_height()) == (64, 64)
        themed_checks += 1
print(f"PASS: {count} original plus {themed_checks} GTK theme-specific icon checks at native pixel sizes.")
