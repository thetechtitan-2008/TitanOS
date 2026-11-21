#!/usr/bin/env python3
"""Safety and scope guard for TitanOS WSLg development-only GPU probing."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
script = (ROOT / "tools/probe-stage5-wslg-gpu.sh").read_text()
for required in (
    '[[ -n "${DISPLAY:-}" && -e /dev/dxg ]]',
    'timeout --signal=TERM --kill-after=3s 15s',
    'GALLIUM_DRIVER=d3d12 MESA_LOADER_DRIVER_OVERRIDE=d3d12',
    'This tests only WSLg',
    'NOT the installed OS',
    'GPU diagnostic complete: no GPU setting was changed.',
):
    assert required in script, required
for forbidden in ("sudo ", "modprobe ", "tee /etc/", "reg.exe", "Set-ItemProperty",
                  "nvidia-smi", "qemu-system", "virglrenderer", "sysctl -w",
                  "export GALLIUM_DRIVER", "export MESA_LOADER_DRIVER_OVERRIDE"):
    assert forbidden not in script, forbidden
print("PASS: WSLg D3D12 probe is process-scoped, time-limited and cannot configure host or TitanOS guest")
