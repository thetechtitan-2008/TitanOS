#!/usr/bin/env python3
"""Regression guards for non-destructive installed UEFI greeter boot testing."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
script = (ROOT / "scripts/smoke-installed-greeter.sh").read_text()
verify = (ROOT / "tests/verify-installed-uefi-greeter.py").read_text()
for expected in (
    'TITANOS_VM_EPHEMERAL=1',
    'TITANOS_VM_ACCEL=tcg',
    'TITANOS_VM_FIRMWARE=uefi',
    'TITANOS_VM_HEADLESS=1',
    'test-installed-qemu.sh',
    'vm-monitor.pl screenshot',
    'vm-monitor.pl quit',
    'verify-installed-uefi-greeter.py',
    'sha256sum -c "$HASH_FILE"',
    'NV_HASH',
    'within 260 s',
):
    assert expected in script, expected
assert script.count('sha256sum -c "$HASH_FILE"') >= 2
commands = "\n".join(line for line in script.splitlines()
                     if not line.lstrip().startswith("#"))
for forbidden in (
    'sudo ', 'modprobe', 'mount ', 'umount ', '/dev/sd', '/dev/nvme',
    'TITANOS_VM_INSTALL_TEST=1', 'TITANOS_VM_ACCEL=kvm',
    'guestfish', 'virt-customize', 'virgl', 'gl=on',
):
    assert forbidden not in commands, forbidden
assert 'Original artwork changed unexpectedly' in verify or (
    'original Titan wallpaper changed' in verify
)
assert 'center_difference < 25' in verify
assert 'background_difference > 3' in verify
print("PASS: installed greeter runner only boots a local disposable overlay, checks artwork and verifies disk/NVRAM integrity")
