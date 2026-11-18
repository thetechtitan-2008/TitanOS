#!/usr/bin/env python3
"""Check GTK3 CSS used by TitanOS apps without starting a graphical session.

This catches the invalid font-weight issue that previously prevented
Cosmic Canvas from launching despite passing Python syntax checks.
"""
from __future__ import annotations

import ast
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos"

for filename in ("welcome.py", "cosmic_wallpapers.py"):
    file = SOURCE / filename
    tree = ast.parse(file.read_text(encoding="utf-8"), filename=str(file))
    raw_css = None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            if any(isinstance(target, ast.Name) and target.id == "CSS" for target in node.targets):
                raw_css = ast.literal_eval(node.value)
                break
    assert raw_css is not None, f"Missing CSS in {filename}"
    css = raw_css.encode("utf-8") if isinstance(raw_css, str) else raw_css
    provider = Gtk.CssProvider()
    try:
        provider.load_from_data(css)
    except GLib.Error as exc:
        raise AssertionError(f"Invalid GTK3 CSS in {filename}: {exc}") from exc
    print(f"PASS GTK3 CSS: {filename}")
print("PASS: native TitanOS GTK3 stylesheets validated")
