# TitanOS installer confirmation safety gate

The Calamares installer in TitanOS now sets `prompt-install: true`. Before its execution phase, Calamares must display a final confirmation prompt rather than immediately beginning partitioning and installation after the summary. This adds a human review point for an irreversible operation; it does **not** make the installer safe for an arbitrary physical disk.

- **Never** automate confirmation, guess the installation target, use physical or USB disks in VM tests, or change the Windows/UEFI boot configuration without a separately verified backup and informed consent.
- The existing QEMU installer launcher attaches only an allowlisted project-local disposable QCOW2 disk. Keep that allowlist and its backing-file checks intact.
- Check Calamares's device list and partition proposal visually before authorizing installation. On physical hardware, the owner must approve the exact target and confirm backups.
- Source test: `tests/validate-installer-branding.py` verifies the installer retains its normal `dont-chroot: false` install mode and the final confirmation gate. This static check is not an end-to-end Calamares dialog or physical installation test.
- After incorporation into the main branch, rebuild an ISO and verify the confirmation prompt in an isolated disposable VM **before** relying on this change. Do not present this source change as already installed in prior ISO images.
