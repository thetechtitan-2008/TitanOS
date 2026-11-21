#!/usr/bin/env python3
"""Validate the actual Welcome GTK3 app follows all five TitanOS palettes.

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
from gi.repository import GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py"
spec = importlib.util.spec_from_file_location("titanos_welcome_theme_runtime", SOURCE)
welcome = importlib.util.module_from_spec(spec)
spec.loader.exec_module(welcome)

catalog = json.loads((SOURCE.parent / "themes.json").read_text())["themes"]

with tempfile.TemporaryDirectory(prefix="titan-welcome-themes-") as temp:
    welcome.THEME_STATE = Path(temp) / "appearance-current.json"
    assert welcome.selected_theme() is None
    assert welcome.theme_overlay(None) == b""
    for theme in catalog:
        welcome.THEME_STATE.write_text(json.dumps({"theme": theme["id"]}))
        actual = welcome.selected_theme()
        assert actual["id"] == theme["id"]
        css = welcome.theme_overlay(actual)
        assert theme["bg"].encode() in css and theme["fg"].encode() in css
        parser = Gtk.CssProvider()
        parser.load_from_data(welcome.CSS + css)

    # A live first boot begins with no saved premium theme. The appearance
    # file is CREATED on the first selection, not merely modified.
    welcome.THEME_STATE.unlink(missing_ok=True)
    window = welcome.Welcome()
    window.show_all()
    assert window._selected_theme is None
    assert window._theme_monitor is not None
    gtk_settings = Gtk.Settings.get_default()
    original_motion = gtk_settings.get_property("gtk-enable-animations")
    try:
        gtk_settings.set_property("gtk-enable-animations", False)
        assert window.stack.get_transition_type() == Gtk.StackTransitionType.NONE
        assert window.stack.get_transition_duration() == 0
        gtk_settings.set_property("gtk-enable-animations", True)
        assert window.stack.get_transition_type() == Gtk.StackTransitionType.CROSSFADE
        assert window.stack.get_transition_duration() == 190
    finally:
        gtk_settings.set_property("gtk-enable-animations", original_motion)

    def replace_theme(theme_id):
        # Mirror the Appearance app's atomic tempfile + os.replace save.
        temporary = Path(temp) / "appearance-current.tmp"
        temporary.write_text(json.dumps({"theme": theme_id}))
        os.replace(temporary, welcome.THEME_STATE)

    def changed_to(theme_id):
        for _ in range(150):
            while GLib.MainContext.default().pending():
                GLib.MainContext.default().iteration(False)
            current = window._selected_theme
            if (current["id"] if current else None) == theme_id:
                return True
            time.sleep(.015)
        return False

    replace_theme("pearl")
    assert changed_to("pearl"), "Welcome missed first-time premium theme creation"
    replace_theme("imperial")
    assert changed_to("imperial"), "Welcome did not react to Appearance atomic save"
    replace_theme("cosmos")
    assert changed_to("cosmos"), "Welcome did not react to second theme switch"
    replace_theme("unknown")
    assert changed_to(None), "Unknown theme must restore safe Cosmos defaults"
    assert window.refresh_theme() is False
    # The test never starts Gtk.main; disconnect the normal quit callback
    # before destroying a standalone widget to avoid Gtk-CRITICAL warnings.
    window.disconnect_by_func(Gtk.main_quit)
    window.destroy()
    assert window._theme_monitor is None, "GTK file observer must close with Welcome"

print("PASS: Welcome GTK runtime parses five palettes, observes atomic theme saves and enforces reduced motion")
