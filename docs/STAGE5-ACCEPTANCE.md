# TitanOS Stage 5 — Acceptance Register

## 23 November — final corrected Picom ISO on laptop; full native graphics qualifier packaged and tested

- `56f51b5a0a4b` is the newest source-matched, successful private ISO build, verified on the laptop via full SHA-256 after exact rsync patch replay from the checksum-matched `85f9053` base. BIOS and UEFI El Torito catalog check PASS. Previous verified images remain unchanged.
- Genuine diskless **2-GiB, 2-vCPU KVM guest** booted a complete 1920×1080 original-theme TitanOS desktop; strict screenshot checker reports original wallpaper MAE **0.00** and Welcome window/card color MAE **0.00/0.00**. [Actual desktop capture](evidence/stage5-56f51b5-live-desktop-1080p-20261123.png).
- In the same exact-source guest, `Super+A` opened TitanOS Software showing **61 installed application entries**. A real local search found `TitanOS Graphics Qualification`, and its Open action launched the packaged temporary fullscreen GTK benchmark for its configured 20 seconds. [App discovery](evidence/stage5-56f51b5-graphics-qualifier-in-software-20261123.png).
- The test completed and printed **virtualization=kvm, software renderer llvmpipe, 1920×1080 guest video, p95 GTK tick interval 33.33 ms, 56.35% of intervals above 25 ms, NOT_CERTIFIED**, as it should. [Real in-guest diagnostic output](evidence/stage5-56f51b5-graphics-qualifier-result-20261123.png). This is not physical Intel Xe acceleration or measured native 4K/60.
- Installed reboot QA for this build previously failed after a valid first login/seeded Picom toggles, awaiting `QA_PERSISTED` on the **second** logged-in boot. The test harness now emits bounded serial/kernel/screenshot diagnostics to the job log and makes quota-hit screenshot-artifact upload nonfatal without suppressing actual verification failures. The second boot must actually pass before treating installed profile persistence as complete.
- Host Windows and external SSD/real partitions have not been modified or attached to any of these guests. Full original Stage 5 **native Intel Xe plus physical 4K/60** hardware acceptance remains open.

## 23 November — actual corrected ISO boots, qualifier runs inside guest, Picom restart issue isolated

The private release `titanos-iso-b7a860674617` is now **locally SHA-256 verified and tested in an actual 1920×1080 diskless KVM guest**. Strict original-theme pixel test PASS: complete TitanOS Welcome, panel, dock, original cosmic wallpaper and branding in `docs/evidence/stage5-b7a8606-full-desktop-1080p-20261123.png`.

The newly packaged `TitanOS Graphics Qualification` script was executed **inside the actual guest**, not the WSLg source preview. Its fullscreen 8-second GTK sample produced **474 frame intervals, median 16.67 ms, p95 16.67 ms and 0.42% above 25 ms**, stored visibly in `docs/evidence/stage5-b7a8606-guest-gpu-qualifier-20261123.png`. It correctly returned **NOT_CERTIFIED** because the real guest reported `virtualization: kvm`, `renderer: llvmpipe`, virtual VGA (not Intel Xe) and active **1920×1080**; these timings are *not* native GPU FPS or physical 4K/60.

The newer installed-system reboot QA exposed a separate production Picom service issue: **StartLimitBurst=2 per 30 seconds** incorrectly rejects three legitimate manual starts (initial enable and two immediate motion-mode changes). The source unit has been corrected to a bounded six starts per 30 seconds, preserving `Restart=no` crash containment and rollback. It must be rebuilt into an exact ISO and retested on a newly provisioned installed profile before certification.

## 23 November — physical-GPU fail-closed acceptance now automated (not yet passed)

The new menu item **TitanOS Graphics Qualification** and the read-only `qualify-stage5-graphics.py` script check actual native/virtual status, physical monitor/DRM, Intel PCI adapter, accelerated OpenGL renderer, active 4K resolution and >=59 Hz display refresh, and a timed GTK frame-clock workload with strict 20 ms p95 / 5% over-25ms thresholds. Its results cannot be accepted as full end-to-end physical GPU certification without real hardware inspection. An explicit 1080p baseline cannot pass the 4K gate. The script never changes drivers, security, disk, compositor or resolution.

**Software QA:** fake native full-pass, virtualized WSL/QEMU, llvmpipe, 1080p/30Hz, missing node/monitor, absent frames and high frame times are tested; a genuine *host WSLg*, not TitanOS, run measured 450 frames in 8 seconds, median 16.67 ms, p95 33.33 ms and 6% over 25 ms. It correctly reported **NOT_CERTIFIED**. The developer's built-in physical display is only 1920×1080, with no active 4K monitor. **Stage 5 original 4K/60 GPU requirement remains BLOCKED by unavailable native TitanOS + 4K hardware test environment**, not by a missing screenshot or a source-test failure. See [native hardware qualification](STAGE5-NATIVE-HARDWARE-QUALIFICATION.md).

## 22 November — rebuilt ISO Store install completed; safe 2-GiB preview fixes measured OOM

- **Verified current build:** ISO workflow [45024376945](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45024376945) and exact verified delta [45024428199](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45024428199) both **PASS** for source commit `cf7837a9f8d3`. The 23.2-MB delta was replayed into a *new copy* of the old image, latest ISO SHA-256 passed and both BIOS/UEFI catalog entries verified. This updated ISO boots the real 1920×1080 Xfce guest in a diskless 2-vCPU KVM test VM.
- **Native Software Center acceptance PASSED in the rebuilt ISO:** `Super+A` opens the new dark GTK **TitanOS Software** UI; actual guest screens show **60 installed apps**, interactive icon/launcher rows and local `galculator` (one result) and `cowsay` (three results) name searches without metadata refresh. A real Install button opens an explicit consent dialog; cancelling causes no installation request.
- **Actual real Debian installation PASSED:** Confirming `cowsay` invoked PackageKit, which downloaded and installed `cowsay-3.03+dfsg2-8.all`; actual guest tty2 `dpkg -s cowsay` returned `Status: install ok installed` and `/usr/games/cowsay TitanOS` generated real program output. Under the corrected **2048-MiB** disposable preview, the GUI itself displayed **`cowsay: PackageKit finished`** with Downloaded and Installed transaction details, and the desktop stayed drawn rather than exiting to login. Verified screenshots are committed at `docs/evidence/stage5-cf7837a-2gb-packagekit-cowsay-success-20261122.png` and `docs/evidence/stage5-cf7837a-2gb-postinstall-thunar-20261122.png`. After closing the PackageKit result dialog, a separate QMP framebuffer check proved **65.3 seconds of frame progression**, followed by a successful guest `Super+E` opening the real Thunar file manager while TitanOS Software remained on screen. This is a *real live ISO PackageKit functional test*, not proof that the physical machine has TitanOS installed or that native 4K GPU frame pacing is certified.
- **Measured guest stability defect + bounded mitigation:** The preceding **1536-MiB** KVM/PackageKit test triggered actual Linux OOM kills (verified via `sudo -n journalctl -b -k`) and LightDM greeter fallback; this was neither an ISO checksum problem nor a GPU test. The host-only preview launcher now defaults to **2048 MiB** (still checks for >=768 MiB WSL host headroom and refuses if unsafe), with an allowlisted explicit 1536-MiB fallback for light non-install diagnostics. Windows, connected physical disks and the ISO itself remain unchanged.
- **Still not a full Stage 5 hardware signoff:** No native TitanOS Intel Iris Xe GPU renderer, measured sustained 4K/60 FPS, or physical frame-time/latency qualification. The 1080p KVM video device is software-rendered even when KVM accelerates the CPU; host WSLg D3D12 Intel Xe evidence cannot be substituted. Keep native hardware graphics gating separate from the now-verified software installation flow.

## 22 November — real live-guest responsive TitanOS Software, pending rebuilt ISO

- The new GTK TitanOS Software script was temporarily delivered into `/tmp` of a **diskless old-source TitanOS live ISO guest**, without changing the ISO. It rendered a native 1920×1080 GTK interface with **32 installed applications** and actual icon/dock/Welcome in the guest `docs/evidence/stage5-live-guest-temporary-titanos-software-20261122.png`. Guest Alt+F4 immediately returned to Welcome rather than a frozen framebuffer. In the same live session, local `apt-cache search --names-only galculator` returned `galculator - scientific calculator` (`docs/evidence/stage5-live-guest-local-apt-lookup-20261122.png`). Actual PackageKit installation was **not** exercised.
- The first build for the new software code (`45022529550`) **passed image build and static verification but failed at GitHub Actions artifact storage quota**; this is a distribution infrastructure failure, not a source/ISO compiler failure. The ISO pipeline now permits a privately verified release in place of an Actions artifact and must still fail if both delivery channels fail; the delta delivery mechanism similarly uses private release assets when artifacts cannot upload.
- The new source-matched **rebuilt ISO has NOT yet been verified in the actual guest**, and physical TitanOS Intel Iris Xe rendering/4K frame timing remains a separate unresolved Stage 5 hardware acceptance criterion. Do not certify 100% until those gates have real evidence.

## 22 November — new TitanOS Software browser; dark GTK and local APT query demonstrated

- In addition to the original GNOME Software package, TitanOS now ships source for a native GTK3 **TitanOS Software** browser that lists real installed apps immediately. The existing TitanOS Software desktop entry, Welcome App Hub Software tile and `Super+A` launch the new interface. Users can optionally open GNOME Software separately.
- Package-name searches run in an asynchronous worker against the **local APT index** (no automatic AppStream/network-refresh on launch), with bounded result size and escaped/validated package names. Clicking Install requires explicit confirmation, then invokes existing PackageKit authorization; no installation transaction was carried out in source QA.
- Real WSLg GTK test at 1× and 2× passed. A real `galculator` apt-cache name search returned one package and its `scientific calculator` description without downloading anything. UI pixel captures show dark high-contrast rows, native icons and a working package search: `docs/evidence/stage5-titanos-software-gtk-installed-apps-20261122.png` and `docs/evidence/stage5-titanos-software-gtk-local-apt-search-20261122.png` (both **WSLg source UI, not ISO guest**). A prior white-list-background contrast defect was caught through visual inspection and corrected before final source push.
- Full source/GTK QA passed for the fallback and all six themes; CI source checks at revision `78c3373` passed. The source-matched cloud ISO rebuild is a **distinct** gate: its resulting ISO must still be booted and the new GTK window captured inside the live guest. A cloud smoke allowlisted guest launcher and five-app capture scenario have been added to gather that evidence. Actual PackageKit installation and native physical GPU remain unverified.
- The older GNOME Software refresh stall on this WSL nested-KVM setup is still a separately observed defect; presenting a working alternative UI does not prove the stalled GNOME Software service or the guest kernel has been repaired.

## 22 November — strict full-window palette regression and recovery (new ISO validation pending)

**The earlier 1080p theme sweeps passed wallpaper/GTK-presence checks but did not verify palette coherence.** Visual review of run `44998105843` uncovered concrete defects: Pearl's main window remained dark while its text became dark (low contrast), and Imperial retained Pearl's white sidebar and cards. Its former tests returned PASS despite these clearly mixed styles; treat that as insufficient for a full UI signoff.

**Implemented fixes in the existing Welcome app:** the dynamic palette now uses the equally specific `window.titan` background selector, so it overrides the original dark window rule. In addition to Gio file notifications, a lightweight 2-second fallback detects missed atomic theme file changes in overloaded Xfce sessions; both mechanisms cease when the window closes. No full-desktop polling, background service, or changed original theme was added.

**Strong new tests:** 1× and 2× real GTK sessions now verify actual computed window and card RGB for Pearl, Imperial and Cosmos (not only the selected theme ID), and simulate a lost file event. The strict `tests/verify-live-welcome-frame.py` checker requires matching wallpaper, painted Welcome body, and theme-correct main-window and card pixels; an independent regression **rejects both actual faulty Pearl/Imperial screenshots** kept in `tests/fixtures/`, plus synthetic mixed-color frames. The old checker incorrectly accepted those exact historical guest captures. A new source-matched ISO and visual sweep must still prove these changes in a genuine guest. Native 4K frame pacing/GPU remains an independent open performance requirement.

## 22 November 2026 — newly verified Stage 5 runtime evidence

**Source-matched newest ISO accepted for packaging:** Build `44995531059` from `606c0b3` passed BIOS/UEFI, SHA-256, required packages and 409 matching UI assets, published private prerelease `titanos-iso-606c0b31bb58`. The exact-image cloud 4K test `44996609367` passed; artifact `14744134358` was visually reviewed for six real application windows, 3840×2160/2× framebuffer, original wallpaper and Imperial→Original theme restoration.

**Latest two-boot installed session and Picom forced-crash verified:** Run `44995557442` succeeded on the latest image with `QA_PICOM_ENABLED`, `QA_PICOM_REDUCED_MOTION`, separate boot IDs for `QA_SEEDED`/`QA_PERSISTED`, `QA_PICOM_REBOOT_PERSISTED`, `QA_PICOM_XFWM_RESTORED` and `QA_PICOM_CRASH_SAFE`. This closes the installed guest Picom persistence/rollback software gate. Pixel-level Picom X11 run `44997449845` measured 490/686 genuine exterior shadow-edge samples above background-opacity contrast, and real window translucency. It does **not** prove full-window blur or 4K high-FPS minimize animation.

**Repeatability concern remains:** A later exact-image seven-theme 1080p Virtio run `44996606498` FAILED at Obsidian wallpaper repaint despite successful CLI selection, contrary to the earlier complete passing seven-theme run `44993304177`. Guest tty2 D-Bus session mismatch is being tested with an explicit graphical user-bus binding `dbadf8d`; run `44998105843` is pending. Claim **one full sweep succeeded and one subsequent repeat failed**, never treat the first pass as proof of repeatable behavior.

**Seven live desktop themes PASS at 1080p with supported non-GL Virtio:** Cloud QEMU run `44993304177` successfully verified each rendered framebuffer with the selected pixel-matched wallpaper and painted GTK Welcome window, from Original through all five premium themes and back to Original. Artifact `14742857895` was downloaded and its seven frames visually reviewed. Standard VGA's earlier Obsidian failure remains a separate adapter issue, not a failure on the supported Virtio preview mode.

**Welcome palette consistency fix (GTK runtime PASSED; fresh ISO pending):** The seven-theme screenshot set exposed cases where the Welcome card colors trailed the already changed wallpaper. The Welcome's own theme CSS now uses priority above GTK's potentially stale user-level theme stylesheet, scoped to `.titan`. A real WSLg GTK test with a deliberately conflicting USER-priority stylesheet verifies computed card colors for Pearl→Imperial→Cosmos and automatic file-change observation without restarting the app. The same test is now wired into GitHub headless source checks. This still needs fresh ISO visual confirmation and does not measure animation FPS.

**Wallpaper compatibility patch pending live ISO verification:** The established TitanOS Xfdesktop profile may contain a `monitorVirtual-1` wallpaper slot while software QEMU's XRandR reports a different name, e.g. `VGA-1`. `appearance.py` now includes that **existing** profile slot in a theme update, if present; it never creates the alias on other machines. Three isolated alias tests, the six-theme source mock and three real private xfconfd sessions PASS. This is a plausible mitigation for standard-VGA Obsidian not visually updating; it **does not count as a live repaint pass** until the rebuilt ISO shows it.

- **Picom is packaged and reversible:** ISO build run `44988767529` succeeded after the slower-VM timeout fix. The earlier Picom source-matched ISO build `44986566329` verified 409 critical graphics/UI assets, dependencies, BIOS/UEFI layout and SHA-256.
- **Real Picom executable** on Debian 13 X11: run `44988396358` passed startup and clean exit for both standard and animated effects configurations; this is an Xvfb compositor test, **not** demonstrated smooth animations at 4K.
- **Actual installed guest authentication, reboot and Picom handoff**: run `44988767427` completed successfully with markers `QA_PICOM_ENABLED`, `QA_PICOM_REDUCED_MOTION`, `QA_PICOM_REBOOT_PERSISTED`, `QA_PICOM_XFWM_RESTORED`, and `QA_PERSISTED` across two different guest boot IDs. Prior installed-profile baseline `44986632947` also passed. This closes the actual installed-user Picom/persistence functional gate for the disposable QEMU guest.
- **Actual 4K/2× application windows:** run `44988494449` succeeded in a diskless, non-GL Virtio QEMU guest. The 3840×2160 screenshot artifact `14740609438` was visually reviewed and shows functioning rendered windows for TitanOS Appearance, Thunar, Galculator, Ristretto, Parole and Gsimplecal, alongside Welcome, panel, dock and wallpaper. This confirms **painted windows**, not interaction/benchmark coverage of their features or 60 FPS.
- **4K theme switching has worked in software guest:** the same 4K run visibly shows Titan Imperial eventually repainted and the original Titan wallpaper restored. The comparable **1080p standard VGA** six-theme smoke `44989466301` failed on Titan Obsidian: the CLI printed `Applied Titan Obsidian`, but guest screenshot remained byte-identical to Original despite repeated retry. Exact tty diagnostic and screenshot artifact `14741418235` independently confirms theme selection succeeded but wallpaper repaint did not. It remains a standard-VGA-specific failure; the independent 1080p non-GL Virtio comparison run `44993304177` passed all seven visual selections, including Obsidian.
- **Still open:** repeatability of the seven-theme 1080p sweep after the newest Welcome palette fix, observed 4K Picom minimize/blur fidelity and interactive latency, sustained frame pacing / 60 FPS, and actual TitanOS guest/real-hardware accelerated renderer. Previous WSLg D3D12 evidence applies to the developer host only and is not a TitanOS guest GPU pass. Keep Stage 5 open until these gates are independently verified.

## Historical baseline (21 November 2026; superseded where updated above)

**Status as of 21 November:** In progress (source implementation and live-theme tests substantially advanced; release-quality graphics not signed off)
**Date:** 2026-11-21
**Project:** Existing `~/my-os` Debian 13 / Xfce TitanOS, **not a new OS**.

## Verified

| Requirement | Evidence | Scope |
|---|---|---|
| Bootable updated live ISO | `scripts/release-check.sh`, SHA-256, 301 asset comparison | Bootable BIOS/UEFI manifest; successful BIOS live guest |
| Five premium themes | `docs/evidence/stage5-live-{obsidian,aurora,pearl,imperial,cosmos}-1080p-20261121.png` | Actual diskless QEMU/Xfce guest |
| 1920×1080 proportions | `docs/evidence/stage5-rebuilt-xrandr-20261121.png` | Real XRandR guest mode |
| 3840×2160 and 2× HiDPI | `docs/evidence/stage5-live-pearl-4k-hidpi2-reopened-20261121.png` | Actual guest at 4K; GTK app was restarted |
| Five 4K wallpaper sources | `tests/validate-premium-wallpapers-runtime.py` | Native GTK GdkPixbuf rasterization |
| Palette and rollback | `tests/test-premium-appearance.py` | Mocked Xfce settings, with failure injection |
| Persistence across **separate processes** | `tests/test-appearance-persistence-process.py` | Temporary simulated profile; NOT installed guest reboot |
| Accessibility: reduced motion, scaling controls | `tests/validate-premium-gtk-ui.py` | GTK runtime and source checks |
| Welcome crossfade timings | `docs/evidence/stage5-wslg-motion-{1x,2x}-20261121.json` | WSLg only; 12 transitions/scale |
| Installed-VM resource safety | `tests/test-vm-launch-guards.py`; rejected unsafe 3 GiB request | WSL host test; never attached a disk |

## Still blocked or unverified

- **GPU acceleration:** safe std-VGA QEMU reports Mesa llvmpipe, `Accelerated: no`. Do not reenable previously soft-locking `virtio-gpu-gl-pci` without a separately verified recovery and stable GPU stack.
- **Sustained native 4K 60 FPS:** no complete guest/physical hardware frame-pacing or latency results. WSLg GTK frame clock is not a substitute.
- **Full-window blur/open/close/minimize physics:** Xfwm4 has limits. Not implemented or certified as a native compositor effect; preserving functional apps and driver stability takes precedence.
- **Installed-system persistence:** new themes/HiDPI need test in an actually installed, isolated QCOW2 across login, logout and reboot. The existing Stage 2 installed test image predates Stage 5 and must not be overwritten.
- **Real hardware:** Wi-Fi, Bluetooth, sound, suspend/resume, multi-display scaling, 4K hardware GPU, installer recovery, updates, and security release tests.
- **Source/ISO parity:** latest source changes after the last ISO must be packaged by existing privileged `scripts/rebuild.sh` before live acceptance claims can apply to them. Use `scripts/release-check.sh` afterwards.

## Preservation and rollback

Keep working on the existing Git feature branch and checkpoint before edits. Preserve the last working ISO and checksum (the rebuild script archives prior releases); do not touch Windows partitions or an external SSD. Test graphics in disposable diskless QEMU with standard VGA. Never report a simulated test as a reboot or a software renderer as accelerated GPU.

**Stage 5 is complete only once all critical acceptance requirements have independent runtime evidence.**

## Additional Stage 5 verification — November 21, 2026

- **Welcome styling:** all five theme palettes are now used by the real Welcome GTK app without changing its existing functions. Runtime tests check a real GTK window, Pearl → Imperial focus refresh, unknown theme fallback, and valid CSS parsing.
- **Accessibility:** all five theme foregrounds pass >=4.5:1 contrast against their background, panel and surface; the WSLg GTK runtime suite exercises the new Welcome color overlays.
- **Installed test UEFI boot:** separate older installed QCOW2 successfully reached its 1920×1080 UEFI LightDM greeter with `TITANOS_VM_EPHEMERAL=1` and a temporary OVMF NVRAM copy. See `docs/evidence/stage5-installed-uefi-ephemeral-greeter-20261121.png`. The disk and original UEFI variables passed *before/after SHA-256 comparisons*. Authentication was not attempted; **theme persistence after a logged-in reboot is still not verified**.
- **Release state:** these updates are source-only until the existing ISO rebuild script is rerun and the full ISO validation performed. Hardware GPU/driver and native full-window animation acceptance is unchanged and outstanding. Do not sign off Stage 5 on the basis of UEFI greeter or WSLg-only GTK tests.

## 21 November 2026 — New ISO acceptance and UI corrections

- **Latest ISO:** SHA-256, BIOS/UEFI boot catalog, package manifest, and 301 required UI assets verified. Diskless BIOS/KVM live guest successfully reached the real 1920×1080 TitanOS graphical desktop; verified live selection of Titan Pearl and 3840×2160 guest framebuffer. Evidence: `docs/evidence/stage5-final-iso-cosmos-1080p-20261121.png`, `stage5-final-iso-pearl-1080p-20261121.png` and `stage5-rebuilt-4k-1x-mismatch-20261121.png`.
- **Newly exposed defects:** Existing open Welcome app did not respond to Pearl's first-time theme change; 2× GTK scaling via QEMU's Xfce Application Finder remained unconfirmed in that 4K test. **4K frame size alone does not pass 4K HiDPI acceptance**.
- **Source fix:** Welcome now uses Gio directory events to react to atomic creation/updates of `appearance-current.json`; GTK3 runtime test covers first-selection, subsequent transitions, invalid theme, no-polling and observer cleanup. Reduced Motion disables GTK Welcome crossfade explicitly, including changes during the session.
- **Supported settings controls:** Added `appearance.py --scale 1|2` and `--motion smooth|reduced` CLI options to the existing Appearance app, reusing safe Xfce user-settings helpers. A separate-process simulated profile tests valid/invalid options and preserves themes/workspaces. The latest additions need a **new** ISO rebuild; do not claim they are in the current rebuilt ISO.
- **Unresolved:** Safe standard-VGA guest remains software llvmpipe; physical GPU accelerated 4K 60 FPS, true full-window blur/animations and installed-user reboot persistence not demonstrated. Stage 5 sign-off remains blocked.

## Stage 5 priority change: complete non-GPU work first (21 November 2026)

**Hardware acceleration is explicitly LAST.** Work before that gate stays on the existing Xfce/Xfwm4 stack, without risky virtio GPU/GL experimentation or replacing the desktop.

| Non-GPU acceptance item | New result | Exact scope |
|---|---|---|
| Five premium themes and rollback | Previously passed live ISO tests | Genuine live Xfce desktop, earlier rebuilt ISO |
| Theme/Welcome coordination | GTK runtime passed | Atomic theme file observer, Pearl/Imperial refresh, unknown-theme fallback |
| Native window shadows and opt-out | PASS source/runtime preferences | Balanced vs Minimal using shipped Xfwm4 knobs, no compositor override |
| HiDPI 1×/2× and mixed monitor advice | PASS source tests | Real scaling preference stored; advice never changes resolution |
| Safe motion and Reduced Motion | PASS WSLg GTK benchmark | 1×/2× ~16.67 ms p95 Welcome frame clock; Reduced Motion emitted no transition frames |
| User preference recovery at next login | PASS simulated profile and **real isolated xfconfd** sessions | Three private D-Bus sessions, settings removed then repaired; NOT OS reboot |
| User CSS and previous-theme rollback | PASS fault-injection and idempotence tests | Preserved, no extra writes on a second sync |
| Existing apps and keyboard shortcuts | Covered by existing source regression suite | No foundation/shortcut changes |
| New ISO parity and installed reboot | **Not yet verified** | New source modifications need privileged rebuild; installed user session credentials unavailable |
| Real-time blur/full-window physics | **Not supported by native Xfwm4** | Requires separately approved compatible compositor; cannot be claimed complete |
| 4K all-app/dock FPS and physical compatibility | **Not yet verified** | Source/WSLg frame timing is not physical 4K GPU evidence |

The new `/etc/xdg/autostart/titanos-appearance-session.desktop` and shell wrapper are user-session only; they never run as root. Hardware GPU acceleration remains the final Stage 5 gate, but Stage 5 is **not complete** until the other unverified runtime items are resolved too.

**Source regression outcome (21 Nov 2026): PASS.** `bash tools/run-local-source-qa.sh` completed in 121 seconds with exit code 0. The tests include a private real xfconfd daemon restart/repair test, all five GTK/CSS themes and 4K SVG rasters, native Xfwm4 effects, reduced-motion and monitor advice, original app shortcuts and safety guards. The last rebuilt ISO has not incorporated this source update. Stage 5 is not signed off; installed-user reboot and all-application 4K runtime checks remain, while hardware acceleration is explicitly deferred to the final task.

## 21 Nov 2026 — Cloud ISO automation and end-to-end test queue

The previous manual rebuild requirement has been replaced **for repository ISO builds** by a private GitHub Actions workflow (`.github/workflows/iso-build.yml`) that runs Debian 13 live-build on an ephemeral cloud machine. The first cloud run `44884127785` (commit `dcdd995`) has passed source preflight and is still building as of this entry; **no successful cloud ISO or live cloud-ISO boot has yet been claimed**.

Added `scripts/resolve-cloud-iso.sh` to select the newest successful private release built from a commit in the current branch's Git ancestry, `scripts/fetch-cloud-iso.sh` to download/verify it without changing the last working local ISO, and `scripts/smoke-cloud-iso.sh` to launch a disposable diskless standard-VGA 1920×1080 QEMU guest and capture a frame before safe shutdown. The last helper requires visual inspection of its screenshot and does not by itself pass boot, 4K responsiveness or hardware GPU tests.

No-network ancestor-selection tests passed; the complete `tools/run-local-source-qa.sh` including the new test passed (QEMU video-device support, all five 4K rasterized wallpapers, real GTK interface themes and window effects, real private Xfce-daemon preferences across sessions, existing app/shortcut guards). See `docs/STAGE-PROGRESS.md` for stage-by-stage reached/remaining estimates. **Stage 5 remains in progress; GPU acceleration is deliberately last, and installed-reboot persistence plus 4K all-app runtime are still acceptance blockers.**

## 21 November 2026 — Automated release and cloud-VM testing

- **Build artifact produced (verified):** GitHub Actions run `44884127785` succeeded in isolated Debian 13 live-build and published private prerelease `titanos-iso-dcdd9952ea15`, ISO 1,804,861,440 bytes, checksum. All CI steps including static ISO/source checks passed. This is independent of user-laptop sudo.
- **Laptop no-sudo retrieval:** legacy `releases/` is root-owned, so the new download location is the user-owned `.vm-state/cloud-releases`; the current working root ISO and old release archive are untouched. The first download was still in progress at last inspection. No local boot success claimed.
- **Cloud boot evidence pending:** a new `iso-smoke.yml` workflow is designed to obtain the same verified private release and boot a diskless, headless, standard-VGA QEMU framebuffer on an ephemeral GitHub runner. Actual screenshot and job results must be inspected before accepting live desktop boot. This workflow intentionally never touches any physical disk or experimental virgl driver.
- **Unresolved:** installed-session preference persistence across an authenticated actual reboot; 4K all-app/HiDPI runtime; advanced native window effects and sustained desktop frame pacing. Hardware GPU acceleration remains the **last** Stage 5 gate by user request. Stage 5 is NOT complete.

**Cloud QEMU screenshot qualification:** Workflow `44885866768` succeeded at its *framebuffer-only* task, but the screenshot showed Titan Cosmos branding/artwork **without** dock, panel or Welcome. This must remain **unverified** for full desktop acceptance. It used slower QEMU TCG, not KVM or hardware GPU. The cloud smoke workflow has been extended to capture three checkpoints over a longer boot interval. Review the actual final frame before changing Stage 5 progress estimates.

**Cloud-built ISO actual desktop — PASSED (21 Nov 2026):** The longer QEMU TCG workflow `44886297434` completed and its final **1920×1080 screenshot was visually inspected**. Unlike the earlier premature wallpaper-only image, it shows the TitanOS top bar, dock, Welcome application, app tiles, Titan Cosmos background, live-user indicators and coherent window proportions. Evidence committed at `docs/evidence/stage5-cloud-iso-full-desktop-20261121.png`. No physical disk attached; no GL backend used. This passes the 1080p full-desktop boot acceptance for the **automatically built private ISO**, NOT native physical GPU, 4K app scaling, installed home-state reboot or full-window advanced animations. Stage 5 remains open with GPU acceleration explicitly LAST.

## First-login 4K auto-scaling (source tested; ISO packaging pending)

- For a **new** Xfce profile, all-active-monitors 4K-only geometry with **no existing scaling choice** now selects 2× GTK. Existing Xfce or TitanOS 1×/2× selection always wins; no change on mixed-resolution/no-display setups. No driver, compositor, resolution or Windows setting is modified.
- Mock 4K/1080p/mixed/invalid/preserved-user-setting cases PASS. Three private real Xfce daemon sessions PASS (4K auto-select, simulated loss and repair, later readback). Real GTK Welcome/Appearance windows report correctly scaled pixels at GDK_SCALE=1 and GDK_SCALE=2 in WSLg runtime tests.
- **Not yet live-accepted:** the next cloud ISO must be rebuilt with this source and tested at a real 3840×2160 guest framebuffer with the dock, top bar, Welcome, applications and font sizes visually checked. Other Stage 5 release/hardware limitations remain.

**Source-only responsive Welcome and cloud 4K diagnostic (21 Nov 2026):** New logical-screen Welcome geometry and single-column compact layout support 1366×768 at 2× without the old hard-coded 680×460 minimum. WSLg GTK1×/2× runtime and 683×384 logical geometry tests passed. Optional cloud ISO smoke workflow accepts 3840×2160 and captures a read-only Xfce GTK scaling preference screenshot, preserving diskless software-rendered QEMU safety. Full cloud 4K boot and guest 2× readback are **pending** the new automated ISO; do not treat mere 4K EDID or source tests as a passing end-to-end result.

## 21 November 2026 — Cloud 4K evidence collection fixed; compact HiDPI GTK source regression passed

The private 4K cloud QEMU run `44890340224` from source checkpoint `cb2c74e` successfully configured QEMU's **3840×2160 framebuffer** and sent a read-only Xfce scale diagnostic. However, the `actions/upload-artifact@v4` step logged **No files were found**, because the source paths live under the hidden `.vm-state/` directory and the action's default is to exclude hidden content. The workflow's overall success is **NOT** 4K UI acceptance. Fixed the same existing `.github/workflows/iso-smoke.yml` to use `include-hidden-files: true` with narrowly scoped screenshot/log paths and `if-no-files-found: error`, preventing false green runs without evidence.

The existing Appearance panel now computes compact width and height from GTK's **logical monitor coordinates** and places all theme/Restore/Motion/Effects/HiDPI controls in a scrollable container on compact 2× screens. In real WSLg GTK runs at GDK_SCALE=1 and 2, tested actual negotiated window size against logical available display, scroller adjustment and button access. **PASS.** Entire `bash tools/run-local-source-qa.sh` also **PASS** with all previous desktop, app, theme and graphical safeguards intact; log: `.vm-state/stage5-compact-full-source-qa.log`.

These changes remain **source-only until GitHub's next unattended ISO build finishes**. A corrected 4K cloud smoke still must upload its framebuffer and guest Xfce scaling screenshot for inspection. No reboot persistence or physical GPU claim; the user's earlier instruction to leave GPU acceleration LAST is unchanged. Stage 5 stays ~75% pending actual new-ISO 4K acceptance.

## 21 Nov 2026 — True 4K mode and 2× readback PASS; standard VGA visual acceptance FAILS

Cloud ISO smoke run `44892320967` booted the existing private ISO `titanos-iso-d6ff09889da6` in a diskless, **software-only QEMU TCG**, with 3840×2160 standard VGA/EDID, 3 GiB RAM and 2 vCPUs. SHA-256 verification and QEMU screenshots succeeded. The guest tty2 read-only command `xfconf-query -c xsettings -p /Gdk/WindowScalingFactor` returned **2** after first login. This independently verifies the new 4K auto-HiDPI preference was actually saved at runtime, not just mocked.

**4K full-desktop visual result failed:** early frame shows correctly proportioned 4K Titan Cosmos wallpaper; middle frame is entirely black, while the late frame shows a top bar, TitanOS Welcome title bar and pointer but **black/unpainted window body, wallpaper and dock**. This TCG/QEMU mode cannot be accepted as a working 4K desktop regardless of its valid 2× Xfce preference. Preserved evidence:
- `docs/evidence/stage5-cloud-4k-standard-vga-wallpaper-20261121.png`
- `docs/evidence/stage5-cloud-4k-standard-vga-black-ui-20261121.png`
- `docs/evidence/stage5-cloud-4k-scale2-readback-20261121.png`

To isolate display transport rather than unsafe GPU acceleration, expanded the existing *disposable cloud-only* smoke workflow with allowlisted **standard VGA versus non-GL Virtio VGA** selection (no GL acceleration, no host disk or driver changes). It will capture actual UI screenshots for both. Also added per-mode concurrency cancellation to avoid wasteful duplicate private GitHub Actions runtime. Non-GL Virtio is only a **diagnostic alternative** until visually verified; do not claim a fix in advance.

The 1080p cloud ISO full-desktop PASS from `44886297434` remains valid. The 4K standard-VGA test is a real Stage 5 blocker, not a basis to raise 75% progress. Source changes in later checkpoint `259be3a` add responsive Appearance at 2×, but that checkpoint's new cloud ISO is still building; these 4K screenshots are from the earlier `d6ff098` image.

## 21 Nov 2026 — 4K non-GL Virtio painting PASS (partial), Release 403, unattended artifact fallback

**4K software-mode comparison:** Disposable GitHub cloud QEMU run `44893226529` loaded private verified ISO `titanos-iso-d6ff09889da6` at a real **3840×2160** framebuffer using non-GL `virtio-vga` in TCG (no GPU/virgl acceleration and no guest disk). Its tty2 Xfce scaling readback is **2×**. Unlike the previously failed standard VGA 4K run, the real dock, Xfce top bar, wallpaper, and branded GTK Welcome window fully painted with readable, proportional buttons/text; evidence: `docs/evidence/stage5-cloud-4k-nongl-virtio-welcome-20261121.png`. This **passes the narrow 4K/2× Welcome rendering criterion** in that software guest, NOT all apps or 4K 60 FPS. The subsequent Files screenshot displayed Xfce Application Finder rather than a Thunar window: Files launch still unverified. The smoke workflow now uses strictly allowlisted guest tty2 launches for actual TitanOS Appearance and Thunar, avoiding the Alt+F2 focus race, pending new run.

**Latest ISO cloud build:** GitHub workflow run `44892125988` successfully built an approx. **1.807 GB** ISO and passed sha256, required packages, boot catalog and graphics-source checks; **publishing failed (GitHub HTTP 403 Resource not accessible by integration)** despite the workflow token reporting `contents: write`. Therefore this newer ISO was NOT available as a private prerelease. Do not say that latest ISO publication succeeded or its GUI was boot-tested.

**Robust no-local-sudo fix (source pending next run):** Existing `.github/workflows/iso-build.yml` now uploads a commit-SHA-pinned **PRIVATE Actions artifact** containing ISO/checksum/package manifest immediately after verification, before attempting optional GitHub prerelease creation. If a prerelease attempt is denied, the verified artifact is retained (seven-day configured retention) and a GitHub warning is shown without falsely marking ISO compilation a failure. Added `scripts/resolve-cloud-artifact.sh` to find only a successful ISO workflow with an exact matching artifact in the current branch's ancestry, and `scripts/fetch-cloud-artifact.sh` to download+checksum+release-check it under user-owned `.vm-state/cloud-releases` without touching the previous local ISO. `scripts/fetch-cloud-iso.sh` and `scripts/smoke-cloud-iso.sh` now prefer a newer verified Actions artifact over an older release. Offline mock-GitHub provenance tests verify ancestor and exact artifact-name requirements. Cloud artifact publication has **not** yet been retested, so no new ISO delivery claim until a workflow succeeds and its artifact is checked.

**Acceptance boundaries:** Real installed-system logged-in preference persistence, all-application/Thunar 4K scaling, advanced native full-window blur/physics, measured full-desktop 4K 60 FPS, and the final GPU-acceleration task remain open. Prior Stage 1–4 alpha milestone results unchanged; Stage 5 remains approximately 75% (25% remaining) pending a full release-grade non-GPU acceptance run. Physical Intel Iris Xe host display is 1920×1080, so 4K tests are guest-framebuffer tests, not a native physical 4K panel. The WSL renderer remains software llvmpipe; driver overrides were tested only per process and not applied to system configuration.

## 21 November — Six themes and real installed-app discovery (source acceptance)

- **Six-theme source**: Original + Obsidian/Aurora/Pearl/Imperial/Cosmos. Original 4K PNG remains byte-identical to `4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d`; unchanged original backup and existing old wallpaper branding are retained pending user's reference video.
- **Theme icon integration**: 232 actually generated theme-specific SVG files with correct optical-size aliases; native GTK icon resolver, GTK style parser, 4K source raster and all six Appearance panel rows passed WSLg GTK runtime tests. Existing icon/app bindings are preserved.
- **Real launcher, not a mock store**: original ten executable-backed Welcome cards plus Gio-discovered visible installed desktop entries with valid native desktop launch actions and searchable categories. GNOME Software/PackageKit remain the store backend; no invented package actions.
- **Safer known-good 4K video**: non-GL Virtio is now preferred by the guest launcher only for explicitly requested 4K without a video override; earlier cloud screenshots verify 2× GTK and desktop painting on this video adapter, but GPU acceleration, full 4K app/frame-pacing and an installed reboot remain unverified.
- **Outstanding:** six-theme parity in a freshly compiled and booted ISO, native 4K all-app visual screenshots, real logged-in persistence through a reboot, advanced compositor features and stable hardware GPU final-gate qualification. Source QA is not production sign-off.

## 21 November 2026 — All six real Xfce preference transactions

The existing `tests/test-real-xfconf-session.py` now invokes the genuine `appearance.py --apply` against a **private real xfconfd daemon**, cycling **Original → Obsidian → Aurora → Pearl → Imperial → Cosmos → Original → Pearl**. Each application asserts the real daemon's icon-theme, XFWM window theme, and screen0/Virtual-1/workspace0 wallpaper Xfconf values against the selected theme definition, as well as the atomically saved current-theme ID. All checks PASS. Two additional isolated D-Bus/daemon processes verify the final Pearl preference, 2× display scaling, reduced motion, shadows and rollback/CSS preservation, including simulated lost-setting repair. No user's Xfce profile is touched. This closes the *six-theme real-settings parity* source/integration criterion but **does not** constitute a logged-in installed TitanOS reboot, physical GPU throughput, or modern window-physics acceptance. Those original Stage 5 gates remain open.

## 21 November 2026 — Hardware rendering path found, but NOT guest GPU acceptance

The new read-only, time-limited `tools/probe-stage5-wslg-gpu.sh` confirms that the Windows laptop's WSLg default Mesa GLX renderer is llvmpipe (**Accelerated: no**), while a process-only `GALLIUM_DRIVER=d3d12 MESA_LOADER_DRIVER_OVERRIDE=d3d12` launch selects **D3D12 (Intel Iris Xe Graphics), Accelerated: yes**. Verified with the same existing glxinfo binary, no persistent GPU settings changes. This is **WSLg developer-host hardware acceleration only**; the installed/booted TitanOS guest still has no independently verified accelerated compositor, measured 4K 60 FPS or safe VirGL integration. Do **not** sign off the Stage 5 hardware GPU gate. Full boundaries and next verification steps: `docs/STAGE5-GPU-EVIDENCE.md`.

## 22 Nov 2026 — Real installed UEFI greeter and repeatable visual acceptance

Actual older installed QCOW2 booted from disposable read-only-preserving overlays to a complete LightDM login screen **twice**, first in **95 sec** (2 vCPU/1536 MiB TCG), then **90 sec** (4 vCPU/2048 MiB TCG). Verified unchanged original Titan wallpaper across 42 background samples (MAE 0), visible login controls, and exact preservation of source art SHA-256. Black and wallpaper-only frames deliberately fail the new screenshot validator. Verified both project QCOW2 and original UEFI NVRAM SHA-256 were unchanged after every VM run. Automated safeguards and evidence are in `docs/STAGE5-INSTALLED-GREETER.md`. No passwords were entered. **This is a greeter-only installed baseline, not a logged-in persistence test of the current six-theme build.** Cloud KVM access probe `44938157577` returned KVM_READY: NO; GPU/fps/window-effects gates remain open.
