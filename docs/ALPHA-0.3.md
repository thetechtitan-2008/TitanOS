# TitanOS Alpha 0.3 — source milestone

## Implemented
- Compact top panel with searchable Titan menu, running applications, network tray, audio, power and clock.
- Centered, automatically hiding dock with six installed application launchers.
- Arc-Dark / Papirus-Dark integration, restrained panel styling and matching terminal palette.
- Native GTK welcome hub with application launchers, real settings tools and system information.
- Local desktop guide and Super+E / Super+Enter / Super+Space shortcuts.
- First-login defaults that stop reapplying once successfully configured.
- Rebuild sequence restored: clean, configure, build.
- Unique dated archives verified against checksums before cleaning.
- VM launcher reports acceleration, supports optional UEFI, and isolates monitoring state from root-owned build logs.
- Regression test: bash tests/rebuild-flow.sh.

## Current evidence
The existing ISO is Alpha 0.2, built 2026-11-17. Its SHA-256 is:
1dc7b01b5db7de1f6945a08718a04df19c2f8a223fa2859fc739a714d234a80e

Verified remotely: checksum OK; BIOS QEMU boot reaches the Xfce desktop; Titan wallpaper, dark styling and TitanOS Live User identity appear. The live terminal reports Python 3.13.

Alpha 0.3 source validation: Python syntax, GTK CSS parsing, XML parsing, panel plugin references, installed launcher paths, shell syntax, Git whitespace check and rebuild regression test pass. This does not substitute for booting a rebuilt 0.3 ISO.

## Next build
Close the disposable QEMU live-test window before rebuilding to free memory.
In a Debian terminal:

    cd ~/my-os
    sudo bash scripts/rebuild.sh

The remote agent blocks privileged commands; run this locally. It archives the current ISO before cleaning. Do not remove the releases directory.

## Faster VM testing
The host has /dev/kvm, but the development user is not in the kvm group. An administrator can grant access:

    sudo usermod -aG kvm "$USER"

Start a fresh Debian login/session and check that id lists kvm and test -w /dev/kvm succeeds. Do not grant world-writable permissions to /dev/kvm.
Then:

    cd ~/my-os
    TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh

KVM usability must still be tested; device presence alone does not prove nested virtualization works. Explicit kvm mode fails instead of silently falling back.
For UEFI testing after the BIOS test VM has been closed:

    TITANOS_VM_FIRMWARE=uefi bash scripts/test-qemu.sh

## Release gates still open
- Build and boot Alpha 0.3; verify first-login panel, welcome, wallpaper and shortcuts.
- Validate the UI at 1366x768 and 1920x1080.
- Test internet, DNS, downloads, audio and normal application workflows.
- Test UEFI boot and usable hardware acceleration.
- Integrate and validate an installer only in a disposable virtual disk.
- Real hardware, Wi-Fi, suspend/resume, update/security and clean-build testing.

This is a live alpha, not a finished daily-use or installable release.
