#!/usr/bin/env python3
"""Source-only guard for the tested, CPU-efficient TitanOS live compression."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
live = (root / "config/chroot").read_text(encoding="utf-8")
configure = (root / "scripts/configure.sh").read_text(encoding="utf-8")
assert 'LB_CHROOT_FILESYSTEM="squashfs"' in live
assert 'LB_CHROOT_SQUASHFS_COMPRESSION_TYPE="zstd"' in live
assert 'LB_CHROOT_SQUASHFS_COMPRESSION_LEVEL="5"' in live
assert "--chroot-squashfs-compression-type zstd" in configure
assert "--chroot-squashfs-compression-level 5" in configure
assert "--binary-images iso-hybrid" in configure
assert '--bootloaders "syslinux grub-efi"' in configure
assert "--archive-areas \"main contrib non-free-firmware\"" in configure
print("PASS: live-build uses measured Zstd level-5 SquashFS and keeps BIOS/UEFI/Intel firmware sources")
