#!/usr/bin/env python3
"""Reject wallpaper-only/titlebar-only live TitanOS screenshots at 1080p.

This checks actual framebuffer pixels, not QEMU's advertised EDID. The
original wallpaper SHA is locked; the central GTK window must demonstrably
paint over it. This is not a user-login, 4K FPS, or GPU acceleration test.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png"
EXPECTED_ART_HASH = "4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d"
SIZE = (1920, 1080)
# This region is the substantial GTK Welcome content, below its titlebar.
# Bare wallpaper, a frozen desktop and titlebar-only frames must fail.
BODY_X = (590, 690, 790, 890, 990, 1090, 1190, 1290, 1390)
BODY_Y = (320, 332, 410, 500, 590, 680, 770)
# Every sample falls outside the centered 1040x680 Welcome window and panel.
EXTERIOR = tuple((x, y) for x in (100, 220, 1690, 1810)
                 for y in (140, 300, 650, 900))
# Default centered 1040×680 Welcome window (1080p, 1×). These uncovered
# spots are neither text nor hovered items in the cloud smoke UI.
WELCOME_ROOT_SAMPLES = ((1400, 290), (1410, 330), (1390, 390))
WELCOME_CARD_SAMPLES = ((1290, 450), (1360, 775))


def pixel(image: GdkPixbuf.Pixbuf, x: int, y: int) -> tuple[int, int, int]:
    offset = y * image.get_rowstride() + x * image.get_n_channels()
    return tuple(image.get_pixels()[offset: offset + 3])


def wallpaper() -> GdkPixbuf.Pixbuf:
    if hashlib.sha256(ART.read_bytes()).hexdigest() != EXPECTED_ART_HASH:
        raise AssertionError("Titan Original wallpaper SHA256 changed")
    return GdkPixbuf.Pixbuf.new_from_file(str(ART)).scale_simple(
        *SIZE, GdkPixbuf.InterpType.BILINEAR)


def compare(screen: GdkPixbuf.Pixbuf, art: GdkPixbuf.Pixbuf,
            theme: str = "original") -> tuple[float, int]:
    if (screen.get_width(), screen.get_height()) != SIZE:
        raise AssertionError("Live guest screenshot is not actual 1920x1080")
    diffs = [
        sum(abs(a - b) for a, b in zip(pixel(screen, x, y), pixel(art, x, y))) / 3
        for x in BODY_X for y in BODY_Y
    ]
    mean = sum(diffs) / len(diffs)
    changed = sum(delta > 25 for delta in diffs)
    # The black-hole artwork is highly detailed; 15/15 is a reliable strong
    # proof for Original. Premium backgrounds can be almost the same color as
    # the theme surface, so use a weaker *overlay presence* check there; the
    # exterior still must match the exact selected theme background.
    min_mean, min_changed = (15, 15) if theme == "original" else (5, 2)
    if mean < min_mean or changed < min_changed:
        raise AssertionError(
            f"GTK Welcome BODY did not paint over wallpaper: "
            f"center MAE {mean:.2f}, changed pixels {changed}/{len(diffs)}")
    return mean, changed


def compare_exterior(screen: GdkPixbuf.Pixbuf, background: GdkPixbuf.Pixbuf,
                     expected: str) -> float:
    if (screen.get_width(), screen.get_height()) != SIZE:
        raise AssertionError("Screenshot is not the requested 1920x1080")
    delta = [
        sum(abs(a - b) for a, b in zip(pixel(screen, x, y), pixel(background, x, y))) / 3
        for x, y in EXTERIOR
    ]
    mean = sum(delta) / len(delta)
    if mean > 3:
        raise AssertionError(
            f"Selected {expected} wallpaper is NOT visible outside Welcome: "
            f"exterior MAE {mean:.2f}")
    return mean


def compare_welcome_palette(screen: GdkPixbuf.Pixbuf, theme: str) -> tuple[float, float]:
    """Confirm the *whole* Welcome follows the selected palette.

    Earlier theme tests only checked the wallpaper and any painted GTK body.
    The Pearl wallpaper would pass while the window remained dark (invisible
    dark text), and Imperial passed with Pearl's white sidebar/cards. Sample
    stable, non-hovered content at our already-fixed 1080p Welcome geometry.
    This is a screenshot/pixel gate, not an RGB assumption about another app.
    """
    import json
    manifest = ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json"
    entries = json.loads(manifest.read_text(encoding="utf-8"))["themes"]
    selected = next((item for item in entries if item.get("id") == theme), None)
    if selected is None:
        raise AssertionError(f"Unknown Welcome theme {theme}")
    if (screen.get_width(), screen.get_height()) != SIZE:
        raise AssertionError("Welcome palette check requires actual 1920x1080")
    # Uncovered window background and non-hovered card/notice surfaces.
    # Source CSS has matching window.titan and .titan .card declarations.
    root_coords = WELCOME_ROOT_SAMPLES
    card_coords = WELCOME_CARD_SAMPLES
    def distance(key, coords):
        expected = bytes.fromhex(selected[key].removeprefix("#"))
        return sum(sum(abs(a - b) for a, b in
                       zip(pixel(screen, x, y), expected)) / 3
                   for x, y in coords) / len(coords)
    root_error = distance("bg", root_coords)
    card_error = distance("surface", card_coords)
    if root_error > 12 or card_error > 16:
        raise AssertionError(
            f"Welcome has stale or wrong {theme} colors: "
            f"window MAE {root_error:.2f}, card MAE {card_error:.2f}")
    return root_error, card_error


def expected_background(theme: str) -> GdkPixbuf.Pixbuf:
    if theme == "original":
        return wallpaper()
    # Source themes can use either original SVGs or pre-rasterized 4K PNGs
    # to reduce software-rendered Xfdesktop repaint latency. Always inspect
    # the CURRENT theme manifest rather than assuming SVG is the active art.
    import json
    manifest = ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json"
    entries = json.loads(manifest.read_text(encoding="utf-8"))["themes"]
    selected = next((item for item in entries if item.get("id") == theme), None)
    if selected is None:
        raise AssertionError(f"Unrecognized palette: {theme}")
    name = selected.get("wallpaper", f"titan-{theme}.svg")
    if (not isinstance(name, str) or Path(name).name != name or
            Path(name).suffix.lower() not in (".svg", ".png")):
        raise AssertionError("Unsafe or invalid wallpaper asset identifier")
    source = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos" / name
    if not source.is_file():
        raise AssertionError(f"Missing selected wallpaper for {theme}: {name}")
    return GdkPixbuf.Pixbuf.new_from_file(str(source)).scale_simple(
        *SIZE, GdkPixbuf.InterpType.BILINEAR)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("png", type=Path, help="Real QMP screenshot from a diskless TitanOS guest")
    parser.add_argument("--theme", choices=("original", "obsidian", "aurora",
                        "pearl", "imperial", "cosmos"), default="original")
    args = parser.parse_args()
    try:
        screen = GdkPixbuf.Pixbuf.new_from_file(str(args.png))
        background = expected_background(args.theme)
        exterior = compare_exterior(screen, background, args.theme)
        center, changed = compare(screen, background, theme=args.theme)
        root_error, card_error = compare_welcome_palette(screen, args.theme)
    except (AssertionError, OSError, GLib.Error) as exc:
        print(f"NOT ACCEPTED: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: 1080p {args.theme} desktop wallpaper exterior MAE {exterior:.2f}, "
          f"GTK Welcome center MAE {center:.2f}, changed {changed} samples, "
          f"palette window/card MAE {root_error:.2f}/{card_error:.2f}; "
          "this does NOT prove GPU FPS, installed-system reboot or app latency")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
