# TitanOS — Stage 3 / Stage 4 development checkpoint

Recorded: 20 November 2026, India time.

## What was implemented tonight

### Stage 3 — original desktop graphics and interaction
- Generated **47 original** Xfwm4 PNG decorations (active/inactive titlebars, resize borders, close/minimize/maximize and secondary button states) at `config/includes.chroot/usr/share/themes/Titan-Cosmos/xfwm4` using the dependency-free `tools/generate-window-theme.py`.
- Added `xfwm4.xml` as the new-user Xfce default and updated the first-run desktop script to choose **Titan-Cosmos** with xfwm4 compositor/shadows. This does not silently reset existing users' preferences.
- Refined GTK3 window chrome, headers, text entries, selection, scrollbar and menus. Native GTK3 parser accepts every selector and declaration.
- Made Welcome size adapt to display geometry and added a **native 220 ms Gtk.Stack crossfade** between pages. No CPU-heavy third-party compositor or fake blur was silently installed. Honors GTK's animation setting.
- Preserved earlier sharp 16/24px glyphs, 44px+ dock SVGs, new-user panel/dock and existing cinematic wallpapers.
- Reviewed the source-only preview `docs/evidence/stage3-cosmos-original-window-theme-source-20261120.png`. This is **not** a running Xfwm4 screenshot.

### Stage 4 — integrated usable apps
- Added a **real Applications page** to TitanOS Welcome with ten existing installed tools: GNOME Software, Thunar, Firefox ESR, Mousepad, Xfce Terminal, Application Finder, Task Manager, Screenshot, File Roller and System Settings. Launchers invoke actual executables through `subprocess.Popen`, and disable themselves if unavailable.
- Verified all ten launch executables exist in the build-root filesystem; package manifests include GNOME Software, PackageKit and AppStream.
- Added new-user shortcuts: `Super+A` for Software Center and `Super+Shift+S` for screenshot, preserving `Super+E`, `Super+Enter`, `Super+Space`.
- In the already-built **previous ISO** booted as an isolated **diskless KVM guest**, `gnome-software --version` returned **gnome-software 48.3**, confirming executable and basic runtime dependencies. A GUI start was requested in guest tty2; a visible, fully functioning app-store window, catalog browsing, package installation and update permissions **were not independently verified**.
- Reviewed an actual native GTK3 source preview: `docs/evidence/stage4-gtk-apphub-source-1280x800-20261120.png` (not a screenshot of a rebuilt VM).
- No content was installed on the Windows host; no physical/USB or installed TitanOS QCOW2 disk was attached. The KVM test has been stopped through QMP and the QEMU process check returned no running guest.

## Current QA and release gates

**PASS:** complete `bash tools/run-local-source-qa.sh` test suite; custom theme complete/47 PNG integrity; all ten App Hub launchers; responsive Welcome preview; GTK stylesheet parser; 120 existing SVG rasterizations; 16 small-icon resolver checks; bootloader/installer source safeguards. GitHub Actions also runs the new window and app-source tests.

**Previously verified:** full Xfce desktop displayed in the earlier rebuilt ISO at **1920×1080** in a diskless QEMU test; SHA-256 and 44 prior graphics files matched that ISO. These facts **do not mean the new theme and App Hub are inside that old ISO**.

**STILL OPEN (do not mark Stages 3–4 release-complete):** New **ISO rebuild** with the just-added sources, checks of all Xfwm assets embedded in that ISO, actually seeing Titan-Cosmos window chrome and App Hub in a fresh guest, GNOME Software interactive catalog/install/update with PackageKit/polkit/network, hardware accelerated animation/performance, 1440p/HiDPI, accessibility, physical hardware and installation regression. Source-level features are implemented, but release acceptance is not complete.

## Exactly how to finish the remaining package and runtime checks

1. At a convenient time, in the **Debian developer WSL** (not inside the TitanOS guest), run `cd ~/my-os && sudo bash scripts/rebuild.sh`. The existing script archives the current ISO/checksum first. Remote Desktop Commander does not allow elevated command execution; do not bypass that restriction.
2. Run `bash scripts/release-check.sh`. This now compares about 92 critical source graphics, window-theme and UI files with the rebuilt SquashFS, in addition to BIOS/UEFI boot checks and required package manifest.
3. Launch **one** isolated diskless VM via `scripts/test-qemu.sh`; verify Window title buttons (focus, hover, min/max/close), animated Welcome navigation, 1080p scaling, Software Center GUI and updating with user permissions. Use KVM only when it is stable; do not attach the user's installed QCOW2 for this initial test.
4. Test GNOME Software listing, one reversible/noncritical app installation, updates, offline behavior, network and package permissions. Without this, Stage 4 is not functionally signed off.
5. Only then complete Stage 3 and Stage 4 runtime signoffs. Keep `PROGRESS.md` updated and preserve the existing installed disk.

## Safety
This is an independent Debian/Xfce-based experimental alpha, not macOS, not a from-scratch kernel and not yet production-ready. No claim of a proprietary Apple-like animation engine, GPU-accelerated blur or perfect hardware compatibility is made.

## Verified after the newest ISO rebuild (20 November 2026)

- **Package/release acceptance**: `bash scripts/release-check.sh` passed, SHA-256 matches, both BIOS/UEFI entries present, required app manifest entries and all 93 critical graphics/UI files embedded in the new ISO exactly match source.
- **New build GUI runtime**: an isolated diskless BIOS/TCG guest ran the genuine 1280×800 Xfce desktop with custom Titan-Cosmos Xfwm4 titlebar/decorations, top panel, dock, black-hole wallpaper, native GTK Welcome window and new Applications hub. `xrandr` inside the guest reported 1280×800 at 74.99Hz on Virtual-1; Xorg, xfwm4, xfce4-panel, Thunar and xfdesktop processes were running. New App Hub selection was performed via actual guest keyboard input. This is stronger runtime evidence than a static preview.
- **Real GNOME Software launch**: version 48.3 was confirmed in an earlier guest. In the new ISO, running `DISPLAY=:0 gnome-software` in the isolated live guest produced an actual GNOME Software GUI showing `Refreshing Data` on screen, screenshot saved in `docs/evidence/stage4-software-center-guest-launch-20261120.png`.
- **Remaining Stage 4 blocker**: the store did not progress to a browsable catalogue during the single-vCPU software-emulation test. A reversible package installation, authentication, update and offline/error UX remain *unverified*. Do not label the full Software Center transaction workflow passed.
- **Remaining Stage 3 quality work**: new theme visually runs at 1280×800; 1920×1080 native desktop had been verified on the earlier ISO. New-build full 1080p/1440p, real GPU frame pacing, HiDPI and high-end animations need independent performance checks. GNOME Software appears light rather than matching TitanOS's dark palette.
- The disposable VM was quit via QMP and a subsequent `ps -C qemu-system-x86_64` showed no guest processes. No QCOW2/disk install or Windows settings were modified. Feature implementation and ISO packaging are complete, but both stages' *release-quality signoff* is still pending as specified here.
