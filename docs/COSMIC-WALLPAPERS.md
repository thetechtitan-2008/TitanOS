# TitanOS Cosmic Canvas — wallpaper gallery and provenance

## The correct distinction

The dramatic black-hole image shown in the ChatGPT conversation is **original generated artwork**, not the previously installed `nebula.svg` source wallpaper. It has been generated as a PNG artifact for the project but still needs to be **imported into the actual Debian project** before it can ship inside a new ISO. Do not claim the current ISO already contains it.

The source branch now includes a lightweight GTK3 program, **Cosmic Canvas**, allowing a live-session user to choose images without privileges, and to import their own image from a file already accessible inside the Linux desktop. It stores user imports under `~/.local/share/titanos/wallpapers` and changes only per-user Xfce wallpaper settings. Those settings are ephemeral in a non-persistent live ISO.

## Artwork included in source now

| Wallpaper name | Source file | Copyright/attribution |
| --- | --- | --- |
| Cosmic Binary | `nasa-binary-cosmos.png` | NASA's Goddard Space Flight Center / Scott Noble and collaborators; simulation data d'Ascoli et al. |
| Accretion Disk | `nasa-accretion-disk.png` | NASA's Goddard Space Flight Center / Jeremy Schnittman |
| Warped Horizons | `nasa-warped-blackholes.png` | NASA's Goddard Space Flight Center / Jeremy Schnittman and collaborators |
| Nebula Classic | `nebula.svg` | Original TitanOS vector background |
| Cinematic Singularity | `cinematic-blackhole.png` (**optional**) | Original generated artwork selected by the project owner |

NASA originals and exact creator credits: https://svs.gsfc.nasa.gov/14146/
Wikimedia Commons mirrors for verifying media and provenance:
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_SupermassiveBinaryBlackHoles_desktop).png
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_BH_accretion_disk_viz_desktop).png
- https://commons.wikimedia.org/wiki/File:Black_Hole_Desktop_%26_Phone_Wallpapers_(SVS14146_-_DoublyWarpedBlackHole_desktop).png

Preserve these creator credits in any redistributed release and do not suggest NASA endorses TitanOS. NASA government imagery is generally public-domain in the US, but its logos, endorsements, third-party content and trademark usages have additional restrictions.

## Initial desktop and login screen

New source first-login default is `nasa-binary-cosmos.png`, a 1920×1080 astronomical visualization. If `cinematic-blackhole.png` is present when building, the desktop defaults instead to that generated original artwork. The LightDM login background remains the included NASA image for reliability.

This design uses **static images**. There is no constantly running video wallpaper, animation engine or network telemetry.

## Import the generated, more dramatic black-hole wallpaper

When the project owner returns to the laptop:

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
- [ ] GitHub Python and desktop asset checks pass for these changes.
- [ ] GTK app, image previews, file import and wallpaper application tested in the next booted ISO.
- [ ] Actual generated original PNG imported into project and rebuilt (requires owner's local file download/approval).
- [ ] Verify wallpaper appearance at common screen aspect ratios and login greeter.
- [ ] Assess memory footprint and keyboard access for low-spec machines.
