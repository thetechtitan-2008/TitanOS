#!/usr/bin/env python3
"""Measure GTK frame-clock intervals during real Welcome page transitions."""
import importlib.util
import json
import math
import os
import statistics
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import GLib, Gtk

source = Path("/usr/local/share/titanos/welcome.py")
if not source.exists():
    source = Path(__file__).resolve().parents[1] / "config/includes.chroot/usr/local/share/titanos/welcome.py"
spec = importlib.util.spec_from_file_location("titan_welcome", source)
welcome = importlib.util.module_from_spec(spec)
spec.loader.exec_module(welcome)
motion = os.environ.get("TITANOS_BENCH_MOTION", "smooth")
assert motion in ("smooth", "reduced")
Gtk.Settings.get_default().set_property("gtk-enable-animations", motion == "smooth")
window = welcome.Welcome()
window.show_all()
assert (window.stack.get_transition_type() == Gtk.StackTransitionType.NONE) == (motion == "reduced")
pages = iter(["apps", "system", "personalize", "start"] * 3)
frames = []
intervals = []
counts = []
attempted = 0


def painted(clock):
    if window.stack.get_transition_running():
        frames.append(clock.get_frame_time())


def advance():
    global attempted
    if window.stack.get_transition_running():
        return True
    if frames:
        intervals.extend((b - a) / 1000 for a, b in zip(frames, frames[1:]) if b > a)
        counts.append(len(frames))
        frames.clear()
    page = next(pages, None)
    if page is None:
        Gtk.main_quit()
        return False
    window.buttons[page].clicked()
    attempted += 1
    return True


window.get_frame_clock().connect("after-paint", painted)
GLib.timeout_add(600, advance)
GLib.timeout_add_seconds(45, lambda: (Gtk.main_quit(), False)[1])
Gtk.main()
intervals.sort()
print(json.dumps({
    "scale": window.get_scale_factor(),
    "requested_motion": motion,
    "attempted_page_changes": attempted,
    "reduced_motion_no_animation": window.stack.get_transition_type() == Gtk.StackTransitionType.NONE,
    "animations_enabled": Gtk.Settings.get_default().get_property("gtk-enable-animations"),
    "logical_window": list(window.get_size()),
    "sampled_transitions": len(counts),
    "frames_per_transition": counts,
    "intervals": len(intervals),
    "median_ms": round(statistics.median(intervals), 2) if intervals else None,
    "p95_ms": round(intervals[math.ceil(.95 * len(intervals)) - 1], 2) if intervals else None
}))
