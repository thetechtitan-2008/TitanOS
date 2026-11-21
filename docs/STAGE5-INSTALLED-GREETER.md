# TitanOS Stage 5 — non-destructive installed-system graphical boot verification

**Date:** 21–22 November 2026, Asia/Kolkata local midnight. **Subject:** The
existing **older** Stage 2 installed TitanOS UEFI test disk. It is NOT the latest
six-theme ISO, and no successful user login or post-login settings reboot is
claimed.

## Evidence and checks performed

- Started the known project-local `.vm-state/titanos-install-test.qcow2` using
  `scripts/test-installed-qemu.sh` with `TITANOS_VM_EPHEMERAL=1`,
  `TITANOS_VM_FIRMWARE=uefi`, non-GL Virtio VGA at **1920×1080**, and software
  QEMU TCG. No host physical drive, ISO installer, Windows boot volume, GL
  passthrough or external SSD was attached.
- Used an **independently copied** project-local UEFI NVRAM file. QEMU
  temporary QCOW2 overlay writes were discarded at guest shutdown.
- Visually observed the installed LightDM login box, top panel and unchanged
  Titan Original black-hole artwork; initial black framebuffer was NOT
  prematurely counted as a success.
- Preserved actual first-boot screenshot:
  `docs/evidence/stage5-installed-uefi-greeter-ephemeral-20261122.png`.
  The repeatable validator `tests/verify-installed-uefi-greeter.py` checks the
  source wallpaper SHA-256
  `4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d`,
  real 1920×1080 framebuffer, and original artwork agreement at 42 sampled
  background points (MAE = **0.00**) plus a distinct centered login overlay
  (mean channel difference **58.64**). It does not use OCR, claim
  authentication, or infer a logged-in session.
- The validator's negative regressions reject both a black screen and a
  wallpaper-only frame, preventing false-green boot tests.

## Repeated cold boots and software-TCG resource comparison

`scripts/smoke-installed-greeter.sh` independently reproduced this result
twice from a clean test start and verified the original QCOW2 and NVRAM
**SHA-256 hashes before and after each run**:

| Test | QEMU CPUs | Guest RAM | Time to visible LightDM login overlay | Result |
|---|---:|---:|---:|---|
| Default safe preview | 2 vCPU | 1536 MiB | **95 seconds** | PASS |
| Higher resource comparison | 4 vCPU | 2048 MiB | **90 seconds** | PASS |

A 5-second reduction is **not** convincing evidence of smooth interactivity
or a reason to double the default virtual CPU count. Both are still very slow
because QEMU is using software CPU emulation; these times do not measure
native hardware performance or 4K frame rates.

Original QCOW2 SHA-256 remained:
`70c7255e5ba831eb1825e6791d629a41f70e8acb25fe8c764d0a2267ed75d72b`.
Original project UEFI NVRAM SHA-256 remained:
`55a7be00c68ce16ee7a6b86ea40915c736f44e24f68b9f99b9fec17bc32ec770`.
No installed disk, Windows drive or persistent NVRAM was changed.

## Accelerator and qualification boundary

A separate read-only ephemeral GitHub Ubuntu KVM probe
(`stage5-cloud-kvm-probe.yml`, run `44938157577`) confirmed `/dev/kvm`
exists but is **not readable/writable by the unprivileged CI runner**.
`KVM_READY: NO`. We did not loosen KVM permissions, use privileged QEMU
or change Windows/WSL virtualization security. WSLg's separate process-local
D3D12/Intel Iris Xe diagnostic is a real host developer capability, **not**
TitanOS installed-guest GPU acceleration.

**Still NOT passed:** genuine authenticated login into a *new, current
six-theme installed build*, preferences preserved across a full logged-in
shutdown/reboot, supported advanced window-effects qualification, 1080p/
1440p/4K full-session frame pacing and stable hardware GPU acceleration.
These remain Stage 5 acceptance gates. The installed greeter milestone
is complete only within its explicitly stated scope.
