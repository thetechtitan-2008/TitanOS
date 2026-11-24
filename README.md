# TitanOS — Cosmos Edition (experimental alpha)

**A Debian 13 (Trixie) x86_64 live distribution with an original cosmic Xfce desktop, custom icons and GTK Orbit Hub. Not ready for installation to a personal computer.**

TitanOS is based on Debian/Linux rather than a kernel or desktop environment implemented from scratch.

## Current Stage 5 checkpoint — 23 November 2026

- **New low-latency/Intel GPU fast path (source QA passed; rebuilt ISO pending):** Picom now selects a GLX backend automatically **only on a verified native Intel GPU** (never WSL, llvmpipe or QEMU) and retains safe Xrender/Xfwm fallbacks and all optional effects. A bounded `lz4` zram swap profile targets 2-GiB guest memory pressure. The conservative local KVM preview now offers 3 vCPUs and a faster VirtIO network adapter without experimental GL GPU modes or host permission changes. The old verified ISO booted at 1080p with this new 3-vCPU preview configuration; **do not infer native GPU acceleration or measured FPS gains from that test**. New code has passed full local regression QA. See [speed/recovery design](docs/GPU-PERFORMANCE-FAST-PATH.md) and [authoritative current progress](PROGRESS.md).
- **Newest source-matched verified ISO:** `.vm-state/cloud-releases/cloud-56f51b5a0a4b/titanos-amd64.hybrid.iso` ([private release](https://github.com/thetechtitan-2008/TitanOS/releases/tag/titanos-iso-56f51b5a0a4b)), reconstructed via the exact independently SHA-256-verified update patch. BIOS and UEFI catalog PASS. Its genuine 2-GiB diskless KVM live desktop passes the strict 1920×1080 Original wallpaper and Welcome palette test; TitanOS Software discovers **61 real app launchers** including the **packaged, working TitanOS Graphics Qualification**. Opening it from the actual guest runs a 20-second fullscreen GTK benchmark and correctly reports `NOT_CERTIFIED` for **KVM/llvmpipe software graphics** (p95 33.33 ms; 56.35% of intervals above 25 ms). [Live original desktop](docs/evidence/stage5-56f51b5-live-desktop-1080p-20261123.png) · [graphics qualifier report](docs/evidence/stage5-56f51b5-graphics-qualifier-result-20261123.png). The actual installed two-boot/Picom persistence QA has now **PASSED** ([GitHub run 45165804836](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45165804836)): two distinct authenticated boots, saved theme/2×/reduced-motion settings, Picom opt-in persistence and crash fallback, all six themes and return to Original. **Physical 4K/60 on native Intel Xe remains untested**.
- **Earlier PackageKit-tested ISO:** `.vm-state/cloud-releases/cloud-cf7837a9f8d3/titanos-amd64.hybrid.iso` (reconstructed from the exact private release delta; full SHA-256 and BIOS/UEFI catalog PASS). In a real **1920×1080 diskless TitanOS guest**, the original wallpaper, Welcome, six appearance themes, dock, branding and icons rendered. `Super+A` opened the **new TitanOS Software built INTO this ISO**, discovering 60 installed apps. Actual local APT queries worked; consenting to install Debian package `cowsay` invoked PackageKit, **downloaded and installed the real package**, which subsequently executed successfully in the guest. With **2048 MiB guest memory**, its GUI reported `PackageKit finished`, the desktop remained responsive for over 65 seconds and `Super+E` opened the real Thunar file manager afterwards. An earlier 1536-MiB test session dropped to LightDM due to measured kernel OOM kills, so the safe preview now defaults to 2048 MiB subject to the existing WSL host-headroom guard. See [Stage 5 acceptance](docs/STAGE5-ACCEPTANCE.md) and [screenshot evidence](docs/evidence/stage5-cf7837a-2gb-packagekit-cowsay-success-20261122.png).
- `bash scripts/launch-titanos-preview.sh` is the safe, no-guest-disk preview launcher and defaults to **standard VGA with KVM CPU acceleration when available**, after the local Virtio default produced a black frame. The updated script, its guard tests, and the complete source QA passed. Existing Stage 1–4 work and all six themes are preserved.
- **4K virtual-display GUI acceptance has now PASSED:** [Run 45167014207](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45167014207) verified a real **3840×2160** QEMU framebuffer and strict Imperial → Original wallpaper repaint (both **0.00 pixel MAE**) using the exact current ISO. Five application launch actions were sent and their guest screenshots were captured, but **screenshot upload/review was blocked by GitHub's artifact quota**. This is a valid high-resolution software-rendered visual smoke result, **not GPU-accelerated 4K/60 FPS**.
- **Hardware acceptance remains blocked:** The laptop has Intel Iris Xe but only a physical **1920×1080** monitor. The source now includes **TitanOS Graphics Qualification**, a safe read-only 20-second native GPU/4K frame-time check under the Applications menu; it requires genuine physical TitanOS GPU/display evidence and rejects WSL/software-rendered QEMU false passes. A real WSLg host benchmark failed as expected and **does not** prove 4K/60 FPS inside TitanOS. Do not install to Windows or an external SSD. See [native GPU qualification](docs/STAGE5-NATIVE-HARDWARE-QUALIFICATION.md), [PROGRESS.md](PROGRESS.md) and [Stage 5 evidence](docs/STAGE5-LOCAL-KVM-BOOT.md).

## Historical verified state (November 18, 2026)

- Latest live ISO: `titanos-amd64.hybrid.iso`, approximately 1.6 GiB. Verified its matching SHA-256 checksum on November 18, 2026 after the original 4K wallpaper was imported; both BIOS and UEFI boot catalog entries are present. The ISO is not stored in GitHub. The displayed version marker is **0.4 Alpha (development)**.
- **BIOS + KVM:** graphical desktop, native GTK welcome app, black-hole/nebula wallpaper, custom Cosmos icon theme, top panel and centered dock verified.
- **UEFI + KVM:** graphical desktop and welcome app successfully reached with **1 and 2 vCPUs** at 2 GiB guest RAM. Older tests showed a boot-time kernel memory-permission warning; kernel 6.12.117 has matching upstream Debian bug reports. This is not proof that UEFI installation or boot is stable on actual hardware.
- Guest network manager and DNS resolved successfully; GTK Network Connections launched.
- Bluetooth and XFCE Task Manager apps launched, but **Bluetooth device and physical Wi-Fi functionality were not tested** because the default QEMU VM provides only virtual Ethernet.
- Read-only TitanOS Diagnostics launched; systemd startup baseline measured ~16.2 seconds in BIOS+KVM in one run.
- Calamares **packages and launcher are present in the current ISO**. Installing to and booting from a disposable QCOW2 disk remains unverified.
- The default 1536 MB test VM is memory-constrained when multiple apps launch; test with 2048 MB when WSL host memory permits.

## Project and evidence
- Full current checkpoint: [PROGRESS.md](PROGRESS.md)
- [Cosmic design system](docs/COSMIC-DESIGN.md)
- [Connectivity and performance](docs/CONNECTIVITY-AND-PERFORMANCE.md)
- [UEFI/boot warning investigation](docs/UEFI-DIAGNOSIS.md)
- [Experimental installer](docs/INSTALLER-EXPERIMENT.md)
- [External SSD safety](docs/EXTERNAL-SSD-SAFETY.md)
- [Intermittent WSL2 / nested-KVM service timeout investigation](docs/WSL-VM-STABILITY.md)
- [Verified Cosmos 0.4 boot-menu and splash branding](docs/BOOT-BRANDING.md)
- [Cosmic Canvas image gallery and original artwork import](docs/COSMIC-WALLPAPERS.md)
- [Live-session authentication and installer precautions](docs/LIVE-AUTHENTICATION.md)
- [Third-party attributions and release licensing](docs/ATTRIBUTION.md)
- Source backed up on [private GitHub](https://github.com/thetechtitan-2008/TitanOS). Large ISOs, build caches and QEMU disk images live on the developer PC only.

## Stage 1 — cinematic desktop verified; final CSS/icon patch pending packaging

The current 0.4 Alpha ISO **already contains** the exact generated 3840×2160 black-hole PNG, the LightDM greeter pointing to the same image, the Cosmic Canvas app, and NASA visualization alternatives. The assistant independently verified the wallpaper hash inside the live image and visually confirmed both the desktop and login screen in BIOS/KVM QEMU.

**Found and reproduced:** Cosmic Canvas originally failed to launch because GTK3 rejects `font-weight: 750` in its CSS. The development branch fixes this, adds a defensive GTK-style fallback, seven additional original icons, and headless GTK CSS regression tests. A temporarily corrected gallery was tested in the running VM: previews rendered, Cosmic Binary wallpaper selection applied, Cinematic Singularity restored the original image, and the file import chooser opened.

**The corrected gallery and new icons still need one locally authorized rebuild**. Until then, the current ISO includes the broken gallery stylesheet even though its 4K wallpaper works. The experimental Installer Lab is present but not yet validated through an actual install; that belongs to Stage 2.

The live-session account is `titan` and Debian live-config's default credential is `live`; the installed user needs a new, user-chosen credential. Do not confuse the live password with your Windows or WSL developer password.

## Read-only ISO preflight

```bash
cd ~/my-os
bash scripts/release-check.sh
```

This verifies the current ISO checksum, El Torito BIOS and UEFI boot entries, and required package manifest records without writing, mounting or modifying any disk. It does **not** prove successful installation or physical driver compatibility.

## Safe live preview

```bash
cd ~/my-os
TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

This attaches the ISO read-only and **no guest hard drive**. To see UEFI mode:

```bash
TITANOS_VM_FIRMWARE=uefi TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

## Future installation test — virtual disk only

```bash
TITANOS_VM_INSTALL_TEST=1 TITANOS_VM_ACCEL=kvm TITANOS_VM_RAM_MB=2048 bash scripts/test-qemu.sh
```

Only `~/my-os/.vm-state/titanos-install-test.qcow2` is added as a guest hard drive. **Installer actions need local user authorization**; do not attempt root elevation through the remote agent. After a successful installer test, use `bash scripts/test-installed-qemu.sh` to boot exclusively from this QCOW2 (without attaching an ISO or physical disk).

## Building a revised ISO

Only after a source change and when no QEMU VM/build is running, the laptop user may authorize privileged operations in their own Debian WSL terminal:

```bash
cd ~/my-os
sudo bash scripts/rebuild.sh
```

Preserve the last tested ISO and archives. **Do not flash or install to the roommate's external SSD until its contents are backed up, device identity is verified, and explicit separate permission is provided.**
