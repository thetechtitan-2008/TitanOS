# TitanOS Stage 5: Optional Picom window effects

**Default: OFF.** The original Xfwm4 compositor and all six TitanOS themes remain the normal, supported desktop. Picom is a user-selected experimental enhancement, not a replacement for Xfce or an OS installation.

## Controls

Open **TitanOS Appearance** in an installed X11/Xfce session and choose **Enable optional Picom blur and window animations**. Use **Restore standard Xfwm4 effects** to revert. The on/off choice is saved per user under `~/.local/state/titanos/picom-enabled`; it does not affect Windows, drives, bootloader, other user accounts, or the original theme.

Picom runs as a **systemd user service**, not as two simultaneous compositors. A supervised startup backs up the current `xfwm4 /general/use_compositing` value, disables Xfwm4 compositing, waits for X11 compositor release, then launches Picom. If Picom cannot start, is stopped, or exits unexpectedly, `ExecStopPost` restores the saved Xfwm4 value. On an unexpected crash, it also clears the opt-in marker to avoid repeating the same crash at the next login; deliberate disable/restart operations preserve the original behavior. Turning the option off also restores the original value, including when it was originally `false`.

The existing **Smooth motion** and **Reduce motion** controls affect Picom: smooth motion selects open/close and minimize/show presets; reduced motion selects the base blur/shadow configuration without Picom's scripted animations. The Xfwm4 **Balanced shadows / Minimal effects** presets remain available for the fallback desktop.

## Visual behavior and compatibility

- The bundled Picom 12.5 configuration uses conservative XRender, small 3x3 kernel blur, subtle translucency on normal/dialog windows, lightweight shadows, and fullscreen bypass. It does not promise global macOS-style backdrop blur on fully opaque app surfaces.
- Minimize/show animation is requested with Picom's `hide` and `show` triggers. Effects and timing are best effort and vary with window type and renderer.
- The effect mode requires X11 and a working user systemd session. It may be noticeably slower in QEMU software rendering / Mesa llvmpipe, especially at 4K. Leave it off or turn it off immediately if responsiveness degrades. No attempt is made to force experimental GPU drivers, GLX, display modes, or host-side acceleration.
- Restoring Xfwm4 does not change window-manager themes, installed apps, keyboard shortcuts, wallpaper, display resolution, or HiDPI settings. The default upstream Picom autostart is masked so it cannot contend for the X compositor slot.

## Verification and release gate

Run `python3 tests/test-picom-effects.py` plus `bash tools/run-local-source-qa.sh`. These verify opt-in defaults, save/restore of original `true` and `false`, failure rollback, reduced-motion config presence, startup wiring, all six themes, and other source features.

**Verified in actual isolated runtime on 22 November 2026:** ISO `45001957193` passed source-to-ISO file parity, manifest and checksum. Authenticated installed-user two-boot runs `44995557442` and `44999871802` passed Picom opt-in, reboot persistence, user-service ownership, Xfwm4 preference restoration and deliberate Picom SIGKILL crash recovery. Disposable X11 real-pixel tests `44997449845` confirmed shadows and translucency. In `45003741281`, the actual Picom 12.5 motion preset rendered **three intermediate hide animation frames** (frame indices 3–5), visibly sliding a real X11 window downward between fully visible and absent. The X11 compositor owner test `44993491518` passed both presets. All checks were isolated from Windows, real hardware GPU and disks.

**Still required for hardware-performance signoff:** native TitanOS in-guest GPU acceleration, physical real-display/input-latency measurements, and sustained 4K motion frame pacing (ideally 60 FPS) under the user's actual GPU. The WSL user lacks access to `/dev/dri/renderD128` and its host does not provide a usable EGL library; QEMU non-GL framebuffer tests cannot honestly certify GPU-accelerated 4K effects. Optional Picom remains OFF by default for safety and CPU efficiency. Passing low-resolution X11 animation does not prove global blur, native 4K/60 FPS or every window manager's minimize semantics.
