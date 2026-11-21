# Stage 5 — Local KVM-accelerated installed guest evidence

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
