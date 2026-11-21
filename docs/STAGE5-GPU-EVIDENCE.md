# TitanOS Stage 5 — Graphics acceleration evidence and outstanding gates

Date: 21 November 2026. Scope: **existing** Debian 13 / Xfce TitanOS project in `~/my-os`.

## Reproducible read-only result

On the Windows/WSL2 development laptop with Intel Iris Xe and /dev/dxg, `bash tools/probe-stage5-wslg-gpu.sh` launched the existing build-root `glxinfo -B` **twice**, using per-process environment values only (15-second timeout, no global configuration):

| WSLg GLX mode | Device and driver | Accelerated? |
|---|---|---|
| Unmodified default | Mesa llvmpipe, LLVM 19.1.7, Mesa 25.0.7 | No |
| Process-only `GALLIUM_DRIVER=d3d12 MESA_LOADER_DRIVER_OVERRIDE=d3d12` | Microsoft D3D12 (Intel Iris Xe Graphics), Mesa 25.0.7 | **Yes** |

The D3D12 driver is genuinely available to an **X11 application running in WSLg**. No system-wide driver override, Mesa configuration, Windows registry, compositor preference, kernel module, bootloader, NVMe/SSD or physical display setting was changed.

**Important limitation:** This does **not** demonstrate accelerated drawing inside the TitanOS hybrid ISO or installed TitanOS, a functioning VirGL 3D guest, stable fullscreen 4K/60 FPS or acceptable input latency. A simple `glxinfo -B` renderer check is not a desktop performance benchmark. Earlier experimental QEMU virgl/GL configurations caused host instability and are explicitly **not** enabled.

## Practical implication

A future GTK-only UI preview may use the per-process WSLg D3D12 environment to iterate quickly without requiring slow QEMU TCG. Such a preview runs TitanOS's real GTK source under the WSL2 development host; it must **not** be presented as a booted or installed TitanOS desktop. A nested X11/Xfce preview was tested in a private state folder, but resource paths and panel plugins were incomplete, so it was discarded rather than misrepresented as finished. Its temporary services were stopped and exploratory WSL packages removed. The 4K cloud guest screenshots remain the evidence for actual ISO runtime rendering.

## Still required for Stage 5 sign-off

1. **Installed-system persistence:** a current six-theme build installed only onto a disposable, new QCOW2; authenticate as a test user and verify saved theme/icons/wallpaper/2× scaling/motion after a genuine logout and reboot. Current three-process real xfconfd tests do not count as a reboot.
2. **Window effects and stability:** test supported XFWM4 shadows, opacity, hover/transition interactions and Reduced Motion under actual guest operation; user-desired macOS-level full-window blur/minimize physics require a compatible and independently approved compositor. Do not silently replace Xfce/Xfwm4 or claim unsupported native effects.
3. **End-to-end performance:** long-running 1080p, 1440p and 4K interaction testing, app switching, CPU/memory and frame-time sampling, with explicit measurement of visual stutter and input lag. The Intel laptop has a physical 1920×1080 screen; 4K cloud guest screenshots are virtual framebuffer evidence, not a native 4K display benchmark.
4. **Hardware GPU (final Stage 5 gate):** only after non-GPU acceptance, demonstrate a stable hardware renderer **within TitanOS itself**, not merely WSLg, without disabling host security or using the external SSD. Test and recovery procedures must be verified before any GPU/driver changes.

Until all critical checks are demonstrably passed, **Stage 5 is not complete**, regardless of a successful ISO build, source QA, WSLg GLX result or screenshot.
