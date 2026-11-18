# UEFI graphical boot and Linux kernel warning: evidence and outstanding checks

## What is verified

The November 18, 2026 TitanOS Cosmos live ISO has verified SHA256 `2c4f4ddfa4bd1e40b090aef1f1e39b24a362485a281b921666ed249aaacd4733` and uses Debian 13's Linux 6.12.117 kernel.

| Configuration | Observation |
| --- | --- |
| BIOS + KVM, 2 vCPUs, 1536 MB | Graphical desktop and Orbit Hub worked |
| UEFI + KVM, **1 vCPU, 2048 MB** | Graphical desktop and Orbit Hub worked |
| UEFI + KVM, **2 vCPUs, 2048 MB** | Graphical desktop and Orbit Hub worked |
| Earlier UEFI + KVM, 2 vCPUs, 1536 MB | Large kernel module-loading call trace shown; earlier test was stopped before a verified desktop |
| Earlier UEFI + TCG | Reached a branded graphical screen; full desktop not verified |

Screenshots:
- `docs/evidence/cosmos-uefi-kvm-1vcpu-desktop-20261118.png`
- `docs/evidence/cosmos-uefi-kvm-2vcpu-desktop-20261118.png`
- `docs/evidence/uefi-kvm-repeat-kernel-trace-20261118.png`

All tests used **project-local virtual OVMF vars** and **no physical disk**.

## Likely upstream warning, not confirmed root cause

Our boot-time stack trace includes `change_page_attr_set_clr`, `set_memory_rw` and `module_finalize`. Debian kernel 6.12.117 has matching reports of a **CPA W^X memory-permission regression** at:
- https://bugs.debian.org/1153990
- https://bugs.debian.org/1154054
- https://lkml.iu.edu/hypermail/linux/kernel/2611.1/18326.html

At least one reporter stated that their warning did not prevent boot. This is consistent with later TitanOS tests that reached the desktop. However, don't conclude the warning is harmless on every system or that this specific bug is definitely the root cause without a complete `dmesg`/journal comparison.

**Do not silence warnings by weakening kernel memory permissions or disabling Windows virtualization security.** Follow Debian's fix status and upgrade the kernel in a later build after compatibility and security review.

## Remaining UEFI release gates

- [ ] Repeat clean UEFI + KVM boot several times and look for intermittent hangs
- [ ] Record complete warning from kernel journal with the affected module
- [ ] Validate EFI bootloader installation and boot from an *installed* QCOW2 without ISO
- [ ] Verify suspend/reboot, filesystem integrity and virtual graphics under UEFI
- [ ] Safe **live** boot on physical hardware, without partitioning or installation
- [ ] Test secure boot compatibility and fallback boot procedure after manual review

**Correct milestone:** UEFI *live graphical boot* was verified. UEFI *installed-system boot*, stability and hardware compatibility are NOT verified.
