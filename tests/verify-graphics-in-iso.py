#!/usr/bin/env python3
"""Verify selected shipped UI files exactly match source, not stale assets.

Read-only: no mounting, chroot or filesystem mutation.
"""
from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source-only", action="store_true")
parser.add_argument("--filesystem", type=Path,
                    default=root / "binary/live/filesystem.squashfs",
                    help="Verify files from a specifically extracted ISO payload")
args = parser.parse_args()
image = args.filesystem
source = root / "config/includes.chroot"
files = [
    "usr/local/share/titanos/welcome.py",
    "usr/local/share/titanos/capture.py",
    "usr/local/share/titanos/desktop-extras.py",
    "usr/share/applications/titanos-capture.desktop",
    "usr/share/applications/titanos-quick-settings.desktop",
    "etc/xdg/autostart/titanos-native-devices.desktop",
    "etc/live/config.conf.d/titanos.conf",
    "usr/lib/live/config/0045-titanos-live-password",
    "etc/lightdm/lightdm.conf.d/60-titanos-login.conf",
    "etc/xdg/autostart/titanos-welcome.desktop",
    "usr/local/share/titanos/login-intro.py",
    "usr/local/share/titanos/login-intro.sh",
    "usr/share/applications/titanos-login-intro.desktop",
    "usr/local/share/titanos/software_center.py",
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

# Stage 5: verify six theme UIs and non-destructive original artwork in the real ISO.
# Source-only checks previously passed even when the booted ISO was stale.
files.extend((
    "usr/share/backgrounds/titanos/cinematic-blackhole.png",
    "usr/local/share/titanos/appearance.py",
    "usr/local/share/titanos/themes.json",
    "usr/local/share/titanos/picom-session.py",
    "usr/local/share/titanos/picom-base.conf",
    "usr/local/share/titanos/picom-motion.conf",
    "usr/local/share/titanos/picom-intel-fast.conf",
    "usr/local/share/titanos/picom-software-fast.conf",
    "usr/local/share/titanos/picom-software-motion.conf",
    "usr/lib/systemd/user/titanos-picom.service",
    "etc/xdg/autostart/picom.desktop",
    "etc/xdg/autostart/titanos-optional-effects.desktop",
    "usr/local/share/titanos/diagnose-display.sh",
    "usr/share/applications/titanos-appearance.desktop",
    "usr/share/applications/titanos-display-diagnostics.desktop",
    "etc/lightdm/lightdm-gtk-greeter.conf.d/50-titanos.conf",
    "usr/share/plymouth/themes/titanos/titanos.script",
    "usr/share/plymouth/themes/titanos/titan-cosmos-boot.png",
    "etc/calamares/branding/titanos/show.qml",
))
for name in ("obsidian", "aurora", "pearl", "imperial", "cosmos"):
    files.append(f"usr/share/backgrounds/titanos/titan-{name}.svg")
    files.append(f"usr/share/backgrounds/titanos/titan-{name}.png")
    if name == "cosmos":
        continue  # Existing Cosmos window frame is already checked above.
    directory = source / "usr/share/themes" / ("Titan-" + name.title()) / "xfwm4"
    frame_assets = sorted(directory.glob("*.png"))
    assert len(frame_assets) >= 47, f"Incomplete {name} window decoration assets"
    files.extend(str(item.relative_to(source)) for item in frame_assets)
    files.append(str((directory / "themerc").relative_to(source)))

# Verify each new theme's icon resolver and representative app-size vectors
# against the actual shipped filesystem. Full vector parity is also checked
# through test-theme-icon-families.py in the source QA pipeline.
for app_icon in ("multimedia-video-player", "image-x-generic",
                 "accessories-calculator", "x-office-calendar", "parole",
                 "ristretto", "galculator", "gsimplecal"):
    files.append(f"usr/share/icons/Titan-Cosmos/scalable/apps/{app_icon}.svg")

for variant in ("Obsidian", "Aurora", "Pearl", "Imperial"):
    prefix = f"usr/share/icons/Titan-{variant}"
    files.append(prefix + "/index.theme")
    for size in (16, 24):
        for name in ("titanos", "org.xfce.filemanager", "org.xfce.appfinder",
                     "org.xfce.terminalemulator", "titanos-software"):
            files.append(f"{prefix}/{size}x{size}/apps/{name}.svg")
    for name in ("system-file-manager", "utilities-terminal", "web-browser",
                 "multimedia-video-player", "image-x-generic",
                 "accessories-calculator", "x-office-calendar",
                 "parole", "ristretto", "galculator", "gsimplecal"):
        files.append(f"{prefix}/scalable/apps/{name}.svg")

if args.source_only:
    missing = [relative for relative in files if
               (source / relative).is_symlink() or
               not (source / relative).is_file()]
    if missing:
        sys.exit("Missing or linked required stage 5 UI sources: " + ", ".join(missing))
    print(f"PASS: {len(files)} Stage 4/5 bundled UI and window asset source files exist")
    sys.exit(0)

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
