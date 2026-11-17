# TitanOS experimental installer integration

## What has been added
Debian 13 provides the native Calamares graphical installer and the Debian-maintained `calamares-settings-debian` integration. Their packages are listed in `config/package-lists/titan-installer.list.chroot` for the **next** Alpha build.

This adds an **experimental installer candidate**; it does NOT prove that installation, bootloader configuration or installed-system boot is functional. The existing ISO was built before these files changed.

Debian's settings initially use Debian branding. Do not relabel it as fully independent or production ready until the installation flow and credits are reviewed.

## How to test safely
**Do not run installer tests on a physical drive.** First build a new ISO using the documented privileged build process. Then use this exact command:

```bash
cd ~/my-os
TITANOS_VM_ACCEL=kvm TITANOS_VM_INSTALL_TEST=1 bash scripts/test-qemu.sh
```

The test launcher creates or reuses ONLY `~/my-os/.vm-state/titanos-install-test.qcow2`, a sparse 24-GB virtual disk. Never pass a Windows disk, real `/dev/sdX` device, existing data drive, or host folder to QEMU.

Install TitanOS onto the **empty disposable virtual disk only**. Verify you can shut down the VM, reboot without the ISO (a separate safe VM command to be created after installer success), log in, and run apps.

## Acceptance criteria
- [ ] Calamares launches from the live desktop
- [ ] Target selection lists ONLY the isolated virtual disk
- [ ] Locale, user account and partitioning operations complete
- [ ] The installer reports success and logs no fatal errors
- [ ] Installed system boots from the virtual disk independently of the ISO
- [ ] Graphical desktop, user login, networking and package updates work
- [ ] Shutdown/reboot and second boot work
- [ ] UEFI install and encrypted install are evaluated separately
- [ ] Branding and licensing notices reviewed

The installer is experimental and must not be advertised as tested until all required checks pass.
