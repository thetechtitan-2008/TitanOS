# TitanOS stage progress tracker

Updated: 2026-11-21. This tracks the **existing** TitanOS project.
Percentages are planning estimates for reaching each stage's defined *alpha
milestones*, not measurements of code coverage, production readiness, GPU
performance, or the probability of completing development.

| Stage | Progress | Remaining | Current acceptance |
|---|---:|---:|---|
| 1 — Core OS foundation | 100% | 0% | Alpha milestone complete; Debian/live boot base |
| 2 — Installer and integration | 100% | 0% | Alpha milestone complete; virtual install/UEFI greeter tested |
| 3 — Visual foundations | 100% | 0% | Alpha milestone complete; 4K art, icons, Xfce chrome |
| 4 — Applications/shortcuts | 100% | 0% | Alpha milestone complete; app and shortcut source regressions |
| 5 — Premium UI, persistence, performance | **~75%** | **~25%** | Partially validated, NOT complete |
| 6 — Final release QA/hardware/security | 0% | 100% | Not signed off |

**Two different overall views:**

- **4/6 complete stage milestones = 67%**, since Stage 5 and Stage 6 are not
  completed.
- **~79% estimated weighted alpha milestone progress**, computed as
  `(100 + 100 + 100 + 100 + 75 + 0) / 6`. This does **not** mean TitanOS is
  79% production-ready; Stage 6 could reveal substantial work.

## Stage 5 — basis for the ~75% estimate

**Working or verified in their stated scope:** TitanOS branding; five themes
actually rendered in previous live guests; 1080p guest mode; 4K framebuffer and
artwork; GTK Welcome/Appearance palettes; supported 1×/2× per-user preferences;
reduced-motion UI behavior; safe native Xfwm effects; Xfce source regressions;
real isolated xfconfd recovery across private bus restarts; WSLg GTK frame
timing; cloud-build **SHA-256/BIOS/UEFI/graphics static checks** and a real,
disposable **1920×1080 cloud-QEMU TCG boot** showing the actual top bar, dock,
Welcome, desktop wallpaper and branding (evidence:
`docs/evidence/stage5-cloud-iso-full-desktop-20261121.png`).
A separate non-GL Virtio 3840×2160 guest now also **visually paints the
Welcome window, dock and wallpaper at 2× GTK scaling** (evidence:
`docs/evidence/stage5-cloud-4k-nongl-virtio-welcome-20261121.png`);
standard VGA 4K still fails to paint reliably, and Thunar/other app QA
on this newest source has not yet passed.

**Still required for complete Stage 5 acceptance:** complete 4K/2× dock
and third-party app QA;
installed user profile preferences after a genuine reboot; advanced window
effects consistent with existing compositor support; sustained full-desktop
frame pacing. **Hardware acceleration is the final Stage 5 task**, at the
owner's request. Never reenable previously unstable virgl GPU modes without
proper driver isolation, safeguards and independent validation.

Stage 6 will remain pending until Stage 5 acceptance is complete. Review
`docs/STAGE5-ACCEPTANCE.md` and `PROGRESS.md` before changing percentages.

## Reporting policy

For every future TitanOS development reply, state each Stage 1–6 percentage
and remaining percentage, plus **both** the count of fully completed stages
and the estimated weighted alpha milestone total. Update this file only when
new evidence materially changes acceptance; never increment progress simply
because time passed or a task was attempted.
