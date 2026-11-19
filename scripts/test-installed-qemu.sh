#!/usr/bin/env bash
# Boot ONLY the known project-local disposable TitanOS QCOW2 test disk.
# Does not mount/flash physical disks or attach Windows volumes.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
DISK="$ROOT/.vm-state/titanos-install-test.qcow2"
[[ -d "$ROOT/.vm-state" && ! -L "$ROOT/.vm-state" ]] || {
  echo "Missing or unsafe VM state directory" >&2; exit 1
}
[[ -f "$DISK" && ! -L "$DISK" ]] || {
  echo "Missing or unsafe disposable test disk: $DISK" >&2
  echo "First create it using TITANOS_VM_INSTALL_TEST=1 bash scripts/test-qemu.sh" >&2
  exit 1
}
qemu-img info "$DISK" | grep -q 'file format: qcow2' || {
  echo "Refusing non-QCOW2 test disk" >&2
  exit 1
}
if qemu-img info "$DISK" | grep -q '^backing file:'; then
  echo "Refusing QCOW2 with an external backing file" >&2; exit 1
fi
RAM="${TITANOS_VM_RAM_MB:-2048}"
CPUS="${TITANOS_VM_CPUS:-2}"
[[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]] || exit 1
(( RAM >= 1024 && RAM <= 3072 && CPUS >= 1 && CPUS <= 4 )) || {
  echo "Invalid VM resource settings" >&2; exit 1;
}
command -v qemu-system-x86_64 >/dev/null
MODE="${TITANOS_VM_ACCEL:-auto}"
case "$MODE" in
  auto) if [[ -r /dev/kvm && -w /dev/kvm ]]; then MODE=kvm; else MODE=tcg; fi ;;
  kvm|tcg) ;;
  *) echo "Invalid VM acceleration mode" >&2; exit 1 ;;
esac
if [[ "$MODE" == kvm && ! -w /dev/kvm ]]; then
  echo "KVM is unavailable; don't weaken permissions" >&2; exit 1
fi
# The standard emulated VGA is the safe default. Virtio exposes a modern
# DRM/KMS device for controlled high-resolution display experiments, but
# must be explicitly chosen; this does not provide host GPU acceleration.
VIDEO="${TITANOS_VM_VIDEO:-std}"
case "$VIDEO" in
  std|virtio) ;;
  *) echo "Invalid virtual video adapter (choose std or virtio)" >&2; exit 1 ;;
esac
# Opt-in monitor EDID for full-screen quality testing. These are QEMU video
# device properties, NOT a claim that Xfce accepted the display mode.
VIDEO_RES="${TITANOS_VM_VIDEO_RES:-auto}"
case "$VIDEO_RES" in
  auto) VIDEO_ARGS=(-vga "$VIDEO") ;;
  1920x1080|2560x1440)
    WIDTH="${VIDEO_RES%x*}"
    HEIGHT="${VIDEO_RES#*x}"
    case "$VIDEO" in
      std) VIDEO_ARGS=(-vga none -device "VGA,edid=on,xres=$WIDTH,yres=$HEIGHT,vgamem_mb=64") ;;
      virtio) VIDEO_ARGS=(-vga none -device "virtio-vga,edid=on,xres=$WIDTH,yres=$HEIGHT") ;;
    esac
    echo "Experimental guest EDID: $VIDEO_RES (verify guest xrandr output)"
    ;;
  *) echo "Invalid video resolution; use auto, 1920x1080 or 2560x1440" >&2; exit 1 ;;
esac
umask 077
exec 9>"$ROOT/.vm-state/vm.lock"
flock -n 9 || { echo "Another TitanOS test VM is running" >&2; exit 1; }
ARGS=(-name "TitanOS Installed Test" -m "$RAM" -smp "$CPUS"
  -drive "file=$DISK,format=qcow2,if=virtio"
  -boot c "${VIDEO_ARGS[@]}" -nic user,model=e1000 -no-reboot
  -qmp "unix:$ROOT/.vm-state/qmp.sock,server=on,wait=off")
if [[ "$MODE" == kvm ]]; then ARGS+=(-accel kvm -cpu host)
else ARGS+=(-accel tcg,thread=multi); fi
case "${TITANOS_VM_FIRMWARE:-bios}" in
  bios) ;;
  uefi)
    CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
    VARS="$ROOT/.vm-state/uefi-vars.fd"
    [[ -r "$CODE" && -f "$VARS" && ! -L "$VARS" ]] || {
      echo "UEFI test requires existing project-local OVMF variable file" >&2
      exit 1
    }
    ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=$CODE"
      -drive "if=pflash,format=raw,file=$VARS")
    ;;
  *) echo "Choose TITANOS_VM_FIRMWARE=bios or uefi" >&2; exit 1 ;;
esac
echo "Booting ONLY project-local QCOW2: $DISK"
echo "No ISO or host disk is attached. An uninstalled test disk will not boot."
exec qemu-system-x86_64 "${ARGS[@]}"
