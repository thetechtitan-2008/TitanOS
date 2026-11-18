# TitanOS Calamares installer: experimental only

## Included in the current Cosmos ISO

The verified November 18, 2026 ISO package manifest includes `calamares` and `calamares-settings-debian`. Inside the live guest, `command -v calamares` resolved to `/usr/bin/calamares`, and the Debian `Install Debian` launcher exists.

**No installation to a disk has been performed or verified.** Calamares' Debian launcher calls `pkexec` and `sudo`; those privileged actions require direct, separate user authorization. Do not work around Desktop Commander privilege restrictions. Debian branding and installation credits also need review.

## Safe test

1. Stop other QEMU VMs. Use the project's VM launcher in **BIOS mode** first (UEFI install as a separate release test):

```bash
cd ~/my-os
TITANOS_VM_INSTALL_TEST=1 TITANOS_VM_RAM_MB=2048 TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh
```

2. The ONLY attached guest disk is `~/my-os/.vm-state/titanos-install-test.qcow2`, a sparse 24-GiB virtual image. The host Windows NVMe disk and roommate's USB SSD are NEVER attached.
3. The user personally launches `Install Debian` inside the VM and authorizes the required privileged operations locally. The installer target MUST be the 24-GiB **VirtIO** disk only, and partitioning needs to be reviewed before committing.
4. Record whether locale, user setup, partitioning, copy phase, bootloader and completion succeed.
5. After shutdown, boot the virtual disk **without the ISO**:

```bash
bash scripts/test-installed-qemu.sh
```

6. Confirm independent boot, account login, UI, networking, updates and reboot. UEFI installation needs an independent controlled procedure and proper OVMF var persistence; don't infer success from BIOS alone.

## Acceptance checklist

- [ ] Calamares launches and can obtain permission through normal user consent
- [ ] Installer sees only the approved 24-GiB disposable VirtIO QCOW2 disk
- [ ] Installation completes without fatal errors
- [ ] Installed system boots without the ISO
- [ ] Installed system login, UI and internet work
- [ ] Reboot and second boot work
- [ ] UEFI bootloader/EFI partition testing complete separately
- [ ] Licensing/attribution and branded installer reviewed

Never boot/install from a physical SSD during these virtual tests.
