#!/usr/bin/env python3
"""Exercise TitanOS preference survival using real isolated Xfce xfconfd.

Runs inside a private D-Bus session with temporary HOME/XDG directories.
Never connects to the user's existing Xfce daemon or edits host preferences.
A real daemon restart is stronger than mocked xfconf, but is NOT an installed
TitanOS reboot, GPU test, or real physical-hardware acceptance test.
"""
from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
CHROOT = ROOT / "chroot"
APP = ROOT / "config/includes.chroot/usr/local/share/titanos/appearance.py"
PY = CHROOT / "usr/bin/python3"
XFC = CHROOT / "usr/bin/xfconf-query"
DAEMON = CHROOT / "usr/lib/x86_64-linux-gnu/xfce4/xfconf/xfconfd"
THEME_DATA = {item["id"]: item for item in json.loads(
    (APP.parent / "themes.json").read_text())["themes"]}

def exec_check(args):
    result = subprocess.run(list(map(str, args)), text=True, capture_output=True,
                            timeout=20, check=False)
    assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result.stdout.strip()

def get(channel, prop):
    return exec_check([str(XFC), "-c", channel, "-p", prop])

def run_child(phase):
    proc = subprocess.Popen([str(DAEMON)], stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    try:
        time.sleep(.7)
        assert proc.poll() is None, "Isolated xfconfd exited early"
        if phase == "seed":
            # The real xfconfd daemon must accept an automatic first-login
            # 4K choice, then retain it through later private DBus sessions.
            assert "2×" in exec_check([str(PY), str(APP), "--auto-scale"])
            assert get("xsettings", "/Gdk/WindowScalingFactor") == "2"
            exec_check([str(PY), str(APP), "--motion", "reduced"])
            exec_check([str(PY), str(APP), "--effects", "balanced"])
            # Exercise all SIX real theme configurations through the actual
            # Xfce daemon in a private D-Bus session. The original theme is
            # not replaced or deleted by the five newer choices.
            expected_ids = ("original", "obsidian", "aurora", "pearl",
                            "imperial", "cosmos")
            assert set(THEME_DATA) == set(expected_ids)
            for theme_id in expected_ids + ("original", "pearl"):
                exec_check([str(PY), str(APP), "--apply", theme_id])
                assert get("xsettings", "/Net/IconThemeName") == (
                    THEME_DATA[theme_id]["icon"])
                expected_frame = THEME_DATA[theme_id].get(
                    "xfwm", "Titan-" + theme_id.title())
                assert get("xfwm4", "/general/theme") == expected_frame
                expected_image = THEME_DATA[theme_id].get(
                    "wallpaper", "titan-" + theme_id + ".svg")
                actual_image = get(
                    "xfce4-desktop",
                    "/backdrop/screen0/monitorVirtual-1/workspace0/last-image")
                assert actual_image.endswith("/" + expected_image), (
                    theme_id, actual_image, expected_image)
                state = Path(os.environ["XDG_STATE_HOME"]) / "titanos/appearance-current.json"
                assert json.loads(state.read_text())["theme"] == theme_id
            assert get("xfwm4", "/general/theme") == "Titan-Pearl"
        else:
            assert get("xfwm4", "/general/theme") == "Titan-Pearl"
            assert get("xsettings", "/Gdk/WindowScalingFactor") == "2"
            assert get("xsettings", "/Gtk/EnableAnimations") == "false"
            assert get("xfwm4", "/general/show_frame_shadow") == "true"
            assert get("xfwm4", "/general/shadow_opacity") == "44"
            css = Path(os.environ["XDG_CONFIG_HOME"]) / "gtk-3.0/gtk.css"
            rollback = Path(os.environ["XDG_STATE_HOME"]) / "titanos/appearance-rollback.json"
            assert "BEGIN TITANOS MANAGED PALETTE" in css.read_text()
            assert rollback.is_file()
            if phase == "recover":
                # Reproduce Xfconf dropping preferences on session reload;
                # TitanOS login sync must recover the user's saved choices.
                exec_check([str(XFC), "-c", "xsettings", "-p",
                            "/Gdk/WindowScalingFactor", "-r"])
                exec_check([str(XFC), "-c", "xfwm4", "-p",
                            "/general/show_frame_shadow", "-r"])
                exec_check([str(XFC), "-c", "xfwm4", "-p",
                            "/general/theme", "-r"])
                exec_check([str(XFC), "-c", "xsettings", "-p",
                            "/Net/IconThemeName", "-r"])
                rollback_bytes = rollback.read_bytes()
                css_bytes = css.read_bytes()
                exec_check([str(PY), str(APP), "--sync"])
                assert rollback.read_bytes() == rollback_bytes
                assert css.read_bytes() == css_bytes
                assert get("xsettings", "/Gdk/WindowScalingFactor") == "2"
                assert get("xfwm4", "/general/show_frame_shadow") == "true"
                assert get("xfwm4", "/general/theme") == "Titan-Pearl"
                assert get("xsettings", "/Net/IconThemeName") == "Titan-Pearl"
        print("PASS: private real Xfce xfconfd session", phase, flush=True)
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=10)

def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--child":
        run_child(sys.argv[2])
        return
    if not all(p.exists() for p in (APP, PY, XFC, DAEMON)):
        print("SKIP: original TitanOS build-root Xfce runtime unavailable")
        return
    bus = shutil.which("dbus-run-session")
    if not bus:
        print("SKIP: private D-Bus session runner unavailable")
        return
    with tempfile.TemporaryDirectory(prefix="titanos-private-xfconf-") as tmp:
        temporary = Path(tmp)
        bin_dir = temporary / "bin"
        bin_dir.mkdir()
        (bin_dir / "xfconf-query").symlink_to(XFC)
        fake_xrandr = bin_dir / "xrandr"
        fake_xrandr.write_text(
            "#!/bin/sh\n"
            "[ \"$1\" = --query ] || exit 1\n"
            "printf 'Screen 0: current 3840 x 2160\\nVirtual-1 connected primary 3840x2160+0+0\\n'\n"
        )
        fake_xrandr.chmod(0o700)
        for executable in ("xfdesktop", "xfce4-panel"):
            # Avoid launching the actual host's Xfce panel or desktop when
            # appearance.py asks to refresh the isolated test session.
            stub = bin_dir / executable
            stub.write_text("#!/bin/sh\nexit 0\n")
            stub.chmod(0o700)
        env = dict(os.environ)
        env.update({
            "HOME": str(temporary),
            "XDG_CONFIG_HOME": str(temporary / "config"),
            "XDG_STATE_HOME": str(temporary / "state"),
            "XDG_CACHE_HOME": str(temporary / "cache"),
            "XDG_DATA_HOME": str(temporary / "data"),
            "XDG_RUNTIME_DIR": str(temporary / "runtime"),
            "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"],
            "LD_LIBRARY_PATH": str(CHROOT / "usr/lib/x86_64-linux-gnu") +
                               os.pathsep + str(CHROOT / "lib/x86_64-linux-gnu"),
        })
        (temporary / "runtime").mkdir(mode=0o700)
        for phase in ("seed", "recover", "verify"):
            result = subprocess.run(
                [bus, "--", str(PY), str(Path(__file__).resolve()),
                 "--child", phase],
                text=True, capture_output=True, env=env, timeout=40, check=False)
            assert result.returncode == 0, (phase, result.stdout, result.stderr)
            print(result.stdout.strip())
    print("PASS: all SIX themes switched in real isolated xfconfd (including"
          " Original wallpaper), icon and window-theme readbacks, then Titan Pearl"
          " persisted 2x scaling/reduced motion/shadows across THREE independent"
          " D-Bus sessions; lost settings restored without modifying rollback/CSS")

if __name__ == "__main__":
    main()
