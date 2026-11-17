# TitanOS / OAS — authoritative progress checkpoint

Updated: 17 November 2026 (India time).
Project directory: /home/thetechtitan/my-os
Device: DESKTOP-AJV725L; Debian 13 in WSL2, stored on the user's D: drive.
User-facing project has been called OAS; its current distribution name is TitanOS.

## Resume rule
Read this file before taking action. Preserve the existing source, images, logs and archives.
Do not repeat environment setup, initial desktop development, KVM group setup or the successful Alpha 0.3 build.
The next milestone is testing the existing Alpha 0.3 ISO.
No new features were started during this preservation checkpoint.

## Saved source and Git
- Source implementation commit: f8e508c (Polish TitanOS desktop and repair repeatable rebuild workflow).
- This checkpoint is committed after that implementation. Use git log -1 --oneline for its exact commit.
- Git repository is configured locally on branch main.
- No Git remote is configured. Local commits are NOT a cloud/off-device backup.
- All completed source files remain in this project.
- The generated config/bootstrap change sets LB_PARENT_DEBIAN_INSTALLER_DISTRIBUTION to trixie, matching the configured Debian base; it is included in this checkpoint.
- Generated ISOs, build logs, caches and VM state remain on disk outside Git.
- releases/ is ignored by Git because it contains generated, sometimes root-owned ISO archives.

## Current ISO — preserve it
Version: Alpha 0.3, built successfully by the user on 17 November.
File: /home/thetechtitan/my-os/titanos-amd64.hybrid.iso
Size: approximately 1.6 GB.
Checksum file: titanos-amd64.hybrid.iso.sha256
SHA-256:
139662556c4399f8afcf9c38dcf0b99bf57322dc3a90589a59400e3bbf1f11e9

The agent independently ran sha256sum -c and received OK during this checkpoint.
Build log: .buildlogs/build-20261117T031508Z.log.
The screenshot reports Build completed successfully at 03:27:28 UTC (08:57:28 IST).

Fallbacks:
- releases/alpha-0.1/ contains the original working image.
- releases/build-20261117T031423Z-UNeQrj/ was created by the successful rebuild to archive the previous image.
  It is root-owned with mode 0700, so ordinary users cannot list its contents.
  Its contents were not re-read during this checkpoint; do not delete or alter it.
- Previous Alpha 0.2 SHA-256:
  1dc7b01b5db7de1f6945a08718a04df19c2f8a223fa2859fc739a714d234a80e

## Completed implementation
- Debian 13 amd64 live-build configuration; BIOS and UEFI boot components.
- Xfce desktop, LightDM, Firefox ESR, Thunar, terminal, networking and audio packages.
- Titan wallpaper, icon and live-user/hostname branding.
- Alpha 0.3 compact top panel with searchable Titan menu and system controls.
- Centered auto-hiding application dock.
- Arc-Dark / Papirus-Dark styling and matching terminal palette.
- Native GTK welcome hub: application launchers, real settings tools and system information.
- Local desktop guide.
- Super+E, Super+Enter and Super+Space shortcuts.
- First-login defaults with a marker to preserve later user choices.
- Rebuild fix: archive/checksum, clean, configure, then build.
- Unique dated ISO archives instead of repeatedly reusing alpha-0.1.
- QEMU launcher: explicit acceleration reporting, optional UEFI, isolated monitoring state and VM lock.
- Perl QMP status/screenshot helper.
- Rebuild regression test under tests/rebuild-flow.sh.

## What is actually verified
Previous Alpha 0.2:
- BIOS QEMU boot reaches the graphical Xfce desktop.
- Titan wallpaper, dark appearance and TitanOS Live User branding observed directly.
- Guest terminal runs Python 3.13.5.

Alpha 0.3:
- Source Python syntax, both GTK CSS files, panel XML and plugin references checked.
- Dock desktop launchers exist in the package tree.
- Shell syntax and Git whitespace checks pass.
- Rebuild regression test passes: correct stage order, unique archives, checksum failure before cleaning with original ISO retained.
- Actual ISO build completed successfully.
- New ISO checksum independently verified.

NOT yet verified:
- Alpha 0.3 desktop boot, first-login panel/dock, welcome app runtime and shortcuts.
- Working KVM virtualization (device access alone is insufficient).
- UEFI desktop boot.
- Browser internet/DNS, downloads, audio and representative application workflows.
- 1366x768 / 1920x1080 layout checks.
- Hardware Wi-Fi, graphics, suspend/resume, installer or installed-system boot.
- Clean-environment rebuild, update/security and licensing review.

## Host and running-process state at checkpoint
- User thetechtitan is now a member of group kvm (gid 992).
- /dev/kvm is root:kvm, mode 0660.
- Both read and write access to /dev/kvm succeed for the current remote Debian user.
- Therefore do NOT repeat sudo usermod -aG kvm.
- No qemu-system-x86_64 process was found by the final process check.
- No build was started by the agent during this checkpoint.
- No deliberate background continuation or scheduled resume is configured.

## Errors and limitations
1. Old rebuild error: required config stage missing after lb clean.
   Fixed by running scripts/configure.sh between cleaning and building; regression tested, and the user's new build succeeded.
2. Slow earlier VM: TCG software emulation with 1536 MB guest RAM and 2 vCPUs.
   KVM group access is now fixed; actual KVM execution still needs testing.
3. Root-owned .buildlogs prevented QMP socket creation.
   Fixed by keeping monitoring state in user-owned .vm-state/.
4. WSL commands intermittently timed out during the earlier session.
   Subsequent commands recovered. Do not launch overlapping VMs or repeat a still-running side-effecting command.
5. Earlier welcome-app preview through simulated keystrokes was unreliable.
   Do not count it as successful UI validation. Temporary preview helpers are in ignored .vm-state/ and are not required to boot the new ISO.
6. Git warned while traversing the root-only release archive.
   The checkpoint ignores releases/; the archive remains untouched.
7. Remote Desktop Commander blocks sudo and other privileged commands.
   Do not bypass the blocklist, change security settings or request the user's password.
8. This is an independent Debian-based LIVE ALPHA. No installer is included and it is not a finished daily-use release.

## Exact next steps — user
The ISO is already built. Do NOT rebuild again just to test it.
Open the VS Code Debian terminal, NOT a terminal inside QEMU.
Run these commands one at a time:

    cd ~/my-os
    TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh

The launcher should print Acceleration: kvm and open TitanOS Live Test.
If it returns immediately or errors, run echo $? immediately and preserve the entire output.
Do not respond to a KVM error by running the GUI as root or making /dev/kvm world-writable.

If KVM cannot initialize, send its exact error for diagnosis.
TCG remains a slower fallback, after confirming no other test VM is running:

    TITANOS_VM_ACCEL=tcg bash scripts/test-qemu.sh

After a successful desktop boot, capture the screen and test:
- Titan menu search and each dock launcher.
- Welcome app pages and their real application/settings buttons.
- Files, terminal, Firefox and https://www.debian.org.
- Wallpaper changes staying unchanged after the startup script runs again.
- Keyboard shortcuts, sound and display resizing.
Record observations; do not mark unchecked items complete.

## Exact next steps — continuing agent
1. Read PROGRESS.md, then git status --short and git log -3 --oneline.
2. Check device connectivity and whether a VM is already running.
3. Test the existing checksum-verified Alpha 0.3 ISO in KVM BIOS mode.
4. Inspect the actual framebuffer through the QMP helper if available:
       perl scripts/vm-monitor.pl status
       perl scripts/vm-monitor.pl screenshot
5. Diagnose any boot or UI failure before adding new features.
6. Close the BIOS VM before starting a separate UEFI test:
       TITANOS_VM_ACCEL=kvm TITANOS_VM_FIRMWARE=uefi bash scripts/test-qemu.sh
7. Save evidence and update this checkpoint after meaningful progress.
8. Installer work and hardware testing come later; never write a physical disk or USB as part of routine continuation.

## Usage-limit handoff
Source and checkpoint are committed; ISO, checksums and build logs are saved on the laptop.
If work is interrupted, resume from this file instead of restarting completed work.
The assistant cannot guarantee monitoring of the remaining allowance or automatic continuation after a reset.
When usage is available, send: "Resume TitanOS from ~/my-os/PROGRESS.md. Inspect current state first and continue with Alpha 0.3 boot testing."
