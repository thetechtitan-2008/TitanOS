#!/usr/bin/env python3
"""Unit guards for screenshots of nonprogressing TitanOS previews."""
import importlib.util
import os
from pathlib import Path
import struct
import tempfile
import zlib

SRC = Path(__file__).with_name("verify-preview-liveness.py")
spec = importlib.util.spec_from_file_location("titan_liveness", SRC)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def png(path, rgb):
    def chunk(kind, contents):
        return (struct.pack(">I", len(contents)) + kind + contents
                + struct.pack(">I", zlib.crc32(kind + contents)))
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    scanline = b"\x00" + bytes(rgb) * 2
    path.write_bytes(mod.PNG_MAGIC + chunk(b"IHDR", ihdr)
                     + chunk(b"IDAT", zlib.compress(scanline * 2))
                     + chunk(b"IEND", b""))


with tempfile.TemporaryDirectory(prefix="titan-liveness-") as directory:
    root = Path(directory)
    before, after = root / "before.png", root / "after.png"
    png(before, (1, 2, 3))
    png(after, (1, 2, 3))
    os.utime(before, (100, 100))
    os.utime(after, (180, 180))
    code, text = mod.assess(before, after, (2, 2), 60)
    assert code == 2 and "SUSPECTED GUEST STALL" in text
    code, text = mod.assess(before, after, (1920, 1080), 60)
    assert code == 2 and "expected guest framebuffer" in text
    png(after, (4, 5, 6))
    os.utime(after, (180, 180))
    code, text = mod.assess(before, after, (2, 2), 60)
    assert code == 0 and "FRAME PROGRESS OBSERVED" in text
    code, text = mod.assess(before, after, (2, 2), 90)
    assert code == 2 and "between captures" in text
    after.unlink()
    after.symlink_to(before)
    try:
        mod.png_fingerprint(after)
        raise AssertionError("Symlink was accepted")
    except ValueError:
        pass

runner = (SRC.parents[1] / "scripts/check-preview-liveness.sh").read_text()
for required in (
    "vm-monitor.pl status", "vm-monitor.pl screenshot",
    "SECONDS_BETWEEN >= 60", "SECONDS_BETWEEN <= 600",
    "verify-preview-liveness.py", "mktemp -d",
):
    assert required in runner, required
for forbidden in ("sudo ", "powerdown", "vm-monitor.pl quit",
                  "wsl.exe --terminate", "TITANOS_VM_INSTALL_TEST=1"):
    assert forbidden not in runner, forbidden
print("PASS: real PNG size, time gap, frozen frames, changed frames and symlink protections; live QMP helper is read-only")
