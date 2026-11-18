# TitanOS connectivity and performance work

## Important: What QEMU can and cannot prove
The default QEMU live VM is configured with a **virtual e1000 Ethernet adapter**. It does not expose the physical Wi-Fi or Bluetooth adapters installed in the Windows laptop. An absent Wi-Fi-network list or Bluetooth adapter in this virtual machine is therefore **expected**, not evidence that the physical drivers are broken.

## Hardware support prepared for the next build
The `titan-connectivity.list.chroot` package list adds BlueZ, the Blueman GTK manager, Wi-Fi management tools and common Intel, Realtek, Atheros, Broadcom and MediaTek firmware families. Debian's non-free-firmware archive area must stay enabled. Firmware coverage is broad but not universal: verify the **actual** laptop chipset before making any compatibility claims.

NetworkManager and its GUI applet were already included. Bluetooth must be tested on a physical adapter or an explicitly attached disposable USB adapter (not on the host by default).

## Test checklist (do not mark as passing until observed)
- [ ] In QEMU: `nmcli device status` reports the virtual Ethernet device.
- [ ] In QEMU: Firefox loads `https://www.debian.org` and DNS resolves.
- [ ] On a safe physical live boot: Wi-Fi radio detected, networks visible, WPA connection succeeds and reconnect works.
- [ ] Bluetooth adapter detected, devices scan, pair and reconnect; Bluetooth audio works.
- [ ] Touchpad, graphics, sound, microphone, battery, suspend and display output tested.

## Performance: measure before tuning
The first QEMU run used TCG and was very slow. KVM acceleration was later verified working for BIOS boots. This is **virtualization overhead**, not a trustworthy measure of speed on physical hardware.

Collect a baseline inside the live guest with:

```sh
sh /usr/local/share/titanos/diagnose-system.sh
```

The script reports CPU/memory, boot timing, service timing and connectivity status without changing settings or sending data anywhere. Record conditions and compare results **within the same test environment**.

Performance priorities:
1. Keep KVM acceleration enabled for BIOS VM tests where available.
2. Avoid launching multiple VMs or heavy browsers on a host with only ~3.7 GiB allocated to WSL.
3. Use lightweight SVG wallpaper and GTK style rather than resource-heavy desktop effects.
4. Profile actual slow services before disabling anything.
5. Only adjust host WSL memory after confirming total physical RAM and Windows headroom.

Do not disable security services, automatic updates, Bluetooth or NetworkManager merely to improve a benchmark. Avoid claiming specific boot times, RAM targets or FPS without testing.
