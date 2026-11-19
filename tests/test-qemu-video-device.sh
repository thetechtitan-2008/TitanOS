#!/usr/bin/env bash
# Read-only QEMU device-property smoke test. No guest or storage is booted.
set -euo pipefail
command -v qemu-system-x86_64 >/dev/null
command -v timeout >/dev/null
for device in   "VGA,edid=on,xres=1920,yres=1080,vgamem_mb=64"   "VGA,edid=on,xres=2560,yres=1440,vgamem_mb=64"   "virtio-vga,edid=on,xres=1920,yres=1080"   "virtio-vga,edid=on,xres=2560,yres=1440"
do
  status=0
  output="$(timeout --signal=TERM 2s qemu-system-x86_64     -machine pc -nodefaults -nic none -display none -S -vga none     -device "$device" 2>&1)" || status=$?
  if [[ "$status" -eq 124 ]]; then
    printf 'PASS QEMU accepts video device: %s\n' "$device"
  else
    printf 'FAIL device %s: exit=%s %s\n' "$device" "$status" "$output" >&2
    exit 1
  fi
done
echo "These are QEMU EDID properties; guest display modes remain unverified."
