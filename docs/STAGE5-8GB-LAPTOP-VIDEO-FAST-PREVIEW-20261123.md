# TitanOS laptop preview video trade-off — verified 23 Nov 2026

This is an **isolated virtual-machine test**, not a native Intel Iris Xe GPU performance qualification. It does not modify the physical Windows screen, Windows drivers, external SSD, existing OS installations or real partitions.

## Verified safe video setting

With **ISO commit `4785b1d`**, source preview launcher commit **`2c48fb3`**, 3 virtual CPUs, 2048 MiB RAM, KVM CPU acceleration, diskless **standard-VGA non-GL QEMU**, requested **1536 × 864** and observed a real full **1536 × 864 RGB framebuffer** after Linux/Xfce boot.

The real guest displayed Titan Original wallpaper, branded Welcome, top panel, themed dock and complete initial GTK cards. The user shortcut **Super+E** opened Thunar successfully at the same native guest resolution. Screenshots are actual QEMU frames, not a mockup:

- [1536 × 864 fully rendered Welcome](evidence/stage5-4785-1536x864-welcome-20261123.png)
- [1536 × 864 Thunar and Welcome](evidence/stage5-4785-1536x864-thunar-20261123.png)

This framebuffer draws **1,327,104 pixels** rather than **2,073,600** for 1920 × 1080, **36% fewer pixels per complete redraw**. The laptop's Windows UI was known to use 125% scaling on a physical 1080p panel, giving the same logical resolution. Reducing redraw work is a *plausible* software-performance improvement; we have **not** measured a controlled system-wide FPS or input-latency speedup. For the 1080p preview, set `TITANOS_PREVIEW_RES=1920x1080` for this launcher; neither choice changes the default wallpaper source or any installed OS display modes.

## Rejected VirtIO experiment

For the same checksum-verified ISO, the same safe 3-vCPU/2048-MiB no-disk VM using **non-GL `virtio-vga`** reached a real desktop but only at **640 × 480**. A read-only `DISPLAY=:0 xrandr` probe showed `Virtual-1` and an advertised 1920×1080 mode, but a **temporary guest-only** `DISPLAY=:0 xrandr --output Virtual-1 --mode 1920x1080` request failed:

`xrandr: Configure crtc 0 failed`

Actual [virtual tty2/XRandR rejection evidence](evidence/stage5-4785-virtio-1080-rejected-20261123.png). This proves neither a working 1080p VirtIO desktop nor GPU acceleration, and it **must not replace the standard-VGA laptop preview default** until the display implementation is fixed and retested.

## Remaining GPU distinction

The verified guest rendering uses Mesa llvmpipe **software graphics**, even though KVM accelerates its CPU. The source contains guarded native Intel GPU GLX settings and Debian firmware/Mesa packages, but actual **hardware acceleration inside TitanOS** needs a boot with a directly exposed Intel GPU. No unsafe VirGL GPU passthrough, Windows permission escalation or host driver installation was attempted.

The test VMs were shut down through QMP after evidence collection, and WSL memory returned to approximately 3.2 GiB available. The original 4785 ISO, previous copies and Windows drives were left untouched.
