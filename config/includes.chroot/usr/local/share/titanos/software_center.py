#!/usr/bin/env python3
"""TitanOS Software: responsive local Debian app and package browser.

Keeps the existing GNOME Software installed; intentionally never refreshes
AppStream on startup. Installs are requested ONLY by explicit user action
and delegated to PackageKit/Polkit, with no privilege workaround.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import threading
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk

PACKAGE_NAME = re.compile(r"^[a-z0-9][a-z0-9+.-]{0,127}$")
MAX_RESULTS = 80


def local_search(term: str, timeout: int = 15) -> list[tuple[str, str]]:
    """Use the existing signed APT indexes, without fetching network metadata."""
    if not (2 <= len(term.strip()) <= 80):
        return []
    result = subprocess.run(
        ["apt-cache", "search", "--names-only", re.escape(term.strip())],
        capture_output=True, text=True, timeout=timeout, check=False,
        env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"},
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip()[:350] or "APT index unavailable")
    packages = []
    for line in result.stdout.splitlines():
        name, sep, description = line.partition(" - ")
        if sep and PACKAGE_NAME.fullmatch(name) and term.casefold() in name.casefold():
            packages.append((name, description[:230]))
        if len(packages) >= MAX_RESULTS:
            break
    return packages


def installed_applications() -> list[tuple[str, str, Gio.AppInfo]]:
    entries = []
    seen = set()
    for info in Gio.AppInfo.get_all():
        if not info.should_show():
            continue
        title = (info.get_display_name() or "").strip()
        if not title:
            continue
        ident = info.get_id() or title
        if ident in seen:
            continue
        seen.add(ident)
        entries.append((title, (info.get_description() or "Installed application").strip(), info))
    return sorted(entries, key=lambda item: item[0].casefold())


class SoftwareCenter(Gtk.Window):
    def __init__(self):
        super().__init__(title="TitanOS · Software")
        self.set_default_size(960, 690)
        self.set_size_request(540, 390)
        self.set_border_width(0)
        self.pending_source = 0
        self.search_generation = 0
        self.installing = False
        self.mode = "installed"
        self.apps = installed_applications()

        style = Gtk.CssProvider()
        css = b"""
          .titan-store { background-color: #090f22; color: #f4f6ff; }
          .titan-store .store-header { background: #101a35; padding: 20px; border-bottom: 1px solid #263759; }
          .titan-store .store-heading { font-size: 25px; font-weight: 700; color: #f8f9ff; }
          .titan-store .store-caption { color: #aabbe0; }
          .titan-store scrolledwindow, .titan-store viewport, .titan-store list { background: #090f22; }
          .titan-store row.store-row { padding: 11px 15px; background: #131f3b; border-bottom: 1px solid #283a5d; color: #f4f6ff; }
          .titan-store row.store-row:nth-child(even) { background: #101a33; }
          .titan-store row.store-row:hover { background: #26395f; }
          .titan-store .store-name { font-weight: 600; color: #f4f6ff; }
          .titan-store .store-desc { color: #b4c5e5; }
          .titan-store entry { background: #1b2b4b; color: #f4f6ff; border: 1px solid #53678e; border-radius: 8px; }
          .titan-store button { background: #263758; color: #f4f6ff; border: 1px solid #3c527c; border-radius: 8px; }
          .titan-store button:hover { background: #364c75; }
          .titan-store button:disabled { color: #96a4c0; }
        """
        light_css = b"""
          .titan-store, .titan-store scrolledwindow, .titan-store viewport, .titan-store list { background: #e8eff6; color: #1a2b42; }
          .titan-store .store-header { background: #ffffff; border-color: #d1e0ed; }
          .titan-store .store-heading, .titan-store .store-name { color: #1a2b42; }
          .titan-store .store-caption, .titan-store .store-desc { color: #55697f; }
          .titan-store row.store-row, .titan-store row.store-row:nth-child(even) { background: #ffffff; border-color: #d1e0ed; color: #1a2b42; }
          .titan-store row.store-row:hover { background: #dbeaf7; }
          .titan-store entry, .titan-store button { background: #f7fbff; color: #1a2b42; border-color: #92bedb; border-radius: 6px; }
          .titan-store button:hover { background: #d1e0ed; }
          .titan-store button:disabled { color: #55697f; }
        """
        settings = Gtk.Settings.get_default()
        def refresh_style(*_args):
            is_light = settings is not None and settings.get_property("gtk-theme-name") == "Arc"
            style.load_from_data(css + (light_css if is_light else b""))
        refresh_style()
        if settings is not None:
            handler = settings.connect("notify::gtk-theme-name", refresh_style)
            self.connect("destroy", lambda *_: settings.disconnect(handler))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), style,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        self.get_style_context().add_class("titan-store")
        self.connect("destroy", Gtk.main_quit)

        layout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(layout)
        header = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        header.get_style_context().add_class("store-header")
        layout.pack_start(header, False, False, 0)
        label = Gtk.Label(label="TitanOS Software")
        label.get_style_context().add_class("store-heading")
        label.set_xalign(0)
        header.pack_start(label, False, False, 0)
        subtitle = Gtk.Label(label="Your applications, with a lightweight local Debian package search.")
        subtitle.get_style_context().add_class("store-caption")
        subtitle.set_xalign(0)
        header.pack_start(subtitle, False, False, 0)
        mode_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header.pack_start(mode_row, False, False, 0)
        self.installed_button = Gtk.Button(label="Installed applications")
        self.installed_button.connect("clicked", lambda _: self.switch("installed"))
        mode_row.pack_start(self.installed_button, False, False, 0)
        self.search_button = Gtk.Button(label="Find Debian packages")
        self.search_button.connect("clicked", lambda _: self.switch("packages"))
        mode_row.pack_start(self.search_button, False, False, 0)
        native_button = Gtk.Button(label="Open GNOME Software")
        native_button.set_tooltip_text("Optional full catalog; may need network and more memory")
        native_button.connect("clicked", self.open_native)
        mode_row.pack_end(native_button, False, False, 0)
        local_button = Gtk.Button(label="Install .deb file")
        local_button.set_tooltip_text("Review a trusted Linux package downloaded from its official website")
        local_button.connect("clicked", self.open_deb)
        mode_row.pack_end(local_button, False, False, 0)

        self.search = Gtk.SearchEntry()
        self.search.set_placeholder_text("Search installed applications")
        self.search.get_accessible().set_name("Search applications or Debian package names")
        self.search.connect("changed", self.on_search_changed)
        header.pack_start(self.search, False, False, 0)
        self.info = Gtk.Label(label="")
        self.info.set_xalign(0)
        self.info.get_style_context().add_class("store-caption")
        header.pack_start(self.info, False, False, 0)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        layout.pack_start(scroll, True, True, 0)
        self.list = Gtk.ListBox()
        self.list.set_selection_mode(Gtk.SelectionMode.NONE)
        scroll.add(self.list)
        self.switch("installed")

    def open_deb(self, _button):
        chooser = Gtk.FileChooserDialog(title="Select a trusted Debian package",
            transient_for=self, action=Gtk.FileChooserAction.OPEN)
        chooser.add_buttons("Cancel", Gtk.ResponseType.CANCEL,
                            "Review package", Gtk.ResponseType.OK)
        file_filter = Gtk.FileFilter()
        file_filter.set_name("Debian packages (.deb)")
        file_filter.add_pattern("*.deb")
        chooser.add_filter(file_filter)
        response = chooser.run()
        filename = chooser.get_filename() if response == Gtk.ResponseType.OK else None
        chooser.destroy()
        if filename and Path(filename).is_file() and Path(filename).suffix.lower() == ".deb":
            try:
                subprocess.Popen(["gdebi-gtk", str(Path(filename).resolve())])
            except OSError as exc:
                self.alert("Package installer unavailable", str(exc))

    def message(self, text: str):
        self.info.set_text(text)

    def clear(self):
        for row in self.list.get_children():
            self.list.remove(row)

    def add_row(self, name: str, description: str, button: str, callback, icon=None):
        row = Gtk.ListBoxRow()
        row.get_style_context().add_class("store-row")
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        row.add(body)
        glyph = (Gtk.Image.new_from_gicon(icon, Gtk.IconSize.DIALOG)
                 if icon is not None else
                 Gtk.Image.new_from_icon_name("package-x-generic", Gtk.IconSize.DIALOG))
        glyph.set_pixel_size(34)
        body.pack_start(glyph, False, False, 0)
        details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        body.pack_start(details, True, True, 0)
        title = Gtk.Label(label=name)
        title.set_xalign(0)
        title.get_style_context().add_class("store-name")
        details.pack_start(title, False, False, 0)
        text = Gtk.Label(label=description[:230])
        text.set_xalign(0)
        text.set_line_wrap(True)
        text.set_max_width_chars(65)
        text.get_style_context().add_class("store-desc")
        details.pack_start(text, False, False, 0)
        action = Gtk.Button(label=button)
        action.set_valign(Gtk.Align.CENTER)
        action.set_sensitive(not self.installing)
        action.connect("clicked", callback)
        body.pack_end(action, False, False, 0)
        self.list.add(row)
        row.show_all()

    def switch(self, mode: str):
        self.mode = mode
        self.search_generation += 1
        self.search.set_text("")
        self.search.set_placeholder_text(
            "Search installed applications" if mode == "installed"
            else "Enter at least two characters of a Debian package name")
        self.refresh()

    def on_search_changed(self, _entry):
        self.search_generation += 1
        if self.pending_source:
            GLib.source_remove(self.pending_source)
        self.pending_source = GLib.timeout_add(350, self.refresh)

    def refresh(self):
        self.pending_source = 0
        generation = self.search_generation
        term = self.search.get_text().strip()
        self.clear()
        if self.mode == "installed":
            found = 0
            for title, description, app in self.apps:
                if term.casefold() not in f"{title} {description}".casefold():
                    continue
                self.add_row(title, description, "Open",
                             lambda _, info=app: self.launch(info), icon=app.get_icon())
                found += 1
                if found >= 150:
                    break
            self.message(f"{found} installed applications" if found
                         else "No installed apps match this search.")
        elif len(term) < 2:
            self.message("Type at least two characters. Searches use the local Debian APT index.")
        else:
            self.message("Searching the local Debian catalog…")
            thread = threading.Thread(target=self.search_worker, args=(generation, term),
                                      daemon=True)
            thread.start()
        return GLib.SOURCE_REMOVE

    def search_worker(self, generation, term):
        try:
            result = local_search(term)
            error = None
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            result, error = [], str(exc)[:400]
        GLib.idle_add(self.show_packages, generation, term, result, error)

    def show_packages(self, generation, term, packages, error):
        if generation != self.search_generation or self.mode != "packages":
            return GLib.SOURCE_REMOVE
        self.clear()
        if error:
            self.message("Local package index unavailable: " + error)
        else:
            self.message(f"{len(packages)} matching packages (local index; no downloads performed)")
            for name, description in packages:
                self.add_row(name, description, "Install…",
                             lambda _, package=name: self.confirm_install(package))
        if not packages and not error:
            self.message("No matches. The package indexes might be unavailable on a live session.")
        return GLib.SOURCE_REMOVE

    def launch(self, info):
        try:
            info.launch([], None)
        except (OSError, GLib.Error) as exc:
            self.alert("Could not launch the application", str(exc))

    def alert(self, title, detail):
        dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                                   message_type=Gtk.MessageType.INFO,
                                   buttons=Gtk.ButtonsType.CLOSE, text=title)
        dialog.format_secondary_text(detail)
        dialog.run()
        dialog.destroy()

    def open_native(self, _button):
        if not shutil.which("gnome-software"):
            self.alert("GNOME Software unavailable", "The optional GNOME Software app is not installed.")
            return
        try:
            subprocess.Popen(["gnome-software"], stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except OSError as exc:
            self.alert("Unable to start GNOME Software", str(exc))

    def confirm_install(self, package):
        if self.installing or not PACKAGE_NAME.fullmatch(package):
            return
        confirmation = Gtk.MessageDialog(
            transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL,
            text=f"Install Debian package {package}?")
        confirmation.format_secondary_text(
            "PackageKit will request authorization if necessary. "
            "Installs in a live USB session are temporary until installed on disk.")
        approved = confirmation.run() == Gtk.ResponseType.OK
        confirmation.destroy()
        if not approved:
            return
        if not shutil.which("pkcon"):
            self.alert("PackageKit unavailable", "The pkcon package manager is not installed.")
            return
        self.installing = True
        self.message(f"Requesting installation of {package} using PackageKit…")
        threading.Thread(target=self.install_worker, args=(package,), daemon=True).start()

    def install_worker(self, package):
        try:
            completed = subprocess.run(
                ["pkcon", "install", "-y", package],
                capture_output=True, text=True, timeout=900, check=False)
            code = completed.returncode
            output = (completed.stderr or completed.stdout).strip()[-1200:]
        except (OSError, subprocess.TimeoutExpired) as exc:
            code, output = 1, str(exc)
        GLib.idle_add(self.install_finished, package, code, output)

    def install_finished(self, package, code, output):
        self.installing = False
        self.alert(f"{package}: {'PackageKit finished' if code == 0 else 'Installation not completed'}",
                   output or ("Installation finished." if code == 0 else
                              "The package manager did not report a reason."))
        self.refresh()
        return GLib.SOURCE_REMOVE


def main():
    Gtk.init([])
    window = SoftwareCenter()
    window.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
