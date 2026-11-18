# External SSD evaluation for TitanOS (no changes performed)

## Current verified state
Read-only Windows `Get-Disk` inspection on 18 November 2026 showed **only** the laptop's internal NVMe disk: SK hynix BC511, ~512 GB. The roommate's external USB SSD was **not connected** at that time.

The external SSD is **not automatically a safe installation target**. Creating bootable live media from an ISO using Etcher, Rufus (DD mode), `dd`, and many other tools can **overwrite the SSD's partition table and everything on it**. Installing Calamares to the wrong disk can destroy the laptop's Windows installation.

## Safe decision process
1. Get the roommate's clear permission to use the SSD. Ask whether it holds any files; make an independently verified backup first.
2. Connect the SSD and perform **read-only inventory only** using Windows PowerShell `Get-Disk | Select Number,FriendlyName,BusType,Size,PartitionStyle` or the project script `scripts/inspect-external-storage.ps1`. This script only reads disk and partition metadata; it never writes to a drive. Never infer disk identity from disk number alone (numbers change).
3. Prefer a **separate, spare USB flash drive** as live boot media and reserve the SSD solely as an installation target after the disposable QCOW2 install works. Both devices must be expendable or fully backed up before formatting.
4. First test **live mode without installing**. Verify UEFI boot, display, RTL8822CE Wi-Fi, Realtek Bluetooth 5, sound and laptop input devices, leaving the internal Windows disk unchanged.
5. Only after the installer has passed the QCOW2 test should an external SSD install be considered. Disconnect unrelated storage, identify target by model/capacity/serial using a read-only utility, review all installer partitioning actions, and request separate explicit approval.
6. Never disable Windows security, alter Secure Boot or rewrite boot records just to make a test pass without reviewing the impact first.
7. Retain a working Windows recovery method and backups. A live USB drive is not the same thing as an installed OS.

### STOP conditions
- The SSD contains another person's files or its contents are unknown.
- The visible target model/capacity does not match what was expected.
- The installer presents the laptop's internal NVMe as a possible target and there is any doubt which disk is selected.
- BIOS/UEFI, Wi-Fi/driver and installer tests have not been reviewed.

**There is no authorization to erase, format or install onto the roommate's SSD at this stage.**
