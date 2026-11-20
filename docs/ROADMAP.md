# TitanOS release roadmap

## Stage 4 alpha live desktop and applications complete (20 November 2026)

The branded live ISO passed the checksum, boot catalog, package and 95 UI asset checks. Diskless guests displayed the boot fade, branded wallpaper, Welcome and App Hub. App Hub search for files followed by Enter opened Thunar. Mousepad launched from its card and Ctrl+A, Ctrl+C and Ctrl+V reproduced the selected text.

In a 2560 MiB, two-vCPU KVM live guest, Super+A opened dark GNOME Software. Explore populated, search found Mines, the Install button changed to Open, and Open launched Mines. The regular live account also installed hello 2.10-5 via PackageKit. Updates reported Up to Date. Disconnecting the virtual NIC produced No Connection and restoring it returned Updates to Up to Date. No newer package was offered for an upgrade transaction. Both guests were stopped. See docs/evidence/stage4-* for captures and the package transcript.

The 1792 MiB single-vCPU emulated guest stalled during store refresh. Graphics performance on physical hardware, advanced desktop motion and full release qualification remain separate work.


## Stage 3 — Alpha graphics implementation and live-ISO visual acceptance COMPLETE (20 November 2026)

- [x] Cosmos originals: scalable icons and 47 Xfwm4 window decoration assets packaged and displayed in the running OS.
- [x] Full new-ISO Xfce desktop at **native 1920×1080**, XRandR-verified, with original wallpaper, top panel, bottom dock and GTK Welcome window all on-screen.
- [x] GTK Welcome's native 220 ms crossfade and responsive page navigation implemented.
- [x] Real GTK3 previews at **125% text scaling** and **2× source-app HiDPI** (1600×1000 physical-pixel screenshot).
- [x] New-user-only GTK4/libadwaita `prefer-dark` source setting; tested `gsettings set/get` inside an isolated live guest.
- [x] Rebuilt ISO includes the new legacy+modern wallpaper defaults; cryptographic release check and **95 packaged graphics/UI files** PASS; genuine post-rebuild 2560×1440 desktop screenshot shows the **cinematic black-hole wallpaper**, not the prior Xfce fallback. GTK4 Software Center's live dark appearance remains an integration-quality check for Stage 4.
- [x] **2560×1440 full Xfce desktop with correct new image wallpaper** visibly verified from the **current rebuilt ISO** in diskless QEMU/TCG; previous ISO also had guest XRandR confirmation at native 2560×1440. New guest XRandR typing attempt lost keys, so the new-image confirmation is visual framebuffer evidence, not a fresh XRandR readback.
- [ ] Stage 5/6 release qualifications: whole-desktop 2× HiDPI, external monitors, accelerated GPU frame pacing, accessibility and representative hardware reliability (not completed by QEMU/TCG visual smoke).
- [x] **Stage 3 alpha graphics milestone signed off** for the custom graphical interface at 1080p and 1440p, source icon/scaling regression and correctly packaged artwork. **Production/hardware certification stays open in Stages 5–6.**

Latest new-ISO 1440p cinematic desktop proof: `docs/evidence/stage3-postrebuild-1440p-cinematic-wallpaper-20261120.png`. Earlier 1080p proof: `stage3-latest-iso-1080p-full-desktop-20261120.png` and `stage3-latest-iso-1080p-xrandr-20261120.png`; previous ISO 1440p XRandR: `stage3-2560x1440-guest-xrandr-20261120.png`; previous wallpaper defect: `stage3-1440p-live-wallpaper-regression-20261120.png`.
Latest complete technical breakdown: `PROGRESS.md`.


## Historical 20 November 2026 — Stage 3 and 4 progress (superseded by newer Stage 3 evidence above)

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
