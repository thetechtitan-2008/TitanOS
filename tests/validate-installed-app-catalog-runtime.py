#!/usr/bin/env python3
"""Check TitanOS catalog against real Debian .desktop entries, never launch them."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# In WSL source QA, the actual packages and their TryExec executables live
# under the built Debian chroot, not in the minimal WSL host. Discovery runs
# against those real installed desktop files without launching a single app.
os.environ["PATH"] = str(ROOT / "chroot/usr/bin") + os.pathsep + os.environ.get("PATH", "")
os.environ["XDG_CURRENT_DESKTOP"] = "XFCE"

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, Gtk

SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py"
spec = importlib.util.spec_from_file_location("titanos_catalog_runtime", SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

entries = Gio.AppInfo.get_all()
visible = [app for app in entries if app.should_show() and app.get_display_name()]
ids = {info.get_id() for info in visible if info.get_id()}
assert len(ids) >= 20, f"Expected actual installed Debian apps, found {len(ids)}"
# Absolute Exec paths inside the build root (e.g. Firefox's /usr/lib)
# are not visible in the WSL host; Gio may exclude those in this *source*
# harness. Installed ISO integration and the App Hub manifest are separate.
assert any("thunar" in (name or "").casefold() for name in ids), (
    "Expected native file manager desktop entry", sorted(ids))

window = module.Welcome()
grid, cards = window.installed_app_cards(entries)
assert len(cards) == len(ids), (len(cards), len(ids))
assert all(card.get_parent() is grid and card.get_sensitive() for card in cards)
assert any("application" in card.search_terms for card in cards)
assert all(card.get_accessible().get_name() for card in cards)
# Some apps intentionally inherit the supported icon theme; no thumbnail,
# fake launch command, or direct package operation is performed here.
window.disconnect_by_func(Gtk.main_quit)
window.destroy()
print(f"PASS: {len(cards)} real visible installed app launchers; Gio desktop IDs, search and native launch affordances.")
