# TitanOS Stage 5 — local ISO recovery and graphical verification

Date: 24 November 2026, IST (late-night continuation). Existing project only.

## Outcome

**Local candidate ISO reconstructed and KVM-booted successfully**, despite GitHub's private release/artifact-delivery failure. This is a *verified local candidate*, not a published byte-identical GitHub CI artifact or a certified native Intel GPU build.

- Input: previously signed-off TitanOS release `titanos-iso-c945c34378a0`, SHA-256 `a956e288051e532ed6a8f6d14d92f8d4ebb8fec30e20e624f188fb46bc6f7a27`.
- Git source delta: only `config/includes.chroot/usr/local/share/titanos/appearance.py` changed between `c945c34` and `ee3298e`. Focused tests and all local source QA passed for the optimized application. Later commits only added documentation/workflow tests.
- A separate unprivileged `fakeroot` working tree was extracted from the original live SquashFS; only the optimized appearance module was copied into the candidate; the source and re-packed file SHA-256 matched exactly (`f6e45a828a657c6546ea7dacecd66442288d5682c81081564329d9687ab748d1`).
- SquashFS uses xz / 131072-byte blocks; old and new SquashFS both show 23 owner/group IDs, 1 xattr ID and 194149 inodes. These counts, alongside successful boot, do not prove full reproducibility of every file or that the new ISO was independently installed.
- Replayed existing hybrid BIOS/UEFI boot configuration with xorriso into an **entirely separate ISO**; `scripts/release-check.sh` passed both boot catalog entries. The extracted ISO's `/live/filesystem.squashfs` matches the separately recompressed SquashFS exactly.
- Local candidate: `.vm-state/local-ee3298-build/titanos-amd64.hybrid.iso`, SHA-256 `7de4482d17215225c1d10d1b4fc1c122efa0c19b2ada344c6a305185d1a294c2`. The candidate's portable checksum is stored alongside it. Previous verified ISO remains unchanged.

## Actual live-GUI verification

Diskless local QEMU/KVM run against this exact ISO: KVM CPU acceleration, three vCPUs, 2048 MiB RAM, standard non-GL VGA, real 1536x864 framebuffer; **no guest virtual hard disk or passthrough**. The screenshot was examined, not inferred from a successful QMP connection.

1. Boot image -> graphical Xfce desktop -> genuine TitanOS Welcome with custom panel, branded icons and preserved Original cinematic black-hole wallpaper: **PASS**.
2. Apply Aurora via the allowlisted guest tty2 command -> visible Aurora wallpaper and Welcome content: **PASS**.
3. Apply Pearl -> visible light Pearl wallpaper, correctly light GTK Welcome/card palette, panel and icons: **PASS**. This resolves the *observed local KVM transition*, though the earlier 1080p full cloud-TCG run failed Pearl and remains a separate unpassed acceptance test.
4. Restore Original -> original dark GUI, wallpaper, panel and Welcome content: **PASS**.
5. QMP guest exit -> host WSL free memory recovered; no lingering test VM, no Windows/SSD modifications: **PASS**.

Saved local screenshot: `.vm-state/local-ee3298-build/preview-original-1536.png`.

## CI / qualification limits

[GitHub build 45213949833](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45213949833) built and inspected the optimized ISO but its job was **FAILED** at delivery: Actions artifact quota exhausted and its short-lived workflow token lacked permission to create a release (HTTP 403). The exact cloud-built bytes were not delivered; **do not imply this local repack is byte-identical**. Consequently the dependent [ISO delta 45215461423](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45215461423) and [installed reboot 45215520937](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45215520937) did not validate the new image. Existing c945 installed-boot and boot-only cloud tests passed previously; the prior seven-step live-theme TCG smoke failed on Pearl. New focused Aurora/Pearl CI option has not completed against an exact optimized cloud release.

**No physical Intel Iris Xe GPU acceleration, 60 FPS, frame-pacing or input-latency improvement is claimed.** Standard QEMU VGA is software rendered. A real hardware boot plus accelerated Mesa renderer and performance measurement is required for final native Stage 5 qualification. The 4K condition is deliberately dropped.
