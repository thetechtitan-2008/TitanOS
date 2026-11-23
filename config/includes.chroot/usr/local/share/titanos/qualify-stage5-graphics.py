#!/usr/bin/env python3
"""Read-only, fail-closed TitanOS Stage 5 physical graphics qualification.

This is NOT a virtualization benchmark. It never installs drivers, changes
resolution, changes a compositor, or writes to a physical disk.
"""
import argparse
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

SOFTWARE_RENDERERS = ("llvmpipe", "softpipe", "swrast", "software rasterizer", "lavapipe", "softpipe")


def run(argv, timeout=12):
    try:
        proc = subprocess.run(argv, text=True, capture_output=True, timeout=timeout,
                              check=False, env=os.environ.copy())
        return (proc.stdout + "\n" + proc.stderr).strip(), proc.returncode
    except (OSError, subprocess.TimeoutExpired):
        return "", 127


def get_fact_lines():
    facts = {}
    virt, rc = run(["systemd-detect-virt"], 5)
    if "WSL_INTEROP" in os.environ or "microsoft" in Path("/proc/sys/kernel/osrelease").read_text(errors="replace").lower():
        facts["virtualization"] = "wsl"
    elif rc == 0 and virt:
        facts["virtualization"] = virt.splitlines()[0].strip().lower()
    elif rc == 1:
        facts["virtualization"] = "none"
    else:
        facts["virtualization"] = "unknown"

    facts["glxinfo"], facts["glx_status"] = run(["glxinfo", "-B"])
    facts["xrandr"], facts["xrandr_status"] = run(["xrandr", "--current"])
    facts["lspci"], facts["lspci_status"] = run(["lspci", "-nnk"])
    facts["render_nodes"] = [str(p) for p in Path("/dev/dri").glob("renderD*")]
    facts["physical_connectors"] = []
    for connector in Path("/sys/class/drm").glob("card*-*/status"):
        try:
            if connector.read_text().strip() == "connected":
                facts["physical_connectors"].append(connector.parent.name)
        except OSError:
            pass
    return facts


def parse_facts(facts):
    text = facts.get("glxinfo", "")
    render = re.search(r"^OpenGL renderer string:\s*(.+)$", text, re.M | re.I)
    accel = re.search(r"^\s*Accelerated:\s*(yes|no)\s*$", text, re.M | re.I)
    renderer = render.group(1).strip() if render else ""
    accelerated = bool(accel and accel.group(1).lower() == "yes"
                       and not any(word in renderer.lower() for word in SOFTWARE_RENDERERS)
                       and facts.get("glx_status") == 0)
    randr = facts.get("xrandr", "")
    size = re.search(r"^Screen\s+\d+:.*?\bcurrent\s+(\d+)\s+x\s+(\d+)", randr, re.M)
    resolution = [int(size.group(1)), int(size.group(2))] if size else [0, 0]
    refresh = 0.0
    # XRandR's * marker denotes the ACTIVE mode, not the first advertised 4K mode.
    for line in randr.splitlines():
        if "*" not in line or not re.search(r"^\s*\d+x\d+\s+", line):
            continue
        if not re.search(rf"^\s*{resolution[0]}x{resolution[1]}\s+", line):
            continue
        hits = re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)\*(?:\+)?", line)
        if hits:
            refresh = float(hits[0])
            break
    return {
        "virtualization": facts.get("virtualization", "unknown"),
        "renderer": renderer,
        "glx_accelerated": accelerated,
        "resolution": resolution,
        "refresh_hz": refresh,
        "physical_connectors": facts.get("physical_connectors", []),
        "render_node_count": len(facts.get("render_nodes", [])),
        "pci_intel_gpu": bool(re.search(r"Intel.*(?:VGA|3D|Display)|(?:VGA|3D|Display).*Intel",
                                        facts.get("lspci", ""), re.I)),
        "frameclock": facts.get("frameclock"),
    }


def evaluate(info, require_4k=True):
    reasons = []
    if info["virtualization"] != "none":
        reasons.append("TitanOS is virtualized (or its native status is unverified)")
    if not info["glx_accelerated"]:
        reasons.append("a genuine accelerated OpenGL renderer was not demonstrated")
    if not info["physical_connectors"]:
        reasons.append("no connected physical DRM monitor was detected")
    if not info["render_node_count"]:
        reasons.append("no Linux DRM render node was detected")
    if not info["pci_intel_gpu"]:
        reasons.append("the native Intel GPU PCI device was not confirmed")
    width, height = info["resolution"]
    if require_4k and (width < 3840 or height < 2160):
        reasons.append("the active desktop is not at least 3840x2160")
    elif width < 1920 or height < 1080:
        reasons.append("the active desktop is below native 1080p")
    if info["refresh_hz"] < 59.0:
        reasons.append("active display refresh of at least 59 Hz was not verified")
    clock = info.get("frameclock")
    if not clock or clock.get("frames", 0) < 120:
        reasons.append("a real GTK frame-clock sample with >=120 frames is missing")
    elif clock.get("p95_ms", float("inf")) > 20 or clock.get("over_25ms_pct", 100) > 5:
        reasons.append("GTK p95 frame interval exceeds 20 ms or >5% of frames exceed 25 ms")
    return {
        "status": "CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW" if not reasons else "NOT_CERTIFIED",
        "reasons": reasons,
        "note": ("GTK frame-clock timing is an application-side proxy, not measured hardware "
                 "scanout/presentation or compositor-wide input-lag proof. Physical review remains "
                 "necessary even after all automated checks pass."),
    }


def gtk_clock(seconds):
    # Import GI only for an explicit timed graphical test, never for --probe-only.
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, GLib
    import math

    times = []
    win = Gtk.Window(title="TitanOS Stage 5 — temporary graphics timing test")
    win.set_default_size(1200, 720)
    area = Gtk.DrawingArea()
    win.add(area)
    start = time.monotonic()
    def draw(widget, cr):
        elapsed = time.monotonic() - start
        width = widget.get_allocated_width()
        height = widget.get_allocated_height()
        cr.set_source_rgb(0.035, 0.043, 0.088)
        cr.paint()
        for i in range(96):
            x = (i * 83 + elapsed * (110 + i % 7 * 14)) % max(1, width)
            y = (i * 131 + math.sin(elapsed + i) * 26) % max(1, height)
            cr.set_source_rgba(.24 + i % 4 * .08, .36, .82, .66)
            cr.arc(x, y, 6 + i % 5 * 3, 0, math.pi * 2)
            cr.fill()
        return False

    def tick(widget, clock, *unused):
        now = clock.get_frame_time()
        if now > 0:
            times.append(now)
        widget.queue_draw()
        return True

    area.connect("draw", draw)
    area.add_tick_callback(tick)
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    win.fullscreen()
    GLib.timeout_add(max(1000, int(seconds * 1000)), lambda: (win.destroy(), False)[1])
    Gtk.main()
    intervals = [(b - a) / 1000 for a, b in zip(times, times[1:]) if b > a]
    if not intervals:
        return {"frames": 0, "p95_ms": None, "over_25ms_pct": 100}
    intervals.sort()
    p95 = intervals[min(len(intervals)-1, int(.95 * len(intervals)))]
    return {
        "frames": len(intervals),
        "p95_ms": round(p95, 2),
        "median_ms": round(statistics.median(intervals), 2),
        "over_25ms_pct": round(sum(v > 25 for v in intervals) / len(intervals) * 100, 2),
        "elapsed_seconds": round(seconds, 2),
        "measurement": "GTK frame-clock intervals; not physical presentation timestamps"
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--benchmark", type=int, choices=range(8, 61), metavar="SECONDS",
                    help="run an 8-60 second fullscreen visual frame-clock proxy")
    ap.add_argument("--allow-1080p", action="store_true",
                    help="legacy compatible flag; native 1080p/60 is now the default target")
    ap.add_argument("--require-4k", action="store_true",
                    help="optional physical 4K display qualification (not required for Stage 5)")
    args = ap.parse_args()
    facts = get_fact_lines()
    if args.benchmark is not None:
        try:
            facts["frameclock"] = gtk_clock(args.benchmark)
        except Exception as exc:
            facts["frameclock"] = {"frames": 0, "error": type(exc).__name__ + ": " + str(exc)}
    result = parse_facts(facts)
    # The user dropped the 4K requirement: physical 1080p/60 is sufficient.
    # Keep 4K as an optional explicitly requested test, never a blocker.
    result["assessment"] = evaluate(result, require_4k=args.require_4k)
    result["target"] = "physical_4k_60_optional" if args.require_4k else "physical_1080p_60"
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["assessment"]["status"] == "CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW" else 2


if __name__ == "__main__":
    sys.exit(main())
