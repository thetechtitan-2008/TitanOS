# TitanOS

An independent, experimental x86_64 live desktop based on Debian GNU/Linux 13, Xfce and Debian live-build.

## Current state

- **Alpha 0.2 ISO:** built, checksum verified, and booted to the graphical desktop in BIOS QEMU. Titan wallpaper, dark styling and live-user branding are visible.
- **Alpha 0.3 source:** desktop layout, native welcome/settings hub, first-login defaults, shortcuts, terminal styling and build fixes prepared. The Alpha 0.3 ISO has now been built and its checksum verified; desktop boot verification remains pending. Read PROGRESS.md before continuing.
- **Installer:** not included. This is not a finished daily-use release.
- **Performance:** the test VM uses slow TCG software emulation. KVM group and device access now work; actual KVM initialization remains untested.

## Build and test

Read [Alpha 0.3 notes](docs/ALPHA-0.3.md) for the current build, test evidence and remaining gates.

    cd ~/my-os
    sudo bash scripts/rebuild.sh

The rebuild script archives and verifies the current ISO, cleans generated stages, restores configuration, and starts the build. Preserve releases/ for fallback images.

After building:

    bash scripts/test-qemu.sh

The live VM has no hard drive attached. Optional UEFI and explicit KVM modes are documented in the Alpha notes.

## Source checks

    bash tests/rebuild-flow.sh

This regression test uses a temporary fake project and stub build commands; it does not build, mount or install anything.

See [verification history](docs/VERIFICATION.md), [roadmap](docs/ROADMAP.md), and [build guide](docs/BUILD.md).
