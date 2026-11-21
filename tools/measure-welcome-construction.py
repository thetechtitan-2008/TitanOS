#!/usr/bin/env python3
"""Compare native GTK Welcome constructor cost; NOT a desktop FPS benchmark.

The baseline commit preceded lazy Gio installed-app discovery. Both versions
run with the same current icon/theme data in this developer checkout. No guest
QEMU, installer, system settings or physical drive is accessed.
"""
from pathlib import Path
import os
import statistics
import subprocess
import tempfile
import time
import types

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py"
BASELINE = "3656978"
SAMPLES = int(os.environ.get("TITANOS_WELCOME_BENCH_SAMPLES", "6"))
assert 2 <= SAMPLES <= 20, "Use 2 to 20 samples"
assert os.environ.get("DISPLAY"), "A WSLg/X11 DISPLAY is required"
os.chdir(ROOT)
source_versions = {
    BASELINE: subprocess.check_output(
        ["git", "show", f"{BASELINE}:{SOURCE.relative_to(ROOT)}"], text=True),
    "current": SOURCE.read_text(encoding="utf-8"),
}
medians = {}
for name, source in source_versions.items():
    module = types.ModuleType("titanos_welcome_bench_" + name)
    module.__file__ = str(SOURCE)
    exec(compile(source, str(SOURCE), "exec"), module.__dict__)
    samples = []
    with tempfile.TemporaryDirectory(prefix="titanos-gtk-bench-") as temp:
        module.THEME_STATE = Path(temp) / "appearance-current.json"
        for _ in range(SAMPLES):
            start = time.perf_counter()
            window = module.Welcome()
            samples.append((time.perf_counter() - start) * 1000)
            window.disconnect_by_func(Gtk.main_quit)
            window.destroy()
    medians[name] = statistics.median(samples)
    print(f"{name}: median={medians[name]:.1f}ms, "
          f"min={min(samples):.1f}ms, max={max(samples):.1f}ms, n={SAMPLES}")
gain = 100 * (1 - medians["current"] / medians[BASELINE])
print(f"Native GTK constructor time reduction: {gain:.1f}% (same WSLg host)")
print("Limitation: not full desktop startup, icon paint latency, GPU or sustained FPS.")
