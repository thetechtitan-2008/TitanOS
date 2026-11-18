# TitanOS VM development host: intermittent WSL service timeouts

## Verified on 18 November 2026

Windows host: HP Laptop 15s-fq2xxx; Intel i5-1135G7, 8 GiB physical RAM. Windows build **26200.9974**. WSL **3.0.5.0**, WSL kernel **6.18.58.1-1**, WSLg **1.0.79**. Debian WSL2 currently offers ~3.7 GiB of RAM plus 1 GiB swap, with `/dev/kvm` available.

The latest TitanOS Cosmos 1.6-GB ISO has successfully reached graphical desktops under BIOS/KVM and UEFI/KVM. **However**, repeated QEMU test sessions have intermittently coincided with Windows-side `Wsl/Service/WSAETIMEDOUT` errors, including:
- UEFI + KVM + an emulated HD Audio device (2048 MB guest), and
- BIOS + KVM + a project-local disposable QCOW2 install target (2048 MB guest).
- BIOS + KVM live Alpha 0.4, 1536 MB RAM / 1 vCPU, **after the Firefox launcher was clicked in the otherwise working graphical desktop**. A subsequent WSL command returned `Wsl/Service/WSAETIMEDOUT` before any browser HTTPS result could be verified. The test is **inconclusive**, not proof of a Firefox-specific bug.

In each incident, new `wsl.exe -d Debian --exec ...` commands temporarily stalled. Terminating **Debian only** with `wsl.exe --terminate Debian` eventually recovered the environment. After recovery Git was clean, previous ISOs and the 24-GiB sparse QCOW2 were intact, and no QEMU test remained running.

**This does not establish the root cause.** It may relate to nested KVM, the guest kernel, WSL version, host resource pressure or an unrelated WSL issue. Do not make unsupported claims of a particular bug.

## Related publicly reported WSL symptoms
- Microsoft WSL issue #42006 reports `Wsl/Service/WSAETIMEDOUT` and freezes on WSL 3.0.3; our WSL version is **3.0.5**, so a shared root cause is **not confirmed**: https://github.com/microsoft/WSL/issues/42006
- Official WSL troubleshooting: https://learn.microsoft.com/en-us/windows/wsl/troubleshooting

## Safe diagnostic baseline

From Windows PowerShell (non-elevated):

```powershell
wsl --version
wsl --list --verbose
Get-Process -Name vmmemWSL,wslservice -ErrorAction SilentlyContinue |
  Select-Object ProcessName,CPU,WorkingSet64
```

From Debian (when healthy):

```bash
free -h
ls -l /dev/kvm
pgrep -af qemu-system-x86_64 || true
```

## Safety and test strategy
1. Ensure the project is committed and pushed **before** risky VM experiments.
2. Never run a second QEMU VM concurrently. Preserve working ISOs.
3. Prefer simple BIOS/KVM 1–2 vCPU live tests with 1.5–2 GiB guest RAM, monitoring both host and guest resources. This is a **test plan**, not proof such settings avoid the bug.
4. If KVM causes service timeouts again, use software emulation `TITANOS_VM_ACCEL=tcg` for diagnostic comparison (will be slow), or consider a **separately approved** Windows-native VM environment. Do not disable Windows virtualization security to make nested KVM work.
5. If WSL becomes unresponsive, record the exact command, time, Windows/WSL versions and observations. Only terminate Debian if no unsaved user work or builds are running. Do **not** kill WSL services forcibly or reset the distro.
6. This is a live Linux development test, **not a signal that TitanOS itself is slow on physical hardware**.
7. Do not use the roommate's external SSD to work around the VM issue unless its owner explicitly consents and it has been confirmed disposable or fully backed up.

No Windows settings, WSL allocation, system partition tables, physical disks or security controls were changed during this investigation.
