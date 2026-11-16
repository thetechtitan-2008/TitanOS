# TitanOS release plan

Working name: **TitanOS**. Product name and brand can be changed.

## Goal
A **real, independently bootable** Debian 13 x86_64 live desktop ISO, built reproducibly from source configuration, with a polished XFCE desktop, connectivity, browser, files, terminal, and a tested installation route.

## Phase 1 — First boot
- [x] Identify WSL Debian host tools and project directory.
- [x] Write the initial package and image configuration.
- [ ] Run a successful live-build image build.
- [ ] Boot the resulting ISO in QEMU in BIOS mode.
- [ ] Boot the resulting ISO in UEFI mode.
- [ ] Verify keyboard, mouse, login, file manager, terminal and network.

## Phase 2 — Desktop polish
- [ ] Confirm the custom wallpaper appears on live login.
- [ ] Validate dark theme, icons, panel and fonts.
- [ ] Add a welcome app, release info, branding and keyboard shortcuts.
- [ ] Test usability at 1080p and 1366x768.

## Phase 3 — Installability and hardware
- [ ] Integrate and test a suitable installer (not yet included).
- [ ] Install into a disposable QEMU virtual disk and reboot from it.
- [ ] Test sound, storage, networking, suspend behaviour where supported.
- [ ] Validate bootable USB on a noncritical machine (optional).

## Phase 4 — Release readiness
- [ ] Security updates and package licensing review.
- [ ] Build on a clean Linux environment.
- [ ] Generate checksums, publish release notes, document limitations.
- [ ] Create a reproducible release tag.

Never mark an item complete without relevant test evidence. No destructive Windows modifications.
