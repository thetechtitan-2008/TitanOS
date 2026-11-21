#!/usr/bin/env python3
"""Generate *real*, theme-specific vector app/status icons from TitanOS originals.

Leaves Titan-Cosmos and the user's Titan Original icon artwork untouched.
Only predeclared theme folders inside the project source tree are written.
"""
from __future__ import annotations

import colorsys
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "config/includes.chroot/usr/share/icons/Titan-Cosmos"
ICONS = BASE.parent
MANIFEST = ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json"
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def rgb(value):
    return tuple(int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))


def mix(one, two, amount):
    return tuple(a * (1 - amount) + b * amount for a, b in zip(one, two))


def tint(value, theme):
    color = rgb(value)
    hue, saturation, brightness = colorsys.rgb_to_hsv(*color)
    bg, surface = rgb(theme["bg"]), rgb(theme["surface"])
    foreground = rgb(theme["fg"])
    accent = rgb(theme["accent"])
    accent2 = rgb(theme["accent2"])
    if brightness < 0.22:
        result = mix(bg, surface, 0.18 + brightness * 2.4)
    elif saturation < 0.17:
        result = mix(surface, foreground, max(0.20, min(0.96, brightness)))
    else:
        destination = accent2 if 0.45 <= hue < 0.69 else accent
        if brightness < 0.46:
            result = mix(surface, destination, 0.35 + brightness * 0.7)
        elif brightness > 0.82:
            result = mix(destination, foreground, (brightness - 0.82) * 1.8)
        else:
            result = mix(destination, surface, 0.10)
    return "#" + "".join(f"{round(max(0, min(1, part)) * 255):02x}" for part in result)


def main():
    all_themes = json.loads(MANIFEST.read_text(encoding="utf-8"))["themes"]
    originals = sorted(BASE.glob("**/*.svg"))
    assert len(originals) >= 50, "Refusing to generate from an incomplete base family"
    count = 0
    for theme in all_themes:
        if theme["id"] in ("original", "cosmos"):
            continue
        name = theme["icon"]
        assert name == "Titan-" + theme["id"].title(), name
        dest = ICONS / name
        assert not dest.is_symlink(), "Refusing symlink icon destination"
        index = (BASE / "index.theme").read_text(encoding="utf-8")
        index = index.replace("Name=TitanOS Cosmos", "Name=" + theme["name"])
        fallback = ("Papirus,hicolor" if theme["light"] else
                    "Titan-Cosmos,Papirus-Dark,hicolor")
        index = index.replace("Inherits=Papirus-Dark,hicolor", "Inherits=" + fallback)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.theme").write_text(index, encoding="utf-8")
        for original in originals:
            target = dest / original.relative_to(BASE)
            target.parent.mkdir(parents=True, exist_ok=True)
            assert not target.is_symlink(), "Refusing symlink icon output"
            source = original.read_text(encoding="utf-8")
            recolored = HEX.sub(lambda match: tint(match.group(0), theme), source)
            target.write_text(recolored, encoding="utf-8")
            count += 1
        print(f"{theme['name']}: {len(originals)} theme-tinted SVG icon assets")
    print(f"PASS: {count} premium SVG icon assets; Titan Original unchanged")


if __name__ == "__main__":
    main()
