# TitanOS Cosmic Canvas — wallpaper gallery and provenance

## The correct distinction

The dramatic black-hole image shown in the ChatGPT conversation is **original generated artwork**, not the previously installed `nebula.svg` source wallpaper. On 18 November 2026, the owner downloaded it to `C:\\Users\\HP\\Downloads\\cinematic-blackhole.png`; the assistant verified the 3840×2160 PNG and imported it to `config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png` in the WSL project. **A newer ISO was built after the import** and the assistant verified the exact artwork's SHA-256 inside the image; both the desktop and LightDM greeter were visibly tested in QEMU.

The source branch now includes a lightweight GTK3 program, **Cosmic Canvas**, allowing a live-session user to choose images without privileges, and to import their own image from a file already accessible inside the Linux desktop. It stores user imports under `~/.local/share/titanos/wallpapers` and changes only per-user Xfce wallpaper settings. Those settings are ephemeral in a non-persistent live ISO.

## Artwork included in source now

| Wallpaper name | Source file | Copyright/attribution |
| --- | --- | --- |
| Cosmic Binary | `nasa-binary-cosmos.png` | NASA's Goddard Space Flight Center / Scott Noble and collaborators; simulation data d'Ascoli et al. |
| Accretion Disk | `nasa-accretion-disk.png` | NASA's Goddard Space Flight Center / Jeremy Schnittman |
| Warped Horizons | `nasa-warped-blackholes.png` | NASA's Goddard Space Flight Center / Jeremy Schnittman and collaborators |
| Nebula Classic | `nebula.svg` | Original TitanOS vector background |
| Cinematic Singularity | `cinematic-blackhole.png` (**now imported**) | Original generated artwork selected and saved by the project owner |

NASA originals and exact creator credits: https://svs.gsfc.nasa.gov/14146/
Wikimedia Commons mirrors for verifying media and provenance:
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_SupermassiveBinaryBlackHoles_desktop).png
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_BH_accretion_disk_viz_desktop).png
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_DoublyWarpedBlackHole_desktop).png

Preserve these creator credits in any redistributed release and do not suggest NASA endorses TitanOS. NASA government imagery is generally public-domain in the US, but its logos, endorsements, third-party content and trademark usages have additional restrictions.

## Initial desktop and login screen

The **current built 0.4 Alpha ISO** uses the original 3840×2160 `cinematic-blackhole.png` on the Xfce desktop and LightDM greeter. The assistant verified a matching image SHA-256 from its SquashFS, a successful BIOS/KVM first graphical boot, and an actual switch to the LightDM greeter showing this wallpaper. The desktop has `nasa-binary-cosmos.png` as source fallback if the original file is missing in a future build.

This design uses **static images**. There is no constantly running video wallpaper, animation engine or network telemetry.

## Importing or updating the original wallpaper

The project's original cinematic PNG **has already been imported and packaged**. To replace it in a future release:

1. Download the original black-hole PNG from the current ChatGPT response to Windows.
2. Find that file's exact path from the Debian WSL terminal (Windows drives mount below `/mnt/c/` on a typical WSL setup).
3. Run `bash scripts/import-cinematic-wallpaper.sh '/mnt/c/Users/<username>/Downloads/<downloaded-name>.png'` with the actual path; this only copies the artwork into the project source, validates that it is PNG and prints a checksum.
4. The next locally authorized root build `sudo bash scripts/rebuild.sh` will package the original artwork and select it automatically on new live profiles.

Alternatively, save the PNG directly under `config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png` in VS Code and rebuild. Never rename a random file to PNG unless it really is PNG.

The original generated image is not sourced from NASA, and must not be described as a real astronomical photograph.

## Source verification / future release gates
- [x] Three NASA wallpaper files downloaded and verified as 1920×1080 PNGs.
- [x] Cosmic Canvas source and desktop launcher staged.
- [x] Updated desktop-default logic and guide.
- [x] GitHub Python, XML/desktop asset, GTK3 CSS parsing and installer-guard checks passed in PR #3.
- [x] Temporarily corrected Cosmic Canvas launched in the 0.4 VM; previews rendered, selecting Cosmic Binary changed the wallpaper, restoring Cinematic Singularity worked, and the image-import file picker opened. **The running ISO still has the bad CSS and needs a rebuilt copy of the correction.**
- [x] Original generated artwork downloaded and imported into the WSL project; image SHA-256 `d56ee8294a70923b196397ead02085f56b8f250e17439029a7aac40dde92cda9`, 3840×2160.
- [x] ISO rebuilt after the image import, image hash inside SquashFS matched, and desktop/login greeter artwork visually verified in BIOS/KVM.
- [x] Verified default desktop and login greeter at QEMU 1280×800.
- [ ] Additional screen ratios (1366×768, 1920×1080, multi-monitor) need future testing.
- [ ] Assess memory footprint and keyboard access for low-spec machines.
- [ ] **Package CSS crash fix and additional original icons in a new ISO**, then verify Cosmic Canvas launch directly from Orbit Hub without temporary runtime patching.
