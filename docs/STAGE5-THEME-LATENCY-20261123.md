# Stage 5 — fast Xfce theme switching and 1080p runtime findings

23 November 2026. Continue the EXISTING TitanOS only. 4K physical certification has been dropped by the owner; do not overwrite existing working ISO or modify Windows, firmware or external SSD.

## Verified incoming test results

- [Verified 1080p minimal live-boot run 45203888787](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45203888787) **SUCCESS** against exact private ISO `titanos-iso-c945c34378a0`. The 1080p desktop/Welcome framebuffer is not merely a bootloader image.
- [Installed two-login test 45197516049](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45197516049) **SUCCESS**; compositor recovery, preferences and all six theme property transitions persisted in the disposable installation.
- [Full cloud app/theme test 45201132516](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45201132516) **FAILURE**. Its real 1080p QEMU TCG guest visually repainted Obsidian and Aurora but failed the actual *Pearl* wallpaper pixel gate after four retry captures. The missing end-state wallpaper cannot be counted as a pass. Guest command completion/lag and theme transaction latency may be factors; no definitive root cause was available in uploaded screenshots (GitHub artifact quota). Keep this gate open until independently reproduced or corrected.
- The software guest runs llvmpipe, not Intel Xe. All timings are CPU/TCG guest evidence, never physical GPU FPS evidence.

## Implemented source change

The existing `appearance.py` theme transaction already reads each Xfconf property for an exact rollback snapshot before applying a theme. Its former `xfset` method then redundantly fetched each same property again before issuing `xfconf-query -s`, increasing subprocess scheduling pressure exactly when the simulated graphical guest was saturated.

The theme commit path now uses `set_property_from_snapshot` to apply with the already captured prior value, creating missing keys using `--create -t`, skipping unchanged keys and keeping exact rollback on errors. Other settings workflows continue using the original general `xfset`. The per-user refresh queue, five advanced themes, Titan Original, CSS palette, GNOME/light mode and current Picom behavior are preserved.

A focused regression test counts the actual Xfconf commands: switching mocked Aurora required **15 read subprocesses for 13 changed properties** (versus at least 28 reads with the former redundant per-write lookup). It rejects duplicate per-key reads, requires theme property coverage, and rejects redundant Xfconf writes on identical-theme reapply. The original six-theme and rollback tests continue to run. This demonstrates fewer Xfconf process launches, **not yet a measured real-world latency or hardware-GPU improvement**.

## Focused live framebuffer regression

The existing strict 1080p cloud smoke workflow now has an optional `test_aurora_to_pearl` input. It applies Aurora and Pearl sequentially to the exact selected private ISO in a diskless QEMU guest, captures actual screenshots and runs the original per-theme wallpaper and GTK-palette pixel gates. It keeps the full six-theme smoke available separately, with no relaxation to validation thresholds. The test is NOT considered passed merely because the source or ISO build passes; record the outcome of its exact workflow run separately.

## Acceptance boundary

Source tests can establish correctness and reduced process work. An exact-source new ISO must still be built and run to establish whether the Pearl 1080p TCG failure is resolved. Never loosen the pixel gate or call it a success solely from saved theme IDs. Native GPU acceleration can only be proven from a direct TitanOS boot with Intel DRM render node, accelerated Mesa renderer and measured frame pacing.
