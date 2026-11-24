#!/usr/bin/env python3
"""Verify a disposable TitanOS installed greeter frame, without OCR or login.

Checks that the genuine, unchanged Titan Original artwork fills the 1920x1080
desktop and a non-wallpaper center UI has appeared. This is only a greeter
paint test: it does not establish authentication, app usability or persistence.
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
EXPECTED_SHA256 = "4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d"
WIDTH, HEIGHT = 1920, 1080
BACKGROUND_X = (90, 270, 480, 650, 1370, 1620, 1790)
BACKGROUND_Y = (90, 230, 350, 720, 890, 1000)
CENTER_X = (805, 855, 920, 1040, 1120)
CENTER_Y = (465, 525, 585)


def pixel(pixbuf, x: int, y: int) -> tuple[int, int, int]:
    stride = pixbuf.get_rowstride()
    offset = y * stride + x * pixbuf.get_n_channels()
    return tuple(pixbuf.get_pixels()[offset:offset + 3])


def compare(frame_path: Path, background_path: Path = ART) -> tuple[float, float]:
    if hashlib.sha256(ART.read_bytes()).hexdigest() != EXPECTED_SHA256:
        raise AssertionError("The original Titan wallpaper changed unexpectedly")
    screen = GdkPixbuf.Pixbuf.new_from_file(str(frame_path))
    if (screen.get_width(), screen.get_height()) != (WIDTH, HEIGHT):
        raise AssertionError("Installed greeter is not displaying 1920x1080")
    wallpaper = GdkPixbuf.Pixbuf.new_from_file(str(background_path))
    wallpaper = wallpaper.scale_simple(WIDTH, HEIGHT, GdkPixbuf.InterpType.BILINEAR)

    def mean_difference(xs, ys):
        errors = []
        for x in xs:
            for y in ys:
                s, a = pixel(screen, x, y), pixel(wallpaper, x, y)
                errors.append(sum(abs(m - n) for m, n in zip(s, a)) / 3)
        return sum(errors) / len(errors)

    background_difference = mean_difference(BACKGROUND_X, BACKGROUND_Y)
    center_difference = mean_difference(CENTER_X, CENTER_Y)
    if background_difference > 3:
        raise AssertionError(
            f"Installed background does not match original art: MAE {background_difference:.2f}")
    if center_difference < 25:
        raise AssertionError(
            f"Login controls have not appeared at image center: MAE {center_difference:.2f}")
    return background_difference, center_difference


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("png", type=Path, help="Captured QEMU screenshot of installed greeter")
    parser.add_argument("--current-image", action="store_true",
                        help="Use the current build's configured LightDM background")
    args = parser.parse_args()
    background_path = ART
    if args.current_image:
        import configparser
        config = configparser.ConfigParser()
        image_root = ROOT / "config/includes.chroot"
        config.read(image_root / "etc/lightdm/lightdm-gtk-greeter.conf.d/50-titanos.conf")
        background_path = image_root / config["greeter"]["background"].lstrip("/")
        # Prefer the pixel-identical shipped raster on headless CI machines.
        if background_path.suffix == ".svg" and background_path.with_suffix(".png").is_file():
            background_path = background_path.with_suffix(".png")
    try:
        bg, center = compare(args.png, background_path)
    except (AssertionError, OSError, GLib.Error) as exc:
        print(f"NOT ACCEPTED: {exc}", file=sys.stderr)
        raise SystemExit(1)
    print(
        f"PASS: installed greeter at 1920x1080, reference wallpaper MAE {bg:.2f}, "
        f"center UI difference {center:.2f}; authentication/reboot preferences NOT tested")
