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
4. On success it uploads the checksum-verified ISO, checksum, and package
   manifest as a **private GitHub Actions artifact**, named
   `titanos-iso-<full 40-character commit SHA>` with 7-day retention.
   It then attempts an optional private GitHub prerelease, named
   `titanos-iso-<first 12 commit characters>`. **GitHub may return HTTP 403**
   even when the workflow requests Contents:write; the private Actions
   artifact is the primary no-sudo fallback, not proof a release was published.
   Each ISO must be below the release's 2 GiB single-file cap.
5. On the connected laptop, the assistant can run
   `bash scripts/fetch-cloud-iso.sh` without sudo. It selects the newest
   verified source-ancestor **Actions artifact or prerelease**, even when
   docs/tests-only follow-up commits did not trigger a build. The artifact
   resolver accepts only a successful ISO workflow and exact SHA-matched
   artifact name. It downloads and verifies under
   `.vm-state/cloud-releases/cloud-<commit>/`. The previous local ISO is
   never overwritten, and the root-owned `releases/` archive is unchanged.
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
