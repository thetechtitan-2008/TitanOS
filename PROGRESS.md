# TitanOS / OAS — authoritative progress checkpoint

## 23 November 2026 — complete installed two-boot + Picom + seven-step six-theme sweep PASS

- **FINAL INSTALLED PROFILE ACCEPTANCE PASSED:** [GitHub Actions run 45165804836](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45165804836) booted a **newly provisioned disposable real installed disk** from the exact verified 56f51b5 ISO, authenticated on **two distinct Linux boot IDs** (`cf37e1e4-e927-4de2-b7b5-32a3fc61b97b` followed by `31f6f68f-b6b0-41c9-9cc1-ea3dee35ae20`) and finished the complete source-defined acceptance on the second login. Its workflow `Sign in twice and verify persisted settings` **SUCCESS**, not merely a simulated mock or a boot splash.
- Independently downloaded its completed Actions log ZIP despite GitHub artifact-storage quota; exact second-boot guest markers confirmed: **`QA_PICOM_REBOOT_PERSISTED`**, **`QA_PICOM_XFWM_RESTORED`**, **`QA_PICOM_CRASH_SAFE`**, **`QA_THEME_APPLIED original, obsidian, aurora, pearl, imperial, cosmos, original`**, **`QA_SIX_THEMES_GRAPHICAL_SESSION`**, and **`QA_PERSISTED`**. Thus Pearl/Xfwm/icon/2×/motion persistence, original compositor fallback, forced Picom crash handling, and all six theme settings including return-to-Original **PASS across actual guest power cycle**.
- This resolves the prior false-negative 360-second TCG timeout with a measured **660-second total, 240-second no-progress watchdog** that rejects actual guest stalls and exits. Fake-clock/live-fake-QMP unit tests PASS; local full source QA and independent GitHub source CI both PASSED at `74826a9`. Screenshot `actions/upload-artifact` still hits account quota but is explicitly nonfatal; **the guest verification itself passed**, and the authoritative in-guest serial markers are present in the downloadable Actions logs.
- **Stage 5 software/UI and installed-profile acceptance milestone COMPLETE.** The **original physical-hardware 4K/60+Intel Iris Xe certification is still NOT demonstrable** from the Windows laptop's built-in 1920×1080 panel and software-rendered QEMU. The separately launched exact-ISO 3840×2160 cloud software-emulation test is not physical proof. Preserve the original Stage 5 hardware signoff gate until suitable real hardware is available. No Windows, external SSD or physical partitions were touched.

## 23 November 2026 — installed second boot really persisted Picom; QA was cut short by TCG time budget

- Exact released ISO `56f51b5` installed-profile rerun [45162124378](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45162124378) completed a genuine second boot with a new boot ID and authenticated TitanQA desktop. The **previously opaque timeout is now fully diagnosed** from the QEMU guest's own serial log, saved in the workflow transcript despite GitHub Actions artifact quota exhaustion. Second-boot markers passed **`QA_PICOM_REBOOT_PERSISTED`**, **`QA_PICOM_XFWM_RESTORED`**, and **`QA_PICOM_CRASH_SAFE`** (including SIGKILL recovery), followed by **`QA_THEME_APPLIED original`**, **obsidian**, **aurora**, **pearl**, **imperial**, and **cosmos**. Only the final return to Original and final `QA_PERSISTED` marker were unobserved when the **hard 360-second TCG budget expired**. This is a **real test-runner timeout**, not evidence of an installed Picom crash or missing persisted preferences.
- Updated existing `scripts/qa-persistence-boot.py` with a **660-second total** conditional wait for the final persisted-profile marker, but **fail closed after 240 seconds without new serial output**, on QEMU exit, an explicit `QA_FAILURE`, or the total bound. Earlier greeter and login waits remain unchanged. Corrected the failure-screenshot path to open a **fresh QMP socket**, because exception unwinding closes the old stream (previously produced a `ValueError` instead of evidence).
- Added `tests/test-qa-progress-watchdog.py` with deterministic fake-clock tests for advancing output, a frozen guest, a dead VM, hard overall timeout, plus a fake QMP UNIX-socket interaction to verify that screenshot capture uses a newly connected valid QMP stream. Updated the existing installed-profile provenance guard and wired the new test into the full local source QA suite. **A rerun of the actual installed two-boot job is required before marking the very last return-to-Original/persistence marker PASS.**
- The latest already-verified 56f51b5 ISO does not need to be rebuilt: these changes are **CI harness only**, not `config/` guest contents or ISO build scripts. No physical disks, Windows or external SSD touched. Physical Intel Xe + actual 4K/60 hardware signoff is still separate and unverified.

## 23 November 2026 — current 56f51b5 release recovered, native guest graphics qualifier executed

- The newest successful source-matched Debian ISO `56f51b5a0a4b` (GitHub Actions build `45073068789`, exact rsync patch/sha256 replay CI `45073098596`) is recovered on the user's laptop as `.vm-state/cloud-releases/cloud-56f51b5a0a4b/titanos-amd64.hybrid.iso`. An independently verified previous checksum-matched `85f9053` base was copied, the exact published `titan-update.rsync` applied and the **entire resulting 1.81-GB image passed the official release SHA-256 check**. `scripts/release-check.sh` also passed BIOS and UEFI El Torito entries. Older images remain unchanged.
- **Fresh local live ISO GUI passed:** a disposable diskless KVM guest with 2 GiB RAM and standard VGA rendered the full 1920×1080 Titan Original cinematic wallpaper, dock, panel, branded Welcome and icons. The **strict actual screenshot verifier PASSED**: original wallpaper exterior MAE 0.00, main-window and card palette MAE 0.00/0.00. Real snapshot: `docs/evidence/stage5-56f51b5-live-desktop-1080p-20261123.png`.
- **The new hardware qualifier is actually packaged and launched in the newest ISO:** `Super+A` opened the real TitanOS Software application, showing **61 installed applications** including **TitanOS Graphics Qualification**. Searching for `graphics qualification` returned that genuine GTK app card; opening it launched the shipped read-only, time-bounded fullscreen GTK animation. The 20-second benchmark completed and its terminal reported **virtualization=kvm**, **renderer=llvmpipe** (software only), 1920×1080 guest mode, **p95=33.33 ms** and **56.35%** of frame-clock intervals >25 ms, with **NOT_CERTIFIED** (exit 2) as intended. The VM cannot substitute for a real Intel Xe physical 4K/60 qualification. Evidence: `docs/evidence/stage5-56f51b5-graphics-qualifier-in-software-20261123.png` and `docs/evidence/stage5-56f51b5-graphics-qualifier-result-20261123.png`.
- **Installed-system reboot gate remains separate:** source `56f51b5` cloud QA `45073101415` passed genuine first boot, safe Picom mode toggles and `QA_SEEDED` but timed out on second-boot `QA_PERSISTED`. Follow-up commit `48161e0` records bounded kernel/serial/screenshot diagnostics in the GitHub job log (needed while Actions artifact uploads are quota blocked) and keeps artifact upload errors nonfatal without suppressing actual QA failures. The rerun must be evaluated from its real evidence before claiming two-boot persistence fixed.
- Safety boundary: no Windows/SSD modifications; hardware GPU and **physical** 4K/60 remain unverified. The local preview is an isolated diskless emulator; KVM acceleration applies to guest CPU only. The original Stage 5 hardware signoff must remain open.

## 23 November 2026 — source-matched corrected ISO boots; cloud installed Picom test uncovered restart-limit defect

- Release `titanos-iso-b7a860674617` passed independent GitHub ISO workflow `45070223450`, private release SHA-256 and the replay-tested patch workflow `45070279087`. The **294,898,897-byte** exact update was recovered to `.vm-state/cloud-releases/cloud-b7a860674617/titanos-amd64.hybrid.iso` as a new copy of checksum-verified base `85f905363d4d`; reconstructed ISO SHA-256 and BIOS+UEFI El Torito entries **PASS**. Existing originals remain untouched.
- The new ISO booted a real **1920x1080 diskless two-vCPU KVM guest** with 2 GiB RAM. Captured `.vm-state/stage5-b7a8606-check3.png`: Titan Original wallpaper, dock, panel, GTK Welcome, icons and branding; strict original theme pixel verifier **PASS** with wallpaper error 0 and correctly painted window/card colors. This still does not demonstrate GPU acceleration.
- Exact ISO's additional installed-user profile cloud test `45072025481` passed authenticated greeter and disk provisioning but **failed legitimately** during three rapid Picom starts: initial `enable` then Appearance `smooth` and `reduced` mode. The shipped unit had `StartLimitBurst=2` in 30 seconds, so the third legitimate manual restart triggered `start-limit-hit` (QA failure line 36); this is a production configuration defect, not a user error.
- Source correction: `titanos-picom.service` retains `Restart=no`, full crash rollback, an opt-in state, and bounded systemd protection, but permits **6 starts per 30 seconds** to accommodate legitimate rapid appearance toggles. Updated `tests/test-picom-effects.py` to lock in the minimum safe manual-restart budget. **Must rebuild the ISO and pass the installed-profile flow before accepting the Picom reboot gate.**
- The installed-profile workflow's first failure (missing Actions upload during quota exhaustion) was a test delivery issue, repaired separately via exact-source private-release fallback at `a50649e`; not confused with this second real Picom start-limit failure. Cloud test artifacts may be missing due account quota; logs are the primary evidence.

## 23 November 2026 — strict native graphics qualification ready in source; no false hardware pass

- Confirmed the **actual physical laptop panel is 1920×1080** (1536×864 logical Windows workspace at 125% scaling) and the GPU is **Intel Iris Xe**. There is no 4K physical monitor reported by Windows; native 4K/60 display acceptance is unavailable here.
- Added **read-only user-facing TitanOS Graphics Qualification** via `config/includes.chroot/usr/share/applications/titanos-graphics-qualification.desktop` and `config/includes.chroot/usr/local/share/titanos/qualify-stage5-graphics.py`. The bounded 20-second fullscreen GTK frame-clock workload reports native-vs-VM, OpenGL accelerated renderer, actual XRandR active mode/refresh, connected DRM hardware monitor, Intel PCI GPU, p95 frame interval and >25 ms frame fraction. It fails closed unless the real TitanOS desktop has **all** native 4K/60 prerequisites and a measurable responsive workload; even an all-green result is labelled **CANDIDATE_FOR_PHYSICAL_VISUAL_REVIEW**, not certified scanout/FPS or end-to-end latency. An opt-in 1080p baseline can never count as passing 4K Stage 5. No driver, display, installer, disk or system security change occurs.
- Dedicated source regression `tests/test-stage5-physical-graphics.py` covers fake native success and refusals for WSL, QEMU, llvmpipe, 1080p, 30Hz, missing GPU/DRM, absent timing, missed pacing thresholds, and menu safety. It is wired into the project source QA.
- **Actual WSLg host GTK timing probe** with 8 seconds of fullscreen animation produced 450 tick intervals (median 16.67 ms, p95 33.33 ms, 6% >25 ms), and the gate correctly returned `NOT_CERTIFIED`: WSL is not native TitanOS, actual 4K hardware was absent, and host timing failed the intended 4K performance threshold. These figures must NOT be presented as native TitanOS GPU results.
- Remaining physical acceptance **cannot be finished solely from this Windows/WSL machine** without a native TitanOS boot and suitable physical 4K/60 output. The last built ISO `cf7837a9f8d3` remains software/UI acceptance PASS; this new diagnostics source requires a source-matched ISO build before it is shipped. See `docs/STAGE5-NATIVE-HARDWARE-QUALIFICATION.md`. No Windows/SSD modifications were performed.

## 22 November 2026 — NEW rebuilt ISO recovered and real PackageKit install proven on laptop

- **Correct ISO delivered, verified and booted:** Unattended source-matched build **45024376945** from commit `cf7837a9f8d3` completed successfully and published the private prerelease `titanos-iso-cf7837a9f8d3`. Companion SHA-256-replayed rsync delta workflow **45024428199** also passed. Downloaded the exact 23,209,517-byte patch + signed-off checksum, applied it only to a separate copy of previous verified ISO `85f905363d4d` under `.vm-state/cloud-releases/cloud-cf7837a9f8d3/titanos-amd64.hybrid.iso`, independently passed published `sha256sum -c`, and checked BIOS + UEFI El Torito entries. The old ISO remains unchanged.
- **Actual rebuilt ISO application success:** 1920×1080 diskless KVM guest (standard non-GL VGA, Intel Xe laptop) booted real TitanOS/Xfce, original wallpaper, dock, Welcome and branding. **Super+A opened NEW `TitanOS Software` from the official ISO**, not any temporary script. It listed **60 real installed applications**; in actual guest UI, `galculator` returned one Debian package and `cowsay` returned three local APT package-name matches. Genuine native icon/buttons/search response/close/relaunch proved in independently captured `.vm-state/stage5-new-cf7837a-software-9s.png`, `.vm-state/stage5-cf7837a-software-live-package-search.png`, and `.vm-state/stage5-cf7837a-software-cowsay.png`.
- **PackageKit install END-TO-END PROVEN in this diskless guest:** The GUI prompted for explicit consent, and after acceptance `pkcon` installed real Debian package `cowsay`. On guest tty2, read-only `dpkg -s cowsay` reports `Status: install ok installed`, and **`/usr/games/cowsay TitanOS` ran and printed real ASCII cow output**. This is NOT merely a mocked, staged or local-Windows package test. Captures: `.vm-state/stage5-cf7837a-cowsay-dpkg-status.png` and `.vm-state/stage5-cf7837a-cowsay-running.png`. No installer/physical drives were attached.
- **Real resource-failure root cause identified:** Original **1536 MiB** VM ran out of memory during PackageKit install and lost its graphical session. The guest's `sudo -n journalctl -b -k -p warning` (read-only) shows explicit **Out of memory: Killed process** entries, including session components, followed by LightDM greeter startup; `uptime -p` showed the kernel was not rebooted. Evidence `.vm-state/stage5-cf7837a-kernel-warnings.png` and `.vm-state/stage5-cf7837a-dm-root-journal.png`. This is a measured memory condition, not a proven bad package or GPU driver.
- **Safety-preserving correction:** `scripts/launch-titanos-preview.sh` now defaults to **2048 MiB** (optional explicit allowlist 1536/2048 only), passing through `scripts/test-qemu.sh`'s existing **>=768 MiB WSL host headroom** refusal with no overrides. In a 2-vCPU 2048-MiB latest-ISO replay with only one Software Center instance, the `cowsay` consent/PackageKit transaction completed visibly and the guest **remained on the functional desktop** with modal **`cowsay: PackageKit finished`** and Installed package details. Evidence copied into the tracked project at `docs/evidence/stage5-cf7837a-2gb-packagekit-cowsay-success-20261122.png`. **Independent post-install 65.3-second framebuffer liveness check passed** (1920×1080 captures differed), and `Super+E` subsequently opened the real Thunar GUI alongside the still-running Software Center, as recorded in `docs/evidence/stage5-cf7837a-2gb-postinstall-thunar-20261122.png`. This closes the measured OOM-related session-reset regression for the tested 2-GiB configuration, but does not establish indefinite stability or native GPU performance.
- **Strict scope:** The 2048-MiB setting and PackageKit fix are for the WSL/QEMU **preview**, not a real Windows OS installation or a guarantee that arbitrary low-memory machines will never OOM. A native TitanOS Intel Iris Xe **hardware renderer** and measured physical 4K/60 frame pacing remain **unverified**, so do not sign Stage 5 as 100% hardware accepted. Windows partitions, WSL permissions/drivers, external SSD, old ISO and installed QCOW2 remain untouched.

## 22 November 2026 — TitanOS Software LIVE GUEST proof; quota-safe ISO release pipeline repair

- **Actual TitanOS guest, not WSLg:** booted the previously checksum-verified `85f905363d4d` diskless ISO in a 1920×1080, 1-vCPU KVM test VM. Transferred *only the exact new software_center.py script into the guest's temporary /tmp* over local QEMU NAT (HTTP 200), leaving the signed old ISO and installed drives unchanged. `DISPLAY=:0 python3 /tmp/titanos-software-test.py` **rendered the new dark TitanOS Software desktop UI inside the genuine live OS**, displayed 32 real installed app entries and native icon/actions. Evidence `docs/evidence/stage5-live-guest-temporary-titanos-software-20261122.png`. Guest Alt+F4 closed it and returned cleanly to the unchanged Welcome desktop with advancing clock; this is a stronger guest input-responsiveness result than a static screenshot. `apt-cache search --names-only galculator` on the guest tty2 returned `galculator - scientific calculator` (evidence `docs/evidence/stage5-live-guest-local-apt-lookup-20261122.png`). No PackageKit installation was performed.
- **Precise limit:** the temporary in-memory injection does NOT prove that the new app is included in an official rebuilt ISO or that software installation works. It does establish that the new code runs and exits in the same real TitanOS desktop that previously froze when opening GNOME Software's mandatory data refresh.
- **Build-delivery finding:** GitHub Actions ISO build run `45022529550` completed the Debian 13 build and static image checks successfully, then failed at **actions/upload-artifact v4 due repository artifact STORAGE QUOTA**. The ISO source/compile did not fail, but the workflow job failed before publishing a private release. Repaired `.github/workflows/iso-build.yml` so artifact quota failure is non-fatal only when checksum-verified private GitHub Release publication succeeds; a terminal gate FAILS when both channels fail. Added a source regression `tests/test-iso-delivery-fallback.py`.
- Repaired `.github/workflows/stage5-iso-delta.yml` to download the exact successful ISO from its private Release when Actions artifact storage is exhausted, verify SHA-256, replay the rsync update against a separate old ISO copy, and upload the verified patch to the same private Release (Actions artifact remains optional). This avoids exhausting quota again while preserving the old cached ISO. This is a *delivery workflow*, NOT permission to modify Windows/physical storage. Subsequent successful source-matched ISO build, patch replay, live-new-ISO launch, software install and actual Intel Xe GPU timing remain acceptance gates.

## 22 November 2026 — responsive native GTK TitanOS Software fallback implemented (source)

- The previously observed GNOME Software `Refreshing Data` screen with unresponsive QMP input on both 1 and 2 vCPUs is **not** treated as solved at the guest-kernel/PackageKit level. It can still be launched explicitly for advanced catalog features if its environment is responsive.
- Added `config/includes.chroot/usr/local/share/titanos/software_center.py`: a genuine GTK3 TitanOS-branded application browser. It lists actual installed applications through `Gio.AppInfo.get_all()` at startup; searching Debian package names uses existing `apt-cache search --names-only` locally, asynchronously, with bounded results, escaped searches and no automatic network metadata download. Package installs require a separate user confirmation and delegate to existing PackageKit/`pkcon`; no installs, privileged operations or edits to the Windows host were performed during development.
- Rewired the **existing** software desktop entry, Welcome App Hub's Software tiles and existing `Super+A` shortcut to use the lightweight center; the prior `gnome-software` package and an optional native launch button remain. Original Titan theme and five premium themes, Picom, icons, dock, file manager and other apps were preserved.
- Added `tests/validate-software-center.py` with static checks and live WSLg Gtk3 rendering, real installed Gio app discovery, mocked local package search, safe command validation and no implicit installs; integrated it into both `tools/run-local-source-qa.sh` and the 1×/2× GTK acceptance runner. Updated desktop/launcher tests and `tests/verify-graphics-in-iso.py` so a future ISO cannot silently omit the new center. GTK startup, real discovery of 52 installed application launchers, and 1×/2× scaling have passed on the connected WSLg display. A real offline `galculator` APT name query returned the package and its description; 960×690 GTK screenshots under `docs/evidence/stage5-titanos-software-gtk-*.png` were reviewed. An initial white-row/low-contrast defect was corrected to consistent dark cards with native icons and reverified in a new screenshot. These are source-host displays, not guest hardware or package-install evidence.
- **Evidence boundary:** these are **source/WSLg checks**, not proof that GNOME Software's backend problem is fixed or that actual package installation works in the newest ISO. A fresh cloud ISO must be built and tested before claiming that the new App Store is present in a live TitanOS guest. Hardware GPU/native 4K/60 acceptance and all previously documented Stage 5 release gates remain open.

## 22 November 2026 — GNOME Software freezes local KVM previews; liveness regression added

- Read-only forensic follow-up on the current source-matched `85f905363d4d` live ISO: the prior 2-vCPU KVM preview showed the real GNOME Software window stuck on **Refreshing Data** for many minutes. Its guest clock stopped progressing, multiple independently captured **1920×1080 PNG files had identical SHA-256**, and guest Alt+F4/virtual-terminal/input attempts did not change the image. Two KVM vCPU threads consumed ~77–79% host CPU each; QMP still misleadingly reported `running`. This proves that QMP running and a single successful UI screenshot cannot certify responsiveness.
- Reproduced a **similar no-progress condition with a one-vCPU** standard-VGA KVM session: it booted to an actually painted Titan Original Welcome desktop, and `Super+A` displayed GNOME Software, but the app stayed on **Refreshing Data**; two PNG captures ~36.5 seconds apart had exactly the same SHA-256 `20ffadc3...` and guest Ctrl+Alt+F2 produced no visible change. QEMU CPU consumption approached 80% on the single vCPU. This **invalidates** the hypothesis that simply reducing vCPU count resolves the freeze. The immediate underlying cause (nested KVM/WSL, GNOME Software, PackageKit/network or guest kernel) is **not proven**.
- Both disposable, **diskless** test VMs were closed through QMP, and WSL available memory recovered to ~3.2 GiB. No Windows configuration, physical storage, ISO, graphics drivers, user permissions or installed QCOW2 were changed.
- Host-only OpenGL probe repeated and PASS: default WSLg llvmpipe is unaccelerated, while per-process Mesa D3D12 sees **Intel Iris Xe, Accelerated: yes**. This establishes WSLg developer preview capability **only**, not TitanOS guest GPU acceleration.
- Added `tests/verify-preview-liveness.py`, `tests/test-preview-liveness.py`, and the read-only `scripts/check-preview-liveness.sh` to detect unchanged/repeated QMP frames across a 60–600-second sampling window and reject wrong resolutions/unsafe files. Equal frames produce **SUSPECTED GUEST STALL** rather than a false desktop PASS; different frames are explicitly only evidence of framebuffer changes, **not** GPU FPS or app responsiveness. The helper never restarts, kills, mounts, installs or modifies a VM; it refuses to run without QMP. The unit regressions passed, and the **entire `bash tools/run-local-source-qa.sh` suite passed (exit 0, 159.36 seconds)** with the new tests included. The new checker also reproduced distinct reported results from real 1920×1080 progressing-boot and frozen-GNOME-Software QMP screenshots. No guest ISO/source changes were made.
- Stage 5 **remains unapproved for 100% completion**: Software Center catalog completion is unverified and observed local KVM stalls need diagnosis; real TitanOS GPU acceleration and measured native frame pacing remain unverified. Continue from this evidence; do not repeatedly relabel a software-rendered/host D3D12 screenshot as a physical GPU pass.

## 22 November 2026 — latest ISO *locally* boots and paints at 1080p; black-screen preview default corrected

- **Verified real guest:** checksum-matched newest ISO `85f905363d4d` booted on connected Intel Iris Xe laptop using one vCPU of KVM, 1536 MiB RAM, safe standard VGA and no virtual hard disk. Actual QMP 1920×1080 desktop screenshot `.vm-state/stage5-85f9053-laptop-full-desktop-1080p.png` shows Titan Original black-hole wallpaper, full live GTK Welcome, titlebar, top panel, dock, app icons and original branding. Strict actual screenshot check **PASS**: exterior MAE 0.00, Welcome center MAE 36.84 with 28 changed samples, main window/card palette MAE 0.00/0.00. This is the latest installed-in-memory live ISO, not a source GTK mock or older ISO. The initial splash also rendered "Powered by Abhiram R Ajay".
- **Native guest app launched:** `Super+E` opened the real Thunar file manager; genuine 1920×1080 QMP screenshot `.vm-state/stage5-85f9053-laptop-files-open-1080p.png`. `Super+A` was attempted, but no distinct Software Center window was visible after 12 seconds, so do **not** mark the Software Center shortcut or catalog verified from this attempt.
- **Regression fixed:** on the same laptop, 2-vCPU non-GL Virtio KVM preview remained entirely black at 640×480 for over two minutes despite two boot-menu Enter attempts; a 1-vCPU non-GL standard-VGA guest booted into a complete 1920×1080 desktop. Changed the existing **host preview launcher**, `scripts/launch-titanos-preview.sh`, to default to `std` instead of `virtio`, retaining explicit Virtio opt-in. Updated its guard test and `docs/STAGE5-LOCAL-KVM-BOOT.md`. Guest devices and Windows/external SSD were never changed. This launcher fix does not require rebaking the ISO.
- **Full source acceptance retested after launcher fix:** `bash tools/run-local-source-qa.sh` **PASS (exit 0, 151.79 seconds)** including installer/safety, 409 required graphics assets, all six themes, 272 SVG icon-family checks, 13 Picom safety regressions, actual real xfconf process persistence/recovery, GTK windows at 1×/2×, 4K artwork, live Welcome palette/greeter verifier, 52 real app launchers, and 1080/1440/4K QEMU video-device configurations.
- **Remaining Stage 5 hard gate:** no proof of Intel Xe hardware acceleration **inside TitanOS** or sustained physical-device frame pacing/input latency; QEMU KVM only accelerates guest CPU, the laptop physical panel is 1920×1080/60 Hz, and a 4K software-rendered QEMU screenshot is not a native 4K/60 benchmark. No user-driver/permission/security changes or real installation were made. Stage 5 remains near completion at the alpha software-engineering level, **NOT** signed off as 100% hardware/release-ready. Stage 6 hardware/release qualification remains pending.

### One-command final preview retest (same date, after full source QA)

- `bash scripts/launch-titanos-preview.sh` **selected the correct current ISO automatically**, printed `Previewing verified TitanOS build 85f905363d4d`, and booted the entire **1920×1080 desktop** on the user's laptop with **two KVM vCPUs**, 1536 MiB, standard VGA and **no hard disk**. The full GUI was visible by the 1:28 QMP capture. Saved `.vm-state/stage5-85f9053-default-launcher-2cpu-full-1080p.png`. Strict image validator PASS: original wallpaper exterior MAE 0.00, Welcome center MAE 36.44, changed 27 sampled pixels, window/card palette errors 0.00/0.00. This proves the corrected user-facing launcher works with its actual defaults, rather than only an isolated one-CPU experiment.
- In that verified 2-vCPU guest, `Super+A` **successfully opened the native GNOME Software GUI in dark mode**; screenshot `.vm-state/stage5-85f9053-default-launcher-software-test.png`. The next captured frame after 32 seconds **still said “Refreshing Data,”** so the catalog, individual app installations and update transactions are not claimed. Older 1-vCPU capture had failed to show the window within 12 seconds; the new successful screenshot supersedes that narrower launch observation, not the catalog limitation.
- The graphical preview is left running for the user. It is a disposable live VM, not an installed/native Intel Xe desktop. The source branch includes only safe host preview launcher/test/docs changes; the signed cloud ISO bytes and the user's original themes/apps, Windows installation and external SSD remain unchanged.

## 22 November 2026 — Latest Stage 5 ISO restored to laptop and local GUI checks passed

- On connected DESKTOP-AJV725L, retained the existing ~/my-os feature branch, stage 1–4 work, running preview, installed QCOW2 and Windows/external SSD unmodified. The running QEMU preview PID 395 still uses the older cached 5e0f377edb07 ISO; it was intentionally not interrupted or silently switched.
- Recovered the newest cloud release image 85f905363d4d using the CI-produced rsync update artifact 14750827934 (successful workflow 45013693789), starting from checksum-verified base ISO 5e0f377edb07. Verified the artifact ZIP CRC, replayed the update into an isolated copy and twice verified final SHA-256 **0897353a713a50417769b9e7efb9168569e0bd1e9cdafb8debe0700c967d8531** against the published release manifest. The local verified image is at `.vm-state/cloud-releases/cloud-85f905363d4d/titanos-amd64.hybrid.iso` (1,811,939,328 bytes). `bash scripts/release-check.sh` confirmed both BIOS and UEFI boot entries. The two competing redundant downloads were stopped after verification; incomplete temporary download data has not been promoted.
- Laptop hardware read-only Windows probe: Intel Iris Xe driver 31.0.101.5186, active 1920×1080 at 60 Hz. Existing Debian WSL renderD128 is root:render and the project user is not a member; this does not establish in-guest GPU acceleration. No privileges/drivers or host system settings changed.
- Fresh targeted local checks PASS: 13 optional Picom safety regressions, 272 SVG icon-family checks across all six themes (including Original), serialized refresh-worker runtime. Full real GTK source test suite PASS (normal and 2×): six CSS palettes, 160 original plus 108 icon/asset checks, original and five native 3840×2160 wallpaper renderings, Appearance/Welcome live runtime/theme saving, 52 real app launchers, full-window palette rejection fixtures and actual saved greeter screenshot validation. The new image was not booted locally because the user's existing QEMU session was preserved.
- **Stage 5 remains ~95% alpha engineering, not 100% release-signed**. Remaining gate: a real TitanOS session with Intel Xe hardware rendering and measured physical-device responsiveness/stability; 4K/60 sustained graphics require a suitable 4K display/guest GPU access. The existing 1080p virtual-preview software graphics load is not a substitute for native hardware testing. Stage 1–4 remain alpha complete; Stage 6 is pending.

## 22 November 2026 — Strict 4K wallpaper test passed

On ISO build `45001957193`, run [45007248796](https://github.com/thetechtitan-2008/TitanOS/actions/runs/45007248796) passed both framebuffer checks. At 3840×2160 the sampled desktop pixels matched Imperial and then Titan Original, with mean absolute error 0.00 for each. This closes the pending software-rendered 4K wallpaper check below. Hardware-backed compositor operation and sustained native 4K frame timing still require a GPU-accessible TitanOS session.

## 22 November 2026 — strict 4K false-positive regression eliminated from acceptance harness

- An independent review of actual `45003313046` 3840×2160 QEMU screenshot artifact `14747117613` found **Imperial still rendered the ORIGINAL wallpaper** after the scripted theme command, despite the app-launch workflow succeeding. Original and supposed Imperial screens have identical RGB samples at all exterior checked locations. This is a real Stage 5 rendering gap, not a 4K wallpaper PASS.
- Added `tests/verify-live-4k-wallpaper.py`, which checks 3840×2160 pixel dimensions and matches unoccluded exterior pixels with the **selected** Imperial/Original artwork, and hard-verifies the original wallpaper's locked SHA256. Wired it into the 4K cloud VM after bounded slow software-renderer retries, including a mandatory return-to-Original check and retained failure screenshots + graphical user-bus diagnostics.
- Four independent pixel verifier regressions PASS: pristine Original and Imperial pass, a stale Original pretending to be Imperial fails, a stale Imperial pretending to be Original fails, and an incorrect-resolution frame fails. Source CI `45007226537` PASS; commit `3ad413d`. New strict live 4K cloud run `45007248796` was dispatched against source-matched BIOS/UEFI ISO build `45001957193`, **not accepted until it completes and emits pixel-validation PASS markers**.
- Source-matched 1080p full-theme color and window validation `45003289470`, installed authenticated two-boot crash recovery `45003315859`, and X11 real Picom hide animation frames `45003741281` all PASS. Native TitanOS in-guest hardware graphics, sustained 4K/60 FPS, and physical-device compositing remain unavailable for safe verification; current Stage 5 estimate **~95% alpha engineering, NOT 100% release signoff**. Original art/brand/apps and Windows/external SSD/installed VM untouched.

## 22 November 2026 — latest strict palette ISO and genuine motion animation verification

- **Source-matched corrected ISO build `45001957193` SUCCESS** at commit `85f9053`: complete Debian 13 image, BIOS/UEFI entries, checksum, required packages and 409 source-identical assets. Private published prerelease `titanos-iso-85f905363d4d`. The corrected Welcome root selector and missed-file-event fallback are inside this build; subsequent commits on the feature branch modify tests and documentation only.
- **Existing historical Pearl/Imperial mixed-theme screenshots turned into strict negative regression fixtures**; source CI `45002538915` succeeded, and extra real GTK normal/2× computed card/root/hero RGB tests passed for six palettes. The new visual QEMU sweep `45003289470` checks actual wallpaper **and Welcome root/card colors**, rather than wallpaper-only. Latest QEMU 4K apps `45003313046` and installed two-boot Picom crash/theme check `45003315859` also dispatched for the exact new ISO. **Do not call these pending runs accepted before actual results.**
- **Real Picom 12.5 animated hide frames PASS:** disposable X11 motion workflow `45003741281` captured actual intermediate downward-sliding frames 3, 4 and 5 between visible and hidden states, beyond previously verified X11 shadow/translucency `44997449845` and compositor handoff `44993491518`. This is real compositor pixel motion, not actual native 4K/60 FPS.
- **Read-only user GPU capability probe:** `/dev/dri/renderD128` denied read/open for UID 1000 (`Errno 13`), and `ctypes.util.find_library("EGL")` returned none. `gbm`/`GL`/`vulkan` names existed but aren't proof of working guest hardware rendering. CPU KVM and host WSLg D3D12 are separate from in-guest GPU. No permission/driver changes to host; hardware-backed 4K performance remains unverified.
- The local QEMU PID 395 uses an older, verified KVM 1080p alpha and is intentionally **not replaced or interrupted** until the new ISO download is checksum-verified and the user actively chooses to switch. No Windows, external SSD or existing installed QCOW2 changes. Stage 5 is not represented as 100% hardware-certified.

## 22 November 2026 — stricter full-window visual acceptance closes hidden mixed-theme bug in source

- Latest independent graphical user-bus 1080p sweep `44998105843` **PASS** for seven successive wallpapers, and actual installed two-boot `44999871802` **PASS** including all six XFWM/icon/wallpaper preferences, reversible Picom, crash-safe recovery, 2× persistence. Existing source-matched ISO `606c0b3` passed 4K application and authentic compositor shadow/translucency software tests.
- **Discovered by reviewing actual screenshots, NOT caught by old PASS checks:** Pearl's main Welcome window stayed dark with dark-on-dark headline, and Imperial showed Pearl's white sidebar/cards. The 1080p wallpaper and GTK-body tests were too permissive. Do not certify full coherent themes based on those old successful tests.
- **Corrected existing OS source:** `welcome.py` now uses `window.titan` for the dynamic main background (matching the old rule's CSS specificity), plus a low-rate per-window 2-second theme-state fallback when Gio misses file-renaming events. It shuts down with the window and does not reset user preferences. The real 1×/2× GTK source tests verify exact computed main-window **and** card color across Pearl/Imperial/Cosmos, plus recovery when the monitor is disabled. The stricter 1080p cloud pixel checker now also requires full Welcome window/card palette agreement, with synthetic historical bug regressions.
- **Acceptance gate pending:** rebuild an exact-source ISO and pass the **new strict visual test** through all six themes and back to Original; physically accelerated TitanOS in-guest GPU and sustained native 4K/60fps remain unverified and must never be inferred from software-rendered QEMU or WSLg host D3D12. Stage 5 remains ~95% estimated alpha engineering, not signed off as 100%. No Windows, external SSD or existing local installed QCOW2 changed.

## 22 November 2026 — Source-matched ISO released; installed crash QA, 4K GUI, and Picom visual effects PASS

- Most recent source-matched OS image **commit `606c0b3`**, cloud build `44995531059` success (409 graphics/UI assets parity, BIOS/UEFI entries, required packages, SHA-256). Published PRIVATE GitHub prerelease `titanos-iso-606c0b31bb58`, 1,811,939,328-byte image and checksum. Subsequent commits through `dbadf8d` are only QA scripts/workflows/docs, not changed OS image contents; no need to rebuild the identical ISO.
- Latest actual 3840×2160/2× six-app cloud GUI run **`44996609367` PASS**; artifact `14744134358` visually inspected: TitanOS Appearance, Thunar, Galculator, Ristretto, Parole, Gsimplecal, app icons/dock/panels, Imperial applied and Titan Original wallpaper restored.
- Latest actual two-boot installed guest **`44995557442` PASS**: authenticated `titanqa` both boots, preserved Pearl theme/icons/2×/motion, optional Picom persisted across reboot, Xfwm4 original restored on normal disable, deliberate SIGKILL of Picom recovered compositor and cleared opt-in (`QA_PICOM_CRASH_SAFE`).
- Genuine Picom 12.5 X11 pixels **`44997449845` PASS**: 490/686 exterior near-window samples measurably darkened beyond backdrop opacity; real window translucency visible. This is genuine software compositor rasterization, not blur/minimize frame pacing at native 4K.
- All-six 1080p live Virtio selection sweep `44993304177` PASS once; follow-up repeat using latest ISO `44996606498` FAILED to repaint Obsidian despite CLI success. Guest tty2 likely selected a different Xfconf/D-Bus session than the desktop; **explicit shared graphical user bus** now tested in branch `dbadf8d`, new independent run `44998105843` underway. Do NOT call seven-theme rendering repeatable until this new test passes. `tests/test-cloud-app-smoke.py` and all source/syntax checks PASS.
- Full local source and real GTK suite **PASS** at `606c0b3` (232sec, 1×/2× appearance, six palettes, original wallpaper, 52 native app launcher entries, display guardrails); latest Github source CI `44998081376` PASS. The older local running VM is preserved, no Windows/external SSD/installed QCOW2 changes.
- Stage 1–4 = 100% alpha, **Stage 5 ~95% engineering milestone estimate (NOT signed off)**, Stage 6 0%; 4/6 fully accepted stages, overall alpha estimate `(100+100+100+100+95+0)/6=82.5%`. Native TitanOS guest GPU acceleration, 4K sustained 60 FPS and real-hardware animations/latency remain physically unverified, even if virtual software checks pass; do not claim “Stage 5 100%” without hardware evidence.

## 22 November 2026 — Full six-theme Virtio live sweep PASS; Welcome color-lag source fix

- Strict 1080p non-GL Virtio seven-selection desktop workflow `44993304177` **SUCCEEDED**, independently checked each wallpaper's exterior pixels plus visible real GTK Welcome contents. Passes Original→Obsidian→Aurora→Pearl→Imperial→Cosmos→Original, including Original restoration. All seven actual screenshots from private artifact `14742857895` were visually reviewed; slow TCG needed one extra repaint attempt for some themes. No accelerated GPU or 60-FPS inference.
- The frame review identified Welcome palette colors trailing certain wallpaper changes while the theme CSS user file reloaded. Welcome's scoped `.titan` live CSS provider now outranks stale GTK user-level CSS. A GTK runtime test with deliberately conflicting USER-priority stylesheet verifies the **actual computed card colors** after live Pearl→Imperial→Cosmos saves and no Welcome app restart, for GDK_SCALE=1 and 2. GitHub headless regression added; fresh ISO visual confirmation **pending**.
- The previously failed `44989466301` used standard VGA; non-GL Virtio is now the preferred tested preview adapter. The `9fc2f91` existing Xfdesktop Virtual-1 alias is extra compatibility for screen-name mismatches; no new alias is created in unrelated user profiles.
- Stage 5 remains **~90% estimated alpha engineering** rather than 100%, because the corrected latest source still needs fresh ISO/installed crash QA and **native guest hardware GPU / sustained 4K frame-time & effects testing** are unavailable in the current restricted/TCG setup. Do not enable dangerous VirGL or touch Windows/external drives.

## 22 November 2026 — Crash-safe Picom and original wallpaper alias source corrections

- At `ac1210e`, Picom's systemd `ExecStopPost` handles `SERVICE_RESULT` failures by restoring the saved Xfwm4 compositing preference **and clearing the opt-in marker**, preventing repeated crashes at next login. Normal stop/restart remains user-controlled; 13 Picom regressions and real Picom X11 smoke PASS. Added a disposable installed guest forced-crash test to `scripts/qa-persistence-session.sh`; real installed-guest crash-recovery acceptance is still **pending**, not claimed.
- At `9fc2f91`, `appearance.py` includes the previously existing Xfdesktop `monitorVirtual-1` wallpaper slot when XRandR's current connected monitor name differs (such as standard-VGA `VGA-1`). No alias is created for unrelated profiles. Three isolated regression cases, mocked six-theme tests and real private xfconfd multi-process settings test PASS. **Real new-ISO live wallpaper repaint still unverified**.
- New unattended ISO build `44994731900` and matching installed-profile workflow `44994770322` dispatched. An earlier interim build `44994329420` was superseded/cancelled by CI concurrency and its dependent profile workflow `44994329407` failed without a test guest; this is not evidence that Picom failed runtime acceptance. The earlier non-GL 1080p Virtio six-theme comparison `44993304177` is still in progress at this checkpoint.
- Stage 5 remains **~90% estimated alpha engineering completion** with a strict six-theme live repaint and native guest GPU/performance acceptance still open; stages 1–4 100% alpha, Stage 6 0%. Original theme, apps/branding and established physical/local disks untouched.

## 22 November 2026 — Stage 5 newly verified installed reboot, 4K apps, X11 compositor ownership

- Existing TitanOS source and defaults preserved: original theme plus Obsidian, Aurora, Pearl, Imperial and Cosmos; apps, icons, 4K art and branding unchanged. Stages 1–4 remain 100% alpha scope.
- **Corrected Picom ISO PASS**: GitHub build `44988767529` produced the verified Debian 13 image with Picom 12.5, two effects configurations, and safe Xfwm4 fallback. Earlier build `44986566329` confirmed 409 critical matching ISO source assets and BIOS/UEFI boot catalog.
- **Installed GUI user reboot PASS**: `44988767427` authenticated into a disposable installed TitanOS guest twice; emitted `QA_PICOM_ENABLED`, `QA_PICOM_REDUCED_MOTION`, `QA_PICOM_REBOOT_PERSISTED`, `QA_PICOM_XFWM_RESTORED`, `QA_PERSISTED`. The old 8-second Picom restart timeout was corrected at `b6d67b6` and real installed testing now passes.
- **Real Picom X11 ownership PASS**: `44993491518` verified both standard and motion modes actually hold X11 `_NET_WM_CM_S0` while active and release it after stop; `44988396358` independently passed compositor runtime startup. This tests the compositor, **not** hardware motion frame pacing.
- **4K app rendering PASS at visual scope**: `44988494449`, 3840×2160/2× non-GL Virtio VM. Artifact `14740609438` independently reviewed; visible Appearance, Thunar, Galculator, Ristretto, Parole, Gsimplecal, Welcome/dock/panel and wallpaper. Imperial repainted and original wallpaper restored after a slower software redraw.
- **1080p std-VGA strict all-theme test FAIL**: `44989466301`, screenshot `14741418235`, Obsidian CLI succeeded but framebuffer remained Original for over 100 seconds. 1080p non-GL Virtio comparison run `44993304177` underway; no success claim until result reviewed.
- Read-only WSLg graphics probe: default llvmpipe unaccelerated; per-process D3D12 Intel Iris Xe accelerated. **Host preview only.** TitanOS in-guest hardware GPU acceleration, 4K sustained 60 FPS, physical monitor latency and native animation fidelity are unverified. Never force unsafe VirGL or host driver changes. **Stage 5 ~90% alpha engineering estimate, NOT 100% accepted; Stage 6 0%.**

## 22 November 2026 — Stage 5 independent cloud QA, outstanding performance gates

- Existing TitanOS feature branch `feature/cinematic-wallpapers-and-installer-guard` retains the original theme plus five premium themes and all prior Stage 1–4 work. The Picom-enabled ISO from commit `bc2c728` built successfully in private Actions run `44986566329`: BIOS/UEFI catalog, package manifest, SHA-256 and **409 matched UI files** passed. The Debian package **picom 12.5-1**, both configs and the supervised user service are included in the resulting ISO.
- Independent real Debian 13 X11 compositor smoke run `44988396358` **PASS**: both Picom standard and animated presets started and stayed alive under Xvfb and exited cleanly. This is not a fullscreen GPU or visible minimize-animation performance test.
- Authenticated two-boot installed-profile run `44986632947` **PASS**: QA_SEEDED and QA_PERSISTED observed across separate boot IDs with Pearl/2×/reduced-motion preferences. The later Picom-specific guest run `44988183732` **FAIL** after successfully enabling Picom; `appearance.py`'s default **8-second subprocess timeout** interrupted the motion-mode reload. Fixed with explicit bounded 35-second timeout only for Picom operations at commit `b6d67b6`, with 10 regression tests passing. New ISO build `44988767529` and matching installed-profile run `44988767427` requested; **not yet accepted until both actually succeed**.
- Strict diskless 1080p six-theme VM run `44988055022` **FAIL**: Original rendered correctly, but Obsidian did not visibly repaint across four attempts. Preserved screenshot artifact `14740219125` confirms Obsidian frame is byte-identical to Original. Cannot claim live all-six visual runtime pass; investigate guest CLI result and Xfce refresh latency before signoff.
- The 4K non-GL Virtio installed-app smoke `44988494449` was dispatched and remains unverified until its actual frames/checks complete. WSLg D3D12 acceleration belongs only to the development host, **not** the TitanOS guest. Hardware GPU, measured 4K/60 FPS, real blur/minimize visuals and sustained input latency are still Stage 5 gates. **Stage 5 is NOT 100% complete.** No physical disk, SSD, Windows installation or preexisting installed QCOW2 was modified.

## 22 November 2026 — Stage 5 Picom integration implemented, source/rollback QA PASS; packaged/runtime gate OPEN

- Continued the EXISTING `~/my-os` Debian/Xfce TitanOS branch. Preserved Stage 1–4, six themes (Titan Original + Obsidian/Aurora/Pearl/Imperial/Cosmos), 4K artwork, all known launcher/icon families, boot branding and shortcut definitions. Left running preview guest, Windows disks, external SSD, and established installed QCOW2 unchanged.
- Added Picom 12.5 as an **optional** package: global duplicate autostart disabled; per-user TitanOS Appearance toggle opts in. New user systemd unit supervises the process (Type=simple), saves the original Xfwm4 compositing value, waits for the old compositor to release X11, and restores the original value on stop/failure. Switching off also restores the prior state; it remains off by default. No forced GPU/driver changes.
- Included conservative Xrender blur/shadows and short open/close/minimize animations with separate reduced-motion configuration; fullscreen is excluded. Source configs independently PASS real Debian libconfig syntax parsing; the include-path bug was caught and removed before release.
- Added 9 isolated rollback/startup/unit/packaging safety checks at `tests/test-picom-effects.py` and wired them into local source QA and GitHub Actions. All nine PASS. Full local source QA PASSED including six real xfconf themes, icons, wallpaper rasterization, GTK rendering, QEMU video mode probes and all previously existing feature checks. Native guest Picom effects themselves NOT tested yet.
- **Release gate still open:** this workstation's existing ISO does NOT contain newly changed Picom files until rebuilt and booted. The authorized Desktop Commander command policy blocks privileged rebuilds; do not try to bypass it. GitHub's disposable runner can perform the build after the source is pushed. After packaging, still require real X11 guest compositor toggle, actual blur/minimize visuals, Xfwm4 crash rollback, authenticated reboot persistence and sustained real GPU/4K performance checks. Older llvmpipe QEMU/WSL software rendering is known to be slow; do not call this 100% Stage 5 or production-ready. Stage 6 hardware/release QA also remains.

## 20 November 2026 — STAGE 3 ALPHA GRAPHICS ACCEPTANCE PASSED on newly rebuilt ISO

- The user completed the privileged ISO rebuild following commit `668986d`. **Fresh ISO exists** with an updated SquashFS (2026-11-20 04:21 UTC) and updated SHA-256 manifest. `bash scripts/release-check.sh` **PASSED** with whole-ISO checksum, BIOS and UEFI El Torito entries, required application package manifest, and **all 95 critical graphics/UI files byte-identical** to project source; this explicitly includes the new `xfce4-desktop.xml` and first-login wallpaper logic.
- **LIVE 2560×1440 STAGE 3 VISUAL PASS IN THE NEW ISO:** booted the new ISO in an **isolated, diskless, single-vCPU, 1536 MiB, BIOS/TCG QEMU guest** with std VGA 2560×1440 EDID. The actual Xfce desktop rendered a **full-screen cinematic black-hole TitanOS wallpaper**, custom Titan-Cosmos titlebar/window buttons and sharp icons, centered dock, top panel, and a complete responsive GTK Welcome window together. Genuine 2560×1440 QMP guest screenshot captured at `docs/evidence/stage3-postrebuild-1440p-cinematic-wallpaper-20261120.png`. The earlier fallback Xfce teal wallpaper is **no longer visible**. This is direct visual evidence that the new-image wallpaper fix is effective in this guest.
- **Limit on terminal metrics:** an attempted read-only guest `DISPLAY=:0 xrandr` command was garbled/lost keystrokes under TCG and returned `Can't open display`; **do not claim a fresh-build guest XRandR readback** from that attempt. The framebuffer/screenshot itself is truly 2560×1440; the PREVIOUS ISO independently provided native 2560×1440 guest XRandR confirmation as logged in earlier checkpoints.
- **Stage 3 scope achieved at alpha level:** original visual system, window decorations, dock, readable icons, wallpaper, responsive Welcome pages/GTK crossfades, verified 1080p and new-build 1440p GUI, and 125%/2× GTK source-preview scaling. This is a milestone for the experimental alpha's graphical interface, **not production graphics certification**. Real GPU acceleration, measured animation frame pacing, full-desktop HiDPI, real external monitors, accessibility and reliability are still open for Stage 5 (performance) / Stage 6 (hardware and release testing). GNOME Software/catalog/update behavior remains Stage 4. The first-login GTK4 dark preference is verified **packaged** in the rebuilt ISO, but its real Software Center appearance remains unverified.
- QEMU test was closed cleanly with QMP `quit` and `ps -C qemu-system-x86_64` confirmed **zero guests running**. WSL had transient `Wsl/Service/WSAETIMEDOUT` as in previous large TCG tests but recovered without a forced reset; available memory returned to ~2.9 GiB. Installed TitanOS QCOW2, host Windows disks and USB storage were never attached or modified. Working sources remain under Git, evidence to be committed. The rebuilt ISO remains local (not Git-tracked).
- **Next:** Do not redo Stage 3 graphics work. Address Stage 4 real Software Center catalog/install/update and then Stage 5/6 accelerated hardware compatibility and release QA. If a specific dark-mode app visual discrepancy is observed, fix it as an incremental integration issue rather than erasing the completed Stage 3 visual milestone.


## 20 November 2026 — Stage 3 native 1440p live desktop PASS; newly discovered wallpaper fallback fixed in source

- **Fresh 2560×1440 Xfce desktop observed in the CURRENT SHA-256-verified TitanOS ISO**, using an isolated, DISKLESS BIOS/QEMU software-emulated guest (`TITANOS_VM_VIDEO_RES=2560x1440`, 1536 MiB RAM, 1 vCPU). The real graphical desktop rendered Cosmos window decorations, scalable Welcome UI, top panel and dock, and the mouse cursor at native 2560×1440. A read-only guest-tty2 `DISPLAY=:0 xrandr` **independently confirmed** `Screen 0 ... current 2560 x 1440`, `Virtual-1 connected 2560x1440+0+0`, 2560×1440 at virtual 75.00Hz. Actual QMP screenshot: `docs/evidence/stage3-2560x1440-guest-xrandr-20261120.png`; actual screenshot of graphical screen: `docs/evidence/stage3-1440p-live-wallpaper-regression-20261120.png`. No guest hard disk / installed QCOW2 or physical/USB drive attached. The VM was shut down with QMP `quit`, with `ps -C qemu-system-x86_64` confirming zero guest processes and available memory restored.
- **Visible wallpaper defect on this ISO at 1440p:** graphical Xfce opened with the generic teal/Xfce mouse wallpaper instead of TitanOS cinematic black-hole artwork. Investigation using guest `xfconf-query -c xfce4-desktop -lv` showed that the named-output settings `/backdrop/screen0/monitorVirtual-1/workspace{0,1}/last-image` were **correctly** the TitanOS image, while legacy `/backdrop/screen0/monitor{0,1}/image-path`, `last-image` and `last-single-image` still pointed at desktop-base's default. A temporary live-guest edit of just the `monitor0/last-image` and `image-path` did not visually resolve the fallback, so no one-key quick-fix is claimed.
- **Permanent new-user SOURCE correction:** added a prepopulated `etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml` with the cinematic wallpaper in modern `monitorVirtual-1` workspaces **and** old indexed `monitor0` and `monitor1` image-path/last-image/last-single-image/image-show/image-style settings. Also upgraded `apply-desktop.sh` first-run behavior to write legacy fallback settings for each active XRandR monitor alongside modern keys. This is intended to avoid both the migration/fallback mismatch and startup race, without resetting returning users' wallpaper preferences once the `desktop-v3` marker is present.
- New regression checks: `tests/validate-visual-quality.py` parses the seeded XML and asserts every wallpaper path and image style; `tests/desktop-startup.py` asserts first-login modern + old indexed monitor keys, multiple-monitor support and no later preference overrides; `tests/verify-graphics-in-iso.py` will require **95** critical files (prior 93 plus new XML and changed startup script) to exactly match a future rebuilt ISO. `scripts/vm-guest-readonly.pl` now permits a fixed read-only wallpaper-property query; `scripts/vm-guest-ui-smoke.pl` has only allowlisted disposable guest wallpaper diagnostic commands with more reliable TCG key timing.
- Full `bash tools/run-local-source-qa.sh` **PASS** after the source fix, including GTK parser, 120 icon rasterizations, 16 small-icon resolutions, 47 Xfwm4 window assets, wallpaper multi-output / returning-user safeguards, and four QEMU EDID probes.
- **Status:** Stage 3 graphics feature set is implemented and full desktop/resolution proved at **1920×1080 and 2560×1440 in an isolated VM**. However this specific 1440p ISO shows the wallpaper fallback bug, and the tested source-only fix is NOT inside it. Stage 3 cannot yet be marked 100% packaged/runtime-complete. Run one privileged `sudo bash scripts/rebuild.sh` on the Debian developer distro at a convenient time, then `bash scripts/release-check.sh` and new-ISO 1440p desktop wallpaper verification. Real GPU-accelerated animation frame-rate, multi-monitor and hardware reliability are subsequent Stage 5/6 acceptance, not claims for Stage 3.
- WSL had `Wsl/Service/WSAETIMEDOUT` during the high-RAM software-emulated test on this ~8 GB host, but recovered naturally without an enforced distro reset. No evidence the ISO kernel crashed. No permission/security or user files were modified outside the project.


## 20 November 2026 — Stage 3: new-ISO native 1080p PASS, GTK scaling PASS, dark-mode improvement source-only

- **Latest rebuilt ISO full desktop PASS at native 1920×1080**. Launched the existing checksum-verified ISO (built before this checkpoint's new dark preference) in **isolated, diskless** QEMU BIOS/std VGA/TCG, 1536 MiB and one virtual CPU, with 1920×1080 guest EDID. The actual Xfce desktop rendered a fully readable TitanOS Welcome GTK window, original window decorations and titlebar buttons, top panel, centered dock, icons and cinematic wallpaper simultaneously at full guest framebuffer resolution. Source screenshot: `docs/evidence/stage3-latest-iso-1080p-full-desktop-20261120.png`, an **actual guest QMP capture**, not an illustration or stretched lower-resolution display.
- **Guest-native resolution verified** with a read-only `DISPLAY=:0 xrandr` on its auto-logged-in tty2. `Screen 0 ... current 1920 x 1080`, `Virtual-1 connected 1920x1080+0+0`, selected 1920×1080 at virtual 75.00Hz. Real console capture: `docs/evidence/stage3-latest-iso-1080p-xrandr-20261120.png`.
- **125% text and 2× HiDPI GTK source previews PASS** via the real GTK3 app under WSL: `GDK_DPI_SCALE=1.25` Apps page rendered as 960×680 logical pixels and `GDK_SCALE=2` Welcome rendered as **1600×1000 physical pixels** from an 800×500 logical window. Evidence `docs/evidence/stage3-latest-source-apps-125pct-text-20261120.png` and `stage3-latest-source-welcome-2x-hidpi-20261120.png`. These are **source previews**, not tests of a full 2× Xfce desktop or physical GPU.
- **Native 2560×1440 UNVERIFIED and unavailable in this specific 1080p-EDID VM session**. Guest XRandR advertised modes such as 1920×1440 and 2560×1080, but NOT 2560×1440. A safely allowlisted temporary guest `xrandr --output Virtual-1 --mode 2560x1440` request returned `xrandr: cannot find mode 2560x1440`; guest remained at 1920×1080. Do not force an unsupported mode or describe this as a 1440p pass. The launcher already supports a distinct 2560×1440 preferred EDID on another isolated test; hardware/display acceptance remains pending.
- **GTK4/libadwaita dark consistency source improvement:** first-run-only `apply-desktop.sh` now checks `gsettings writable org.gnome.desktop.interface color-scheme` and requests `prefer-dark` alongside the existing Xfce GTK3 Arc-Dark scheme, without overwriting preferences after the `desktop-v3` marker exists. On the **older current ISO's disposable guest**, ran the exact `gsettings set` and `gsettings get` commands via allowlisted QMP keyboard input; got back `'prefer-dark'`, confirming the preference is valid and writable. Guest proof screenshot: `docs/evidence/stage3-latest-iso-dark-preference-live-20261120.png`. This guest setting only changes the temporary live user's preferences. **The automatic first-run script edit requires another privileged ISO rebuild** before shipping. A dark GNOME Software GUI appearance is not independently verified.
- Source test `tests/validate-window-theme.py` now enforces the safe first-run dark preference; `scripts/vm-guest-ui-smoke.pl` has only allowlisted guest commands for the display/dark-mode checks. No installed QCOW2, host drive or Windows settings were attached or changed. The isolated TCG VM was stopped via QMP `quit`; final `ps -C qemu-system-x86_64` shows **zero** running QEMU guests, with ~3.3 GiB available WSL RAM restored.
- **Stage 3 status: all planned alpha visual features implemented; latest ISO verified at 1920×1080, 125% and 2× GTK source. NOT 100% release-certified.** Pending: rebake new GTK4 preference into a clean ISO; verify actual GTK4 app in dark mode, test 2560×1440 with its own EDID and native HiDPI/full desktop, real accelerated hardware, measured animation smoothness, accessibility and external monitor behavior. Do not claim a production-ready or macOS-equivalent compositor.


## 20 November 2026 — Latest rebuilt Stage 3/4 ISO: LIVE desktop and Apps hub PASS; catalogue/install acceptance OPEN

- Confirmed the current rebuilt ISO passes `bash scripts/release-check.sh`: SHA-256 OK, BIOS and UEFI boot entries present, required package manifest entries present, **93 embedded graphics/UI files byte-for-byte match the source**, including the original 47 Xfwm4 window assets and the actual GTK Applications hub.
- First attempted a diskless BIOS/KVM 1920×1080 new-ISO guest; host WSL timed out during graphics startup. After recovery and safe QEMU cleanup, launched a **second diskless BIOS/TCG guest at default 1280×800**, 1536 MiB RAM, one vCPU. No installed QCOW2 or host/USB/physical drive was attached in either test.
- **Stage 3 new-build live runtime PASS at 1280×800:** the actual Xfce desktop eventually rendered the cinematic black-hole wallpaper, top panel, bottom icon dock, real Welcome GTK window and **NEW Titan-Cosmos Xfwm4 titlebar/button visuals**. The guest's `DISPLAY=:0 xrandr` output independently confirmed **current 1280×800 on Virtual-1 at 74.99 Hz** and also advertised 1920×1080 as an available mode. `ps -eo comm` showed Xorg, xfce4-session, xfwm4, xfce4-panel, Thunar, xfdesktop and related session tools running. The guest Xorg command line was observed on VT7. Welcome UI keyboard navigation successfully switched from Start to the new Applications page, showing Software Center, Files, Browser, Editor, Terminal and App Finder cards in the real live guest.
- **Stage 4 Software Center GUI launch PASS:** from the isolated guest tty2 under the preconfigured user `titan`, launched `DISPLAY=:0 gnome-software`. Returned to Xorg VT7 and visually observed the real GNOME Software application window open on top of the Apps hub with its `Refreshing Data` progress. Saved actual QMP guest screenshot: `docs/evidence/stage4-software-center-guest-launch-20261120.png`.
- **Stage 4 catalogue and installs NOT VERIFIED:** on this single-vCPU TCG guest, GNOME Software remained on `Refreshing Data`; no catalog browser, package installation, update, PackageKit/polkit authorization or network transaction was independently observed. App Store GUI also appeared light-colored, visually inconsistent with the dark TitanOS desktop. Do not claim these are solved or working. Need faster, stable hardware/VM, dependency/network investigation and an explicit install/update smoke test before Stage 4 release signoff.
- **Stage 3 remaining quality gates:** new-window-themes and Apps hub function in the fresh ISO at 1280×800. The previously rebuilt ISO independently passed a full Xfce 1920×1080 runtime desktop test, and this newer ISO passed static checks at the same source level, but **native full 1920×1080/1440p runtime plus animations on the newest ISO are not yet independently certified**. Apple-level frame pacing, GPU acceleration, HiDPI, real-hardware power behavior, accessibility and graphics polish are NOT claimed complete.
- Following evidence capture, stopped the isolated TCG guest with QMP `quit`, and verified `ps -C qemu-system-x86_64` displayed no running VM and WSL had ~3.2 GiB available memory. Installed QCOW2 and ISO unchanged; no package install performed, no host security or device settings altered.
- **Status:** Stage 3 is implemented, packaged and **visually tested** in a fresh live desktop at 1280×800; remaining screen-size/hardware QA outstanding. Stage 4's App Hub and Software Center GUI launch are implemented, packaged and **visually tested**; working software catalogue/transactions remain open. Neither stage should be advertised as **100% release-certified**. Progress and evidence are backed up under Git; do not repeat completed work. The accurate milestone description is **"Stages 3–4 alpha source + ISO features validated; release-quality functionality partially pending."**


## 20 November 2026, after latest privileged rebuild — Stage 3/4 ISO release verification PASS; live GUI signoff BLOCKED by WSL timeout

- User completed the latest privileged `sudo bash scripts/rebuild.sh` workflow. The new ISO, SquashFS and package manifest were modified on 19 November 2026 at around 19:49–20:02 UTC. `bash scripts/release-check.sh` returned PASS: entire ISO SHA-256 checked, BIOS and UEFI boot catalog entries verified, required application packages verified, and **93 critical embedded TitanOS graphics/UI source files** byte-for-byte match the new ISO, including the new 47 custom Xfwm4 window assets, new-user theme configuration and Apps hub.
- Ran **one new diskless BIOS KVM VM** at 1920×1080 using the latest ISO, 1536 MiB RAM and 2 vCPUs; no installed disk/QCOW2 or physical disk attached. Guest reached a 1920×1080 framebuffer, but **did not reach independently observed graphical desktop** before nested WSL reported `Wsl/Service/WSAETIMEDOUT` on later diagnostic calls. This is **not sufficient** to certify live Xfwm4 chrome, App Hub GUI, catalog, app installs, updates, hardware acceleration or animation performance.
- The stalled isolated VM was ended by `wsl --terminate Debian` after Debian's service remained unresponsive. Command returned successful; subsequently verified Debian starts, `ps -C qemu-system-x86_64` lists no QEMU processes, repository is at commit `6c3817f` with a clean worktree, existing ISO preserved and WSL memory restored. No disk or repository files were deleted and no OS install was performed.
- Re-ran `bash tools/validate-gtk-runtime-wsl.sh` against development source, PASS: native GTK3 parser, **120** vector icon rasterizations and **16** compact-icon name resolution tests. The previous source QA and GitHub Actions also PASS.
- **Status interpretation:** Stage 3 and Stage 4 implementation/features are present in the latest built ISO and source/packaging acceptance PASS. However, both stages **remain release-signoff pending** until a stable fresh ISO GUI boot proves the new window theme/Welcome and GNOME Software UI with real package install/update behavior; all full hardware/performance/security checks are out of scope for these two stages.
- **Safest next diagnostics:** avoid repeated nested-KVM boots until WSL VM stability is addressed; use a low-resource software-emulated guest or another machine for independent smoke tests; check the running Xfce session/window decorations and GNOME Software/PackageKit/polkit under a functioning Xorg display. Do not present the 1920×1080 *framebuffer alone* as a successful fresh-ISO desktop check. Preserve source and built ISO; never attach host/USB or installed QCOW2 during tests.


## 20 November 2026 — Stage 3/4 source feature milestone; runtime acceptance still open

- **Stage 3 original premium graphics:** created 47 self-authored Cosmos Xfwm4 window title/border/button assets using `tools/generate-window-theme.py`; added new-user `xfwm4.xml` and first-run theme selection with hardware-safe native Xfwm4 compositor (no unsupported third-party blur). Added refined GTK3 menu/headerbar/selection/scrollbar treatments; upgraded Welcome to adaptive 740–1040px sizing and native 220ms crossfade between pages. GTK parser and 47-asset integrity tests PASS; source-preview screenshot at `docs/evidence/stage3-cosmos-original-window-theme-source-20261120.png`.
- **Stage 4 usable apps:** added a `Applications` page to TitanOS Welcome with 10 real, executable-backed tools (Software Center, Files, Firefox, Editor, Terminal, App Finder, Task Manager, Screenshots, Archive Manager, Settings) and disabled state for missing tools. Added first-run `Super+A` Software Center and `Super+Shift+S` screenshot shortcuts. All 10 executables are present in the actual build-root, and native GTK source preview `docs/evidence/stage4-gtk-apphub-source-1280x800-20261120.png` PASS.
- **Isolated actual-guest KVM smoke:** confirmed KVM works inside WSL and booted the **existing/earlier** ISO into 1920×1080 Xfce without attaching any guest disk. In guest tty2, `gnome-software --version` returned **gnome-software 48.3**, proving the executable and basic runtime libs; GUI launch was attempted but no visible software-center window or app install/update was conclusively observed. Stopped that one KVM guest with QMP `quit` and verified no QEMU process remains.
- **QA:** `bash tools/run-local-source-qa.sh` PASS with new original theme and App Hub tests, GTK3 CSS native parsing, 120 vector icon rasterizations, and all four non-booting display-device checks. GitHub Actions updated to include both new regression suites. `tests/verify-graphics-in-iso.py` expanded to require new-user Xfwm4 config and all 47 Cosmos Xfwm4 PNGs after next rebuild.
- **Not yet packaged:** New Xfwm4 theme, App Hub and animated Welcome source changes were made *after* the most recent ISO build. There is no claim that the currently built ISO or older installed QCOW2 includes them. Remote privileged rebuild execution is blocked; do not bypass access controls. See `docs/STAGE3-STAGE4-CHECKPOINT.md` for exact remaining live-ISO, PackageKit GUI, animation and hardware acceptance gates.
- **Safety:** user host files and installed QCOW2 preserved; no physical/USB drive attached or modified. Work is source-feature complete at this checkpoint but Stage 3/4 release-quality signoff remains open until rebuilt ISO + GUI acceptance.


## 20 November 2026 — fresh rebuilt ISO: static release QA PASS and 1080p live desktop observed

- User completed the privileged `sudo bash scripts/rebuild.sh` workflow. New `titanos-amd64.hybrid.iso` exists (1,781,137,408 bytes; modified 2026-11-19 18:25 UTC). A prior-ISO archive directory was created under `releases/build-20261119T182513Z-hIcThw`; its files were not independently inspected.
- **Cryptographic integrity PASS**: Windows SHA-256 computed across the entire new ISO matches the rebuild's `.sha256` manifest: `fa6209d760e2eefb36fe0a91317b2c996026f18e465032e2292a9be027c85f30`. Native `bash scripts/release-check.sh` also reported `./titanos-amd64.hybrid.iso: OK`.
- **Static release verification PASS**: native release check verified both BIOS and UEFI El Torito entries, all required package-manifest entries, and byte-for-byte matching of **44 critical graphics and UI source files** with their embedded `binary/live/filesystem.squashfs` versions. Manifest includes actual `gnome-software 48.3-2`, `gnome-software-plugin-deb 48.3-2`, `packagekit 1.3.1-1+deb13u1`, `appstream 1.0.5-1`, Xfce, LightDM, and Firefox ESR. These checks verify packaging, **not** real software-store launch/update permissions or hardware performance.
- **Fresh-build runtime screenshot PASS at 1920x1080 framebuffer**: launched the **new** ISO (not previous ISO) in isolated headless, diskless QEMU BIOS/TCG with standard VGA EDID 1920x1080, 1536 MiB RAM and one vCPU. Selected the branded live BIOS boot option, observed the 1920x1080 graphical wallpaper phase, and then captured the **actual Xfce graphical desktop with top panel, bottom dock and TitanOS Welcome GTK window** at 1920x1080. Saved the genuine QMP screenshot to `docs/evidence/stage4-rebuilt-iso-1080p-desktop-20261120.png`. No installed QCOW2 or host/physical/USB disk was attached to the test VM.
- **Outstanding runtime gates**: native guest `xrandr` query for this *new* ISO, actual GNOME Software launch/install/update, 1440p, GPU acceleration, full animation polish, install/reboot, network/hardware/security. WSL intermittently returned `Wsl/Service/WSAETIMEDOUT` while running TCG; do not confuse command-service timeouts with a verified TitanOS application crash. Do not claim production-ready macOS-level quality.
- **Next:** when WSL is responsive, shut down only this diskless QEMU guest using `perl scripts/vm-monitor.pl quit`, verify `ps -C qemu-system-x86_64` shows none; optionally collect a guest-native `DISPLAY=:0 xrandr` result if the guest console remains reachable before quit. Keep previous and new ISOs intact, check `git status`, commit this evidence/checkpoint and push. Do not reset WSL or disconnect VS Code while it may contain unsaved user work.


## 19 November 2026 — VERIFIED live Xfce desktop at native 1920×1080 (older ISO) + Stage 3/4 source polish

- **Major Stage 3 runtime milestone:** Safely launched the already-built, checksum-verified **older** TitanOS ISO as a BIOS, **diskless** QEMU guest, with `TITANOS_VM_ACCEL=tcg`, `TITANOS_VM_RAM_MB=1536`, `TITANOS_VM_CPUS=1`, `TITANOS_VM_VIDEO=std`, `TITANOS_VM_VIDEO_RES=1920x1080`, opt-in `TITANOS_VM_HEADLESS=1`, and opt-in isolated serial logging. QEMU's command line was inspected: only the ISO was attached, **no QCOW2 or host/physical/USB disk**.
- Observed the branded BIOS boot menu, full 1920×1080 Plymouth artwork, a prolonged temporary black frame with mouse cursor, then **the actual Xfce graphical desktop with top panel, custom cinematic wallpaper, bottom dock and actual TitanOS Welcome GTK window all visible together at 1920×1080**. Source evidence: `docs/evidence/stage3-qemu-1080p-desktop-welcome-20261119.png` (actual QMP guest screenshot; NOT synthetic/GTK source preview).
- On the guest's automatically logged-in `titan` tty2, used new **read-only, fixed-command QMP keyboard helper** `scripts/vm-guest-readonly.pl` to issue `DISPLAY=:0 xrandr`. Guest reported `Screen 0 ... current 1920 x 1080`; `Virtual-1 connected 1920x1080+0+0` and **1920×1080 selected at virtual 75 Hz**. Saved the actual console screenshot `docs/evidence/stage3-qemu-1080p-xrandr-20261119.png`. This is **guest-native XRandR resolution proof**, not just a 1080p boot frame or host upscaling.
- QMP control now has constrained `tty2` and `tty7` actions for returning to the graphic session. The new headless mode avoids creating a WSLg QEMU window while retaining real guest display and QMP screenshots. Serial output remained **zero bytes** because ttyS0 logging was not activated inside guest; no serial diagnostic result was claimed.
- TCG was **extremely slow** (minutes before desktop); this is not a normal-performance benchmark, hardware GPU acceleration, real HiDPI or a stable production release. After saving evidence, sent QMP `quit` to **only the diskless test VM**, confirmed no QEMU process remained; installed 24 GiB TitanOS QCOW2, archived images, host disks and Windows settings were not modified.
- Source Stage 3/4 refinement: Debian Software Center now lists actual `gnome-software`, `gnome-software-plugin-deb`, `packagekit`, and `appstream` packages. The original software glyph appears in the new-user dock and in a prominent **Software** card in Welcome → Make it yours, with the existing `shutil.which` gate disabling the card if the executable is absent. This is **NOT** part of the tested older ISO; actual app install/update behavior awaits a new ISO build and network/polkit test. GTK source preview of the revised page passes at 1280×800 and has been reviewed.
- **Release gate accounting:** Native **1920×1080 Xfce desktop on this older ISO: PASS**. Native 2560×1440, actual hardware GPU/HiDPI, the NEW source icons/software-centre on a freshly built ISO, full app tests, animation/compositing quality and production security: **NOT VERIFIED**. Stage 3 premium design signoff remains in progress; do not present the desktop as macOS-level finished or Stage 4 complete.
- Next: run all source QA, commit/push this newer checkpoint, then ask the user to run `sudo bash scripts/rebuild.sh` **themselves** in the Debian developer terminal (remote privileged operations are blocked). Verify the new ISO's checksums/graphics/software metadata and test a fresh diskless 1080p guest before considering the current graphics changes shipped.


## 19 November 2026 — Stage 3 local graphics integration, compact glyphs and source QA PASS

- Remote desktop access restored after Windows PowerShell's `npx.ps1` execution-policy issue; the Windows `npx.cmd` launcher worked. Verified the existing local Git commit `d570fb1` (real GNOME Software desktop integration) and **no running QEMU guest**. Preserved the previously installed 24 GiB QCOW2, its UEFI variables, the prior ISO and checksum and all host/physical disks.
- Fetched separate GitHub draft PR #4 and **merged** its GTK3 dock/panel polish, non-destructive display diagnostics, opt-in QEMU serial capture and Stage 3 diagnostic plan into the local feature branch without force reset or dropping the newer local software-center commit.
- Recovered working local Python 3.13 via `chroot/usr/bin/python3` even though host Debian has no `/usr/bin/python3`. The new `tools/run-local-source-qa.sh` uses a project-ignored QA-only PATH shim instead of changing system packages or execution policy. This runs the genuine source checks, native GTK3 CSS parsing, GTK icon rasterization, test-disk safety guards, build-order stubs and non-booting QEMU EDID checks. **The full local source QA suite passed before the compact icon addition**; the specific new icon tests also passed after it.
- Improved tiny menu/control icons: original 16px and 24px compact SVG variants for the Titan mark, Files, Browser, Terminal, Settings, Editor, App Finder and software center, with precise aliases for the Xfce launchers. The **44px+ dock artwork remains the existing detailed SVGs**, rather than being replaced with icons designed for 16px. Files are reproducibly generated by `tools/generate-compact-icons.py`; theme index resolves size-specific assets in the actual GTK3 runtime.
- Validated 28 generated small SVG assets, passed all 16 native GTK3 resolver assertions for the eight primary icon IDs at 16/24px, and passed 120 existing native GTK3 rasterizations plus the CSS parser. Inspected a real-GTK contact sheet at `docs/evidence/stage3-compact-icons-gtk-review-20261119.png` (nearest-neighbor magnification of native 16/24/44px samples; source QA only). Full `bash tools/run-local-source-qa.sh` now passes after the new icons, including every fixed-size icon resolver check and all four non-booting EDID device probes. Expanded `tests/verify-graphics-in-iso.py` to require **all 28 new icons**, actual new-user GTK CSS, diagnostics script and real software-center launcher to be packaged in future ISOs; `scripts/release-check.sh` now additionally requires Debian GNOME Software and PackageKit in the package manifest.
- **SOURCE-ONLY:** Changes require a later privileged ISO rebuild and fresh clean VM/physical-hardware inspection. The ISO currently dated 19 November 14:54 UTC and the installed Stage 2 QCOW2 do **not** contain the newest software center, new small icons or merged GTK theme by default. Do NOT claim native 1080p Xfce, hardware GPU, 1440p, working application installs or perfect Apple-level graphics before verified tests. The previous 1920x1080 black screen is still an open runtime issue.
- Next: run final `bash tools/run-local-source-qa.sh`, commit and push this checkpoint; compare on-screen small-icon legibility with native 16/24px previews, then test a *diskless* BIOS live guest with cautious CPU/RAM settings and optional serial log only if WSL remains healthy. Make the rebuild/ISO signoff a separate step.


## 19 November 2026 — Stage 3/4 genuine software center source integration and 1080p black-screen diagnosis

- Reconnected to the online Windows/WSL development machine and recovered a clean Git checkpoint at cc32ff0. Confirmed latest recorded Stage 3 real GTK/HiDPI previews and 1080p Plymouth boot screenshot.
- Inspected running diskless QEMU BIOS/TCG guest using QMP: screenshot remained a **uniform black 1920×1080 frame** after the prior branded boot image, without any visible Xfce desktop. This is **NOT** a successful 1080p desktop test. Sent QMP quit and subsequently confirmed no qemu-system process running; did not touch the separately installed 24 GiB QCOW2 or host disks. Do not start an overlapping VM.
- Added a real (not simulated) Software Center path to the **future ISO source**: Debian 13 `gnome-software`, `gnome-software-plugin-deb` and `packagekit` in the desktop package list, a proper `titanos-software.desktop` file targeting `gnome-software`, and a 7th launcher in the new-user Xfce dock reusing the original `titanos-software.svg` art. Added source assertions to the visual-quality test. This is *source-only* until an ISO rebuild; actual network access, installation, update permissions, cache metadata and runtime appearance have NOT been verified.
- The current WSL Debian toolchain unexpectedly lacks `python3` and `/usr/bin/python3` (although earlier checkpoints ran it). Therefore Python-based source tests and real GTK runtime QA could not be rerun in this session; `git diff --check` passes. Check Python availability before the next rebuild; do not claim tests passed.
- Next: restore developer-side test tooling without weakening VM/hardware safety; run visual/assets/GTK tests, validate package dependencies and disk space; then have user rebuild ISO with the privileged script if needed, test new live ISO with isolated diskless VM, confirm genuine Xfce 1080p desktop and actual app-center launch. The known-good installed VM does not update automatically. Stage 3 is NOT signed off and TitanOS remains experimental alpha.


## 19 November 2026 — Stage 3 actual GTK design QA and safe 1080p EDID source support

- Under WSLg, successfully launched **TitanOS's actual GTK3 Welcome source** without QEMU by using bundled GTK3/PyGObject libs and original SVG icon theme. This is more reliable than repeated nested VM hangs for application-layout QA; it does NOT test the full Xfce desktop or native GPU.
- Found and fixed genuinely small, dim Welcome icons from the **1040×720 actual GTK render**: card icons now 54px in tinted icon wells, body text 14px, titles 16px, improved contrast and vertical rhythm. Real GTK screenshots reviewed: `docs/evidence/stage3-gtk-source-welcome-1040x720-20261119.png` and `stage3-gtk-source-personalize-1280x800-20261119.png`.
- Verified **900×610 logical pixel** window still scrolls; installed and live Welcome pages present correct notice and Installer Lab visibility. Verified a real **2× GTK scale, 800×500 logical -> 1600×1000 PNG**, screenshot `docs/evidence/stage3-gtk-source-hidpi-1600x1000-20261119.png`. Source rendering is sharp; this does not establish full-Xfce 1080p, 1440p or hardware GPU quality.
- Added `tools/render-gtk-preview-wsl.sh`, `tools/render-gtk-preview.py`, `tools/validate-gtk-runtime-wsl.sh` and `tests/validate-gtk-icons-runtime.py`. Actual GTK CSS parsing passed for Welcome and Cosmic Canvas. All **120 icon rasterizations** (30 SVGs at 16, 24, 44 and 64px) passed. Added headless GTK/Xvfb icon rasterization CI step (remote CI outcome must still be checked).
- Windows reported Intel Iris Xe at **1920×1080** while guest screenshots from QEMU used 1280×800. Fixed source launchers to accept **opt-in** `TITANOS_VM_VIDEO_RES=1920x1080` or `2560x1440` (VGA or virtio-vga EDID), preserving default auto modes and strict input whitelists. All four QEMU EDID device combinations were accepted in short, **nonbooting and diskless** tests. **Guest XRandR mode availability and actual desktop resolution are not yet verified**.
- `tests/test-vm-launch-guards.py` now tests the mode whitelist; `tests/test-qemu-video-device.sh` checks QEMU accepts EDID properties without launching a guest. Existing installed 24 GiB QCOW2 is untouched, no hardware disk attached. Source-only changes since latest ISO build require a user-run privileged rebuild once final tests pass.
- **Runtime 1080p experiment:** Launched diskless BIOS/TCG guest with 2 GiB RAM, 2 vCPUs, standard VGA, and whitelisted `TITANOS_VM_VIDEO_RES=1920x1080`. QEMU HMP `info qtree` confirmed `edid=true`, `xres=1920`, `yres=1080`, 64 MiB VRAM. The actual QMP screenshot became **1920×1080** and displayed TitanOS's original cosmic Plymouth artwork (evidence `docs/evidence/stage3-qemu-1080p-cinematic-boot-20261119.png`). **This is a boot frame, NOT yet a proof the Xfce desktop, launcher or icons rendered at 1080p**; guest XRandR remains unmeasured.
- Stage 1 and Stage 2 remain signed off from earlier verified evidence. Stage 3 premium **source-app rendering** is considerably stronger and real 2× scaling has been seen, but **whole desktop at native 1080p and 1440p, QEMU stability, full icon appearance in Xfce and real-hardware GPU** still do not meet final visual signoff. Do not declare entire OS production-ready.


## 19 November 2026 — New ISO built and graphics provenance verified

- User ran `sudo bash scripts/rebuild.sh` after Stage 3 icon and UI source changes. Verified freshly rebuilt ISO modification time `2026-11-19 14:54 UTC`, current SHA-256 manifest, and all required BIOS/UEFI El Torito entries + package manifest via `scripts/release-check.sh`. Existing old ISOs are archived in `releases/`.
- Verified the **actual rebuilt squashfs** contains all four new simplified Titan-Cosmos status icons, installed-versus-live Welcome text fix, Noto Sans 11 and slight grayscale font hinting. This is not just a source-code claim.
- Added `tests/verify-graphics-in-iso.py`, a read-only SHA-256 comparison of **13 critical source UI files** against the actual live filesystem inside `binary/live/filesystem.squashfs`. All 13 matched. Extended `scripts/release-check.sh` so future default-ISO checks also verify the packaged graphics, failing closed for missing tools or stale art. Full ISO reproducibility is not yet proven.
- Ran prior local checks: `validate-visual-quality.py`, `validate-assets.py`, `validate-installer-branding.py`, `test-vm-launch-guards.py`, `test-installer-probe.py`, and generated a fresh 30-icon scalable source review.
- Started a **DISKLESS** BIOS QEMU live test with proven `TITANOS_VM_ACCEL=tcg`, `TITANOS_VM_VIDEO=std`, 1536 MiB and one emulated CPU. This guest has **NO physical or virtual hard disk attached**; saved installed `.vm-state/titanos-install-test.qcow2`, blank branding preview QCOW2 and firmware files are not attached. The normal boot entry was selected via QMP; the display reached 1280×800 and showed the cinematic image, followed by a black graphical-transition frame, but **Xfce's panels/dock did not become visible during this test**. After over 8 minutes in TCG, a Ctrl+Alt+F2 guest diagnostic attempt produced `Wsl/Service/WSAETIMEDOUT`; this is **NOT** a passing full-desktop test. QMP later recovered, `perl scripts/vm-monitor.pl quit` successfully stopped only the diskless test guest, and a fresh process listing confirmed no QEMU remained running. Rechecked both project-local QCOW2 files with `qemu-img check`: **no errors**, neither attached during this test. **Do not claim successful native-resolution or icon runtime validation** until a later stable guest test.
- The new SVGs are bundled and correct, but **1080p/1440p/HiDPI are not verified**. QEMU's software graphics and low-resolution screen scaling are still a likely quality bottleneck. Real hardware visuals, app usability, stability and security remain future milestones. Do not claim macOS-equivalent final quality or make physical-disk changes.


## 19 November 2026 — Stage 3 small-icon readability + native graphics VM experiment

- Reopened working branch `feature/cinematic-wallpapers-and-installer-guard` and found newer checkpoint `fb6252f` with all 26 Xfce aliases, hinting and safe `virtio` adapter option already implemented. Verified clean Git and no QEMU running before this session.
- Inspected prior icon sheet `docs/evidence/stage3-icon-family-static-review-20261119.png`: the Xfce launcher icon family is consistent at normal sizes, but tiny status indicators need simpler strokes for 16–24 px.
- Added four **original** 32×32, simplified Titan-Cosmos status SVGs under `scalable/status`: `network-wireless-symbolic`, `audio-volume-high-symbolic`, `audio-volume-muted-symbolic`, `battery-good-symbolic`. Unlike full app badges, these feature uncluttered high-contrast glyphs, suitable for small panel positions. Expanded `tests/validate-visual-quality.py` to validate them; `tools/icon_review.py` now displays **30 SVG source entries**.
- Local checks passed: `validate-visual-quality.py`, `validate-assets.py`, `test-vm-launch-guards.py`, `test-installer-probe.py`, `validate-installer-branding.py`, `rebuild-flow.sh`, `git diff --check`. GTK3 native parser still needs CI.
- Launched new **diskless** BIOS/TCG test (`TITANOS_VM_VIDEO=virtio TITANOS_VM_RAM_MB=2048 TITANOS_VM_CPUS=1 TITANOS_VM_ACCEL=tcg TITANOS_VM_INSTALL_TEST=0`) to assess higher-resolution virtio display. This is the old ISO, and testing it does not apply the source-only icon additions. Do not attach the installed 24 GiB QCOW2, external drives, or host storage.
- **Virtio-video VM result:** the old ISO successfully booted the branded BIOS menu, Plymouth artwork, then the live Xfce desktop under software emulation, but the guest framebuffer screenshot was only **640×480**. Attempts to open the guest terminal and inspect XRandR modes through the QMP keyboard interface encountered intermittent WSL/Service/WSAETIMEDOUT. QMP subsequently recovered and **cleanly quit the diskless VM**. This experiment does **not** prove virtio supports 1080p/1440p on this host. Do not auto-enable it as the default before a native-mode test.
- **Stage 3 is NOT signed off:** actual high-resolution modes 1920×1080/2560×1440, font rendering and icon fidelity on installed/new system remain unverified until native mode screenshots; real hardware GPU/HiDPI still pending. No privileged rebuild has been performed during this session.


## 19 November 2026 — Stage 3 graphical consistency and native-resolution diagnostics

- Continued from clean GitHub checkpoint `6070416` on `feature/cinematic-wallpapers-and-installer-guard` and successfully fast-forwarded the Windows/Debian WSL checkout. Existing installed TitanOS QEMU VM (PID ~3705 at start) is running from the **original** 24 GiB QCOW2; this work does not restart, partition, modify or detach that VM, its UEFI NVRAM, or any physical disk.
- Diagnosed a concrete source of mismatched dock icons: the six Xfce dock .desktop launchers request icon IDs `org.xfce.filemanager`, `org.xfce.webbrowser`, `org.xfce.terminalemulator`, `org.xfce.mousepad` and `org.xfce.settings.manager`, whereas the first Titan-Cosmos icon set only provided `system-file-manager`, `web-browser`, `utilities-terminal`, etc. The theme fell back to Papirus rather than displaying our own matching visual family. Added the correct themed SVG aliases for file manager/Thunar, browser, both terminal IDs, and settings; created original 128-unit Mousepad and App Finder icons.
- Generated `.vm-state/titanos-icon-review.html` with the synced `tools/icon_review.py`. This self-contained Chromium review covers **26** source SVGs at 16, 24, 32, 48, 64 and 128 CSS pixel sizes. A browser screenshot of the first rows is committed as `docs/evidence/stage3-icon-family-static-review-20261119.png`. This is STATIC icon rendering QA only, not proof of applied graphics in the ISO, installed account or hardware GPU.
- Improved new-account Xfce font rasterization by setting xsettings grayscale antialiasing, hinting and `hintslight` explicitly (avoids assumptions about display subpixel order). Expanded `tests/validate-visual-quality.py` to assert exact original alias SVG content, new editor/finder icon viewBoxes and font hints.
- Added **read-only** active-resolution / DPI / XRandR data to existing `diagnose-system.sh`. Did not call `xrandr --output` or set modes. Updated both safe QEMU launch scripts to accept only `TITANOS_VM_VIDEO=std` (existing default) or opt-in `TITANOS_VM_VIDEO=virtio` (experimental DRM/KMS guest adapter); this does **not** imply accelerated 3D. Updated launcher regression checks. The existing running VM retains its proven `-vga std` setting.
- Documented high-resolution/HiDPI acceptance process, exact opt-in test command, and visual source status in `docs/GRAPHICS-QUALITY-BAR.md`. Native 1080p/1440p and HiDPI screenshots are **NOT YET VERIFIED**; final premium visual quality cannot be certified until actual screenshots and physical GPU tests.
- Tests: run source checks including `validate-assets.py`, `validate-visual-quality.py`, installer and VM-launch guards, `desktop-startup.py` and build-flow stubs; GTK3 native CSS parser requires CI package support. New SVGs are source-only pending another user-executed privileged ISO rebuild. The current known-good installed QCOW2 remains untouched.
- Stage 1 complete, Stage 2 installed UEFI login/desktop verified, Stage 3 branded installer and BIOS splash verified. Stage 3 graphical quality/polish **IN PROGRESS**, Stage 4 everyday apps and update support unverified, Stages 5–6 performance/security/hardware release gate pending.


## 19 November 2026 — Stage 3 premium graphics quality requirement and first source polish

- User reviewed the **installed full-screen VM** and explicitly rejected current icon/desktop polish as not yet premium enough, asking for original macOS-level elegance (NOT Apple likeness). **This is now a Stage 3 acceptance requirement before beta**, not an optional afterthought. Do not claim the visual bar is met on the current VM.
- Root causes to investigate: current installed QEMU uses `-vga std`, software TCG, screenshots about 1280×800 and likely full-screen upscaling. This blurs all pixels even when 128-unit custom app SVGs are vector. Quality must be assessed at **native 1920×1080 and 2560×1440** guest output when supported, then genuine HiDPI hardware later, rather than treating scaled-up QEMU as proof of final quality.
- Added `docs/GRAPHICS-QUALITY-BAR.md` with original branded icon design rules, typography/contrast/radii, HiDPI test methodology and screenshot requirements. Future software library gets its own 256-unit original four-tile orbital icon `titanos-software.svg`; **there is no functioning app store yet**, so no fake launcher was added.
- Updated **new-user defaults only**: top panel 40px with 20px icons, dock 62px/44px icons, Noto Sans 11, and less harsh rounded GTK panel/dock styling. Existing `apply-desktop.sh` marker still honours already saved per-user preferences; the Stage 2 installed VM is **not mutated** by these source changes.
- Fixed a visible incorrect Stage 3 branding message in `welcome.py`: detect true live session via `/run/live/medium` or `boot=live`, display installed-system notice for installed sessions, and hide the installer-promoting card in installed system. Adjusted Welcome card/notice spacing and removed unsupported browser-only `letter-spacing` CSS. The installed VM running the previous build still has old messaging until a future **fresh** ISO/install test.
- Added `tests/validate-visual-quality.py` checking live/installed notice detection, scalable original software icon, panel/icon sizing and typography; wired it to CI. Local `validate-visual-quality.py`, `validate-assets.py`, `validate-installer-branding.py`, `test-installer-probe.py`, and `git diff --check` passed.
- The GTK3 native stylesheet parser cannot run in this WSL environment (`/usr/bin/python3` unavailable); **the CI GTK3 job must be checked**, and actual UI appearance remains unverified. No new ISO rebuild or virtual-machine installation was done for these changes. The existing QEMU installed test guest remains running under user control.
- **Next**: review CI, inspect typography and all in-use dock/app icon silhouettes at 16–64 px, validate guest high-res display and scaling with screenshots, rebuild only after graphics QA and source tests, test on a **new isolated VM**, and keep original installed 24 GiB QCOW2 and host disks untouched. Stage 4 can add a legitimate software centre; Stage 5/6 hardware accelerated, performance and real HiDPI validation remain required.


## 19 November 2026 — STAGE 2 INSTALLED DESKTOP SIGN-IN VERIFIED

- User successfully signed in to the **existing** `titanost` account inside the **installed 24 GiB TitanOS QCOW2**, booted in UEFI/TCG with `scripts/test-installed-qemu.sh` and **no ISO or host disk attached**. Unlike earlier attempts, user entered the password personally, without remote credential automation.
- Independently inspected the running QEMU command line, which explicitly attaches only `.vm-state/titanos-install-test.qcow2` as `-drive ... if=virtio`, boot `c`, project-local OVMF variable state, and no `-cdrom`. QMP reports running and KVM disabled (TCG). Verified the **actual installed Xfce graphical session** shows TitanOS Test in panel, cinematic black-hole desktop image, desktop dock and **TitanOS Welcome application launching** after login.
- Saved screenshot `docs/evidence/installed-uefi-signed-in-desktop-20261119.png`. **Stage 2 installation/independent UEFI boot/sign-in/desktop is now VERIFIED.** No installation, formatting or privileged changes were performed during this session.
- **Follow-up UI bug:** TitanOS Welcome displays `You are trying the live edition` even in installed mode. Move to Stage 3 branding polishing. A full terminal/file-manager/network smoke test was not performed from the installed session; these belong in Stage 4 functionality testing. Do not claim network/audio/browser success from this screenshot.
- Existing installed QEMU guest remains running under user control (TCG software emulation); do not stop it unexpectedly. Avoid nested KVM due prior WSL timeouts. Project files remain saved. The user-facing screenshot initially showed only wallpaper while session was loading; later QMP screenshot confirmed the top panel and application window rendered.
- Stage 3 already has verified branded installer plus BIOS/TCG Plymouth splash-to-desktop in the latest rebuilt ISO. UEFI splash/installed Plymouth and full app functionality remain for later stages.


## 19 November 2026 — WSL recovered, Stage 3 Plymouth splash verified on BIOS/TCG

- User executed `wsl --shutdown` in Windows PowerShell; the command returned to a normal prompt. On resuming work, Debian WSL launched normally and had ~3.2 GiB available RAM, with no QEMU VM running. Project branch remained at `01224b5`, existing Stage 2 and Stage 3 QCOW2 files untouched.
- Verified most recent ISO (built 11:23:50 UTC) passes `sha256sum -c titanos-amd64.hybrid.iso.sha256`. The generated `config/binary` now contains `boot=live components quiet splash` as intended by `scripts/configure.sh`; the rebuilt GRUB entry includes `quiet splash` and initramfs includes `usr/share/plymouth/themes/titanos/{titanos.script,titanos.plymouth,cinematic-blackhole.png}`. The generated `config/binary` change is tracked to keep source configuration consistent.
- Avoided recurrent nested KVM freeze by running **diskless** BIOS software-emulated QEMU: `TITANOS_VM_INSTALL_TEST=0 TITANOS_VM_FIRMWARE=bios TITANOS_VM_RAM_MB=1536 TITANOS_VM_CPUS=1 TITANOS_VM_ACCEL=tcg bash scripts/test-qemu.sh`. It passed custom TitanOS BIOS menu, then **visibly displayed the full-screen original cosmic image as the Plymouth splash during boot**. Screenshot `docs/evidence/stage3-plymouth-tcg-fullscreen-cosmos-20261119.png`.
- The same guest **continued through Xfce startup to the graphical desktop**, with the cinematic background and top panel in view. Screenshot `docs/evidence/stage3-tcg-desktop-after-plymouth-20261119.png`. Emulated boot took over five minutes; **this is not a performance benchmark**.
- One intermediate Xfce startup image was still upstream Xfce branding; future Stage 3 desktop polish may replace it. QMP absolute pointer injection in this software-emulated BIOS guest produced `Input handler not found for event type abs`; mouse-click navigation was not tested. This is a remote test-harness limitation, not evidence the desktop is unusable.
- After capturing the screenshots, sent QMP `quit` only to the **diskless guest** (there was no disk image attached). Do not leave it running. Earlier Stage 2 installed QCOW2 and Stage 3 preview QCOW2 remain separate and unchanged.
- **Milestone statuses:** Stage 1 cinematic desktop complete; Stage 2 UEFI installer and independent boot-to-greeter passed, **installed user login not verified**; Stage 3 branded Calamares and live BIOS/UEFI visual tests passed on prior rebuild, **Plymouth BIOS TCG splash-to-desktop now passed on refreshed ISO**. Stage 3 UEFI splash/installed-system Plymouth and long-term reliability remain unverified. Do not claim whole OS complete or physical hardware ready.
- Avoid restarting nested KVM on WSL until stability is diagnosed. Prefer `TITANOS_VM_ACCEL=tcg` for controlled diagnostics and preserve original installed `.vm-state/titanos-install-test.qcow2` and UEFI variables. No Windows disk or external SSD was attached or changed.


## 19 November 2026 — Stage 3 BIOS live-boot compatibility verified

- Rebooted the same checksum-verified newly branded ISO in **BIOS/KVM** with **NO guest hard disk** (`TITANOS_VM_INSTALL_TEST=0`). Observed the actual TitanOS Cosmos BIOS boot menu, then the graphical Xfce desktop with original cinematic-black-hole image and TitanOS Welcome/Orbit Hub. Evidence: `docs/evidence/stage3-bios-branded-boot-menu-20261119.png` and `stage3-bios-live-desktop-20261119.png`.
- Requested guest shutdown via ACPI; the live session showed Xfce shutdown dialog but was slow to exit, so the **diskless guest only** was terminated safely with QMP `quit`. No guest hard disk was attached. Verified no QEMU process remains, and both Stage 2 installed QCOW2 and Stage 3 empty branding preview QCOW2 pass `qemu-img check`.
- **Rebuilt-ISO test matrix:** BIOS live-boot desktop PASS; UEFI live-boot desktop PASS; UEFI branded Calamares welcome and isolated 24 GiB disk selection PASS; independent installed UEFI boot to graphical greeter PASS on the earlier ISO; installed desktop account sign-in PENDING; updated Plymouth splash appearance PENDING. Physical-hardware testing and release stability PENDING.
- Note that `quiet splash` is a *source-only* change made after this ISO; manual privileged rebuild still needed before retesting startup splash. Do not claim Stage 2 login or Stage 3 Plymouth visual success without observing them.


## 19 November 2026 — Stage 3 rebuilt-ISO UEFI runtime verified

- User ran the privileged rebuild. New ISO timestamp `2026-11-19 10:35:10 UTC` and `sha256sum -c titanos-amd64.hybrid.iso.sha256` **PASS**. `bash scripts/release-check.sh` passed: BIOS+UEFI boot catalog and required package manifest. Earlier images archived under `releases/`.
- Inspected `binary/live/filesystem.squashfs` and verified `etc/calamares/settings.conf` selects `branding: titanos`, the branding descriptor says `TitanOS 0.4 Alpha`, and `etc/plymouth/plymouthd.conf` selects `Theme=titanos`. Also inspected the rebuilt live initramfs via `chroot/usr/bin/lsinitramfs`: the 4K image, TitanOS Plymouth script and theme descriptor **are included**. This verifies contents, not a successful displayed splash.
- Safely ACPI-shut-down the prior Stage 2 installed UEFI guest; its original `.vm-state/titanos-install-test.qcow2` passed `qemu-img check` again with **no errors**. Its installed desktop login remains **unverified**: earlier QMP keyboard test left a malformed username, and the password-entry approval action was blocked; no account authentication succeeded.
- Created a *separate*, empty 24 GiB sparse virtual disk `.vm-state/titanos-branding-preview.qcow2` and separate `.vm-state/branding-preview-uefi-vars.fd`. Modified `scripts/test-qemu.sh` to accept only those two **explicitly whitelisted disk basenames** and two **explicitly whitelisted firmware-state basenames**, always under `.vm-state/`, rejecting symlinks, non-QCOW2 and backing files. The original installed QCOW2 and NVRAM were not attached or overwritten during Stage 3.
- **ACTUAL RUNTIME PASSED:** booted the rebuilt ISO into a UEFI/KVM guest with the new preview disk. Observed branded TitanOS UEFI boot menu, cinematic Xfce desktop, Orbit Hub, then **TitanOS Installer (Calamares) in its new TitanOS 0.4 Alpha branding**, cosmic logo and dark sidebar. Screenshots: `docs/evidence/stage3-uefi-branded-boot-menu-20261119.png`, `stage3-titanos-calamares-welcome-20261119.png`. Installer Lab passed its single-disposable-target gate; Calamares displayed only **`/dev/vda` 24 GiB (blank)** on partition-selection screen (screenshot `stage3-titanos-calamares-vda-target-20261119.png`).
- **NO INSTALLATION performed on the preview image.** No installer partition option selected, no `Install` clicked, and no disk writes beyond creating the sparse blank QCOW2/NVRAM. Closed through Xfce shutdown and verified QEMU exited; `qemu-img check .vm-state/titanos-branding-preview.qcow2` returned **No errors**, ~196 KiB allocated.
- **Plymouth runtime status: NOT VISUALLY VERIFIED.** Although theme is present in live initramfs, current ISO was built with `boot=live components quiet`, so cinematic splash did not visibly appear during boot. Changed `scripts/configure.sh` source to include `quiet splash`; **not yet part of the current ISO**, requires a *future user-authorized privileged rebuild* and VM screenshot validation. Do not claim splash works yet; do not deploy the bare image-only script on encrypted disks (no passphrase UI).
- New source regression `tests/test-vm-launch-guards.py` checks the two whitelists and isolated launcher; added to GitHub Actions. Extended `validate-installer-branding.py` to assert live `quiet splash` boot configuration. Local tests `test-vm-launch-guards.py`, `validate-installer-branding.py`, `test-installer-probe.py`, `validate-assets.py`, shell syntax and `git diff --check` passed. Runtime boots of the updated script were independently observed; tests for splash and installed desktop are still pending.
- Remaining Stage 2: manually sign in to verified installed disk and inspect desktop/network; QMP credential-entry control remains blocked until specifically approved. Remaining Stage 3: new rebuild for splash option; test live and installed Plymouth, refine white Calamares main content styling, and verify installed GRUB/boot identity. Existing base distribution is Debian 13; this is a customized **experimental alpha**, not a new kernel.
- No physical disk, USB, Windows partition, or another person's SSD was attached or modified.


## 19 Nov 2026 — Stage 2 sign-in approval and Stage 3 build preflight

- User explicitly authorized continuing; however, remote Desktop Commander rejected test-account credential typing and opened a per-command **Run/Cancel** review. User still must approve that exact action in the panel; generic chat approval does not bypass the client gate. Installed desktop login is therefore **not yet verified**. Existing installed QCOW2 and UEFI firmware state are untouched.
- Critical prebuild issue found and fixed: Debian live-build's `select_includes_chroot()` **rejects simultaneous nonempty** `config/includes.chroot/` and `config/includes.chroot_after_packages/`. The prior Stage 3 source commit `3887a3c` mistakenly populated the latter while the former already existed. Merged **all** TitanOS Calamares and Plymouth branding overlays into `config/includes.chroot/` and removed the conflicting tracked after-packages files; the source regression `tests/validate-installer-branding.py` now fails if either directory is populated simultaneously.
- Local tests passed after fix: `validate-installer-branding.py`, `validate-assets.py`, `test-installer-probe.py`, `rebuild-flow.sh`, and `git diff --check`. Existing ISO and its checksum were previously verified, but it is **not yet rebuilt** with Stage 3 changes; new installer branding is only a source proposal pending runtime verification.
- Never attach real disks, never bypass blocked `sudo` or remote approval, and never reinstall onto the already verified QCOW2. The next ISO rebuild still needs **user-run** `sudo bash scripts/rebuild.sh` in the Debian terminal, then fresh isolated VM testing.
- Remaining Stage 2 gate: approve the dedicated guest login via review panel and verify installed desktop session. Stage 3: rebuild and visually test Calamares/Plymouth/GRUB branding on fresh disposable test VM.


## 19 November 2026 — Step 2 follow-up: installer and boot branding source prepared

- Reconnected at 15:01 IST; working tree initially clean at `9ba0d0d`, installed QCOW2 still present and running as a QEMU UEFI VM. A black screenshot was just display sleep; clicking the top-left corner woke the **same installed LightDM login greeter**. No sign-in attempt was performed because the earlier remote credential-entry action requires explicit Run approval; **installed user desktop login remains unverified**.
- Verified upstream Debian 13's packaged Calamares still has `/etc/calamares/settings.conf` with `branding: debian`. Created a late after-package overlay under `config/includes.chroot_after_packages/etc/calamares/` with **all official install stages retained**, changing only `branding: debian` → `branding: titanos`. Confirmed exactly this one-line difference against the currently shipped root filesystem's settings.
- Added `branding/titanos/branding.desc`, the existing Titan-Cosmos SVG logo, and a QML slideshow using the original 4K cosmic image through a **local file URL**. New installer references TitanOS 0.4 Alpha, GitHub support/issues, and cosmic dark-theme colours; no disk-logic or installer module sequence changes.
- Added experimental `config/includes.chroot_after_packages/usr/share/plymouth/themes/titanos/` boot-splash script/theme/4K image and `etc/plymouth/plymouthd.conf` choosing `Theme=titanos`. This is an *untested source proposal*; no input/passphrase UI in the script, so **never use for encrypted physical disks** until supported and tested. Installed Calamares may override theme during setup; verify on newly installed VM.
- New `tests/validate-installer-branding.py` verifies paths, Calamares branding selection and required stages, SVG validity, local slideshow image, matching source image SHA-256, Plymouth descriptor and selection. Added this check to `.github/workflows/source-checks.yml`; local test passed with bundled Python. Re-ran `test-installer-probe.py`, `validate-assets.py`, `rebuild-flow.sh`, and `git diff --check`; all passed.
- **IMPORTANT:** All branding files are in Git source ONLY. Existing ISO and already installed QCOW2 are untouched; not yet visually tested. A new ISO still requires the human to run `cd ~/my-os && sudo bash scripts/rebuild.sh` with the existing script (which archives/checksums prior ISO before replacing). After that, test branded Calamares without installing, and Plymouth only on a **new disposable test QCOW2**; never overwrite the verified installed QCOW2, host physical drives or another person's SSD.
- Remaining critical tests: explicit approval for guest login check, newly built ISO branding, new installed boot splash and bootloader text, browser HTTPS/connectivity, additional UEFI and BIOS installed boot, security and WSL/kernel-warning diagnosis.


## 19 November 2026 — STAGE 2: UEFI VM INSTALLATION AND INDEPENDENT BOOT VERIFIED

**Scope:** Verified an experimental Debian-derived installation from the TitanOS 0.4 live ISO onto the **sole project-local 24 GiB QCOW2**. This is not yet a hardware-tested or fully TitanOS-branded installer.

- The installer preflight in QEMU UEFI/KVM verified `/dev/vda (24 GiB)`, explicitly disposable. QEMU's default phantom 4 KiB `fd0` originally blocked the gate; tested `-nodefaults` launcher eliminates it, without relaxing the **existing packaged** safety guard. Source also has a separate stricter `fd0` exemption for the **next** rebuilt ISO; regression tests pass.
- Launched Calamares from Orbit Hub → Your system → Installer Lab. Selected Asia/Kolkata, English (US) keyboard, and Calamares's `Erase disk` option **only for** blank `/dev/vda`. Final summary verified target `/dev/vda`, new GPT, 300 MiB EFI FAT32, 20.56 GiB ext4 root and 3.15 GiB swap. No other writable host disk was exposed.
- Created a dedicated test-only installed account (`titanost`) with hostname `titanos-standardpc`; the temporary VM password is **not stored in Git**. It was entered in the guest setup dialog and verified as matching, and remains in an ignored `.vm-state/` file only until the sign-in check can complete.
- Calamares completed successfully, displaying `All done.`; screenshot `docs/evidence/installer-stage2-success-20261119.png`. Installer was closed without auto-restart. Guest was shut down via Xfce's Shutdown dialog after QMP ACPI request.
- After VM exited, `qemu-img check .vm-state/titanos-install-test.qcow2` returned **No errors were found on the image**; QCOW2 is still 24 GiB virtual, about 6.51 GiB allocated, **no backing file**. Preserved project-local `uefi-vars.fd` (OVMF).
- **Independently booted** using `TITANOS_VM_FIRMWARE=uefi TITANOS_VM_RAM_MB=1536 TITANOS_VM_CPUS=1 TITANOS_VM_ACCEL=kvm bash scripts/test-installed-qemu.sh`. This launcher explicitly connects **only** the project-local QCOW2 disk (NO ISO or physical drive). Observed Debian 13 splash followed by functional LightDM graphical username/password greeter with original 4K TitanOS black-hole background. Screenshot `docs/evidence/installed-uefi-login-greeter-20261119.png`.
- **Pending**: authenticate to `titanost`, confirm installed graphical desktop + network/disk tools. The remote tool call to type saved test credentials was blocked twice by the AI client; a Desktop Commander **Run/Cancel review panel** was surfaced for explicit user approval. No workaround attempted; do not claim login test passed. A QEMU installed-disk test VM may remain running while this review is pending.
- **Branding gap:** the Calamares GUI/installed UEFI boot splash still say Debian 13, even though the installed login background has the TitanOS cinematic image. Refine official Calamares/bootloader/plasma branding in **source** before any release; do not claim a fully independent OS implementation.
- Remaining: installed-session login, updates/HTTPS, Wi-Fi/Bluetooth/audio on physical hardware, BIOS installed-boot compatibility, repeat stability tests and kernel/WSL warning. No Windows/USB/roommate disk was touched.
- Evidence also at `docs/evidence/installer-{calamares-welcome,vda-unpartitioned,uefi-vda-layout,final-vda-only-summary,lab-24gib-confirmed}-20261119.png`.


## 19 November 2026 — Stage 2 installation diagnostics (in progress)

- User explicitly approved testing installation on the isolated project-local 24 GiB QCOW2 only. No host disk, physical USB, Windows partition, or roommate SSD is attached.
- Inspected `.vm-state/titanos-install-test.qcow2`: correct format, 24 GiB virtual capacity, roughly 196 KiB allocated, no backing file, no active VM before test. Latest ISO is unchanged from the Stage 1 checksum-verified build.
- Booted live UEFI/KVM guest with just the ISO and project-local QCOW2. Graphical desktop reached. `Installer Lab` **refused to open Calamares** with its multiple-disk warning; this is its intended fail-closed behavior. No disk partitioning was performed.
- Diagnosed the actual guest with `lsblk -o NAME,TYPE,SIZE,MODEL`: `vda` 24 GiB **disk** (target), `fd0` 4 KiB **disk** (QEMU default empty legacy floppy), `sr0` 1.6 GiB **rom** (ISO), and `loop0` live squashfs. The spurious `fd0` caused the false positive; screenshot `docs/evidence/installer-probe-fd0-screenshot-20261119.png`.
- Corrected the source safety check to ignore **only** empty `fd0` of 0–4096 bytes, still reject all other extra disk devices and require one `/dev/vda` of 16–128 GiB inside an accepted QEMU/KVM guest. Added tests for a valid empty floppy, oversized floppy, `fd1`, and a second virtio drive; all installer regression tests passed.
- Added `-nodefaults` **only** to the installer-test QEMU launch path so it does not attach the default ISA floppy. The host explicitly attaches ISO, VGA, e1000 NIC and single `24 GiB` virtio disk, with a separate project-local OVMF firmware state. The rebuilt ISO still contains the old gate logic; test launcher avoids phantom drive until the next user-authorized rebuild includes source fix.
- Safely shut down first UEFI VM. **Next:** test new launch without floppy; visually verify Calamares preflight only reports `/dev/vda`. Do not start write/erase/partition actions until the installer summary is checked. Independently boot installed QCOW2 without ISO before declaring Stage 2 complete.
- Current installer and independent boot status: **NOT YET VERIFIED**. Prior Windows WSL nested KVM timeouts and Debian kernel warning remain.


## 19 November 2026 — STAGE 1 CINEMATIC DESKTOP PASSED (source and VM)

**Milestone scope:** live ISO visual experience, not an installed OS or release certification.

- User manually rebuilt the ISO from the latest reviewed `feature/cinematic-wallpapers-and-installer-guard` branch; ISO modification date `2026-11-19 05:19:14 UTC`. SHA-256 verification and `bash scripts/release-check.sh` PASSED. Verified BIOS/UEFI El Torito entries and required package manifest.
- Independently inspected `binary/live/filesystem.squashfs`: fixed `Cosmic Canvas` stylesheet (`font-weight:700`, no invalid `750`), GdkPixbuf version declaration and new Titan-Cosmos icons are packaged in the current rebuilt image.
- **BIOS/KVM live boot succeeded** in a 1536 MiB, 1-vCPU QEMU guest **without guest hard disk**. Original black-hole wallpaper and native Orbit Hub appeared on the actual first-boot desktop.
- Launched **Cosmic Canvas directly from Orbit Hub**, without any runtime patching; it opened cleanly and showed rendered previews, corrected GTK style and original icons. Clicking **Cosmic Binary** visibly changed the wallpaper. Clicking **Cinematic Singularity** restored the original 4K cinematic wallpaper. Evidence: `docs/evidence/cosmos04-gallery-launch-fixed-20261119.png`, `cosmos04-cosmic-binary-applied-20261119.png`, `cosmos04-cinematic-restored-20261119.png`.
- Shut down BIOS VM cleanly via QMP; launched **UEFI/KVM** separately, same ISO and zero attached guest disks. Original GRUB cosmic boot menu rendered, and default UEFI live boot reached the graphical Xfce desktop with cinematic background and Orbit Hub. Switching user opened the **LightDM greeter with matching original cinematic black-hole image** and login form. Evidence: `docs/evidence/cosmos04-uefi-new-boot-menu-20261119.png`, `cosmos04-uefi-new-desktop-20261119.png`, `cosmos04-uefi-cinematic-greeter-20261119.png`.
- Shut down UEFI VM cleanly via QMP. Both runs use virtual Ethernet only. Neither attached, partitioned, or touched external physical storage.
- **Known remaining caveats:** Debian 6.12 KVM boot still shows intermittent kernel warning/trace at `change_page_attr_set_clr`; boot recovered on this test. Windows WSL service again produced intermittent `Wsl/Service/WSAETIMEDOUT` while nested KVM was active; later commands recovered. These issues are not fixed or declared harmless. The greeter image/form was verified, not account re-authentication.
- Source regression checks passed before rebuild, and corrected GTK application was visually verified at runtime. Actual user-supplied custom image import was not tested end-to-end; only system gallery switching was verified. Physical Wi-Fi/Bluetooth, browser HTTPS, real audio, install-and-reboot, performance and security remain unverified.
- **NEXT: Stage 2 planned, NOT AUTHORIZED FOR EXECUTION YET.** Use only a dedicated, project-local, disposable `24 GiB` QCOW2 to install in an isolated QEMU VM with a single virtual disk. Human must explicitly approve target/partition changes and authenticate inside guest; never attach roommate SSD or any Windows/host physical drive. Verify installed-system independent BIOS/UEFI boot, then future real hardware studies only after a separate safety review.


## 19 November 2026 — local reconciliation / Stage 1

- Reconnected to the Windows/Debian development device and found verified 18 Nov BIOS/LightDM/cinematic desktop screenshot evidence still local. Preserved them under `docs/evidence/cosmos04-cinematic-{first-boot,clean-desktop,login-greeter}-20261118.png`.
- Found 13 GitHub branch commits advanced beyond original local checkout. **Integrated forward from remote instead of force-pushing or overwriting its GTK CSS fix, icon pack, CI configuration and documentation.** Original local commit preserved at `backup/step1-local-20261119`.
- The ISO timestamp 18 Nov 17:41 is checksum verified OK, and the original cinematic-blackhole.png source SHA-256 matches `d56ee8294a70923b196397ead02085f56b8f250e17439029a7aac40dde92cda9`.
- 19 Nov source tests PASS with bundled Python: `tests/validate-assets.py`, `tests/test-installer-probe.py`, `tests/desktop-startup.py`, `tests/rebuild-flow.sh`; `git diff --check` clean. GTK3 CSS loader requires GI runtime; use GitHub Actions to confirm it.
- Added Python cache ignore patterns; do not commit `__pycache__` or generated pyc.
- **Stage 1 not yet signed off:** Rebuild ISO from latest integrated branch via user-executed `sudo bash scripts/rebuild.sh` in Debian VS Code terminal, confirm checksum, test direct Cosmic Canvas launch, wallpaper selection, and matching greeter from the newly built ISO. Do not connect/format physical disks or move to Stage 2 before this runtime test.


## LATEST — Stage 1 cinematic QA: wallpaper & greeter verified; gallery crash fixed in source (18 November 2026)

**This section supersedes older status below. Stage 1 is NOT fully signed off until a new ISO contains the fixed CSS and icons and its gallery is tested.**

- Independently verified the **current** 1.6 GiB TitanOS Alpha 0.4 ISO on the user's Windows/Debian WSL laptop: `sha256sum -c titanos-amd64.hybrid.iso.sha256` returned **OK**. ISO file was dated **2026-11-18 17:41 UTC**.
- Extracted `usr/share/backgrounds/titanos/cinematic-blackhole.png` directly from its `binary/live/filesystem.squashfs`: SHA-256 `d56ee8294a70923b196397ead02085f56b8f250e17439029a7aac40dde92cda9` **exactly matches** the original source 3840×2160 image.
- Confirmed LightDM greeter configuration inside SquashFS points to the same original PNG; confirmed Cosmic Canvas launcher and 0.4 release marker are packaged.
- Booted newest ISO in **BIOS + KVM** with 1536 MiB and 1 vCPU, **NO guest hard drive attached**. Verified actual cosmic BIOS menu, cinematic black-hole desktop background and GTK Orbit Hub on first login.
- Inside Orbit Hub, clicking Cosmic Canvas **initially failed**. Reproduced traceback by running the source inside a guest terminal: `Gtk.CssProvider.load_from_data` raised a `GLib.Error` due to GTK3 rejecting `font-weight: 750`.
- Demonstrated temporary **read-only runtime correction in the VM** by executing the packaged app through `sed 's/750/700/' ... | python3 -` without modifying the ISO. Gallery launched successfully and rendered PNG previews for Cinematic Singularity, Cosmic Binary, Accretion Disk and Warped Horizons. Clicking Cosmic Binary changed the wallpaper; clicking Cinematic Singularity restored the original black-hole wallpaper. Clicking `Import my own image` opened GTK's image file chooser. Actual image import was not completed.
- Switched from Xfce's user menu to the **LightDM login greeter**, which visually displayed the same original 4K cosmic artwork with a login form. User/password reauthentication was **not** confirmed in this test.
- Local evidence: `docs/evidence/cosmos04-cinematic-first-boot-20261118.png`, `cosmos04-cinematic-clean-desktop-20261118.png`, and `cosmos04-cinematic-login-greeter-20261118.png`. These were saved on the development computer **but not pushed to GitHub** before the remote device stopped responding.
- Stopped QEMU **cleanly through QMP**. There was no virtual installation disk attached; Windows disks and roommate external SSD were not touched.
- Added real source fixes to PR #3: valid `font-weight: 700`, defensive GTK styling fallback to prevent a single CSS error from crashing Cosmic Canvas, explicit GTK/GdkPixbuf introspection versions, and **seven additional original Titan Cosmos icons** (help, appearance, wallpaper, display, audio, Wi-Fi and performance).
- Added a new GitHub Actions headless GTK3 CSS parser test; latest commit passed automated checks. See `https://github.com/thetechtitan-2008/TitanOS/pull/3`. This test detects CSS errors but does not replace GUI runtime verification.
- Remote Desktop Commander later stopped responding (last seen several minutes prior). Some local `edit_block` calls were still pending and local image evidence / uncommitted changes might exist. The assistant therefore saved verified source corrections through GitHub instead. **Do not blindly `git pull` or `git reset` locally until reviewing `git status` and `git diff` after reconnecting**, then reconcile GitHub PR #3 with any local edits.
- The currently bootable ISO **still includes the failing CSS**; a source-only PR does not update a previously built ISO. Do not claim full Stage 1 is completed before one further locally authorized build and fresh gallery launch.

### Exact remaining Stage 1 acceptance
1. Reconnect Desktop Commander / reopen VS Code Debian WSL. Review local changes and reconcile with GitHub `feature/cinematic-wallpapers-and-installer-guard` safely. Preserve existing ISO, archives and evidence.
2. Verify GitHub CI on PR #3, use the reviewed source including the CSS fix and icon pack. Run `bash tests/rebuild-flow.sh`, `bash scripts/verify-packages.sh` if dependencies changed.
3. In the owner's **own** Debian terminal (privileged root actions cannot be invoked remotely), and only with no VM/build active: `cd ~/my-os && sudo bash scripts/rebuild.sh`.
4. Check new ISO checksum, boot BIOS+UEFI, inspect 4K cinematic desktop and LightDM greeter, launch Cosmic Canvas **directly from Orbit Hub**, test changing wallpapers without command-line patching, ensure the additional icons render. Preserve the previous ISO.
5. Only once successful: mark Stage 1 complete and proceed to **Stage 2: experimental Calamares installation to disposable project-local QCOW2**, requiring human confirmation of all privileged partition/installer actions. Never use a physical SSD for this experiment.

## MOST RECENT CHECKPOINT — wallpaper import verified, new ISO predates artwork (18 Nov 2026)

- User confirmed saving the generated cinematic wallpaper and running previously advised manual commands.
- Verified Windows file `C:\\Users\\HP\\Downloads\\cinematic-blackhole.png`: 7,324,894 bytes, valid RGB PNG, **3840×2160**. Project source did NOT initially contain the file despite a later successful root ISO rebuild.
- Verified `titanos-amd64.hybrid.iso` timestamp **2026-11-18 14:08 UTC**, roughly 1.6 GiB, and `sha256sum -c titanos-amd64.hybrid.iso.sha256` **OK**. The current `chroot/usr/share/backgrounds/titanos/` tree contained NASA images and `nebula.svg`, but **NOT** `cinematic-blackhole.png`: the current ISO cannot display the user's exact original image as the default.
- Assistant imported the actual downloaded image into `config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png` via nonprivileged project script. Verified file signature and SHA-256 `d56ee8294a70923b196397ead02085f56b8f250e17439029a7aac40dde92cda9`; set standard nonexecutable file permissions.
- The Xfce first-login default already prefers that path when present. Updated LightDM greeter's next-build background to the same original image; fixed wallpaper-import script to use mode 0644. Source documents updated with exact status.
- This artwork needs **ONE further user-authorized privileged ISO rebuild**, after the source commit is saved. Do not claim it is in the currently bootable ISO or that a graphical check has passed.
- No active QEMU VM or build was running at the start of this check. Windows/roommate's disks remain untouched. Source work is on isolated `feature/cinematic-wallpapers-and-installer-guard`, main retains last proven 0.4 runtime milestone.
- GitHub automated Python/GTK source checks previously passed; re-run after pushing the PNG and greeter change. The Debian WSL host does not provide `python3` itself, so use GitHub CI for those static regressions instead of claiming local Python tests passed.
- Outstanding release blockers remain: independent installer-to-project-local-QCOW2 boot, host WSL timeout behavior under nested KVM, real Wi-Fi and Bluetooth on the physical laptop, audio and Firefox HTTPS performance. Do not erase or flash roommate SSD.

### Next minimal handoff
1. Commit the imported original PNG plus greeter changes to the feature branch; verify GitHub CI.
2. When the user is at VS Code Debian terminal, with no VM or build running: `cd ~/my-os && sudo bash scripts/rebuild.sh`. This archives the previous verified ISO and builds new source that now includes the saved original artwork. Never run this privilege-requiring command through blocked remote automation.
3. Assistant verifies SHA-256 and BIOS/UEFI live boots; checks the real black-hole wallpaper, greeter, Cosmic Canvas and no-disk Installer Lab.
4. Later arrange a carefully authorized Calamares install to the **project-local disposable QCOW2**, then independently boot it. No physical disk installation is approved.

## Newest source work — cinematic wallpapers, safer installer and live credentials (18 Nov 2026)

**Read this first. This section overrides older next-step instructions below.**

- The user reported a PolicyKit/installer login dialog for the live account `titan` and complained the previous vector wallpaper was not as dramatic as an earlier illustration.
- Verified the **exact Debian Live user-setup component shipped in `chroot/usr/lib/live/config/0030-user-setup`** explicitly states the default live password is `live`. This is not the user's Windows PIN or WSL developer password. Incorrect credential dialogs may still require separate keyboard/layout or PolicyKit investigation; do not bypass authentication.
- Generated an original high-detail cinematic black-hole/nebula PNG in the current ChatGPT conversation. It is in the ChatGPT working sandbox, **not** installed in the user's Windows/WSL project or current ISO. It must be locally downloaded and imported by the file owner; see `docs/COSMIC-WALLPAPERS.md`.
- Created isolated branch `feature/cinematic-wallpapers-and-installer-guard`, leaving last verified `main` at `f3e4267` and checksum-verified Alpha 0.4 ISO unmodified. The current ISO SHA256 remains `f70f62d0ec50af677a7af10b3ce6ced5ab8dddf15b77d7b84e513503e4734443`.
- Added three licensed/attributed, 1920×1080 NASA Goddard black-hole visualizations to the next build's wallpaper gallery, alongside the original `nebula.svg`. The **source** default is `nasa-binary-cosmos.png` until original generated `cinematic-blackhole.png` is imported; original generated art takes precedence if present at build time. LightDM source default uses the included NASA image.
- Added native GTK3 **Cosmic Canvas**, with image previews, an offline wallpaper selector and owner-selected PNG/JPEG/WebP/SVG import to `~/.local/share/titanos/wallpapers`. It modifies only the running user's Xfce desktop settings and uses no continuous GPU wallpaper animation.
- Added `scripts/import-cinematic-wallpaper.sh` to safely copy an explicitly selected genuine PNG into the source tree for future builds. **This command does not affect the existing ISO or Windows disks.**
- Added native GTK3 **Installer Lab** that offers Calamares only after a read-only safety probe sees a QEMU/KVM virtual guest with exactly **one /dev/vda disk, 16–128 GiB**; refuses non-VMs and extra disks. It does not elevate or write partitions itself; Calamares independently requests human authentication and target confirmation. Regression mocks include non-VM, unexpected disk, extra disk and malformed output.
- Updated Orbit Hub with Cosmic Canvas and Installer Lab shortcuts; added original gallery icon, corrected on-disk desktop guide (live password, Wi-Fi virtualization limitation, experimental installer), attribution docs and GitHub source checks.
- None of these **new source features** is in the last verified ISO yet. No root build was performed through remote tools, no Calamares installation occurred, and **no external SSD or Windows partition was touched**.
- GitHub source CI **passed** for branch commit `328a107`, including static Python syntax, mocked installer-disk safety, wallpaper startup regression and shell tests. Draft PR #3: https://github.com/thetechtitan-2008/TitanOS/pull/3. It remains separate from `main` until a new ISO is runtime-tested.
- Tried a nonprivileged **Firefox HTTPS smoke test** inside the *existing* 0.4 BIOS/KVM live VM with no guest disk. Reached Orbit Hub and clicked “Explore the web,” but before an HTTPS page could be verified, Windows WSL returned `Wsl/Service/WSAETIMEDOUT` on another WSL command. **Browser launch, DNS and actual HTTPS navigation remain UNVERIFIED** for this specific test; do not label them passing.
- Safely terminated **Debian WSL only** after source was committed and no builds were active. The termination completed successfully; Debian then returned to a working CLI, clean Git branch, ISO intact and **no QEMU process**. Windows was not rebooted; no host security settings or disks changed.
- Remaining: human-authorized rebuild after importing the original generated PNG, BIOS/UEFI graphic regression for new source, actual installer-to-QCOW2 and boot-from-disk, audio/Firefox HTTPS and physical wireless testing, memory/performance tuning and WSL stability.
- **No background agent remains active after this chat response.** The work done in this response is immediate and checkpointed; no later automatic completion is promised.

### Next actions when returning to the laptop
1. Review source branch / PR and CI. Source files, not working ISO, are the subject of these changes.
2. Download the original generated PNG from ChatGPT; import it with `bash scripts/import-cinematic-wallpaper.sh <real PNG path>` or copy it into `config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png`. Do not assume the generated picture is already on the laptop.
3. When no QEMU VM is active and the source is reviewed, manually authorize `sudo bash scripts/rebuild.sh` in the Debian WSL terminal; remote security policy blocks root builds.
4. Verify ISO checksum and boot menus; launch Cosmic Canvas and test wallpaper import/selector; confirm Installer Lab refuses a guest with no disk.
5. Later, inside a QEMU VM with only the isolated project-local QCOW2 and human approval, authenticate as `titan` with default live password `live`, explicitly inspect the selected install target and conduct an installer test. Do **not** connect roommate's external SSD during that test.
6. Save install evidence and test independent boot via `scripts/test-installed-qemu.sh`. Don't declare release-readiness until all acceptance criteria pass.

## LATEST VERIFIED — Cosmos 0.4 development ISO runtime testing (18 Nov 2026)

**This section supersedes all older directions to rebuild or re-test boot menus.**

- The user completed the root-authorized source rebuild in the VS Code Debian WSL terminal: `~/my-os/titanos-amd64.hybrid.iso`, 1.6 GiB, ISO file timestamp 2026-11-18 11:56 (Debian system clock). The latest screenshot showed a successful live-build and checksum.
- The agent independently executed `bash scripts/release-check.sh` after build: ISO SHA-256 verification **OK**, El Torito **BIOS and UEFI** boot records present, and expected package manifest entries verified.
- Booted the **current 0.4 ISO** in BIOS + KVM (1536 MB, 1 vCPU, **no guest hard disk**) and saw original **TitanOS COSMOS** splash, custom BIOS boot entries, and successful **graphical desktop** with wallpaper and working GTK welcome hub identifying `TitanOS 0.4 Alpha (development)`. Evidence: `docs/evidence/cosmos04-bios-boot-menu-20261118.png` and `cosmos04-bios-desktop-20261118.png`.
- Tested Orbit Hub **Wi-Fi and internet** launcher inside BIOS guest. With only QEMU virtual Ethernet, the new informational dialog **“No Wi-Fi adapter found in this session”** rendered correctly and explained why nearby networks cannot appear in QEMU. Evidence `docs/evidence/cosmos04-wifi-dialog-20261118.png`. This does **not** establish physical Wi-Fi support.
- Stopped the BIOS VM via QMP and booted the **same current ISO** in OVMF **UEFI + KVM** (1536 MB, 1 vCPU, **no guest hard disk**). The GRUB menu displayed the custom TitanOS cosmic image and themed heading; selecting the normal live entry successfully reached the 0.4 **graphical desktop and welcome hub**. Evidence `docs/evidence/cosmos04-uefi-grub-menu-20261118.png` and `cosmos04-uefi-desktop-20261118.png`.
- Both BIOS and UEFI boots continued after the previously observed **kernel module-loading warning/trace**; do **not** claim the underlying issue is fixed. Investigate relevant Debian kernel regression and repeated stability.
- The UEFI GRUB dynamically generated live entry text still says **“Live system (amd64)”**, whereas BIOS uses “Start TitanOS Cosmos Live”. Consider adjusting future source, but do not jeopardize working boot entries.
- The active 0.4 ISO is **not installed on any disk**. Calamares and installed-system boot, HTTPS browser, audio, physical Realtek Wi-Fi/Bluetooth, and SSD/USB hardware validation remain unfinished. The roommate’s external SSD was not connected or written.
- New BIOS/UEFI screenshots are staged for Git checkpoint; working ISO and previous archives remain on D:. The source branch is `feature/hardware-ux-and-installer-entry`; next step is reviewed merge into main once CI passes, not another immediate rebuild.

### Current priority order
1. Preserve and cite 0.4 boot/desktop screenshots and SHA-verified ISO; do not overwrite by rebuilding without a concrete change.
2. Safely verify browser HTTPS and audio using virtual test devices, or a more stable non-WSL VM if nested KVM timeouts recur.
3. **Highest release blocker:** Run experimental Calamares against the existing **disposable, project-local 24 GiB QCOW2** with local user authorization, and verify independent BIOS and UEFI installed boots. Never touch Windows or roommate SSD.
4. Continue kernel warning / WSL reliability investigation, performance measurements and physical hardware checks in controlled environments.
5. Merge the source branch after automated GitHub checks and review. A merged source milestone does not imply a stable public release.

## Newest source milestone — 18 November 2026: COSMOS BOOT IDENTITY + WIRELESS UX

- Current working ISO on D: and `main` are **unchanged**, last checksum-verified Cosmos Alpha 0.3 BIOS + UEFI live boots remain preserved.
- Continued isolated branch `feature/hardware-ux-and-installer-entry` after the previous stable commit `f73fb83`; this next set of changes will be included only in a future user-authorized ISO rebuild.
- Added original `config/bootloaders/splash.svg` (800×600 cosmic black-hole artwork) compatible with live-build's BIOS and UEFI splash-generation pipeline; no kernel, GRUB or syslinux binaries were replaced.
- Added Debian live-build override templates in `config/bootloaders/syslinux_common` for **TitanOS Cosmos** BIOS live boot menu, and `config/bootloaders/grub-pc` GRUB theme for EFI splash/title. Preserved live/failsafe kernel/initrd placeholders; EFI kernel labels still depend on live-build.
- Updated next-build release marker to **0.4 Alpha (development)**. Previous ISO is still `0.3 Alpha` and still shows the old Debian boot splash until rebuilt.
- Improved `Orbit Hub`: when `nmcli` detects no Wi-Fi adapter, it explains that QEMU normally presents virtual Ethernet and then opens network settings; Bluetooth's missing-controller information was prepared earlier.
- Expanded source static validation to inspect the bootloader SVG and ensure essential Syslinux boot placeholders and EFI theme files are present. Shell syntax and rebuild-order tests pass locally; GitHub CI passed for commit `86f0b3e` on the updated branch.
- Added read-only `scripts/release-check.sh` and successfully verified the current ISO's SHA-256, BIOS and UEFI El Torito catalog entries, and its required package manifest. This is **static artifact integrity**, not a new guest boot or proof of installation.
- Added read-only Windows `scripts/inspect-external-storage.ps1` for eventual SSD identification; confirmed its syntax with PowerShell's parser. The SSD remains unconnected and no storage modifications are authorized.
- Documented expected boot theme and acceptance criteria in `docs/BOOT-BRANDING.md`. None of this new theme has been boot-tested yet.
- No VM/build active at the start of this source change. The disposable QCOW2 remained blank after the previous test. No external SSD or Windows disk was used.
- **Blockers remain:** remote agent cannot perform privileged ISO rebuild or Calamares installation; WSL + nested KVM intermittently times out; installed-system boot, physical Wi-Fi/Bluetooth, audio and HTTPS browser validation are unverified.

### Resume checklist
1. Commit/push branch, ensure GitHub asset checks succeed, keep `main` + current ISO unchanged until review.
2. When the user authorizes a new privileged rebuild locally, preserve current working ISO, rebuild source on reviewed branch and verify ISO checksum.
3. Boot both BIOS and UEFI VM modes; check original splash, menu entry usability, 0.4 marker, Wi-Fi/BT explanatory dialogs and fallback launchers.
4. Test Calamares **only** to the project-local disposable QCOW2 with direct local user authorization; then boot it via `scripts/test-installed-qemu.sh`. Do not use roommate's SSD.
5. Track WSL timeouts and Debian kernel memory warning separately. Never weaken host/kernel security to hide symptoms.

## Latest checkpoint — 18 November 2026: external SSD deferred, VM reliability & installer UX

- **Do not write to roommate's external SSD.** It has not been connected or identified in Windows. File contents, backup status and owner consent remain unknown; no formatting, flashing or partition changes authorized. See `docs/EXTERNAL-SSD-SAFETY.md`.
- Saved previously uncommitted work in commit `4cd7ffa` on GitHub `main`: UEFI/KVM Cosmos desktop screenshots for **1 and 2 vCPUs**, revised UEFI investigations, safe installed-QCOW2 launcher, audio test switch and SSD safety notes.
- Verified actual source of kernel warning is **not conclusively identified**, but Debian kernel 6.12.117 has a confirmed upstream `CPA detected W^X violation` regression (Debian #1153990), consistent with TitanOS's observed call trace. Do not disable kernel memory protection or claim stable UEFI installation.
- Ran UEFI/KVM audio detection test (2048 MB, silent host backend) and BIOS/KVM live ISO with project-local 24-GiB sparse installer QCOW2 (2048 MB); both coincided with **Wsl/Service/WSAETIMEDOUT** before completing new guest verification. Neither test installed to disk or accessed physical drives.
- Recovered by terminating Debian WSL **only** after ensuring no unsaved builds were active. Post-recovery `git status` clean, no QEMU running; the QCOW2 remains **196 KiB allocated**, confirming no installation or meaningful disk writes occurred.
- Windows host verified: WSL **3.0.5.0**, kernel **6.18.58.1-1**, Windows build **26200.9974**. See `docs/WSL-VM-STABILITY.md` for reproducible symptoms, official links and conservative troubleshooting. No host security/virtualization/WSL memory settings modified.
- New isolated `feature/hardware-ux-and-installer-entry` source branch: Bluetooth tile explains lack of a controller rather than presenting a generic VM error when a controller probe succeeds with no devices. Introduces menu launcher `Install TitanOS (Experimental)` that calls the existing Debian Calamares wrapper only after user interaction, plus explicit QCOW2 backing-file/symlink safety checks in VM scripts. **Not in the current ISO.**
- Remaining release gates: Calamares install to the *disposable* virtual QCOW2 with local user authorization; independent BIOS/UEFI installed-system boot; repeat UEFI boot stability, audio/HTTPS checks; physical RTL8822CE Wi-Fi/Realtek Bluetooth testing from approved live USB; accessibility/performance and boot branding.

### Safe next steps
1. Commit/push this feature branch, run GitHub source CI, keep `main` and the current checksum-verified Cosmos ISO intact until a reviewed merge/rebuild.
2. Do **not** blindly restart nested KVM tests on a host prone to WSL service timeouts. Consider a separately approved Windows-native VM workflow or slow `TITANOS_VM_ACCEL=tcg` comparison; don't disable Windows security settings.
3. If the roommate's SSD is offered, first confirm its contents, independently verified backup and owner's permission. Use read-only inventory before selecting a device. Prefer a separate disposable USB flash drive for the first live boot.
4. Installation remains **unverified**. Do not attempt on real storage until an empty virtual test disk install has succeeded with explicitly authorized installer privileges.

## LATEST — 18 November 2026: external-SSD safety and UEFI investigation

- User's roommate has an **external SSD**, but read-only Windows `Get-Disk` returned only the internal 512-GB SK hynix NVMe. External SSD is **not connected**. No disk was mounted, formatted, flashed, partitioned or written. A cautious procedure is documented in `docs/EXTERNAL-SSD-SAFETY.md`. Ownership, contents and backups must be confirmed before using the device.
- Safely stopped the previous BIOS test VM via QMP. Brief WSL service timeout occurred, then recovered without rebooting Windows or changing system settings.
- **New UEFI milestone:** The verified Cosmos ISO booted to the graphical desktop and GTK welcome hub with **OVMF UEFI + KVM + 2048 MB** at both **1 vCPU** and **2 vCPUs**. Saved screenshots `docs/evidence/cosmos-uefi-kvm-1vcpu-desktop-20261118.png` and `cosmos-uefi-kvm-2vcpu-desktop-20261118.png`. Both VMs subsequently stopped using QMP; no guest drive was attached.
- Earlier UEFI/KVM module call trace likely corresponds to **reported upstream Debian Linux 6.12.117 CPA W^X regression**: https://bugs.debian.org/1153990 and https://bugs.debian.org/1154054 . Matching `change_page_attr_set_clr` / `set_memory_rw` / `module_finalize` stack is public. Root cause specific to TitanOS not yet conclusively established; do NOT disable kernel memory protections.
- **Updated status:** UEFI *live graphical boot* is verified, but **installed UEFI boot, repeated stability tests, physical UEFI boot and hardware support** remain unverified.
- Added `scripts/test-installed-qemu.sh`, a restricted launcher that boots **only** the project-local disposable 24-GiB QCOW2 with **no ISO and no physical disk attached**; intended for validating a successfully completed Calamares install later. Installation itself remains untested and needs normal user authorization for privileged actions.
- Revised README, installer and UEFI notes to remove superseded claims that firmware/Calamares were still source-only, or that UEFI graphical boot was blocked.
- Added opt-in `TITANOS_VM_AUDIO=1` to the live QEMU launcher: emulates an Intel HDA duplex audio device with a deliberately silent backend (no access to physical speakers/mic). Confirmed QEMU accepted the setting and the live desktop booted, but a repeat WSL service timeout prevented guest ALSA device inspection. **Actual sound/audio remains unverified.**
- Restored Debian WSL after timeouts by terminating only that distro; no VM was left running, Git/source files were intact. Confirmed shell syntax, Git whitespace and rebuild-flow regression tests passed. Don't assume that stopping WSL fixes the underlying intermittent service issue.
- No user or agent action is permitted on the roommate's external SSD until its model, size, data state, backups and owner's consent are verified.

### Remaining engineering priorities
1. Authorized Calamares install to the **disposable QCOW2**, then independent installed-system boot and authentication tests.
2. Follow Debian 6.12.117 W^X bug, investigate any remaining boot warnings and repeat UEFI KVM boots without assuming the warning is harmless.
3. Test HTTPS browsing, audio, shortcuts, resolutions and usability; measure memory/latency at 2-GiB guest RAM.
4. Test actual Realtek RTL8822CE Wi-Fi and Realtek Bluetooth 5 only after safe live-USB preparation with explicit device consent.
5. Keep new custom design lightweight; improve system-version labeling, installer branding and software licensing review before public release.
6. Commit and push source/docs/evidence checkpoint, maintain main worktree clean and preserve ISO archives.

## NEWEST: Cosmos ISO freshly built and tested — 18 November 2026

This section overrides older assertions about what is included in the current ISO.

- User completed privileged ISO rebuild in VS Code Debian WSL. **New ISO** `~/my-os/titanos-amd64.hybrid.iso`, approximately 1.6 GB, Debian live-build timestamp 2026-11-18 06:53 UTC.
- Independently checked checksum: `2c4f4ddfa4bd1e40b090aef1f1e39b24a362485a281b921666ed249aaacd4733`; `sha256sum -c` returned **OK**.
- Package manifest includes **calamares**, **calamares-settings-debian**, **blueman**, **firmware-realtek**, and **xfce4-taskmanager**. Package presence is not proof of functional installation or physical Wi-Fi/Bluetooth support.
- Booted the NEW ISO with BIOS + QEMU/KVM, 1536 MB guest RAM, two vCPUs, **no guest hard drive**. QMP confirmed KVM acceleration enabled. A kernel module-related trace appeared transiently during boot, but guest reached a functional graphical desktop. Kernel trace remains an unresolved stability issue.
- Confirmed visual **Titan-Cosmos** theme and branded black-hole/nebula wallpaper on first boot; no runtime manual wallpaper correction needed. Original icons visible for TitanOS, files, browser, terminal and other applications.
- Confirmed native Orbit Hub / welcome app reads **WELCOME ABOARD: Your universe. Your rules.**, `Make it yours` page displays Wi-Fi, Bluetooth, Performance and settings tiles.
- Clicked Wi-Fi & Internet: GNOME Network Connections GUI launched and showed Ethernet connection. QEMU only exposes **emulated Ethernet**, not Windows laptop's physical Wi-Fi.
- Clicked Bluetooth: Blueman manager launched, later reported `Connection to BlueZ failed` / no Bluetooth adapter detected or service unavailable. Expected possible limitation in this VM; **not evidence of actual hardware pairing**.
- Clicked Performance: XFCE Task Manager launched, observed about **93% memory** (1.3 GiB / 1.4 GiB) with multiple app windows/processes open in the 1536 MB guest. Performance remains memory-constrained; no FPS/interactive latency benchmarks claimed.
- Launched TitanOS Diagnostics via searchable application menu. Script ran and reported systemd startup `3.850s kernel + 12.310s userspace = 16.161s` for this VM, slow services including `ldconfig` and `live-config`, connected `ens3` Ethernet, and no exposed Bluetooth adapter. This is a specific BIOS/KVM boot baseline, **not native-hardware boot time**.
- Evidence saved: `docs/evidence/cosmos-first-bios-boot-20261118.png`, `cosmos-hub-performance-memory-20261118.png`, `cosmos-diagnostics-boot-network-20261118.png`.
- All tests used a live ISO with **no guest hard drive attached**, no physical drive or Windows partition was accessed.

### Remaining critical work
1. Improve VM memory headroom: if host resources permit, test explicitly with `TITANOS_VM_RAM_MB=2048` (previous Alpha 0.3 at 2 GB showed ~846 MiB guest memory available with welcome app + terminal). Avoid increasing memory blindly on 3.7 GiB WSL allocation.
2. Verify Firefox HTTPS networking (DNS/virtual Ethernet previously verified). Check audio, shortcuts and multiple resolutions.
3. **Calamares** is included but installation onto the approved isolated 24 GB QCOW2 remains untested; installer needs privileged actions and must not be automated through remote escalation workarounds.
4. **UEFI + KVM kernel fault** remains unresolved, and the boot-time module trace should be investigated rather than dismissed.
5. Real **Realtek RTL8822CE Wi-Fi and Realtek Bluetooth 5** require a separate safe physical live-hardware test. QEMU e1000 cannot show them.
6. Future releases should update release/version label, provide original boot-menu branding and clarify LGPL/GPL/attribution as required; the new artwork does not constitute a rewritten kernel/window manager.
7. Review PR #1 and merge once happy with results, preserving the previous ISO archives. Generated ISO is not tracked by Git; preserve it on D:.

## CONNECTED SESSION — 18 November 2026 (latest; supersedes older instructions)

- Reconnected Desktop Commander successfully to Windows laptop `DESKTOP-AJV725L`. Debian WSL2 project located at `/home/thetechtitan/my-os` backed by D:; no QEMU VM or build running at the start of this review; original ISO preserved.
- Local Git `main` was clean at `d879d6a`. Fetched `origin/feature/cosmic-connectivity-performance` and created a separate local `review/cosmic` branch without changing `main`.
- Validated package lists on actual host. Initial missing firmware packages were caused by WSL host APT indexing only Debian `main`, not `non-free-firmware`. Updated `scripts/verify-packages.sh` to verify missing firmware package names directly against Debian 13's official HTTPS `non-free-firmware` index without changing system APT sources.
- Result: all desktop, Calamares, BlueZ/Blueman, wireless firmware, and XFCE Task Manager candidates verified. Shell syntax, `tests/rebuild-flow.sh` regression and whitespace checks PASSED.
- Read-only Windows inspection found HP Laptop 15s-fq2xxx, Intel i5-1135G7 (4-core/8-thread), ~8 GB physical RAM; wireless is Realtek RTL8822CE 802.11ac PCIe, Bluetooth is Realtek Bluetooth 5. `firmware-realtek` is included in the branch. This does **not** establish Linux hardware compatibility until physical live testing.
- WSL guest has approximately 3.7 GiB RAM allocated; previous software-emulated QEMU slowness cannot be used as native performance results.
- Review branch contains cosmic singularity SVG wallpaper, Titan-Cosmos icons, upgraded GTK Orbit Hub, local performance diagnosis, Wi-Fi/Bluetooth utilities and source CI. New changes remain SOURCE ONLY until ISO rebuild.
- IMPORTANT: the Linux builder requires privileged root operations and remote policy blocks elevation. Do not bypass. User must run any approved `sudo bash scripts/rebuild.sh` in their own Debian terminal. Do not rebuild if an existing QEMU VM/build remains active.
- UEFI + KVM kernel fault and unverified Calamares installation remain independent release blockers; never attach a real/Windows disk.

### Runtime checks on the existing Alpha 0.3 ISO (not Cosmos build)
- Booted existing ISO in BIOS + KVM with a **24 GiB sparse project-local QCOW2 test disk** and no physical/host disks attached. QEMU reached the TitanOS live desktop and welcome hub.
- Inside the guest terminal, `command -v calamares` resolved to `/usr/bin/calamares` (installer **present**, not yet installed to disk). The Debian launcher `calamares-install-debian` uses `sudo` / `pkexec`; remote security policy prevents automated privilege escalation. Do not circumvent.
- `nmcli device status` reports `ens3` as **connected** (virtual Ethernet). `getent hosts debian.org` returned DNS addresses, so guest name resolution works.
- Guest `free -h` at 1536 MB VM RAM showed ~1.1 GiB used and only ~333 MiB available, with no swap. This explains memory pressure and may make Firefox/UI sluggish; a fair app performance benchmark is still outstanding.
- Screenshot evidence: `docs/evidence/alpha03-network-dns-memory-installer.png`.
- Updated QEMU test launcher: when available WSL RAM is >=3 GiB, defaults to 2048 MB instead of 1536 MB; explicit `TITANOS_VM_RAM_MB` still overrides. Does not change WSL allocation or Windows settings.
- **Retested successfully** in BIOS + KVM without a guest disk using the new 2048 MB default; reached the same live desktop. `free -h` showed ~1.1 GiB used and **846 MiB available**, compared with **333 MiB available** at 1536 MB. This is ~513 MiB extra memory headroom, NOT a measured boot or FPS speedup. Evidence: `docs/evidence/alpha03-kvm-2gb-memory.png`. Stopped VM with QMP after screenshot.
- No Calamares installation performed, no physical drive modified. New Wi-Fi/Bluetooth support is not testable in the QEMU Ethernet-only environment.

### Immediate remaining steps
1. Finish review branch validation and push package-verifier/hardware documentation updates to the private GitHub draft PR #1.
2. Ensure GitHub CI passes. Keep existing `main` and ISO intact until graphical runtime testing of updated source, using `review/cosmic` branch.
3. User performs privileged rebuild locally after requested authorization; assistant checks output checksum and BIOS/KVM graphical boot.
4. Validate cosmic icons, wallpapers, Orbit Hub, actual wired-network connectivity, app launches and performance diagnostic output; do NOT confuse the emulated e1000 device with physical Wi-Fi/Bluetooth.
5. Test Calamares on the project-local disposable QCOW2 target and diagnose UEFI failures separately. Defer real hardware tests until after controlled VM results.

## Source-only continuation — 18 November 2026 (Desktop Commander OFFLINE)

**Latest status:** The authorized Windows laptop `DESKTOP-AJV725L` is currently offline to Desktop Commander. No changes were made to the laptop or previously built ISO in this continuation. The last local QEMU process and current Windows session cannot be checked remotely until connection is restored.

- Created isolated GitHub draft PR #1 from `feature/cosmic-connectivity-performance` against `main`. The previous working `main` commit remains `d879d6a`.
- Added a lightweight black-hole/nebula wallpaper and Titan-Cosmos icon theme, with Papirus fallback. Polished the GTK Orbit Hub styling and added real Bluetooth, Wi-Fi/network and task-manager launchers.
- Added a Debian 13 hardware package list with BlueZ/Blueman and widely used Wi-Fi firmware families. `non-free-firmware` was already enabled in live-build configuration.
- Added XFCE Task Manager and a read-only local performance/network diagnostic accessible from the applications menu.
- Added `tests/validate-assets.py` and GitHub Actions checks; GitHub source checks reported **success** for the feature branch. Firmware package candidates still need verification on the actual Debian WSL host.
- No new ISO was built, no guest hardware/Wi-Fi was exercised, and no speed improvements were measured. The current ISO cannot display these source changes until a new build.
- `docs/OFFLINE-CONTINUATION.md`, `docs/CONNECTIVITY-AND-PERFORMANCE.md` and `docs/COSMIC-DESIGN.md` contain the continuation instructions, feature scope and acceptance criteria.

### Exact safe resume steps
1. Reconnect Desktop Commander or open the laptop VS Code Debian WSL session. Inspect `git status`, running VMs and the current commit **before changing anything**.
2. Review and merge draft PR #1 only after CI/review are satisfactory. Preserve the last tested ISO.
3. On a clean local main branch: `git pull --ff-only` and `bash scripts/verify-packages.sh`. Resolve package candidates if missing.
4. Only after all running VMs stop, the USER performs the privileged build: `sudo bash scripts/rebuild.sh` (do not bypass the remote elevation policy).
5. Verify checksum, BIOS KVM boot, wallpaper/icon fallback, Orbit Hub launchers, guest networking, performance diagnostics; then hardware Wi-Fi/Bluetooth on supported adapters.
6. Keep UEFI KVM fault and untested installer as independent release blockers. No physical disk operations without a separate safety review.


## LATEST LIVE REVIEW — 18 November 2026 (supersedes all older next-step notes)

- Remote connected to DESKTOP-AJV725L; current Git branch main was clean and tracking private GitHub.
- Inspected current `titanos-amd64.hybrid.iso`, approximately 1.6 GB. Independently verified SHA-256 via `sha256sum -c`: **OK**.
- The CURRENT ISO's package manifest already contains `calamares 3.3.14-1` and `calamares-settings-debian 13.0.13-1`. Therefore the previous note claiming installer packages were only source changes is OUTDATED for this image. **Installer functionality is still untested.**
- Launched **current** ISO in isolated BIOS + KVM QEMU (1536 MB RAM, 2 vCPUs, no guest hard drive); QMP confirmed `enabled=true` and `present=true` for KVM.
- Independently captured graphical desktop: TitanOS wallpaper, top panel, Titan applications menu, centered dock and live user label are visible. Evidence: `docs/evidence/latest-bios-desktop-20261118.png`.
- The boot showed a kernel module-loading trace transiently but subsequently reached the desktop. Not a full kernel stability validation.
- VM remains open for the USER TO EXPLORE. It has **no writable guest disk**, so it cannot install an OS to Windows storage. To release the grabbed cursor, use Ctrl+Alt+G in QEMU.
- **Do not rebuild just to view the OS again.** The immediate next work is application/network tests and a separate Calamares installer trial on the isolated project-local QCOW2 disk. Shut down the current VM before starting the separate installer VM.
- Earlier notes about a pending privileged rebuild are historic; only rebuild after a specific source change or failed test warrants it.

## NEWEST checkpoint — 18 November 2026, resumed via Chat mode

THIS SECTION IS AUTHORITATIVE AND OVERRIDES OLDER NEXT-STEP INSTRUCTIONS BELOW.

### Completed and verified in this continuation
- Restored an intermittently unresponsive WSL2 session using `wsl.exe --terminate Debian` only; Windows remained running, Debian and Git recovered with a clean worktree.
- Reproduced the pre-existing **UEFI + KVM kernel trace** on the current, checksum-verified Alpha 0.3 ISO. Saved screenshot: `docs/evidence/uefi-kvm-repeat-kernel-trace-20261118.png`.
- Compared with **UEFI + TCG**, KVM disabled: the exact same ISO progressed to a TitanOS-branded graphical screen instead of showing that kernel trace. Saved `docs/evidence/uefi-tcg-graphical-screen-20261118.png`. A usable desktop was NOT confirmed in this software-emulated test. UEFI KVM issue remains open; cause unproven.
- Both test VMs were stopped safely through QMP. No physical disks were attached.
- Created **private** GitHub source backup at `https://github.com/thetechtitan-2008/TitanOS`; initial source successfully pushed. Existing generated ISOs are intentionally ignored by Git and remain on D:.
- Added experimental Debian 13 installer packages `calamares` and `calamares-settings-debian` to `config/package-lists/titan-installer.list.chroot`, for the NEXT ISO only.
- Extended `scripts/test-qemu.sh` with `TITANOS_VM_INSTALL_TEST=1` to attach ONLY a project-local QCOW2 guest disk. Tested launch successfully: `~/my-os/.vm-state/titanos-install-test.qcow2`, 24 GiB **virtual** size and approximately 196 KiB actual allocated space; QMP confirmed KVM running with guest disk attached. Stopped the VM via QMP; no actual installer was run.
- Expanded `scripts/verify-packages.sh` to validate all live-build package lists. All package candidates resolved. Shell syntax checks, `tests/rebuild-flow.sh`, and Git whitespace check PASSED.
- Updated README, installer and UEFI diagnosis notes. All source and evidence in this continuation were committed and pushed to the private GitHub repository on main.

### Important limitations
- Existing `titanos-amd64.hybrid.iso` remains Alpha 0.3 and **does not include** the latest wallpaper automation correction or Calamares packages.
- The installer is source-integrated but **has not been built into an ISO, launched, used to install, or boot-tested**.
- UEFI + KVM boot crashes in the existing ISO. UEFI + TCG reached a branded graphical screen, not yet a fully validated desktop.
- Network/DNS, audio, shortcut usability, display resizing, clean rebuild, installed-system startup, physical hardware and security review remain unverified.
- **No finished-release claim**. This is an experimental live Linux distribution derived from Debian 13.

### Required user-authorized privileged action
Remote Desktop Commander blocks privileged build commands. The assistant must NOT circumvent that rule. The user should run in their own VS Code Debian terminal, with test VMs stopped:

    cd ~/my-os
    sudo bash scripts/rebuild.sh

This archives the previous ISO, cleans generated stages, reconfigures, and builds the new image with wallpaper fix + installer packages. **Do not run until source changes are committed and all current VM testing is stopped.**

### Then the agent can continue
1. Verify output, checksum and archive retention. Keep the latest working ISO as fallback.
2. Fresh BIOS + KVM boot; confirm first-login wallpaper without manual changes, panel, dock, welcome app and menu.
3. Check network/DNS, audio, shortcuts and resolutions.
4. Boot with installer test flag on **project-local QCOW2 only** and evaluate Calamares; never attach physical disks.
5. Distinguish the UEFI-KVM regression from UEFI-TCG and test an installed VM in BIOS and UEFI modes.
6. Review update/security behavior and licensing, then document release criteria and version.

## Latest result — 18 November 2026 (India time)
This section supersedes all older status/next-step sections below.
- Resumed from 2d77f22. Independently verified current ISO checksum:
  493a73351f11a71e033a002b5a1c8274add8a14d824081c7e85dc11753596441 (OK).
- Current ISO boots to BIOS Xfce desktop; QMP confirms KVM enabled.
- Previous wallpaper fix did NOT resolve the visible wallpaper.
- Diagnosed inside guest: desktop-v3 marker existed and legacy monitor0/monitor1
  image-path/last-image properties held Titan paths, but visible wallpaper was Xfce.
- xrandr identified active output Virtual-1. Creating
  /backdrop/screen0/monitorVirtual-1/workspace0/last-image with the Titan SVG
  immediately changed the actual desktop wallpaper. Observed directly.
- Welcome app terminal launcher opens a functional terminal. QMP typing dropped
  the first character; a leading space allowed commands to execute correctly.
  This is an input-automation limitation, not evidence of broken guest commands.
- Absolute QMP mouse events work. Old relative mouse helper was unsuitable
  because QEMU reports the active mouse as absolute vmmouse.
- Updated apply-desktop.sh to enumerate connected XRandR outputs and set modern
  per-output/per-workspace wallpaper and image-style properties for workspaces 0/1.
  Legacy properties no longer qualify as successful setup.
- Existing completion markers still preserve preferences. Failed/no-display
  setup remains retryable without writing a completion marker.
- Expanded tests cover delayed output discovery, two connected displays,
  disconnected output exclusion, both workspaces, unchanged preferences and
  failed writes. Tests PASSED in agent Linux environment using exact source.
  Host WSL still lacks python3. Rebuild regression, shell syntax and whitespace
  checks passed on the laptop.
- Evidence: docs/evidence/alpha03-confirmed-wallpaper-path.png and
  docs/evidence/alpha03-corrected-desktop.png.
- Source changes are NOT in the current ISO. Direct runtime property fix works;
  complete automatic first-login behavior requires a rebuild and fresh boot.
- VM stopped after evidence capture. No physical storage was attached or written.

### Required next action
User runs in VS Code Debian terminal:
    cd ~/my-os
    sudo bash scripts/rebuild.sh
Remote access blocks privileged builds; do not bypass that restriction.
After success, verify new checksum and test fresh BIOS KVM boot without manually
changing wallpaper. Then test networking, shortcuts, settings and resolutions.
UEFI kernel fault, audio, installed-system support and hardware checks remain
unresolved/unverified. No installer exists. No claim of finished release.
Keep saving checkpoints. Credits cannot be monitored; resume is not automatic.


## PAUSED — latest rebuild completed, 17 November 2026
This section supersedes the older next steps below.
User requested an immediate safe checkpoint because credits are low.
Screenshot confirms build completed successfully at approximately 08:14 UTC.
Current ISO: /home/thetechtitan/my-os/titanos-amd64.hybrid.iso (about 1.6 GB).
Current checksum file was read from the laptop and matches the screenshot:
493a73351f11a71e033a002b5a1c8274add8a14d824081c7e85dc11753596441
The ISO was NOT independently rehashed in this short preservation turn.
Source implementation remains commit 581b2f0; user has now rebuilt after it.
No VM was found running. No new tests, features or builds were started.
Next: verify this NEW ISO checksum and boot it in BIOS KVM mode; check the
wallpaper fix in a fresh session. Do NOT rebuild again before testing.
Prior BIOS success applies to the previous ISO, not this new build.
UEFI kernel failure and keyboard issues remain unresolved; installer absent.
All prior evidence, source, ISOs and archives remain on the laptop.
Resume by reading this file and checking current state.
No automatic continuation after credit reset is configured.


## Latest continuation — 17 November 2026
THIS SECTION SUPERSEDES conflicting status and next-step statements below.
The earlier checkpoint is retained as historical context.

### Confirmed this session
- Existing Alpha 0.3 ISO booted to the Xfce desktop twice in BIOS mode.
- QMP query-kvm reported enabled=true and present=true.
- Welcome app main page rendered at 1280x800; top panel and centered dock visible.
- Welcome app Your files button opened Thunar and displayed the live user's home folders.
- LightDM login screen displayed the actual Titan nebula wallpaper.
- Desktop itself displayed Xfce's default wallpaper: earlier branding success claims were too broad.
- UEFI/OVMF loaded the GRUB menu but then displayed a kernel trace in
  change_page_attr_set_clr / set_memory_rw / module loading. UEFI desktop FAILED.
  This does not establish the cause or prove failure on physical UEFI hardware.
- No physical drives were attached or modified.
- Test VM stopped with QMP quit at the end of this session.

### Source changes (NOT in the existing ISO)
- apply-desktop.sh now waits for real xfdesktop backdrop properties instead of
  inventing monitor paths and potentially marking premature setup complete.
  This addresses a concrete code flaw; actual guest wallpaper correction is NOT verified.
- tests/desktop-startup.py covers delayed properties, preserved user setup and
  failure without a completion marker.
- vm-monitor.pl supports powerdown and quit. Powerdown opened Xfce's logout UI,
  so do not assume it shuts the guest down automatically.
- Evidence saved in docs/evidence/: BIOS desktop, application check and UEFI trace.

### Validation and limitations
- Rebuild regression test passed on the laptop.
- Shell syntax, Perl syntax and git diff --check passed on the laptop.
- Wallpaper regression test passed against exact retrieved source in the agent's
  Linux validation environment. Host WSL has no python3 command, so that test
  could not run directly there. Do not mistake guest Python for host Python.
- Remote QMP keyboard shortcuts were unreliable. Alt+F2, Ctrl+Alt+T and
  Super+Return did not open a terminal in observed screenshots.
  Root cause remains unknown; do not mark shortcuts or terminal checks passed.
- Browser networking, audio, settings pages, persistence of preferences, further
  resolutions, installer, installed boot and hardware support remain unverified.
- No new ISO was built. Original ISO and archives remain preserved.
- Repository is still local only; no remote backup has been configured.

### Next steps
1. User closes any remaining test window, opens VS Code Debian terminal and runs:
       cd ~/my-os
       sudo bash scripts/rebuild.sh
   This is needed to include the wallpaper source fix. Remote sudo remains blocked.
2. Agent checks build result/checksum, then starts BIOS KVM test:
       TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh
3. Confirm wallpaper on a fresh session and inspect actual guest startup state.
   Do not claim the proposed fix works until observed.
4. Diagnose guest keyboard input, then test welcome pages, terminal, Firefox
   networking and settings. Preserve evidence.
5. Investigate UEFI kernel fault separately, collecting complete kernel output;
   compare firmware/CPU configuration before changing the distribution.
6. Installer work and real-hardware tests remain later milestones.
7. Save and commit the next checkpoint after each meaningful stage.
User asked to finish the current safe step and pause when credits are low.
Remaining ChatGPT credits are not visible to the agent, and automatic resume
after a reset is not configured or guaranteed.

---
## Previous checkpoint (historical)

Updated: 17 November 2026 (India time).
Project directory: /home/thetechtitan/my-os
Device: DESKTOP-AJV725L; Debian 13 in WSL2, stored on the user's D: drive.
User-facing project has been called OAS; its current distribution name is TitanOS.

## Resume rule
Read this file before taking action. Preserve the existing source, images, logs and archives.
Do not repeat environment setup, initial desktop development, KVM group setup or the successful Alpha 0.3 build.
The next milestone is testing the existing Alpha 0.3 ISO.
No new features were started during this preservation checkpoint.

## Saved source and Git
- Source implementation commit: f8e508c (Polish TitanOS desktop and repair repeatable rebuild workflow).
- This checkpoint is committed after that implementation. Use git log -1 --oneline for its exact commit.
- Git repository is configured locally on branch main.
- No Git remote is configured. Local commits are NOT a cloud/off-device backup.
- All completed source files remain in this project.
- The generated config/bootstrap change sets LB_PARENT_DEBIAN_INSTALLER_DISTRIBUTION to trixie, matching the configured Debian base; it is included in this checkpoint.
- Generated ISOs, build logs, caches and VM state remain on disk outside Git.
- releases/ is ignored by Git because it contains generated, sometimes root-owned ISO archives.

## Current ISO — preserve it
Version: Alpha 0.3, built successfully by the user on 17 November.
File: /home/thetechtitan/my-os/titanos-amd64.hybrid.iso
Size: approximately 1.6 GB.
Checksum file: titanos-amd64.hybrid.iso.sha256
SHA-256:
139662556c4399f8afcf9c38dcf0b99bf57322dc3a90589a59400e3bbf1f11e9

The agent independently ran sha256sum -c and received OK during this checkpoint.
Build log: .buildlogs/build-20261117T031508Z.log.
The screenshot reports Build completed successfully at 03:27:28 UTC (08:57:28 IST).

Fallbacks:
- releases/alpha-0.1/ contains the original working image.
- releases/build-20261117T031423Z-UNeQrj/ was created by the successful rebuild to archive the previous image.
  It is root-owned with mode 0700, so ordinary users cannot list its contents.
  Its contents were not re-read during this checkpoint; do not delete or alter it.
- Previous Alpha 0.2 SHA-256:
  1dc7b01b5db7de1f6945a08718a04df19c2f8a223fa2859fc739a714d234a80e

## Completed implementation
- Debian 13 amd64 live-build configuration; BIOS and UEFI boot components.
- Xfce desktop, LightDM, Firefox ESR, Thunar, terminal, networking and audio packages.
- Titan wallpaper, icon and live-user/hostname branding.
- Alpha 0.3 compact top panel with searchable Titan menu and system controls.
- Centered auto-hiding application dock.
- Arc-Dark / Papirus-Dark styling and matching terminal palette.
- Native GTK welcome hub: application launchers, real settings tools and system information.
- Local desktop guide.
- Super+E, Super+Enter and Super+Space shortcuts.
- First-login defaults with a marker to preserve later user choices.
- Rebuild fix: archive/checksum, clean, configure, then build.
- Unique dated ISO archives instead of repeatedly reusing alpha-0.1.
- QEMU launcher: explicit acceleration reporting, optional UEFI, isolated monitoring state and VM lock.
- Perl QMP status/screenshot helper.
- Rebuild regression test under tests/rebuild-flow.sh.

## What is actually verified
Previous Alpha 0.2:
- BIOS QEMU boot reaches the graphical Xfce desktop.
- Titan wallpaper, dark appearance and TitanOS Live User branding observed directly.
- Guest terminal runs Python 3.13.5.

Alpha 0.3:
- Source Python syntax, both GTK CSS files, panel XML and plugin references checked.
- Dock desktop launchers exist in the package tree.
- Shell syntax and Git whitespace checks pass.
- Rebuild regression test passes: correct stage order, unique archives, checksum failure before cleaning with original ISO retained.
- Actual ISO build completed successfully.
- New ISO checksum independently verified.

NOT yet verified:
- Alpha 0.3 desktop boot, first-login panel/dock, welcome app runtime and shortcuts.
- Working KVM virtualization (device access alone is insufficient).
- UEFI desktop boot.
- Browser internet/DNS, downloads, audio and representative application workflows.
- 1366x768 / 1920x1080 layout checks.
- Hardware Wi-Fi, graphics, suspend/resume, installer or installed-system boot.
- Clean-environment rebuild, update/security and licensing review.

## Host and running-process state at checkpoint
- User thetechtitan is now a member of group kvm (gid 992).
- /dev/kvm is root:kvm, mode 0660.
- Both read and write access to /dev/kvm succeed for the current remote Debian user.
- Therefore do NOT repeat sudo usermod -aG kvm.
- No qemu-system-x86_64 process was found by the final process check.
- No build was started by the agent during this checkpoint.
- No deliberate background continuation or scheduled resume is configured.

## Errors and limitations
1. Old rebuild error: required config stage missing after lb clean.
   Fixed by running scripts/configure.sh between cleaning and building; regression tested, and the user's new build succeeded.
2. Slow earlier VM: TCG software emulation with 1536 MB guest RAM and 2 vCPUs.
   KVM group access is now fixed; actual KVM execution still needs testing.
3. Root-owned .buildlogs prevented QMP socket creation.
   Fixed by keeping monitoring state in user-owned .vm-state/.
4. WSL commands intermittently timed out during the earlier session.
   Subsequent commands recovered. Do not launch overlapping VMs or repeat a still-running side-effecting command.
5. Earlier welcome-app preview through simulated keystrokes was unreliable.
   Do not count it as successful UI validation. Temporary preview helpers are in ignored .vm-state/ and are not required to boot the new ISO.
6. Git warned while traversing the root-only release archive.
   The checkpoint ignores releases/; the archive remains untouched.
7. Remote Desktop Commander blocks sudo and other privileged commands.
   Do not bypass the blocklist, change security settings or request the user's password.
8. This is an independent Debian-based LIVE ALPHA. No installer is included and it is not a finished daily-use release.

## Exact next steps — user
The ISO is already built. Do NOT rebuild again just to test it.
Open the VS Code Debian terminal, NOT a terminal inside QEMU.
Run these commands one at a time:

    cd ~/my-os
    TITANOS_VM_ACCEL=kvm bash scripts/test-qemu.sh

The launcher should print Acceleration: kvm and open TitanOS Live Test.
If it returns immediately or errors, run echo $? immediately and preserve the entire output.
Do not respond to a KVM error by running the GUI as root or making /dev/kvm world-writable.

If KVM cannot initialize, send its exact error for diagnosis.
TCG remains a slower fallback, after confirming no other test VM is running:

    TITANOS_VM_ACCEL=tcg bash scripts/test-qemu.sh

After a successful desktop boot, capture the screen and test:
- Titan menu search and each dock launcher.
- Welcome app pages and their real application/settings buttons.
- Files, terminal, Firefox and https://www.debian.org.
- Wallpaper changes staying unchanged after the startup script runs again.
- Keyboard shortcuts, sound and display resizing.
Record observations; do not mark unchecked items complete.

## Exact next steps — continuing agent
1. Read PROGRESS.md, then git status --short and git log -3 --oneline.
2. Check device connectivity and whether a VM is already running.
3. Test the existing checksum-verified Alpha 0.3 ISO in KVM BIOS mode.
4. Inspect the actual framebuffer through the QMP helper if available:
       perl scripts/vm-monitor.pl status
       perl scripts/vm-monitor.pl screenshot
5. Diagnose any boot or UI failure before adding new features.
6. Close the BIOS VM before starting a separate UEFI test:
       TITANOS_VM_ACCEL=kvm TITANOS_VM_FIRMWARE=uefi bash scripts/test-qemu.sh
7. Save evidence and update this checkpoint after meaningful progress.
8. Installer work and hardware testing come later; never write a physical disk or USB as part of routine continuation.

## Usage-limit handoff
Source and checkpoint are committed; ISO, checksums and build logs are saved on the laptop.
If work is interrupted, resume from this file instead of restarting completed work.
The assistant cannot guarantee monitoring of the remaining allowance or automatic continuation after a reset.
When usage is available, send: "Resume TitanOS from ~/my-os/PROGRESS.md. Inspect current state first and continue with Alpha 0.3 boot testing."

Stage 4 App Hub search and hover feedback passed native GTK interaction checks and full source QA. ISO rebuild and Software Center transactions pending.

Personal branding added to the 4K default wallpaper and matching boot artwork with a Plymouth fade and Welcome attribution. Branded ISO rebuild and guest checks pending.

## Branded ISO acceptance, 20 November 2026
Build log build-20261120T093238Z.log completed successfully. Independent release-check passed SHA-256, BIOS/UEFI boot entries, package manifest and 95 packaged interface files. Single-vCPU diskless TCG reached the live boot menu. Guest desktop, branded fade, copy/paste and Software Center catalogue, install, update and offline behavior still require runtime verification. Retain this ISO for the next test.

Branded ISO runtime: observed boot fade, desktop, Welcome, App Hub hover and Mousepad launch. Ctrl+A/C/V duplicated selected text. GNOME Software opened dark, PackageKit was active, DNS resolved Debian and the update query reported no available updates. Store refresh stalled in 1792 MiB diskless TCG. No successful package install recorded.

## Stage 4 alpha live desktop and applications complete (20 November 2026)

The branded live ISO passed the checksum, boot catalog, package and 95 UI asset checks. Diskless guests displayed the boot fade, branded wallpaper, Welcome and App Hub. App Hub search for files followed by Enter opened Thunar. Mousepad launched from its card and Ctrl+A, Ctrl+C and Ctrl+V reproduced the selected text.

In a 2560 MiB, two-vCPU KVM live guest, Super+A opened dark GNOME Software. Explore populated, search found Mines, the Install button changed to Open, and Open launched Mines. The regular live account also installed hello 2.10-5 via PackageKit. Updates reported Up to Date. Disconnecting the virtual NIC produced No Connection and restoring it returned Updates to Up to Date. No newer package was offered for an upgrade transaction. Both guests were stopped. See docs/evidence/stage4-* for captures and the package transcript.

The 1792 MiB single-vCPU emulated guest stalled during store refresh. Graphics performance on physical hardware, advanced desktop motion and full release qualification remain separate work.
## Stage 5 graphics diagnostic, 20 November 2026
Stage 5 is NOT complete. Existing 2560x1440 Welcome motion test showed scale-1 16.67ms p95 and scale-2 50.0ms p95 (12 transitions each); see docs/evidence/stage5-1440p-motion.txt and tools/measure-welcome-motion.py.
The experimental virtio-gpu-gl-pci KVM guest repeatedly reported Linux watchdog soft lockups in the virtio_gpu DRM framebuffer update path. QMP reported KVM running, but screendump failed: no surface. Serial evidence was preserved at docs/evidence/stage5-virtio-gl-softlockup.log (gitignored). QMP powerdown and quit requested; the VM was stopped. Do not use that experimental GL configuration as the production default.
Before more VM work check running QEMU processes, then compare proven VGA against non-GL virtio-vga in separate disposable diskless guests. No physical disk or external SSD was written. Do not claim full GPU acceleration or Stage 5 completion without guest renderer verification, repeatable stability tests, memory and boot profiling, and real hardware testing.

## 20 November 2026 — Stage 5 premium UI / physical-pixel fidelity checkpoint (source tested, ISO pending)

**Scope and preservation**
- Continued the EXISTING `~/my-os` Debian 13/Xfce TitanOS project on Windows 11 via WSL2 + isolated QEMU. This is not a replacement operating system or a second installation.
- Preserved all Stage 1–4 work, existing desktop apps, shortcuts, packaging scripts, installer guards, and the current `titanos-amd64.hybrid.iso` (built earlier on 20 November). Created recoverable pre-test Git checkpoint `69b8054` covering the pre-existing uncommitted Stage 5 premium UI draft. No external SSD, physical partitions, USB, Windows bootloader, or installed TitanOS user data modified.
- Stage 5 is **IN PROGRESS**, not complete. All changes in this section are **source modifications**, NOT yet in the current ISO / installed guest. Live reboot/persistence verification requires an updated ISO and a disposable installed guest.

**Display diagnosis and targeted change**
- Read Windows display metrics directly. The laptop's real physical monitor is **1920x1080**; Windows system DPI is **120 (125%)**; the OS's DPI-virtualized logical screen is **1536x864**. Both are 16:9 but the logical framebuffer contains only 80% of the physical pixels along each axis. Displaying 1536x864 guest output across the physical 1920x1080 monitor can introduce 1.25x resampling/blur. An earlier 1280x800 (16:10) guest also had aspect mismatch with the 16:9 monitor. Host viewer resizing may be another contributing factor, not yet isolated experimentally.
- Updated `scripts/test-qemu.sh` to prefer **1920x1080** EDID matching this laptop's physical pixels; preserved 1536x864 as a lower-resolution diagnostic option and native 2560x1440/3840x2160 opt-ins. The standard VGA adapter remains the safe default; no unstable virgl/GL device enabled. Display modes are QEMU device capabilities, NOT evidence that Xfce accepted or rendered them at full resolution.
- Extended the read-only in-guest `diagnose-display.sh` to print actual XRandR framebuffer geometry/aspect, Xfce compositor, Xft hinting/DPI, GTK/Qt scaling environment and renderer information. Does not change display modes or drivers.
- Existing Xfce skeleton already has Noto Sans 11, vector application icons and Xft anti-alias/hinting/grayscale antialias defaults. Kept those settings rather than replacing fonts or forcing fractional integer GTK scaling.

**Existing five-theme system preserved and hardened**
- Retained Titan Obsidian, Titan Aurora, Titan Pearl, Titan Imperial and Titan Cosmos 3840x2160 SVG wallpaper sources, matching Xfwm4 asset sets, GTK palette overlays, dock/panel colors, desktop launchers and Welcome integration from the recovered Stage 5 draft. Brand is TitanOS / Powered by Abhiram R Ajay; Abhi's OS remains secondary About identity.
- Improved `appearance.py` Appearance panel with real GTK styling, theme rows, hover state, buttons and responsive window sizing, without introducing a different desktop stack.
- Fixed theme rollback so restoring a previous appearance also restores the previous theme name/state. Hardened mid-transaction failure recovery to preserve previously successful rollback/current-theme files as well as user CSS and Xfce settings.
- Removed forced compositor enable/disable changes from the theme switch. Existing user preference remains intact, especially important after the virtual GPU stability issue.
- Automated mocked-Xfce tests executed **all five** theme switches, compositor preservation, wallpaper/settings paths, multi-theme CSS replacement, previous-theme rollback and simulated write failure recovery. Real GTK panel instantiation verified five Apply buttons and Restore control. This does NOT yet establish persistent theme switching in a fresh installed guest or after reboot.
- All five original 4K SVG wallpapers were rasterized by the real GdkPixbuf loader at **3840x2160**, in addition to 960x540 previews. GTK CSS and icon runtime validation passed.

**Source QA**
- `bash tools/run-local-source-qa.sh` passed after display/rollback/appearance changes. Checks include source/asset syntax, existing application shortcuts, installer/boot guardrails, native GTK stylesheet validation, vector/icon rasterization, actual GTK chooser instantiation, and QEMU standard VGA/non-GL virtio EDID validation at 1536x864, 1920x1080, 2560x1440 and 3840x2160. A follow-up GTK runtime test confirmed all five 4K SVG rasterizations.
- A pre-existing headless single-vCPU 1536x864 TCG guest remained at a black graphical framebuffer for approximately 30 minutes, so it is **not** a successful end-to-end desktop test. QMP powerdown/quit was sent and the test VM terminated. 1536x864 QMP framebuffer dimensions alone cannot prove an image is visible or sharp.
- Prior Stage 5 1440p welcome timing: scale 1 p95 interval 16.67ms; scale 2 p95 50ms, under a synthetic guest environment. Prior virgl/virtio GL experiment caused DRM soft-lockup warnings; do not repeat with experimental GL hardware or claim a 60 FPS physical GPU result.

**Remaining acceptance gates**
1. Rebuild current source into a NEW checksum-verified ISO via the existing privileged `scripts/rebuild.sh` using the user's own Debian terminal (tool cannot execute sudo). Existing rebuild script archives/checksums the prior ISO, cleans generated build stages, reconfigures, then builds. Do not run it while a test VM is running.
2. Re-run `scripts/release-check.sh`; separately boot in disposable diskless BIOS and UEFI QEMU guests. Record actual `xrandr --current` framebuffer mode, software/hardware GL renderer, Xfce compositing behavior, screenshots at native 1920x1080 and 4K only on supported displays. Avoid scaled viewer interpolation.
3. Test five theme selections in the rebuilt guest, check installed-home persistence across reboot using a disposable QCOW2, verify original dark/light GTK applications, wallpaper per workspace, dock/app menu and Windows-style shortcuts.
4. Profile full-window frame pacing, animations at 1x/2x scaling, boot time, CPU/RAM/temperature. Fix guest lag and memory pressure. Do not claim composited real blur/window-open animations: Xfwm4 does not natively supply all the requested effects; choose a safe compatible approach only after stability tests.
5. Test real hardware GPU/HiDPI, external monitors, Wi-Fi, sound, suspend/resume, installer and recovery in non-destructive mode before Stage 5/6 or a finished daily-use release is signed off.

**Safe manual build when ready:** `cd ~/my-os && sudo bash scripts/rebuild.sh`. Privileged build is the remaining manual step; do not insert passwords into chat. Afterwards run `bash scripts/release-check.sh` and share the result. The source-level tests above cannot substitute for the booted rebuilt ISO.

**Additional 1080p viewport safeguard:** Added an **opt-in** `TITANOS_VM_FULLSCREEN=1` preview mode to `scripts/test-qemu.sh`. QEMU `-full-screen` was verified in the installed QEMU help and the VM launcher/guard tests pass. This option is never forced (including on 4K screens), and it rejects combining fullscreen with headless. After the ISO rebuild, the user can compare `TITANOS_VM_ACCEL=tcg TITANOS_VM_VIDEO_RES=1920x1080 TITANOS_VM_FULLSCREEN=1 bash scripts/test-qemu.sh` in a window-free-of-other-VMs session. Actual fullscreen pixel fidelity and frame pacing still require observation.

## 20 November 2026 — Stage 5 graphics stability, boot rebrand and motion checkpoint

**Verified live current ISO before these new source edits:** The checksum-verified ISO booted as a diskless 1920x1080 BIOS/KVM guest (2 vCPU, 2048 MiB RAM, std VGA). QMP screens showed the boot animation, Titan Cosmos wallpaper, top bar, dock and usable Welcome cards. This is a genuine 1920x1080 guest framebuffer, not proof of 1:1 Windows host presentation or a 60 FPS physical GPU. The test subsequently coincided with `Wsl/Service/WSAETIMEDOUT`; available WSL memory reached ~523 MiB, increasing to ~2591 MiB after the test guest was stopped using QMP `quit`. The exact timeout root cause is unproven (nested KVM and host resource limits remain possibilities). No install disk, USB or SSD was attached.

**New changes in source; the existing ISO is now stale until rebuilt:**
- Replaced the old `Abhi's OS` Plymouth background with an original 3840x2160 Titan Cosmos PNG rasterized from the checked-in branded 4K SVG. PNG is readable by all users. Kept the previous original cosmic asset intact; only changed the Plymouth theme reference. Plymouth now uses aspect-preserving center-cover scaling, not arbitrary WxH stretching; retained a short fade with no artificial boot delay. `tools/render-boot-art.py` reproduces the checked-in PNG. Calamares slideshow now uses the same official TitanOS branding and subtitle without replacing installer logic.
- Added a WSL-only launch-time headroom guard to `scripts/test-qemu.sh`: unless explicitly overridden, reserve at least 768 MiB beyond requested guest RAM, to avoid known dangerous low-memory test configurations. Tested refusal of an 8192 MiB guest when only ~2631 MiB host memory was available. The default video adapter remains std VGA; no virgl, experimental GL driver or physical device access enabled.
- Added only the read-only `mesa-utils` package for guest renderer inspection; **not** a GPU driver or acceleration guarantee. Rebuild required before `glxinfo -B` becomes available in the booted guest.
- Exposed optional Smooth/Reduced Motion preferences in the existing TitanOS Appearance panel via the supported Xfce GTK animation setting. Theme switches themselves still respect the user-selected compositor/motion preferences. Existing five themes, packages, shortcuts and installed user profile remain preserved.
- Expanded `tests/verify-graphics-in-iso.py` so a rebuilt ISO must byte-match **301** source UI/window assets (previous check covered only 95). Added `--source-only` to verify the complete manifest before a rebuild, and included it in the local QA runner. This new full ISO comparison is **not yet passed**, because the current ISO was built before these edits.

**Testing:** Five-theme mocked Xfce apply/rollback/failed-write cases passed, native GTK Appearance panel instantiated with five actions plus Motion preferences, all five 4K SVG wallpapers loaded at 3840x2160, boot branding script and PNG source dimensions/mode checks passed, and 301 source assets were present. The full source QA runner is the pre-build acceptance gate. QEMU EDID device smoke only validates device launch arguments, not actual 4K guest usability.

**Stage 5 remains IN PROGRESS:** A live rebuilt ISO with the new splash/renderer tool still needs checksum/release validation, a real visual boot test, live five-theme application, guest renderer readback, reboot persistence on a disposable VM disk, sustained CPU/RAM/fps profiling, and physical 1080p/4K/display/driver testing. Advanced blur and all macOS-style full-window animations cannot be certified within current Xfce/WSL constraints. Do not call Stage 5 finished just because the source checks pass. No changes were made to Windows, the external SSD, live installed disks or host bootloaders.

## 20 November 2026 — Stage 5 non-GL Virtio 1080p smoke result

A second, isolated diskless BIOS/KVM guest used `TITANOS_VM_VIDEO=virtio` (non-GL virtio-vga, **not** the known failing `virtio-gpu-gl-pci`), 1920x1080 EDID, 1 vCPU and 1536 MiB guest RAM. Its actual QMP framebuffer was **1920x1080**, and the genuine TitanOS Xfce desktop loaded with the updated old-ISO Titan Cosmos wallpaper, top bar, dock and full Welcome UI. Screenshot: `docs/evidence/stage5-virtio-nongl-1080-20261120.png`. At ~1m14s after starting, QEMU RSS was ~1.64 GiB, and Linux `MemAvailable` was ~1041 MiB. No WSL service timeout was observed during this brief test. Guest was exited through QMP `quit`; `ps -C qemu-system-x86_64` showed no remaining test VM; available WSL memory recovered to ~2618 MiB.

**Interpretation:** Non-GL Virtio and standard VGA both reached a real 1080p graphical desktop, but neither has a verified guest GL renderer or sustained 60 FPS benchmark. Non-GL Virtio should remain an *opt-in experimental alternative* while the proven standard VGA remains default. The previously tried **GL-enabled** Virtio backend remains unsafe due to kernel soft-lockup evidence. Both 1080p screenshots are guest framebuffers, not proof that Windows/WSLg viewer renders at exact physical-pixel fidelity. GPU, HiDPI, installed-session persistence and hardware performance qualification remain open. No physical disks were attached or modified.

## 21 November 2026 — Stage 5: rebuilt ISO LIVE 1080p guest renderer and display verification

- The user successfully rebuilt the existing TitanOS ISO on 21 November 2026 and showed `scripts/release-check.sh` output reporting a passing static ISO check, BIOS/UEFI entries, package manifest and **301 exact-matching UI/graphics assets**. This is static verification, not a claim of sustained performance.
- This session independently inspected the same local `titanos-amd64.hybrid.iso`, booting a diskless BIOS/QEMU guest with **KVM, 1 vCPU, 1536 MiB RAM, standard VGA (no GL), 1920x1080 EDID, headless QMP control**. The system reached the real graphical Xfce desktop with TitanOS wallpaper, dock, top bar, correctly drawn Welcome app, and official “Powered by Abhiram R Ajay” branding. Guest framebuffer captured at 1920x1080 in `docs/evidence/stage5-rebuilt-1080p-20261121.png`. The test did not attach any physical or virtual writable disk.
- Using the genuine TitanOS tty2 user login and real read-only tools inside the running guest, `DISPLAY=:0 xrandr` returned **Virtual-1 connected, current 1920x1080 at 75.00 Hz**, correct 16:9 ratio. It also advertised **3840x2160 at 60.00 Hz** as an available mode, but **full 4K guest desktop operation was not tested**. Evidence: `docs/evidence/stage5-rebuilt-xrandr-20261121.png`. Host pixel mapping through Windows/WSLg remains unverified.
- **Important graphics bottleneck identified:** `DISPLAY=:0 glxinfo -B` reported **Mesa 25.0.7 llvmpipe (LLVM 19.1.7, 256 bits)**, `Accelerated: no`, software rendering. The line `direct rendering: Yes` does NOT establish hardware acceleration when the renderer is llvmpipe. Evidence: `docs/evidence/stage5-rebuilt-glxinfo-llvmpipe-20261121.png`. This is the precise current VM rendering backend, and explains why a correct-resolution UI can still exhibit sluggish animations. No unsafe virtio-gpu-gl experiment was attempted; prior soft-lockup remains a blocking regression.
- Added a narrowly scoped, read-only `renderer` action to `scripts/vm-guest-readonly.pl`, sending only `DISPLAY=:0 glxinfo -B` to the disposable guest tty2. No credentials, package installations, user files, partitions or host settings were changed.
- QMP `quit` shut the test guest down. After exit, no QEMU process remained; WSL `MemAvailable` recovered to approximately **2671 MiB**. The latest ISO itself was not rebuilt or altered by these read-only guest tests.
- Stage 5 acceptance remains **IN PROGRESS**: need safe GPU acceleration on real hardware or a demonstrably stable virtual graphics backend, repeatable 60+ FPS frame-pacing tests, complete animations/blur where Xfce supports them, installed-home persistent theme switching, 4K real render check, and endurance testing. Software llvmpipe does not meet the GPU-accelerated goal. Do not label Stage 5 “finished” based on ISO integrity or one desktop boot.

## 21 November 2026 — Stage 5 real 4K/HiDPI and Pearl theme acceptance

**Actual disposable LIVE guest testing (not mockups):**
- Booted the checksum-verified existing TitanOS ISO under diskless BIOS/KVM QEMU, 1 vCPU / 1536 MiB RAM, standard (non-GL) VGA, 1920x1080 EDID. The actual XFCE desktop and GTK Welcome app loaded.
- Ran TitanOS Appearance `--apply pearl` from the user's graphical Xfce session using a fixed allowlisted QMP Alt+F2 action. Confirmed via real guest `appearance-current.json` that `{"theme":"pearl","name":"Titan Pearl"}` had been saved. Confirmed via `xfconf-query -c xfce4-desktop -lv` that the relevant `monitorVirtual-1/workspace0`, `workspace1`, and legacy monitor0 wallpaper settings pointed to `titan-pearl.svg`. The desktop visibly repainted to the Pearl white wallpaper and pale Xfwm titlebar after the asynchronous desktop refresh / switching between VT2 and VT7. Screenshot: `docs/evidence/stage5-live-pearl-1080p-20261121.png`.
- From the same running graphical session, selected `xrandr -s 3840x2160`. QMP then returned a **3840x2160 real guest framebuffer** with the Pearl 4K SVG wallpaper properly proportioned and without visible anisotropic stretching. Screenshot: `docs/evidence/stage5-live-pearl-4k-unscaled-20261121.png`. This confirms a real *guest* 4K mode and wallpaper—not physical monitor 4K, true host GPU acceleration or sustained 60 FPS.
- At 4K with GTK 1x scaling, the Welcome app was uncomfortably small. Selected Xfce user setting `/Gdk/WindowScalingFactor = 2` from the graphical session. **Important:** Changing scaling while GTK windows are open caused temporarily garbled/undersized backing surfaces. Closing and reopening the existing TitanOS Welcome application fixed this and produced a correctly laid-out, legible, light-themed **4K/2x HiDPI Welcome**. Screenshot: `docs/evidence/stage5-live-pearl-4k-hidpi2-reopened-20261121.png`. Switching on the fly is **not seamless**, so reopening applications or signing out/back in is required.
- Added safe **Standard 1× / 4K HiDPI 2×** choices to the EXISTING TitanOS Appearance panel, stored as the user's persistent Xfce XSettings setting. No resolution, GPU, bootloader or disk changes, and theme switches do not reset the selected scaling. Added targeted mock Xfce tests and GTK UI button assertions. Source/runtime GTK tests passed. This new settings control is **source-only pending the next privileged ISO rebuild**. The previous working ISO and Windows/external SSD are untouched.
- Added `scripts/vm-guest-appearance-smoke.pl` with fixed allowlisted guest-only theme/HiDPI/display commands for repeatable visual tests; extended read-only guest diagnostics with theme state/assets/property checks; enabled guest Alt+F4 in the QMP monitor. All helper actions are scoped to the isolated VM QMP socket and do not alter host disk contents.
- Test VM was terminated using QMP `quit`, and no QEMU processes remained. Resolved any host memory pressure, with WSL MemAvailable recovered after quit.

**Stage 5 status: IN PROGRESS, not complete.** The 4K wallpaper and restarted 2x-scaled GTK Welcome are genuinely proven in a disposable guest. The desktop top bar/dock and all third-party applications still require full 4K/2x functional qualification; not all features adopt scaling mid-session. Persistent user themes/scale across an installed guest reboot remain unverified. Stable GPU acceleration is not achieved in WSL QEMU (renderer is software llvmpipe; experimental GL-enabled virtio caused kernel soft lockups). Smooth 60/75 FPS, full-window animation, real composited blur, and physical GPU tests remain open. No physical storage, host bootloader, installed user files, or external SSD changed.

## 21 November 2026 — Post-rebuild Stage 5 ISO and actual Appearance UI verification

- User ran the existing `sudo bash scripts/rebuild.sh` and `bash scripts/release-check.sh`. The exact ISO at `~/my-os/titanos-amd64.hybrid.iso` (build log `.buildlogs/build-20261121T033759Z.log`) completed at 03:53 UTC and was independently checked this session: `sha256sum -c` **OK**, `scripts/release-check.sh` **PASS** for BIOS/UEFI boot catalog, required package manifest, and **301 graphics/UI files matching actual built live filesystem**. The new 1×/2× scaling source from Git `3c1eb2b` is therefore packaged.
- Launched the new ISO as a **diskless, headless BIOS/KVM QEMU live guest**, 1 vCPU, 1536 MiB RAM, standard VGA (no experimental virgl/GL), 1920×1080 EDID. Verified actual 1920×1080 QMP framebuffer showing the working TitanOS Xfce desktop, customized wallpaper, top bar, dock, and Welcome app.
- Ran the actual `python3 /usr/local/share/titanos/appearance.py` from the live graphical session (allowlisted guest Alt+F2 QMP input). The visual screen showed the **TitanOS Appearance** window with theme rows, scrolling list, **Restore previous appearance**, **Smooth motion** / **Reduce motion** and **4K HiDPI 2×** / **Standard 1×** controls. Captured `docs/evidence/stage5-rebuilt-appearance-hidpi-controls-20261121.png`. This confirms the new controls are in the booted ISO and GTK app instantiates correctly. It does **not** establish that the settings persist across installed-system reboot, nor full live button interaction performance.
- Exited the isolated VM cleanly using QMP `quit`; verified no QEMU process remains. No physical disks, partitions, Windows bootloader, external SSD, or installed user data were accessed or changed.
- Stage 5 is **IN PROGRESS**. Verified: static ISO integrity, bootable 1080p live desktop, real Appearance panel integration, prior actual Pearl 4K/2× (with GTK app reopen) acceptance. Unverified: installed-home reboot persistence, stable hardware GPU acceleration (current safe VM uses llvmpipe), 60 FPS sustained frame pacing, native composited blur and full-window animations, real-hardware drivers and installation.

## 21 November 2026 — Stage 5 live five-theme acceptance and preference durability hardening

**Existing OS preservation:** Continued the same Debian/Xfce TitanOS codebase at `~/my-os` from clean checkpoint `eadc626`. No reinstall, new OS, hardware partition, external SSD, bootloader or existing installed QCOW2 was written. Latest ISO remained unchanged during these source edits and read-only live tests.

**Actual live theme switching passed:** Booted the checksum-verified existing TitanOS ISO as a diskless 1920×1080 BIOS/KVM guest, 1 vCPU, 1536 MiB RAM and standard VGA **without** unsafe GL acceleration. Applied **Titan Obsidian, Titan Aurora, Titan Imperial, Titan Cosmos** sequentially via the existing restricted guest-only Appearance command and visually confirmed each theme's correct unique wallpaper and Xfwm4 window titlebar accent. Genuine screen evidence: `docs/evidence/stage5-live-{obsidian,aurora,imperial,cosmos}-1080p-20261121.png`. **Titan Pearl** was already verified in an equivalent live guest, including Xfce wallpaper properties, at `docs/evidence/stage5-live-pearl-1080p-20261121.png`. This supports *all five themes functioning in the live desktop*, NOT persistence after an installed-system reboot. The test VM was terminated cleanly via QMP `quit`; no QEMU process remained and WSL `MemAvailable` returned to approximately 2825 MiB.

**New source hardening (not yet rebuilt into the current ISO):**
- `apply-desktop.sh` respects an explicit saved TitanOS theme in `$XDG_STATE_HOME/titanos/appearance-current.json` even when the first-run wallpaper marker had not been created (for example, temporary disconnected display). On subsequent login it never overwrites that user's selected premium theme. A source regression test proves no Xfce/GSettings reset occurs even when the screen remains unavailable. This tests first-login *logic*, not a real installed-system reboot.
- `appearance.py` now also sets the per-user GNOME `org.gnome.desktop.interface color-scheme` to `prefer-light` for Pearl or `prefer-dark` for the four dark themes **only when the schema is available**. Restores the former value on rollback, and protects Xfce/CSS transaction recovery if GNOME settings are unavailable. Preserves installed GNOME Software and GTK4/libadwaita functionality.
- Extended `tests/test-premium-appearance.py` for GTK4 scheme synchronization, rollback and missing-GNOME fallback, and `tests/desktop-startup.py` for saved-user-theme protection. Targeted checks and the complete `bash tools/run-local-source-qa.sh` source suite **PASS**, including existing Stage 4 app/shortcut guards, 301 source UI assets, the five original 4K vector art rasterizations, GTK Appearance runtime, full VM EDID options, installers and packaging guardrails.

**Actual motion measurement:** Ran `tools/measure-welcome-motion.py` on the source Welcome app under **WSLg, not QEMU**, with 12 GTK crossfade transitions each. `GDK_SCALE=1`: 1040×680 logical window, 168 frame intervals, 16.67 ms median and p95. `GDK_SCALE=2`: 864×510 logical window, 167 frame intervals, 16.67 ms median and p95. Raw results: `docs/evidence/stage5-wslg-motion-{1x,2x}-20261121.json`. These frame-clock timings are consistent with ~60 Hz under the measured WSLg conditions but do **not** prove 4K guest, Xfce full-window or physical GPU sustained FPS. Previous 1440p guest 2× animation p95 stutter ~50 ms remains relevant.

**Stage 5 acceptance still NOT complete:** The stable QEMU guest renderer is Mesa llvmpipe with `Accelerated: no`. Prior experimental `virtio-gpu-gl-pci` caused DRM watchdog soft-lockups, so it was **not** reenabled. Do not claim real GPU acceleration. Installed home theme and HiDPI persistence across reboot (current installed QCOW2 predates new Stage 5 features), full-window blur / minimizing animations, 4K sustained performance and real physical-device GPU tests are not yet qualified. The current ISO predates the above source-only persistence/GTK4 sync fixes; another user-privileged rebuild will be needed to package them, after the new source checkpoint is committed. Existing tested ISO is preserved.

## 21 November 2026 — Stage 5 continued: multi-workspace themes, live Appearance palettes and process-restart persistence QA

**Scope:** Continued the EXISTING `~/my-os` Debian/Xfce TitanOS project from Git `131fc8c`. Existing prebuilt ISO, installed QCOW2, Windows installation, bootloader and external SSD were not changed. No guest is running. All changes below are source-only until a later privileged rebuild.

**Implemented in the real TitanOS source**
- `appearance.py` now applies wallpaper and image-style settings to **all existing Xfce workspaces** (1–16), rather than silently changing only workspace 0 and 1. Reads `xfwm4 /general/workspace_count` without changing it; defaults to two workspaces for missing/malformed or extreme values to avoid excessive writes in an unstable session. Existing monitor-aware named and legacy wallpaper settings and rollback remain intact.
- The existing GTK `TitanOS Appearance` window now uses theme-specific colors from the real five-theme data instead of an always-dark, hard-coded palette. On applying a theme or restoring previous appearance, its CSS provider updates without recreating the app, so **Titan Pearl** can have a readable light Appearance panel while the other themes use their own dark/accent colors. No desktop environment or compositor replacement and no experimental GL path.
- Added `tests/test-appearance-persistence-process.py`, which launches the actual Appearance CLI in **separate Python processes** against a temporary, isolated faux Xfce/GSettings profile. Confirmed apply Pearl, then Imperial, then restore Pearl across process restarts, with 2 monitors × 3 workspaces, GTK 2× HiDPI, reduced motion, safe compositor setting, GTK4 light/dark scheme, CSS and prior theme intact. This is stronger than in-process mocks but **not an installed disk reboot**.
- Extended `tests/test-premium-appearance.py` for third workspace wallpaper, workspace count preservation and missing/invalid/extreme fallback. Extended native GTK runtime tests to parse all five actual theme-aware Appearance panel palettes and verify saved Pearl style selection. Integrated the new process-restart test in `tools/run-local-source-qa.sh`.

**Measured/validated:** Targeted theme/HiDPI tests and multi-process persistence test passed. Real GTK3 runtime successfully parsed five palette styles, instantiated the Appearance panel and rasterized all five 4K original SVG wallpapers. The full `tools/run-local-source-qa.sh` is rerun as the source acceptance gate. The current ISO (built 2026-11-21 03:37 UTC) PRE-DATES these new changes; no new guest screenshot or installed-user reboot was claimed.

**Open blocking Stage 5 conditions:** Hardware OpenGL renderer in the safe current QEMU std-VGA guest remains llvmpipe software (`Accelerated: no`). Previous `virtio-gpu-gl-pci` caused kernel DRM soft lockup; this backend is intentionally not retried. Xfwm4 does not natively offer macOS-like app opening/minimize physics or genuine window blur. Real installed-system theme persistence after reboot, complete physical GPU 1080p/4K tests, sustained guest 4K frame pacing and full-system reliability are still unverified. Do NOT declare Stage 5 finished until those gates pass. Live ISO tests from preceding checkpoints remain valid for the previous built version, not for this new source patch.

**Additional Stage 5 stability hardening:** The original `scripts/test-installed-qemu.sh` lacked the live-ISO launcher's WSL resource guard and defaulted to a risky 2048 MiB VM. It now defaults to 1536 MiB and reserves at least 768 MiB Linux MemAvailable before QEMU can attach even the project-local disposable installed QCOW2, unless the user explicitly overrides `TITANOS_VM_ALLOW_LOW_HEADROOM=1`. Validated the rejection with `TITANOS_VM_RAM_MB=3072` on a host reporting 2779 MiB available, without starting QEMU. The launcher never attaches physical, USB or Windows host disks; no existing QCOW2 data was modified. Updated `tests/test-vm-launch-guards.py` for the new safety invariant. Latest source regression suite: `.vm-state/stage5-qa-full-20261121.log`.

**Release distinction:** Current checked-in fixes to GUI theme palette, 3+ workspaces, process-restart durability and installed-VM headroom have passed source tests, but the last bootable ISO still predates them. Further physical GPU, actual installed-user reboot persistence, full 4K sustained GPU acceleration and Xfwm advanced animations remain acceptance blockers. Never label Stage 5 production-complete without those tests.

## 21 November 2026 — Stage 5 source UI consistency, ephemeral installed UEFI validation

**Existing project only:** Continued `~/my-os` from Git checkpoint `106b9d3`. No separate OS, no desktop-environment replacement, no physical storage, bootloader, Windows partition, external SSD or installed user data was changed. Latest ISO was **not rebuilt** during this work.

**Actual source changes:**
- The EXISTING `usr/local/share/titanos/welcome.py` now reads the validated saved theme ID and coordinated palette from the existing `themes.json`, keeping the original Welcome navigation, application launchers and existing UI structure. When returning focus from the separate Appearance app, it refreshes CSS on theme change **without polling**, so Pearl renders a light Welcome UI and dark themes retain their own branding; missing/invalid user state uses the prior safe Cosmos look. CSS theme values are accepted only as valid hexadecimal colors.
- Both Welcome and Appearance unregister their screen-scoped GTK CSS providers on window destruction to prevent accumulated styling providers after repeated window launches.
- Added `tests/validate-welcome-live-themes.py`, GTK runtime test of all five real theme overlays, actual Welcome window creation and focus-based switch from Pearl to Imperial, plus missing-theme fallback. Added `tests/test-premium-contrast.py` enforcing >=4.5:1 foreground-to-background ratios for all five theme definitions. Both were integrated into the existing WSLg GTK runtime/source QA runners. GTK runtime test PASSED.
- Added opt-in `TITANOS_VM_EPHEMERAL=1` and `TITANOS_VM_HEADLESS=1` to the existing, restricted `scripts/test-installed-qemu.sh`. Ephemeral mode uses QEMU `-snapshot` so guest writes go to a discarded overlay rather than the existing project-local QCOW2. For installed UEFI tests, it also copies the existing project-local OVMF variable file to a temporary file, uses that copy, and deletes it when QEMU exits; does NOT write firmware data to the original NVRAM file. Updated static VM launcher guard tests. Existing normal installed test workflow is preserved.
- Expanded automated 4K/GTK/launcher regression checks as above; `bash tools/run-local-source-qa.sh` is the final source acceptance gate.

**True installed-system boot result:** Booted only the original Stage 2 `.vm-state/titanos-install-test.qcow2` through the new `TITANOS_VM_EPHEMERAL=1` safety mode. The BIOS attempt showed SeaBIOS `Booting from Hard Disk...` without the expected desktop, confirming this project-local installation needs UEFI. Stopped the BIOS guest. Booted the same QCOW2 in **UEFI/KVM, 1536 MiB, 1 vCPU, standard VGA, 1920×1080 EDID, headless QMP** with a temporary OVMF vars copy. Observed its Debian 13 kernel loading and the actual graphical LightDM login greeter at **1920×1080** with its original TitanOS cosmic backdrop, screenshot `docs/evidence/stage5-installed-uefi-ephemeral-greeter-20261121.png`. No account login or credentials were attempted or inferred, and no latest Stage 5 source was installed in that old guest, so this is **not** a passing Stage 5 per-user settings-after-reboot result. The guest was stopped via QMP quit with no QEMU process left running.

**Strong zero-regression checks:** Computed SHA-256 of the existing Stage 2 QCOW2 and its UEFI variables **before and after** both ephemeral test boots. Both returned `OK`, confirming byte-for-byte original disk/firmware preservation; the temporary UEFI vars file was removed. User's real Windows/physical disks were never attached. Stable GPU acceleration remains unverified; no experimental GL-enabled Virtio device was used.

**Stage 5 sign-off is still NOT justified.** The safe QEMU graphics path remains software Mesa llvmpipe; prior GL-enabled Virtio caused kernel DRM soft-lockups. Full-window blur/physics, measured sustained 4K GPU frame pacing, and logged-in installed Stage 5 theme/HiDPI persistence across actual reboot require additional supported hardware/session capabilities. Changes above remain **source-only**, not in the last rebuilt ISO; a future privileged rebuild and `scripts/release-check.sh` are required before certifying them in a live ISO. Do not equate source QA, 1080p UEFI greeter, or WSLg GTK animation timing with Stage 5 release completion.

## 21 November 2026 — New ISO live acceptance, 4K test finding, and Stage 5 UI regression fix

**Rebuilt ISO verified:** User completed the existing `sudo bash scripts/rebuild.sh` and `bash scripts/release-check.sh`. Independently checked the new `titanos-amd64.hybrid.iso` (mtime 2026-11-21 04:45 UTC; build log `.buildlogs/build-20261121T044526Z.log`) with `sha256sum -c` and full `scripts/release-check.sh`, both **PASS**. ISO contains BIOS+UEFI boot entries, required packages, and **301 exact matching real filesystem graphics/UI assets**. This is the build including Git `66720fa`, not the latest fixes below.

**Actual live guest results on THIS new ISO:** Booted a diskless BIOS/KVM guest with one CPU, 1536 MiB RAM, standard (non-GL) VGA and 1920×1080 EDID. A complete authentic TitanOS graphical desktop with dock, top bar, branded 4K source artwork and GTK Welcome UI was visible at 1920×1080 (screenshot `docs/evidence/stage5-final-iso-cosmos-1080p-20261121.png`). Applied **Titan Pearl** in the live user session. A read-only tty2 check of `appearance-current.json` showed `{"theme":"pearl","name":"Titan Pearl"}`, and the desktop visibly repainted to Pearl wallpaper and Xfwm window theme at 1080p (screenshot `docs/evidence/stage5-final-iso-pearl-1080p-20261121.png`). The guest then switched to an actual **3840×2160 QMP framebuffer** without geometrically stretching the wallpaper. `docs/evidence/stage5-rebuilt-4k-1x-mismatch-20261121.png` records the result.

**Two material live regressions identified:** (1) The already-open Welcome app remained dark after selecting light Titan Pearl, even though the wallpaper/window themes changed; its old focus-in refresh did not fire for this transition. (2) The guest's Xfce Alt+F2 Application Finder retained the raw 2× scaling command; the 4K display still appeared undersized, and 2× **was not confirmed during this particular run**. Do NOT report this boot as a passing 4K/2× test. Historical 4K/2× test after reopening an app remains valid only for its earlier guest state. There was no unsafe GL device testing, hardware GPU claim, or physical SSD access. QMP quit stopped the disposable guest and WSL available memory recovered to ~3367 MiB.

**New source fixes AFTER this ISO:** Updated the real `welcome.py` to watch the current user's TitanOS state directory with `Gio.FileMonitor`, reacting to atomic first-time creation and replacement of `appearance-current.json` with immediate GTK CSS overlay updates, plus focus-in fallback. Registered/cancelled file monitor only with the Welcome window lifetime; no polling or compositor replacement. Explicitly reacts to `Gtk.Settings::gtk-enable-animations`, using 190 ms crossfade when enabled and **zero transition when Reduced Motion is selected**. Added GTK runtime tests for first-time theme creation, subsequent theme replacement, unknown-theme fallback and motion toggles. Added supported **`appearance.py --scale {1,2}`** and **`--motion {smooth,reduced}`** commands using the exact same per-user Xfce settings as the existing Appearance buttons, rejecting invalid or conflicting switches. Updated restricted guest test scripts to use the safe CLI rather than fragile bare `xfconf-query --create` arguments and to permit read-only display-scaling introspection. Separate-process persistence tests now validate CLI scaling and motion settings without modifying a user's host settings. Updated existing duration-specific acceptance assertion for motion awareness. Changes are **source-only pending a subsequent privileged rebuild**.

**Open Stage 5 blockers:** Safe QEMU std-VGA GL renderer remains Mesa llvmpipe (software-only); previously attempted experimental virgl/GL backend caused DRM watchdog soft lockups and was not retried. High-quality native 4K at sustained 60 FPS, compositor-dependent full-window blur/animations, logged-in installed-system reboot persistence, and physical GPU validation remain unverified. Stage 5 **cannot be marked complete** from ISO integrity, software rendering, GTK source tests or one 4K framebuffer alone. Existing Stage 1–4 functionality and user files are preserved, original installed QCOW2 and firmware unchanged. Latest source QA log: `.vm-state/stage5-postrebuild-final-source-qa.log`.

## 21 November 2026 — Stage 5 non-GPU finalization track: native window effects, session durability, motion QA

**Per user priority:** Hardware GPU acceleration is intentionally deferred to the **LAST** Stage 5 qualification task. No experimental virtio GPU/GL backend, compositor replacement, ISO reinstall, host partition/Windows settings, or external SSD access was performed. This is a continuation of the SAME `~/my-os` project and checkpoint `b724f7f`.

**Source changes implemented and independently verified:**
- Added opt-in **Balanced shadows** and **Minimal effects** profiles to the existing GTK TitanOS Appearance panel, with `--effects balanced|minimal`. Every knob is confirmed in the **shipped Xfwm4 4.20 defaults**: frame, dock and popup shadows; shadow opacity; frame/inactive/move/resize opacity. These are normal Xfce compositor settings, not invented GPU shaders; the app **never changes /general/use_compositing**, GPU devices, vblank mode or driver. Balanced uses subtle shadow opacity 44 and fully opaque windows to avoid expensive software alpha effects. Minimal turns shadows off, with opacity 100. Presets are transactional, saved per-user and safely rolled back on injected save failure. Actual visual shadows require the native compositor to already be enabled; no true blur or macOS-like minimize physics is claimed.
- Added opt-in per-user `scale-preference.json`, `motion-preference.json`, and `window-effects.json` backups alongside the existing saved premium theme. Added `appearance.py --sync` to **repair only explicitly saved TitanOS settings** after XFCE starts. It compares against current Xfconf and GSettings, applies only mismatches, preserves the theme rollback checkpoint, user CSS outside the managed block, user workspace count, and prior compositor mode. A repeated sync is idempotent. Existing functions/applications remain unchanged.
- Added one new Xfce-only autostart entry `/etc/xdg/autostart/titanos-appearance-session.desktop` calling a simple, unprivileged `/usr/local/share/titanos/sync-appearance.sh` wrapper with two bounded attempts after Xfconf and XRandR initialize. Actual `desktop-file-validate` and POSIX shell syntax checks passed. This is intended for **installed user sessions**; it does not turn a live ISO into persistent storage.
- Added conservative active-monitor guidance via `--display-advice` and the Appearance panel: recommended starting point 2× for 4K-only monitors, 1× for ordinary-resolution monitors, caution for mixed-resolution dual monitors. It **never changes display resolution/scaling automatically** and never claims a 4K framebuffer is sufficient to fix HiDPI.
- Expanded `diagnose-display.sh` to report the actual Xfwm shadow/opacity settings, display guidance and native compositor limitations.
- Expanded isolated regression tests `tests/test-premium-appearance.py` (including effects rollback failure injection), `tests/test-display-advice-and-autostart.py` (native keys, 4K/mixed advice, autostart safety), and `tests/test-appearance-persistence-process.py` (lost user settings across new processes and idempotent Xfce/GTK restoration).

**Stronger real daemon test:** Added `tests/test-real-xfconf-session.py` using the **actual Debian/Xfce 4.20 xfconfd + xfconf-query**, but against a private `dbus-run-session` and temporary HOME/XDG state, NOT the host's real desktop settings. Across three entirely separate D-Bus sessions: saved 2× GTK scaling, Reduced Motion and Balanced effects; deliberately removed the scaling and shadow settings in the second session; `--sync` repaired them; the third session read the restored settings again. **PASS**. This validates actual Xfce configuration-daemon persistence under controlled processes; **it is not an installed-system reboot**.

**Welcome motion frame-clock benchmarks on WSLg:** The original Welcome GTK transitions were sampled at real `GDK_SCALE=1` and `GDK_SCALE=2` after the reduced-motion fix. Both had 12 page changes, approximately 16.67 ms median and 95th-percentile frame-clock intervals. `TITANOS_BENCH_MOTION=reduced` at 2× had 12 page changes but **zero animated transition frames**. Raw evidence: `docs/evidence/stage5-nongpu-welcome-motion-{1x,2x,reduced-2x}-20261121.json`. This proves only Welcome/WSLg frame-clock behavior, **not** the entire TitanOS desktop sustaining 60 FPS at guest 4K.

**Packaging/acceptance distinction:** The latest ISO at 2026-11-21 04:45 UTC predates this Stage 5 non-GPU source work; root rebuild is blocked through remote connector. Full source regression suite still needs to pass after the new changes. The source will require the user's existing privileged `scripts/rebuild.sh` and `scripts/release-check.sh` before live ISO acceptance. Do **not** sign off Stage 5 yet: actual installed user login/reboot persistence, runtime 4K/2× readability for all apps/dock, full-window native compositor motion/blur beyond Xfwm4, and ultimately stable GPU acceleration/performance are not all verified.

**Stage 5 non-GPU source QA result:** Full `bash tools/run-local-source-qa.sh` completed with exit code **0**, including app/shortcut checks, all five original wallpaper rasters, native GTK Appearance controls, real isolated xfconfd persistence, Xfwm4 window-effects safety, first-login retries, and QEMU EDID flags. Log: `.vm-state/stage5-nongpu-full-qa-20261121.log`. This is **source QA only**, not a new ISO, physical GPU check, or installed-system reboot. All latest source fixes are unbuilt in the last ISO. GPU remains deliberately the last Stage 5 task.

## 21 November 2026 — Unattended, no-local-sudo ISO build pathway

For user-requested hands-free development, added `.github/workflows/iso-build.yml` in the existing TitanOS repository to launch the Debian 13 live-build pipeline on an **isolated ephemeral GitHub-hosted runner** upon source/config/build script changes to this feature branch, or `workflow_dispatch` after GitHub registers the workflow. In GitHub CI only, the Debian container runs privileged for live-build, checks SHA-256, BIOS/UEFI catalog, package manifest and bundled graphics, then publishes the ISO and checksum as a **private commit-pinned prerelease** if below the 2 GiB individual release asset limit. `actions/checkout` does not persist repository credentials into the container; only the release step receives a short-lived repository-scoped GitHub token. This does NOT change Desktop Commander's blocked commands, grant Windows/WSL sudo, run commands on physical disks, replace the local ISO, or certify boot/performance. Added `scripts/fetch-cloud-iso.sh` to download and validate the same-commit private release in a separate local releases folder **without sudo**, keeping the last working local ISO untouched, and `docs/UNATTENDED-ISO-BUILDS.md` documents scope, limitations and potential GitHub Actions private-repo usage charges. Cloud CI completion, artifact publication, and runtime acceptance must be independently checked; do not claim success merely because the workflow was added.

## 21 November 2026 — Hands-free ISO retrieval, automatic smoke entrypoint, and stage tracker

- Added `scripts/resolve-cloud-iso.sh` to select the **latest successful private ISO prerelease whose 12-character commit SHA is an ancestor of the current TitanOS branch**. This fixes a real automation race: documentation-only or test-only commits intentionally do not start expensive ISO builds and therefore their HEAD SHA cannot be used unconditionally to look up a cloud release. Added a no-network fake-`gh` regression `tests/test-cloud-release-selection.py` proving valid ancestor choice, older ancestor fallback, and unrelated/no release rejection; integrated into full source QA.
- Hardened `scripts/fetch-cloud-iso.sh` to use that resolver or an explicitly validated ancestor SHA, preserving the local working ISO. Added `scripts/smoke-cloud-iso.sh`: after downloading a passing commit-pinned ISO, starts one **diskless 1920×1080 standard-VGA** QEMU guest with conservative WSL resource controls, boot-menu Return, QMP framebuffer screenshot and unconditional QMP VM cleanup. Neither local sudo nor physical/USB storage are involved. Screenshot must be inspected; the smoke harness does NOT certify the entire desktop, 4K GPU frame rate or Stage 5.
- Updated `docs/UNATTENDED-ISO-BUILDS.md` for the automatic ancestor selection and smoke-test entrypoint.
- Added `docs/STAGE-PROGRESS.md` as a stable reporting tracker. Stage 1–4 are 100% complete at their **defined alpha milestones**; Stage 5 remains **approximately 70% engineering/acceptance estimate**, Stage 6 0% signoff. This represents 4/6 completed stage milestones (67%) and roughly 78% of equally weighted alpha stage progress; neither figure means production readiness. Future Stage 1–6 reports must include both reached and remaining and explicitly identify unverified release criteria.
- The first automated GitHub Actions build `44884127785` launched from `dcdd995`; checkout/source pre-checks passed, ISO packaging remained `in_progress` at last check. No release or downloadable cloud ISO was yet available, and no unverified static/boot/performance result was claimed. This workflow runs cloud-side rather than using the laptop's blocked sudo. New helper/docs/test changes do not trigger another expensive build.

## 21 Nov 2026 — First cloud ISO release succeeded, no-sudo retrieval hardened

GitHub Actions run `44884127785` for source commit `dcdd995` **completed successfully**. It built a **1,804,861,440-byte** private TitanOS ISO in an isolated Debian 13 container, checked the SHA-256, BIOS and UEFI boot catalog, required packages and critical graphics assets, and published private prerelease `titanos-iso-dcdd9952ea15` with its checksum. This is a full unattended ISO build with **no local Windows/WSL sudo**; it is not yet proof of a functioning graphical desktop or Stage 5 GPU/4K acceptance.

The first laptop download attempt revealed that legacy `releases/` is root-owned after earlier manual builds. Fixed the fetcher to use user-owned `.vm-state/cloud-releases/cloud-<commit>/` instead; no permissions or ownership changed. It skips repeat downloads when the existing ISO passes its local checksum. The local 1.8 GB download began but was still in progress at the last check, so no local boot claims are made.

Added `.github/workflows/iso-smoke.yml` to run a separate standard-VGA, **diskless** QEMU boot/screendump in a disposable GitHub runner using the private release, and upload the resulting framebuffer as a private workflow artifact. This avoids depending on the slow laptop download and introduces no host storage writes or experimental virgl driver. A framebuffer artifact is only evidence of QEMU drawing; actual desktop content must be visually reviewed before signoff. Source and YAML validation, GitHub execution and cloud screenshot results must be tracked independently.

The Stage 1–6 report in `docs/STAGE-PROGRESS.md` remains at 4/6 completed **alpha** stage milestones and around 78% estimated weighted stage progress (Stage 5 ~70% estimate, Stage 6 0%). No new Stage 5 signoff or physical GPU result is claimed.

## 21 November 2026 — Cloud QEMU early screenshot and slower TCG retry

Cloud Actions `44885866768` finished all automated steps successfully: private ISO downloaded/checksummed, diskless QEMU standard-VGA framebuffer produced, 1920×1080 PNG artifact uploaded. **Visual inspection found the branded Titan Cosmos wallpaper ONLY**, with no visible dock, top bar or Welcome UI; therefore it is **not a verified full graphical desktop boot**. Runner log explicitly reported `Acceleration: tcg`, `Software emulation is slow`, 1536 MiB, one vCPU. This explains why the initial ~95-second capture may be premature; it does not identify a real hardware acceleration regression.

Modified `.github/workflows/iso-smoke.yml` to use 2048 MiB/2 vCPUs on the isolated cloud runner and collect **early, middle and late** frames across ~345 seconds, without attaching disk or enabling unsafe GL. The previous successful run and private ISO release are preserved. A newly triggered workflow must still pass and have its actual final screenshot visually reviewed; do not count the presence of any PNG as full desktop acceptance.

Local 1.8 GB ISO fetch is continuing under the user-owned `.vm-state/cloud-releases` directory; no local ISO was overwritten, no host sudo requested. Stage 5 remains approximately 70% planning estimate and NOT signed off. GPU acceleration remains the last task, after non-GPU boot, installed-session and 4K all-app checks.

## 21 November 2026 — Cloud-built ISO fully reached Xfce desktop

**New independent live proof:** Retried the exact SHA-256-verified private ISO `titanos-iso-dcdd9952ea15` in a **diskless GitHub Actions QEMU** run `44886297434`, standard VGA/EDID at **1920×1080**, 2048 MiB RAM, two vCPUs, **TCG software acceleration** (no /dev/kvm, no virtual GL). The test waited through early/mid/late boot screenshots. All job steps passed and the final 1920×1080 screenshot was visually inspected: the full real **Xfce desktop** with Titan Cosmos branding, top bar, dock, correct wallpaper, the TitanOS Welcome GTK app, application icons and menus is visible, with no obvious geometric stretching. Preserved screenshot: `docs/evidence/stage5-cloud-iso-full-desktop-20261121.png`. This upgrades **automated cloud ISO full-desktop boot to PASSED**, correcting the initial wallpaper-only false-negative capture. Early screenshot alone was insufficient due slow TCG.

**Still NOT proven:** 4K end-to-end sharpness and all app/dock scaling on this new cloud-built image, sustained 4K 60 FPS, true hardware GPU acceleration, real-window blur/minimize physics, and preference persistence after an authenticated installed-system reboot. The cloud runner uses TCG and cannot certify GPU FPS. Source and cloud ISO are from the existing TitanOS project; no external SSD or host partitions were attached. Cloud Actions run and private release are verified, while local ISO download remains separate and ongoing.

Stage 1–4 remain complete at alpha milestone scope; Stage 5 engineering estimate raised from ~70% to **~75%** based on this new actual cloud-built ISO runtime evidence, with ~25% remaining; Stage 6 release signoff remains 0%. Estimated equally weighted alpha stage progress becomes **~79%**, not a production readiness claim. `docs/STAGE-PROGRESS.md` is the single progress tracker.

## 21 November 2026 — First-login 4K HiDPI default and native GTK 1×/2× verification

**Source implementation:** Existing `appearance.py` now exposes `--auto-scale`, used only by the existing per-user `sync-appearance.sh` login reconciliation. On a new Xfce profile **with no existing explicit scaling property or TitanOS preference**, if *all active monitors* report >=3000×1700 XRandR geometry, it automatically saves **2× GTK scaling** through TitanOS's existing safe transactional Xfconf routine. Existing 1×/2× choices, mixed-resolution outputs, no active monitor, and XRandR errors leave settings unchanged. No display mode, GPU driver, compositor or host setting is touched. GTK applications started before scaling may need reopening (not hidden or silently restarted).

**Independent evidence:** `tests/test-display-advice-and-autostart.py` checks the 4K-only selection, mixed 1080p+4K preservation, 1080p/no-output preservation, explicit 1× state preservation, and Xfce 1× preservation with mock XRandR. `tests/test-real-xfconf-session.py` now uses a private fake 4K XRandR and **the real Xfce 4.20 xfconfd** in three private DBus sessions: auto 2× → recover lost 2×/shadow prefs → read saved values on a third session, PASS. `tools/validate-gtk-runtime-wsl.sh` now runs the actual Welcome and Appearance GTK windows at **both GDK_SCALE=1 and GDK_SCALE=2** and verifies `Gtk.Window.get_scale_factor()` matches device pixel scale; PASS on WSLg. No real user settings or existing OS disk are changed.

**Acceptance boundary:** These improvements are not in the prior cloud ISO `dcdd995`. A new privately automated ISO build and live **4K/2×** inspection are still necessary. WSLg GTK scaling is not proof that 4K desktop dock, panels and third-party apps render correctly or at 60 FPS. Installed authenticated user preference persistence after a genuine reboot remains outstanding; hardware GPU acceleration intentionally remains the final Stage 5 gate. Engineering completion percentage remains ~75% until new live evidence.

## 21 November 2026 — Responsive Welcome and optional cloud 4K/2× evidence collection

**New responsive window behavior:** `welcome.py` now derives its maximum and minimum requested size from **logical GTK screen dimensions**, which shrink at GDK_SCALE=2. On narrow logical screens (<900 px) it uses a **single-column** app-card/search-results grid, a narrower sidebar, smaller icon and compact spacing, instead of imposing a minimum 680×460 pixel Welcome window that can overflow a 1366×768 display at 2×. Normal 1080p and 4K layouts remain two-column. `tests/validate-welcome-live-themes.py` checks geometry at 1920×1080, 960×540, 683×384, and 640×480 logical dimensions and verifies the real GTK window scale at 1×/2×. Full GTK runtime tests pass.

**Improved cloud evidence:** Existing `.github/workflows/iso-smoke.yml` can now be dispatched at **1920×1080 or 3840×2160** with explicit, restricted modes; 4K uses 3 GiB RAM in a diskless standard-VGA QEMU TCG guest. It captures actual framebuffer stages plus a guest tty2 read-only Xfconf query of `/Gdk/WindowScalingFactor` for later visual review. No GL acceleration, physical storage, local sudo, driver/compositor mutation or password entry is involved. Successful scripts alone do not prove 4K/2×, dock or app readability: screenshot and guest result must be inspected.

**Acceptance:** New source and CI changes need automated ISO build + 4K smoke test; do not claim completed Stage 5 from source geometry/GTK tests. Existing cloud-built 1080p full-desktop proof remains valid. Hardware acceleration remains the last Stage 5 qualification task, Stage 5 still ~75% engineering estimate.

**Final non-GPU source regression outcome:** Full `bash tools/run-local-source-qa.sh` finished with **PASS** after the responsive layout and auto-scaling changes, including actual 1× and 2× GTK Welcome/Appearance windows, responsive single-column card placement, all five wallpaper/theme rasterizations, native Xfce user-state recovery across private daemon sessions, keyboard/app regression and QEMU safe EDID flags. Log: `.vm-state/stage5-4k-source-final.log`. Separately confirmed real WSLg GTK screen geometry: at 1920×1080 physical, GDK_SCALE=1 reports 1920×1080 logical, and GDK_SCALE=2 reports 960×540 logical. No claim of complete new ISO runtime acceptance until cloud build and 4K guest inspection.

**Additional real Xfce persistence regression (isolated, not reboot):** `tests/test-real-xfconf-session.py` now also applies Titan Pearl against the **actual** private xfconfd daemon and verifies its Xfwm theme, Papirus icon setting, and managed GTK CSS across three independent DBus sessions. It deliberately removes theme and icon keys in the second session and verifies `appearance.py --sync` restores them while preserving byte-identical rollback history and user stylesheet. PASS. This materially strengthens per-user preference durability without touching real installed users, but is **not** a full TitanOS reboot qualification.

## 21 November 2026 — Compact Appearance panel controls at actual GTK 2×

Found that the existing Appearance window pinned theme Restore, Motion, Xfwm shadow presets and 1×/2× scaling controls below the theme scroller, which can extend **below the screen at 2× GTK scaling** even though the theme choices themselves scroll. Updated the **existing** `appearance.py` (no replacement app) to compute default and minimum sizes from GTK **logical pixels**, constrain the GTK window to fit the current monitor, and move Restore/Motion/Effects/HiDPI/info into the same scrolled content **only on compact logical displays**. Large-screen Appearance retains its original pinned-controls layout, all five themes, rollback and functional callbacks. `tests/validate-premium-gtk-ui.py` now realizes the real GTK window at both GDK_SCALE=1 and 2, asserts its actual negotiated dimensions fit the logical screen, checks controls are nested in the scroll region on compact displays, and confirms a real vertical adjustment is scrollable. GTK runtime passed. These source-only changes are not in ISO `d6ff09889da6` currently undergoing its separate cloud 4K test. Hardware GPU and host storage remain untouched.

**2026-11-21 4K runtime acceptance:** Cloud QEMU TCG smoke `44892320967` proved a real 3840×2160 framebuffer **and actual Xfce 2× GTK scaling readback**, but did **not** pass the actual desktop test: early wallpaper drew; middle/late images showed black/unpainted desktop and Welcome body under standard VGA software emulation. Captured all three evidence PNGs in `docs/evidence/stage5-cloud-4k-*`. No installed user reboot/GPU acceleration claim. A strict non-GL Virtio alternative test was added to the cloud workflow, **pending actual execution and visual verification**; GPU hardware remains deferred to the final Stage 5 task. Stage 5 stays 75% planning estimate with 25% remaining; overall ~79%, Stage 6 0%.

## 21 November 2026 — Verified 4K non-GL Virtio UI, GitHub Release permission fallback

A 4K **software-emulated, non-GL Virtio** QEMU test `44893226529` showed actual desktop wallpaper, top bar, dock and the fully painted TitanOS Welcome window, with Xfce GTK 2× readback. Evidence: `docs/evidence/stage5-cloud-4k-nongl-virtio-welcome-20261121.png`. Standard VGA at 4K remained black/unpainted, and the attempted Thunar shortcut opened Xfce Application Finder rather than proving File Manager. Improved the disposable cloud test to launch Appearance and Files from allowlisted guest tty2 commands. No experimental GL driver or host setting changed.

The ISO build `44892125988` produced a checksum-verified 1.807 GB image, but **GitHub Release publication failed HTTP 403**. Added a secure fallback to preserve future compiled private ISO as commit-pinned Actions artifacts before release creation (artifacts retained for 7 days), and local no-sudo provenance-verified artifact resolver/downloader. The fallback must still be verified in a **new successful workflow** before saying the latest ISO is available. Source checker includes offline rejection of non-ancestor artifact commits and mismatched artifact names.

Stage5 remains at **~75% planned progress / ~25% remaining**; Stage 1–4 100% alpha milestone, Stage6 0%, weighted alpha-stage estimate **~79%**. Real installed-session reboot, complete 4K app validation, compositor effects, sustained FPS, and last-stage hardware acceleration are not signed off.

## 21 November 2026 — Six real appearance themes, original identity protection and dynamic App Hub (Stage 5)

The existing project now has six selectable Appearance entries: **Titan Original**, Obsidian, Aurora, Pearl, Imperial and Cosmos. The authentic 3840×2160 original `cinematic-blackhole.png` has SHA-256 `4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d`, remains byte-identical and is backed up under `.vm-state/backups/stage5-original-20261121`. The original raster itself still contains the historical "Abhi's OS" lettering; the user has not yet provided their reference video, so the image has **not been redesigned or overwritten**. Other OS branding remains TitanOS — Powered by Abhiram R Ajay. New Xfce profiles initially use the original wallpaper, while existing profiles retain their choices. Six-way switching updates actual Xfce wallpaper/workspace keys, Xfwm decorations, per-user GTK3 CSS, supported GTK4 light/dark setting, panel/dock accents and native icon theme transactionally.

Added four genuine optical-size-aware vector icon families (Obsidian, Aurora, Pearl, Imperial): **232 new SVGs**, generated deterministically from Titan-Cosmos without altering the original icon assets. The original and Cosmos share the existing native icon family; Pearl uses the light Papirus fallback. Runtime icon resolution tested actual 16/24/64 device pixels and source correspondence, plus all six real GTK Appearance/Welcome palette UIs and native 4K bitmap/vector rasterization. GTK3 app stylesheets parse; simulated Xfconf rollback and genuine isolated daemon-session persistence pass. `tools/generate-theme-icons.py`, `tests/test-theme-icon-families.py` and CI preflight/ISO artifact verification track this implementation.

The existing Welcome App Hub now retains its ten real featured launch cards **and** enumerates the actual installed desktop entries using `Gio.AppInfo.get_all()`. It respects hidden/NoDisplay entries, deduplicates desktop IDs, matches installed apps by name/category/description, renders their actual declared icons, and launches them via Gio's supported native launch mechanism. Xfce Application Finder, GNOME Software/PackageKit, user shortcuts and existing package management are unchanged. Runtime regression tests use a temporary non-launching desktop-entry fixture.

For an explicitly requested 4K guest without manual video-adapter selection, the QEMU launcher now prefers **non-GL Virtio-VGA** instead of the previously black-painting standard VGA path; the 1080p default is unchanged. This preference is grounded in earlier actual cloud-QEMU 3840×2160/2× screenshots, NOT native GPU acceleration or frame-rate proof.

**Acceptance boundary:** local full source QA and real GTK window checks passed. A new cloud ISO containing these six-theme/assets/App Hub changes still requires static package verification and genuine 1080p/4K GUI inspection. Do not claim authenticated installed-system reboot persistence, 4K sustained 60 FPS, native GPU acceleration, or full-window blur/minimize physics. Hardware acceleration remains the LAST Stage 5 gate as requested. Stage 5 sign-off is still incomplete; Stages 1–4 remain at defined alpha milestones, user storage and physical disks untouched.

## 21 November 2026 — Four functional utility apps + complete themed featured icons

On top of the six-theme/source work at Git commit `075d37f`, added real packages `parole` (video/music), `ristretto` (photos), `galculator` (calculator) and `gsimplecal` (calendar) to the existing Debian live-build package list. Welcome App Hub retains ten established cards and now includes all four real launch commands (14 total), still dynamically discovering the installed applications via Gio. Added four original premium scalable SVG app symbols, six alias IDs for the real desktop entries and matching variants in all four recolored icon themes: **272 total new theme-specific SVGs** (4 × 68) plus the preserved original and Cosmos family. Test `tests/validate-app-hub.py` verifies every Featured App icon in all five real icon packages. The new `scripts/release-check.sh` demands all four packages in the rebuilt ISO manifest, so no placeholder apps can be passed off as installed. A full `tools/run-local-source-qa.sh` run PASSED with 398 checked source UI asset files, native WSLg GTK window/icons, all six themes and real Xfce settings persistence. `docs/SIX-THEME-UI.md` describes the implementation. This is source work until a newly built image carries the packages.

GitHub Actions ISO build `44899753220` (previous six-theme changes without the later four utility packages) **completed successfully** with static image checks and a private ISO workflow artifact. New 4K/QEMU non-GL Virtio smoke run `44900990288` has been dispatched to check its live Xfce desktop, saved theme state and Original/Imperial switches; do **not** assume results until captured frames are inspected. The next separately triggered build must package the four additional utility apps. The prior local ISO and physical disks remain untouched. True installed-system reboot persistence, compositor-dependent full-window blur, real GPU 4K frame rate and real hardware acceptance are **not certified**, with hardware GPU testing deliberately LAST. Stage 5 remains incomplete until these gates have evidence.

## 21 November 2026 — Six-theme 4K real-App acceptance review, 21:15 IST session

Rechecked clean existing TitanOS branch `a86f637` and ran the **full** local `bash tools/run-local-source-qa.sh` with exit code 0; log `.vm-state/stage5-2115-full-source-qa.log`. This includes six themes and their reversible Xfce/GTK settings, 272 variant SVG app/status icons plus the untouched original family, native GTK 1×/2× rendering, 14 real featured launcher targets, Gio installed-app discovery, four new package-list entries, source/build safety checks and real isolated Xfconf daemon persistence. The local `titanos-amd64.hybrid.iso` remains an earlier build and has **not** been replaced.

Downloaded artifacts from successful cloud runtime QEMU non-GL smoke `44920104014` (1920×1080, branded Titan Original full desktop) and `44920101231` (actual 3840×2160, 2× GTK Xfconf readback). Visually inspected **real TitanOS Appearance panel** with Titan Original/HiDPI/effects controls, **real Thunar folder window with working sidebar/folder icons**, dock, top bar, Welcome and original wallpaper. Preserved unscaled evidence under `docs/evidence/stage5-six-theme-4k-{appearance,thunar,original,original-state}-20261121.png`, sourced from private workflow artifact `titanos-cloud-boot-14`. Cloud theme switch saved Imperial but its synchronous `xfdesktop --reload` timed out; saved state later returned to Original. The newer nonblocking desktop refresh source `3feb6c7` with regression `a86f637` specifically addresses that fatal wait, but has **not** yet passed the new ISO's 4K guest-switch verification as of this entry.

These genuine VM tests justify raising the conservative **Stage 5 alpha engineering/acceptance estimate to ~80% (20% left)**, **not** signing it off. Stages 1–4 remain 100% at their defined alpha milestones; Stage 6 is 0% signed off; 4/6 completed milestones (67%), about 80% equally weighted alpha-stage estimate. Unverified Stage 5 gates: runtime six-theme post-refresh verification in a NEW ISO, every third-party app at 4K, persistence across authenticated installed-system reboot, compatible full-window compositor animations/blur, measured 4K desktop FPS and safe actual GPU acceleration (intentionally last). The new unattended private GitHub ISO run `44920664420` was still building during this review. User's Windows installation/physical disks/external drives and original artwork were not touched.

## 21 November 2026 — Stage 5 latest-wins theme refresh and deeper VM acceptance

Inspected private QEMU artifact from successful run `44922490078`: the genuine 1920×1080 desktop rendered real Galculator, Gsimplecal, Ristretto and Parole application windows (no claim of media playback, formula accuracy or physical hardware use). Inspected run `44922497592`: real non-GL Virtio 3840×2160 desktop and 2× GTK, Appearance controls and Thunar; Imperial and Original selections each returned a successful CLI message and saved the intended current theme. However **visual repaint lagged**: the initial Imperial screenshot still showed the old wallpaper, and the Original screenshot showed Imperial even though the saved user-state JSON said Original. This is NOT a clean 4K theme-switch acceptance.

Implemented a **per-user serialized refresh worker** `refresh-desktop.py` and changed existing `appearance.py` to queue atomic UUID generation requests rather than launching unordered simultaneous `xfdesktop --reload` / `xfce4-panel -r` commands. Workers use a per-user `fcntl` lock and last-completed-generation marker, coalescing superseded theme requests, limiting each fixed Xfce command to 60 seconds, never declaring failed/timeout commands complete and never blocking the user's theme choice. Does not change compositor, drivers, physical disks, saved theme data, or rollback logic. Added isolated `test-theme-refresh-queue.py` to verify newer requests win, duplicate refreshes are skipped and failures remain pending; updated `test-premium-appearance.py` to ensure UI calls only start an unprivileged detached worker.

Added guest allowlisted **read-only** Xfconf wallpaper query and extended disposable cloud 4K smoke checkpoints to inspect Imperial after additional settling time, compare the saved Original ID with the actual Xfce wallpaper property, and capture a later settled Original desktop image. This is diagnostic and is **not** proof that the new worker works until a newly compiled ISO with these changes actually boots and visually passes. The full local `bash tools/run-local-source-qa.sh` passed with exit code 0, including all six GTK themes, 268 native icon runtime checks, 52 real launcher discovery checks, 4K source rasters, Xfce persistence, and new refresh-worker tests. Log: `.vm-state/stage5-theme-refresh-source-qa-20261121.log`.

Stage 1–4 stay 100% at defined alpha milestones; Stage 5 remains **~80% estimate / ~20% pending**, Stage 6 **0% signed off**. Remaining: new ISO live validation of serialized theme repaint; all-app 4K dock/launcher/window tests; real installed-system profile persistence after an authenticated reboot; compositor limits (true full-window blur/minimize physics not offered by Xfwm4); sustained 4K FPS and stable hardware GPU acceleration (user's last Stage 5 gate). User's original wallpaper and installed Windows/physical disks are unchanged.

**Additional isolated-process regression and 4K application test readiness (21 Nov):** Added `tests/test-theme-refresh-process.py`, which actually starts two independent Linux refresh worker processes against fake Xfce binaries in a temporary home directory. Their commands are strictly serialized (no overlapping desktop reloads) and the final durable completed generation is the newer Original theme. PASS; the subsequent full source QA also completed exit 0 (`.vm-state/stage5-theme-refresh-process-qa-20261121.log`). Extended optional cloud `test_apps` to permit both vetted 1920×1080 and 3840×2160 non-GL QEMU guests; updated allowlist regression passed. This enables **future real 4K** image viewer, calculator, calendar and media-player screenshot inspection; does not assert they have already been tested at 4K. The cloud ISO build for commit `4f6b883` is separately in progress and must pass before runtime re-qualification.

**Verified new ISO packaging checkpoint (21 November):** GitHub Actions workflow run `44924828523` finished **successfully**, building a 1,806,630,912-byte Debian 13 TitanOS hybrid ISO from commit `4f6b8838922b0f9493a45060cf1cda8e5b0a3a0e`. The CI log explicitly confirms SHA-256 success, both BIOS and UEFI boot catalog entries, the required package manifest and **398 matching bundled UI/graphics assets**. Private Actions artifact `titanos-iso-4f6b8838922b0f9493a45060cf1cda8e5b0a3a0e` was preserved as ID `14716006219`. Optional GitHub prerelease publication still returned HTTP 403; the supported artifact fallback worked and the workflow concluded success. A fresh diskless QEMU **3840×2160/non-GL Virtio/4K utility-app** runtime test `44926345169` was dispatched from the present branch against this exact artifact, **in progress at this checkpoint**; do not claim final 4K theme repaint or apps acceptance until screenshots and guest state are examined. A separate laptop cache fetch was launched without altering the old working ISO. Stage 5 remains ~80% engineering estimate; installed authenticated reboot, advanced compositor, 4K sustained FPS and stable hardware acceleration are NOT signed off.

## 21 Nov 2026 — Correct stale slow local preview (Stage 5)

The user reported the locally opened TitanOS UI looked outdated, incomplete and unacceptably slow. Diagnosis: `scripts/launch-titanos-preview.sh` automatically fell back to a checksum-valid **older Alpha 0.4 ISO** and ran it on Windows/WSL with **software TCG graphics/CPU emulation**; this is NOT a representative performance test and did not show all current Stage 5 features. A prior ~1.8 GB private artifact download was stalled for 40 minutes with **no output file**; that individual project-only transfer process was terminated without touching older ISOs or the host.

**Correction:** The one-click preview launcher now derives the most recent tracked OS source commit from `config/includes.chroot` / `config/package-lists`, requires a matching `.vm-state/cloud-releases/cloud-<sha12>/titanos-amd64.hybrid.iso` with an intact SHA-256, and otherwise **refuses to mislabel a legacy ISO as today's TitanOS**. Old Alpha ISO remains intact and is only selectable with explicit `TITANOS_PREVIEW_ALLOW_LEGACY=1`. The Actions artifact helper now imposes a 20-minute timeout on stalled `gh run download` without changing the saved ISO. The existing launcher stays diskless, 1536 MB/2 vCPU, software TCG and 1920×1080; unsafe nested KVM and GL drivers were NOT enabled.

**Latest real image evidence:** successfully rebuilt six-theme ISO `44924828523` from `4f6b883`; 4K cloud run `44926345169` completed successfully. Visual review shows Titan Original's original black-hole artwork visibly restored after Imperial and 4K/2× Appearance, Thunar, Galculator, calendar, image viewer and media player windows rendered. Six sources and original wallpaper SHA-256 `4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d` are preserved. This is **not** a claim of stable local performance: CPU virtualization on this WSL host previously caused service freezes and no real hardware-accelerated 60 FPS acceptance has been demonstrated. Do not mark Stage 5 100%. This work intentionally does not modify physical disks, Windows boot, user data or GPU drivers.

## 21 Nov 2026 — Stage 5 six-theme actual Xfce daemon integration

Expanded `tests/test-real-xfconf-session.py` to run a full eight-switch sequence **Original → Obsidian → Aurora → Pearl → Imperial → Cosmos → Original → Pearl** against a genuinely running **private xfconfd daemon** (not mocks, not the user's Xfce session). For every switch, compare actual Xfconf icon family, XFWM window chrome and Xfce wallpaper path to source theme definitions, and read the atomic current-theme ID. Then repeat across two fresh D-Bus/xfconfd sessions, verifying saved HiDPI 2×, reduced motion, balanced shadows, preserved custom CSS/rollback and recovery after deleted Xfconf entries. **PASS.** Full `bash tools/run-local-source-qa.sh` passed with exit 0, including GTK app, icons, accessibility and QEMU device guards; `.vm-state/stage5-six-theme-real-xfconf-full-qa.log`. Original source wallpaper remained untouched. This improves real six-theme source/integration acceptance but **does not** prove installed OS reboot or GPU performance. Stage 5 remains ~80%, Stage 6 not signed off.

An experimental streaming transfer for the private 1.8 GB Actions ISO was unable to produce a practical sustained laptop download; it was stopped, its temporary bytes cleaned, and no working ISO altered. Only tested source changes are being committed. User's Windows, UEFI, GPU driver, physical storage and existing installed QCOW2 remain untouched.

## 21 Nov 2026 — Stage 5 graphics-driver feasibility (WSLg scope only)

Read-only test `tools/probe-stage5-wslg-gpu.sh` used the same build-root GLX Mesa library to inspect **unmodified default** renderer (llvmpipe, Accelerated: no) and a second **process-local** `GALLIUM_DRIVER=d3d12 MESA_LOADER_DRIVER_OVERRIDE=d3d12` renderer (D3D12 Intel Iris Xe, Accelerated: yes). Both passed, without changes to Windows, global Mesa config, GPU drivers, bootloader or external disk. Guard test `tests/test-stage5-gpu-probe.py` prevents the diagnostic becoming a host/VM configuration change. This is a real WSLg host acceleration capability, **not** TitanOS guest acceleration or a full-desktop 4K/60 FPS benchmark. See `docs/STAGE5-GPU-EVIDENCE.md`.

An isolated GPU-aware development X11/Xfce preview did render the actual Titan Original black-hole artwork, but panel/plugin resource paths were incomplete and it was **not** accepted as a working TitanOS desktop. The experimental nested-preview sessions were stopped, and temporary Xephyr/PRoot packages removed from the WSL development distro. The source repo and installed system are unchanged beyond the documented diagnostic/test files. Stage 5 remains ~80% alpha milestone estimate, Stage 6 0% signed off. Outstanding requirements: actual installed-user reboot, supported native window effects, sustained real 4K performance and the final in-guest hardware acceleration gate.

## 22 Nov 2026 — Installed UEFI greeter validated twice without any disk writes

Automated the existing installed TitanOS QCOW2's **non-destructive UEFI graphical login test**, retaining the old disk, original black-hole wallpaper and NVRAM without modification. `scripts/smoke-installed-greeter.sh` now independently boots QEMU with `-snapshot`, TCG, non-GL Virtio at 1920×1080, and a **temporary copied UEFI variable image**; it polls QMP until the graphical login overlay actually paints and rejects the initial black/wallpaper-only frames. Real screenshots visually inspected. `tests/verify-installed-uefi-greeter.py` checks 42 untouched wallpaper pixels (MAE **0.00**) plus centered login UI (difference **58.64**) and verifies the original art digest; negative regression rejects black/wallpaper-only false positives. Source guard `tests/test-installed-greeter-runner.py` disallows physical disks, elevated commands, KVM/GL, installer and credential entry.

**Two actual independent boots PASSED:** 1536 MiB / 2 vCPU → **95 sec** to graphical greeter; 2048 MiB / 4 vCPU → **90 sec**. Doubling vCPUs barely improved the software TCG boot, so conservative defaults are retained. Both runs finished with original 6.6 GB QCOW2 and UEFI NVRAM SHA-256 hashes **unchanged**. Evidence `docs/evidence/stage5-installed-uefi-greeter-ephemeral-20261122.png`; full acceptance boundary `docs/STAGE5-INSTALLED-GREETER.md`. Separate ephemeral GitHub runner KVM probe run `44938157577` returned **KVM_READY: NO** (device exists but unprivileged access denied), so no permission bypass or host acceleration changes occurred. This proves the older installed system's greeter and preserves original branding, **not** the current six-theme installed desktop's authenticated preference persistence or accelerated 60 FPS. Stage 5 is still open pending those critical gates.

**Private artifact laptop-transfer diagnosis (22 Nov):** The private source-matched ISO is preserved and verified on GitHub Actions; the laptop cannot fetch it reliably using the existing `gh run download` route. A **controlled 64 MiB transport probe** (GitHub Actions run `44938379032`, private artifact `14720487762`, one-day retention) successfully created and published a sha256-protected chunk in the cloud, but a timeout-limited `gh run download ... --name titanos-stage5-transfer-probe-part-000` on the Windows/WSL laptop **failed after 180 seconds** and left **no local bytes**. This proves it is not merely the 1.8 GB full ISO size causing the stalled client transfer. Do NOT waste resources on 29 sequential 64 MiB chunks or replace the checksum-valid older local ISO. Latest Stage 5 source changes are nevertheless saved to the current Git branch, and automated cloud ISO builds still run separately. This unresolved transport issue also blocks replacing the stale laptop preview with the latest ISO; it does not affect cloud builds or the underlying six-theme source.

## 22 Nov 2026 — Stage 5 continuation: full QA and honest fast GTK preview

- Reconnected directly to the existing Windows/WSL development machine and clean `feature/cinematic-wallpapers-and-installer-guard` branch. Full `bash tools/run-local-source-qa.sh` **PASSED** in 138.74 sec with exit code 0 (log `.vm-state/stage5-20261122-continuation-qa.log`). Checks covered all six real Xfce theme settings, original wallpaper integrity, 4K artwork, GTK Welcome/Appearance, 14 featured launch targets, Gio discovery, native icons, installed UEFI greeter evidence, package manifests and safe QEMU video configurations. **This is source/runtime regression evidence, not a booted latest ISO or installed reboot.**
- Introduced `scripts/preview-stage5-ui.sh`, which launches the *actual current Welcome GTK source* directly in WSLg, stores any preview state only under ignored `.vm-state/stage5-ui-preview`, and supports optional six-theme palette selection. It keeps the existing ISO, installed guest, Windows theme, user account XDG settings, devices and source art untouched. Actually launched the Welcome GTK process and verified it stays running; `bash -n` and `--help`/invalid-theme validation cover CLI behavior. This is an **honestly labeled UI-only design preview**, NOT a booted TitanOS system, working installed app set, dock, native compositor, or GPU/FPS qualification.
- Diagnosed local artifact transport against a verified successful SHA-matched cloud build: Actions `44938822127`, source commit `6f871f2`, private artifact ID `14720269103` (1.806 GB). Direct authenticated GitHub API correctly yielded a short-lived Azure Blob redirect. Windows curl successfully transferred an initial 64 KiB range (HTTP 206, 3.62 sec), but a controlled 8 MiB range fetched only **2,227,089 bytes in 60 sec**, then timed out (curl 28), with partial probe bytes deleted. This is too slow for a reliable 1.8 GB local fetch; **no legacy ISO was overwritten** and no download was falsely reported complete. Do not spin through many fragments blindly.
- **Stage 5 remains ~80% estimated**, NOT complete. Outstanding: current six-theme ISO locally accessible, a genuinely installed and authenticated reboot with saved settings, full-session compositor/performance inspection, sustained 4K responsiveness, and finally safe in-guest GPU acceleration; full-window blur/minimize physics are not supplied natively by the current Xfwm4 compositor. The Stage 1–4 alpha milestones and Stage 6 status are unchanged. No physical storage or GPU driver was changed.

## 22 November 2026 — Stage 5 Welcome launch-cost reduction and six-theme runtime harness

- Updated existing `welcome.py` without replacing the desktop: defers native Gio installed-application widget creation until the Applications page is first selected; avoids repacking an unchanged GTK card grid for repeated identical queries; uses a debounced Gio.AppInfoMonitor callback to refresh installed entries after package changes, with cleanup on window destroy. The 14 existing featured launch cards and all six theme palettes remain intact. `tests/validate-welcome-live-themes.py` now asserts zero native catalog scans before app selection, one scan on first selection, reuse on repeat selection, a live metadata-notification refresh, and disconnect of monitor/timer. Real WSLg GTK 1×/2× runtime tests PASS; this is **not a whole-desktop performance benchmark**.
- Added six allowlisted `appearance.py --apply` actions to the existing guest-only Perl UI helper (Original, Obsidian, Aurora, Pearl, Imperial, Cosmos). Optional GitHub Actions `test_themes` runs seven 1080p non-GL, diskless user theme selections ending with restoration of Original, and captures both actual graphical desktop and read-only saved state for independent inspection. It is source/test instrumentation; **no new cloud result is claimed until the workflow runs and actual images are inspected**.
- The original 4K black-hole wallpaper and all six user themes remain unchanged; no host partitions, external SSD, local installed QCOW2, graphics drivers, bootloader, or existing working ISO were modified. Installed-user reboot persistence, real hardware GPU frame pacing/blur and 4K 60 FPS remain Stage 5 acceptance blockers; hardware GPU validation stays LAST by owner request. Stage 5 estimate remains ~80%, not complete.

**22 Nov reproducible Welcome latency benchmark:** Added `tools/measure-welcome-construction.py` and WSLg wrapper, comparing the pre-optimization `3656978` source with current `fa969bd` using the genuine GTK constructor without booting QEMU. First six-sample medians were **1721.53 ms → 520.37 ms** (~69.8% lower); repeat via the tracked benchmark measured **1768.9 ms → 554.3 ms** (~68.7% lower). This supports *native Welcome object-construction* responsiveness only, not full OS boot time, real GPU, icon paint, live 60 FPS or installed-session durability. See `docs/STAGE5-WELCOME-PERFORMANCE.md`. Stage 5 remains ~80% pending actual runtime signoff.

## 22 Nov 2026 — Stage 5 real cloud results: XRandR timeout and incomplete 1080p GTK paint

- Verified cloud ISO build `44942820131` from source `fa969bd`: **SUCCESS**, SHA256 and static BIOS/UEFI/package checks PASS, **398** exact graphical/UI assets. The 1,806,630,912-byte image is preserved as private artifact `14722862236`. This build includes the measured ~69% Welcome GTK constructor optimization but **predates the XRandR fallback added below**.
- Downloaded and cryptographically checked two cloud screenshot artifact ZIPs without replacing the laptop's older working ISO. **Six-theme live guest run `44942849064` succeeded at screenshot collection but FAILED full theme switching acceptance**: Original/Obsidian/Aurora screenshots were identical despite changing saved state; Pearl raised `subprocess.TimeoutExpired` from `xrandr --query` (8 seconds) and did not save Pearl; Imperial/Cosmos later saved preferences while painting lagged; final Original reverted correctly in both saved state and actual wallpaper.
- **Fresh ISO GUI smoke `44944121661` succeeded as a 1920x1080 QEMU screenshot artifact but FAILED full desktop visual acceptance**: genuine wallpaper and Welcome titlebar visible, GTK window body unpainted in the captured frame. Do not mistake image dimensions or a green CI result for complete GTK desktop usability. See `docs/STAGE5-CLOUD-RUNTIME-FINDINGS.md` with actual screenshots and artifact references.
- New **source-only repair** uses a recent (<15 min), strictly validated same-DISPLAY/XRandR monitor snapshot when a later XRandR subprocess temporarily times out; invalid, unrelated or stale monitor snapshots are rejected. Source regression reproduces the Pearl timeout and proves safe recovery. The disposable cloud 1080p workflow now records a second GTK framebuffer 120 seconds after the prior final capture for visual acceptance, not merely a titlebar. Hardware/GPU/installed QCOW2 remain untouched.
- **NOT finished**: current fix requires a new ISO and live check; all six themes must visibly repaint; logged-in installed guest reboot/4K all-app performance and hardware GPU are still not verified. Stage 5 remains ~80%, Stages 1–4 100% alpha, Stage 6 0%, 4/6 milestones, ~80% weighted alpha progress (not production readiness).

## 22 Nov — measured late-boot recovery and stricter real-pixel Stage 5 acceptance

The 1080p cloud framebuffer that showed only a TitanOS Welcome titlebar had a measured **0.00 center difference** from the original wallpaper. Independently retrieved/checksummed cloud run `44945786037`'s **later** screenshot and confirmed the Welcome body is fully visible (wallpaper exterior difference **0.00**, center difference **34.40**, 23/63 changed samples). This demonstrates a slow software-TCG initial render—not permanent UI disappearance. New source-only `tests/verify-live-welcome-frame.py` rejects the earlier false-positive and requires live theme-specific background and central application content; its own black-frame, wallpaper-only, wrong-theme and synthetic-painted regression tests pass. The cloud smoke workflow now uses that validator as an acceptance gate and retries real theme repaint up to a bounded limit rather than returning green on a merely saved preference. Original artwork SHA256 unchanged. The five additional themes now have losslessly pre-rendered 4K PNG backgrounds (commit `bf2a007`) to substantially reduce per-theme decode cost, but **no revised ISO live six-theme success or installed-user reboot/GPU signoff is yet claimed**. Stage 5 remains unfinished.

## 22 Nov — KVM-accelerated installed TitanOS greeter is verified without writes

The laptop's Debian WSL now exposes a functioning KVM device. Independently
booted the existing **older** installed QCOW2 with KVM enabled/present, UEFI,
non-GL Virtio 1920x1080, `-snapshot` and a **temporary copy** of OVMF
variables. The actual graphical greeter screenshot passed the original-art
pixel verifier (background MAE **0.00**, centered login UI difference
**58.64**). Original 6.6 GiB QCOW2 SHA256 **unchanged** after QMP shutdown.
No Windows disk/SSD, graphics driver or host bootloader touched. Evidence
and exact limits: `docs/STAGE5-LOCAL-KVM-BOOT.md`. KVM virtualizes CPU;
**guest hardware-accelerated graphics is still NOT verified**: EGL-headless
reported no accessible DRM render node and GTK-OpenGL could not find
libEGL.so.1. No security permission changes or driver installation made.
The cloud fresh two-authentication installed-profile run
`44947358162` and updated 4K PNG ISO build `44947358089` remain
separate acceptance checks. Stage 5 is not complete.

**22 Nov — verified fast KVM live GUI and safe preview selection:** The
checksum-verified **legacy** TitanOS ISO booted locally under genuinely
enabled KVM with no guest/host disk attached and rendered the complete 1080p
Cosmos desktop, Welcome, branding, panel and app dock. Actual screenshot
passed the theme-specific pixel check (Cosmos exterior MAE **0.29**,
Welcome center **14.53**, 10 marked samples). The original-only poll
was inapplicable to this legacy Cosmos-default image; the correct Cosmos
comparison **passed**. The guarded preview launcher now chooses **KVM by
default only if accessible**, falling back to TCG when unavailable; explicit
TCG fallback remains for WSL stability. Source-matched-ISO verification
still refuses to present the older build as the new one. Hardware GPU still
blocked; no host driver/permissions/disk changes. See
`docs/STAGE5-LOCAL-KVM-BOOT.md`; Stage 5 remains open for current-ISO,
two-authenticated-boot persistence and native 4K GPU signoff.

## 22 November 2026 — Current ISO running on the laptop with six verified themes

Build `44947358089` produced the current TitanOS guest image. Its 403 checked graphics and UI files matched source. The full private artifact reached the laptop. The extracted ISO passed SHA-256 (`a2d3f3afbc25e8614181c8a6958351efb10525e932cb30a31bc281ccd56fd407`) and both BIOS and UEFI boot catalog checks. The ordinary preview launcher selected this image and booted it with KVM CPU acceleration at 1920×1080.

All six themes rendered in the running desktop. For Original, Obsidian, Aurora, Pearl, Imperial and Cosmos, the sampled pixels around the Welcome window matched the respective artwork with mean error 0.00. The Welcome body also rendered in every capture. The test returned to Titan Original and left it on screen. A stricter comparison detected an intermediate stale dark wallpaper before the correct Aurora wallpaper appeared. Some switches took multiple seconds to settle. See [six captures of the local desktop](docs/evidence/stage5-current-six-themes-local.png).

The five new native 4K PNGs decoded in 50–61 ms on the development laptop, compared with 624–774 ms for their source SVGs. Each PNG decoded to identical pixels. The independent cloud 4K run `44948766798` captured calculator, calendar, image viewer and media player windows and the return from Imperial to Original. The cloud 1080p software-emulation sweep `44948756523` stopped at Obsidian. These tests measure specific outcomes; sustained 4K frame pacing and hardware GPU acceleration are still open.
