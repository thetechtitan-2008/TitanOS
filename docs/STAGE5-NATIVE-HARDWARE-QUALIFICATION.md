# TitanOS Stage 5 — physical GPU qualification

**Scope:** The existing TitanOS Debian 13/Xfce project. This is a release acceptance gate, not a request to reinstall or modify Windows.

## Why a virtual-machine screenshot is not a pass

- The developer laptop has Intel Iris Xe and a physical **1920×1080** panel (Windows 125% scaling gives a logical 1536×864 desktop). The built-in display cannot physically demonstrate 3840×2160/60 Hz.
- KVM accelerates guest CPU instructions, not the standard-VGA/Xfce guest GPU. The proven diskless 1080p ISO can show the full desktop and install real packages, but its Mesa llvmpipe renderer is software.
- Per-process WSLg Mesa D3D12 can access Intel Xe from the Windows-hosted Linux development environment. This is not TitanOS inside the VM or booted natively.
- Earlier experimental VirGL/GL guest modes caused instability; don't rerun those or weaken host KVM/DRI permissions, firmware or security settings.

## Shipped fail-closed qualification (read-only)

This release source now includes the command:

    python3 /usr/local/share/titanos/qualify-stage5-graphics.py --benchmark 20

The **TitanOS Graphics Qualification** menu entry runs this in an Xfce terminal. It opens a temporary fullscreen GTK animation for 20 seconds and automatically closes it. No sudo, driver changes, package installs, persistence, disk flashing or display-mode changes.

A 4K/60 **candidate** result requires all these independent checks:

1. Native (not WSL/QEMU/VM) environment.
2. An actual accelerated OpenGL renderer; rejects llvmpipe/softpipe/software renderers.
3. Connected physical DRM monitor, Linux render node and Intel GPU PCI device.
4. Active XRandR desktop at least 3840×2160 and **actual** refresh at least 59 Hz (not merely an advertised EDID mode).
5. At least 120 GTK frame-clock intervals, p95 at most 20 ms and no more than 5% above 25 ms.

An all-green automated result is **CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW**, not physical end-to-end certification. GTK timing is not the presentation time of every Xfce/compositor frame, physical monitor scanout or input lag. A real-world view of Picom/Xfwm effects, visual stutter, physical display modes and sustained interaction remains required.

A separate limited --allow-1080p --benchmark 20 profile captures a native 1080p baseline only; even a good result is not accepted as a 4K Stage 5 completion.

## Verification on the current machine

On 23 November 2026, the source tool and unit cases passed, including correctly refusing fake WSL, QEMU, 1080p, 30 Hz, llvmpipe, absent DRM, no frame metrics and poor frame pacing. A real host WSLg GTK-only 8-second probe generated **450 frame-clock intervals, median 16.67 ms, p95 33.33 ms and 6% over 25 ms**, with expected **NOT_CERTIFIED**. This is developer-host evidence only, NOT a TitanOS GPU benchmark.

The last ISO cf7837a9f8d3 already passed real 1080p GUI, TitanOS Software package search, real cowsay PackageKit install and post-install 2 GiB responsive desktop checks. The graphics qualification source addition requires a new exact-source ISO build before it can be considered shipped.

## Safe final validation

A native TitanOS live boot with accessible Intel Xe, a connected active 4K/60 display, and a reviewed recovery procedure are prerequisites. A software-rendered QEMU guest cannot satisfy them. Do not flash/partition/install the laptop Windows drive or external SSD without a reviewed target. Leave full Stage 5 physical hardware acceptance open until real native evidence exists; Stage 6 remains separate release/hardware validation.
