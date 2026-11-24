#!/usr/bin/env python3
"""Generate original TitanOS Cosmos Xfwm4 window frames with no external assets.

Deterministic, dependency-free PNGs: atmospheric navy titlebars, restrained
cyan active border, and accessible close/minimize/maximize glyphs.
Never modifies a live user's window-manager preferences.
"""
from __future__ import annotations
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "config/includes.chroot/usr/share/themes/Titan-Cosmos/xfwm4"

def png(path: Path, width: int, height: int, sample):
    """Encode a noninterlaced 8-bit RGBA PNG from a deterministic pixel callback."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(max(0, min(255, int(round(n)))) for n in sample(x, y))
    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xffffffff))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    path.write_bytes(data)

def mix(a, b, k):
    return tuple(a[i] * (1-k) + b[i] * k for i in range(3))

def title_color(y, active):
    t = y / 32
    top = (17, 27, 53) if active else (18, 24, 40)
    bottom = (11, 16, 31) if active else (13, 16, 26)
    rgb = mix(top, bottom, min(t, 1.0))
    if y == 0:
        rgb = (91, 118, 184) if active else (45, 58, 87)
    if y == 31:
        rgb = (46, 72, 112) if active else (33, 43, 60)
    return (*rgb, 255)

def title(name, width, height, active, side):
    def sample(x, y):
        val = title_color(y, active)
        if side == "top-left" and x < 5 and y < 5:
            if (x-5)**2 + (y-5)**2 > 25:
                return (0, 0, 0, 0)
        if side == "top-right" and x >= width-5 and y < 5:
            if (x-(width-6))**2 + (y-5)**2 > 25:
                return (0, 0, 0, 0)
        return val
    png(DEST / name, width, height, sample)

def border(name, w, h, active, edge):
    line = (84, 121, 180, 238) if active else (51, 65, 90, 210)
    shade = (14, 19, 34, 250) if active else (16, 19, 30, 238)
    def sample(x, y):
        if edge == "left":
            return line if x == 0 else shade
        if edge == "right":
            return line if x == w - 1 else shade
        if edge == "bottom":
            return line if y == h - 1 else shade
        if edge == "bottom-left":
            return line if x == 0 or y == h-1 else shade
        if edge == "bottom-right":
            return line if x == w-1 or y == h-1 else shade
        return shade
    png(DEST / name, w, h, sample)

def dist_segment(x, y, x1, y1, x2, y2):
    dx, dy = x2-x1, y2-y1
    t = max(0., min(1., ((x-x1)*dx + (y-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-(x1+t*dx), y-(y1+t*dy))

def glyph(x, y, kind):
    if kind == "close":
        return min(dist_segment(x,y,11,11,19,19),dist_segment(x,y,19,11,11,19)) < 1.25
    if kind == "hide":
        return dist_segment(x,y,10,15,20,15) < 1.35
    if kind == "maximize":
        return 0.9 <= max(abs(x-15),abs(y-15)) - 5.25 <= 2.5
    if kind == "shade":
        return (dist_segment(x,y,10,12,15,8) < 1.15 or
                dist_segment(x,y,15,8,20,12) < 1.15 or
                dist_segment(x,y,10,20,20,20) < 1.15)
    if kind == "stick":
        return (math.hypot(x-15,y-13) < 2.8 or
                dist_segment(x,y,15,16,15,22) < 1.2)
    return False

COLORS = {"close": (255, 119, 142), "hide": (239, 194, 111),
          "maximize": (103, 220, 206), "shade": (173, 187, 247),
          "stick": (173, 187, 247)}

def draw_button(name, kind, state, inactive):
    w = 22 if kind in ("shade", "stick") else 30
    h = 30
    cx = w / 2
    rgb = COLORS[kind]
    if inactive:
        rgb = mix(rgb, (128, 141, 170), .65)
    def pixel(x, y):
        # 4x antialias to preserve round highlights at 1080p and normal DPI.
        sums = [0., 0., 0., 0.]
        for oy in range(4):
            for ox in range(4):
                px,py=x+(ox+.5)/4,y+(oy+.5)/4
                xx = px - cx + 15
                radius = math.hypot(xx-15, py-15)
                background = state in ("prelight", "pressed")
                is_ring = 9.0 < radius < 10.2 and background
                is_glyph = glyph(xx,py,kind)
                if state == "pressed" and radius < 10:
                    color = (*mix(rgb, (19, 28, 52), .72), 255)
                elif is_glyph:
                    color = (*rgb, 255 if not inactive else 170)
                elif is_ring:
                    color = (*rgb, 140)
                elif background and radius < 10:
                    color = (*mix(rgb, (21, 30, 54), .77), 195)
                else:
                    color = (0,0,0,0)
                for i in range(4):
                    sums[i] += color[i] / 16
        return sums
    png(DEST / name, w, h, pixel)

def menu(name, active):
    def pixel(x,y):
        d = ((x-12)/8)**2 + ((y-8)/4.2)**2
        if 0.75 < d < 1.38:
            return (118,214,244,235 if active else 155)
        if (x-12)**2+(y-8)**2 < 8:
            return (146,129,235,236 if active else 135)
        return (0,0,0,0)
    png(DEST / name, 24, 16, pixel)

def build():
    DEST.mkdir(parents=True, exist_ok=True)
    for state in ("active", "inactive"):
        a = state == "active"
        for index in range(1, 6):
            title(f"title-{index}-{state}.png", 5, 32, a, "")
        for side in ("top-left", "top-right"):
            title(f"{side}-{state}.png", 6, 32, a, side)
        for edge, dimensions in (
            ("left", (5, 16)), ("right", (5, 16)),
            ("bottom", (16,5)), ("bottom-left", (6,6)),
            ("bottom-right", (6,6))
        ):
            border(f"{edge}-{state}.png", *dimensions, a, edge)
        for kind in ("close", "hide", "maximize", "shade", "stick"):
            draw_button(f"{kind}-{state}.png", kind, "normal", not a)
        menu(f"menu-{state}.png", a)
    for state in ("prelight", "pressed"):
        for kind in ("close", "hide", "maximize", "shade", "stick"):
            draw_button(f"{kind}-{state}.png", kind, state, False)
    menu("menu-pressed.png", True)
    (DEST / "themerc").write_text(
        "# TitanOS Cosmos Xfwm4 — original optical window decoration.\n"
        "button_offset=2\nbutton_spacing=3\n"
        "show_app_icon=true\nfull_width_title=true\n"
        "title_horizontal_offset=2\n"
        "active_text_color=#eaf3ff\n"
        "inactive_text_color=#97a5be\n"
        "title_shadow_active=false\ntitle_shadow_inactive=false\n"
        "shadow_delta_height=2\nshadow_delta_width=0\n"
        "shadow_delta_x=0\nshadow_delta_y=-4\n"
        "shadow_opacity=35\nframe_border_top=2\n",
        encoding="utf-8")
    print(f"Generated {len(list(DEST.glob('*.png')))} original Xfwm4 PNG assets.")

if __name__ == "__main__":
    build()
