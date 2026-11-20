#!/usr/bin/env python3
"""No-host-write tests for TitanOS premium themes, persistence and rollback."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
spec = importlib.util.spec_from_file_location("titan_appearance", SOURCE)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
assert len(app.THEMES) == 5
assert not app.validate_assets(), app.validate_assets()
for theme in app.THEMES:
    wp, wm = app.asset_locations(theme)
    image = ET.parse(wp).getroot()
    assert image.get("width") == "3840" and image.get("height") == "2160"
    assert (wm / "themerc").is_file()
    icons = list(wm.glob("*.png"))
    assert len(icons) >= 47, (theme["id"], len(icons))
assert app.managed_css("custom rule {}\n", app.palette_css(app.THEMES[0])).count(app.BEGIN) == 1
try:
    app.managed_css("broken " + app.BEGIN, "foo")
except RuntimeError:
    pass
else:
    raise AssertionError("Must not clobber malformed user stylesheet")

with tempfile.TemporaryDirectory() as temp:
    temp = Path(temp)
    app.CSS_PATH = temp / "gtk-3.0/gtk.css"
    app.STATE = temp / "state/titanos"
    app.CSS_PATH.parent.mkdir(parents=True)
    original_css = "window { border-color: #123456; }\n"
    app.CSS_PATH.write_text(original_css)
    properties = {
        ("xsettings", "/Net/ThemeName"): "Arc-Dark",
        ("xsettings", "/Net/IconThemeName"): "Titan-Cosmos",
        ("xfwm4", "/general/theme"): "Titan-Cosmos",
    }

    def fake_run(args, required=True):
        if args[0] == "xrandr":
            return subprocess.CompletedProcess(args, 0,
                "Screen 0: minimum 320 x 200, current 1536 x 864\n"
                "Virtual-1 connected 1536x864+0+0\n", "")
        if args[0] == "xfconf-query":
            channel = args[args.index("-c") + 1]
            key = args[args.index("-p") + 1]
            index = (channel, key)
            if "-s" in args:
                properties[index] = args[args.index("-s") + 1]
                return subprocess.CompletedProcess(args, 0, "", "")
            if "-r" in args:
                properties.pop(index, None)
                return subprocess.CompletedProcess(args, 0, "", "")
            if index in properties:
                return subprocess.CompletedProcess(args, 0, properties[index] + "\n", "")
            return subprocess.CompletedProcess(args, 1, "", "not found")
        raise AssertionError("Unexpected command in isolated theme test: " + repr(args))

    app.run = fake_run
    app.session_refresh = lambda: None
    app.apply_theme("aurora")
    assert app.current_theme() == "Titan Aurora"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Aurora"
    assert properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace0/image-style")] == "5"
    assert "titan-aurora.svg" in properties[("xfce4-desktop", "/backdrop/screen0/monitor0/last-image")]
    assert app.CSS_PATH.read_text().startswith(original_css.rstrip())
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1

    app.apply_theme("pearl")
    assert properties[("xsettings", "/Net/ThemeName")] == "Arc"
    assert properties[("xsettings", "/Net/IconThemeName")] == "Papirus"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Pearl"
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1
    assert app.CSS_PATH.read_text().count(app.END) == 1
    assert "Titan Pearl" == app.current_theme()
    app.rollback()
    assert properties[("xfwm4", "/general/theme")] == "Titan-Aurora"
    assert properties[("xsettings", "/Net/ThemeName")] == "Arc-Dark"
    assert "titan-aurora.svg" in properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace1/last-image")]
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1

print("PASS: 5 window/wallpaper sets, 4K assets, theme apply, GTK styles and rollback (mocked Xfce)")
