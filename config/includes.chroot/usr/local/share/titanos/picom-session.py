#!/usr/bin/python3
"""Safe, opt-in Picom/Xfwm4 compositor handoff for a single X11 Xfce session.

Only the current user's xfconf setting is changed. systemd owns Picom;
ExecStopPost restores the previous Xfwm4 preference even after a Picom crash.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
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


def valid_intel_glx(glx_text):
    """Accept a real Intel hardware OpenGL renderer, never Mesa llvmpipe."""
    match = re.search(r"^\s*OpenGL renderer string:\s*(.+)$", glx_text, re.M | re.I)
    acceleration = re.search(r"^\s*Accelerated:\s*(yes|no)\s*$",
                             glx_text, re.M | re.I)
    renderer = match.group(1).lower() if match else ""
    return (bool(acceleration and acceleration.group(1).lower() == "yes")
            and "intel" in renderer
            and not any(word in renderer for word in
                        ("llvmpipe", "softpipe", "swrast", "software rasterizer",
                         "lavapipe", "virgl", "d3d12")))


def native_intel_gpu():
    """Fail closed: the guest must itself own a physical Intel DRM render node.

    WSLg's D3D12/Intel renderer belongs to Windows, and CPU-KVM virtual GPUs
    are not Intel GPU passthrough. Neither can justify enabling GLX here.
    """
    if not os.environ.get("DISPLAY"):
        return False
    if os.environ.get("XDG_SESSION_TYPE", "x11").lower() not in ("x11", ""):
        return False
    if os.environ.get("WSL_INTEROP"):
        return False
    try:
        if "microsoft" in Path("/proc/sys/kernel/osrelease").read_text().lower():
            return False
        virt = subprocess.run(["systemd-detect-virt", "--quiet"],
                              timeout=3, check=False, capture_output=True)
        if virt.returncode != 1:
            return False
        nodes = tuple(Path("/dev/dri").glob("renderD*"))
        if not any(node.exists() and
                   (Path("/sys/class/drm") / node.name / "device/vendor")
                   .read_text(encoding="ascii").strip().lower() == "0x8086"
                   for node in nodes):
            return False
        return valid_intel_glx(run("glxinfo", "-B", timeout=6))
    except (OSError, UnicodeError, ValueError, subprocess.SubprocessError):
        return False


def launch():
    """Supervise Picom; use hardware GLX only on confirmed native Intel GPU."""
    reduced = False
    try:
        reduced = run("xfconf-query", "-c", "xsettings",
                      "-p", "/Gtk/EnableAnimations", timeout=5) == "false"
    except (OSError, subprocess.SubprocessError):
        pass
    hardware = native_intel_gpu()
    if hardware:
        # Preserve the complete premium blur/shadows/motion configuration on
        # real directly accelerated Intel Xe. No forced host or VM GPU modes.
        # Reduce motion is also the low-latency Intel GPU profile: keep GLX,
        # vsync and shadows, but skip costly per-window blur and translucency.
        # Smooth-motion retains the original premium animated/blurred preset.
        name = "picom-intel-fast.conf" if reduced else "picom-motion.conf"
        backend = "glx"
    else:
        # Xrender + a software-only video adapter pays for every translucent
        # pixel and every 3x3 blur in CPU time. Use opaque windows, small
        # shadows, XDamage tracking and short optional motion instead.
        name = "picom-software-fast.conf" if reduced else "picom-software-motion.conf"
        backend = "xrender"
    os.execvp("picom", ["picom", "--config", str(HERE / name), "--backend", backend])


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
