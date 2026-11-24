# Stage 5 — native Intel Iris Xe hardware qualification: evidence and blocker

Date: 24 November 2026 (India time). The user wants Stage 5 fully finalized with fast, responsive real Intel Iris Xe graphics. No 4K condition.

## Physical Windows laptop (read-only checks; no machine configuration changes)

- Windows machine: HP Laptop 15s-fq2xxx; 8,215,093,248 bytes RAM (~8.2 GB), Intel(R) Iris(R) Xe Graphics, device status OK.
- Windows Intel graphics driver 31.0.101.5186; current display mode 1920x1080. This establishes **Windows** GPU functionality, not accelerated rendering in TitanOS.
- The Windows `Get-Disk` inventory exposed exactly **one physical drive**, Disk 0, internal 512,110,190,592-byte NVMe SK hynix BC511, GPT and Online. **No separate bootable USB/external SSD was connected** to this machine at this checkpoint.
- The connected Linux process is Debian WSL2, kernel `6.18.58.1-microsoft-standard-WSL2`. `systemd-detect-virt` returned `wsl`, and /dev/dxg /dev/dri/renderD128 are WSL-facing devices, not a directly booted TitanOS X11/DRM session.
- Read-only execution of the actual packaged `qualify-stage5-graphics.py` against this environment correctly reported `target: physical_1080p_60` and `assessment.status: NOT_CERTIFIED`, citing the lack of native/nonvirtualized environment, Intel PCI ownership, a physical DRM monitor in TitanOS, a validated GLX Intel renderer, active 1080p/59+ XRandR display, and native frame-clock measurements. **No GPU certification or real FPS claim can be inferred**.

## All software acceptance already complete

The owner-published private release [titanos-iso-d863bc2adaff](https://github.com/thetechtitan-2008/TitanOS/releases/tag/titanos-iso-d863bc2adaff) was independently checksum verified; source tests, full 1080p framebuffer six-theme cycle with return to Original, 1080p cloud app smoke, one private cloud boot and a fresh installed two-login VM test all returned SUCCESS. Intel graphics firmware/Mesa packages and native GLX with Xfwm4 fallback are already included. The live ISO's specific SquashFS Firefox library read was about 7.4x faster after switching from XZ to Zstd, but this is NOT whole-desktop, GPU or input responsiveness measurement. Exact evidence: `docs/STAGE5-SOFTWARE-ACCEPTANCE-20261124.md`.

Another read-only local verification on 24 Nov returned:
- `sha256sum -c`: `titanos-amd64.hybrid.iso: OK`.
- `scripts/release-check.sh`: `PASS: both BIOS and UEFI El Torito boot entries present`.
- Direct native qualification from WSL: `NOT_CERTIFIED`, correctly rejecting virtualization.

## What is actually necessary for the remaining Stage 5 hardware acceptance

A real Intel Iris Xe graphics result requires a **native boot of the exact released TitanOS ISO** on physical compatible hardware, not an ordinary WSL2 or QEMU session. This checkpoint cannot arrange that boot safely: there is no disposable removable boot medium attached, Windows owns the only physical system drive, and a reboot would disconnect the remote computer interface.

**No attempt was made to modify/erase the sole Windows NVMe drive, overwrite the bootloader, change Secure Boot, flash unconfirmed USB storage, or reboot into an untested boot entry.** These would risk personal data and could strand the machine with no remote access.

When a spare USB device expressly designated for overwriting is connected and a native live boot can be performed, the existing TitanOS menu item **TitanOS Graphics Qualification** runs the read-only `/usr/local/share/titanos/qualify-stage5-graphics.py --benchmark 20`. The qualification gate requires a genuinely native Intel GPU renderer, nonvirtualized Linux, 1920x1080 at >=59 Hz on a connected physical DRM display, >=120 frame intervals and reasonable GTK frame-clock p95; it reports only `CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW` if all are satisfied. A person must still visually check real input latency and stability. Save the JSON outcome before calling the hardware gate complete. Do not regard Windows GPU status, WSL D3D12 or a VM 3D mode as equivalent.

**Checkpoint:** Stage 5 software, UI, live-ISO and installed-VM verification is complete. Real Iris Xe native GPU certification **remains blocked pending separate boot medium and physical native session**. Stage 6 production security/compatibility tests remain separate.
