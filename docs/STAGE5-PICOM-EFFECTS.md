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

**Still required before Stage 5 release signoff:** rebuild the ISO with the new Picom package and source files; verify live boot and an installed Xfce session; switch Picom on/off while checking it truly paints blur/minimize transitions, inspect `systemctl --user status titanos-picom.service`, crash Picom and verify Xfwm4 restoration, reboot an authenticated user profile, and measure responsiveness including 4K software/real GPU cases. Passing source tests alone is not a runtime/ISO pass.
