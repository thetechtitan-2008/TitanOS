# TitanOS Stage 5 — physical GPU qualification

**23 Nov 2026 owner scope update (supersedes historical 4K gate below):**
The owner dropped the 4K requirement. An actual native 1920×1080/59+ Hz
Intel Iris Xe X11 session is now the target for Stage 5 GPU frame-pacing
qualification. The menu's default `--benchmark 20` uses this 1080p criterion;
`--require-4k` is optional and must never block 1080p acceptance. Older
4K-only text and cloud evidence below are historical, not current requirements.
A passing GTK proxy result remains a candidate for physical visual review,
never automatic proof of physical scanout or lag-free use.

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

The earlier ISO `cf7837a9f8d3` passed real 1080p GUI, TitanOS Software package search, an actual `cowsay` PackageKit installation and the 2-GiB post-install responsive desktop test. **The latest exact-source ISO is `56f51b5a0a4b`**, published by successful unattended build [45073068789](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45073068789), then restored to the developer laptop via the SHA-256-verified patch workflow [45073098596](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45073098596). Its complete image SHA-256 is `dc55074f012442e586fe06879f8b961d75c00fa93cf55505e723b220e6f4f224`; BIOS and UEFI boot catalog PASS. The actual rebuilt ISO boots to the full Titan Original desktop, runs TitanOS Software with 61 launchers and launches the **packaged** graphics qualifier. The real guest's 20-second benchmark correctly returns **NOT_CERTIFIED** for KVM llvmpipe, 1920×1080, p95 33.33 ms, 56.35% intervals over 25 ms. [Live guest test evidence](evidence/stage5-56f51b5-graphics-qualifier-result-20261123.png).

**4K virtual-display software rendering acceptance now PASSED:** [GitHub run 45167014207](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45167014207) displayed a genuine 3840×2160 QEMU framebuffer. Strict live wallpaper pixel checks returned **Imperial MAE 0.00** and **restored Original MAE 0.00**. The five allowlisted application commands completed and captured GUI frames, but screenshot artifact quota prevented their independent review. This **does not** measure Intel Xe hardware compositing, physical 4K output, screen scanout or 60 FPS.

**Installed-system software acceptance also passed**: verified GitHub run [45165804836](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45165804836) authenticated two distinct boot IDs, preserved Pearl theme and 2×/motion choices, confirmed Picom persisted and restored Xfwm4, recovered from a forced Picom crash, and completed all six user themes and a return to Original. Its serial log ends with `QA_SIX_THEMES_GRAPHICAL_SESSION` and `QA_PERSISTED`. This concludes the software/installed-profile milestone, **not the separate native Intel Xe physical 4K/60 hardware certification**.

## Safe final validation

A native TitanOS live boot with accessible Intel Xe, a connected active 4K/60 display, and a reviewed recovery procedure are prerequisites. A software-rendered QEMU guest cannot satisfy them. Do not flash/partition/install the laptop Windows drive or external SSD without a reviewed target. Leave full Stage 5 physical hardware acceptance open until real native evidence exists; Stage 6 remains separate release/hardware validation.
