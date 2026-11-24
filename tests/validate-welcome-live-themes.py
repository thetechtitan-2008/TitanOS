#!/usr/bin/env python3
"""Validate the actual Welcome GTK3 app follows all six TitanOS palettes.

Runs against a temporary fake XDG state in WSLg, not an installed user's files.
No QEMU, storage, desktop environment or other application is modified.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py"
spec = importlib.util.spec_from_file_location("titanos_welcome_theme_runtime", SOURCE)
welcome = importlib.util.module_from_spec(spec)
spec.loader.exec_module(welcome)

catalog = json.loads((SOURCE.parent / "themes.json").read_text())["themes"]

# Logical geometry must fit compact monitors, including 1366×768 at 2×
# (683×384 logical pixels); full 4K at 2× remains two-column.
for sw, sh, expected_compact in (
    (1920, 1080, False), (960, 540, False),
    (683, 384, True), (640, 480, True),
):
    w, h, minw, minh, compact = welcome.welcome_geometry(sw, sh)
    assert w <= sw and h <= sh, (sw, sh, w, h)
    assert 0 < minw <= w and 0 < minh <= h
    assert compact == expected_compact
assert welcome.welcome_geometry(1920, 1080)[:2] == (1040, 680)

with tempfile.TemporaryDirectory(prefix="titan-welcome-themes-") as temp:
    welcome.THEME_STATE = Path(temp) / "appearance-current.json"
    assert welcome.selected_theme()["id"] == "original"
    assert welcome.theme_overlay(None) == b""
    for theme in catalog:
        welcome.THEME_STATE.write_text(json.dumps({"theme": theme["id"]}))
        actual = welcome.selected_theme()
        assert actual["id"] == theme["id"]
        css = welcome.theme_overlay(actual)
        assert theme["bg"].encode() in css and theme["fg"].encode() in css
        parser = Gtk.CssProvider()
        parser.load_from_data(welcome.CSS + css)

    # A new profile starts with Titan Original until the first selection.
    # The appearance file is CREATED on selection, not merely modified.
    welcome.THEME_STATE.unlink(missing_ok=True)
    native_discoveries = []
    original_cards = welcome.Welcome.installed_app_cards

    def track_native_catalog(self, applications=None):
        if applications is None:
            native_discoveries.append(True)
        return original_cards(self, applications)

    welcome.Welcome.installed_app_cards = track_native_catalog
    # Simulate a stale GTK USER-priority style file during a theme switch.
    # Welcome's live palette must win for .titan widgets even if GTK hasn't
    # finished reloading the Appearance-managed gtk.css stylesheet.
    stale = Gtk.CssProvider()
    stale.load_from_data(b".titan .card { background-color: #ff00ff; }")
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), stale, Gtk.STYLE_PROVIDER_PRIORITY_USER)
    window = welcome.Welcome()
    window.show_all()
    assert window._selected_theme["id"] == "original"
    assert not window._apps_catalog_loaded and not native_discoveries, (
        "Welcome first paint must not build all installed app cards")
    assert set(window._page_builders) == {"apps","personalize","system"}
    for name in window._page_builders:
        assert not window._page_scrolls[name].get_children()
    before = welcome.theme_catalog.cache_info().misses
    for _ in range(15):
        assert welcome.selected_theme()["id"] == "original"
    assert welcome.theme_catalog.cache_info().misses == before
    assert welcome.theme_catalog.cache_info().hits > 0
    window.select_page(window.buttons["apps"], "apps")
    assert window._apps_catalog_loaded and len(native_discoveries) == 1
    assert "apps" not in window._page_builders
    built_apps = window._page_scrolls["apps"].get_child()
    window.select_page(window.buttons["apps"], "apps")
    assert len(native_discoveries) == 1, "Repeated Apps selection must reuse catalog"
    assert window._page_scrolls["apps"].get_child() is built_apps
    for section in ("personalize","system"):
        window.select_page(window.buttons[section],section)
        assert section not in window._page_builders
        assert window._page_scrolls[section].get_child() is not None
    window.select_page(window.buttons["apps"],"apps")
    window._apps_search_entry.set_text("nonexistent-titanos-application")
    window._apps_search_entry.set_text("")
    # A package-install metadata notification reloads the real catalog,
    # without polling, losing search state or re-running at first paint.
    window._app_info_changed()
    for _ in range(80):
        while GLib.MainContext.default().pending():
            GLib.MainContext.default().iteration(False)
        if len(native_discoveries) == 2:
            break
        time.sleep(.01)
    assert len(native_discoveries) == 2, "GIO app changes must refresh the catalog"
    class TestAppInfo:
        def __init__(self, shown=True):
            self.shown = shown
        def should_show(self):
            return self.shown
        def get_id(self):
            return "titanos-test.desktop"
        def get_display_name(self):
            return "TitanOS Test Application"
        def get_description(self):
            return "Discoverable native application"
        def get_categories(self):
            return "Utility;"
        def get_icon(self):
            return Gio.ThemedIcon.new("system-file-manager")
    native_grid, native_cards = window.installed_app_cards(
        [TestAppInfo(), TestAppInfo(), TestAppInfo(shown=False)])
    assert len(native_cards) == 1, "Installed desktop IDs must be deduplicated"
    assert native_cards[0].get_parent() is native_grid
    assert "utility" in native_cards[0].search_terms
    assert native_cards[0].get_sensitive(), "Visible installed applications must be launchable"
    expected_scale = int(os.environ.get("GDK_SCALE", "1"))
    assert window.get_scale_factor() == expected_scale, (
        "Welcome GTK device-pixel scale does not match requested HiDPI",
        expected_scale, window.get_scale_factor())
    assert window._theme_monitor is not None
    gtk_settings = Gtk.Settings.get_default()
    original_motion = gtk_settings.get_property("gtk-enable-animations")
    try:
        gtk_settings.set_property("gtk-enable-animations", False)
        assert window.stack.get_transition_type() == Gtk.StackTransitionType.NONE
        assert window.stack.get_transition_duration() == 0
        gtk_settings.set_property("gtk-enable-animations", True)
        assert window.stack.get_transition_type() == Gtk.StackTransitionType.CROSSFADE
        assert window.stack.get_transition_duration() == 120
    finally:
        gtk_settings.set_property("gtk-enable-animations", original_motion)

    def replace_theme(theme_id):
        # Mirror the Appearance app's atomic tempfile + os.replace save.
        temporary = Path(temp) / "appearance-current.tmp"
        temporary.write_text(json.dumps({"theme": theme_id}))
        os.replace(temporary, welcome.THEME_STATE)

    def changed_to(theme_id, loops=150):
        for _ in range(loops):
            while GLib.MainContext.default().pending():
                GLib.MainContext.default().iteration(False)
            current = window._selected_theme
            if (current["id"] if current else None) == theme_id:
                return True
            time.sleep(.015)
        return False

    # Check actual computed GTK card colors, not only a stored theme ID or
    # syntactically valid CSS. A competing user stylesheet used to leave an
    # open Welcome window visibly one theme behind in slow VM captures.
    window.select_page(window.buttons["start"], "start")
    def first_styled(widget, style_class):
        if widget.get_style_context().has_class(style_class):
            return widget
        if isinstance(widget, Gtk.Container):
            for child in widget.get_children():
                found = first_styled(child, style_class)
                if found is not None:
                    return found
        return None
    card = first_styled(window, "card")
    hero = first_styled(window, "hero")
    assert card is not None and hero is not None, (
        "Welcome missing a styled action card or readable hero heading")
    def assert_card_palette(theme_id):
        theme = next(item for item in catalog if item["id"] == theme_id)
        expected = tuple(int(theme["surface"][i:i+2], 16) for i in (1, 3, 5))
        expected_root = tuple(int(theme["bg"][i:i+2], 16) for i in (1, 3, 5))
        expected_fg = tuple(int(theme["fg"][i:i+2], 16) for i in (1, 3, 5))
        deadline = time.monotonic() + 1.5
        last = None
        last_root = None
        last_fg = None
        while time.monotonic() < deadline:
            while GLib.MainContext.default().pending():
                GLib.MainContext.default().iteration(False)
            rgba = card.get_style_context().get_background_color(Gtk.StateFlags.NORMAL)
            last = tuple(round(channel * 255) for channel in
                         (rgba.red, rgba.green, rgba.blue))
            root_rgba = window.get_style_context().get_background_color(
                Gtk.StateFlags.NORMAL)
            last_root = tuple(round(channel * 255) for channel in
                              (root_rgba.red, root_rgba.green, root_rgba.blue))
            fg_rgba = hero.get_style_context().get_color(Gtk.StateFlags.NORMAL)
            last_fg = tuple(round(channel * 255) for channel in
                            (fg_rgba.red, fg_rgba.green, fg_rgba.blue))
            if (all(abs(a - b) <= 2 for a, b in zip(last, expected)) and
                    all(abs(a - b) <= 2 for a, b in zip(last_root, expected_root)) and
                    all(abs(a - b) <= 2 for a, b in zip(last_fg, expected_fg))):
                return
            time.sleep(.02)
        raise AssertionError(
            f"Welcome {theme_id} card {last} != {expected}; "
            f"window background {last_root} != {expected_root}; "
            f"hero text {last_fg} != {expected_fg}")

    replace_theme("pearl")
    assert changed_to("pearl"), "Welcome missed first-time premium theme creation"
    assert_card_palette("pearl")
    replace_theme("imperial")
    assert changed_to("imperial"), "Welcome did not react to Appearance atomic save"
    assert_card_palette("imperial")
    replace_theme("cosmos")
    assert changed_to("cosmos"), "Welcome did not react to second theme switch"
    assert_card_palette("cosmos")
    # Cycle every shipped palette and restore Original in the SAME GTK
    # window; protect against stale card and full-window colors on fast
    # successive appearance changes rather than checking Pearl alone.
    for next_theme in ("obsidian", "aurora", "original", "pearl"):
        replace_theme(next_theme)
        assert changed_to(next_theme), f"Welcome failed to switch to {next_theme}"
        assert_card_palette(next_theme)
    replace_theme("unknown")
    assert changed_to(None), "Unknown saved theme must safely avoid applying an unsupported palette"
    assert window.refresh_theme() is False
    # Simulate a real VM where Gio FileMonitor silently drops atomic rename
    # notifications. The lightweight fallback must still resynchronize
    # the open Welcome window without losing its active page.
    assert window._theme_poll_source, "Missing periodic theme fallback"
    window._theme_monitor.cancel()
    window._theme_monitor = None
    replace_theme("pearl")
    assert changed_to("pearl", loops=400), "Welcome did not recover from a missed file-change event"
    assert_card_palette("pearl")
    # The test never starts Gtk.main; disconnect the normal quit callback
    # before destroying a standalone widget to avoid Gtk-CRITICAL warnings.
    window.disconnect_by_func(Gtk.main_quit)
    window.destroy()
    assert window._theme_monitor is None, "GTK file observer must close with Welcome"
    assert window._theme_poll_source == 0, "Theme fallback timer must stop with Welcome"
    assert window._app_info_monitor is None and not window._apps_reload_source, (
        "AppInfo observer and pending timer must disconnect with Welcome")
    welcome.Welcome.installed_app_cards = original_cards
    Gtk.StyleContext.remove_provider_for_screen(Gdk.Screen.get_default(), stale)

    # Exercise the ACTUAL single-column GTK grid on narrow 2×-style screens,
    # not only the pure geometry helper. Avoid modifying global GDK geometry.
    original_geometry = welcome.welcome_geometry
    try:
        welcome.welcome_geometry = lambda _sw, _sh: (611, 340, 540, 310, True)
        compact = welcome.Welcome()
        compact.show_all()
        assert compact.columns == 1 and compact._compact
        start_scroll = compact.stack.get_child_by_name("start")
        def find_grid(widget):
            if isinstance(widget, Gtk.Grid):
                return widget
            if isinstance(widget, Gtk.Container):
                for descendant in widget.get_children():
                    found = find_grid(descendant)
                    if found is not None:
                        return found
            return None
        card_grid = find_grid(start_scroll)
        assert card_grid is not None, "Missing compact Welcome app grid"
        assert card_grid.get_child_at(0, 0) is not None
        assert card_grid.get_child_at(0, 1) is not None
        assert card_grid.get_child_at(1, 0) is None, "Narrow layout must not show two cards side by side"
        compact.disconnect_by_func(Gtk.main_quit)
        compact.destroy()
    finally:
        welcome.welcome_geometry = original_geometry

print("PASS: Welcome GTK runtime parses six palettes, observes atomic theme saves and enforces reduced motion")
