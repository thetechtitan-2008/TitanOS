#!/usr/bin/env python3
"""Static guardrails for TitanOS Calamares and Plymouth source overlays.

Does not claim the theme renders until an actual rebuilt ISO is tested.
"""
from pathlib import Path
from xml.etree import ElementTree
import hashlib
import struct

ROOT = Path(__file__).resolve().parents[1]
INCLUDES = ROOT / "config/includes.chroot"
# Debian live-build's select_includes_chroot() rejects simultaneous content
# in includes.chroot and includes.chroot_after_packages: fail before rebuild.
ALTERNATE = ROOT / "config/includes.chroot_after_packages"
assert not ALTERNATE.exists() or not any(p.is_file() for p in ALTERNATE.rglob("*"))
CAL = INCLUDES / "etc/calamares"
SETTINGS = (CAL / "settings.conf").read_text()
BRAND = CAL / "branding/titanos"
DESC = (BRAND / "branding.desc").read_text()
QML = (BRAND / "show.qml").read_text()
PLYMOUTH = INCLUDES / "usr/share/plymouth/themes/titanos"
CONF = (INCLUDES / "etc/plymouth/plymouthd.conf").read_text()
SCRIPT = (PLYMOUTH / "titanos.script").read_text()
THEME = (PLYMOUTH / "titanos.plymouth").read_text()

assert SETTINGS.splitlines().count("branding: titanos") == 1
assert "branding: debian" not in SETTINGS
# A destructive install must retain a unique final confirmation while
# cancellation is allowed before committing to the target disk.
assert SETTINGS.splitlines().count("prompt-install: true") == 1
assert "prompt-install: false" not in SETTINGS.splitlines()
for required in ("- partition", "- mount", "- unpackfs", "- bootloader",
                 "- users", "- initramfs", "prompt-install: true",
                 "disable-cancel: false", "disable-cancel-during-exec: false",
                 "dont-chroot: false"):
    assert required in SETTINGS, required
assert "componentName: titanos" in DESC
assert "bootloaderEntryName: TitanOS" in DESC
for image in ("productLogo", "productIcon", "productWelcome"):
    assert f'{image}:' in DESC and '"titanos.svg"' in DESC
ElementTree.parse(BRAND / "titanos.svg")
assert "import calamares.slideshow 1.0" in QML
assert "file:///usr/share/plymouth/themes/titanos/titan-cosmos-boot.png" in QML
assert 'text: qsTr("TitanOS")' in QML
assert 'text: qsTr("Powered by Abhiram R Ajay")' in QML
assert "Image.PreserveAspectCrop" in QML
assert QML.count("{") == QML.count("}")
assert "Theme=titanos" in CONF
assert "ModuleName=script" in THEME
assert "ScriptFile=/usr/share/plymouth/themes/titanos/titanos.script" in THEME
assert 'Image("titan-cosmos-boot.png")' in SCRIPT
assert "screen_ratio" in SCRIPT and "art_ratio" in SCRIPT
assert "scale_factor" in SCRIPT and "cosmos_sprite.SetPosition" in SCRIPT
assert "cosmos_sprite.SetOpacity(0)" in SCRIPT
image = PLYMOUTH / "titan-cosmos-boot.png"
with image.open("rb") as handle:
    header = handle.read(24)
assert header[:8] == b"\x89PNG\r\n\x1a\n"
assert struct.unpack(">II", header[16:24]) == (3840, 2160)
assert image.stat().st_mode & 0o444 == 0o444, "Boot art must be readable by Plymouth and Calamares"
original = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos/titan-cosmos.svg"
wallpaper_markup = original.read_text(encoding="utf-8")
assert "TITANOS" in wallpaper_markup and "Powered by Abhiram R Ajay" in wallpaper_markup
assert hashlib.sha256(image.read_bytes()).digest() != hashlib.sha256(
    (PLYMOUTH / "cinematic-blackhole.png").read_bytes()).digest()
# Live boot must request the splash as well as bundle its Plymouth theme.
configure = (ROOT / "scripts/configure.sh").read_text()
assert '--bootappend-live "boot=live components quiet splash"' in configure
print("PASS: TitanOS installer and boot-splash source overlays are internally consistent.")
