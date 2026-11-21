# TitanOS unattended ISO builds

This operates on the **existing TitanOS source repository**, not a second OS.
The existing Windows, WSL, installed test QCOW2, external SSD and local ISO are
left unchanged by the GitHub workflow.

## How it works

1. Pushing tracked TitanOS `config/**` or ISO build script changes to the
   `feature/cinematic-wallpapers-and-installer-guard` branch triggers
   `.github/workflows/iso-build.yml` automatically.
2. GitHub launches an **ephemeral Ubuntu 24.04 runner** and executes Debian 13
   live-build inside a privileged Debian container **on that cloud runner only**.
   This is not administrator access to the owner's laptop.
3. The workflow verifies the ISO SHA-256, BIOS/UEFI boot entries, package
   manifest and all critical graphics files against the built filesystem.
4. On success it creates a **private prerelease** named
   `titanos-iso-<first 12 commit characters>` containing the ISO and checksum.
   Each asset must remain under GitHub's 2 GiB file limit.
5. On the connected laptop, the assistant can run
   `bash scripts/fetch-cloud-iso.sh` without sudo. It selects the newest
   **successful build release in the current Git branch's ancestry**, so
   documentation-only follow-up commits do not cause nonexistent-release
   errors. It downloads/verifies that commit's ISO under
   `.vm-state/cloud-releases/cloud-<commit>/`, because the existing
   `releases/` archive is root-owned from past manual builds. No
   permissions are weakened; the currently working root ISO is NOT overwritten.
6. A separate `.github/workflows/iso-smoke.yml` can run the same
   **diskless, headless 1920×1080 QEMU framebuffer smoke test entirely
   on a cloud runner**, with a private screenshot artifact (no laptop sudo
   and no need to transfer the full ISO to the laptop). It triggers on
   this workflow's first feature-branch push and supports manual dispatch.
   Its screenshot needs visual review; no claim of GPU/FPS validation.
7. Optionally run `bash scripts/smoke-cloud-iso.sh` for a corresponding
   local, standard-VGA QEMU screenshot once the private ISO has downloaded.
   This neither mounts a hard drive nor replaces the last working image.

The build uses `actions/checkout` with `persist-credentials: false`. The
short-lived repository token is passed only to the private prerelease step,
not to the Debian container. The workflow has repository-scoped
`contents: write` solely to create that prerelease.

## Safety, charges and limits

* The workflow does **not** remove Desktop Commander's existing restricted
  command list, enable passwordless sudo, or access local administrator
  accounts, Windows drives, partitions, physical bootloaders or USB disks.
* Builds consume GitHub Actions runtime on the owner's **private repository**;
  included quota and potential charges depend on the GitHub plan/billing
  settings. Cloud network, disk, build, permission and release-asset limits may
  cause failures. Concurrency cancels superseded pending/running builds.
* Pushing docs, PROGRESS.md or ordinary test changes does **not** trigger an
  expensive full build; trigger paths are intentionally scoped to ISO contents
  and build configuration.
* Static build checks are NOT successful ISO installation, GPU acceleration,
  4K FPS or hardware compatibility evidence. Boot testing remains a separate
  acceptance gate.
* To stop automatic builds, disable **TitanOS unattended ISO build** in the
  GitHub Actions UI or remove its workflow trigger.
