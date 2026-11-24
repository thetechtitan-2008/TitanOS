#!/usr/bin/env python3
"""Native TitanOS welcome and settings hub. All actions open installed tools."""
from __future__ import annotations
import json
import os
import re
from pathlib import Path
from functools import lru_cache
import threading
import platform
import shutil
import subprocess
import sys
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango

CSS = b"""
window.titan { background-color: #070b18; color: #e7eef8; }
.titan label { color: #e7eef8; }
.titan .sidebar { background-image: linear-gradient(140deg, #0c1230, #090b1c, #140c26); padding: 24px 18px; }
.titan .brand { font-size: 23px; font-weight: 700; }
.titan .eyebrow { color: #80ddd6; font-size: 12px; font-weight: 700; }
.titan .hero { font-size: 32px; font-weight: 700; }
.titan .muted { color: #b5c3d9; font-size: 14px; }
.titan .section { font-size: 17px; font-weight: 700; }
.titan .card { background-image: none; background-color: #151f39;
 border: 1px solid #364065; border-radius: 16px; padding: 20px;
 box-shadow: none; }
.titan .card:hover { background-color: #27304e; border-color: #9889ee; }
.titan .card:focus { outline: 2px solid #8ee5f2; outline-offset: -3px; }
.titan .card-title { font-size: 16px; font-weight: 700; }
.titan .notice { background-color: #18213c; border: 1px solid #2e3d60; border-radius: 14px; padding: 18px; }
.titan .icon-well { background-image: linear-gradient(145deg, #253653, #182643); border: 1px solid #45577d; border-radius: 16px; padding: 9px; }
.titan .nav { background-image: none; background-color: transparent;
 border: none; box-shadow: none; padding: 10px 12px; border-radius: 8px; }
.titan .nav:checked { background-color: #30274f; }
.titan .nav:hover { background-color: #1d2743; }
.titan .card, .titan .icon-well, .titan .nav { transition: background-color 110ms ease-out, border-color 110ms ease-out, box-shadow 130ms ease-out; }
.titan .card:hover { box-shadow: 0 3px 8px alpha(#000000, 0.32); }
.titan .card:hover .icon-well { border-color: #aaa0f5; }
.titan .card:active { background-color: #313058; box-shadow: inset 0 1px 4px alpha(#000000, 0.40); }
.titan .nav:checked:hover { background-color: #3b365d; }
.titan .facts { background-color: #17213c; border-radius: 12px; padding: 18px; }
"""

THEMES_FILE = Path(__file__).resolve().with_name("themes.json")
THEME_STATE = (Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state")))
               / "titanos/appearance-current.json")
_COLOR = re.compile(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?\Z")


def file_identity(path):
    stat = path.stat()
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


@lru_cache(maxsize=4)
def theme_catalog(path, identity):
    return json.loads(path.read_text(encoding="utf-8"))["themes"]


@lru_cache(maxsize=8)
def theme_choice(path, identity):
    return json.loads(path.read_text(encoding="utf-8"))["theme"]


def selected_theme() -> dict | None:
    """Cache unchanged files, still detect atomic replacement and missed events."""
    try:
        catalog = theme_catalog(THEMES_FILE, file_identity(THEMES_FILE))
        try:
            selected = theme_choice(THEME_STATE, file_identity(THEME_STATE))
        except FileNotFoundError:
            selected = "original"
        return next((theme for theme in catalog if theme["id"] == selected), None)
    except (OSError, KeyError, TypeError, ValueError, StopIteration):
        return None


def theme_overlay(theme: dict | None) -> bytes:
    """Retain existing art/layout; coordinate its window with the active theme."""
    if theme is None:
        return b""
    for key in ("bg", "surface", "panel", "dock", "fg", "muted", "accent", "accent2"):
        if not isinstance(theme.get(key), str) or not _COLOR.fullmatch(theme[key]):
            return b""
    return f"""
window.titan {{ background-color: {theme['bg']}; color: {theme['fg']}; }}
.titan label {{ color: {theme['fg']}; }}
.titan .sidebar {{ background-image: linear-gradient(145deg, {theme['panel']}, {theme['bg']}); }}
.titan .brand, .titan .hero, .titan .section, .titan .card-title {{ color: {theme['fg']}; }}
.titan .muted {{ color: {theme['muted']}; }}
.titan .eyebrow {{ color: {theme['accent']}; }}
.titan .card {{ background-color: {theme['surface']};
  border-color: {theme['accent2']}; }}
.titan .card:hover {{ background-color: {theme['dock']};
  border-color: {theme['accent']}; }}
.titan .card:active {{ background-color: {theme['panel']}; }}
.titan .notice, .titan .facts {{ background-color: {theme['surface']};
  border-color: {theme['accent2']}; }}
.titan .icon-well {{ background-image: none; background-color: {theme['dock']};
  border-color: {theme['accent2']}; }}
.titan .nav:checked {{ background-color: {theme['dock']}; }}
.titan .nav:hover {{ background-color: {theme['surface']}; }}
.titan .card:hover .icon-well {{ border-color: {theme['accent']}; }}
""".encode("utf-8")

def text(value: str, style: str = "", wrap: bool = True) -> Gtk.Label:
    widget = Gtk.Label(label=value, xalign=0)
    widget.set_line_wrap(wrap)
    widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    if style:
        widget.get_style_context().add_class(style)
    return widget

def box(spacing: int = 12) -> Gtk.Box:
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)

def release() -> str:
    try:
        for line in Path("/etc/titanos-release").read_text().splitlines():
            if line.startswith("VERSION="):
                return line.split("=", 1)[1].strip('"')
    except OSError:
        pass
    return "Development"

def is_live_session() -> bool:
    """Only the live installer has temporary-session warnings/actions."""
    if Path("/run/live/medium").exists():
        return True
    try:
        return "boot=live" in Path("/proc/cmdline").read_text().split()
    except OSError:
        return False

def welcome_geometry(screen_width: int, screen_height: int) -> tuple[int, int, int, int, bool]:
    """Return a window that fits the current logical GTK monitor geometry.

    At GDK_SCALE=2, screen sizes are logical, not physical pixels. The cards
    become one column on narrow screens, rather than stretching/clipping an
    immovable two-column layout. Never force a window larger than the screen.
    """
    sw, sh = max(320, screen_width), max(280, screen_height)
    compact = sw < 900
    width = min(1040, max(520, sw - 72), sw - 8)
    height = min(680, max(320, sh - 70), sh - 8)
    return width, height, min(width, 540 if compact else 680), min(
        height, 310 if compact else 460), compact


class Welcome(Gtk.Window):
    def __init__(self) -> None:
        super().__init__(title="TitanOS • Welcome")
        self.get_style_context().add_class("titan")
        screen = Gdk.Screen.get_default()
        # Respect logical dimensions at 1×/2×, including compact 1366×768
        # screens where GTK 2× leaves under 700 logical pixels of width.
        width, height, min_width, min_height, self._compact = welcome_geometry(
            screen.get_width(), screen.get_height())
        self.columns = 1 if self._compact else 2
        self.set_default_size(width, height)
        self.set_size_request(min_width, min_height)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.connect("destroy", Gtk.main_quit)
        self._theme_provider = Gtk.CssProvider()
        self._selected_theme = selected_theme()
        self._theme_provider.load_from_data(CSS + theme_overlay(self._selected_theme))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), self._theme_provider,
            # User-level gtk.css is regenerated by TitanOS Appearance and may
            # reload a frame behind a fast theme change. Keep the Welcome
            # overlay authoritative for its own .titan widgets only.
            Gtk.STYLE_PROVIDER_PRIORITY_USER + 1)
        self.connect("destroy", lambda _win: Gtk.StyleContext.remove_provider_for_screen(
            screen, self._theme_provider))
        # Focus refresh remains a fallback when file monitoring is unavailable.
        # The file observer also updates the UI immediately after atomic saves.
        self.connect("focus-in-event", self.refresh_theme)
        self._theme_monitor = None
        self._setup_theme_observer()
        # FileMonitor can silently miss atomic renames in overloaded live
        # guests. One tiny, per-window periodic state check guarantees that
        # the visible Welcome palette eventually catches the selected theme.
        self._theme_poll_source = GLib.timeout_add_seconds(2, self._poll_theme)
        self.connect("destroy", self._dispose_theme_observer)
        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.add(root)
        side = box(6 if self._compact else 12)
        side.set_size_request(145 if self._compact else 180, -1)
        side.get_style_context().add_class("sidebar")
        root.pack_start(side, False, False, 0)
        logo = Gtk.Image.new_from_icon_name("titanos", Gtk.IconSize.DIALOG)
        logo.set_pixel_size(36 if self._compact else 48)
        logo.set_halign(Gtk.Align.START)
        side.pack_start(logo, False, False, 0)
        side.pack_start(text("TitanOS", "brand"), False, False, 0)
        side.pack_start(text("Powered by Abhiram R Ajay", "muted"), False, False, 0)
        side.pack_start(Gtk.Separator(), False, False, 12)
        self.stack = Gtk.Stack()
        # Respect reduced motion explicitly, even if a GTK implementation
        # would otherwise animate crossfades. Listen for runtime changes.
        self._gtk_settings = Gtk.Settings.get_default()
        self._motion_handler = self._gtk_settings.connect(
            "notify::gtk-enable-animations", self._update_motion)
        self.connect("destroy", lambda *_: self._gtk_settings.disconnect(self._motion_handler))
        self._update_motion()
        root.pack_start(self.stack, True, True, 0)
        # Keep first paint fast: don't instantiate the entire installed-app
        # catalog until Applications is opened. Never hide the featured apps.
        self._apps_catalog_loaded = False
        self._apps_reload_source = 0
        self.buttons = {}
        self._selecting = False
        self._page_builders = {}
        self._page_scrolls = {}
        for name, title, builder in (
            ("start", "Get started", self.start_page),
            ("apps", "Applications", self.apps_page),
            ("personalize", "Make it yours", self.personalize_page),
            ("system", "Your system", self.system_page),
        ):
            scroll = Gtk.ScrolledWindow()
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            self._page_builders[name] = builder
            self._page_scrolls[name] = scroll
            self.stack.add_named(scroll, name)
            button = Gtk.ToggleButton(label=title)
            button.get_style_context().add_class("nav")
            button.connect("clicked", self.select_page, name)
            side.pack_start(button, False, False, 0)
            self.buttons[name] = button
        # Do not build or rasterize dozens of hidden cards at first paint.
        self._ensure_page("start")
        self.buttons["start"].set_active(True)
        self.stack.set_visible_child_name("start")
        # Installed packages can change while Welcome stays open. Observe
        # supported GIO app metadata changes, without background polling.
        self._app_info_monitor = None
        self._app_info_handler = 0
        try:
            self._app_info_monitor = Gio.AppInfoMonitor.get()
            self._app_info_handler = self._app_info_monitor.connect(
                "changed", self._app_info_changed)
        except (AttributeError, GLib.Error):
            self._app_info_monitor = None
        self.connect("destroy", self._dispose_app_info_monitor)
        if not self._compact:
            side.pack_end(text("Debian foundation\nTitanOS " + release(), "muted"),
                          False, False, 0)

    def _ensure_page(self, name):
        builder = self._page_builders.get(name)
        if builder is not None:
            page = builder()
            self._page_scrolls[name].add(page)
            self._page_builders.pop(name)
            page.show_all()

    def _update_motion(self, *_args) -> None:
        enabled = bool(self._gtk_settings.get_property("gtk-enable-animations"))
        self.stack.set_transition_type(
            Gtk.StackTransitionType.CROSSFADE if enabled else
            Gtk.StackTransitionType.NONE)
        self.stack.set_transition_duration(120 if enabled else 0)

    def _setup_theme_observer(self) -> None:
        """Refresh on atomic Appearance saves, without polling or app restart."""
        try:
            THEME_STATE.parent.mkdir(parents=True, exist_ok=True)
            directory = Gio.File.new_for_path(str(THEME_STATE.parent))
            self._theme_monitor = directory.monitor_directory(
                Gio.FileMonitorFlags.NONE, None)
            self._theme_monitor.connect("changed", self._on_theme_changed)
        except (OSError, GLib.Error):
            # A read-only or unsupported home still supports focus refresh.
            self._theme_monitor = None

    def _dispose_theme_observer(self, *_args) -> None:
        if self._theme_poll_source:
            GLib.source_remove(self._theme_poll_source)
            self._theme_poll_source = 0
        if self._theme_monitor is not None:
            self._theme_monitor.cancel()
            self._theme_monitor = None

    def _app_info_changed(self, *_args) -> None:
        # A package install/uninstall should appear next time this panel is
        # used, even if Welcome has remained open throughout the operation.
        if self._apps_catalog_loaded and not self._apps_reload_source:
            self._apps_reload_source = GLib.timeout_add(250, self._reload_apps_catalog)

    def _reload_apps_catalog(self) -> bool:
        self._apps_reload_source = 0
        self._apps_catalog_loaded = False
        self._load_apps_catalog()
        return False

    def _dispose_app_info_monitor(self, *_args) -> None:
        if self._apps_reload_source:
            GLib.source_remove(self._apps_reload_source)
            self._apps_reload_source = 0
        if self._app_info_monitor is not None and self._app_info_handler:
            self._app_info_monitor.disconnect(self._app_info_handler)
            self._app_info_handler = 0
        self._app_info_monitor = None

    def _poll_theme(self) -> bool:
        # refresh_theme only reloads CSS if the actual saved theme changed.
        # No repeated animation, per-frame timer, or full-desktop relayout.
        self.refresh_theme()
        return GLib.SOURCE_CONTINUE

    def _on_theme_changed(self, _monitor, file, other_file, _event) -> None:
        target = THEME_STATE.name
        if file.get_basename() == target or (
                other_file is not None and other_file.get_basename() == target):
            GLib.idle_add(self.refresh_theme)

    def refresh_theme(self, *_args) -> bool:
        theme = selected_theme()
        old_id = self._selected_theme["id"] if self._selected_theme else None
        new_id = theme["id"] if theme else None
        if new_id != old_id:
            self._theme_provider.load_from_data(CSS + theme_overlay(theme))
            self._selected_theme = theme
        return False

    def select_page(self, button: Gtk.ToggleButton, name: str) -> None:
        if self._selecting:
            return
        self._selecting = True
        try:
            self._ensure_page(name)
            self.stack.set_visible_child_name(name)
            if name == "apps":
                self._load_apps_catalog()
            for key, other in self.buttons.items():
                other.set_active(key == name)
        finally:
            self._selecting = False

    def launch(self, argv: list[str]) -> None:
        # A slow hardware/DBus probe must not stall GTK's input or frame clock.
        if not argv:
            return
        if argv[0] in ("nm-connection-editor", "blueman-manager"):
            tool = "nmcli" if argv[0] == "nm-connection-editor" else "bluetoothctl"
            if shutil.which(tool):
                def probe():
                    missing = False
                    try:
                        args = ([tool, "-t", "-f", "TYPE", "device", "status"]
                                if tool == "nmcli" else [tool, "list"])
                        result = subprocess.run(args, capture_output=True, text=True,
                                                timeout=3, check=False)
                        if result.returncode == 0:
                            missing = not any((line.strip() == "wifi" if tool == "nmcli"
                                               else line.startswith("Controller "))
                                              for line in result.stdout.splitlines())
                    except (OSError, subprocess.TimeoutExpired, ValueError):
                        pass
                    GLib.idle_add(self._finish_hardware_launch, argv, tool, missing)
                threading.Thread(target=probe, daemon=True).start()
                return
        self._open_application(argv)

    def _finish_hardware_launch(self, argv, tool, missing):
        if not self.get_visible():
            return GLib.SOURCE_REMOVE
        if missing:
            dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                message_type=Gtk.MessageType.INFO, buttons=Gtk.ButtonsType.CLOSE,
                text=("No Wi-Fi adapter found in this session" if tool == "nmcli"
                      else "No Bluetooth controller detected"))
            dialog.format_secondary_text(
                "A virtual machine may not expose the physical wireless adapter. "
                "On real hardware, check the wireless switch, driver and firmware.")
            dialog.run()
            dialog.destroy()
            if tool == "bluetoothctl":
                return GLib.SOURCE_REMOVE
        self._open_application(argv)
        return GLib.SOURCE_REMOVE

    def _open_application(self, argv):
        try:
            subprocess.Popen(argv, start_new_session=True)
        except (OSError, ValueError) as exc:
            dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                text="This application could not be opened")
            dialog.format_secondary_text(str(exc))
            dialog.run()
            dialog.destroy()

    def page(self, eyebrow: str, title: str, subtitle: str) -> Gtk.Box:
        page = box(18)
        page.set_border_width(30)
        page.pack_start(text(eyebrow, "eyebrow"), False, False, 0)
        page.pack_start(text(title, "hero"), False, False, 0)
        page.pack_start(text(subtitle, "muted"), False, False, 0)
        return page

    def cards(self, entries: list[tuple]) -> Gtk.Grid:
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        grid.set_column_homogeneous(True)
        for index, (title, description, icon, argv) in enumerate(entries):
            button = Gtk.Button()
            button.get_style_context().add_class("card")
            content = box(8)
            image = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.DIALOG)
            image.set_pixel_size(54)
            icon_well = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            icon_well.get_style_context().add_class("icon-well")
            icon_well.set_halign(Gtk.Align.START)
            icon_well.pack_start(image, False, False, 0)
            content.pack_start(icon_well, False, False, 0)
            content.pack_start(text(title, "card-title"), False, False, 0)
            desc = text(description, "muted")
            desc.set_max_width_chars(32)
            content.pack_start(desc, False, False, 0)
            button.add(content)
            button.search_terms = " ".join((title, description, argv[0])).casefold()
            button.get_accessible().set_name(title)
            button.set_hexpand(True)
            button.set_tooltip_text(description)
            if shutil.which(argv[0]):
                button.connect("clicked", lambda _button, cmd=argv: self.launch(cmd))
            else:
                button.set_sensitive(False)
                button.set_tooltip_text("Not installed in this build")
            grid.attach(button, index % self.columns, index // self.columns, 1, 1)
        return grid

    def start_page(self) -> Gtk.Box:
        page = self.page("WELCOME ABOARD", "Your universe. Your rules.",
            "A calm desktop for the things you want to create, discover and make your own.")
        page.pack_start(self.cards([
            ("Your files", "Browse, organize and create.", "system-file-manager", ["thunar"]),
            ("Explore the web", "Open Firefox ESR.", "web-browser", ["firefox-esr"]),
            ("Open a terminal", "The full power of Linux.", "utilities-terminal", ["xfce4-terminal"]),
            ("Desktop guide", "Shortcuts and useful desktop tips.", "help-browser",
             ["xdg-open", "/usr/share/doc/titanos/guide.html"]),
        ]), False, False, 4)
        notice = box(5)
        notice.get_style_context().add_class("notice")
        if is_live_session():
            notice_title = "You are trying the live edition."
            notice_description = ("Changes in this live session are temporary. "
                "Save important files to a separate drive before ending the session. "
                "The installer is experimental; only install to a disposable virtual disk during testing.")
        else:
            notice_title = "Welcome to your installed TitanOS desktop."
            notice_description = ("Your files and settings are stored on your installed disk. "
                "Explore the desktop, make it your own and keep backups of important work. "
                "TitanOS 0.4 Alpha is experimental and not yet recommended for daily use.")
        notice.pack_start(text(notice_title, "card-title"), False, False, 0)
        notice.pack_start(text(notice_description, "muted"), False, False, 0)
        page.pack_start(notice, False, False, 0)
        return page

    def installed_app_cards(self, applications=None) -> tuple[Gtk.Grid, list[Gtk.Button]]:
        """Discover real desktop entries, honoring hidden/NoDisplay settings.

        Gio launches installed desktop IDs through their native launchers.
        No shell evaluation, invented commands, duplicate desktop IDs, or
        replacement of the existing Xfce application finder is involved.
        """
        grid = Gtk.Grid(column_spacing=12, row_spacing=12)
        grid.set_column_homogeneous(True)
        cards = []
        seen = set()
        applications = sorted(Gio.AppInfo.get_all() if applications is None else applications,
                              key=lambda info: (info.get_display_name() or "").casefold())
        for info in applications:
            desktop_id = info.get_id() or ""
            title = (info.get_display_name() or "").strip()
            if not title or not info.should_show() or (desktop_id and desktop_id in seen):
                continue
            if desktop_id:
                seen.add(desktop_id)
            description = (info.get_description() or "Installed application").strip()
            categories = info.get_categories() if hasattr(info, "get_categories") else ""
            button = Gtk.Button()
            button.get_style_context().add_class("card")
            content = box(8)
            icon = info.get_icon()
            image = (Gtk.Image.new_from_gicon(icon, Gtk.IconSize.DIALOG)
                     if icon is not None else
                     Gtk.Image.new_from_icon_name("application-x-executable",
                                                   Gtk.IconSize.DIALOG))
            image.set_pixel_size(54)
            well = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            well.get_style_context().add_class("icon-well")
            well.set_halign(Gtk.Align.START)
            well.pack_start(image, False, False, 0)
            content.pack_start(well, False, False, 0)
            content.pack_start(text(title, "card-title"), False, False, 0)
            description_widget = text(description, "muted")
            description_widget.set_max_width_chars(32)
            content.pack_start(description_widget, False, False, 0)
            button.add(content)
            button.search_terms = " ".join(
                (title, description, desktop_id, categories or "")).casefold()
            button.get_accessible().set_name(title)
            button.set_hexpand(True)
            button.set_tooltip_text(description)
            def open_native(_button, app=info):
                try:
                    app.launch([], None)
                except (GLib.Error, OSError) as exc:
                    dialog = Gtk.MessageDialog(
                        transient_for=self, modal=True,
                        message_type=Gtk.MessageType.ERROR,
                        buttons=Gtk.ButtonsType.CLOSE,
                        text="This installed application could not be opened")
                    dialog.format_secondary_text(str(exc))
                    dialog.run()
                    dialog.destroy()
            button.connect("clicked", open_native)
            grid.attach(button, len(cards) % self.columns,
                        len(cards) // self.columns, 1, 1)
            cards.append(button)
        return grid, cards

    def apps_page(self) -> Gtk.Box:
        page = self.page(
            "MISSION CONTROL", "Everything within reach.",
            "Useful applications that are actually installed on your TitanOS system.")
        search = Gtk.SearchEntry()
        search.set_placeholder_text("Search applications")
        search.get_accessible().set_name("Search applications")
        page.pack_start(search, False, False, 0)
        grid = self.cards([
            ("Software Center", "Browse installed apps and Debian packages.", "titanos-software", ["python3", "/usr/local/share/titanos/software_center.py"]),
            ("Files", "Explore, organize and manage drives.", "system-file-manager", ["thunar"]),
            ("Web Browser", "Browse securely with Firefox ESR.", "web-browser", ["firefox-esr"]),
            ("Text Editor", "Write notes, documents and code.", "org.xfce.mousepad", ["mousepad"]),
            ("Terminal", "Developer commands and the Linux shell.", "utilities-terminal", ["xfce4-terminal"]),
            ("Application Finder", "Search all installed applications.", "org.xfce.appfinder", ["xfce4-appfinder"]),
            ("Task Manager", "Inspect running programs and memory.", "utilities-system-monitor", ["xfce4-taskmanager"]),
            ("Media Player", "Watch videos and play music.", "multimedia-video-player", ["parole"]),
            ("Image Viewer", "Browse photos and collections.", "image-x-generic", ["ristretto"]),
            ("Calculator", "Fast and scientific calculations.", "accessories-calculator", ["galculator"]),
            ("Calendar", "View dates and plan your day.", "x-office-calendar", ["gsimplecal"]),
            ("Screenshot", "Capture part or all of your screen.", "preferences-desktop-display", ["xfce4-screenshooter"]),
            ("Archive Manager", "Browse and extract archive files.", "system-file-manager", ["file-roller"]),
            ("System Settings", "Display, sound and appearance.", "preferences-system", ["xfce4-settings-manager"]),
        ])
        page.pack_start(text("FEATURED APPLICATIONS", "section"), False, False, 0)
        page.pack_start(grid, False, False, 0)
        page.pack_start(text("ALL INSTALLED APPLICATIONS", "section"), False, False, 0)
        catalog_host = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        page.pack_start(catalog_host, False, False, 0)
        empty = text("No matching applications. Try another name or activity.", "muted")
        empty.set_no_show_all(True)
        page.pack_start(empty, False, False, 0)
        featured_cards = list(reversed(grid.get_children()))
        card_groups = [(grid, featured_cards)]
        displayed = {grid: featured_cards}

        def load_catalog():
            if self._apps_catalog_loaded:
                return
            # The old catalog is released only after a requested reload;
            # featured launcher cards and the search field stay unchanged.
            for child in catalog_host.get_children():
                catalog_host.remove(child)
            for previous_grid, _cards in card_groups[1:]:
                displayed.pop(previous_grid, None)
            del card_groups[1:]
            installed_grid, installed_cards = self.installed_app_cards()
            catalog_host.pack_start(installed_grid, False, False, 0)
            card_groups.append((installed_grid, installed_cards))
            displayed[installed_grid] = installed_cards
            self._apps_catalog_loaded = True
            catalog_host.show_all()
            filter_apps(search)

        self._load_apps_catalog = load_catalog
        self._apps_search_entry = search

        def filter_apps(entry):
            terms = entry.get_text().casefold().split()
            found = 0
            for target_grid, candidates in card_groups:
                matches = [card for card in candidates
                           if all(term in card.search_terms for term in terms)]
                # Repacking dozens of GTK widgets for an unchanged search
                # is expensive under software-rendered QEMU guests.
                if displayed.get(target_grid) != matches:
                    for card in target_grid.get_children():
                        target_grid.remove(card)
                    for index, card in enumerate(matches):
                        target_grid.attach(card, index % self.columns,
                                           index // self.columns, 1, 1)
                        card.show_all()
                    displayed[target_grid] = matches
                found += len(matches)
            empty.set_visible(not found)

        def open_match(entry):
            for target_grid, candidates in card_groups:
                for card in candidates:
                    if card.get_parent() is target_grid and card.get_sensitive():
                        card.clicked()
                        return

        search.connect("changed", filter_apps)
        search.connect("activate", open_match)
        if is_live_session():
            notice = box(6)
            notice.get_style_context().add_class("notice")
            notice.pack_start(text("Live edition — applications and changes may not persist after reboot.", "muted"),
                              False, False, 0)
            page.pack_start(notice, False, False, 2)
        return page

    def personalize_page(self) -> Gtk.Box:
        page = self.page("ORBITAL CONTROL", "Make it yours.",
                         "Fine-tune the look and feel. Your preferences are yours to keep.")
        page.pack_start(self.cards([
            ("TitanOS Appearance", "Six coordinated themes, including Titan Original, with safe rollback.", "preferences-desktop-theme", ["/usr/bin/python3", "/usr/local/share/titanos/appearance.py"]),
            ("Appearance", "Themes, icons and fonts.", "preferences-desktop-theme", ["xfce4-appearance-settings"]),
            ("Software", "Browse installed apps and Debian packages.", "titanos-software", ["python3", "/usr/local/share/titanos/software_center.py"]),
            ("Cosmic Canvas", "Original space wallpapers and your own images.", "titanos-cosmic-wallpapers", ["/usr/bin/python3", "/usr/local/share/titanos/cosmic_wallpapers.py"]),
            ("Wallpaper settings", "Scaling and desktop display settings.", "preferences-desktop-wallpaper", ["xfdesktop-settings"]),
            ("Display", "Resolution and monitors.", "preferences-desktop-display", ["xfce4-display-settings"]),
            ("Display diagnostics", "Inspect renderer, scaling and compositor safely.", "preferences-desktop-display", ["xfce4-terminal", "--hold", "--execute", "/bin/sh", "/usr/local/share/titanos/diagnose-display.sh"]),
            ("Sound", "Outputs, inputs and volume.", "multimedia-volume-control", ["pavucontrol"]),
            ("Wi-Fi and internet", "Manage wired and wireless connections.", "network-wireless", ["nm-connection-editor"]),
            ("Bluetooth", "Pair headphones, mice and other devices.", "blueman", ["blueman-manager"]),
            ("Performance", "Processes, CPU and memory.", "utilities-system-monitor", ["xfce4-taskmanager"]),
            ("All settings", "Everything in one place.", "preferences-system", ["xfce4-settings-manager"]),
        ]), False, False, 0)
        return page

    def system_page(self) -> Gtk.Box:
        page = self.page("SYSTEM TELEMETRY", "Know your system.",
                         "Information read from this running session.")
        facts = Gtk.Grid(column_spacing=20, row_spacing=16)
        facts.get_style_context().add_class("facts")
        memory = "Unavailable"
        try:
            for line in Path("/proc/meminfo").read_text().splitlines():
                if line.startswith("MemTotal:"):
                    memory = f"{int(line.split()[1]) / 1048576:.1f} GiB"
        except (OSError, ValueError):
            pass
        values = [("Edition", "TitanOS " + release()), ("Original identity", "Abhi's OS"),
                  ("Foundation", "Debian GNU/Linux 13"),
                  ("Kernel", platform.release()), ("Architecture", platform.machine()),
                  ("Guest memory", memory), ("Session", os.environ.get("XDG_CURRENT_DESKTOP", "Unknown"))]
        for row, (name, value) in enumerate(values):
            facts.attach(text(name, "muted"), 0, row, 1, 1)
            label = text(value)
            label.set_selectable(True)
            label.set_max_width_chars(38)
            facts.attach(label, 1, row, 1, 1)
        page.pack_start(facts, False, False, 0)
        actions = [
            ("Cosmic Canvas", "Choose your universe and your own imagery.", "titanos-cosmic-wallpapers", ["/usr/bin/python3", "/usr/local/share/titanos/cosmic_wallpapers.py"]),
        ]
        if is_live_session():
            actions.insert(0, ("Installer Lab", "Only for one disposable QEMU virtual disk.", "titanos", ["/usr/bin/python3", "/usr/local/share/titanos/installer_lab.py"]))
        page.pack_start(self.cards(actions), False, False, 8)
        page.pack_start(text("Built with Debian, Linux, Xfce and open-source software. This is an independent experimental distribution.", "muted"), False, False, 0)
        page.pack_start(text("A virtual machine using software emulation can be much slower than native hardware. VM speed alone does not measure desktop performance.", "muted"), False, False, 0)
        return page

if __name__ == "__main__":
    state = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
    if "--first-run" in sys.argv:
        if (state / "welcome-seen").exists():
            raise SystemExit(0)
    window = Welcome()
    window.show_all()
    if "--first-run" in sys.argv:
        try:
            state.mkdir(parents=True, exist_ok=True)
            (state / "welcome-seen").touch()
        except OSError:
            pass
    Gtk.main()
