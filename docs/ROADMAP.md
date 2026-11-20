# TitanOS release roadmap

## Stage 3 current verified status — 20 November 2026

- [x] Cosmos originals: scalable icons and 47 Xfwm4 window decoration assets packaged and displayed in the running OS.
- [x] Full new-ISO Xfce desktop at **native 1920×1080**, XRandR-verified, with original wallpaper, top panel, bottom dock and GTK Welcome window all on-screen.
- [x] GTK Welcome's native 220 ms crossfade and responsive page navigation implemented.
- [x] Real GTK3 previews at **125% text scaling** and **2× source-app HiDPI** (1600×1000 physical-pixel screenshot).
- [x] New-user-only GTK4/libadwaita `prefer-dark` source setting; tested `gsettings set/get` inside an isolated live guest.
- [ ] Rebuild the ISO again with the **new legacy+modern wallpaper default configuration**, verify its cinematic artwork at 1440p on the NEXT new ISO, and check the real GTK4 dark-mode appearance.
- [x] **2560×1440 native Xfce desktop in a diskless QEMU/TCG guest**, and guest XRandR confirmed Virtual-1 at 2560×1440 / virtual 75 Hz. The screenshot revealed a legacy Xfce wallpaper fallback that is addressed in source but NOT YET SHIPPED.
- [ ] Check actual 2× HiDPI full desktop, external monitors, hardware accelerated compositor frame pacing and motion/accessibility on representative real devices.
- [ ] Mark Stage 3 release-complete only after those remaining acceptance checks, not from a source preview or a frame alone.

Actual 1080p evidence: `docs/evidence/stage3-latest-iso-1080p-full-desktop-20261120.png`, `stage3-latest-iso-1080p-xrandr-20261120.png`. Actual 1440p XRandR: `docs/evidence/stage3-2560x1440-guest-xrandr-20261120.png`; 1440p visual regression evidence: `stage3-1440p-live-wallpaper-regression-20261120.png`.
Latest complete technical breakdown: `PROGRESS.md`.


## 20 November 2026 — Stage 3 and 4 progress (source versus release gates)

- [x] Original Cosmos window decorations: 47 PNG assets; new-user xfwm4 defaults and GTK polish.
- [x] Responsive Welcome and native GTK 220ms crossfade transitions.
- [x] Original sharp 16px/24px icon family, dock assets and cinematic desktop.
- [x] New Applications hub with 10 executable-backed launch cards and keyboard shortcuts.
- [x] GNOME Software 48.3 executable confirmed inside an isolated live guest.
- [x] Source-level window theme, App Hub, GTK styles, desktop startup, installer guard and QEMU-device regression tests pass.
- [ ] Rebuild ISO to ship **these newest** Stage 3/4 source changes and verify all packaged assets.
- [ ] Visually validate the new Xfwm4 window chrome, animations and App Hub inside the **new** ISO at 1080p and 1366x768.
- [ ] Verify GNOME Software GUI, catalog, PackageKit/polkit installation and update workflows.
- [ ] GPU acceleration, frame pacing, 1440p/HiDPI, physical-hardware reliability and accessibility signoff.
- [ ] Only mark Stages 3/4 *release-complete* when the above checks have evidence.

See `docs/STAGE3-STAGE4-CHECKPOINT.md`.


## Foundation
- [x] Debian 13 x86_64 live-build project and Git history.
- [x] Successful Alpha 0.1 and Alpha 0.2 ISO builds.
- [x] ISO checksum verification.
- [x] BIOS QEMU graphical boot, live user and terminal verified.
- [x] Alpha 0.2 Titan wallpaper and dark styling verified.
- [ ] UEFI graphical boot.
- [ ] Browser internet, DNS, audio and representative application workflows.
- [ ] Usable KVM acceleration on the development host.

## Alpha 0.3 desktop
- [x] Implemented top bar, searchable menu, dock and terminal palette in source.
- [x] Implemented native welcome/settings hub, guide and shortcuts.
- [x] Apply initial defaults once, preserving later preferences.
- [x] Rebuild order/archive regression checks and source syntax checks.
- [x] Rebuild Alpha 0.3 ISO and verify its checksum.
- [ ] Verify first-login integration, settings launchers and shortcuts.
- [ ] Validate 1366x768 and 1920x1080 layouts.

## Installation and release
- [ ] Integrate a suitable installer and review its disk-selection behavior.
- [ ] Install exclusively to a disposable virtual disk, then reboot from it.
- [ ] Test real hardware: Wi-Fi, audio, graphics, storage, suspend/resume.
- [ ] Review update behavior, security defaults, licensing and accessibility.
- [ ] Repeat the build from a clean supported Linux environment.
- [ ] Publish release notes, checksums and exact tested limitations.

An implementation checkbox describes source work. Runtime gates remain open until observed.
