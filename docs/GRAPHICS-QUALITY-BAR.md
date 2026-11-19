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
- Status, 19 Nov 2026: **First source polish pass complete; runtime hi-res and icon-by-icon quality assessment pending.** Current screenshot is not evidence of final visual quality.
