# Stage 5 — TitanOS external SSD flash verified on physical Windows laptop

Date: 24 November 2026 IST. **Disk preparation complete; physical GPU benchmark still pending.**

## Exact drive and image

The owner explicitly permitted complete erasure of the connected **Krishna SSD**, a **240,057,409,536-byte** USB external device represented by Windows as **Disk 1**, model **Realtek RTL9210B-CG**. The script has fail-closed drive identity guards and excludes **Disk 0**, the internal **512,110,190,592-byte SK hynix BC511 NVMe Windows system drive**.

The ISO was staged on Windows at `D:\TitanOS_Stage5\titanos-amd64.hybrid.iso`, expected byte count **2,037,972,992**, SHA-256 **d167ee4abc5fc55c794431ccd314e734a1b3b332407dbde97e96110deed1b5ba**. It is the exact published owner-private live prerelease `titanos-iso-d863bc2adaff`, with previously verified BIOS+UEFI hybrid boot catalogs.

The user ran the guarded PowerShell script in an elevated administrator shell, and supplied a screenshot with the decisive messages:

- `TARGET Number=1 Model=Realtek RTL9210B-CG Bus=USB Bytes=240057409536`
- `VERIFIED_ISO_SHA256=d167ee4abc5fc55c794431ccd314e734a1b3b332407dbde97e96110deed1b5ba`
- `OFFLINING_CHECKED_DISK_1_NOT_DISK_0`
- `RAW_BYTES_WRITTEN=2037972992`
- `READBACK_SHA256=d167ee4abc5fc55c794431ccd314e734a1b3b332407dbde97e96110deed1b5ba`
- `FULL_PHYSICAL_SSD_IMAGE_VERIFIED`
- `FLASH_SUCCESS`

Independently, the remote Windows session read `D:\TitanOS_Stage5\FLASH_RESULT.txt` and observed `FLASH_SUCCESS`, matching SHA-256, `Windows Disk 0 untouched`. Post-flash inventory confirmed Disk 0 online NVMe GPT and Disk 1 online USB Realtek with boot-image layout, **not** the old full-size exFAT F: volume. The run is verified; do not reflash without a reason.

## Native-boot and hardware-signoff status

The host is HP Laptop 15s-fq2xxx, Intel Iris Xe GPU and 1920×1080 display; firmware Secure Boot is enabled in Windows. The ISO contains shim/grub EFI executables, but the **actual external UEFI Secure Boot boot success is not yet verified**. Remote control is connected to Windows, so a reboot into native TitanOS ends that session.

**Next required physical action:** Safely save Windows work, restart with the SSD connected, tap HP **Esc** for startup menu, **F9** for boot device selection, choose the **USB external UEFI device** (not Windows Boot Manager), and choose **TitanOS Live**, **not Install**. In the live Xfce desktop launch **TitanOS Graphics Qualification**. Its existing read-only `qualify-stage5-graphics.py --benchmark 20` requires real nonvirtual Intel PCI+DRM, accelerated GLX, 1080p/59+ Hz, and acceptable GTK frame pacing. Photograph or capture full JSON result, then check practical window motion/typing/app launch for responsiveness. Only after evidence can the native Stage 5 GPU gate be honestly recorded passed. If EFI Secure Boot blocks boot, capture the exact message rather than disabling safeguards blindly.

**Conclusion:** Disk flash and full raw-media checksum PASS. Real Iris Xe GPU and input latency signoff STILL PENDING native boot. Stage 6 remains separate. The old Windows partitions were not written.
