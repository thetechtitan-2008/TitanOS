#!/usr/bin/env python3
"""Render the REAL TitanOS GTK3 Welcome source without booting a virtual machine.

Requires a working GTK3/GI display; on the WSL development machine run
tools/render-gtk-preview-wsl.sh. This is a source preview, NOT an installed-OS
screenshot and NOT evidence of GPU acceleration or full Xfce rendering.
"""
from __future__ import annotations
import argparse
import importlib.util
import os
from pathlib import Path
import sys

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot"
PAGES = ("start", "apps", "personalize", "system")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page", choices=PAGES, default="start")
    parser.add_argument("--session", choices=("installed", "live"), default="installed")
    parser.add_argument("--width", type=int, default=1040)
    parser.add_argument("--height", type=int, default=720)
    args = parser.parse_args()
    if not (680 <= args.width <= 1920 and 460 <= args.height <= 1200):
        parser.error("Window dimensions must be 680–1920 × 460–1200")

    theme = Gtk.IconTheme.get_default()
    theme.append_search_path(str(SOURCE / "usr/share/icons"))
    settings = Gtk.Settings.get_default()
    settings.set_property("gtk-icon-theme-name", "Titan-Cosmos")
    settings.set_property("gtk-theme-name", "Arc-Dark")
    settings.set_property("gtk-font-name", "Noto Sans 11")

    src = SOURCE / "usr/local/share/titanos/welcome.py"
    spec = importlib.util.spec_from_file_location("titanos_preview_welcome", src)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load TitanOS Welcome source")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.is_live_session = lambda: args.session == "live"

    win = module.Welcome()
    win.set_default_size(args.width, args.height)
    win.resize(args.width, args.height)
    win.show_all()
    if args.page != "start":
        win.buttons[args.page].clicked()

    scale = int(os.getenv("GDK_SCALE", "1"))
    out = ROOT / ".vm-state" / (
        f"gtk-source-{args.session}-{args.page}-{args.width}x{args.height}"
        f"{'-hidpi' if scale > 1 else ''}.png"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    finished = False

    def capture():
        nonlocal finished
        surface = win.get_window()
        if not surface:
            print("ERROR: GTK window not realized", file=sys.stderr)
        else:
            width, height = surface.get_width(), surface.get_height()
            pixbuf = Gdk.pixbuf_get_from_window(surface, 0, 0, width, height)
            if pixbuf is None:
                print("ERROR: GDK framebuffer capture failed", file=sys.stderr)
            else:
                pixbuf.savev(str(out), "png", [], [])
                print(f"PASS: source GTK {args.session}/{args.page}, {width}×{height} logical pixels, scale {scale}: {out}", flush=True)
                finished = True
        win.destroy()
        return False

    GLib.timeout_add(1400, capture)
    GLib.timeout_add(8500, lambda: Gtk.main_quit() or False)
    Gtk.main()
    return 0 if finished else 1


if __name__ == "__main__":
    raise SystemExit(main())
