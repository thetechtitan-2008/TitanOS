#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ISO="${1:-}"
if [[ -z "$ISO" ]]; then
  ISO="$(find . -maxdepth 1 -type f -name '*.iso' -print | head -n 1)"
fi
if [[ -z "$ISO" || ! -f "$ISO" ]]; then
  echo "No ISO found. Usage: bash scripts/test-qemu.sh path/to/image.iso" >&2
  exit 1
fi
command -v qemu-system-x86_64 >/dev/null || { echo "qemu-system-x86_64 missing"; exit 1; }
echo "Booting test ISO: $ISO"
echo "QEMU only accesses the ISO read-only. This does NOT install to Windows."
ARGS=(-m 2048 -smp 2 -cdrom "$ISO" -boot d -vga std -nic user,model=e1000 -no-reboot)
# Prefer KVM if it is accessible to this user, fall back to software emulation.
if [[ -r /dev/kvm && -w /dev/kvm ]]; then
  ARGS+=(-enable-kvm -cpu host)
else
  ARGS+=(-accel tcg)
fi
exec qemu-system-x86_64 "${ARGS[@]}"
