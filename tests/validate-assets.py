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
print("PASS: SVG artwork is well-formed XML")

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
