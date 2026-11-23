# TitanOS Stage 5 — preview accuracy, GPU experiment and CPU-load follow-up

24 November 2026 (IST). Continue existing TitanOS, no fresh OS or 4K requirement.

## Faster ISO is the one the launcher actually opens

The launcher previously took the first lexicographically sorted checksum-valid cached ISO. Both `c945...` and the newer local `ee3298...` files were valid, so it could still silently show the old slower appearance transaction. The resolver now selects the most recent compatible Git ancestor, **after** requiring the exact latest tracked OS source, a portable SHA-256 sidecar, non-symlinked cache files, and a verified checksum. It never selects a newer-but-incompatible image or an unrelated fork.

A hard link (not a duplicate or symlink) safely registers the existing locally verified optimized ISO under `.vm-state/cloud-releases/cloud-ee3298ec6bff/titanos-amd64.hybrid.iso`. SHA-256: `7de4482d17215225c1d10d1b4fc1c122efa0c19b2ada344c6a305185d1a294c2`. The normal launcher was executed and actually printed `Previewing verified TitanOS build ee3298ec6bff.`; KVM CPU, 1536x864 software VGA, 3 vCPUs and 2048 MiB guest RAM were selected, with **no guest hard disk**. The guest was stopped through QMP after the selection test.

Regression checks now require ancestry-based newest selection, no physical disk attachment, checksum provenance and unchanged host memory guards.

## Experimental virtual GL was not accepted

On this WSL2 laptop, `virtio-vga-gl` is available in QEMU, but the simple EGL-headless mode refused to initialize the DRM render node (the unprivileged user does not have render-node access). GTK GL initially lacked `libEGL.so.1`; without installing system packages or changing permissions, local Debian userspace libraries were downloaded and extracted into an ignored scratch folder. GTK-GL then asserted that no current EGL/GLX context exists, so it was rejected.

SDL with `gl=on` and `virtio-vga-gl` started and reached the genuine TitanOS Xfce/Welcome GUI, but QMP screenshot failed with `no surface`, and a guest `DISPLAY=:0 glxinfo -B` visibly stalled after `name of display: :0`. A captured SDL X11 image had anomalous color rendering (possibly XWD color conversion). **No verified accelerated guest renderer or responsiveness benefit exists**, so the entire GL experiment was quit, no GL default was changed and the proven standard VGA/KVM remains available. All experimental libraries remain outside OS/Windows system paths under ignored `.vm-state/experimental-gl-deps`.

## Separate Zstd compression experiment

The original live SquashFS is XZ-compressed and requires CPU decoding for app reads. The embedded Debian 13 kernel config has `CONFIG_SQUASHFS_ZSTD=y`, and local `mksquashfs` supports Zstandard. The isolated Zstd-rootfs candidate has now passed byte-matching application/file checks, BIOS+UEFI ISO catalog verification and a genuine local 1536x864 KVM GTK desktop boot. A controlled, alternating single-worker read of the identical Firefox library measured 2.24/2.34 seconds on XZ versus 0.33/0.29 seconds on Zstd, with identical SHA-256 output. This is a **~7.4x gain in that one decompression operation**, not full-OS speed or FPS. The new ISO is larger, and its native GPU performance remains unverified. Full evidence: `docs/STAGE5-ZSTD-LIVE-PERFORMANCE-20261124.md`.

## Remaining final gate

Native Intel Iris Xe acceleration cannot be validated from a VGA-only WSL QEMU guest. Physical native boot with GPU access, frame pacing and actual app responsiveness measurements are required. Do not claim Stage 5 native GPU signoff or remove Original/any of the other five themes.
