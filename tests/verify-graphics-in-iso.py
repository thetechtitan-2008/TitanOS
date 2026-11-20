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
    "etc/skel/.config/gtk-3.0/gtk.css",
    "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml",
    "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml",
    "usr/local/share/titanos/apply-desktop.sh",
    "usr/share/applications/titanos-software.desktop",
    "usr/local/share/titanos/diagnose-system.sh",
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
# Verify every optical-size-specific panel glyph and alias in the shipped OS.
# Comparing source files alone is insufficient: a previous ISO omitted UI fixes.
compact_names = (
    "titanos", "system-file-manager", "org.xfce.filemanager", "org.xfce.thunar",
    "web-browser", "org.xfce.webbrowser", "utilities-terminal",
    "org.xfce.terminal", "org.xfce.terminalemulator",
    "preferences-system", "org.xfce.settings.manager",
    "org.xfce.mousepad", "org.xfce.appfinder", "titanos-software",
)
for size in (16, 24):
    for name in compact_names:
        files.append(f"usr/share/icons/Titan-Cosmos/{size}x{size}/apps/{name}.svg")

wm_theme = source / "usr/share/themes/Titan-Cosmos/xfwm4"
wm_assets = sorted(wm_theme.glob("*.png"))
assert len(wm_assets) == 47, "Window-theme source is incomplete"
files.extend(str(path.relative_to(source)) for path in wm_assets)
files.append("usr/share/themes/Titan-Cosmos/xfwm4/themerc")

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
