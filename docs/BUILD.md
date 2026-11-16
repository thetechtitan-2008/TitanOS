# Build and test TitanOS

Use Debian 13 inside WSL2; the project is in `/home/thetechtitan/my-os` (backed by the D: drive).

## Initial configuration

```bash
cd ~/my-os
bash scripts/doctor.sh
bash scripts/verify-packages.sh
bash scripts/configure.sh
```

## First build
```bash
cd ~/my-os
sudo bash scripts/build.sh
```

## Subsequent Alpha 0.2 rebuild (current next step)

First close the old QEMU VM to free memory. The script preserves the first ISO and its checksum under `releases/alpha-0.1/`, then runs `lb clean --all` and creates a fresh ISO using your updated configuration.

```bash
cd ~/my-os
sudo bash scripts/rebuild.sh
```

This requires privileged Linux access for chroot, mounts, and image building; remote-agent policy intentionally blocks privileged operations. The build stays under this dedicated Linux project folder. Do not run these commands from Windows directories.

## Verify image

```bash
sha256sum -c titanos-amd64.hybrid.iso.sha256
ls -lh titanos-amd64.hybrid.iso
```

## Test live ISO

```bash
bash scripts/test-qemu.sh
```

For slow nested virtualization, see [performance notes](PERFORMANCE.md).

## Release gates

An ISO file alone does not establish a complete OS release. Verify BIOS boot, UEFI boot, desktop, browser connectivity, terminal, file manager, settings, and eventual installation to a disposable VM disk. Do not flash a USB or install to physical hardware before virtual tests pass.
