#!/usr/bin/env python3
"""Rasterize existing Titan Cosmos vector branding for the Plymouth splash.

This is a deterministic image transformation within the existing OS sources.
It does not touch the installed host OS or any storage device.
"""
from pathlib import Path
import os
import tempfile
import gi

gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "config/includes.chroot/usr/share/backgrounds/titanos/titan-cosmos.svg"
DEST = ROOT / "config/includes.chroot/usr/share/plymouth/themes/titanos/titan-cosmos-boot.png"

def main():
    source = SOURCE.read_text(encoding="utf-8")
    if "TITANOS" not in source or "Powered by Abhiram R Ajay" not in source:
        raise RuntimeError("Boot source lacks the official TitanOS branding")
    pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(SOURCE), 3840, 2160, True)
    if (pixbuf.get_width(), pixbuf.get_height()) != (3840, 2160):
        raise RuntimeError("Plymouth source did not rasterize at native 4K")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(suffix=".png", dir=DEST.parent)
    os.close(fd)
    try:
        pixbuf.savev(temporary, "png", [], [])
        os.chmod(temporary, 0o644)  # Plymouth/installer read it without special privileges.
        os.replace(temporary, DEST)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print(f"PASS: native 4K TitanOS boot image created: {DEST} ({DEST.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
