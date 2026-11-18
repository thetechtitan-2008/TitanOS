# TitanOS Cosmos — design system (development branch)

## Visual thesis
**A premium operating system shaped by black-hole light, nebula clouds and the Milky Way**: dark obsidian foundations, cinematic but restrained gradients, turquoise instrument accents, violet interstellar glows and warm event-horizon highlights.

This is an experimental visual theme implemented using lightweight GTK/Xfce and SVG assets. It is **not** a brand-new window manager, kernel, compositor or replacement for Linux desktop applications.

## Palette

| Role | Color |
| --- | --- |
| Event horizon | `#030610` |
| Deep space | `#070b18` |
| Cosmic surface | `#151f39` |
| Celestial cyan | `#46e1df` |
| Nebula violet | `#9579ee` |
| Star silver | `#ecf3ff` |
| Accretion warmth | `#f2b268` |

## Source assets
- `config/includes.chroot/usr/share/backgrounds/titanos/nebula.svg`: original Singularity wallpaper, 1920×1080 vector composition.
- `config/includes.chroot/usr/share/icons/Titan-Cosmos/`: icon theme with bespoke SVGs for TitanOS, browser, terminal, file manager, settings, Bluetooth, connectivity, diagnostics and folders. Falls back to Papirus-Dark for unthemed icons, avoiding missing glyphs.
- `welcome.py`: Orbit Hub with lightweight cosmic styling and actual links to connectivity and performance tools.
- `xsettings.xml`, `apply-desktop.sh` and LightDM config: theme defaults.

## Performance and accessibility principles
- No animated wallpaper, continuous GPU shader or background polling loop.
- Keep SVG assets static, scalable and readable at 16–256 px.
- Prefer usable contrast, clear focus indicators and normal keyboard navigation.
- Only configure first-login defaults; respect subsequent user customization.
- Let GTK applications retain platform-native functionality under a cohesive theme.
- Do not make claim of speed or hardware compatibility until the physical/VM tests pass.

## Acceptance tests still required
- [ ] Build ISO with the new theme and packages.
- [ ] Check GTK icon theme lookup resolves local SVGs and inherited Papirus icons.
- [ ] Verify the original wallpaper is automatically visible at 1280×800, 1366×768 and 1920×1080.
- [ ] Check welcome app all pages and actual Wi-Fi/Bluetooth launchers.
- [ ] Check task-manager/diagnostics launch and execute commands.
- [ ] Measure memory and app latency against previous Alpha with same VM settings.
- [ ] Verify guest internet, DNS and audio; test Wi-Fi/Bluetooth only when hardware is exposed.
