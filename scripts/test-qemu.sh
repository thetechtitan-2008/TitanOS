#!/usr/bin/env bash
# Isolated live VM: no physical disk or host-folder passthrough.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ISO="${1:-$ROOT/titanos-amd64.hybrid.iso}"
[[ -f "$ISO" ]] || { echo "ISO not found: $ISO" >&2; exit 1; }
command -v qemu-system-x86_64 >/dev/null
RAM="${TITANOS_VM_RAM_MB:-1536}"
CPUS="${TITANOS_VM_CPUS:-2}"
[[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]] || exit 1
(( RAM >= 1024 && CPUS >= 1 )) || exit 1
MODE="${TITANOS_VM_ACCEL:-auto}"
case "$MODE" in auto|kvm|tcg) ;; *) echo "Invalid acceleration: $MODE" >&2; exit 1;; esac
if [[ "$MODE" == auto ]]; then
  if [[ -r /dev/kvm && -w /dev/kvm ]]; then MODE=kvm; else MODE=tcg; fi
fi
if [[ "$MODE" == kvm && ! -w /dev/kvm ]]; then
  echo "KVM is not accessible to this user. Ask the host administrator to grant kvm group access." >&2
  exit 1
fi
umask 077
mkdir -p .vm-state
exec 9>.vm-state/vm.lock
flock -n 9 || { echo "A TitanOS test VM is already running." >&2; exit 1; }
ARGS=(-name "TitanOS Live Test" -m "$RAM" -smp "$CPUS" -cdrom "$ISO"
  -boot d -vga std -nic user,model=e1000 -no-reboot
  -qmp "unix:$ROOT/.vm-state/qmp.sock,server=on,wait=off")
if [[ "$MODE" == kvm ]]; then ARGS+=(-accel kvm -cpu host)
else ARGS+=(-accel tcg,thread=multi); fi
if [[ "${TITANOS_VM_FIRMWARE:-bios}" == uefi ]]; then
  CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
  VARS=/usr/share/OVMF/OVMF_VARS_4M.fd
  [[ -r "$CODE" && -r "$VARS" ]] || { echo "OVMF missing" >&2; exit 1; }
  cp "$VARS" .vm-state/uefi-vars.fd
  ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=$CODE"
    -drive "if=pflash,format=raw,file=$ROOT/.vm-state/uefi-vars.fd")
fi
echo "ISO: $ISO | Acceleration: $MODE | RAM: $RAM MB | vCPUs: $CPUS"
[[ "$MODE" != tcg ]] || echo "Software emulation is slow; this is not a native performance benchmark."
echo "No guest hard drive is attached."
exec qemu-system-x86_64 "${ARGS[@]}"
