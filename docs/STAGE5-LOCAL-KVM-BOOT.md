# Stage 5 — Local KVM-accelerated installed guest evidence

## 22 November — reproduced GNOME Software refresh stall under both vCPU configurations

- **2-vCPU local KVM:** GNOME Software started in a genuine ISO guest but remained at `Refreshing Data`. Screenshots from independent captures stayed byte-identical with frozen panel clock; Alt+F4/guest VT switching did not visibly respond. QMP misleadingly reported running; two KVM vCPU threads each consumed roughly 77–79% host CPU. Closed this **diskless** VM via QMP and released memory.
- **1-vCPU local KVM:** booted a complete 1920×1080 original-theme desktop and then launched GNOME Software via `Super+A`; it also stopped progressing on `Refreshing Data`. Two snapshots separated by about 36.5 seconds matched exactly at SHA-256, and tty2 switch did not change the framebuffer. This eliminates the assumption that one vCPU alone fixes the hang. Do not blame a particular component (WSL nested KVM, kernel, PackageKit, network or GNOME Software) without guest logs or an independent non-KVM reproduction.
- **New QA tool:** run `bash scripts/check-preview-liveness.sh` on a **running, disposable** TitanOS preview. It samples QMP PNGs 65 seconds apart by default and checks expected 1920×1080 resolution, minimum time gap and full-frame SHA256; exact identity results in **SUSPECTED GUEST STALL** instead of a false desktop pass. The script is read-only, saves diagnostics in `.vm-state/preview-liveness.*` and never restarts the VM. Different captures prove only that pixels changed, not software functionality, animation FPS or GPU acceleration. Pure Python tests `tests/test-preview-liveness.py` are part of source QA.
- Host WSLg process-scoped D3D12 probe still recognizes Intel Iris Xe as accelerated, **but this is not the TitanOS guest**. Hardware GPU, Software Center data refresh and sustained native FPS remain open. The existing ISO and Windows/external storage remain unchanged.

## 22 November 2026 — latest source-matched ISO boot and local preview correction

- The SHA-256-verified cloud release `85f905363d4d` (1,811,939,328 bytes) was booted **locally** from `.vm-state/cloud-releases/cloud-85f905363d4d/titanos-amd64.hybrid.iso` in a diskless, 1536-MiB, 1-vCPU KVM guest at true 1920×1080, using **non-GL standard VGA**. Real QMP evidence is stored in `.vm-state/stage5-85f9053-laptop-full-desktop-1080p.png`; the latest Welcome app, centered dock, panel, original black-hole wallpaper, icons and branding are actually visible.
- `tests/verify-live-welcome-frame.py --theme original` **PASS** against that local screenshot: exterior wallpaper MAE 0.00, visible Welcome center 36.84, 28 changed pixels, and background/card palette MAE 0.00/0.00. `Super+E` opened the **actual Thunar GUI**, saved in `.vm-state/stage5-85f9053-laptop-files-open-1080p.png`. This is the latest ISO, not an older source GTK mock or cloud screenshot.
- Earlier in the same session, **non-GL Virtio** with 2-vCPU KVM repeatedly stayed at an all-black 640×480 framebuffer for over two minutes; repeated boot-menu Enter did not recover. Do not equate QMP status `running` with a rendered desktop. Changed `scripts/launch-titanos-preview.sh` to default to the locally proven **standard-VGA** path, while preserving explicit `TITANOS_PREVIEW_VIDEO=virtio` for compatible VM/cloud testing; no VirGL, GPU sharing, host driver or installation changes.
- CPU-side KVM `enabled=true` is not GPU acceleration. This 1080p VM acceptance does **not** prove physical Intel Xe rendering, native 4K/60, sustained frame-time smoothness, real hardware input lag or release readiness. Keep those acceptance gates open.

### Verified actual launcher with its 2-vCPU default

The **user-facing** `bash scripts/launch-titanos-preview.sh` selected verified release `85f905363d4d` without a manual ISO path. Standard VGA + 1536 MiB + two KVM vCPUs booted a complete native 1920×1080 Xfce desktop in the visible QEMU window. Source screenshot `.vm-state/stage5-85f9053-default-launcher-2cpu-full-1080p.png`; strict pixel validator **PASS** (wallpaper MAE 0.00, window/card MAE 0.00/0.00). `Super+A` opened the actual dark GNOME Software GUI (`.vm-state/stage5-85f9053-default-launcher-software-test.png`); it remained at **Refreshing Data** over a later 32-second check, so no working catalog/install claim is made. The preview is left running for user inspection without any attached virtual hard disk.

## 22 November follow-up — actual user render-node permission and EGL probe

A read-only, unprivileged Python probe was executed on the connected Debian WSL host (user `thetechtitan`, UID 1000). It checked `os.access` and attempted **only `os.open(O_RDONLY|O_NONBLOCK)`**, not graphics initialization, changes to device permissions or guest disk attachment. Results:

- `/dev/dri/renderD128` exists but **read/write access denied** for the current unprivileged user; actual open returned `[Errno 13] Permission denied`.
- `ctypes.util.find_library("EGL")` returned **None**; `gbm`, `GL` and `vulkan` library names resolve, but their mere presence does not prove usable hardware rendering.
- User is in group `kvm` but not `render`. CPU KVM is available and the existing QEMU preview uses it; CPU acceleration **is not GPU acceleration**.
- Therefore a hardware-backed `virtio-vga-gl/egl-headless` guest cannot be safely accepted with the current unprivileged host stack. Do **not** work around access controls, enable insecure device permissions, or assert native TitanOS 4K/60 FPS based on software-rendered Virtio frames. Real hardware GPU, frame pacing and interaction remain a separately identified acceptance gate.

## Earlier 22 Nov — Virtio preview default (superseded by the later local standard-VGA result above)

The non-GL **Virtio VGA** adapter is now the default for future `scripts/launch-titanos-preview.sh` launches at 1920×1080, replacing the old standard VGA default. It has previously rendered the complete 1080p TitanOS desktop in local KVM and 4K application GUIs in disposable cloud tests. The old standard adapter remains available through the deliberate `TITANOS_PREVIEW_VIDEO=std` override. The input is strictly validated (`virtio` or `std` only); no VirGL, host GPU sharing or physical disk access is enabled. The currently running legacy preview is left unchanged.

Date: 22 November 2026. Existing Windows/WSL laptop: Intel Iris Xe graphics.
Source: the established TitanOS project, **not a newly installed ISO**.

## Verified non-destructive KVM boot

- Debian WSL exposed writable `/dev/kvm`; an isolated, paused QEMU
  `-machine q35,accel=kvm` test initialized successfully.
- Launched **only** the existing project-local QCOW2
  `.vm-state/titanos-install-test.qcow2` under
  `TITANOS_VM_EPHEMERAL=1`, `TITANOS_VM_ACCEL=kvm`,
  `TITANOS_VM_FIRMWARE=uefi`, 1536 MiB guest RAM, 2 virtual CPUs,
  1920x1080 non-GL Virtio video and headless QMP. The checked launcher
  used `-snapshot` and a temporary OVMF variables copy. No physical disk,
  Windows volume, external SSD or live ISO was attached.
- Actual QMP `query-kvm` returned **`enabled=true`, `present=true`**.
- Read the actual guest framebuffer using QMP and independently ran
  `tests/verify-installed-uefi-greeter.py`: **PASS**. Original untouched
  black-hole background MAE **0.00** and visible centered graphical
  greeter difference **58.64** at 1920x1080.
- Shut down only the disposable guest through QMP. The recorded original
  QCOW2 SHA256 manifest passed **`sha256sum -c`** afterward. The launcher
  used a copy of UEFI NVRAM; original NVRAM was never exposed for writes.
  Project evidence:
  `.vm-state/stage5-kvm-greeter-accepted.png`,
  `.vm-state/stage5-kvm-greeter-verify.log` and
  `.vm-state/stage5-kvm-boot.log` (ignored local VM state).

## Hardware graphics remains unverified

Host Intel Iris Xe is visible to Windows. The WSL guest exposes
`/dev/dxg` and `/dev/dri/renderD128`, but the unprivileged project user
cannot access the DRM render node. A **diskless, timed, non-privileged**
`virtio-vga-gl` + `egl-headless` attempt correctly failed with
**`egl: no drm render node available; render node init failed`**.
A separate GTK OpenGL backend probe could not load
**`libEGL.so.1`** in the WSL host. No system packages, user group
membership, GPU driver, Windows settings or host permissions were altered.

**Scope:** KVM proves accelerated *virtual CPU boot-to-login for the older
installed guest only*. It does **not** prove that the latest PNG-backed
six-theme ISO has been installed, that authenticated theme preferences
survive reboot, or that the TitanOS guest can sustain native 4K/60 FPS,
hardware-accelerated compositing, blur, dock animation or frame pacing.
The separate cloud-based two-login profile test remains required.

## KVM live GUI validation and safer fast-preview selection

The existing local **legacy** ISO, independently checked against its own
unchanged SHA256 manifest, booted as a **diskless** 1536 MiB, 2-vCPU KVM live
guest with 1920x1080 Virtio graphics. QMP reported KVM enabled/present.
Its real guest screenshot visibly rendered a complete **Titan Cosmos**
desktop, TitanOS branding, Welcome cards, real panel/dock/icons and live
session messaging. `tests/verify-live-welcome-frame.py --theme cosmos`
returned **PASS**: selected Cosmos exterior MAE **0.29**, Welcome body MAE
**14.53**, 10 materially changed pixels. Screenshot stored at
`.vm-state/stage5-kvm-live-cosmos-accepted.png`. The earlier automatic
**Original** check rejected this frame solely because this legacy image
starts in Cosmos; the correctly selected Cosmos validator accepted it.
The guest was stopped via QMP and no drive was attached.

`scripts/launch-titanos-preview.sh` no longer forces slow TCG on a
KVM-capable, unprivileged WSL host. Its default `auto` chooses KVM only when
the device is accessible; otherwise it uses TCG, preserving the existing
guarded RAM budget and SHA-matched ISO source selection. Explicit
`TITANOS_PREVIEW_ACCEL=tcg` remains available for unstable WSL environments;
`kvm` can be deliberately requested. Neither choice enables hardware
GPU acceleration, passes physical storage, or permits an obsolete ISO
to masquerade as the latest premium build. Local syntax/source guards PASS.

**Scope remains legacy GUI evidence**, not the new PNG-backed ISO, a
real installed-user reboot or native 4K GPU/FPS qualification.
