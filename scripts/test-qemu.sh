#!/usr/bin/env bash
# Start an isolated TitanOS live virtual machine (no physical disks attached).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

ISO="${1:-}"
if [[ -z "$ISO" ]]; then
  ISO="$(find . -maxdepth 1 -type f -name '*.iso' -print | head -n 1)"
fi
if [[ -z "$ISO" || ! -f "$ISO" ]]; then
  echo "No ISO found; supply an ISO path: bash scripts/test-qemu.sh /path/to/image.iso" >&2
  exit 1
fi
command -v qemu-system-x86_64 >/dev/null || { echo "QEMU missing" >&2; exit 1; }

# WSL's default memory allocation may be small. Use 1536 MB unless overridden.
RAM="${TITANOS_VM_RAM_MB:-1536}"
CPUS="${TITANOS_VM_CPUS:-2}"
if ! [[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]]; then
  echo "TITANOS_VM_RAM_MB and TITANOS_VM_CPUS must be positive integers" >&2
  exit 1
fi
if (( RAM < 1024 || CPUS < 1 )); then
  echo "Use at least 1024 MB RAM and one vCPU" >&2
  exit 1
fi

ARGS=(-m "$RAM" -smp "$CPUS" -cdrom "$ISO" -boot d -vga std -nic user,model=e1000 -no-reboot)
# /dev/kvm is not sufficient: it must be writable by this account as well.
if [[ "${TITANOS_VM_ACCEL:-auto}" == "tcg" ]]; then
  ARGS+=(-accel tcg,thread=multi)
elif [[ "${TITANOS_VM_ACCEL:-auto}" == "auto" ]] && [[ -r /dev/kvm && -w /dev/kvm ]]; then
  ARGS+=(-enable-kvm -cpu host)
else
  ARGS+=(-accel tcg,thread=multi)
fi

echo "Starting ISO: $ISO"
echo "Guest RAM: ${RAM} MB | vCPUs: $CPUS"
echo "No guest hard drive is attached. Windows partitions are NOT used."
exec qemu-system-x86_64 "${ARGS[@]}"
