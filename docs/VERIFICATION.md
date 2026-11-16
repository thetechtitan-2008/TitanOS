# TitanOS verification log — 2026-11-16

## Host environment
- [x] Remote connection to DESKTOP-AJV725L established
- [x] Debian 13 (trixie), x86_64 running in WSL2
- [x] Build tools (live-build, debootstrap, xorriso, mksquashfs and QEMU) detected
- [x] Project repository saved in Debian on D:

## Alpha ISO
- [x] Live-build reports "Build completed successfully"
- [x] Produced `titanos-amd64.hybrid.iso` (approximately 1.6 GB)
- [x] `sha256sum -c titanos-amd64.hybrid.iso.sha256` returned **OK**
- [x] `file` identifies the image as a bootable ISO 9660 hybrid image
- [x] `xorriso -report_el_torito plain` reports BIOS ISOLINUX and UEFI GRUB entries
- [ ] BIOS boot successfully reaches a desktop in QEMU — **not yet confirmed**
- [ ] UEFI boot successfully reaches a desktop in QEMU — **not yet confirmed**
- [ ] Login and desktop appear
- [ ] Browser, terminal, file manager and connectivity verified
- [ ] Live image install to a disposable VM disk verified
- [ ] Real hardware / USB verified

## QEMU
A disposable BIOS VM was launched with QEMU `-m 1536 -smp 2 -cdrom titanos-amd64.hybrid.iso -boot d -display gtk -accel tcg`, **without any guest hard drive**. The process starting is not evidence the guest finished booting; visual confirmation is still required.

## Limitations
- The first release is Debian-based, not a newly engineered kernel.
- The initial release is a live-only image; an installer has not been integrated.
- Keep Windows partitions untouched. Test inside QEMU before considering USB.
