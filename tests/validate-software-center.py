#!/usr/bin/env python3
"""Safe TitanOS Software tests. No PackageKit calls, installs or network access."""
from __future__ import annotations

import ast
import importlib.util
import os
from pathlib import Path
from unittest.mock import patch
import subprocess

ROOT = Path(__file__).resolve().parents[1]
# Match the real installed XFCE desktop and local Debian build-root PATH.
os.environ["XDG_CURRENT_DESKTOP"] = "XFCE"
os.environ["PATH"] = str(ROOT / "chroot/usr/bin") + os.pathsep + os.environ.get("PATH", "")
SRC = ROOT / "config/includes.chroot/usr/local/share/titanos/software_center.py"
code = SRC.read_text()
ast.parse(code)
assert 'subprocess.Popen(["gnome-software"]' in code
assert '["pkcon", "install", "-y", package]' in code
assert "PACKAGE_NAME.fullmatch(package)" in code
assert "Gtk.MessageDialog(" in code
assert "threading.Thread" in code
assert "capture_output=True" in code
assert "shell=True" not in code
assert "sudo" not in code and "pkexec" not in code
assert "--autoupdate" not in code
assert "Gtk.main()" in code
assert "Gtk.SearchEntry()" in code
assert ".titan-store row.store-row" in code and "background: #131f3b" in code
assert "glyph.set_pixel_size(34)" in code

entry = (ROOT / "config/includes.chroot/usr/share/applications/titanos-software.desktop").read_text()
assert "Exec=python3 /usr/local/share/titanos/software_center.py" in entry
assert "TryExec=python3" in entry
assert "Icon=titanos-software" in entry
welcome = (ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py").read_text()
assert welcome.count('["python3", "/usr/local/share/titanos/software_center.py"]') >= 2
shortcuts = (ROOT / "config/includes.chroot/usr/local/share/titanos/apply-desktop.sh").read_text()
assert "'/commands/custom/<Super>a' string 'python3 /usr/local/share/titanos/software_center.py'" in shortcuts

# Real Gtk runtime tests run under WSLg with the project build-root gi imports.
try:
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, GLib
except (ImportError, ValueError) as exc:
    print(f"PASS: software center syntax, safe package commands, explicit consent and launchers (GTK runtime unavailable here: {exc})")
    raise SystemExit(0)

spec = importlib.util.spec_from_file_location("titan_software", SRC)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
assert module.PACKAGE_NAME.fullmatch("galculator")
for unsafe in ("../foo", "-rf", "a;id", "a b", "", "X"):
    assert module.PACKAGE_NAME.fullmatch(unsafe) is None

fake = subprocess.CompletedProcess(
    args=["apt-cache"], returncode=0,
    stdout="mousepad - GTK text editor\nmousepad-plugins - extra plugin\n"
           "other-package - do not show\n"
           "-unsafe - bad package\n", stderr=""
)
with patch.object(module.subprocess, "run", return_value=fake) as mocked:
    results = module.local_search("mousepad")
    assert results == [("mousepad", "GTK text editor"),
                       ("mousepad-plugins", "extra plugin")]
    assert mocked.call_args.args[0][:3] == ["apt-cache", "search", "--names-only"]
    assert mocked.call_args.kwargs["timeout"] <= 15
    assert mocked.call_args.kwargs["check"] is False

gtk_ready = Gtk.init_check([])[0]
if not gtk_ready:
    print("PASS: software center package search and parsing (no GTK DISPLAY)")
    raise SystemExit(0)
window = module.SoftwareCenter()
window.show_all()
while Gtk.events_pending():
    Gtk.main_iteration_do(False)
assert window.get_title() == "TitanOS · Software"
assert window.mode == "installed"
assert window.get_size()[0] >= 540
assert len(window.list.get_children()) > 0
window.switch("packages")
assert window.mode == "packages"
window.search.set_text("mo")
while Gtk.events_pending():
    Gtk.main_iteration_do(False)
# A fake search result tests row actions WITHOUT calling PackageKit.
window.search_generation += 1
window.show_packages(window.search_generation, "mo", [("mousepad", "GTK text editor")], None)
assert len(window.list.get_children()) == 1
window.disconnect_by_func(Gtk.main_quit)
window.destroy()
while Gtk.events_pending():
    Gtk.main_iteration_do(False)
print("PASS: TitanOS Software renders native GTK, installed apps, local searches, launcher and no implicit installs")
