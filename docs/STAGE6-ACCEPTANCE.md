# Stage 6 — release acceptance plan and evidence
Started 24 November 2026. Scope: existing TitanOS 0.4 alpha, Debian 13/Xfce, no visual redesign, no physical disk writes.

## Pinned baseline
- Candidate software commit: 53a8aee57e3dc878ad8e293d0d60435c8612422d (later commits are documentation).
- Local artifact: `~/titanos-final-native/.vm-state/final-hardening/titanos-final-53a8aee.iso`; 2,141,519,872 bytes; SHA-256 `8177a89923d7b01736dc43c6ead9bff7d41ac25bea55eec6e32eb6a9146f707f`.
- Keep owner-accepted SSD image (39bfda1; SHA-256 d21b55327e08c494379ae87ef3d4714087a005848a4ae8aef58869cb38bbffca) untouched until an explicitly approved, guarded deployment.
- Physical 1080p scope only; 4K hardware certification not required by owner.

## Release gates (one equally counted checkpoint each; not an effort estimate)
| Gate | Acceptance criteria | Status |
|---|---|---|
| 1. Exact-build baseline | Verified checksum, extracted UI-file parity, BIOS boot, authenticated live desktop | PASS |
| 2. UEFI and native regression | Exact candidate UEFI boot, physical GPU/1080p, Wi-Fi, Bluetooth, tap, capture, login sound/intro; Secure Boot state recorded | OPEN |
| 3. Security | Version-specific Debian vulnerability review; signed update transactions; root/installed-account isolation, live-only password, privileges, network service/firewall policy | OPEN |
| 4. Application transactions | Confirmed install, launch, removal, update and error handling for trusted Debian packages in disposable guest | OPEN |
| 5. Installer and persistence | New disposable-disk UEFI install, unique chosen credentials, independent boot and two reboots, data/theme persistence | OPEN |
| 6. Recovery and failures | Safe-mode boot, recoverable settings, crash/failed-update recovery, installer target/confirmation guards | OPEN |
| 7. Stability/performance | Repeated boot and app launch timings, idle RAM/CPU, workload, capture overhead, extended session and logs; no unexplained crashes | OPEN |
| 8. Release distribution | Exact verified ISO, version/license/attribution, release notes, hardware limits, checksum, safe install/recovery documentation | OPEN |

1/8 checkpoints complete (12.5% checklist progress, not production certification); 5/6 previous alpha stage milestones remain complete. No claim of all hardware combinations, absolute fastest OS or zero defects.

## Evidence: gate 1
Rechecked ISO SHA-256 successfully. Previously verified 425 files from the ISO-extracted SquashFS and compared payload checksum, BIOS/UEFI catalog entries. Launched exact artifact with 2048 MiB RAM, two vCPUs, KVM, diskless standard VGA at 1920x1080. Observed branded BIOS menu, actual LightDM ABHI password screen, submitted shared test credential within guest only, then observed authenticated desktop with original black-hole wallpaper and Welcome. Captures stored locally under `.vm-state/final-hardening/stage6-desktop.png` and `.vm-state/screen.png` (latest capture). A single early post-login screenshot was black; subsequent desktop was successful. Intro timing/audio not independently confirmed in this run. No host or physical disks attached to guest. No claim of UEFI execution, GPU acceleration in VM or runtime hardware acceptance for this candidate.

## Initial security observations (not a vulnerability scan)
Actual candidate SquashFS APT sources: trixie, trixie-security, trixie-updates; Debian archive keyring present in image. Inspected APT config files: no explicit AllowUnauthenticated/AllowInsecure/trusted=yes/Trusted: yes/Check-Valid-Until overrides found by initial text scan. Sources use HTTP; APT repository signature enforcement must still be exercised in a disposable guest. SquashFS numeric permissions: /etc/shadow root:42 0640, /etc/sudoers root:0 0440, /usr/bin/sudo root:0 4755, live-only password hook root:0 0755. Prior base manifest lists sudo, polkitd, nftables and keyring; openssh-server absent. These checks do not prove active firewall rules, updated vulnerability status or root password state. Shared live credential is deliberately public and must never become the installed account credential. Check live privileged policies, noautologin and removal of live-only configuration in actual installed guest. Installer source is still explicitly experimental and targets only disposable VM disks. Its Calamares prompt-install is false; review final irreversible-action confirmation behavior before permitting any real disk install.

## Next safe work
Run UEFI exact-image regression and disposable guest package transactions; perform version-aware security scan and installed account checks. Never use the physical SSD or internal Windows drive for installer experiments. Do not weaken UAC, KVM or firmware permissions. Record failed checks as open; do not count mere execution as a pass.
