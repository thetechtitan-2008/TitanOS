#!/usr/bin/env python3
"""Fail-closed source tests for TitanOS's native Stage 5 graphics gate."""
from pathlib import Path
import importlib.util
import copy
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "config/includes.chroot/usr/local/share/titanos/qualify-stage5-graphics.py"
spec = importlib.util.spec_from_file_location("titan_stage5_graphics", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
good = {
    "virtualization": "none",
    "glxinfo": ("name of display: :0\n    Accelerated: yes\n"
                "OpenGL renderer string: Mesa Intel(R) Iris(R) Xe Graphics (TGL GT2)"),
    "glx_status": 0,
    "xrandr": ("Screen 0: minimum 320 x 200, current 3840 x 2160, maximum 16384 x 16384\n"
               "eDP-1 connected primary 3840x2160+0+0\n"
               "   3840x2160 60.00*+ 59.94\n   1920x1080 60.00\n"),
    "xrandr_status": 0,
    "lspci": "00:02.0 VGA compatible controller: Intel Corporation TigerLake-LP GT2 [Iris Xe Graphics]",
    "render_nodes": ["/dev/dri/renderD128"],
    "physical_connectors": ["card0-eDP-1"],
    "frameclock": {"frames": 900, "p95_ms": 16.7, "over_25ms_pct": 0.2},
}
base = mod.parse_facts(good)
assert base["resolution"] == [3840, 2160]
assert base["refresh_hz"] == 60.0
assert base["glx_accelerated"] and base["pci_intel_gpu"]
assert mod.evaluate(base)["status"] == "CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW"
# Owner removed the 4K condition: native 1080p/60 can qualify.
at1080 = copy.deepcopy(good)
at1080["xrandr"] = (at1080["xrandr"].replace("current 3840 x 2160", "current 1920 x 1080")
                     .replace("3840x2160 60.00*+", "3840x2160 60.00+")
                     .replace("1920x1080 60.00", "1920x1080 60.00*"))
assert mod.evaluate(mod.parse_facts(at1080), require_4k=False)["status"] == "CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW"
assert mod.evaluate(mod.parse_facts(at1080), require_4k=True)["status"] == "NOT_CERTIFIED"
assert "--require-4k" in SCRIPT.read_text()
for label, mutate in (
    ("WSL", lambda q: q.update(virtualization="wsl")),
    ("QEMU", lambda q: q.update(virtualization="qemu")),
    ("unknown virt", lambda q: q.update(virtualization="unknown")),
    ("llvmpipe spoof", lambda q: q.update(glxinfo=good["glxinfo"].replace("Mesa Intel(R) Iris(R) Xe Graphics (TGL GT2)", "llvmpipe"))),
    ("unaccelerated", lambda q: q.update(glxinfo=good["glxinfo"].replace("Accelerated: yes", "Accelerated: no"))),
    ("missing GPU", lambda q: q.update(lspci="00:02.0 VGA controller: QEMU Virtual Video")),
    ("no render node", lambda q: q.update(render_nodes=[])),
    ("virtual display", lambda q: q.update(physical_connectors=[])),
    ("1080p", lambda q: q.update(xrandr=good["xrandr"].replace("current 3840 x 2160", "current 1920 x 1080").replace("3840x2160 60.00*+", "3840x2160 60.00+").replace("1920x1080 60.00", "1920x1080 60.00*"))),
    ("30Hz", lambda q: q.update(xrandr=good["xrandr"].replace("3840x2160 60.00*+", "3840x2160 30.00*+"))),
    ("no clock", lambda q: q.update(frameclock=None)),
    ("poor pacing", lambda q: q.update(frameclock={"frames": 900, "p95_ms": 42.3, "over_25ms_pct": 30})),
):
    fake = copy.deepcopy(good)
    mutate(fake)
    out = mod.evaluate(mod.parse_facts(fake))
    assert out["status"] == "NOT_CERTIFIED" and out["reasons"], (label, out)

assert mod.evaluate(mod.parse_facts(good))["note"].find("not measured hardware") >= 0
content = SCRIPT.read_text()
for unsafe in ("sudo ", "modprobe ", "pkexec ", "sysctl -w", "xrandr --output", "MESA_LOADER_DRIVER_OVERRIDE=",
               "mount ", "dd if=", "wipefs", "shutil.rmtree"):
    assert unsafe not in content, unsafe
launcher = (ROOT / "config/includes.chroot/usr/share/applications/titanos-graphics-qualification.desktop").read_text()
assert "TitanOS Graphics Qualification" in launcher
assert "qualify-stage5-graphics.py --benchmark 20" in launcher
assert "xfce4-terminal --hold --execute" in launcher
assert "sudo " not in launcher and "pkexec " not in launcher
print("PASS: Stage 5 physical 4K GPU gate, 1080p, 30Hz, llvmpipe, virtualization, frame pacing and read-only safety")
