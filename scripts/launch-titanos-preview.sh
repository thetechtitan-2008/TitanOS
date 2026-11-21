#!/usr/bin/env bash
# Open the real existing TitanOS live ISO; no guest hard drive is attached.
# Prefer the latest checksum-verified private cloud image, keep old ISO intact.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ISO="$ROOT/titanos-amd64.hybrid.iso"
best_time=0
shopt -s nullglob
for candidate in "$ROOT"/.vm-state/cloud-releases/cloud-*/titanos-amd64.hybrid.iso; do
  [[ -f "$candidate" && ! -L "$candidate" && -f "$candidate.sha256" ]] || continue
  stamp="$(stat -c %Y "$candidate")"
  if (( stamp > best_time )) &&
     (cd "$(dirname "$candidate")" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null); then
    ISO="$candidate"
    best_time="$stamp"
  fi
done
[[ -f "$ISO" ]] || { echo "No verified TitanOS ISO found" >&2; exit 1; }
if [[ "$ISO" == "$ROOT/titanos-amd64.hybrid.iso" ]]; then
  (cd "$ROOT" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null) || exit 1
fi
printf 'TitanOS live preview from %s\n' "$ISO"
printf 'No installation, bootloader changes or physical disks attached.\n'
TITANOS_VM_RAM_MB=1536 TITANOS_VM_CPUS=2 TITANOS_VM_ACCEL=tcg \
TITANOS_VM_VIDEO=std TITANOS_VM_VIDEO_RES=1920x1080 \
TITANOS_VM_HEADLESS=0 TITANOS_VM_INSTALL_TEST=0 \
  bash scripts/test-qemu.sh "$ISO" &
guest_pid=$!
ready=0
for attempt in {1..25}; do
  kill -0 "$guest_pid" 2>/dev/null || break
  if perl scripts/vm-monitor.pl status >/dev/null 2>&1; then ready=1; break; fi
  sleep 1
done
if (( ready )); then
  sleep 8
  perl scripts/vm-monitor.pl enter >/dev/null || true
fi
wait "$guest_pid"
