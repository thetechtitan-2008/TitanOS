#!/usr/bin/env bash
# Open the real existing TitanOS live ISO; no guest hard drive is attached.
# Prefer the latest checksum-verified private cloud image, keep old ISO intact.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# Only show an ISO that contains the latest tracked OS source. A valid
# checksum on an older Alpha ISO does NOT mean it contains today's six themes,
# app changes and graphics improvements. Do not silently misrepresent it.
inputs=(config auto scripts/configure.sh scripts/build.sh scripts/rebuild.sh .github/workflows/iso-build.yml)
SOURCE_SHA=$(git log -1 --format=%H -- "${inputs[@]}")
ISO=""
ISO_COMMIT=""
for dir in "$ROOT"/.vm-state/cloud-releases/cloud-*; do
  [[ -d "$dir" && ! -L "$dir" ]] || continue
  short=${dir##*/cloud-}
  [[ "$short" =~ ^[0-9a-f]{12}$ ]] || continue
  candidate=$(git rev-parse --verify "$short^{commit}" 2>/dev/null) || continue
  git merge-base --is-ancestor "$candidate" HEAD || continue
  git diff --quiet "$candidate" -- "${inputs[@]}" || continue
  file="$dir/titanos-amd64.hybrid.iso"
  [[ -f "$file" && ! -L "$file" && -f "$file.sha256" && ! -L "$file.sha256" ]] || continue
  read -r digest filename < "$file.sha256" || continue
  [[ "$digest" =~ ^[0-9a-f]{64}$ && "${filename#./}" == titanos-amd64.hybrid.iso ]] || continue
  if (cd "$dir" && printf '%s  %s\n' "$digest" titanos-amd64.hybrid.iso | sha256sum -c - >/dev/null); then
    # A lexicographic directory loop previously picked the older c945 ISO
    # before the newer ee3298 image and stopped at the first good checksum.
    # Compare Git ancestry, not filename order: the most recent compatible
    # source commit wins, and the checksum always remains mandatory.
    if [[ -z "$ISO_COMMIT" ]] || git merge-base --is-ancestor "$ISO_COMMIT" "$candidate"; then
      ISO="$file"
      ISO_COMMIT="$candidate"
    fi
  fi
done
if [[ -n "$ISO" ]]; then
  echo "Previewing verified TitanOS build ${ISO_COMMIT:0:12}."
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
# Stage 5 performance: prefer KVM when the current unprivileged WSL
# session genuinely exposes it. A prior blanket TCG override made even
# verified local KVM-capable laptops emulate every CPU instruction.
# This accelerates the guest CPU only, NOT its GPU/compositor.
PREVIEW_ACCEL="${TITANOS_PREVIEW_ACCEL:-auto}"
case "$PREVIEW_ACCEL" in
  auto|kvm|tcg) ;;
  *) echo "Invalid preview acceleration (auto, kvm or tcg)" >&2; exit 2 ;;
esac
if [[ "$PREVIEW_ACCEL" == auto ]]; then
  if [[ -r /dev/kvm && -w /dev/kvm ]]; then
    PREVIEW_ACCEL=kvm
  else
    PREVIEW_ACCEL=tcg
  fi
fi
echo "VM CPU acceleration: $PREVIEW_ACCEL (not GPU acceleration)."
if [[ "$PREVIEW_ACCEL" == kvm ]]; then
  echo "WSL nested KVM may be unstable under low-memory pressure."
  echo "The VM launcher enforces host memory headroom; no overrides enabled."
fi
# This Intel Iris Xe / WSL2 laptop reached a black 640x480 frame with
# non-GL Virtio, but booted the source-matched ISO and rendered the entire
# 1920x1080 Welcome desktop with standard VGA in the same KVM setup.
# Default to the verified local adapter; allow explicit non-GL Virtio
# for cloud/high-resolution diagnostics. Never enable experimental VirGL.
PREVIEW_VIDEO="${TITANOS_PREVIEW_VIDEO:-std}"
case "$PREVIEW_VIDEO" in
  virtio|std) ;;
  *) echo "Invalid preview video device (virtio or std)" >&2; exit 2 ;;
esac
echo "Preview video: $PREVIEW_VIDEO (non-GL; standard VGA verified locally, Virtio opt-in)."
# 1536 MiB was insufficient during a real PackageKit install: guest kernel
# OOM-killed desktop processes and LightDM returned to its greeter. The
# lower-memory mode is explicit only; test-qemu.sh still enforces >=768 MiB
# host headroom before allocating any guest memory, with no unsafe override.
PREVIEW_RAM_MB="${TITANOS_PREVIEW_RAM_MB:-2048}"
case "$PREVIEW_RAM_MB" in
  1536|2048) ;;
  *) echo "Invalid preview RAM (1536 or 2048 MiB)" >&2; exit 2 ;;
esac
echo "Preview RAM: $PREVIEW_RAM_MB MiB (host headroom enforced)."
# This Intel i5-1135G7 laptop has eight logical host CPUs. A third guest
# vCPU helps parallel desktop/browser work without consuming all host CPUs;
# keep 2 as an explicit fallback on weaker devices.
PREVIEW_CPUS="${TITANOS_PREVIEW_CPUS:-3}"
case "$PREVIEW_CPUS" in
  2|3) ;;
  *) echo "Invalid preview CPU count (2 or 3)" >&2; exit 2 ;;
esac
echo "Preview vCPUs: $PREVIEW_CPUS (KVM CPU only; not guest GPU acceleration)."
# This 8-GiB Windows laptop's WSL2 guest is CPU-rendering its virtual GPU.
# A 1536x864 preview draws 36% fewer pixels than 1080p and matches the host's
# logical 125%-scaled desktop. 1080p remains a reversible quality option;
# installed TitanOS display resolution and source wallpapers are untouched.
PREVIEW_RES="${TITANOS_PREVIEW_RES:-1536x864}"
case "$PREVIEW_RES" in
  1536x864|1920x1080) ;;
  *) echo "Invalid preview resolution (1536x864 or 1920x1080)" >&2; exit 2 ;;
esac
echo "VM software graphics: $PREVIEW_RES (set TITANOS_PREVIEW_RES=1920x1080 for full HD)."
TITANOS_VM_RAM_MB="$PREVIEW_RAM_MB" TITANOS_VM_CPUS="$PREVIEW_CPUS" TITANOS_VM_ACCEL="$PREVIEW_ACCEL" \
TITANOS_VM_VIDEO="$PREVIEW_VIDEO" TITANOS_VM_VIDEO_RES="$PREVIEW_RES" \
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
