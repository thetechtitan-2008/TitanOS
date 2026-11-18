# TitanOS Cosmos boot identity — source-only Alpha 0.4 work

The last tested ISO (November 18, 2026) still displays Debian's default yellow bootloader background even though its Xfce desktop is branded TitanOS. The source changes below address this *visual inconsistency only*. They do not replace Debian's Linux kernel, GRUB, syslinux or their licensing notices.

## New boot artwork and menus

- `config/bootloaders/splash.svg` contains an original, static **800×600** black-hole/starfield backdrop with cyan/violet accretion disk, wordmark and tagline. Debian live-build's `binary_bootloader_splash` reads this path and rasterizes it into suitable BIOS and EFI boot-menu images.
- `config/bootloaders/syslinux_common/menu.cfg` and `live.cfg.in` set **TitanOS Cosmos** menu headings and live boot entries in BIOS, retaining the kernel, initrd, failsafe and placeholder references required by live-build.
- `config/bootloaders/grub-pc/live-theme/theme.txt` and `theme.cfg` style the EFI/GRUB menu around the same splash. EFI's dynamically generated kernel entry labels still come from Debian live-build.
- `config/includes.chroot/etc/titanos-release` identifies the **next source build** as `0.4 Alpha (development)`. This does not change the current ISO's 0.3 Alpha marker.
- `tests/validate-assets.py` checks the SVG/XML, BIOS template placeholders, and EFI theme files as part of GitHub CI.

## Why source files are under config/bootloaders

Debian live-build overlays `config/bootloaders/syslinux_common` and `config/bootloaders/grub-pc` on its supplied templates in the binary stage. Its bootloader-splash stage reads `config/bootloaders/splash.svg` as an override. Using these built-in entry points avoids changing installed system files or directly rewriting the ISO and preserves reproducibility.

## Required acceptance tests after locally approved rebuild

- [ ] Rebuild produces a checksum-verified new ISO; previously booting ISO is archived and preserved.
- [ ] BIOS menu shows the custom splash and TitanOS entry labels; normal/live-failsafe menu entries actually boot.
- [ ] UEFI GRUB menu shows the custom image/theme, not the previous Debian yellow background; normal live entry boots.
- [ ] Screen stays legible at common virtual resolutions, with boot labels and selectable entries not obscured.
- [ ] Test new 0.4 development release marker inside the running guest.
- [ ] No EFI fallback file, kernel/initrd path or accessibility warning was accidentally removed.

No static source validation is equivalent to an actual BIOS/EFI boot test. If the next ISO's boot menu is blank or unreadable, revert the theme and re-test.
