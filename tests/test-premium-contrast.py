#!/usr/bin/env python3
"""Check TitanOS theme foregrounds retain readable contrast in app windows."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
THEMES = json.loads((ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json").read_text())["themes"]

def luminance(rgb):
    channels = [int(rgb[i:i+2], 16) / 255.0 for i in (1, 3, 5)]
    r, g, b = [(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in channels]
    return .2126*r + .7152*g + .0722*b

def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)))
    return (y+.05)/(x+.05)

for t in THEMES:
    for background in ("bg", "surface", "panel"):
        ratio = contrast(t["fg"], t[background])
        assert ratio >= 4.5, (t["id"], "fg", background, round(ratio, 2))
    muted = contrast(t["muted"], t["bg"])
    assert muted >= 4.5, (t["id"], "muted", "bg", round(muted, 2))
print("PASS: five TitanOS palettes have readable foreground/background contrast (>= 4.5:1)")
