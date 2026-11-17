# TitanOS / OAS

**Status: experimental Debian 13 (Trixie) x86_64 live desktop distribution — not a release-ready operating system.**

TitanOS uses Debian's kernel and package ecosystem, Xfce, a native GTK welcome hub, custom desktop branding, and a reproducible Debian live-build configuration.

## Current validated milestone

- The existing Alpha 0.3 ISO has a verified SHA-256 checksum and reaches a graphical Xfce desktop under BIOS + KVM in QEMU.
- The original TitanOS live application and file-manager launcher have been exercised in the VM.
- An XRandR-based wallpaper correction was observed working when applied manually in the guest. The **automatic version remains source-only** and requires a fresh build and boot test.
- The existing ISO reaches a Titan-branded graphical screen with UEFI + **TCG** emulation, but a complete desktop was **not yet established**.
- UEFI + KVM triggers a kernel trace during module loading. It remains a blocker.

## New work not present in the existing ISO

- Experimental Calamares installer packages (`calamares`, `calamares-settings-debian`) added to the next build's package lists.
- A safe QEMU installer-test option using a **project-local, disposable QCOW2 disk**, never the actual Windows drives.
- Package availability, shell syntax and build regression tests passed.
- Full installer functionality, reboot from disk, EFI install and USB boot have **not been verified**.

## Backup and checkpoints

- Read **[PROGRESS.md](PROGRESS.md)** first. It supersedes older docs.
- The source Git repository is backed up to a private GitHub repo: https://github.com/thetechtitan-2008/TitanOS .
- The ISO, build caches and old release archives live only on the development computer (under Debian WSL on D:) and are ignored by Git.
- Preserve the previous ISO and archive files as long as the next build isn't verified.

## Build the next ISO

In the VS Code **Debian WSL** terminal (privileged build requires the user to approve locally):

```bash
cd ~/my-os
sudo bash scripts/rebuild.sh
```

The rebuild script verifies the archive, cleans generated stages, reconfigures, then builds the next ISO. Do not run it twice while a build is active.

## Test without touching physical storage

```bash
cd ~/my-os
TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh
```

For experimental installer testing *after rebuilding*:

```bash
TITANOS_VM_ACCEL=kvm TITANOS_VM_INSTALL_TEST=1 bash scripts/test-qemu.sh
```

The installer test uses **only** `~/my-os/.vm-state/titanos-install-test.qcow2` as a guest hard drive. **Never install onto a physical drive** before all release gates pass.

Read [installer notes](docs/INSTALLER-EXPERIMENT.md), [verification notes](docs/VERIFICATION.md), [roadmap](docs/ROADMAP.md), and [build guide](docs/BUILD.md).
