#!/usr/bin/env python3
"""TitanOS: simple native GTK welcome window for the Debian-based live system."""
from __future__ import annotations

import os
import subprocess
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk

BRAND = "#69e4df"
BASE = "#0c1324"
MUTED = "#9baec5"
CSS = """
window { background-color: #0c1324; }
label { color: #edf6ff; }
.header { font-size: 31px; font-weight: 700; }
.subtitle { font-size: 13px; color: #9baec5; }
.version { font-size: 11px; color: #69e4df; }
.section { font-size: 18px; font-weight: 700; }
.launch { background-image: none; background-color: #1b2a42;
          border: 1px solid #31425e; border-radius: 12px;
          min-height: 60px; padding: 12px; box-shadow: none; }
.launch:hover { background-color: #253752; }
.launch label { color: #eaf3ff; font-size: 14px; font-weight: 600; }
.footer { font-size: 11px; color: #9baec5; }
"""

def launch(argv: list[str]) -> None:
    """Launch an installed application without invoking a shell."""
    try:
        subprocess.Popen(argv, start_new_session=True)
    except (OSError, ValueError) as exc:
        dialog = Gtk.MessageDialog(
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Could not open application",
        )
        dialog.format_secondary_text(str(exc))
        dialog.run()
        dialog.destroy()

def label(text: str, style: str = "", xalign: float = 0.0) -> Gtk.Label:
    element = Gtk.Label(label=text, xalign=xalign)
    if style:
        element.get_style_context().add_class(style)
    return element

class Welcome(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="Welcome to TitanOS")
        self.set_default_size(760, 505)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(0)
        self.set_resizable(True)
        self.connect("destroy", Gtk.main_quit)

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22)
        root.set_border_width(36)
        self.add(root)

        head = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
        root.pack_start(head, False, False, 0)
        image_path = "/usr/share/icons/hicolor/scalable/apps/titanos.svg"
        if os.path.isfile(image_path):
            image = Gtk.Image.new_from_file(image_path)
            image.set_pixel_size(84)
            head.pack_start(image, False, False, 0)

        head_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        head.pack_start(head_text, True, True, 0)
        head_text.pack_start(label("TITAN OS", "header"), False, False, 0)
        head_text.pack_start(label("A new desktop. Built on the freedom of Debian.", "subtitle"), False, False, 0)
        head_text.pack_start(label("ALPHA 0.2  •  EXPERIMENTAL LIVE EDITION", "version"), False, False, 2)

        root.pack_start(Gtk.Separator(), False, False, 4)
        root.pack_start(label("Make yourself at home", "section"), False, False, 0)

        grid = Gtk.Grid(column_spacing=14, row_spacing=14)
        root.pack_start(grid, False, False, 4)
        apps = [
            ("Files", "Browse and organize your documents", ["thunar"]),
            ("Web browser", "Open Firefox ESR", ["firefox-esr"]),
            ("Terminal", "Work with Linux commands", ["xfce4-terminal"]),
            ("Settings", "Customize your desktop", ["xfce4-settings-manager"]),
        ]
        for index, (title, desc, command) in enumerate(apps):
            button = Gtk.Button()
            button.get_style_context().add_class("launch")
            contents = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            contents.pack_start(label(title), False, False, 0)
            contents.pack_start(label(desc, "subtitle"), False, False, 0)
            button.add(contents)
            button.set_hexpand(True)
            button.connect("clicked", lambda _button, argv=command: launch(argv))
            grid.attach(button, index % 2, index // 2, 1, 1)

        root.pack_end(
            label("TitanOS is an independent, Debian-based experimental distribution.", "footer"),
            False, False, 0
        )

if __name__ == "__main__":
    window = Welcome()
    window.show_all()
    Gtk.main()
