# TitanOS — real 1080p compositor performance acceptance (23 November 2026)

## Scope and release provenance

This evidence refers **only** to checksum-verified private ISO `titanos-iso-4785b1de6840`, commit `4785b1de6840544fb8aecb55575e40a7a832be7f`, SHA-256 `90feea68bb38162a6204399d0081482d12c91dcea91a3030f0d8cd9dcee5d5b3`. It is not proof for a newer pending Intel-related commit or for any physical GPU.

- [Unattended ISO build 45187476966](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45187476966): PASS, image/El Torito BIOS+UEFI verification.
- [Private SHA-256 replayed delta 45187727459](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45187727459): PASS. The complete reconstructed image was independently checked locally with `sha256sum -c` and `scripts/release-check.sh`.
- [Independent 1080p cloud live boot/apps smoke 45190627627](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45190627627): PASS.
- Full local source suite PASS; source CI and actual four-Picom-configuration X11 startup workflow [45187476881](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45187476881) PASS.

## Real local guest, not a preview mock

Booted the source-matched ISO using **diskless** QEMU/KVM at 1920×1080, 3 virtual CPUs, 2 GiB memory and safe standard-VGA video (no virtual disk / VirGL / Windows GPU driver changes). It rendered the complete branded Titan Original wallpaper, Welcome, panel, dock and GTK Appearance. From the live user desktop, the real Picom opt-in service launched, with read-only tty2 process inspection confirming:

`picom --config /usr/local/share/titanos/picom-software-motion.conf --backend xrender`

Changing Appearance → **Reduce motion** caused the service to select:

`picom --config /usr/local/share/titanos/picom-software-fast.conf --backend xrender`

`Super+E` opened genuine **Thunar** alongside Appearance and Welcome while Picom was active. Direct readback of `cat /proc/swaps` showed **`/dev/zram0` active, 1,010,172 KiB, priority 100**. Disabling Picom via its user-session controller resulted in an empty `ps -C picom -o args` result, without losing the visible Xfce desktop. The old known-good ISO was preserved.

Actual unaltered captures:
- [Picom fast configuration process readback](evidence/stage5-4785-fast-xrender-process-20261123.png)
- [Live zram swap readback](evidence/stage5-4785-live-zram-20261123.png)
- [Thunar and Appearance with Picom active](evidence/stage5-4785-fast-picom-thunar-20261123.png)

## 20-second GTK frame-clock samples — NOT a speedup claim

| Sample | Median frame-clock interval | p95 interval | Intervals >25 ms |
|---|---:|---:|---:|
| Optional Picom software **motion** | 16.67 ms | 33.33 ms | 22.06% |
| Optional Picom **fast / reduced motion** | 16.67 ms | 33.33 ms | 20.89% |
| Picom disabled, Xfwm4 fallback | 16.67 ms | 33.33 ms | 49.68% |

The three sequential samples **were not controlled, stable A/B benchmarks**. Open windows, VM/WSL scheduler load, caches and guest process state evolved between runs. An earlier less-loaded 3-vCPU VM sample with Picom off had p95 16.67 ms and only 0.94% of intervals above 25 ms. These striking changes illustrate **scheduling/load variability**, not a causal performance improvement from Picom, no-Picom, or animation settings. GTK frame-clock intervals are also **not physical monitor presentation timestamps**, compositor-wide FPS or input latency. All tests continued using **llvmpipe (software) and KVM CPU acceleration**, not guest Intel Iris Xe GPU. Do not claim sustained 60 FPS, "extremely smooth", or measured native GPU acceleration from them.

Screenshot evidence for the three samples:
- [software motion](evidence/stage5-4785-motion-gtk-benchmark-20261123.png)
- [software fast](evidence/stage5-4785-fast-gtk-benchmark-20261123.png)
- [without Picom](evidence/stage5-4785-xfwm-gtk-benchmark-20261123.png)

## Safe operating decision

Keep **Picom optional** on software video, preserve standard Xfwm4 as the default, and use **Reduce motion** when virtual graphics have high load. Preserve premium GLX effects for native Intel only after the strict Intel DRM/accelerated-GL qualification succeeds. Avoid unsafe VirGL experiments in the WSL laptop that previously froze. No evidence establishes that a CPU-only virtual display can reach the physical GPU's performance. The later native-Intel optimizations under separate commits require their own source-matched ISO build, live-guest and preferably native hardware acceptance.

Windows, firmware, WSL host GPU drivers, external SSD, previously verified ISOs, and physical partitions were not altered.
