#!/usr/bin/env python3
"""TitanOS display diagnostics explain real GPU limits without changing settings."""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DIAGNOSTIC = ROOT / "config/includes.chroot/usr/local/share/titanos/diagnose-display.sh"
script = DIAGNOSTIC.read_text()
for required in (
    "timeout --signal=TERM --kill-after=2s 10s glxinfo -B",
    "SOFTWARE RENDERING detected",
    "1920x1080 and TitanOS Appearance > Reduced Motion",
    "a hardware-accelerated renderer is reported",
    "NOT certify frame pacing, stability or 4K 60 FPS",
):
    assert required in script, required
for forbidden in ("sudo ", "modprobe ", "sysctl -w", "tee /etc/", "MESA_LOADER_DRIVER_OVERRIDE="):
    assert forbidden not in script, forbidden

def run_probe(label: str, output: str, rc=0):
    with tempfile.TemporaryDirectory(prefix="titanos-fake-glx-") as folder:
        binary = Path(folder) / "glxinfo"
        binary.write_text("#!/bin/sh\n" + "printf '%s\\n' '" +
                          output.replace("'", "'\\''") + "'\n" + f"exit {rc}\n")
        binary.chmod(0o755)
        env = dict(os.environ, PATH=folder + os.pathsep + "/usr/bin:/bin",
                   DISPLAY=":7", XDG_CURRENT_DESKTOP="XFCE")
        result = subprocess.run(["sh", str(DIAGNOSTIC)], env=env,
                                capture_output=True, text=True, timeout=15)
        assert result.returncode == 0, (label, result.stdout, result.stderr)
        assert "Read-only report complete" in result.stdout
        return result.stdout

software = run_probe("software", "Accelerated: no\nOpenGL renderer string: llvmpipe")
assert "SOFTWARE RENDERING detected" in software
assert "Reduced Motion" in software
assert "xfconf-query -s" not in script
assert "gsettings set" not in script
hardware = run_probe("hardware", "Accelerated: yes\nOpenGL renderer string: D3D12 (Intel Iris Xe)")
assert "hardware-accelerated renderer is reported" in hardware
assert "60 FPS" in hardware
failed = run_probe("failed", "display unavailable", rc=1)
assert "renderer unavailable" in failed

print("PASS: guest display diagnostics safely distinguish software GPU, hardware GPU and failed probes")
