#!/usr/bin/env bash
# Repeatable installed TitanOS UEFI greeter test. Always snapshot-only.
# Does not type credentials, install packages or mount host/guest partitions.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
STATE="$ROOT/.vm-state"
DISK="$STATE/titanos-install-test.qcow2"
NV="$STATE/uefi-vars.fd"
HASH_FILE="$STATE/stage5-original-installed-disk.sha256"
LOG="$STATE/stage5-installed-greeter-qemu.log"
LATEST="$STATE/stage5-installed-greeter-latest.png"
RAM="${TITANOS_TEST_RAM_MB:-1536}"
CPUS="${TITANOS_TEST_CPUS:-2}"
[[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]] || {
  echo "Invalid VM benchmark resource values." >&2; exit 1;
}
(( RAM >= 1024 && RAM <= 2048 && CPUS >= 1 && CPUS <= 4 )) || {
  echo "VM benchmark allows 1024-2048 MiB and 1-4 virtual CPUs." >&2; exit 1;
}
[[ -d "$STATE" && ! -L "$STATE" && -f "$DISK" && ! -L "$DISK" &&
   -f "$NV" && ! -L "$NV" && -f "$HASH_FILE" ]] || {
  echo "Refusing missing or unsafe project-local test disk/NVRAM." >&2; exit 1;
}
[[ "$(grep -c 'titanos-install-test.qcow2' "$HASH_FILE")" == 1 ]] || {
  echo "Missing expected disk checksum manifest." >&2; exit 1;
}
# Existing local installed disk is a separate older baseline; this test
# must NEVER be described as a new six-theme installed-system persistence test.
sha256sum -c "$HASH_FILE" >/dev/null || {
  echo "Installed test-disk baseline failed: refusing to boot." >&2; exit 1;
}
NV_HASH="$(sha256sum "$NV" | cut -d' ' -f1)"
umask 077
CHROOT="$ROOT/chroot"
PY="$CHROOT/usr/bin/python3"
LIBS="$CHROOT/usr/lib/x86_64-linux-gnu:$CHROOT/lib/x86_64-linux-gnu"
TYPES="$CHROOT/usr/lib/x86_64-linux-gnu/girepository-1.0"
[[ -x "$PY" ]] || { echo "Missing test image decoder." >&2; exit 1; }
if [[ -S "$STATE/qmp.sock" ]]; then
  # Socket may linger; never kill an unrelated VM.
  echo "A QMP socket already exists; refuse to interfere with another VM." >&2
  exit 1
fi
echo "Booting existing installed TitanOS disk in a disposable QEMU overlay."
echo "Software-TCG test resources: $RAM MiB RAM, $CPUS virtual CPUs."
START="$(date +%s)"
TITANOS_VM_EPHEMERAL=1 TITANOS_VM_RAM_MB="$RAM" TITANOS_VM_CPUS="$CPUS" \
  TITANOS_VM_ACCEL=tcg TITANOS_VM_VIDEO=virtio \
  TITANOS_VM_VIDEO_RES=1920x1080 TITANOS_VM_HEADLESS=1 \
  TITANOS_VM_FIRMWARE=uefi bash scripts/test-installed-qemu.sh >"$LOG" 2>&1 &
VM_PID=$!
close_vm() {
  if kill -0 "$VM_PID" 2>/dev/null; then
    if [[ -S "$STATE/qmp.sock" ]]; then
      perl scripts/vm-monitor.pl quit >/dev/null 2>&1 || true
    fi
    # Terminating only this child after QMP fails is a last-resort timeout.
    for i in 1 2 3 4 5; do
      kill -0 "$VM_PID" 2>/dev/null || break
      sleep 1
    done
    if kill -0 "$VM_PID" 2>/dev/null; then
      kill -TERM "$VM_PID" 2>/dev/null || true
    fi
  fi
  wait "$VM_PID" 2>/dev/null || true
}
trap close_vm EXIT
GOOD=0
for iteration in $(seq 1 52); do
  sleep 5
  if ! kill -0 "$VM_PID" 2>/dev/null; then
    echo "Installed guest terminated before visual greeter acceptance." >&2
    break
  fi
  if [[ -S "$STATE/qmp.sock" ]]; then
    # QEMU is slow under TCG; transient QMP screenshot errors are expected.
    if perl scripts/vm-monitor.pl screenshot > /dev/null 2>&1; then
      if env LD_LIBRARY_PATH="$LIBS" GI_TYPELIB_PATH="$TYPES" \
          "$PY" tests/verify-installed-uefi-greeter.py \
          "$STATE/screen.png" >"$STATE/stage5-installed-greeter-verify.log" 2>&1; then
        cp "$STATE/screen.png" "$LATEST"
        GOOD=1
        break
      fi
    fi
  fi
done
if [[ "$GOOD" != 1 ]]; then
  echo "NOT ACCEPTED: greeter did not paint within 260 s. Review $LOG." >&2
  exit 1
fi
echo "PASS: installed graphical UEFI greeter reached after $(( $(date +%s) - START )) seconds."
cat "$STATE/stage5-installed-greeter-verify.log"
close_vm
trap - EXIT
# The temporary QCOW2 overlay and copied UEFI variables must be discarded.
sha256sum -c "$HASH_FILE" >/dev/null || {
  echo "SAFETY FAILURE: existing project QCOW2 checksum changed." >&2; exit 1;
}
[[ "$(sha256sum "$NV" | cut -d' ' -f1)" == "$NV_HASH" ]] || {
  echo "SAFETY FAILURE: project UEFI NVRAM checksum changed." >&2; exit 1;
}
echo "PASS: original project QCOW2 and UEFI NVRAM remain unchanged."
echo "Limit: this tests an older installed greeter, not password authentication,"
echo "six-theme persistence after login/reboot, hardware GPU or guest FPS."
