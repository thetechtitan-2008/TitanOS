#!/usr/bin/env python3
"""TitanOS Cosmic Canvas — a lightweight, offline GTK wallpaper gallery.

Works in the user's own Xfce session, requires no root rights, no telemetry,
and never changes unrelated host configuration or physical storage.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, Gtk, GLib

SYSTEM = Path("/usr/share/backgrounds/titanos")
CUSTOM = Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share"))) / "titanos/wallpapers"
MAX_UPLOAD = 30 * 1024 * 1024

BUILTINS = [
    ("Cinematic Singularity", "Original high-detail black-hole wallpaper", "cinematic-blackhole.png"),
    ("Cosmic Binary", "Purple-blue space and paired black holes", "nasa-binary-cosmos.png"),
    ("Accretion Disk", "A vivid event-horizon simulation", "nasa-accretion-disk.png"),
    ("Warped Horizons", "Gravitationally bent dual black holes", "nasa-warped-blackholes.png"),
    ("Nebula Classic", "The original TitanOS vector composition", "nebula.svg"),
]

CSS = """
window, .cosmos { background-color: #090d1c; color: #ebf1ff; }
.header-title { font-size: 29px; font-weight: 700; color: #ecf4ff; }
.eyebrow { color: #65d8de; font-weight: 700;  }
.subtitle { color: #9daccc; font-size: 12px; }
.wallpaper-card {
  background-color: #141d35;
  color: #e9efff;
  border: 1px solid #313d61;
  border-radius: 13px;
  padding: 12px;
  min-height: 160px;
}
.wallpaper-card:hover, .wallpaper-card:focus {
  border-color: #9c83eb;
  background-color: #1c2644;
}
.wallpaper-title { color: #eaf1ff; font-size: 15px; font-weight: 700; }
.action {
  background: #25365b; color: #f4f7ff; border-radius: 9px;
  border: 1px solid #5b63a5; padding: 11px 18px;
}
.action:hover { background: #354873; }
.status { color: #78ddce; }
"""

def label(text: str, css: str | None = None) -> Gtk.Label:
    widget = Gtk.Label(label=text, xalign=0)
    widget.set_line_wrap(True)
    if css:
        widget.get_style_context().add_class(css)
    return widget


def set_xfconf(channel: str, name: str, value: str, value_type: str) -> None:
    check = subprocess.run(
        ["xfconf-query", "-c", channel, "-p", name],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        check=False, timeout=6
    )
    command = ["xfconf-query", "-c", channel, "-p", name]
    if check.returncode:
        command += ["--create", "-t", value_type]
    command += ["-s", value]
    subprocess.run(command, check=True, timeout=6, capture_output=True, text=True)


def apply_image(path: Path) -> None:
    if not path.is_file():
        raise RuntimeError("The selected wallpaper no longer exists.")
    result = subprocess.run(
        ["xrandr", "--query"], capture_output=True, text=True,
        timeout=5, check=True
    )
    match = re.search(r"^Screen\s+(\d+):", result.stdout, re.MULTILINE)
    if not match:
        raise RuntimeError("Could not identify an XRandR display.")
    screen = match.group(1)
    monitors = [
        parts[0] for line in result.stdout.splitlines()
        if len(parts := line.split()) >= 2 and parts[1] == "connected"
    ]
    if not monitors:
        raise RuntimeError("No connected display is visible in this Xfce session.")
    for monitor in monitors:
        for workspace in range(2):
            root = f"/backdrop/screen{screen}/monitor{monitor}/workspace{workspace}"
            set_xfconf("xfce4-desktop", root + "/last-image", str(path), "string")
            set_xfconf("xfce4-desktop", root + "/image-style", "5", "int")
    subprocess.run(
        ["xfdesktop", "--reload"], check=False, timeout=5,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )


class Canvas(Gtk.Window):
    def __init__(self):
        super().__init__(title="TitanOS — Cosmic Canvas")
        self.set_default_size(910, 730)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(0)
        self.set_icon_name("titanos")
        style = Gtk.CssProvider()
        try:
            style.load_from_data(CSS.encode("utf-8"))
        except GLib.Error as exc:
            # A theme error must not prevent the wallpaper picker from opening.
            print(f"TitanOS: falling back to GTK styling: {exc}", file=sys.stderr)
        else:
            screen = Gdk.Screen.get_default()
            if screen:
                Gtk.StyleContext.add_provider_for_screen(
                    screen, style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
                )
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        outer.set_border_width(25)
        outer.get_style_context().add_class("cosmos")
        self.add(outer)
        outer.pack_start(label("COSMOS  /  WALLPAPER CONTROL", "eyebrow"), False, False, 0)
        outer.pack_start(label("Your universe. One frame at a time.", "header-title"), False, False, 0)
        outer.pack_start(
            label("Choose a static, battery-friendly wallpaper or import your own cinematic artwork.",
                  "subtitle"),
            False, False, 0
        )
        scrolling = Gtk.ScrolledWindow()
        scrolling.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        outer.pack_start(scrolling, True, True, 0)
        self.gallery = Gtk.FlowBox()
        self.gallery.set_selection_mode(Gtk.SelectionMode.NONE)
        self.gallery.set_min_children_per_line(2)
        self.gallery.set_max_children_per_line(2)
        self.gallery.set_row_spacing(12)
        self.gallery.set_column_spacing(12)
        scrolling.add(self.gallery)
        controls = Gtk.Box(spacing=12)
        outer.pack_start(controls, False, False, 0)
        add = Gtk.Button(label="Import my own image")
        add.get_style_context().add_class("action")
        add.connect("clicked", self.import_image)
        controls.pack_start(add, False, False, 0)
        self.status = label("All wallpapers work offline; no animated shaders.", "status")
        controls.pack_start(self.status, True, True, 0)
        self.refresh()
        self.show_all()

    def alert(self, title: str, detail: str) -> None:
        dialog = Gtk.MessageDialog(
            transient_for=self, modal=True,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.CLOSE, text=title
        )
        dialog.format_secondary_text(detail)
        dialog.run()
        dialog.destroy()

    def refresh(self) -> None:
        for child in self.gallery.get_children():
            self.gallery.remove(child)
        items = [(title, desc, SYSTEM / filename) for title, desc, filename in BUILTINS]
        if CUSTOM.is_dir():
            for path in sorted(CUSTOM.iterdir()):
                if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg"):
                    items.append(("My cosmic artwork", path.name, path))
        for title, desc, path in items:
            if not path.is_file():
                continue
            button = Gtk.Button()
            button.set_relief(Gtk.ReliefStyle.NONE)
            button.get_style_context().add_class("wallpaper-card")
            area = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
            try:
                pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 370, 190, True)
                img = Gtk.Image.new_from_pixbuf(pixbuf)
                area.pack_start(img, True, True, 0)
            except Exception:
                area.pack_start(label("Preview unavailable", "subtitle"), True, True, 0)
            area.pack_start(label(title, "wallpaper-title"), False, False, 0)
            area.pack_start(label(desc, "subtitle"), False, False, 0)
            button.add(area)
            button.connect("clicked", self.choose, path, title)
            self.gallery.add(button)
        self.gallery.show_all()

    def choose(self, _button: Gtk.Button, path: Path, title: str) -> None:
        try:
            apply_image(path)
            self.status.set_text(f"Applied: {title} — all connected screens")
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            self.alert("Unable to apply wallpaper", str(exc))

    def import_image(self, _button: Gtk.Button) -> None:
        dlg = Gtk.FileChooserDialog(
            title="Import an original space wallpaper", parent=self,
            action=Gtk.FileChooserAction.OPEN
        )
        dlg.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN, Gtk.ResponseType.OK
        )
        filt = Gtk.FileFilter()
        filt.set_name("PNG, JPEG, WebP or SVG images")
        for fmt in ("image/png", "image/jpeg", "image/webp", "image/svg+xml"):
            filt.add_mime_type(fmt)
        dlg.add_filter(filt)
        selected = None
        if dlg.run() == Gtk.ResponseType.OK:
            selected = dlg.get_filename()
        dlg.destroy()
        if not selected:
            return
        try:
            src = Path(selected)
            if not src.is_file() or src.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".svg"):
                raise ValueError("Select a supported image file.")
            if src.stat().st_size > MAX_UPLOAD:
                raise ValueError("Choose an image smaller than 30 MB.")
            GdkPixbuf.Pixbuf.new_from_file(str(src))
            CUSTOM.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256(src.read_bytes()).hexdigest()[:12]
            dest = CUSTOM / f"cosmos-{digest}{src.suffix.lower()}"
            if not dest.exists():
                shutil.copyfile(src, dest)
            self.refresh()
            apply_image(dest)
            self.status.set_text("Your own cinematic wallpaper is now active.")
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            self.alert("Couldn't import that image", str(exc))


if __name__ == "__main__":
    win = Canvas()
    win.connect("destroy", Gtk.main_quit)
    Gtk.main()
