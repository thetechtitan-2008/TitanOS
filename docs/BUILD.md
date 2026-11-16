# Build and test instructions

This project is developed in Debian 13 via WSL2. Work from the **Linux** filesystem `/home/thetechtitan/my-os`, which is on the D: drive in this setup.

## Configure (normal Debian user)
```bash
cd ~/my-os
bash scripts/doctor.sh
bash scripts/configure.sh
```

## Build image (requires privileged Linux environment)
The real `lb build` stage installs packages into a chroot, mounts pseudo-filesystems, and requires Linux privileges. Run this **manually in your own Debian terminal** if your remote agent disallows privileged commands:

```bash
cd ~/my-os
sudo bash scripts/build.sh
```

Never run against Windows drives or partitions. The script operates in the project directory. Build logs go into `.buildlogs/` and are not committed to Git.

## Check image
```bash
ls -lh *.iso
sha256sum -c *.iso.sha256
```

## Graphical boot in a virtual machine
```bash
bash scripts/test-qemu.sh
```

If WSLg does not display QEMU properly, run QEMU on the Windows host against a copy of the ISO or use an alternate Linux VM. `qemu-system-x86_64` uses a disposable virtual machine and reads the ISO; this script does **not** use your laptop's physical disk.

## Release gates
A real ISO file alone does not prove it boots. Record visual BIOS and UEFI boot results, login, basic apps, network, and persistence limitations separately. Installer and physical hardware boot are later milestones.
