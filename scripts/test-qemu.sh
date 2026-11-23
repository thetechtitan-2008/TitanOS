#!/usr/bin/env bash
# Isolated live VM; never attach physical Windows/Linux drives.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ISO="${1:-$ROOT/titanos-amd64.hybrid.iso}"
[[ -f "$ISO" ]] || { echo "ISO not found: $ISO" >&2; exit 1; }
command -v qemu-system-x86_64 >/dev/null
# Choose guest RAM conservatively from currently available WSL memory.
# The 1.5-GiB guest was already memory-constrained with the desktop open.
# Allow an explicit TITANOS_VM_RAM_MB override for reproducible benchmarks.
if [[ -n "${TITANOS_VM_RAM_MB:-}" ]]; then
  RAM="$TITANOS_VM_RAM_MB"
else
  available_kb="$(awk '/^MemAvailable:/ {print $2; exit}' /proc/meminfo)"
  if [[ "$available_kb" =~ ^[0-9]+$ ]] && (( available_kb >= 3145728 )); then
    RAM=2048
  else
    RAM=1536
  fi
fi
CPUS="${TITANOS_VM_CPUS:-2}"
[[ "$RAM" =~ ^[0-9]+$ && "$CPUS" =~ ^[0-9]+$ ]] || exit 1
(( RAM >= 1024 && CPUS >= 1 )) || exit 1
# WSL2 has a small fixed memory budget; repeatedly allocating nearly all
# MemAvailable to a KVM guest coincided with Wsl/Service/WSAETIMEDOUT.
# Protect at least 768 MiB of host headroom before starting another VM.
# This is a resource guard, not proof of the underlying timeout's cause.
if grep -qi microsoft /proc/version 2>/dev/null; then
  free_kb="$(awk '/^MemAvailable:/ {print $2; exit}' /proc/meminfo)"
  if [[ "$free_kb" =~ ^[0-9]+$ ]] && (( free_kb < RAM * 1024 + 786432 )); then
    if [[ "${TITANOS_VM_ALLOW_LOW_HEADROOM:-0}" != 1 ]]; then
      echo "Refusing low-headroom WSL guest: ${RAM} MiB requested with only $((free_kb / 1024)) MiB host MemAvailable." >&2
      echo "Keep >=768 MiB host headroom. Close apps or request a smaller TITANOS_VM_RAM_MB; override only deliberately with TITANOS_VM_ALLOW_LOW_HEADROOM=1." >&2
      exit 1
    fi
    echo "WARNING: explicitly overriding low WSL host headroom; freezes/timeouts are possible." >&2
  fi
fi
MODE="${TITANOS_VM_ACCEL:-auto}"
case "$MODE" in auto|kvm|tcg) ;; *) echo "Invalid acceleration: $MODE" >&2; exit 1;; esac
if [[ "$MODE" == auto ]]; then
  if [[ -r /dev/kvm && -w /dev/kvm ]]; then MODE=kvm; else MODE=tcg; fi
fi
if [[ "$MODE" == kvm && ! -w /dev/kvm ]]; then
  echo "KVM is not accessible to this user; do not weaken /dev/kvm permissions." >&2
  exit 1
fi
# Optional guest DRM/KMS high-resolution experiment. Keep proven VGA by default.
VIDEO="${TITANOS_VM_VIDEO:-std}"
case "$VIDEO" in
  std|virtio) ;;
  *) echo "Invalid virtual video adapter (choose std or virtio)" >&2; exit 1 ;;
esac
# Opt-in monitor EDID for full-screen quality testing. These are QEMU video
# device properties, NOT a claim that Xfce accepted the display mode.
# The laptop has a PHYSICAL 1920x1080 panel at Windows 125% DPI (120 DPI).
# Windows reports a LOGICAL 1536x864 viewport. Launching the guest at that
# smaller size can be upscaled by the host and look blurry even at 16:9.
# Prefer 1920x1080 source pixels, and use fullscreen at the physical panel
# resolution for a fair sharpness test. 1536x864 remains a lower-workload
# diagnostic mode, not native-resolution verification.
# 1366x768 EDID previously produced a corrupted framebuffer; don't select
# it by default. Set auto for QEMU's original VGA fallback if needed.
VIDEO_RES="${TITANOS_VM_VIDEO_RES:-1920x1080}"
# Real cloud QEMU 4K source evidence: std VGA blanked the GTK app,
# while NON-GL virtio-vga painted the full Xfce desktop at 2x scaling.
# Only prefer virtio when 4K was explicitly requested and no adapter was
# selected. The default 1080p VGA path remains unchanged and reliable.
if [[ -z "${TITANOS_VM_VIDEO:-}" && "$VIDEO_RES" == 3840x2160 ]]; then
  VIDEO=virtio
  echo "4K safe default: non-GL virtio-vga; hardware GPU not enabled."
fi
case "$VIDEO_RES" in
  auto) VIDEO_ARGS=(-vga "$VIDEO") ;;
  1536x864|1920x1080|2560x1440|3840x2160)
    WIDTH="${VIDEO_RES%x*}"
    HEIGHT="${VIDEO_RES#*x}"
    VGA_MEMORY=64
    if (( WIDTH >= 3840 )); then VGA_MEMORY=128; fi
    case "$VIDEO" in
      std) VIDEO_ARGS=(-vga none -device "VGA,edid=on,xres=$WIDTH,yres=$HEIGHT,vgamem_mb=$VGA_MEMORY") ;;
      virtio) VIDEO_ARGS=(-vga none -device "virtio-vga,edid=on,xres=$WIDTH,yres=$HEIGHT") ;;
    esac
    echo "Experimental guest EDID: $VIDEO_RES (verify guest xrandr output)"
    ;;
  *) echo "Invalid video resolution; use auto, 1536x864, 1920x1080, 2560x1440 or 3840x2160" >&2; exit 1 ;;
esac
umask 077
[[ ! -L .vm-state ]] || { echo "Refusing symlink VM state directory" >&2; exit 1; }
mkdir -p .vm-state
exec 9>.vm-state/vm.lock
flock -n 9 || { echo "A TitanOS test VM is already running." >&2; exit 1; }
# Paravirtualized VirtIO network avoids emulating an entire E1000 PCI NIC.
# Keep the old E1000 adapter as an explicit compatibility fallback; neither
# touches Windows network drivers or gives a guest access to host disks.
NET_MODEL="${TITANOS_VM_NET_MODEL:-virtio-net-pci}"
case "$NET_MODEL" in
  virtio-net-pci|e1000) ;;
  *) echo "Invalid virtual network adapter (virtio-net-pci or e1000)" >&2; exit 1 ;;
esac
ARGS=(-name "TitanOS Live Test" -m "$RAM" -smp "$CPUS" -cdrom "$ISO"
  -boot d "${VIDEO_ARGS[@]}" -nic "user,model=$NET_MODEL" -no-reboot
  -qmp "unix:$ROOT/.vm-state/qmp.sock,server=on,wait=off")
# Optional guest serial capture for diagnosing a blank graphical transition.
# Captures only serial output, not screenshots, credentials or host files.
# The guest must expose ttyS0 (e.g. with a temporary boot-menu console=ttyS0
# argument) for kernel messages; an empty log is not evidence of a successful boot.
case "${TITANOS_VM_SERIAL_LOG:-0}" in
  0) ;;
  1)
    SERIAL_LOG="$ROOT/.vm-state/live-serial.log"
    [[ ! -L "$SERIAL_LOG" ]] || { echo "Refusing symlink serial log" >&2; exit 1; }
    ARGS+=(-serial "file:$SERIAL_LOG")
    echo "Serial capture: $SERIAL_LOG (requires guest ttyS0 output)"
    ;;
  *) echo "TITANOS_VM_SERIAL_LOG must be 0 or 1" >&2; exit 1 ;;
esac
# Headless mode keeps GTK/WSLg windows out of the diagnostic path. QMP
# screenshots still inspect the emulated guest framebuffer, not a host GPU.
case "${TITANOS_VM_HEADLESS:-0}" in
  0) ;;
  1)
    ARGS+=(-display none)
    echo "Headless QMP graphics diagnostics enabled (no QEMU window)."
    ;;
  *) echo "TITANOS_VM_HEADLESS must be 0 or 1" >&2; exit 1 ;;
esac
# Native-pixel visual comparison is most meaningful in fullscreen. This is
# opt-in so a 4K guest will not unexpectedly occupy or clip a smaller screen.
case "${TITANOS_VM_FULLSCREEN:-0}" in
  0) ;;
  1)
    [[ "${TITANOS_VM_HEADLESS:-0}" != 1 ]] || {
      echo "Fullscreen requires a visible QEMU window." >&2; exit 1;
    }
    ARGS+=(-full-screen)
    echo "Fullscreen requested. Verify actual host/guest pixel mapping; QEMU may still resample."
    ;;
  *) echo "TITANOS_VM_FULLSCREEN must be 0 or 1" >&2; exit 1 ;;
esac
if [[ "$MODE" == kvm ]]; then ARGS+=(-accel kvm -cpu host)
else ARGS+=(-accel tcg,thread=multi); fi

# Optionally emulate a modern HD Audio controller to validate guest detection.
# The 'none' backend deliberately does not access laptop microphone/speakers.
case "${TITANOS_VM_AUDIO:-0}" in
  0) ;;
  1)
    ARGS+=(-audiodev none,id=titan-audio -device ich9-intel-hda
      -device hda-duplex,audiodev=titan-audio)
    echo "Virtual HD Audio device attached (silent host backend; hardware detection test only)."
    ;;
  *) echo "TITANOS_VM_AUDIO must be 0 or 1" >&2; exit 1 ;;
esac
if [[ "${TITANOS_VM_FIRMWARE:-bios}" == uefi ]]; then
  CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
  VARS=/usr/share/OVMF/OVMF_VARS_4M.fd
  [[ -r "$CODE" && -r "$VARS" ]] || { echo "OVMF missing" >&2; exit 1; }
  # Separate the installed VM's UEFI NVRAM from disposable branding tests.
  VARS_NAME="${TITANOS_VM_UEFI_VARS_NAME:-uefi-vars.fd}"
  case "$VARS_NAME" in
    uefi-vars.fd|branding-preview-uefi-vars.fd) ;;
    *) echo "Invalid UEFI variables basename" >&2; exit 1 ;;
  esac
  VARS_TARGET="$ROOT/.vm-state/$VARS_NAME"
  [[ ! -L "$VARS_TARGET" ]] || { echo "Refusing symlink UEFI state" >&2; exit 1; }
  if [[ ! -e "$VARS_TARGET" ]]; then cp "$VARS" "$VARS_TARGET"; fi
  ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=$CODE"
    -drive "if=pflash,format=raw,file=$VARS_TARGET")
fi

# Explicit opt-in for experimental installer testing. The only guest hard disk
# is a sparse QCOW2 stored INSIDE the ignored project .vm-state/ folder.
INSTALL_TEST="${TITANOS_VM_INSTALL_TEST:-0}"
case "$INSTALL_TEST" in
  0) echo "No guest hard drive attached." ;;
  1)
    command -v qemu-img >/dev/null || { echo "qemu-img is missing" >&2; exit 1; }
    # Two explicitly named, disposable project-local images only; never accept
    # arbitrary filesystem paths from the environment.
    DISK_NAME="${TITANOS_VM_TEST_DISK_NAME:-titanos-install-test.qcow2}"
    case "$DISK_NAME" in
      titanos-install-test.qcow2|titanos-branding-preview.qcow2) ;;
      *) echo "Invalid virtual test disk basename" >&2; exit 1 ;;
    esac
    DISK="$ROOT/.vm-state/$DISK_NAME"
    [[ ! -L "$DISK" ]] || { echo "Refusing symlink virtual disk" >&2; exit 1; }
    if [[ ! -e "$DISK" ]]; then
      qemu-img create -f qcow2 "$DISK" 24G
    fi
    [[ -f "$DISK" ]] || { echo "Unsafe/invalid installer test file" >&2; exit 1; }
    qemu-img info "$DISK" | grep -q 'file format: qcow2' ||
      { echo "Test disk is not QCOW2, refusing to attach" >&2; exit 1; }
    if qemu-img info "$DISK" | grep -q '^backing file:'; then
      echo "Refusing QCOW2 with an external backing file" >&2; exit 1
    fi
    # Do not create QEMU's default empty 4 KiB ISA floppy. Without this,
    # guest lsblk reports fd0 as a second disk despite only one QCOW2 target.
    # VGA, CD-ROM, network, and virtio target are all explicitly configured.
    ARGS+=(-nodefaults -drive "file=$DISK,format=qcow2,if=virtio")
    echo "INSTALLER TEST: ONLY disposable virtual disk attached: $DISK"
    echo "No QEMU default floppy or other implicit drives."
    ;;
  *) echo "TITANOS_VM_INSTALL_TEST must be 0 or 1" >&2; exit 1 ;;
esac

echo "ISO: $ISO | Acceleration: $MODE | RAM: $RAM MB | vCPUs: $CPUS"
[[ "$MODE" != tcg ]] || echo "Software emulation is slow; not a native performance benchmark."
if [[ "$MODE" == kvm ]] && grep -qi microsoft /proc/version 2>/dev/null; then
  echo "NOTICE: Nested KVM inside WSL2 has intermittently timed out on this laptop."
  echo "Before testing, save work and read docs/WSL-VM-STABILITY.md."
  echo "Use TITANOS_VM_ACCEL=tcg for a slower non-KVM diagnostic comparison."
fi
exec qemu-system-x86_64 "${ARGS[@]}"
