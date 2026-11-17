# TitanOS release roadmap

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
