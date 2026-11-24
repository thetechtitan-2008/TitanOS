# TitanOS Stage 5 — verified faster Zstd live filesystem

24 November 2026 (IST), existing TitanOS project and all six branded themes retained.

## Controlled file-read benchmark

A single-worker, source-matched local SquashFS read of the SAME Firefox ESR shared library `usr/lib/firefox-esr/libxul.so`, warmed-cache and tested in alternating order while the guest VM was closed:

| Trial | XZ baseline | Zstd level 5 |
|---|---:|---:|
| A | 2.24 seconds | 0.33 seconds |
| B | 2.34 seconds | 0.29 seconds |
| Arithmetic mean | 2.29 seconds | 0.31 seconds |

**About 7.4x lower read/decompression wall time for this specific large-file test**, not a claim that the full OS, boot, 3D graphics or all application launches are 7x faster. Output hashes were byte-for-byte identical: `9ea75dfe9a4cb7e339955a4c18c9ba805b3bfcbe83d01113a4b22e1f7fdfac5c`. Earlier concurrent multiworker samples also showed materially lower Zstd CPU time but inconsistent wall times, so the single-worker paired samples are the comparison to use.

## Verified isolated ISO

- Existing optimized XZ live SquashFS: **1,629,200,384 bytes**.
- New Zstd level-5 live SquashFS: **1,856,241,664 bytes** (larger in exchange for much faster decompression on the sampled library).
- Both have **194,149 inodes, 23 owner/group IDs, 1 xattr ID** and the same optimized `appearance.py` hash (`f6e45a828a657c6546ea7dacecd66442288d5682c81081564329d9687ab748d1`).
- Local reconstructed hybrid ISO: `.vm-state/zstd-performance-lab/titanos-amd64.hybrid.iso`, **2,037,972,992 bytes**, SHA-256 `d167ee4abc5fc55c794431ccd314e734a1b3b332407dbde97e96110deed1b5ba`. Boot catalog verification PASS for both BIOS and UEFI; checksum verification PASS. Previous c945 and optimized XZ ISOs preserved unchanged.
- Diskless KVM test with **2 GiB RAM, 3 virtual CPUs, standard software VGA and actual 1536x864 framebuffer**: boot splash, custom TitanOS branded login/wallpaper, Xfce panel and real GTK Welcome **PASS**. Titan Pearl wallpaper also repainted; initially its Welcome window retained dark styles briefly, but a later actual framebuffer showed the *fully correct Pearl light panel, wallpaper, icons and GTK cards*, PASS after convergence. Local screenshot `.vm-state/zstd-performance-lab/preview-pearl-settled-1536.png`.
- Guest VM shut down; RAM released; NO real storage, Windows driver, SSD, GPU permissions or disk partitions modified.

## Permanent build configuration

`config/chroot` selects `LB_CHROOT_SQUASHFS_COMPRESSION_TYPE="zstd"` and `LB_CHROOT_SQUASHFS_COMPRESSION_LEVEL="5"`; `scripts/configure.sh` passes the identical live-build CLI options so reconfiguration cannot silently revert to XZ. A source-only QA guard verifies both, plus hybrid BIOS/UEFI and firmware build flags. An isolated `lb config` probe confirmed the flags are understood by Debian live-build. This affects the **live ISO**, which is continuously read from SquashFS in a VM, and does **not automatically speed up a regular disk-installed OS** (which uses a writable filesystem).

## Not yet signed off

The locally reconstructed ISO is not byte-identical to an inaccessible GitHub Actions artifact. Further new-source CI, distribution and installed-VM tests are separate gates. Native Intel Iris Xe GPU acceleration, displayed FPS/latency and full software GPU graphical performance remain unverified. Do not use the 7.4x file microbenchmark to claim Stage 5 is completely certified.
