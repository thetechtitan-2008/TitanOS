#!/usr/bin/env python3
"""Verify six selectable TitanOS themes have real, deterministic vector icons.

Source-only acceptance: this does not claim GPU hardware or desktop rendering.
"""
import configparser
import hashlib
import importlib.util
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ICONS = ROOT / "config/includes.chroot/usr/share/icons"
DATA = ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json"
BGS = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos"
SPEC = importlib.util.spec_from_file_location("titan_icon_generator", ROOT / "tools/generate-theme-icons.py")
generator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generator)
themes = json.loads(DATA.read_text(encoding="utf-8"))["themes"]
assert {t["id"] for t in themes} == {
    "original", "obsidian", "aurora", "pearl", "imperial", "cosmos"}
assert {t["icon"] for t in themes} == {
    "Titan-Cosmos", "Titan-Obsidian", "Titan-Aurora", "Titan-Pearl", "Titan-Imperial"}

wallpaper = BGS / "cinematic-blackhole.png"
assert hashlib.sha256(wallpaper.read_bytes()).hexdigest() == (
    "4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d")
originals = sorted((ICONS / "Titan-Cosmos").glob("**/*.svg"))
assert len(originals) >= 68
# Real package-specific desktop IDs must resolve to the same crisp vector
# as their TitanOS Featured App card, rather than a missing-icon fallback.
app_aliases = {
    "multimedia-video-player": ("parole", "org.xfce.parole"),
    "image-x-generic": ("ristretto", "org.xfce.ristretto"),
    "accessories-calculator": ("galculator",),
    "x-office-calendar": ("gsimplecal",),
}
for generic, aliases in app_aliases.items():
    primary = ICONS / "Titan-Cosmos/scalable/apps" / (generic + ".svg")
    ET.parse(primary)
    for alias in aliases:
        target = primary.parent / (alias + ".svg")
        assert target.read_bytes() == primary.read_bytes(), (generic, alias)
count = 0
for theme in themes:
    index = ICONS / theme["icon"] / "index.theme"
    parser = configparser.ConfigParser(interpolation=None)
    assert parser.read(index), index
    assert parser["Icon Theme"]["Name"]
    assert "hicolor" in parser["Icon Theme"]["Inherits"]
    if theme["id"] in ("original", "cosmos"):
        assert theme["icon"] == "Titan-Cosmos"
        continue
    assert parser["Icon Theme"]["Name"] == theme["name"]
    for original in originals:
        output = ICONS / theme["icon"] / original.relative_to(ICONS / "Titan-Cosmos")
        assert output.is_file() and not output.is_symlink(), output
        data = output.read_text(encoding="utf-8")
        ET.fromstring(data)
        expected = generator.HEX.sub(
            lambda match: generator.tint(match.group(0), theme),
            original.read_text(encoding="utf-8"))
        assert data == expected, ("Stale or missing palette icon", theme["id"], output)
        count += 1
for theme in themes:
    if theme["id"] == "original":
        assert theme["wallpaper"] == "cinematic-blackhole.png"
        assert theme["xfwm"] == "Titan-Cosmos"
print(f"PASS: six coordinated icon families; {count} independently verified themed SVG icons; Titan Original unchanged.")
