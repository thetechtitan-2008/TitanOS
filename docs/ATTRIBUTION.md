# TitanOS — third-party components and redistribution notes

This project is a **custom Debian GNU/Linux distribution**, not a new kernel or a wholly independent reimplementation of a desktop operating system. It uses a Debian 13 base and the following upstream projects:

- **Debian GNU/Linux**: distribution packages, installer configuration and live-build, with package-specific copyright/license metadata under `/usr/share/doc/*/copyright`.
- **Linux kernel**: GNU GPL v2, along with applicable licenses for modules and components.
- **Xfce**, **GTK**, **LightDM**, **NetworkManager**, **BlueZ/Blueman**: upstream desktop/networking stack, each with its own licensing conditions.
- **Firefox ESR**: Mozilla-supplied browser distributed through Debian.
- **Calamares**: installer framework, configured with Debian's Calamares settings. Installation remains experimental and **has not been validated** on a disk.
- **Arc-Dark** and **Papirus**: pre-existing theme/icon packages; original names and licensing conditions remain those of their maintainers.
- **Debian non-free-firmware**: several included firmware packages have redistribution licenses that are not the same as typical open-source application licenses; do not label all shipped code as freely licensed.

TitanOS-specific SVG wallpaper, `Titan-Cosmos` icon assets, app markup, scripts and visual branding were created as new project assets. Their final project-wide license is **not yet chosen**; the project owner must explicitly select and document permitted use/reuse before external publication.

### NASA visualization wallpaper credits

The new experimental Cosmic Canvas source also includes NASA-origin images from the official NASA Scientific Visualization Studio black-hole wallpaper collection:

- `nasa-accretion-disk.png` — NASA Goddard Space Flight Center / Jeremy Schnittman.
- `nasa-warped-blackholes.png` — NASA Goddard Space Flight Center / Jeremy Schnittman and collaborators.
- `nasa-binary-cosmos.png` — NASA Goddard Space Flight Center / Scott Noble and simulation collaborators (d'Ascoli et al.).

Source: https://svs.gsfc.nasa.gov/14146/. These are **NASA visualizations**, not images authored by TitanOS. Preserve descriptive credits and do not suggest NASA sponsors or endorses TitanOS.

The separate original cinematic black-hole PNG generated in ChatGPT is **not in the repository or the last verified ISO** until the file owner downloads and imports it. Never confuse that generated artwork with an observed scientific photo.

Do not remove required copyright notices, trademark disclaimers or third-party attribution. Keep the underlying `ID=debian` in system metadata when compatibility depends on it. Never claim that TitanOS has replaced Linux or Windows at the kernel level.

## Release checklist
- [ ] Select a project license for original TitanOS source and artwork.
- [ ] Preserve the third-party package license metadata and notices in installed systems.
- [ ] Review Debian trademarks and boot-screen/installer references without suggesting official Debian endorsement.
- [ ] Review third-party icon/image sources; do not redistribute proprietary artwork without authorization.
- [ ] Inspect Calamares branding, install logs, partitioning behavior and post-install identity on disposable virtual storage.
- [ ] Document firmware licenses, available drivers and compatibility limitations.
- [ ] Keep verified ISO checksums and source revision alongside each published build.
