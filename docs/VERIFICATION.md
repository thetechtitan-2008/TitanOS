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
- [x] **BIOS QEMU boot reaches XFCE graphical desktop** — verified visually from a screenshot supplied by user, 2026-11-16
- [x] Live user session appears without a login prompt (top bar shows Debian Live user)
- [ ] UEFI QEMU boot reaches a desktop — not tested
- [ ] Browser, terminal, file manager and internet connection tested — not yet verified
- [ ] Live image installed to a disposable VM disk — installer not included yet
- [ ] Real hardware / USB verified

## QEMU
A disposable BIOS VM was launched with QEMU `-m 1536 -smp 2 -cdrom titanos-amd64.hybrid.iso -boot d -display gtk -accel tcg`, **without any guest hard drive**.

The user-supplied image shows the XFCE desktop with panel, icons and a live session. This establishes first graphical boot but not application or network functionality.

## Appearance issue identified
The first successful boot displays the default XFCE wallpaper, rather than TitanOS art. The XFCE wallpaper autostart setup script contained an incorrect awk regular expression. A corrected version has been added to the *source configuration*, with retries for monitor-specific backdrop keys. **The fix is not present in the already-created ISO until the image is rebuilt and retested.**

## Limitations
- Debian-based customization, not a newly engineered kernel
- First release is live-only; no full installation workflow has yet been integrated
- Do not modify Windows disks. Test exclusively in disposable virtual machines until release criteria pass

## 2026-11-17 — Alpha 0.2 verification and Alpha 0.3 preparation
This entry supersedes earlier incomplete state descriptions where applicable.
- Alpha 0.2 SHA-256 verification returned OK.
- QEMU QMP reports a running guest and KVM present but disabled.
- Direct QEMU framebuffer observation confirms the graphical desktop, custom Titan wallpaper, dark styling and TitanOS Live User identity.
- Terminal in the live session runs Python 3.13.5.
- Host user lacks kvm group membership; /dev/kvm is root:kvm mode 0660.
- Alpha 0.3 Python syntax and both GTK CSS files parse successfully.
- Panel XML is well formed; configured plugin references resolve; launcher desktop files exist in the built package tree.
- Shell syntax, Git whitespace and rebuild regression checks pass.
- Rebuild regression checks cover clean/configure/build order, distinct archives across two runs, and checksum failure aborting before cleaning while retaining the current ISO.
- Alpha 0.3 ISO rebuild, complete UI integration and UEFI boot remain unverified.

## 2026-11-17 — preservation checkpoint after Alpha 0.3 build
Alpha 0.3 build succeeded; its SHA-256 verification returned OK. User membership in kvm and read/write access to /dev/kvm are confirmed. No QEMU process was found. Alpha 0.3 graphical boot and actual KVM initialization remain unverified. See ../PROGRESS.md for the current hash, exact next steps, limitations and resume instructions.
