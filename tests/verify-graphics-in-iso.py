#!/usr/bin/env python3
"""Verify selected shipped UI files exactly match source, not stale assets.

Read-only: no mounting, chroot or filesystem mutation.
"""
from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
image = root / "binary/live/filesystem.squashfs"
source = root / "config/includes.chroot"
files = [
    "usr/local/share/titanos/welcome.py",
    "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml",
    "etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml",
    "usr/share/icons/Titan-Cosmos/index.theme",
    "usr/share/icons/Titan-Cosmos/scalable/apps/org.xfce.mousepad.svg",
    "usr/share/icons/Titan-Cosmos/scalable/apps/org.xfce.terminal.svg",
    "usr/share/icons/Titan-Cosmos/scalable/apps/org.xfce.settings.manager.svg",
    "usr/share/icons/Titan-Cosmos/scalable/apps/org.xfce.filemanager.svg",
    "usr/share/icons/Titan-Cosmos/scalable/apps/titanos-software.svg",
    "usr/share/icons/Titan-Cosmos/scalable/status/network-wireless-symbolic.svg",
    "usr/share/icons/Titan-Cosmos/scalable/status/audio-volume-high-symbolic.svg",
    "usr/share/icons/Titan-Cosmos/scalable/status/audio-volume-muted-symbolic.svg",
    "usr/share/icons/Titan-Cosmos/scalable/status/battery-good-symbolic.svg",
]
if not image.is_file():
    sys.exit(f"Missing built live filesystem: {image}")
failed = []
for relative in files:
    path = source / relative
    if path.is_symlink() or not path.is_file():
        failed.append(f"MISSING/SYMLINK SOURCE: {relative}")
        continue
    out = subprocess.run(
        ["unsquashfs", "-cat", str(image), relative],
        capture_output=True, check=False,
    )
    if out.returncode != 0:
        failed.append(f"NOT PACKAGED: {relative}")
    elif hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(out.stdout).digest():
        failed.append(f"DIFFERS FROM SOURCE: {relative}")
if failed:
    print("\n".join(failed), file=sys.stderr)
    sys.exit(1)
print(f"PASS: {len(files)} critical TitanOS graphics and UI files match rebuilt ISO.")
