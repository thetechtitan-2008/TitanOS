# TitanOS stage progress tracker

Updated: 2026-11-24. Existing TitanOS project, alpha milestone scope. Percentages are planning estimates, not production certification.

| Stage | Progress | Remaining | Current acceptance |
|---|---:|---:|---|
| 1 — Core OS foundation | 100% | 0% | Alpha milestone complete |
| 2 — Installer and integration | 100% | 0% | Alpha milestone complete; disposable virtual install/UEFI tested |
| 3 — Visual foundations | 100% | 0% | Alpha milestone complete |
| 4 — Applications/shortcuts | 100% | 0% | Alpha milestone complete |
| 5 — Premium UI, persistence, performance | 100% | 0% | Agreed 1080p alpha milestone closed; owner reports hardware verification complete |
| 6 — Final release QA/hardware/security | 12.5% | 87.5% | Started; 1 of 8 equally counted release gates passed |

**5/6 alpha milestones complete; 85.4% equally weighted stage/checklist progress** (Stages 1–5 at 100%, Stage 6 at 12.5%). This is not production readiness. Stage 6 gates and exact candidate evidence: [STAGE6-ACCEPTANCE.md](STAGE6-ACCEPTANCE.md).

### Current evidence and scope

- Earlier native Intel Iris Xe 1080p qualification passed, with GTK frame-clock p95 16.67 ms (not end-to-end latency or sustained 4K FPS). Owner explicitly dropped physical 4K requirement.
- Deployed image source 39bfda1: actual SSD write/readback SHA-256 d21b55327e08c494379ae87ef3d4714087a005848a4ae8aef58869cb38bbffca; isolated login and desktop passed. Owner reports hardware verification complete; this is owner-reported acceptance, not independently observed per-device measurements.
- Separate final hardening image from 53a8aee: assembly, extracted filesystem verification (425 critical files), BIOS/UEFI catalog and final ISO checksum passed. SHA-256 8177a89923d7b01736dc43c6ead9bff7d41ac25bea55eec6e32eb6a9146f707f. Stage 6 now verified this candidate's BIOS boot and authenticated desktop in diskless KVM; physical flash and UEFI runtime remain unconfirmed. Keep accepted SSD as fallback.
- Stage 6 covers release security, stability/endurance, hardware regression, safe persistent installation/recovery, app install/update transactions, packaging and release documentation. No claim of bug-free software, fastest OS, production-ready installer or certified physical 4K output.

### Historical Stage 5 checkpoints (superseded percentages)

## Stage 5 — basis for the ~95% alpha engineering estimate

**Full-window visual gate added 22 Nov (source QA PASS, live ISO still pending):** The previous 1080p wallpaper-only pass concealed Pearl's dark window with dark text and Imperial's stale white cards/sidebar. A CSS specificity fix and tiny per-window missed-notification fallback now pass 1× and 2× real GTK RGB checks. The cloud pixel verifier now checks actual Welcome window **and cards**, not merely backdrop/GTK presence. The old “seven themes PASS” result must not be interpreted as complete UI palette coherence; a fresh exact-source ISO must pass the upgraded gate. Native in-guest GPU acceleration and sustained 4K 60 FPS are separately unverified.

**Latest independent runtime evidence (22 Nov 2026):** Source-matched ISO from commit `606c0b3` passed BIOS/UEFI boot manifest, package list, SHA-256 and 409 UI-file parity in build `44995531059`; its private alpha prerelease `titanos-iso-606c0b31bb58` has the image and checksum. Actual 3840×2160 / 2× GUI screenshot run `44996609367` succeeded; visual artifact `14744134358` confirms Appearance, Thunar, Galculator, Ristretto, Parole and Gsimplecal windows, Imperial repaint and original wallpaper restoration. Installed system test `44995557442` succeeded across two different authenticated guest boot IDs: Picom persistence, reduced motion, Xfwm4 restoration on disable, and deliberate Picom SIGKILL crash recovery with cleared opt-in marker. Genuine X11 Picom pixel test `44997449845` passed 490/686 near-window shadow edge samples after correcting for background opacity, and actual window translucency. Local full source/GTK regression on `606c0b3` passed at GDK_SCALE 1×/2×.

**One important live theme test is intermittent:** source-matched Virtio seven-selection run `44996606498` failed at Obsidian (CLI succeeded but live framebuffer did not repaint), although earlier independent Virtio seven-selection run `44993304177` passed every theme. The tty2 guest test is now explicitly bound to the graphical user's D-Bus session in `dbadf8d`; repeat run `44998105843` is underway. Do not claim deterministic seven-theme repaint until it actually passes. **Native TitanOS guest GPU acceleration, 4K/60fps frame pacing, real user hardware animation latency and physical monitor testing remain unverified.** The ~95% is a subjective alpha-engineering milestone estimate, not a measured release-quality probability or a 100% software signoff.

**22 November evidence increase (~80% → ~90%, approximate engineering estimate):** The corrected opt-in Picom ISO was built and verified (GitHub run `44988767529`). Real Picom 12.5 X11 startup passed for both animation profiles (`44988396358`). The first independently installed user reboot with optional Picom enabled, disabled, 2×, reduced motion, theme, and Xfwm4 compositing restoration **passed** in the disposable two-boot test (`44988767427`). Screenshots from the 3840×2160/2× non-GL Virtio VM (`44988494449`) were visually checked for **six real app windows** (Appearance, Thunar, Galculator, Ristretto, Parole and Gsimplecal), panel, dock, and wallpaper, including live Imperial→Original restoration.

**Acceptance still open despite these passes:** strict 1080p standard VGA seven-theme live sweep `44989466301` failed because Obsidian's wallpaper did not repaint despite successful CLI selection; a 1080p non-GL Virtio comparison is under way. Actual guest GPU acceleration, sustained frame pacing/4K 60 FPS, real minimize/blur visual-quality verification on hardware, and hardware performance remain outside the existing test environment. The ~90% number does **not** assert these pass or claim an entirely finished Stage 5.

**Working or verified in their stated scope:** original 3840×2160
wallpaper preserved unchanged and Titan Original retained as the first/default
new-profile appearance alongside **five additional selectable themes**.
Six theme palettes, native icon families (272 verified variant SVGs),
all SIX applied and read back (icons, XFWM chrome and wallpaper) through a
private real xfconfd daemon; Original remained intact through two subsequent
changes. Rollback/persistence across three independent xfconfd sessions,
original shortcuts,
a dynamic native Gio App Hub and 14 real featured launch targets all pass
source and real GTK integration tests. Four new utility packages (Parole,
Ristretto, Galculator, Gsimplecal) are included in the successful cloud-built
ISO at commit `f810895`; hardware application use of each is not claimed.
Guest QEMU non-GL Virtio showed **1920×1080 full desktop** (run
`44920104014`) and a genuine **3840×2160 / GTK 2×** desktop with functional
TitanOS Appearance panel and actual **Thunar file manager** (run
`44920101231`). Preserved unscaled captures:
`docs/evidence/stage5-six-theme-4k-{appearance,thunar,original,original-state}-20261121.png`.
The 1080p artifact from cloud run `44922490078` visually shows working
Galculator, Gsimplecal, Ristretto and Parole **windows** in the real VM.
Run `44922497592` confirms real 4K/2× Appearance and Thunar, and successful
Imperial→Original preference saves, but the wallpaper rendering **lags** the
saved theme in the software guest. A serialized latest-wins theme refresh
worker at commit `4f6b883` passed both mocked and **two actual isolated Linux
worker processes**, plus the full source regression. The corrected ISO
build `44924828523` passed checksum and 398 UI asset inspections and was
saved as private artifact `14716006219`. The subsequent cloud guest run
`44926345169` completed successfully: inspected 3840×2160 / GTK 2× screenshots
show real Appearance and Thunar windows, Imperial visibly applied, then the
**original black-hole wallpaper visibly restored** after the return to Titan
Original. Real Galculator, Gsimplecal, Ristretto and Parole windows also painted
at 4K, but media playback, calculations and all interactive features were not
functionally benchmarked. Native Xfwm shadows, 1×/2× controls, Reduced Motion
and WSLg GTK transition timing pass their limited checks; the software VM
does not prove 60 FPS or hardware-accelerated graphics. A new **read-only WSLg
GLX test** proves per-process D3D12/Intel Iris Xe acceleration is available
to the *development host*, whereas the default GL renderer is llvmpipe;
this is **not** TitanOS guest GPU sign-off. See `docs/STAGE5-GPU-EVIDENCE.md`.
The GPU/installed-reboot/performance gates therefore remain open.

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

### 22 Nov — Verified installed greeter, without rebranding the old disk as a new ISO

Non-destructive 1920×1080 UEFI graphical login on existing installed test disk **PASSED twice** with TCG resources 1536 MiB/2 vCPU (**95 sec**) and 2048 MiB/4 vCPU (**90 sec**). Pixel-matched preserved Original artwork outside the centered LightDM login overlay, guarded against wallpaper-only/black false successes, and confirmed both disk/NVRAM SHA-256 values unchanged. See `docs/STAGE5-INSTALLED-GREETER.md`. Because this is the **older installed disk**, not a complete fresh six-theme logged-in reboot test, the Stage 5 alpha-progress estimate remains conservative; full GPU/blur/60FPS acceptance is still not established. Ephemeral cloud KVM probe returned no unprivileged KVM access, so security permissions were not changed.

### 22 Nov — Local source QA, lightweight UI inspection and artifact transport limit

The full 138.74-second local source/GTK regression suite passed. The new opt-in `scripts/preview-stage5-ui.sh` opens the current real GTK Welcome app with isolated per-preview state instead of mislabeling a legacy TCG QEMU ISO as today's six-theme build. It does **not** run the full OS, dock, installed utilities or hardware compositor. A real Windows-host Azure-blob test fetched 64 KiB successfully but only 2.2 MiB of a requested 8 MiB within 60 seconds, so local download of the 1.806 GB current ISO remains blocked by throughput; the old ISO remains intact. This does not change any stage-completion percentages: **Stages 1–4 100%, Stage 5 ~80%, Stage 6 0%; 4/6 complete alpha milestones; ~80% weighted alpha estimate.**

### 22 Nov — Stage 5 App Hub responsive-loading and booted six-theme test harness

The actual Welcome GTK application defers Gio app-card discovery to the Applications page, reuses unchanged search layout and refreshes the native list after an AppInfo monitor notification. Real WSLg GTK tests cover the initial lazy path and notification refresh. The optional disposable cloud QEMU sweep is now prepared to capture all six real Xfce themes plus Original restoration at 1080p; it is **not accepted until actual screenshots and per-user state are reviewed**. This is an incremental responsiveness/integration improvement, not evidence of GPU-accelerated whole-desktop performance or authenticated installed reboot. Stage percentages unchanged: 1–4 at 100% alpha, Stage 5 ~80%, Stage 6 0%.

**22 Nov benchmark:** Reproducible WSLg GTK constructor timing shows the new lazy App Hub path reduces median Welcome window construction from ~1.7–1.8 s to ~0.52–0.55 s across two six-sample comparisons. Scope is one app's GTK constructor, **not whole-desktop 4K animation/GPU throughput**. Evidence and reproducibility are in `docs/STAGE5-WELCOME-PERFORMANCE.md`; Stage 5 completion estimate stays ~80% pending GPU and installed-reboot acceptance.

### 22 Nov — Live smoke exposed a runtime regression; signoff unchanged

Actual cloud QEMU screenshots and tty2 state for six-theme run `44942849064` revealed **Pearl selection xrandr timeout** and delayed desktop wallpaper repaints, despite the action's successful screenshot upload. Final Titan Original restoration visibly worked. Fresh source `fa969bd` ISO `44942820131` compiled/verified with **398** matching assets and BIOS+UEFI, but 1080p cloud run `44944121661` showed only an incomplete Welcome window body at the fixed capture point. Implemented safe recent-display XRandR fallback and an additional late 1080p frame for next-build verification. Details: `docs/STAGE5-CLOUD-RUNTIME-FINDINGS.md`. These are **genuine open Stage 5 acceptance defects**, so Stage 5 remains **~80% (20% open)**, other stage percentages unchanged.
