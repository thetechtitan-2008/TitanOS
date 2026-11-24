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
# WSL2 usually has <4 GiB total RAM on this laptop. Start small and
# retain an override for richer test environments.
RAM="${TITANOS_VM_RAM_MB:-1536}"
CPUS="${TITANOS_VM_CPUS:-2}"
[[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]] || exit 1
(( RAM >= 1024 && RAM <= 3072 && CPUS >= 1 && CPUS <= 4 )) || {
  echo "Invalid VM resource settings" >&2; exit 1;
}
# Like the live-ISO launcher, protect WSL's host memory headroom before
# attaching even a disposable installed guest. No drive is opened if rejected.
if grep -qi microsoft /proc/version 2>/dev/null; then
  free_kb="$(awk '/^MemAvailable:/ {print $2; exit}' /proc/meminfo)"
  if [[ "$free_kb" =~ ^[0-9]+$ ]] && (( free_kb < RAM * 1024 + 786432 )); then
    if [[ "${TITANOS_VM_ALLOW_LOW_HEADROOM:-0}" != 1 ]]; then
      echo "Refusing low-headroom WSL installed guest: ${RAM} MiB requested with only $((free_kb / 1024)) MiB available." >&2
      echo "Retain >=768 MiB host headroom or lower TITANOS_VM_RAM_MB. Manual override: TITANOS_VM_ALLOW_LOW_HEADROOM=1." >&2
      exit 1
    fi
    echo "WARNING: low-headroom installed VM override may freeze WSL." >&2
  fi
fi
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
# Preserve the original Stage 2 installed QCOW2 during Stage 5 reboot QA.
# QEMU -snapshot directs ALL guest writes into a temporary overlay discarded
# when the QEMU process exits. This is opt-in, not enabled for normal testing.
case "${TITANOS_VM_EPHEMERAL:-0}" in
  0) ;;
  1) ARGS+=(-snapshot); echo "Ephemeral disk mode: installed QCOW2 will not be modified." ;;
  *) echo "TITANOS_VM_EPHEMERAL must be 0 or 1" >&2; exit 1 ;;
esac
case "${TITANOS_VM_HEADLESS:-0}" in
  0) ;;
  1) ARGS+=(-display none); echo "Headless QMP screenshot mode." ;;
  *) echo "TITANOS_VM_HEADLESS must be 0 or 1" >&2; exit 1 ;;
esac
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
    if [[ "${TITANOS_VM_EPHEMERAL:-0}" == 1 ]]; then
      # QEMU's temporary disk overlay does not replace the need to protect
      # persistent OVMF NVRAM separately. Copy only project-local variables.
      UEFI_TMP="$(mktemp "$ROOT/.vm-state/titanos-stage5-uefi-XXXXXX.fd")"
      cp -- "$VARS" "$UEFI_TMP"
      trap 'rm -f -- "$UEFI_TMP"' EXIT
      VARS="$UEFI_TMP"
      echo "Temporary UEFI variable copy in use; original NVRAM unchanged."
    fi
    ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=$CODE"
      -drive "if=pflash,format=raw,file=$VARS")
    ;;
  *) echo "Choose TITANOS_VM_FIRMWARE=bios or uefi" >&2; exit 1 ;;
esac
echo "Booting ONLY project-local QCOW2: $DISK"
echo "No ISO or host disk is attached. An uninstalled test disk will not boot."
if [[ "${TITANOS_VM_EPHEMERAL:-0}" != 1 ]]; then
  echo "WARNING: normal mode writes to this project-local test disk. For zero-write rehearsal, select TITANOS_VM_EPHEMERAL=1."
fi
if [[ "${TITANOS_VM_EPHEMERAL:-0}" == 1 ]]; then
  # Keep a shell alive for the UEFI copy's EXIT trap after the disposable VM
  # terminates, rather than exec-replacing the process and skipping cleanup.
  qemu-system-x86_64 "${ARGS[@]}"
else
  exec qemu-system-x86_64 "${ARGS[@]}"
fi
