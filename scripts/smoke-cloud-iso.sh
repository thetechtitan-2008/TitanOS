#!/usr/bin/env bash
# Disposable visual smoke test of the commit-pinned cloud-built TitanOS ISO.
# Does not require sudo, attach any disk, change the existing ISO, or enable GL.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if pgrep -f '^qemu-system-x86_64' >/dev/null 2>&1; then
  echo "Another QEMU guest exists. Refusing to interrupt or overlap it." >&2
  exit 1
fi

# Prefer a newer Actions artifact if GitHub rejected prerelease creation.
artifact_selection="$(bash scripts/resolve-cloud-artifact.sh 2>/dev/null || true)"
release_short="$(bash scripts/resolve-cloud-iso.sh 2>/dev/null || true)"
short="$release_short"
if [[ -n "$artifact_selection" ]]; then
  read -r artifact_sha artifact_run <<< "$artifact_selection"
  if [[ -z "$release_short" ]] ||
     git merge-base --is-ancestor "$release_short" "$artifact_sha"; then
    short="${artifact_sha:0:12}"
  fi
fi
[[ -n "$short" ]] || { echo "No verified private cloud ISO yet" >&2; exit 1; }
bash scripts/fetch-cloud-iso.sh "$short"
ISO="$ROOT/.vm-state/cloud-releases/cloud-$short/titanos-amd64.hybrid.iso"
test -f "$ISO"
mkdir -p "$ROOT/.vm-state"

TITANOS_VM_ACCEL="${TITANOS_VM_ACCEL:-auto}" \
TITANOS_VM_RAM_MB="${TITANOS_VM_RAM_MB:-1536}" \
TITANOS_VM_CPUS="${TITANOS_VM_CPUS:-1}" \
TITANOS_VM_VIDEO=std \
TITANOS_VM_VIDEO_RES=1920x1080 \
TITANOS_VM_HEADLESS=1 \
TITANOS_VM_INSTALL_TEST=0 \
bash scripts/test-qemu.sh "$ISO" &
vm_launcher_pid=$!

cleanup() {
  perl scripts/vm-monitor.pl quit >/dev/null 2>&1 || true
  wait "$vm_launcher_pid" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

ready=0
for i in $(seq 1 15); do
  if ! kill -0 "$vm_launcher_pid" 2>/dev/null; then
    echo "QEMU exited before QMP became available." >&2
    exit 1
  fi
  if perl scripts/vm-monitor.pl status >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
test "$ready" = 1 || { echo "QMP unavailable after launch" >&2; exit 1; }

# The unchanged live ISO boots through a simple keyboard-selectable menu.
# Never send keys to Windows or to a user session.
sleep 8
perl scripts/vm-monitor.pl enter >/dev/null

# Capture the authentic guest framebuffer after desktop startup. The screenshot
# proves only that QEMU is drawing; human/visual verification is still required.
sleep 55
perl scripts/vm-monitor.pl status
perl scripts/vm-monitor.pl screenshot
test -s "$ROOT/.vm-state/screen.png"
cp "$ROOT/.vm-state/screen.png" "$ROOT/.vm-state/cloud-iso-boot-$short.png"
file "$ROOT/.vm-state/cloud-iso-boot-$short.png"
echo "Cloud ISO boot framebuffer captured at .vm-state/cloud-iso-boot-$short.png"
echo "Review the actual framebuffer before accepting desktop or performance quality."
