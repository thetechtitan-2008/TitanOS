#!/usr/bin/env python3
"""Detect a nonprogressing TitanOS preview from two real QMP PNG frames.

Unchanged frames are a warning, not proof of a kernel freeze. This program
does not contact QEMU, change guest settings, or touch host storage.
"""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_fingerprint(path: Path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or symlinked capture: {path}")
    with path.open("rb") as handle:
        header = handle.read(24)
        if (len(header) != 24 or not header.startswith(PNG_MAGIC)
                or header[12:16] != b"IHDR"):
            raise ValueError(f"Not a PNG screenshot: {path}")
        dimensions = struct.unpack(">II", header[16:24])
        if not all(1 <= size <= 16384 for size in dimensions):
            raise ValueError(f"Invalid screenshot dimensions: {dimensions}")
        handle.seek(0)
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    return dimensions, digest


def assess(before: Path, after: Path, expected: tuple[int, int], min_elapsed: float):
    first_size, first_hash = png_fingerprint(before)
    last_size, last_hash = png_fingerprint(after)
    if first_size != expected or last_size != expected:
        return 2, (f"NOT ACCEPTED: screenshots {first_size} and {last_size}; "
                   f"expected guest framebuffer {expected}. QMP running is not a GUI pass.")
    elapsed = after.stat().st_mtime - before.stat().st_mtime
    if elapsed < min_elapsed - 0.5:
        return 2, (f"NOT ACCEPTED: only {elapsed:.1f}s between captures; "
                   f"need at least {min_elapsed:.0f}s.")
    if first_hash == last_hash:
        return 2, (f"SUSPECTED GUEST STALL: frame SHA-256 unchanged after "
                   f"{elapsed:.1f}s at {expected[0]}x{expected[1]}. "
                   "Check guest clock and input separately before claiming responsiveness.")
    return 0, (f"FRAME PROGRESS OBSERVED: screenshots differ after {elapsed:.1f}s "
               f"at {expected[0]}x{expected[1]}. "
               "This alone does not prove working apps, accelerated GPU, or smooth FPS.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--size", default="1920x1080")
    parser.add_argument("--min-elapsed", type=float, default=60)
    args = parser.parse_args()
    if not re.fullmatch(r"[1-9][0-9]{2,4}x[1-9][0-9]{2,4}", args.size):
        parser.error("--size must be WIDTHxHEIGHT")
    if not (0 <= args.min_elapsed <= 600):
        parser.error("--min-elapsed must be 0..600 seconds")
    try:
        code, msg = assess(args.before, args.after,
                           tuple(map(int, args.size.split("x"))), args.min_elapsed)
    except (ValueError, OSError) as exc:
        code, msg = 2, f"NOT ACCEPTED: {exc}"
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main())
