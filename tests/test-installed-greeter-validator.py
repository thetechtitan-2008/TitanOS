#!/usr/bin/env python3
"""Negative and positive visual acceptance cases for disposable QEMU greeter."""
from pathlib import Path
import importlib.util
import tempfile
import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "tests/verify-installed-uefi-greeter.py"
spec = importlib.util.spec_from_file_location("greeter_validator", PATH)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)
good = ROOT / "docs/evidence/stage5-installed-uefi-greeter-ephemeral-20261122.png"
background, overlay = validator.compare(good)
assert background <= 3 and overlay >= 25

with tempfile.TemporaryDirectory(prefix="titanos-greeter-failures-") as tmp:
    fake = Path(tmp) / "wallpaper-only.png"
    source = GdkPixbuf.Pixbuf.new_from_file(str(validator.ART))
    source = source.scale_simple(1920, 1080, GdkPixbuf.InterpType.BILINEAR)
    source.savev(str(fake), "png", [], [])
    try:
        validator.compare(fake)
    except AssertionError as error:
        assert "Login controls" in str(error)
    else:
        raise AssertionError("Wallpaper-only frame was incorrectly accepted")

    black = Path(tmp) / "black-frame.png"
    blank = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 1920, 1080)
    blank.fill(0x000000ff)
    blank.savev(str(black), "png", [], [])
    try:
        validator.compare(black)
    except AssertionError as error:
        assert "background" in str(error)
    else:
        raise AssertionError("Black frame was incorrectly accepted")

print("PASS: real greeter screenshot accepted; wallpaper-only and black frames rejected")
