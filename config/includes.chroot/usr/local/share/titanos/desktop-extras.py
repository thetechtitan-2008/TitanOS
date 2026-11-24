#!/usr/bin/env python3
"""TitanOS native input/audio defaults and lightweight quick settings.

All writes are per-user X11/audio preferences. Bluetooth switches ONLY when
a new BlueZ playback sink appears; changing the output manually is respected.
"""
import json
import fcntl
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
DARK = {"original", "cosmos", "aurora", "obsidian", "imperial"}

def run(*args, timeout=6):
    try:
        return subprocess.run(args, text=True, capture_output=True, check=False,
                              timeout=timeout, env=dict(os.environ, LC_ALL="C"))
    except (OSError, subprocess.SubprocessError):
        return None

def ok(result):
    return result is not None and result.returncode == 0

def pref(name, default=True):
    try:
        return (STATE / name).read_text().strip() == "on"
    except OSError:
        return default

def save(name, value):
    STATE.mkdir(parents=True, exist_ok=True)
    path = STATE / name
    tmp = path.with_suffix(".tmp")
    tmp.write_text(str(value) + "\n")
    tmp.replace(path)

def apply_tapping(enabled):
    # Inspect the actual libinput property, never alter a mouse or keyboard.
    ids = run("xinput", "--list", "--id-only")
    count = 0
    if not ok(ids):
        return count
    for device in sorted(set(ids.stdout.split()), key=str):
        if not device.isdecimal():
            continue
        props = run("xinput", "list-props", device)
        if ok(props) and re.search(r"^\s*libinput Tapping Enabled \(\d+\):\s*[01]", props.stdout, re.M):
            result = run("xinput", "set-prop", device, "libinput Tapping Enabled", "1" if enabled else "0")
            count += int(ok(result))
    return count

def parse_bluetooth_sinks(output):
    # PulseAudio-compatible PipeWire exposes bluez_output.*; older servers
    # use bluez_sink.*. These names only identify playback, never microphone.
    result = []
    for line in output.splitlines():
        cols = line.split()
        if len(cols) >= 2 and cols[0].isdigit() and cols[1].startswith(("bluez_output.", "bluez_sink.")):
            result.append(cols[1])
    return result

def sinks():
    p = run("pactl", "list", "short", "sinks")
    return parse_bluetooth_sinks(p.stdout) if ok(p) else None

def choose_new(previous, current):
    return next((name for name in reversed(current) if name not in previous), None)

def route(sink):
    # Default future streams + move existing playback. Never change volume,
    # mic routing, card profile, or use a shell.
    if not sink.startswith(("bluez_output.", "bluez_sink.")):
        return False
    if not ok(run("pactl", "set-default-sink", sink)):
        return False
    streams = run("pactl", "list", "short", "sink-inputs")
    if ok(streams):
        for line in streams.stdout.splitlines():
            parts = line.split()
            if parts and parts[0].isdigit():
                run("pactl", "move-sink-input", parts[0], sink)
    return True

def route_current_bluetooth():
    # One snapshot: a disconnect between two reads must not raise IndexError.
    current = sinks()
    return bool(current) and route(current[-1])


def audio_events():
    # Reconnect on audio-service failure with bounded backoff. Remember the
    # prior snapshot across reconnects, respecting manual output selections.
    previous = None
    delay = 2
    while True:
        process = None
        try:
            process = subprocess.Popen(["pactl", "subscribe"], text=True,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       env=dict(os.environ, LC_ALL="C"))
            current = sinks()
            if current is None:
                continue
            new = choose_new(set(previous or ()), current)
            previous = current
            if new and pref("bluetooth-auto"):
                route(new)
            delay = 2
            for line in process.stdout:
                if not re.search(r"Event '(?:new|remove)' on sink #", line):
                    continue
                current = sinks()
                if current is None:
                    continue
                new = choose_new(set(previous), current)
                previous = current
                if new and pref("bluetooth-auto"):
                    route(new)
        except OSError:
            pass
        finally:
            if process is not None:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
            time.sleep(delay)
            delay = min(30, delay * 2)

def appearance(*args):
    return ok(run(sys.executable, str(HERE / "appearance.py"), *args, timeout=35))

def selected_theme():
    try:
        return json.loads((STATE / "appearance-current.json").read_text())["theme"]
    except (OSError, ValueError, KeyError, TypeError):
        return "original"

def light():
    theme = selected_theme()
    if theme in DARK:
        save("last-dark-theme", theme)
    return appearance("--apply", "pearl")

def dark():
    try:
        theme = (STATE / "last-dark-theme").read_text().strip()
    except OSError:
        theme = "original"
    return appearance("--apply", theme if theme in DARK else "original")

def set_shortcut(key, command):
    path = "/commands/custom/" + key
    if not ok(run("xfconf-query", "-c", "xfce4-keyboard-shortcuts", "-p", path)):
        run("xfconf-query", "-c", "xfce4-keyboard-shortcuts", "-p", path,
            "--create", "-t", "string", "-s", command)

def session():
    # Keep a single watcher per graphical user session. No duplicated
    # audio subscriptions if a desktop session restores the autostart.
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if not runtime:
        return
    with (Path(runtime) / "titanos-native-devices.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        # Let Xfce finish applying supported pointing-device preferences.
        time.sleep(3)
        apply_tapping(pref("touchpad-tap"))
        set_shortcut("<Super>g", "python3 /usr/local/share/titanos/capture.py")
        set_shortcut("<Super><Alt>Print", "python3 /usr/local/share/titanos/capture.py --screenshot")
        set_shortcut("<Super>i", "python3 /usr/local/share/titanos/desktop-extras.py")
        audio_events()

def gui():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, GLib
    import threading
    win = Gtk.Window(title="TitanOS · Quick Settings")
    win.set_default_size(650, 590)
    win.set_border_width(22)
    win.connect("destroy", Gtk.main_quit)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    scroll.add(content)
    win.add(scroll)
    action_buttons = []
    running = False
    title = Gtk.Label()
    title.set_markup("<span size='xx-large' weight='bold'>Make TitanOS yours</span>")
    title.set_xalign(0)
    content.pack_start(title, False, False, 4)
    status = Gtk.Label(label="Native settings · no administrator access needed")
    status.set_line_wrap(True)
    status.set_xalign(0)
    content.pack_end(status, False, False, 6)
    def report(message):
        status.set_text(message)
        return False
    def work(fn, good, bad):
        nonlocal running
        if running:
            return
        running = True
        for button in action_buttons:
            button.set_sensitive(False)
        def done(message):
            nonlocal running
            running = False
            report(message)
            for button in action_buttons:
                button.set_sensitive(True)
            return False
        def worker():
            try:
                success = bool(fn())
                message = good if success else bad
            except Exception as exc:
                message = str(exc)
            GLib.idle_add(done, message)
        status.set_text("Applying…")
        threading.Thread(target=worker, daemon=True).start()
    def row(label, actions):
        box = Gtk.Box(spacing=8)
        text = Gtk.Label(label=label)
        text.set_xalign(0)
        box.pack_start(text, True, True, 0)
        for name, fn in actions:
            button = Gtk.Button(label=name)
            action_buttons.append(button)
            button.connect("clicked", lambda _button, action=fn: action())
            box.pack_start(button, False, False, 0)
        content.pack_start(box, False, False, 3)
    row("System appearance", [
        ("Light · Pearl", lambda: work(light, "Light appearance applied.", "Could not apply Pearl.")),
        ("Previous dark", lambda: work(dark, "Dark appearance restored.", "Could not restore dark appearance."))])
    row("Desktop motion", [
        ("Fast", lambda: work(lambda: appearance("--motion","reduced") and appearance("--effects","minimal"), "Fast settings applied.", "Could not apply all fast settings.")),
        ("Balanced", lambda: work(lambda: appearance("--motion","smooth") and appearance("--effects","balanced"), "Balanced settings applied.", "Could not apply all balanced settings."))])
    def tap(enabled):
        save("touchpad-tap", "on" if enabled else "off")
        work(lambda: apply_tapping(enabled), "Touchpad preference applied.", "Preference saved; no supported libinput touchpad detected.")
    row("Touchpad tap-to-click", [("On", lambda: tap(True)), ("Off", lambda: tap(False))])
    def bluetooth(enabled):
        save("bluetooth-auto", "on" if enabled else "off")
        if enabled:
            work(route_current_bluetooth, "Bluetooth audio selected.", "Auto-switch enabled; connect earbuds or open Sound settings.")
        else:
            report("Bluetooth auto-switch disabled. Manual output choices remain.")
    row("Bluetooth audio auto-switch", [("On", lambda: bluetooth(True)), ("Off", lambda: bluetooth(False))])
    def launch(*argv):
        try:
            subprocess.Popen(argv)
        except OSError as exc:
            report(str(exc))
    row("Sound output", [("Sound settings", lambda: launch("pavucontrol"))])
    def intro_preference(name, enabled):
        try:
            STATE.mkdir(parents=True, exist_ok=True)
            marker = STATE / name
            if enabled:
                marker.unlink(missing_ok=True)
            else:
                marker.touch()
            report("Intro preference saved.")
        except OSError as exc:
            report(str(exc))
    row("Login animation", [("Replay", lambda: launch(sys.executable, str(HERE / "login-intro.py"))),
        ("On", lambda: intro_preference("intro-disabled", True)), ("Off", lambda: intro_preference("intro-disabled", False))])
    row("Intro sound", [("On", lambda: intro_preference("intro-muted", True)),
        ("Mute", lambda: intro_preference("intro-muted", False))])
    row("Tools", [("Calculator", lambda: launch("galculator")),
                  ("Capture", lambda: launch(sys.executable, str(HERE / "capture.py")))])
    row("Install apps", [("Software", lambda: launch(sys.executable, str(HERE / "software_center.py"))),
                         ("Package installer", lambda: launch("gdebi-gtk"))])
    win.show_all()
    Gtk.main()

if __name__ == "__main__":
    if sys.argv[1:] == ["--session"]:
        session()
    else:
        gui()
