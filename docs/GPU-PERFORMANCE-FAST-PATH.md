# TitanOS GPU and responsive desktop fast path — 23 Nov 2026

This modifies the EXISTING Debian 13/Xfce TitanOS. It does not change Windows, host Intel drivers, security controls, firmware, installed drives or external SSD.

## Implemented in source
- **Native Iris Xe driver readiness (23 Nov revision):** Debian 13 ISO package list now explicitly includes `firmware-intel-graphics` from the existing `non-free-firmware` archive, `libgl1-mesa-dri`, `mesa-vulkan-drivers`, and `intel-media-va-driver` in addition to `mesa-utils`. The ISO manifest gate rejects a build missing any of them. These are official Debian packages; adding them to the future ISO does not load or verify Intel acceleration in WSL/QEMU and does not install anything on Windows.
- **1080p-first qualification:** the physical native Intel test now accepts a real accelerated 1920×1080/59+ Hz display as a *candidate for physical review*, subject to native-device, frame-clock and pacing checks. Optional `--require-4k` remains for anyone who actually has a 4K screen; 4K is no longer a Stage 5 blocker. WSLg and virtual GPUs still fail native certification.
- **Intel GLX reduced-motion mode:** the new opt-in Picom `picom-intel-fast.conf` keeps hardware GLX, vsync, XDamage and light shadows, but turns off expensive blur/translucency when **Reduce motion** is chosen. Smooth motion still retains the original premium GLX effects; Xfwm4 remains the default with rollback.
- Native Intel Picom: opt-in compositor selects GLX only when TitanOS runs natively (not WSL/QEMU) on X11 with a real Intel vendor 0x8086 DRM render node and glxinfo -B explicitly reports Accelerated: yes and an Intel OpenGL renderer. Otherwise it keeps Xrender. Picom crash/failed startup falls back to the existing Xfwm4 rollback.
- Picom visual effects preserved: motion animation, blur, shadows, vsync, fullscreen unredirect. XDamage tracking was enabled to avoid needless whole-window repaints where possible.
- **Latency-first software fallback (new):** the auto-selected `picom-software-fast.conf` and `picom-software-motion.conf` keep Xrender but avoid expensive background blur and per-pixel transparency on llvmpipe/virtual GPUs. Both keep small shadows, damage tracking, fullscreen unredirect, and short optional motion; the fast/reduced-motion preset has no animations. Native Intel GLX still uses the complete original premium appearance, blur and animations. This is a reversible per-session selection and does not change Windows drivers or host virtualization settings. Genuine Picom 12.5/X11 service startup must pass CI, followed by an exact-source ISO rebuild and guest test; **do not claim a measured FPS speedup before a repeatable benchmark**.
- Guest zram: Debian 13 systemd-zram-generator configured with bounded min(ram / 2, 2048) MiB compressed swap, lz4, and swap-priority 100. The kernel allocates physical compressed pages on demand. This targets low-memory OOM and swapping; it does not magically add physical RAM.
- Laptop preview: a conservative three vCPU guest on the i5-1135G7 (two vCPU allowed as fallback), 2048 MiB RAM with 768 MiB enforced WSL headroom, VirtIO network rather than E1000 (E1000 remains opt-in), KVM CPU acceleration and proven standard non-GL VGA. No PCI GPU passthrough or VirGL is attempted.

## Validation requirements
- Local source and CI tests must pass for Intel GLX detection, virtual/WSL/llvmpipe rejection, Picom rollback, retained effects, zram config, VM safety, all six themes and existing applications.
- Source-matched ISO must be built on the isolated GitHub runner, checksum verified and booted in the disposable live VM.
- In-guest checks should demonstrate a zram swap node via swapon --show and a functioning network connection; report any unavailable feature without guessing.
- Native Intel GPU acceleration can ONLY be certified on a real TitanOS X11 boot with direct Intel GPU access. WSLg D3D12 acceleration is host-only. QEMU standard VGA and llvmpipe remain CPU-rendered.
- 4K physical output is out of scope per the user's latest request.

## Honest bounds and rollback
The pre-change verified ISO was retested at 1080p with 3 KVM vCPUs, VirtIO NIC and 2 GiB RAM, reaching a full original-branded desktop. It remained software-rendered and its Welcome frame populated later than initial wallpaper paint. Boot compatibility is proven; acceleration, FPS and latency gains are NOT proven by one screenshot. The previous checksum-verified ISO is preserved and is not overwritten by builds or patch recovery.

If GLX Picom fails on native Intel, the existing systemd supervised service has Restart=no and restores Xfwm4. Selecting two vCPUs or e1000 is a reversible QEMU-only compatibility choice. Never install to the laptop's Windows drive or external SSD during this work.
