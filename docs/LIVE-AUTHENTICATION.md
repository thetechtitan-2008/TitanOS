# TitanOS live account and experimental installer authentication

## Which credentials apply?

The default live session is **not** the host Windows account and it is **not** the Debian WSL development account.

The TitanOS 0.4 live ISO uses Debian live-config's user provisioning. The actual script shipped in the local `chroot/usr/lib/live/config/0030-user-setup` explicitly states its default is `live`.

| Field | Value |
| --- | --- |
| Live-session username | `titan` |
| Standard Debian Live password | `live` |
| Windows login | unrelated |
| Debian WSL developer login | unrelated |
| Installed system user | chosen during a successful Calamares installation |

If an authentication dialog for `titan` shows **"Your password is incorrect"**:
1. Check keyboard focus, keyboard layout/caps, and type `live` correctly.
2. Do not repeatedly guess or substitute Windows/WSL credentials.
3. If it is still rejected, record whether the dialog came from PolicyKit, Calamares or another application; test the user-account authentication policy independently.
4. A live-image default credential must never be used as a production default after installation. An installed system should require a new user-chosen secret.

## Installer Lab restrictions

The new source wrapper `/usr/local/share/titanos/installer_lab.py` performs a **read-only** check before displaying a button to launch Debian's Calamares integration. It allows only a VM that reports QEMU/KVM, exactly one disk of type `disk` named `vda`, and a size between 16 and 128 GiB. It refuses physical laptops and layouts with extra drives. The validated test launcher makes a **project-local 24 GiB sparse QCOW2**.

The wrapper's checks are defense in depth, **not** proof the virtual disk backing file is safe, and not a substitute for independently reviewing Calamares's selected target disk. The QEMU host script additionally refuses symlinked or externally backed QCOW2 files.

The wrapper **does not run privileged operations itself**. After a user clicks to open Calamares, the Debian package's own launcher performs its separate authentication and installer flow. The remote desktop agent must not circumvent blocked privilege escalation.

The installer remains **unverified**: no successful install to the QCOW2 and no independent installed-system reboot have been observed.

## What remains manual
- A local human must authenticate inside the VM using the documented live account and explicitly approve each dangerous partition/installer step.
- Before any SSD-based installation, the external drive's owner must grant explicit permission and all data must be backed up or disposable.
- Do not use a physical disk to troubleshoot a virtual installer problem.

Upstream Debian Live default account reference:
https://live-team.pages.debian.net/live-manual/html/live-manual/customizing-run-time-behaviours.en.html
