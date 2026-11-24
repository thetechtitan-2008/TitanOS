# TitanOS Stage 5 — 23 Nov 2026 native Intel 1080p graphics hardening

Scope: existing TitanOS project only. No modification to Windows, WSL system packages, firmware flash, bootloader, Windows storage, external SSD, or existing installed TitanOS instance.

- Explicit Debian 13 graphics stack (`firmware-intel-graphics`, `libgl1-mesa-dri`, `mesa-vulkan-drivers`, `intel-media-va-driver`) was added to the *future ISO* package list. Existing Debian live-build already enables `non-free-firmware`. Release manifest checking now rejects missing packages.
- Reduced-motion native Intel optional Picom mode now uses the new `picom-intel-fast.conf` with accelerated GLX, vsync, XDamage and minimal shadows, but without expensive 3x3 blur or translucent application windows. Full animated/blurred GLX mode remains available when smooth motion is selected. Software XRender modes and rollback to native Xfwm4 are preserved.
- The physical graphics qualification menu now targets native 1080p/59+ Hz and frame-clock pacing; `--require-4k` is an optional test only. WSLg D3D12 and QEMU software GPUs do not qualify.
- Unit tests for Intel backend and native 1080p eligibility plus exact ISO source asset parity have passed locally. Full source suite, new ISO build and native hardware tests must be recorded separately once observed.
- **Important:** Package inclusion does not itself activate GPU acceleration inside a non-GL QEMU/WSL preview. It prepares a rebuilt TitanOS for direct Intel GPU access; do not report an FPS improvement without genuine before/after measurements. Keep the earlier working ISO unchanged until the rebuilt artifact passes verification.
