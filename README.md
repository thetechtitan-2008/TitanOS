# TitanOS (working name)

An experimental custom x86_64 live Linux distribution based on **Debian GNU/Linux 13 (Trixie)**, XFCE, and Debian Live Build.

## What exists

- A reproducible Debian live-build configuration with a lightweight graphical desktop package set.
- A custom dark desktop theme and an initial original SVG wallpaper.
- Build, package validation, environment diagnosis and QEMU testing scripts.
- **First ISO built successfully:** `titanos-amd64.hybrid.iso` (~1.6 GB).
- ISO SHA-256 checksum verified; BIOS and UEFI boot entries identified.

**Status:** Alpha — the ISO's actual graphical boot is **not yet verified**. No installer has been integrated yet.

## Next step

Visually verify the live ISO in a disposable QEMU virtual machine, then test desktop usability and networking. Read [the build guide](docs/BUILD.md) and [verification log](docs/VERIFICATION.md).

## Safety

Builds and tests run in Debian WSL, not on Windows partitions. Do not write the image to a USB before virtual-machine verification.
