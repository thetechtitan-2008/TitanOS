#!/usr/bin/env bash
# Open the real existing TitanOS live ISO; no guest hard drive is attached.
# Prefer the latest checksum-verified private cloud image, keep old ISO intact.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# Only show an ISO that contains the latest tracked OS source. A valid
# checksum on an older Alpha ISO does NOT mean it contains today's six themes,
# app changes and graphics improvements. Do not silently misrepresent it.
SOURCE_SHA="$(git log -1 --format=%H -- config/includes.chroot config/package-lists)"
[[ "$SOURCE_SHA" =~ ^[0-9a-f]{40}$ ]] || {
  echo "Cannot establish current TitanOS source provenance." >&2; exit 1;
}
CURRENT_DIR="$ROOT/.vm-state/cloud-releases/cloud-${SOURCE_SHA:0:12}"
ISO="$CURRENT_DIR/titanos-amd64.hybrid.iso"
if [[ ! -L "$CURRENT_DIR" && -f "$ISO" && ! -L "$ISO" &&
      -f "$ISO.sha256" ]] &&
   (cd "$CURRENT_DIR" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null); then
  echo "Previewing source-matched Stage 5 ISO from commit ${SOURCE_SHA:0:12}."
elif [[ "${TITANOS_PREVIEW_ALLOW_LEGACY:-0}" == 1 ]]; then
  ISO="$ROOT/titanos-amd64.hybrid.iso"
  [[ -f "$ISO" && ! -L "$ISO" ]] &&
    (cd "$ROOT" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null) || {
      echo "Older preview ISO could not be verified." >&2; exit 1;
    }
  echo "WARNING: launching an explicitly requested LEGACY alpha ISO."
  echo "Its app set, six-theme support and responsiveness may differ."
else
  echo "The current six-theme ISO (${SOURCE_SHA:0:12}) is not verified in the local cache." >&2
  echo "Refusing to open an older alpha and present it as the new TitanOS." >&2
  echo "A verified image is available as a PRIVATE GitHub Actions artifact;" >&2
  echo "the laptop download has not yet completed. No files or disks changed." >&2
  exit 2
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
