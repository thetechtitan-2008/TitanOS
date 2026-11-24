#!/usr/bin/env python3
"""No-host-write tests for TitanOS premium themes, persistence and rollback."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
spec = importlib.util.spec_from_file_location("titan_appearance", SOURCE)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
assert set(app.THEME_BY_ID) == {"original", "cosmos", "pearl", "aurora", "imperial", "obsidian"}
assert not app.validate_assets(), app.validate_assets()
assert app.THEMES[0]["id"] == "original"
assert len(app.THEMES) == 6
# Real 4K TCG exposed out-of-order desktop repaints. Refresh must queue
# per-user generations without running blocking desktop commands on the UI path.
with tempfile.TemporaryDirectory() as refresh_temp:
    old_state = app.STATE
    app.STATE = Path(refresh_temp) / "state"
    try:
        with mock.patch.object(app, "run", side_effect=AssertionError("Blocking desktop refresh")):
            with mock.patch.object(app.subprocess, "Popen") as launches:
                launches.side_effect = [OSError("desktop temporarily unavailable"), object()]
                app.session_refresh()
                queued = app.STATE / "appearance-refresh-request.json"
                first = json.loads(queued.read_text())["generation"]
                app.session_refresh()
                second = json.loads(queued.read_text())["generation"]
                assert first != second
                assert len(launches.call_args_list) == 2
                assert all(Path(c.args[0][-1]).name == "refresh-desktop.py"
                           and c.kwargs.get("start_new_session") is True
                           for c in launches.call_args_list)
    finally:
        app.STATE = old_state
for theme in app.THEMES:
    wp, wm = app.asset_locations(theme)
    if theme["id"] == "original":
        assert wp.name == "cinematic-blackhole.png"
        assert wp.read_bytes()[:8] == bytes.fromhex("89504e470d0a1a0a")
        assert hashlib.sha256(wp.read_bytes()).hexdigest() == (
            "4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d"), (
                "Titan Original wallpaper must be preserved without changes")
    else:
        assert wp.suffix == ".png"
        image = ET.parse(wp.with_suffix(".svg")).getroot()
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
    assert app.current_theme_id() == "original"
    app.CSS_PATH.parent.mkdir(parents=True)
    original_css = "window { border-color: #123456; }\n"
    app.CSS_PATH.write_text(original_css)
    gnome_scheme = {"value": "prefer-dark"}
    properties = {
        ("xsettings", "/Net/ThemeName"): "Arc-Dark",
        ("xsettings", "/Net/IconThemeName"): "Titan-Cosmos",
        ("xfwm4", "/general/theme"): "Titan-Cosmos",
        ("xfwm4", "/general/workspace_count"): "3",
        ("xfwm4", "/general/use_compositing"): "false",
    }

    def fake_run(args, required=True):
        if args[0] == "gsettings":
            if args[1] == "get":
                return subprocess.CompletedProcess(args, 0, "'" + gnome_scheme["value"] + "'\n", "")
            if args[1] == "set":
                gnome_scheme["value"] = args[-1]
                return subprocess.CompletedProcess(args, 0, "", "")
            raise AssertionError("Unexpected gsettings command")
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
    # The motion toggle is opt-in, per-user, and independent of all themes.
    assert app.animations_enabled()
    app.set_animations(False)
    assert not app.animations_enabled()
    assert properties[("xsettings", "/Gtk/EnableAnimations")] == "false"
    app.set_animations(True)
    assert app.animations_enabled()
    assert app.display_scale() == 1
    app.set_display_scale(2)
    assert app.display_scale() == 2
    assert properties[("xsettings", "/Gdk/WindowScalingFactor")] == "2"
    try:
        app.set_display_scale(3)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid fractional/oversize GTK scaling accepted")
    assert json.loads((app.STATE / "scale-preference.json").read_text())["scale"] == 2
    assert json.loads((app.STATE / "motion-preference.json").read_text())["enabled"] is True

    # Native Xfwm4 profile writes are opt-in, compositor-safe and atomic.
    app.set_window_effects("minimal")
    assert properties[("xfwm4", "/general/show_frame_shadow")] == "false"
    assert app.current_window_effects() == "minimal"
    app.set_window_effects("balanced")
    assert properties[("xfwm4", "/general/show_frame_shadow")] == "true"
    assert properties[("xfwm4", "/general/show_popup_shadow")] == "true"
    assert properties[("xfwm4", "/general/shadow_opacity")] == "44"
    assert properties[("xfwm4", "/general/use_compositing")] == "false"
    effect_before = (app.STATE / "window-effects.json").read_text()
    original_write_effect = app.atomic_write
    def fail_effect_save(path, content):
        if path.name == "window-effects.json":
            raise OSError("simulated effects save failure")
        return original_write_effect(path, content)
    app.atomic_write = fail_effect_save
    try:
        try:
            app.set_window_effects("minimal")
        except OSError as exc:
            assert "simulated effects save failure" in str(exc)
        else:
            raise AssertionError("Effects must rollback if profile save fails")
    finally:
        app.atomic_write = original_write_effect
    assert properties[("xfwm4", "/general/show_frame_shadow")] == "true"
    assert properties[("xfwm4", "/general/shadow_opacity")] == "44"
    assert (app.STATE / "window-effects.json").read_text() == effect_before
    # Performance regression: every changed setting must be read ONCE for
    # transactional rollback, not read a second time just to decide whether
    # an xfconf property needs --create. Reapplying a theme is a no-op at
    # the xfconf subprocess layer, even with multi-workspace backgrounds.
    observed = []
    saved_run = app.run
    def traced_run(args, required=True):
        observed.append(tuple(args))
        return saved_run(args, required=required)
    app.run = traced_run
    try:
        app.apply_theme("aurora")
        xfreads = [(args[args.index("-c") + 1], args[args.index("-p") + 1])
                   for args in observed if args[0] == "xfconf-query" and "-s" not in args and "-r" not in args]
        xfwrites = {(args[args.index("-c") + 1], args[args.index("-p") + 1])
                    for args in observed if args[0] == "xfconf-query" and "-s" in args}
        for key in xfwrites:
            assert xfreads.count(key) == 1, ("duplicate xfconf read", key)
        assert len(xfwrites) >= 12, "exercise several real wallpaper slots"
        print(f"PASS: optimized theme uses {len(xfreads)} Xfconf read calls for {len(xfwrites)} changed properties")
        observed.clear()
        app.apply_theme("aurora")
        assert not any(args[0] == "xfconf-query" and "-s" in args for args in observed), (
            "Repeated identical theme should not rewrite any Xfconf property")
    finally:
        app.run = saved_run
    assert app.display_scale() == 2, "Theme switching must not reset HiDPI"
    assert properties[("xsettings", "/Gtk/EnableAnimations")] == "true"
    assert app.current_theme() == "Titan Aurora"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Aurora"
    assert properties[("xfwm4", "/general/use_compositing")] == "false", "Theme changes must preserve the GPU-safe compositor preference"
    assert properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace0/image-style")] == "5"
    assert "titan-aurora.png" in properties[("xfce4-desktop", "/backdrop/screen0/monitor0/last-image")]
    assert "titan-aurora.png" in properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace2/last-image")], "Additional Xfce workspaces must match the selected theme"
    assert properties[("xfwm4", "/general/workspace_count")] == "3", "Never change user's workspace count"
    assert app.CSS_PATH.read_text().startswith(original_css.rstrip())
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1

    app.apply_theme("pearl")
    assert properties[("xsettings", "/Net/ThemeName")] == "Arc"
    assert properties[("xsettings", "/Net/IconThemeName")] == "Titan-Pearl"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Pearl"
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1
    assert app.CSS_PATH.read_text().count(app.END) == 1
    assert "Titan Pearl" == app.current_theme()
    assert gnome_scheme["value"] == "prefer-light", "Light GTK4 apps should match Titan Pearl"
    app.rollback()
    assert gnome_scheme["value"] == "prefer-dark", "Rollback must restore previous GTK4 choice"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Aurora"
    assert properties[("xsettings", "/Net/ThemeName")] == "Arc-Dark"
    assert "titan-aurora.png" in properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace1/last-image")]
    assert app.CSS_PATH.read_text().count(app.BEGIN) == 1
    assert app.current_theme() == "Titan Aurora", "Rollback must restore the previous theme label"

    # An interrupted theme change must leave both rollback and current-theme
    # checkpoints intact, instead of corrupting the last successful choice.
    old_gnome = gnome_scheme["value"]
    old_css = app.CSS_PATH.read_text()
    old_current = (app.STATE / "appearance-current.json").read_text()
    old_rollback = (app.STATE / "appearance-rollback.json").read_text()
    original_write = app.atomic_write
    def fail_during_switch(path, content):
        if path.name == "appearance-current.json" and "Titan Imperial" in content:
            raise OSError("simulated write failure")
        return original_write(path, content)
    app.atomic_write = fail_during_switch
    try:
        try:
            app.apply_theme("imperial")
        except OSError as exc:
            assert "simulated write failure" in str(exc)
        else:
            raise AssertionError("Expected intentional theme write failure")
    finally:
        app.atomic_write = original_write
    assert app.CSS_PATH.read_text() == old_css
    assert gnome_scheme["value"] == old_gnome, "Failed transaction must restore GTK4 color scheme"
    assert (app.STATE / "appearance-current.json").read_text() == old_current
    assert (app.STATE / "appearance-rollback.json").read_text() == old_rollback
    assert app.current_theme() == "Titan Aurora"
    assert properties[("xfwm4", "/general/theme")] == "Titan-Aurora"
    assert properties[("xfwm4", "/general/use_compositing")] == "false"

    # Exercise every variant through the real switch implementation, with only
    # XRandR/xfconf subprocesses mocked; no real user settings are changed.
    for variant in ("obsidian", "imperial", "cosmos", "original"):
        app.apply_theme(variant)
        assert app.current_theme() == app.THEME_BY_ID[variant]["name"]
        assert properties[("xfwm4", "/general/theme")] == ("Titan-Cosmos" if variant == "original" else "Titan-" + variant.title())
        image = properties[("xfce4-desktop", "/backdrop/screen0/monitorVirtual-1/workspace0/last-image")]
        assert Path(image).name == ("cinematic-blackhole.png" if variant == "original" else "titan-" + variant + ".png")
        assert app.CSS_PATH.read_text().count(app.BEGIN) == 1
        assert properties[("xfwm4", "/general/use_compositing")] == "false"

    # Absent, malformed and excessively high workspace counts must not
    # trigger an unbounded number of Xfconf writes on an unstable guest.
    properties.pop(("xfwm4", "/general/workspace_count"))
    assert list(app.workspace_indices()) == [0, 1]
    properties[("xfwm4", "/general/workspace_count")] = "not-a-number"
    assert list(app.workspace_indices()) == [0, 1]
    properties[("xfwm4", "/general/workspace_count")] = "9999"
    assert list(app.workspace_indices()) == [0, 1]
    properties[("xfwm4", "/general/workspace_count")] = "4"
    assert list(app.workspace_indices()) == [0, 1, 2, 3]

    # GNOME/GTK4 tooling is optional on installations with only Xfce.
    # The core theme must still apply if that schema is unavailable.
    base_run = app.run
    def no_gsettings(args, required=True):
        if args[0] == "gsettings":
            return subprocess.CompletedProcess(args, 1, "", "schema unavailable")
        return base_run(args, required=required)
    app.run = no_gsettings
    try:
        app.apply_theme("pearl")
        assert app.current_theme() == "Titan Pearl"
        assert properties[("xfwm4", "/general/theme")] == "Titan-Pearl"
    finally:
        app.run = base_run

    # Reproduces an actual cloud-QEMU Pearl failure: xrandr --query timed
    # out after 8 seconds while the previous Aurora theme was visible.
    # A recent same-session XRandR snapshot allows theme selection without
    # trusting arbitrary or stale cached monitor names.
    assert app.display_outputs() == ("0", ["Virtual-1"])
    display_snapshot = app.STATE / "display-outputs-last-good.json"
    assert display_snapshot.is_file()
    normal_run = app.run
    def stalled_xrandr(args, required=True):
        if args[:2] == ["xrandr", "--query"]:
            raise subprocess.TimeoutExpired(args, 8)
        return normal_run(args, required=required)
    app.run = stalled_xrandr
    try:
        app.apply_theme("cosmos")
        assert app.current_theme() == "Titan Cosmos"
        assert properties[("xfce4-desktop",
            "/backdrop/screen0/monitorVirtual-1/workspace0/last-image")].endswith(
                "titan-cosmos.png")
        # Invalid cached output names, unrelated DISPLAY and expired entries
        # are never used as xfconf property paths.
        original_snapshot = display_snapshot.read_text()
        data = json.loads(original_snapshot)
        data["monitors"] = ["../unsafe/monitor"]
        display_snapshot.write_text(json.dumps(data))
        assert app._cached_display_outputs() is None
        display_snapshot.write_text(original_snapshot)
        with mock.patch.dict("os.environ", {"DISPLAY": "other-desktop"}):
            assert app._cached_display_outputs() is None
        import os
        import time
        os.utime(display_snapshot, (time.time() - 1800, time.time() - 1800))
        assert app._cached_display_outputs() is None
        try:
            app.display_outputs()
        except RuntimeError as exc:
            assert "no recent monitor snapshot" in str(exc)
        else:
            raise AssertionError("Missing/stale XRandR data must not be trusted")
    finally:
        app.run = normal_run

print("PASS: six themes, durable rollback, safe XRandR timeout recovery and cached-output rejection (mocked Xfce)")
