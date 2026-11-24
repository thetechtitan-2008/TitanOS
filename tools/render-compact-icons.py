#!/usr/bin/env python3
"""Review GTK-selected 16/24/44px TitanOS glyphs at integer zoom.

Only an icon-rasterization proof; not a screenshot of the full desktop.
Run with WSL GTK3 libs (see tools/validate-gtk-runtime-wsl.sh).
"""
from pathlib import Path
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/evidence/stage3-compact-icons-gtk-review-20261119.png"
THEME_DIR = ROOT / "config/includes.chroot/usr/share/icons"
NAMES = (
    "titanos", "org.xfce.filemanager", "org.xfce.webbrowser",
    "org.xfce.terminalemulator", "org.xfce.settings.manager",
    "org.xfce.mousepad", "org.xfce.appfinder", "titanos-software",
)
ROWS = ((16, 6), (24, 4), (44, 2))
CELL_W, CELL_H = 124, 118

def main() -> None:
    theme = Gtk.IconTheme.new()
    theme.append_search_path(str(THEME_DIR))
    theme.append_search_path(str(ROOT / "chroot/usr/share/icons"))
    theme.set_custom_theme("Titan-Cosmos")
    sheet = GdkPixbuf.Pixbuf.new(
        GdkPixbuf.Colorspace.RGB, True, 8,
        len(NAMES) * CELL_W, len(ROWS) * CELL_H
    )
    sheet.fill(0x101b2eff)
    for row, (size, zoom) in enumerate(ROWS):
        for col, name in enumerate(NAMES):
            original = theme.load_icon(name, size, Gtk.IconLookupFlags.FORCE_SIZE)
            scaled = original.scale_simple(
                original.get_width() * zoom,
                original.get_height() * zoom,
                GdkPixbuf.InterpType.NEAREST
            )
            left = col * CELL_W + (CELL_W - scaled.get_width()) // 2
            top = row * CELL_H + (CELL_H - scaled.get_height()) // 2
            scaled.copy_area(0, 0, scaled.get_width(), scaled.get_height(),
                             sheet, left, top)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.savev(str(OUTPUT), "png", [], [])
    print(f"Saved GTK-selected icon sheet to {OUTPUT}")
    print("Rows: native 16px x6, 24px x4, 44px x2; columns: " +
          ", ".join(NAMES))


if __name__ == "__main__":
    main()
