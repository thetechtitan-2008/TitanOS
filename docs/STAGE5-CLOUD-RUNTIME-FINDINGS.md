# Stage 5 — Independent cloud runtime visual review (22 November 2026)

Project: the existing TitanOS Debian/Xfce distribution. These are actual
1920×1080 screenshots from isolated, diskless, **TCG software-emulated**
GitHub-hosted QEMU guests. There is no GPU passthrough, no host SSD access,
and no installed-user reboot or actual 60 FPS acceptance.

## Confirmed source and packaged image

- Six-theme ISO at source commit `6f871f2`: prior private Actions artifact
  verified by cloud guest run `44942849064`.
- Improved Welcome app ISO at commit `fa969bd`: ISO build run
  `44942820131` succeeded; checked ISO SHA256, BIOS+UEFI catalog, required
  app packages and **398 byte-matched graphical assets**. The resulting
  1,806,630,912-byte ISO was published as a private Actions artifact
  `14722862236`, artifact name
  `titanos-iso-fa969bd86d62824041bc8d37f37cab8e0d7d7124`.
- The original black-hole wallpaper SHA256 remains
  `4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d`.

## Runtime review, NOT a complete pass

1. **Six-theme VM run 44942849064:** Job succeeded at boot/input/screenshot
   collection. Actual original wallpaper and Welcome were fully rendered in
   the first and final screenshots, with Titan Original saved as the final
   actual state. Obsidian/Aurora theme selection state was recorded, but the
   first three screenshots are **byte-identical** despite distinct theme IDs
   (all SHA256 `3e0ffd8801d6b4ba518de0fc4098ed9b7454354f2bd3bf9478d304d7a018e659`),
   revealing delayed wallpaper repaint. The Pearl CLI invocation **failed**
   with `subprocess.TimeoutExpired: ['xrandr', '--query']` after the existing
   8-second process timeout; saved theme stayed Aurora. Later Imperial/Cosmos
   selections saved their theme IDs, but images lagged behind the saved
   appearance. **Do not call the all-six runtime switching test passed.**
   Original restoration **did** visibly succeed. Screenshot ZIP artifact
   `14722194342` was downloaded, SHA256-verified and visually inspected.
2. **Fresh fa969bd ISO run 44944121661:** Compiled-image checksum and
   diskless 1920×1080 virtual boot frame succeeded. Actual final screenshot
   showed the original full-screen wallpaper and a TitanOS Welcome titlebar,
   **but the GTK window body was transparent/unpainted and complete dock/
   applications were not visibly qualified**. Its workflow returned
   success at framebuffer capture, not full-desktop visual acceptance. The
   independent screenshot ZIP artifact `14722913442` was downloaded,
   SHA256-verified and inspected. This is a **live visual acceptance failure/
   incomplete frame**, not a production graphics pass.

## Implemented follow-up source correction

`appearance.py` now stores only a recent, validated list of connected
XRandR monitor names in the user's existing per-user TitanOS state. A
temporary XRandR timeout can reuse that **same-DISPLAY, up-to-15-minute**
snapshot rather than crash the theme transaction. Invalid/malicious monitor
names, stale files and unrelated display sessions are refused; a first-time
failure without a valid snapshot still raises a clear error rather than
silently changing the wrong display. Source regression reproduces the Pearl
failure and proves fallback works, then rejects bad or expired profiles.
The latest GTK/runtime test suite passed at source scope; the correction
**must be rebuilt and tested in a new ISO** before a live Pearl pass.

The cloud smoke workflow also captures an additional late 1080p frame (after
120 seconds) so a correctly sized titlebar-only screen cannot be passed off
as a fully painted desktop.

## Still blocking Stage 5 signoff

Logged-in current six-theme installed-system persistence after reboot;
reliable all-six GUI repaint, real 4K all-app/dock responsiveness;
stable sustained frame pacing and native compositor limitations; and
**last**, TitanOS in-guest hardware GPU acceleration on safely supported
hardware. The WSLg developer-host D3D12 result is not a guest GPU test.
Stage 5 remains **~80% alpha engineering estimate / ~20% open**, not complete.
The physical drives, Windows bootloader, installed QCOW2, and original theme
were not modified during these tests.

## Late-frame verification and strict visual acceptance (22 Nov, follow-up)

- Earlier run `44944121661` captured at 1080p a **titlebar with no Welcome content**; independently measured screenshot-vs-unchanged-original-art center MAE **0.00** over 54 fixed window-body sample points. It was a *false green* because CI only checked framebuffer dimensions.
- Cloud run `44945786037` captured an **additional 120-second-later frame** from the `fa969bd` ISO. The ZIP was downloaded and SHA256 checked (`cb81c09101821231dc0c93d6749b4d84cf281aac9a5c031e285bb0913d217eaa`, artifact `14724100905`). The same pixel method confirms the Welcome body actually painted: wallpaper exterior MAE **0.00**, center MAE **34.40** over 63 points after an additional hero-line sample, **23/63** materially changed. This corrects the earlier *visual not-yet-ready* finding: at 1080p under extremely slow TCG the app **does eventually render**, but it still fails acceptable responsiveness targets.
- New `tests/verify-live-welcome-frame.py` checks screen dimensions, original wallpaper digest, theme-specific backdrop fidelity **outside** the Welcome window, and central painted content using GdkPixbuf. The optional six-theme cloud test now requires each wallpaper to become visible rather than accepting a saved theme name or screenshot filename; bounded polling gives each theme time to repaint. The ordinary 1080p boot smoke now **fails** if the late frame still shows only wallpaper/titlebar. Real screenshot negative/positive regressions plus synthetic overlays for all six themes pass in WSLg. This is stronger evidence but **does not** prove persisted installed login, 4K FPS or hardware acceleration.
- Source commit `bf2a007` pre-rasterized the five premium backgrounds into lossless 3840x2160 PNGs while preserving original SVG sources and the original black-hole asset. Local comparison found pixel-identical raster output and major decoding gains (roughly **50–61 ms** for PNG vs **624–774 ms** for SVG in the isolated test). The five PNGs still require a new source-matched booted ISO and real live-theme repaint review. Do **not** report all-six/theme-persistence acceptance until such a build passes the strict visual gate.
