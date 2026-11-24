#!/usr/bin/env bash
# Read-only QEMU graphics-device EDID property checks; never boots a guest.
set -euo pipefail
command -v qemu-system-x86_64 >/dev/null
command -v timeout >/dev/null

# 1536x864 matches the current Windows desktop's 16:9 logical viewport.
# 4K is an opt-in capability check, not proof of GPU hardware or guest desktop rendering.
for size in 1536x864 1920x1080 2560x1440 3840x2160; do
  width="${size%x*}"
  height="${size#*x}"
  for backend in VGA virtio-vga; do
    if [[ "$backend" == VGA ]]; then
      video_memory=64
      if (( width >= 3840 )); then video_memory=128; fi
      device="VGA,edid=on,xres=$width,yres=$height,vgamem_mb=$video_memory"
    else
      device="virtio-vga,edid=on,xres=$width,yres=$height"
    fi
    status=0
    output="$(timeout --signal=TERM 2s qemu-system-x86_64 \
      -machine pc -nodefaults -nic none -display none -S -vga none \
      -device "$device" 2>&1)" || status=$?
    if [[ "$status" == 124 ]]; then
      printf 'PASS QEMU accepts video device: %s\n' "$device"
    else
      printf 'FAIL device %s: exit=%s %s\n' "$device" "$status" "$output" >&2
      exit 1
    fi
  done
done
echo "QEMU accepted EDID properties; actual guest xrandr/HiDPI remain unverified."
