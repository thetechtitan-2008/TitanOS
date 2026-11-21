#!/usr/bin/env python3
"""Protect the real four-app, diskless QEMU cloud smoke-test wiring."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
commands = (ROOT / "scripts/vm-guest-ui-smoke.pl").read_text()
workflow = (ROOT / ".github/workflows/iso-smoke.yml").read_text()
packages = (ROOT / "config/package-lists/titan-desktop.list.chroot").read_text()
apps = {
    "calculator": ("galculator", "galculator"),
    "image_viewer": ("ristretto", "ristretto"),
    "media_player": ("parole", "parole"),
    "calendar": ("gsimplecal", "gsimplecal"),
}
for action, (command, package) in apps.items():
    assert re.search(
        rf'^\s*{action}\s*=>\s*"DISPLAY=:0 {command}"\s*,',
        commands, re.MULTILINE), (action, "not a fixed GUI command")
    assert re.search(rf"^{package}(?:\s|$)", packages, re.MULTILINE), package
assert "for app in calculator image_viewer media_player calendar; do" in workflow
assert ".vm-state/cloud-app-*.png" in workflow
assert "test_apps:" in workflow and "APPS_SMOKE:" in workflow
assert "TITANOS_VM_INSTALL_TEST=0" in workflow
assert "TITANOS_VM_HEADLESS=1" in workflow
assert '1920x1080) ram=2048' in workflow
assert '3840x2160) ram=3072' in workflow
assert 'Application smoke requires 1920x1080' not in workflow
assert "key('ctrl', 'c')" in commands
print("PASS: four installed app GUI actions are allowlisted and cloud-tested without host disks")
