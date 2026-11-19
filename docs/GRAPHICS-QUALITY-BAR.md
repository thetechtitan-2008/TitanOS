# TitanOS Cosmos — premium visual quality acceptance bar

**Scope:** an original, refined, coherent Linux desktop. Use the polish and hierarchy expected from premium operating systems, but no copied Apple UI/assets, app-store logos, proprietary fonts, or brand-specific shapes.

## Why the current full-screen VM can look soft

The installed Stage 2 test starts QEMU with `-vga std`, one software-emulated CPU and a guest desktop observed around **1280×800**. Full-screen enlargement on a high-resolution Windows screen can upscale those 1280×800 pixels, blurring **text, icons and windows together**. This is mostly a VM display-resolution/rendering constraint, not proof that the vector icon artwork has low intrinsic resolution. TCG software emulation is a safety/stability workaround for WSL's intermittent nested KVM hang; it is **not** a modern GPU accelerator.

Do **not** evaluate final desktop quality by stretching a 1280×800 QEMU window. For graphics QA, use QEMU guest display modes **1920×1080** and **2560×1440** when exposed, plus a physical 2× HiDPI-capable system later. Inspect `xrandr --query` *inside the guest* and match the guest mode to the screenshot's pixel dimensions. In Xfce Settings → Display, choose a supported native mode, then use Xfce Appearance → Fonts and Window Manager settings to tune scale if needed. Never force an unsupported monitor mode by script.

## Required design targets

1. **Icon consistency** — original Titan-Cosmos SVG icons with coherent optical size, radius, stroke weight and muted cyan/lilac/amber accent palette. Distinct silhouettes even without colour; legible at 16, 24, 32, 48 and 64 logical pixels; no muddy small-scale detail. Use Papirus-Dark only for apps without our own glyph. Audit file manager, browser, terminal, settings, volume, network, folder, software-library icon and launcher at each size.
2. **Software centre** — future software library uses original four illuminated tiles with orbital motif (source `titanos-software.svg`). **Do not show a fake App Store or claim it works.** A real, tested software-management app and its safe update/install workflow belong to Stage 4.
3. **Typography** — readable Noto Sans defaults (11 pt for new sessions), clear hierarchy in titles, buttons and help text, crisp font rendering at native pixel density; no copy of proprietary macOS typefaces. Verify text at 100%, 125% and 200% scaling on actual supported displays.
4. **Surfaces and controls** — restrained dark panels, low-glare contrast, consistent 10–20px radii, unambiguous click/hover/focus states, no illegible blue-on-black text, no gratuitous glass blur that hurts speed.
5. **Layout** — measured top bar and dock spacing, icons centred without truncation at both low and high resolutions. Do not replace a user's saved preferences silently; new defaults apply to new profiles.
6. **Branding continuity** — own TitanOS boot menu, login background, Plymouth splash, installer, Welcome screen and application icons; installed Welcome must never claim to be a temporary live session.
7. **Performance** — animations only where they add clarity; benchmark on real accelerated hardware, not TCG. Keep graceful, accessible reduced-motion/fallback behaviour. Do not promise a macOS-equivalent compositor on Xfce/std VGA.

## Verification and release gates

- Run `python3 tests/validate-assets.py` and `python3 tests/validate-visual-quality.py`; run GTK CSS and boot tests in CI.
- Rebuild ISO **only after** source tests; keep previous ISO and checksum. Test a fresh live VM and separately preserve the known-working installed QCOW2. Never overwrite or attach any host/physical drive.
- Capture screenshots **at the guest's native output resolution**, including an icon/detail crop and a full desktop image. Inspect optical alignment, line sharpness and menu readability, not just whether the image is beautiful.
- Confirm high resolution at 1920×1080 and 2560×1440 (or explicitly record unavailable modes and hardware test requirements), the app icon palette, font scaling, login/installer graphics, and absence of GTK errors.
- The existing QEMU Stage 2 installation does not automatically receive new source changes; the next ISO rebuild and **fresh** installation must be tested before marking these changes applied. Keep current installed disk untouched.
- **19 Nov progress:** all six configured Xfce dock launchers now resolve to original TitanOS SVG artwork, rather than mismatched Papirus fallback icons. The theme has dedicated Mousepad and App Finder symbols. A local static Chromium review page was generated for 26 icons at 16–128 CSS pixels; a viewport screenshot of its first rows is saved as `docs/evidence/stage3-icon-family-static-review-20261119.png`. This checks SVG rendering, **not** the installed VM or native HiDPI display.
- The installed and live QEMU launcher scripts now accept **only** `TITANOS_VM_VIDEO=std` (default) or `TITANOS_VM_VIDEO=virtio` (opt-in). `virtio` offers a different KMS virtual video device for resolution experiments, **not hardware GPU acceleration**. Do not restart a running installed guest for this cosmetic experiment without saving your session. On a fresh, separate live VM you may use `TITANOS_VM_VIDEO=virtio TITANOS_VM_ACCEL=tcg TITANOS_VM_INSTALL_TEST=0 bash scripts/test-qemu.sh`.
- `titanos-diagnostics` now prints the active XRandR display modes, font and DPI override when run in a graphical session, read-only. It never sets any display mode. Compare `xrandr --current` and Settings → Display to your physical monitor. Use native resolution if listed; document unavailable modes, and do not force modes in unsupported guests.
- Text defaults now explicitly enable grayscale antialiasing and slight font hinting. They apply to **new accounts and the next image**, not the already installed Stage 2 test account.
- **Remaining visual release gate:** fresh ISO rebuild with these sources, boot and screenshot at actual 1080p/1440p guest output if supported, test font settings/GTK CSS and confirm icon optical alignment in real Xfce. Test a 2× HiDPI accelerated system later. Do not claim this pass meets macOS-level quality before that review.
