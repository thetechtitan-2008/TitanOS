# TitanOS Alpha 0.2 — next image

## Verified first release
Alpha 0.1 produced a 1.6-GB hybrid ISO; the user verified desktop, native XFCE terminal, Thunar file manager, and a Firefox window. Firefox connectivity was not yet confirmed.

## Improvements prepared in source
- Dedicated live hostname `titanos`, account `titan`, and full name `TitanOS Live User` via Debian `live-config`.
- More robust XFCE 4.20 first-login wallpaper and theme configuration.
- An original TitanOS icon under the standard hicolor icon theme.
- A native GTK welcome app that launches file manager, browser, terminal, and settings.
- Version marker updated to `0.2-alpha`.

## VM performance
First QEMU launch used `-accel tcg` (software translation), 1536 MB memory, and 2 vCPUs. The WSL2 Linux host exposed 3.7 GiB of RAM and was swapping during Firefox activity. This explains a significant part of the sluggishness but is not a benchmark of the OS running on hardware.

Future testing should use KVM/WHvP/other hardware acceleration when supported and verified. Do not assume that the presence of `/dev/kvm` alone means it can be used. Never change Windows virtualization security settings without explicit user approval.

## Release process
1. Preserve the working Alpha 0.1 ISO.
2. Stop the old VM and allow WSL memory to recover.
3. Rebuild the image from the modified source.
4. Confirm checksum and BIOS + UEFI boot functionality.
5. Verify the new wallpaper, branding, native welcome app, terminal, file manager, and browser networking.

**Changes to source are not yet present in the already-built Alpha 0.1 ISO.**
