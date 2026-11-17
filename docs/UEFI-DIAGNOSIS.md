# UEFI boot fault — evidence and isolation

## Observed on November 18, 2026

Both tests used the **same Alpha 0.3 ISO** built on Debian 13 (Linux 6.12.117-1), OVMF's `OVMF_CODE_4M.fd`, a fresh project-local OVMF vars copy, and QEMU x86_64. Neither test attached a physical disk.

| VM configuration | Observed |
|---|---|
| UEFI + KVM, 1536 MB, 2 vCPUs | OVMF GRUB boot menu appears. After boot entry, Linux produces a kernel trace during module loading, including `change_page_attr_set_clr`, `set_memory_rw`, and `module_finalize`. |
| UEFI + TCG software emulation, 1024 MB, 2 vCPUs | Reached the branded TitanOS graphical screen without reproducing the visible KVM crash. Full login/desktop usability was **not** verified. |

Evidence screenshots:
- `docs/evidence/uefi-kvm-repeat-kernel-trace-20261118.png`
- `docs/evidence/uefi-tcg-graphical-screen-20261118.png`

QMP confirmed KVM was **enabled=true** in the first test, and **enabled=false** in the second. This narrows the failure to the combination of guest kernel, virtual firmware, virtual CPU and KVM environment, but does **not** identify the root cause.

## Controlled next experiments

1. Retest the latest built ISO to ensure the issue is not specific to the previous Alpha.
2. Compare KVM UEFI with one vCPU vs two (without changing host virtualization features).
3. Capture the complete kernel trace and module name before changing kernel packages.
4. Test a different supported virtual CPU/machine combination in a disposable VM, preserving the exact command and outcome.
5. Confirm full software-emulated UEFI desktop login separately.
6. Only after VM validation, evaluate UEFI on a noncritical physical machine without installing or altering its disks.

Do not weaken Windows virtualization security, change physical partitions, or assume an emulator fault means physical hardware boot will fail. Conversely, do not claim UEFI release support from reaching GRUB or the graphical greeter alone.
