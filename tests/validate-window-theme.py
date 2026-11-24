#!/usr/bin/env python3
"""Inspect complete original TitanOS Cosmos Xfwm4 window-theme source assets."""
from pathlib import Path
import struct
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "config/includes.chroot/usr/share/themes/Titan-Cosmos/xfwm4"
assert THEME.is_dir()
assert len(list(THEME.glob("*.png"))) == 47, "Missing required Xfwm4 theme assets"

def inspect_png(path: Path, width: int, height: int) -> None:
    raw = path.read_bytes()
    assert raw.startswith(b"\x89PNG\r\n\x1a\n"), path
    assert len(raw) > 80, path
    got_w, got_h, depth, color = struct.unpack(">IIBB", raw[16:26])
    assert (got_w, got_h, depth, color) == (width, height, 8, 6), path
    pos = 8
    parts = []
    while pos < len(raw):
        chunk_len = struct.unpack(">I", raw[pos:pos+4])[0]
        tag = raw[pos+4:pos+8]
        data = raw[pos+8:pos+8+chunk_len]
        crc = struct.unpack(">I", raw[pos+8+chunk_len:pos+12+chunk_len])[0]
        assert zlib.crc32(tag + data) & 0xffffffff == crc, path
        if tag == b"IDAT":
            parts.append(data)
        pos += 12 + chunk_len
        if tag == b"IEND":
            break
    payload = zlib.decompress(b"".join(parts))
    assert len(payload) == height * (1 + width * 4), path

for state in ("active", "inactive"):
    for index in range(1, 6):
        inspect_png(THEME / f"title-{index}-{state}.png", 5, 32)
    for side in ("top-left", "top-right"):
        inspect_png(THEME / f"{side}-{state}.png", 6, 32)
    for name, dims in (
        ("left", (5,16)), ("right",(5,16)), ("bottom",(16,5)),
        ("bottom-left",(6,6)),("bottom-right",(6,6)),
    ):
        inspect_png(THEME / f"{name}-{state}.png", *dims)
    for button in ("close", "hide", "maximize", "shade", "stick"):
        w = 22 if button in ("shade", "stick") else 30
        inspect_png(THEME / f"{button}-{state}.png", w, 30)
    inspect_png(THEME / f"menu-{state}.png", 24, 16)

for state in ("pressed", "prelight"):
    for button in ("close", "hide", "maximize", "shade", "stick"):
        w = 22 if button in ("shade", "stick") else 30
        inspect_png(THEME / f"{button}-{state}.png", w, 30)
inspect_png(THEME / "menu-pressed.png", 24, 16)

styles = (THEME / "themerc").read_text()
assert "active_text_color=#eaf3ff" in styles
assert "button_spacing=3" in styles
wm = ROOT / "config/includes.chroot/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml"
xml = ET.parse(wm).getroot()
theme = xml.find("./property[@name='general']/property[@name='theme']")
assert theme is not None and theme.get("value") == "Titan-Cosmos"
startup = (ROOT / "config/includes.chroot/usr/local/share/titanos/apply-desktop.sh").read_text()
assert "set_setting xfwm4 /general/theme string Titan-Cosmos" in startup
welcome = (ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py").read_text()
assert "Gtk.StackTransitionType.CROSSFADE" in welcome
# Verify a short animated transition and a zero-duration reduced-motion path.
import re
motion = re.search(r"set_transition_duration\((\d+) if enabled else 0\)", welcome)
assert motion and 90 <= int(motion.group(1)) <= 150, "Welcome navigation must retain responsive motion"
assert "Gtk.StackTransitionType.NONE" in welcome
assert 'notify::gtk-enable-animations' in welcome
assert "welcome_geometry(" in welcome
assert "screen.get_width(), screen.get_height()" in welcome
assert "self.columns = 1 if self._compact else 2" in welcome
assert "min(width, 540 if compact else 680)" in welcome
# GTK4/libadwaita applications must request dark mode independently from
# Xfce's GTK3 Arc-Dark theme, without resetting existing user preferences.
assert "gsettings writable org.gnome.desktop.interface color-scheme" in startup
assert "gsettings set org.gnome.desktop.interface color-scheme prefer-dark" in startup
assert startup.index('[ -f "$MARKER" ] && exit 0') < startup.index("gsettings set org.gnome.desktop.interface color-scheme prefer-dark")

print("PASS: 47 valid original Xfwm4 assets; theme defaults; responsive Welcome with accessible reduced motion.")
