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

# Earlier screenshots passed merely because the correct wallpaper painted,
# even though Pearl had invisible dark text on a dark Welcome background and
# Imperial retained Pearl's white cards. Exercise the new independent
# window/card palette samples so a mixed theme can never score as a pass.
def paint_sample(image, x, y, rgb):
    patch = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 12, 12)
    patch.fill(int(rgb[1:] + "FF", 16))
    patch.copy_area(0, 0, 12, 12, image, x - 6, y - 6)

for theme in catalog:
    mock = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, *validator.SIZE)
    mock.fill(int(theme["bg"][1:] + "FF", 16))
    for x, y in validator.WELCOME_CARD_SAMPLES:
        paint_sample(mock, x, y, theme["surface"])
    root_mae, card_mae = validator.compare_welcome_palette(mock, theme["id"])
    assert root_mae == 0 and card_mae == 0
    if theme["id"] == "pearl":
        # Exact historical bug: cards show Pearl, but Welcome stays navy.
        for x, y in validator.WELCOME_ROOT_SAMPLES:
            paint_sample(mock, x, y, "#070b18")
    elif theme["id"] == "imperial":
        # Exact historical bug: green background but previous white cards.
        for x, y in validator.WELCOME_CARD_SAMPLES:
            paint_sample(mock, x, y, "#ffffff")
    else:
        continue
    try:
        validator.compare_welcome_palette(mock, theme["id"])
    except AssertionError as exc:
        assert "stale or wrong" in str(exc), exc
    else:
        raise AssertionError(f"Mixed Welcome palette was accepted for {theme['id']}")

# Real exact-QEMU screenshots from run 44998105843: the old validator
# correctly recognized the wallpaper and painted GTK body but MISSED the
# invisible Pearl headline and white Imperial cards. Preserve both genuine
# defective frames as small, immutable negative tests (not example designs).
for name, palette in (
    ("stage5-welcome-stale-pearl-1080p.png", "pearl"),
    ("stage5-welcome-stale-imperial-1080p.png", "imperial"),
):
    frame = GdkPixbuf.Pixbuf.new_from_file(str(ROOT / "tests/fixtures" / name))
    expected_wallpaper = validator.expected_background(palette)
    assert validator.compare_exterior(frame, expected_wallpaper, palette) <= 3
    assert validator.compare(frame, expected_wallpaper, palette)[0] >= 5
    try:
        validator.compare_welcome_palette(frame, palette)
    except AssertionError as exc:
        assert "stale or wrong" in str(exc), (name, exc)
    else:
        raise AssertionError(f"Known defective real guest screenshot accepted: {name}")

print("PASS: strict full-window palette rejects two real faulty guest captures and synthetic mixed themes")
