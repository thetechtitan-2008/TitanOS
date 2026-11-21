# TitanOS — Six-theme desktop and application integration

This documentation describes changes to the **existing** Debian 13/Xfce
TitanOS alpha. It is not a replacement OS or conceptual wallpaper gallery.

## Original identity protection

The prior 3840×2160 image
`config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png`
is preserved unchanged (SHA-256
`4ef584596b8087e3849f47abc60fc7e6d936e65ea5d9fd1ebddc41fd14bb5c9d`).
A separate local backup is at
`.vm-state/backups/stage5-original-20261121/cinematic-blackhole.png`,
and the source is protected by Git history. The optional user-supplied video
reference has not yet been provided; do not redesign this image without it.

**Titan Original** restores this original wallpaper and the established
Titan-Cosmos window decorations/icon family. It is the first Appearance
choice and the default wallpaper for **new** Xfce profiles only. Existing
users' saved theme settings are intentionally never reset.

The other themes remain selectable: **Obsidian, Aurora, Pearl, Imperial, Cosmos**.
The active selection coordinates its background, window decorations, GTK3
palette, supported GTK4 light/dark preference, panel/dock colors and icon
family. The selection is saved in the user's state directory with an
existing transaction/rollback mechanism. TitanOS branding and the historical
Abhi's OS identity in Welcome/About are preserved.

## Real high-resolution icon families

`tools/generate-theme-icons.py` uses the established Titan-Cosmos icon
artwork and **recolors native SVG sources**, producing Obsidian, Aurora,
Pearl and Imperial variants. Each family contains all 68 source SVG paths,
including optical-size-adjusted 16×16 and 24×24 application symbols,
48/64-scale icons, status indicators and application aliases. Titan Cosmos
and Titan Original share the unmodified original family. Pearl inherits
the light Papirus fallback, other variants inherit Titan Cosmos and
Papirus Dark. No launcher command, app executable or package-manager
backend is replaced.

`tests/test-theme-icon-families.py` verifies icon metadata and source parity
for all 272 new vectors. The GTK runtime verifies all variants resolve
their real native-size symbols; original 4K bitmap and five 4K vector
wallpapers are also rasterized/read by GTK.

## App Hub and genuine installed applications

TitanOS Welcome retains the original ten functional **Featured Apps**
and adds real Media Player (Parole), Image Viewer (Ristretto),
Calculator (Galculator) and Calendar (Gsimplecal) entries, totaling
**fourteen** featured apps. These are actual Debian packages and commands,
not mockups; verify the four new executables in the rebuilt ISO, since the
prior local build predates their installation. Their four original vector
symbols and six native application ID aliases are incorporated into all
TitanOS icon variants. The **All Installed Applications** section discovers the
system's real Gio/AppInfo desktop entries at runtime, respects the
desktop's hidden/NoDisplay flags, deduplicates desktop IDs, uses each
entry's own declared icon and launches through Gio's native application
launcher. Search now covers both featured and discovered apps by name,
description, desktop ID and categories. Xfce Application Finder and
GNOME Software remain the system's existing launch/store foundation.

This does **not** claim that all external third-party application GUIs
obey TitanOS custom styling; unsupported themes use their native UI.
Likewise, native Xfwm4 supports shadows/opacity and GTK hover transitions
but not true full-window compositor blur, spring minimize physics or
reliable virtual-GPU 4K/60 FPS. Do not claim those features as complete.

## Acceptance and limitations

Source-only and WSLg GTK checks are distinct from a *new* cloud-built ISO,
its actual desktop behavior and a persistently installed guest reboot.
Hardware GPU acceleration remains the LAST Stage 5 gate, as requested.
Do not install TitanOS on the owner's Windows or external disks, weaken
driver isolation, or override authentication. The build system preserves
the last working local ISO and publishes private ISO artifacts when CI passes.
