#!/usr/bin/python3
"""Safe, opt-in Picom/Xfwm4 compositor handoff for a single X11 Xfce session.

Only the current user's xfconf setting is changed. systemd owns Picom;
ExecStopPost restores the previous Xfwm4 preference even after a Picom crash.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
CHOICE = STATE / "picom-enabled"
BACKUP = STATE / "xfwm-before-picom"
UNIT = "titanos-picom.service"
XFWM = ["xfconf-query", "-c", "xfwm4", "-p", "/general/use_compositing"]


def run(*args, timeout=18):
    result = subprocess.run(args, check=True, text=True, capture_output=True,
                            timeout=timeout)
    return result.stdout.strip()


def compositor_preference():
    value = run(*XFWM)
    if value not in ("true", "false"):
        raise RuntimeError("Could not read Xfwm4 compositor preference")
    return value


def restore():
    # systemd sets SERVICE_RESULT for ExecStopPost. An unexpected Picom
    # failure must not silently re-enable the crashing effects next login.
    # Intentional stop/restart has result 'success' and keeps the opt-in
    # until TitanOS Appearance explicitly disables it.
    if os.environ.get("SERVICE_RESULT") not in (None, "success"):
        CHOICE.unlink(missing_ok=True)
    if not BACKUP.exists():
        return
    value = BACKUP.read_text(encoding="utf-8").strip()
    if value not in ("true", "false"):
        raise ValueError("Unsafe Xfwm4 backup; refusing to replace its setting")
    run(*XFWM, "-s", value)
    BACKUP.unlink()


def prepare():
    """Run as ExecStartPre, just before Picom takes the X11 compositor slot."""
    if not os.environ.get("DISPLAY"):
        raise RuntimeError("Picom needs an active X11 desktop display")
    STATE.mkdir(parents=True, exist_ok=True)
    current = compositor_preference()
    if not BACKUP.exists():
        pending = BACKUP.with_suffix(".tmp")
        pending.write_text(current + "\n", encoding="utf-8")
        pending.replace(BACKUP)
    if current != "false":
        run(*XFWM, "-s", "false")

    # Wait until Xfwm4 has released compositing; never run two compositors.
    import gi
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, GLib
    screen = Gdk.Screen.get_default()
    if screen is None:
        raise RuntimeError("Cannot connect to the X display")
    deadline = time.monotonic() + 5
    while screen.is_composited() and time.monotonic() < deadline:
        GLib.MainContext.default().iteration(False)
        time.sleep(0.06)
    if screen.is_composited():
        raise RuntimeError("Another compositor still owns this display")


def launch():
    """Run as systemd Type=simple: systemd directly supervises Picom."""
    reduced = False
    try:
        reduced = run("xfconf-query", "-c", "xsettings",
                      "-p", "/Gtk/EnableAnimations", timeout=5) == "false"
    except (OSError, subprocess.SubprocessError):
        pass
    config = HERE / ("picom-base.conf" if reduced else "picom-motion.conf")
    os.execvp("picom", ["picom", "--config", str(config)])


def service(action):
    names = [name for name in ("DISPLAY", "XAUTHORITY", "XDG_STATE_HOME")
             if os.environ.get(name)]
    if "DISPLAY" not in names:
        raise RuntimeError("Open TitanOS in an Xfce session to change compositing")
    if not os.environ.get("XDG_RUNTIME_DIR"):
        raise RuntimeError("The user session is not ready yet")
    run("systemctl", "--user", "import-environment", *names)
    run("systemctl", "--user", action, UNIT, timeout=25)


def active():
    try:
        return run("systemctl", "--user", "is-active", UNIT, timeout=6) == "active"
    except (OSError, subprocess.SubprocessError):
        return False


def start(restart=False, save_choice=True):
    try:
        service("restart" if restart else "start")
        # Catch immediate startup/config failures before saving the preference.
        time.sleep(0.45)
        if not active():
            raise RuntimeError("Picom did not start; Xfwm4 will be restored")
        if save_choice:
            STATE.mkdir(parents=True, exist_ok=True)
            CHOICE.touch()
    except Exception:
        # Fail closed: restore the known working desktop rather than
        # leaving it uncomposited or repeatedly trying an unsupported effect.
        CHOICE.unlink(missing_ok=True)
        try:
            service("stop")
        except (OSError, subprocess.SubprocessError, RuntimeError):
            pass
        if not active():
            restore()
        # Never restart Xfwm4 while the Picom process is still alive.
        raise


def main(action):
    if action == "prepare":
        prepare()
    elif action == "launch":
        launch()
    elif action == "restore":
        restore()
    elif action == "login":
        if CHOICE.exists():
            start(save_choice=False)
        elif BACKUP.exists():
            restore()  # recover from an interrupted old session
    elif action == "disable":
        try:
            service("stop")
        except (OSError, subprocess.SubprocessError, RuntimeError):
            if active():
                raise  # do not enable a second compositor
        if active():
            raise RuntimeError("Picom is still running; cannot restore Xfwm4")
        restore()
        CHOICE.unlink(missing_ok=True)
    elif action in ("enable", "reload"):
        if action == "reload" and not CHOICE.exists():
            return
        start(restart=(action == "reload"))
    elif action == "status":
        print("picom-active" if active() else "xfwm4-or-no-compositor")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["enable", "disable", "login",
                                           "reload", "prepare", "launch",
                                           "restore", "status"])
    try:
        main(parser.parse_args().action)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(getattr(exc, "stderr", "") or str(exc), file=sys.stderr)
        sys.exit(1)
