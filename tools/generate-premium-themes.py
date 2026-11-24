#!/usr/bin/env python3
"""Generate four coordinated XFWM4 palettes and five new 4K vector backgrounds.

Keeps the existing Titan-Cosmos window theme and current raster wallpapers
untouched. All outputs are build-time assets for the *existing* live ISO.
"""
from __future__ import annotations

import importlib.util
import json
import math
import random

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/local/share/titanos/themes.json"
BACKGROUNDS = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos"
WINDOW_THEMES = ROOT / "config/includes.chroot/usr/share/themes"
spec = importlib.util.spec_from_file_location(
    "titanos_window_generator", ROOT / "tools/generate-window-theme.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def rgb(hexcolor):
    return tuple(int(hexcolor[i:i + 2], 16) for i in (1, 3, 5))


def wallpaper(theme):
    """A crisp 3840x2160 original composition, never enlarged from raster."""
    rng = random.Random("TitanOS-" + theme["id"])
    light = theme["light"]
    fg, bg = theme["fg"], theme["bg"]
    accent, secondary = theme["accent"], theme["accent2"]
    stars = []
    for _ in range(135):
        x, y = rng.randrange(55, 3785), rng.randrange(55, 2060)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        opacity = rng.uniform(.15, .64 if not light else .30)
        stars.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fg}" opacity="{opacity:.2f}"/>')
    title = theme["name"].split()[-1].upper()
    # The glow and ring shapes are deliberately vector based; no camera-like
    # raster upscaling, non-free fonts, animated desktop shader or network.
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="3840" height="2160" viewBox="0 0 3840 2160">
  <defs>
    <radialGradient id="sky" cx="71%" cy="42%" r="82%">
      <stop offset="0" stop-color="{theme["surface"]}"/>
      <stop offset=".62" stop-color="{bg}"/>
      <stop offset="1" stop-color="{theme["panel"]}"/>
    </radialGradient>
    <radialGradient id="haze">
      <stop offset="0" stop-color="{secondary}" stop-opacity=".36"/>
      <stop offset=".58" stop-color="{accent}" stop-opacity=".09"/>
      <stop offset="1" stop-color="{bg}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="planet" cx="35%" cy="25%" r="75%">
      <stop offset="0" stop-color="{theme["dock"]}"/>
      <stop offset=".55" stop-color="{bg}"/>
      <stop offset="1" stop-color="{theme["panel"]}"/>
    </radialGradient>
    <linearGradient id="orbit" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{accent}" stop-opacity=".12"/>
      <stop offset=".28" stop-color="{accent}" stop-opacity=".84"/>
      <stop offset=".65" stop-color="{secondary}" stop-opacity=".93"/>
      <stop offset="1" stop-color="{secondary}" stop-opacity=".12"/>
    </linearGradient>
    <linearGradient id="divider" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}" stop-opacity=".87"/>
      <stop offset="1" stop-color="{secondary}" stop-opacity=".03"/>
    </linearGradient>
  </defs>
  <rect width="3840" height="2160" fill="url(#sky)"/>
  <ellipse cx="2710" cy="1000" rx="1280" ry="1090" fill="url(#haze)"/>
  {"".join(stars)}
  <g transform="rotate(-27 2710 1070)">
    <ellipse cx="2710" cy="1070" rx="1130" ry="400" fill="none" stroke="{accent}" stroke-width="2" opacity=".26"/>
    <ellipse cx="2710" cy="1070" rx="1010" ry="355" fill="none" stroke="url(#orbit)" stroke-width="26"/>
    <ellipse cx="2710" cy="1070" rx="1075" ry="385" fill="none" stroke="{secondary}" stroke-width="5" opacity=".70"/>
  </g>
  <circle cx="2710" cy="1070" r="480" fill="url(#planet)" stroke="{accent}" stroke-width="5" stroke-opacity=".62"/>
  <circle cx="2710" cy="1070" r="425" fill="{bg}" stroke="{secondary}" stroke-width="2" opacity=".89"/>
  <path d="M120 1460 Q1020 1350 1930 1610" fill="none" stroke="{secondary}" stroke-width="3" opacity=".20"/>
  <rect x="200" y="670" width="9" height="605" rx="4" fill="{accent}"/>
  <text x="270" y="860" fill="{fg}" font-family="Noto Sans,DejaVu Sans,sans-serif"
    font-size="163" font-weight="750" letter-spacing="18">TITANOS</text>
  <rect x="271" y="922" width="780" height="4" fill="url(#divider)"/>
  <text x="273" y="1010" fill="{fg}" font-family="Noto Sans,DejaVu Sans,sans-serif"
    font-size="43" letter-spacing="3" opacity=".83">Powered by Abhiram R Ajay</text>
  <text x="273" y="1158" fill="{accent}" font-family="Noto Sans,DejaVu Sans,sans-serif"
    font-size="34" font-weight="650" letter-spacing="9">{"TITAN " + title}</text>
  <text x="273" y="1855" fill="{fg}" font-family="Noto Sans,DejaVu Sans,sans-serif"
    font-size="27" letter-spacing="5" opacity=".67">A WORLD OF YOUR OWN</text>
</svg>
'''
    target = BACKGROUNDS / ("titan-" + theme["id"] + ".svg")
    target.write_text(svg, encoding="utf-8")
    ET.parse(target)
    return target


def build_xfwm(theme):
    if theme["id"] == "cosmos":
        return None  # Preserve established, tested Cosmos frame assets.
    base.DEST = WINDOW_THEMES / ("Titan-" + theme["id"].title()) / "xfwm4"
    top, bottom = theme["top"], theme["bottom"]
    accent = rgb(theme["accent"])
    other = rgb(theme["accent2"])
    edge = theme["edge"]

    def title_color(y, active):
        fraction = min(y / 31.0, 1)
        if active:
            color = base.mix(top, bottom, fraction)
        else:
            color = base.mix(top, bottom, fraction * .7 + .15)
            color = base.mix(color, (96, 102, 113), .25)
        if y == 0:
            color = base.mix(color, edge, .55 if active else .28)
        if y == 31:
            color = base.mix(color, edge, .2)
        return (*color, 255)

    def border(name, w, h, active, side):
        line = (*edge, 237 if active else 160)
        shade = (*bottom, 245 if active else 224)
        def pixel(x, y):
            if side == "left" and x == 0:
                return line
            if side == "right" and x == w - 1:
                return line
            if side == "bottom" and y == h - 1:
                return line
            if side == "bottom-left" and (x == 0 or y == h - 1):
                return line
            if side == "bottom-right" and (x == w - 1 or y == h - 1):
                return line
            return shade
        base.png(base.DEST / name, w, h, pixel)

    def menu(name, active):
        def pixel(x, y):
            d = ((x - 12) / 8) ** 2 + ((y - 8) / 4.2) ** 2
            if .75 < d < 1.38:
                return (*accent, 235 if active else 155)
            if (x - 12) ** 2 + (y - 8) ** 2 < 8:
                return (*other, 236 if active else 135)
            return (0, 0, 0, 0)
        base.png(base.DEST / name, 24, 16, pixel)

    base.title_color = title_color
    base.border = border
    base.menu = menu
    base.COLORS = {
        "close": (220, 93, 110) if theme["light"] else (255, 119, 142),
        "hide": (190, 141, 49) if theme["light"] else (239, 194, 111),
        "maximize": other,
        "shade": accent,
        "stick": accent,
    }
    base.build()
    themerc = base.DEST / "themerc"
    text = themerc.read_text(encoding="utf-8")
    text = text.replace("TitanOS Cosmos Xfwm4", theme["name"] + " Xfwm4")
    text = text.replace("active_text_color=#eaf3ff",
                        "active_text_color=" + theme["text"])
    text = text.replace("inactive_text_color=#97a5be",
                        "inactive_text_color=" + theme["muted"])
    themerc.write_text(text, encoding="utf-8")
    return base.DEST


def main():
    metadata = json.loads(SOURCE.read_text(encoding="utf-8"))
    assert {t["id"] for t in metadata["themes"]} == {
        "obsidian", "aurora", "pearl", "imperial", "cosmos", "original"}
    BACKGROUNDS.mkdir(parents=True, exist_ok=True)
    for t in metadata["themes"]:
        if t["id"] == "original":
            continue  # Reuse the original raster and Cosmos decorations.
        asset = wallpaper(t)
        raster = GdkPixbuf.Pixbuf.new_from_file(str(asset))
        raster.savev(str(BACKGROUNDS / t["wallpaper"]), "png", [], [])
        frame = build_xfwm(t)
        print(t["name"], asset.name, frame.name if frame else "(existing Cosmos)")
    print("4 coordinated XFWM4 variants + 5 new 4K wallpapers; immutable Titan Original retained.")


if __name__ == "__main__":
    main()
