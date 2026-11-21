#!/usr/bin/env python3
"""Durable TitanOS preferences across actual fresh Appearance CLI processes.

All settings binaries are temporary stubs; NO real Xfce, GNOME or user files
are modified. This verifies cross-process persistence, NOT an installed
QCOW2 reboot, hardware/driver support or a real desktop session.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
PYTHON = Path(sys.executable).resolve()
STUB = r'''
import json, os, sys
from pathlib import Path
root = Path(os.environ["TEST_TITANOS_SANDBOX"])
store = root / ("xfconf.json" if sys.argv[0].endswith("xfconf-query") else "gnome.json")
data = json.loads(store.read_text())
args = sys.argv[1:]
if sys.argv[0].endswith("xfconf-query"):
    channel = args[args.index("-c")+1]
    key = args[args.index("-p")+1]
    ident = channel + "|" + key
    if "-r" in args:
        data.pop(ident, None)
    elif "-s" in args:
        data[ident] = args[args.index("-s")+1]
    elif ident in data:
        print(data[ident])
    else:
        sys.exit(1)
elif sys.argv[0].endswith("gsettings"):
    if args[0] == "get":
        print("'" + data["color-scheme"] + "'")
    elif args[0] == "set":
        data["color-scheme"] = args[-1]
    else:
        sys.exit(1)
store.write_text(json.dumps(data, sort_keys=True))
'''

with tempfile.TemporaryDirectory(prefix="titanos-persistence-test-") as scratch:
    root = Path(scratch)
    bin_dir = root / "bin"
    bin_dir.mkdir()
    for binary in ("xfconf-query", "gsettings"):
        wrapper = bin_dir / binary
        wrapper.write_text(f"#!{PYTHON}\n" + STUB)
        wrapper.chmod(0o700)
    for binary in ("xfdesktop", "xfce4-panel"):
        wrapper = bin_dir / binary
        wrapper.write_text("#!/bin/sh\nexit 0\n")
        wrapper.chmod(0o700)
    xrandr = bin_dir / "xrandr"
    xrandr.write_text("#!/bin/sh\n"
                      "printf 'Screen 0: minimum 320 x 200, current 1920 x 1080\\n"
                      "Virtual-1 connected 1920x1080+0+0\\n"
                      "HDMI-1 connected 1920x1080+1920+0\\n'\n")
    xrandr.chmod(0o700)
    xfconf = {
        "xsettings|/Gtk/EnableAnimations": "false",
        "xsettings|/Gdk/WindowScalingFactor": "2",
        "xfwm4|/general/workspace_count": "3",
        "xfwm4|/general/use_compositing": "false",
    }
    (root / "xfconf.json").write_text(json.dumps(xfconf))
    (root / "gnome.json").write_text('{"color-scheme":"prefer-dark"}')
    env = dict(os.environ, HOME=str(root), XDG_STATE_HOME=str(root / "state"),
               XDG_CONFIG_HOME=str(root / "config"),
               TEST_TITANOS_SANDBOX=str(root),
               PATH=str(bin_dir) + os.pathsep + os.environ["PATH"])
    def launch(*args):
        result = subprocess.run([str(PYTHON), str(APP), *args],
                                capture_output=True, text=True, env=env, timeout=50)
        assert result.returncode == 0, (args, result.stdout, result.stderr)
    def settings():
        return json.loads((root / "xfconf.json").read_text())
    def current():
        return json.loads((root / "state/titanos/appearance-current.json").read_text())
    def gnome():
        return json.loads((root / "gnome.json").read_text())["color-scheme"]

    launch("--apply", "pearl")
    assert current()["theme"] == "pearl"
    assert gnome() == "prefer-light"
    props = settings()
    assert props["xsettings|/Gdk/WindowScalingFactor"] == "2"
    assert props["xsettings|/Gtk/EnableAnimations"] == "false"
    # Supported CLI commands use exactly the same safe per-user path as
    # the GUI buttons. No fragile direct xfconf --create launcher strings.
    launch("--scale", "1")
    assert settings()["xsettings|/Gdk/WindowScalingFactor"] == "1"
    launch("--scale", "2")
    assert settings()["xsettings|/Gdk/WindowScalingFactor"] == "2"
    launch("--motion", "smooth")
    assert settings()["xsettings|/Gtk/EnableAnimations"] == "true"
    launch("--motion", "reduced")
    assert settings()["xsettings|/Gtk/EnableAnimations"] == "false"
    launch("--effects", "minimal")
    assert settings()["xfwm4|/general/show_frame_shadow"] == "false"
    launch("--effects", "balanced")
    assert settings()["xfwm4|/general/show_frame_shadow"] == "true"
    assert settings()["xfwm4|/general/show_popup_shadow"] == "true"
    assert settings()["xfwm4|/general/shadow_opacity"] == "44"
    assert settings()["xfwm4|/general/use_compositing"] == "false"
    invalid = subprocess.run([str(PYTHON), str(APP), "--scale", "3"],
                             capture_output=True, text=True, env=env, timeout=10)
    assert invalid.returncode != 0, "Invalid scaling must not be accepted"
    assert current()["theme"] == "pearl"
    for monitor in ("Virtual-1", "HDMI-1"):
        for workspace in range(3):
            key = f"xfce4-desktop|/backdrop/screen0/monitor{monitor}/workspace{workspace}/last-image"
            assert props[key].endswith("titan-pearl.svg"), key

    # A completely new Python process reads and replaces the same saved home.
    launch("--apply", "imperial")
    assert current()["theme"] == "imperial"
    assert gnome() == "prefer-dark"
    assert settings()["xfwm4|/general/theme"] == "Titan-Imperial"
    assert settings()["xsettings|/Gdk/WindowScalingFactor"] == "2"

    # And a third fresh process recovers the previous real saved checkpoint.
    launch("--restore")
    assert current()["theme"] == "pearl"
    assert gnome() == "prefer-light"
    assert settings()["xfwm4|/general/theme"] == "Titan-Pearl"
    assert settings()["xsettings|/Gdk/WindowScalingFactor"] == "2"
    assert settings()["xsettings|/Gtk/EnableAnimations"] == "false"
    assert settings()["xfwm4|/general/use_compositing"] == "false"
    css = (root / "config/gtk-3.0/gtk.css").read_text()
    assert css.count("/* BEGIN TITANOS MANAGED PALETTE */") == 1

    # Simulate a newly started Xfce process that has lost part of its settings.
    # A fresh Appearance --sync must repair EXPLICIT TitanOS selections without
    # changing unrelated compositor policy or overwriting rollback history.
    rollback_file = root / "state/titanos/appearance-rollback.json"
    rollback_before = rollback_file.read_text()
    props = settings()
    for key in list(props):
        if (key.startswith("xfce4-desktop|/backdrop/") or
                key in ("xfwm4|/general/theme", "xsettings|/Net/ThemeName",
                        "xsettings|/Net/IconThemeName", "xsettings|/Gtk/EnableAnimations",
                        "xsettings|/Gdk/WindowScalingFactor",
                        "xfwm4|/general/show_frame_shadow",
                        "xfwm4|/general/shadow_opacity")):
            del props[key]
    (root / "xfconf.json").write_text(json.dumps(props))
    (root / "gnome.json").write_text('{"color-scheme":"prefer-dark"}')
    (root / "config/gtk-3.0/gtk.css").write_text("/* Existing user stylesheet */\n")
    launch("--sync")
    props = settings()
    assert props["xfwm4|/general/theme"] == "Titan-Pearl"
    assert props["xsettings|/Net/ThemeName"] == "Arc"
    assert props["xsettings|/Gdk/WindowScalingFactor"] == "2"
    assert props["xsettings|/Gtk/EnableAnimations"] == "false"
    assert props["xfwm4|/general/show_frame_shadow"] == "true"
    assert props["xfwm4|/general/shadow_opacity"] == "44"
    assert props["xfwm4|/general/use_compositing"] == "false"
    assert props["xfce4-desktop|/backdrop/screen0/monitorHDMI-1/workspace2/last-image"].endswith("titan-pearl.svg")
    assert gnome() == "prefer-light"
    assert rollback_file.read_text() == rollback_before, "Login sync overwrote theme rollback!"
    css = (root / "config/gtk-3.0/gtk.css").read_text()
    assert "Existing user stylesheet" in css
    assert css.count("/* BEGIN TITANOS MANAGED PALETTE */") == 1

    baseline = ((root / "xfconf.json").read_bytes(),
                (root / "gnome.json").read_bytes(),
                (root / "config/gtk-3.0/gtk.css").read_bytes(),
                rollback_file.read_bytes())
    launch("--sync")
    assert baseline == ((root / "xfconf.json").read_bytes(),
                        (root / "gnome.json").read_bytes(),
                        (root / "config/gtk-3.0/gtk.css").read_bytes(),
                        rollback_file.read_bytes()), "Repeated login rewrote preferences"

    print("PASS: themes and Xfwm effects persist across fresh processes; login sync"
          " repairs saved 2x HiDPI/reduced motion without compositor changes, is"
          " idempotent and preserves rollback/user CSS")
