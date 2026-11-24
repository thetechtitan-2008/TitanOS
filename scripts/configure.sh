#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v lb >/dev/null 2>&1; then
  echo "ERROR: Debian live-build is not installed. Run: sudo apt install live-build" >&2
  exit 1
fi

echo "Configuring TitanOS live image for Debian 13 (trixie), amd64..."
lb config \
  --mode debian \
  --distribution trixie \
  --architecture amd64 \
  --binary-images iso-hybrid \
  --bootloaders "syslinux grub-efi" \
  --linux-flavours amd64 \
  --debian-installer none \
  --archive-areas "main contrib non-free-firmware" \
  --firmware-chroot true \
  --firmware-binary true \
  --apt-recommends true \
  --checksums sha256 \
  --chroot-squashfs-compression-type zstd \
  --chroot-squashfs-compression-level 5 \
  --bootappend-live "boot=live components quiet splash live-config.noautologin" \
  --iso-application "TitanOS Live" \
  --iso-publisher "TitanOS Project" \
  --iso-volume "TITANOS_LIVE" \
  --image-name "titanos"

echo "Configuration complete. Examine config/ before building."
