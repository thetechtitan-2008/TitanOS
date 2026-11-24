#!/usr/bin/env python3
"""Stage 5 static display advice and safe saved-session autostart checks.

This test uses mock XRandR replies only; never changes real display modes.
"""
import importlib.util
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
spec = importlib.util.spec_from_file_location("titanos_display_advice", SRC)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)
base_run = app.run

def for_modes(modes):
    def fake_run(args, required=True):
        if args == ["xrandr", "--query"]:
            return subprocess.CompletedProcess(args, 0, "Screen 0: current 3840 x 2160\n" + modes)
        return base_run(args, required=required)
    app.run = fake_run
    return app.display_scale_advice()

try:
    assert "2×" in for_modes("Virtual-1 connected 3840x2160+0+0\n")
    assert "1×" in for_modes("Virtual-1 connected 1920x1080+0+0\n")
    assert "Mixed-resolution" in for_modes(
        "eDP-1 connected 1920x1080+0+0\nHDMI-1 connected 3840x2160+1920+0\n")
    assert "unavailable" in for_modes("Virtual-1 disconnected\n")
finally:
    app.run = base_run

# Auto HiDPI must NEVER override an explicit user selection or other XFCE
# applications' scaling, and must never guess on mixed/missing displays.
old_xfget, old_set, old_state = app.xfget, app.set_display_scale, app.STATE
with tempfile.TemporaryDirectory(prefix="titanos-auto-4k-") as tmp:
    app.STATE = Path(tmp)
    chosen = []
    app.set_display_scale = lambda factor: chosen.append(factor)
    app.xfget = lambda _channel, _key: None
    def auto(modes):
        def simulated(args, required=True):
            if args == ["xrandr", "--query"]:
                return subprocess.CompletedProcess(args, 0, "Screen 0: current 3840 x 2160\n" + modes)
            return base_run(args, required=required)
        app.run = simulated
        return app.auto_display_scale()

    assert "2×" in auto("Virtual-1 connected primary 3840x2160+0+0\n")
    assert chosen == [2]
    chosen.clear()
    assert "scaling unchanged" in auto("Virtual-1 connected 1920x1080+0+0\n")
    assert not chosen
    assert "scaling unchanged" in auto("eDP-1 connected 1920x1080+0+0\n"
                                       "HDMI-1 connected 3840x2160+1920+0\n")
    assert not chosen
    assert "unchanged" in auto("Virtual-1 disconnected\n")
    assert not chosen
    (app.STATE / "scale-preference.json").write_text('{"scale": 1}')
    assert "preserved" in auto("Virtual-1 connected 3840x2160+0+0\n")
    assert not chosen
    (app.STATE / "scale-preference.json").unlink()
    app.xfget = lambda _channel, _key: "1"
    assert "preserved" in auto("Virtual-1 connected 3840x2160+0+0\n")
    assert not chosen
app.run, app.xfget, app.set_display_scale, app.STATE = (
    base_run, old_xfget, old_set, old_state)

auto = (ROOT / "config/includes.chroot/etc/xdg/autostart/"
        "titanos-appearance-session.desktop").read_text()
assert "OnlyShowIn=XFCE;" in auto
assert "NoDisplay=true" in auto
assert "Exec=/bin/sh /usr/local/share/titanos/sync-appearance.sh" in auto
assert "sudo" not in auto and "pkexec" not in auto
sync_script = (ROOT / "config/includes.chroot/usr/local/share/titanos/sync-appearance.sh").read_text()
assert sync_script.count("python3 /usr/local/share/titanos/appearance.py --sync") == 2
assert sync_script.count("python3 /usr/local/share/titanos/appearance.py --auto-scale") == 2
assert "sleep 3" in sync_script and "sleep 4" in sync_script
assert "sudo" not in sync_script and "pkexec" not in sync_script

# Guard against guessing Xfwm4 keys; require the actual target build-root
# compositor's shipped defaults to support every setting in these profiles.
defaults_path = ROOT / "chroot/usr/share/xfwm4/defaults"
defaults = {line.partition("=")[0] for line in defaults_path.read_text().splitlines()
            if "=" in line and not line.startswith("#")}
for name, rules in app.WINDOW_EFFECT_PRESETS.items():
    assert len(rules) == 8, (name, rules)
    for channel, key, kind, value in rules:
        assert channel == "xfwm4"
        assert key.startswith("/general/")
        assert key.removeprefix("/general/") in defaults, (name, key)
        assert key != "/general/use_compositing"
        assert (kind == "bool" and value in ("true", "false") or
                kind == "int" and 0 <= int(value) <= 100)
print("PASS: display guidance, user-level login recovery and native Xfwm4-only window effects")
