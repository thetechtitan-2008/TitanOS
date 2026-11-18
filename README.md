# TitanOS — Cosmos Edition (experimental alpha)

**A Debian 13 (Trixie) x86_64 live distribution with an original cosmic Xfce desktop, custom icons and GTK Orbit Hub. Not ready for installation to a personal computer.**

TitanOS is based on Debian/Linux rather than a kernel or desktop environment implemented from scratch.

## Actual verified state (November 18, 2026)

- Latest live ISO: `titanos-amd64.hybrid.iso`, approximately 1.6 GB; SHA256 `2c4f4ddfa4bd1e40b090aef1f1e39b24a362485a281b921666ed249aaacd4733`, verified.
- **BIOS + KVM:** graphical desktop, native GTK welcome app, black-hole/nebula wallpaper, custom Cosmos icon theme, top panel and centered dock verified.
- **UEFI + KVM:** graphical desktop and welcome app successfully reached with **1 and 2 vCPUs** at 2 GiB guest RAM. Older tests showed a boot-time kernel memory-permission warning; kernel 6.12.117 has matching upstream Debian bug reports. This is not proof that UEFI installation or boot is stable on actual hardware.
- Guest network manager and DNS resolved successfully; GTK Network Connections launched.
- Bluetooth and XFCE Task Manager apps launched, but **Bluetooth device and physical Wi-Fi functionality were not tested** because the default QEMU VM provides only virtual Ethernet.
- Read-only TitanOS Diagnostics launched; systemd startup baseline measured ~16.2 seconds in BIOS+KVM in one run.
- Calamares **packages and launcher are present in the current ISO**. Installing to and booting from a disposable QCOW2 disk remains unverified.
- The default 1536 MB test VM is memory-constrained when multiple apps launch; test with 2048 MB when WSL host memory permits.

## Project and evidence
- Full current checkpoint: [PROGRESS.md](PROGRESS.md)
- [Cosmic design system](docs/COSMIC-DESIGN.md)
- [Connectivity and performance](docs/CONNECTIVITY-AND-PERFORMANCE.md)
- [UEFI/boot warning investigation](docs/UEFI-DIAGNOSIS.md)
- [Experimental installer](docs/INSTALLER-EXPERIMENT.md)
- [External SSD safety](docs/EXTERNAL-SSD-SAFETY.md)
- [Intermittent WSL2 / nested-KVM service timeout investigation](docs/WSL-VM-STABILITY.md)
- [Cosmos boot-menu and splash branding (next Alpha 0.4 source build)](docs/BOOT-BRANDING.md)
- [Third-party attributions and release licensing](docs/ATTRIBUTION.md)
- Source backed up on [private GitHub](https://github.com/thetechtitan-2008/TitanOS). Large ISOs, build caches and QEMU disk images live on the developer PC only.

## Read-only ISO preflight

```bash
cd ~/my-os
bash scripts/release-check.sh
```

This verifies the current ISO checksum, El Torito BIOS and UEFI boot entries, and required package manifest records without writing, mounting or modifying any disk. It does **not** prove successful installation or physical driver compatibility.

## Safe live preview

```bash
cd ~/my-os
TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

This attaches the ISO read-only and **no guest hard drive**. To see UEFI mode:

```bash
TITANOS_VM_FIRMWARE=uefi TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

## Future installation test — virtual disk only

```bash
TITANOS_VM_INSTALL_TEST=1 TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

Only `~/my-os/.vm-state/titanos-install-test.qcow2` is added as a guest hard drive. **Installer actions need local user authorization**; do not attempt root elevation through the remote agent. After a successful installer test, use `bash scripts/test-installed-qemu.sh` to boot exclusively from this QCOW2 (without attaching an ISO or physical disk).

## Building a revised ISO

Only after a source change and when no QEMU VM/build is running, the laptop user may authorize privileged operations in their own Debian WSL terminal:

```bash
cd ~/my-os
sudo bash scripts/rebuild.sh
```

Preserve the last tested ISO and archives. **Do not flash or install to the roommate's external SSD until its contents are backed up, device identity is verified, and explicit separate permission is provided.**
