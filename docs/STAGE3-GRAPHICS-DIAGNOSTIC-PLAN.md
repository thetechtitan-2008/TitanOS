# Stage 3 graphics QA — safe next run

This branch adds GTK panel/dock polish and diagnostic capabilities, **not a verified
high-resolution Xfce desktop**. It is based on GitHub commit `cc32ff0`.
The user's laptop may have newer, local-only commits (including the genuine
software-center source integration). **Do not force-reset or overwrite them.**
Merge this branch into the laptop's working branch only after reviewing `git status`
and `git log`.

## What we know (19 November 2026)

- Native GTK3 Welcome source renders cleanly at normal size and 2x scale.
- Custom scalable icons are present, and the 1080p QEMU **boot artwork** rendered.
- The subsequent long-lived BIOS/TCG QMP screenshot was **solid black at
  1920x1080**. This is an unverified desktop, not evidence that 1080p Xfce works.
- Prior BIOS/UEFI live desktops and an installed Xfce session did boot in earlier
  tests, mostly at lower resolution. The failing high-res attempt does not prove
  hardware GPU or software rendering is broken.
- WSL nested virtualization and resource pressure have previously caused timeouts.
  Do not launch overlapping guests or assume KVM fixes this.

## Next device-side checks, in order

1. Confirm desktop connection and machine idle state. Inspect `git status --short`
   and the latest `PROGRESS.md` before syncing **any** changes. Preserve all
   user-local modifications and the `titanos-install-test.qcow2` installation.
2. Verify local toolchain: `command -v python3`, `free -h`, `df -h .`,
   `command -v qemu-system-x86_64`. Do not silently repair the distro with a
   privileged or destructive command.
3. Run the source regression suite and native GTK checks once Python is available.
   GitHub Actions' source job exercises the GTK3 parser and icon rasterizations.
   A passing CI job does **not** certify the VM desktop.
4. Stop and inspect any existing test VM before another launch. For a fresh,
   **diskless** trial, use the documented launcher with explicit conservative
   settings:

   ```bash
   cd ~/my-os
   TITANOS_VM_INSTALL_TEST=0 TITANOS_VM_FIRMWARE=bios \
   TITANOS_VM_ACCEL=tcg TITANOS_VM_VIDEO=std \
   TITANOS_VM_VIDEO_RES=1920x1080 TITANOS_VM_RAM_MB=2048 \
   TITANOS_VM_CPUS=1 TITANOS_VM_SERIAL_LOG=1 \
   bash scripts/test-qemu.sh
   ```

   The launcher attaches the ISO, **not** the 24 GiB installed image or any
   physical/USB drive. Serial capture is opt-in and stays in
   `.vm-state/live-serial.log`. Output may be empty unless the guest explicitly
   enables `ttyS0` (for example via a **temporary**, boot-menu-only
   `console=ttyS0,115200n8` parameter). Do not edit permanent grub config just
   to collect diagnostics. An empty serial log says nothing about boot success.
5. Collect `perl scripts/vm-monitor.pl status` and
   `perl scripts/vm-monitor.pl screenshot`. If a full desktop appears, run
   `/usr/local/share/titanos/diagnose-system.sh` **inside the guest** and check
   active XRandR mode, virtual GPU driver, xfwm4, xfdesktop, xfce4-panel,
   compositor state and font DPI. Do not count a boot splash or black screen as a
   successful desktop.
6. If the screen stays black, use guest console/log evidence to distinguish a
   desktop-session startup issue from video mode, display manager or compositor
   failure. Revert to the known-good 1280x800 **test configuration** for comparison,
   without changing the installed disk or host monitor settings.
7. If the new styles compile and show correctly, rebuild a new ISO through the
   existing documented build workflow and explicitly compare the packaged CSS with
   the source. Preserve previous ISO and checksum. Fresh installation and real
   1080p/1440p desktop acceptance remain separate release gates.

## Visual acceptance

At **guest-native** 1920x1080, inspect readable text, crisp 20px panel/status
symbols, 44px dock icons, launcher focus/hover/active states, original icon
palette, and startup responsiveness. Repeat at 2560x1440 and actual HiDPI only
when available. GTK opacity is not the same as background blur; do not promise
a GPU-composited glass effect in TCG. Respect existing users' saved configuration:
the GTK changes here are only new-user default files.

## Safety and status

No host drives, external SSD, installed QCOW2, UEFI variables, network security
settings, or user passwords should be changed in this QA workflow. Serial
capture can reveal guest boot messages, so review before publicly sharing.
This branch is source-only. No ISO rebuild, VM boot, real 1080p Xfce desktop
validation or physical hardware test is claimed.

## Outcome update: 19 November 2026

This plan's earlier black-screen finding was **not a permanent boot failure**. The isolated live BIOS/TCG guest eventually showed its entire graphical Xfce desktop, including Welcome and dock, at 1920×1080. A guest-tty2 `DISPLAY=:0 xrandr` independently confirmed current 1920×1080 mode on Virtual-1 (virtual 75Hz). Real QMP screenshots are saved in `docs/evidence/stage3-qemu-1080p-desktop-welcome-20261119.png` and `stage3-qemu-1080p-xrandr-20261119.png`. The old ISO used here does not include newer source-only GTK/icon/software changes. The fresh-build and physical-GPU release gates remain open.
