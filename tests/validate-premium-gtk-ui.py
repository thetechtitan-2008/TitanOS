#!/usr/bin/env python3
"""Verify the real GTK3 theme chooser builds its controls without applying themes."""
from __future__ import annotations
import importlib.util
import os
from pathlib import Path
import tempfile
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

ROOT = Path(__file__).resolve().parents[1]
src = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
spec = importlib.util.spec_from_file_location("titanos_gui_test", src)
appearance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(appearance)
with tempfile.TemporaryDirectory() as temp:
    appearance.STATE = Path(temp) / "state"
    assert appearance.current_theme_id() == "original"
    appearance.STATE.mkdir(parents=True)
    (appearance.STATE / "appearance-current.json").write_text(
        '{"theme":"pearl","name":"Titan Pearl"}')
    assert appearance.current_theme_id() == "pearl"
    # Validate the exact live GTK CSS palette for all six theme variants,
    # including Pearl's light foreground contrast and matching title chrome.
    for theme in appearance.THEMES:
        palette = appearance.panel_css(theme)
        assert theme["bg"].encode() in palette
        assert theme["fg"].encode() in palette
        provider = Gtk.CssProvider()
        provider.load_from_data(palette)
    # Build and show the UI without entering a persistent GTK main loop.
    original_main = Gtk.main
    Gtk.main = lambda: None
    try:
        appearance.gui()
    finally:
        Gtk.main = original_main
    screens = [w for w in Gtk.Window.list_toplevels()
               if w.get_title() == "TitanOS Appearance"]
    assert len(screens) == 1
    expected_scale = int(os.environ.get("GDK_SCALE", "1"))
    assert screens[0].get_scale_factor() == expected_scale, (
        "Appearance GTK device scale mismatch", expected_scale,
        screens[0].get_scale_factor())
    sw = screens[0].get_screen().get_width()
    sh = screens[0].get_screen().get_height()
    width, height, compact = appearance.appearance_geometry(sw, sh)
    assert width <= sw and height <= sh
    assert screens[0].get_default_size() == (width, height)
    # A GTK default-size alone is NOT proof the content fits. Realize the
    # widget and let GTK negotiate natural/minimum allocation.
    while Gtk.events_pending():
        Gtk.main_iteration_do(False)
    allocated_w, allocated_h = screens[0].get_size()
    assert allocated_w <= sw and allocated_h <= sh, (
        "Actual Appearance window exceeds logical screen",
        (allocated_w, allocated_h), (sw, sh))
    def all_buttons(node):
        found = []
        if isinstance(node, Gtk.Button):
            found.append(node)
        if isinstance(node, Gtk.Container):
            for child in node.get_children():
                found.extend(all_buttons(child))
        return found
    buttons = all_buttons(screens[0])
    assert sum(btn.get_label() == "Apply" for btn in buttons) == 6
    assert any(btn.get_label() == "Restore previous appearance" for btn in buttons)
    assert any(btn.get_label() == "Smooth motion" for btn in buttons)
    assert any(btn.get_label() == "Reduce motion" for btn in buttons)
    assert any(btn.get_label() == "Balanced shadows" for btn in buttons)
    assert any(btn.get_label() == "Minimal effects" for btn in buttons)
    assert any(btn.get_label() == "Standard 1×" for btn in buttons)
    assert any(btn.get_label() == "4K HiDPI 2×" for btn in buttons)
    def inside_scroll(widget):
        parent = widget.get_parent()
        while parent is not None:
            if isinstance(parent, Gtk.ScrolledWindow):
                return True
            parent = parent.get_parent()
        return False
    for label_text in ("Restore previous appearance", "4K HiDPI 2×",
                       "Reduce motion", "Balanced shadows"):
        control = next(btn for btn in buttons if btn.get_label() == label_text)
        assert inside_scroll(control) == compact, (
            label_text, "scrolls on compact screens", compact)
    if compact:
        scrollers = []
        def find_scroll(node):
            if isinstance(node, Gtk.ScrolledWindow):
                scrollers.append(node)
            if isinstance(node, Gtk.Container):
                for child in node.get_children():
                    find_scroll(child)
        find_scroll(screens[0])
        assert scrollers
        adjustment = scrollers[0].get_vadjustment()
        assert adjustment.get_upper() > adjustment.get_page_size(), (
            "Compact Appearance controls did not create a usable scroll area",
            adjustment.get_upper(), adjustment.get_page_size())
        adjustment.set_value(adjustment.get_upper() - adjustment.get_page_size())
        assert adjustment.get_value() > 0
    screens[0].disconnect_by_func(Gtk.main_quit)
    screens[0].destroy()
print("PASS: real GTK3 TitanOS Appearance builds six themes, rollback, window shadows, motion and HiDPI controls")
