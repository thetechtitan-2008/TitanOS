#!/usr/bin/env python3
"""Pure pixel regressions: no live VM, OCR, disk install or host setting writes."""
import importlib.util
from pathlib import Path

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / "tests/verify-live-welcome-frame.py"
spec = importlib.util.spec_from_file_location("titanos_live_window_verifier", path)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

wall = validator.wallpaper()
assert validator.compare_exterior(wall, validator.wallpaper(), "original") == 0
try:
    validator.compare(wall, validator.wallpaper())
except AssertionError as exc:
    assert "BODY did not paint" in str(exc)
else:
    raise AssertionError("Wallpaper-only and titlebar-only frames were incorrectly accepted")

# Simulate a fully painted centered GTK Welcome without touching a user desktop.
valid = validator.wallpaper()
body = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 1040, 680)
body.fill(0x0E1832FF)
body.copy_area(0, 0, 1040, 680, valid, 440, 200)
average, samples = validator.compare(valid, validator.wallpaper())
assert average > 15 and samples >= 15
assert validator.compare_exterior(valid, validator.wallpaper(), "original") == 0

# Faking a different theme must not pass merely because Welcome painted.
try:
    validator.compare_exterior(valid, validator.expected_background("pearl"), "pearl")
except AssertionError as exc:
    assert "NOT visible outside Welcome" in str(exc)
else:
    raise AssertionError("Original wallpaper was accepted as Titan Pearl")

# A real Obsidian screenshot was accepted as Aurora by the earlier tolerance.
try:
    validator.compare_exterior(validator.expected_background("obsidian"),
                               validator.expected_background("aurora"), "aurora")
except AssertionError:
    pass
else:
    raise AssertionError("Obsidian was accepted as Aurora")

# Verify the lighter premium frame predicate can accept a painted body and
# a high-contrast hero label on every current shipped wallpaper, including
# the five lossless pre-rendered PNG variants.
import json
catalog = json.loads((ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json").read_text())["themes"]
for theme in catalog:
    if theme["id"] == "original":
        continue
    art = validator.expected_background(theme["id"])
    preview = validator.expected_background(theme["id"])
    bg = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 1040, 680)
    bg.fill(int(theme["bg"][1:] + "FF", 16))
    bg.copy_area(0, 0, 1040, 680, preview, 440, 200)
    title = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 300, 16)
    title.fill(int(theme["fg"][1:] + "FF", 16))
    title.copy_area(0, 0, 300, 16, preview, 735, 326)
    average, marks = validator.compare(preview, art, theme["id"])
    assert average >= 5 and marks >= 2, (theme["id"], average, marks)
    assert validator.compare_exterior(preview, art, theme["id"]) == 0

print("PASS: live-frame verifier rejects bare/wrong wallpaper, accepts painted Original and all five premium palettes")
