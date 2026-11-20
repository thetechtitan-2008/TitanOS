#!/usr/bin/env python3
"""Parse TitanOS GTK3 app and desktop styles using the actual GTK3 CSS parser.

A successful file read alone does not prove the CSS is accepted by GTK. Keep
parsing-error signals fatal so invalid design edits cannot silently ship.
"""
from __future__ import annotations

import ast
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos"
DESKTOP_CSS = ROOT / "config/includes.chroot/etc/skel/.config/gtk-3.0/gtk.css"


def validate_css(name: str, css: bytes) -> None:
    provider = Gtk.CssProvider()
    errors = []

    def report_error(_provider, section, error):
        errors.append(f"{name}:{section.get_start_line() + 1}: {error.message}")

    provider.connect("parsing-error", report_error)
    try:
        provider.load_from_data(css)
    except GLib.Error as exc:
        raise AssertionError(f"Invalid GTK3 CSS in {name}: {exc}") from exc
    assert not errors, "\n".join(errors)
    print(f"PASS GTK3 CSS: {name}")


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
    validate_css(filename, css)

validate_css(str(DESKTOP_CSS.relative_to(ROOT)), DESKTOP_CSS.read_bytes())

# Parse all five *combined* user stylesheets against GTK, not just their
# generated strings. A variant must never break the original GTK desktop CSS.
import importlib.util
appearance_src = SOURCE / "appearance.py"
spec = importlib.util.spec_from_file_location("titan_appearance_css", appearance_src)
appearance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(appearance)
for variant in appearance.THEMES:
    combined = appearance.managed_css(
        DESKTOP_CSS.read_text(encoding="utf-8"), appearance.palette_css(variant)
    )
    validate_css(variant["name"], combined.encode("utf-8"))
print("PASS: native TitanOS GTK3 app and all five appearance stylesheets validated")
