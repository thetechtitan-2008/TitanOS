#!/usr/bin/env python3
"""Validate the actual Welcome GTK3 app follows all five TitanOS palettes.

Runs against a temporary fake XDG state in WSLg, not an installed user's files.
No QEMU, storage, desktop environment or other application is modified.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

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

    welcome.THEME_STATE.write_text('{"theme":"pearl"}')
    window = welcome.Welcome()
    window.show_all()
    assert window._selected_theme["id"] == "pearl"
    # Updating the state from a separate Appearance process is observed
    # on focus without unbounded polling or restarting the session.
    welcome.THEME_STATE.write_text('{"theme":"imperial"}')
    assert window.refresh_theme() is False
    assert window._selected_theme["id"] == "imperial"
    welcome.THEME_STATE.write_text('{"theme":"unknown"}')
    assert window.refresh_theme() is False
    assert window._selected_theme is None
    # The test never starts Gtk.main; disconnect the normal quit callback
    # before destroying a standalone widget to avoid Gtk-CRITICAL warnings.
    window.disconnect_by_func(Gtk.main_quit)
    window.destroy()

print("PASS: Welcome GTK runtime parses all five theme palettes and refreshes on focus")
