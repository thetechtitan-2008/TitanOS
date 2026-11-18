#!/usr/bin/env python3
"""Static validation of TitanOS source assets, without installing or mounting disks."""
from __future__ import annotations
import ast
import configparser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FILES = ROOT / "config/includes.chroot"
ICONS = FILES / "usr/share/icons/Titan-Cosmos"

for path in sorted(FILES.rglob("*.svg")):
    ET.parse(path)
boot_splash = ROOT / "config/bootloaders/splash.svg"
ET.parse(boot_splash)
assert "TITAN OS" in boot_splash.read_text(encoding="utf-8")
print("PASS: desktop and bootloader SVG artwork is well-formed XML")

# The binary stage copies these overrides over Debian live-build templates.
# Validate the placeholder names rather than hardcoding kernel/initrd filenames.
boot = ROOT / "config/bootloaders"
bios_menu = (boot / "syslinux_common/menu.cfg").read_text(encoding="utf-8")
bios_live = (boot / "syslinux_common/live.cfg.in").read_text(encoding="utf-8")
efi_theme = (boot / "grub-pc/live-theme/theme.txt").read_text(encoding="utf-8")
assert "TitanOS" in bios_menu and "include live.cfg" in bios_menu
assert "include stdmenu.cfg" in bios_menu
assert all(token in bios_live for token in ("@FLAVOUR@", "@LINUX@", "@INITRD@", "@APPEND_LIVE@", "@APPEND_LIVE_FAILSAFE@"))
assert "TitanOS" in efi_theme and "desktop-image:" in efi_theme
assert (boot / "grub-pc/theme.cfg").is_file()
print("PASS: BIOS and EFI bootloader branding templates preserve boot options")

theme_path = ICONS / "index.theme"
theme = configparser.ConfigParser(interpolation=None)
theme.read(theme_path)
assert theme["Icon Theme"]["Name"] == "TitanOS Cosmos"
dirs = theme["Icon Theme"]["Directories"].split(",")
for directory in dirs:
    assert (ICONS / directory).is_dir(), f"Missing theme directory: {directory}"
    assert directory in theme, f"Missing icon theme metadata: {directory}"
assert "Papirus-Dark" in theme["Icon Theme"]["Inherits"]
print("PASS: icon-theme directories and fallback are consistent")

for path in sorted(FILES.rglob("*.desktop")):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read(path)
    assert parser.has_section("Desktop Entry"), f"Missing desktop group: {path}"
    entry = parser["Desktop Entry"]
    assert entry.get("Type") in {"Application", "Link", "Directory"}
    assert entry.get("Name")
    if entry.get("Type") == "Application":
        assert entry.get("Exec") or entry.get("DBusActivatable") == "true"
print("PASS: desktop entry syntax and required keys")

for path in sorted(FILES.rglob("*.xml")):
    ET.parse(path)
print("PASS: Xfce XML configuration parses")

for path in sorted(FILES.rglob("*.py")):
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
print("PASS: bundled Python syntax parses")

list_dir = ROOT / "config/package-lists"
seen = set()
for path in sorted(list_dir.glob("*.list.chroot")):
    for line in path.read_text(encoding="utf-8").splitlines():
        package = line.strip()
        if not package or package.startswith("#"):
            continue
        assert not any(char.isspace() for char in package), (path, package)
        seen.add(package)
for package in ("network-manager", "blueman", "bluez", "firmware-iwlwifi",
                "xfce4-taskmanager", "calamares"):
    assert package in seen, f"Missing critical package: {package}"
print("PASS: critical connectivity, performance and installer package names present")
