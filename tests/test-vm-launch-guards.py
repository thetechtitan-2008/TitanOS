#!/usr/bin/env python3
"""Static checks for the single-disposable-drive QEMU test launcher.

Not a substitute for verifying the QEMU command and guest device list at runtime.
"""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
launcher = (root / "scripts/test-qemu.sh").read_text()
installed = (root / "scripts/test-installed-qemu.sh").read_text()

checks = (
    'DISK_NAME="${TITANOS_VM_TEST_DISK_NAME:-titanos-install-test.qcow2}"',
    'titanos-install-test.qcow2|titanos-branding-preview.qcow2)',
    'DISK="$ROOT/.vm-state/$DISK_NAME"',
    '[[ ! -L "$DISK" ]]',
    "qemu-img create -f qcow2",
    'file format: qcow2',
    "^backing file:",
    '-nodefaults -drive "file=$DISK,format=qcow2,if=virtio"',
    'VARS_NAME="${TITANOS_VM_UEFI_VARS_NAME:-uefi-vars.fd}"',
    'uefi-vars.fd|branding-preview-uefi-vars.fd)',
    '[[ ! -L "$VARS_TARGET" ]]',
    'if [[ ! -e "$VARS_TARGET" ]]',
    'flock -n 9',
    'VIDEO="${TITANOS_VM_VIDEO:-std}"',
    'std|virtio)',
    '-vga "$VIDEO"',
    'VIDEO_RES="${TITANOS_VM_VIDEO_RES:-1920x1080}"',
    '1536x864|1920x1080|2560x1440|3840x2160)',
    'VGA,edid=on,xres=$WIDTH,yres=$HEIGHT,vgamem_mb=$VGA_MEMORY',
    'virtio-vga,edid=on,xres=$WIDTH,yres=$HEIGHT',
    '"${VIDEO_ARGS[@]}"',
    'TITANOS_VM_FULLSCREEN',
    'ARGS+=(-full-screen)',
    'TITANOS_VM_ALLOW_LOW_HEADROOM',
    'free_kb < RAM * 1024 + 786432',
    'Refusing low-headroom WSL guest',
    'NET_MODEL="${TITANOS_VM_NET_MODEL:-virtio-net-pci}"',
    'virtio-net-pci|e1000)',
    '-nic "user,model=$NET_MODEL"',
)
for item in checks:
    assert item in launcher, item
# Serial capture must be strictly opt-in, local to the disposable state
# directory, and reject symlinks rather than touching arbitrary files.
for required in (
    'TITANOS_VM_SERIAL_LOG:-0',
    'SERIAL_LOG="$ROOT/.vm-state/live-serial.log"',
    '[[ ! -L "$SERIAL_LOG" ]]',
    '-serial "file:$SERIAL_LOG"',
    'TITANOS_VM_SERIAL_LOG must be 0 or 1',
    'TITANOS_VM_HEADLESS:-0',
    'TITANOS_VM_HEADLESS must be 0 or 1',
    '-display none',
):
    assert required in launcher, required
assert "TITANOS_VM_INSTALL_TEST" in launcher
assert "titanos-install-test.qcow2" in installed
assert 'VIDEO="${TITANOS_VM_VIDEO:-std}"' in installed
assert 'std|virtio)' in installed
assert '-vga "$VIDEO"' in installed
assert 'VIDEO_RES="${TITANOS_VM_VIDEO_RES:-auto}"' in installed
assert '1920x1080|2560x1440)' in installed
assert 'RAM="${TITANOS_VM_RAM_MB:-1536}"' in installed
assert 'free_kb < RAM * 1024 + 786432' in installed
assert 'Refusing low-headroom WSL installed guest' in installed
assert 'TITANOS_VM_ALLOW_LOW_HEADROOM' in installed
assert 'TITANOS_VM_EPHEMERAL' in installed
assert 'ARGS+=(-snapshot)' in installed
assert 'TITANOS_VM_HEADLESS' in installed
assert 'ARGS+=(-display none)' in installed
assert 'mktemp "$ROOT/.vm-state/titanos-stage5-uefi-XXXXXX.fd"' in installed
assert 'trap \'rm -f -- "$UEFI_TMP"\' EXIT' in installed
assert 'if [[ "${TITANOS_VM_EPHEMERAL:-0}" == 1 ]]' in installed
assert '"${VIDEO_ARGS[@]}"' in installed
assert "-cdrom" not in installed, "Installed boot must not depend on the live ISO"
preview = (root / "scripts/launch-titanos-preview.sh").read_text()
for required in (
    "sha256sum -c",
    'PREVIEW_RAM_MB="${TITANOS_PREVIEW_RAM_MB:-2048}"',
    '1536|2048)',
    'TITANOS_VM_RAM_MB="$PREVIEW_RAM_MB"',
    'TITANOS_PREVIEW_CPUS:-3',
    '2|3)',
    'TITANOS_VM_CPUS="$PREVIEW_CPUS"',
    'host headroom enforced',
    'TITANOS_VM_ACCEL="$PREVIEW_ACCEL"',
    'TITANOS_PREVIEW_ACCEL:-auto',
    'if [[ -r /dev/kvm && -w /dev/kvm ]]',
    'PREVIEW_ACCEL=tcg',
    'TITANOS_PREVIEW_VIDEO:-std',
    'virtio|std)',
    'TITANOS_VM_VIDEO="$PREVIEW_VIDEO"',
    'TITANOS_PREVIEW_RES:-1536x864',
    '1536x864|1920x1080)',
    'TITANOS_VM_VIDEO_RES="$PREVIEW_RES"',
    "TITANOS_VM_HEADLESS=0",
    "TITANOS_VM_INSTALL_TEST=0",
    'bash scripts/test-qemu.sh "$ISO"',
):
    assert required in preview, required
# Never silently open an old alpha image just because its SHA-256 is valid.
# Real Stage 5 demos must match the latest tracked OS source commit.
for required in (
    'git merge-base --is-ancestor "$candidate" HEAD',
    'git diff --quiet "$candidate" -- "${inputs[@]}"',
    'ISO_COMMIT=""',
    'git merge-base --is-ancestor "$ISO_COMMIT" "$candidate"',
    'ISO_COMMIT="$candidate"',
    'Previewing verified TitanOS build ${ISO_COMMIT:0:12}',
    'sha256sum -c -',
    'TITANOS_PREVIEW_ALLOW_LEGACY:-0',
    'Refusing to open an older alpha',
):
    assert required in preview, required
for forbidden in ("sudo ", "/dev/sd", "/dev/nvme", "TITANOS_VM_INSTALL_TEST=1"):
    assert forbidden not in preview, forbidden
print("PASS: preview VM source provenance and installed-boot guardrails.")
