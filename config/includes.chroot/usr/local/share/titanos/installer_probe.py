#!/usr/bin/env python3
"""Pure read-only safety checks for TitanOS Installer Lab.

A positive result is not permission to install. The user must still inspect
the exact destination and approve the installer independently.
"""
from __future__ import annotations

import json
import subprocess

MIN_DISK = 16 * (1024 ** 3)
MAX_DISK = 128 * (1024 ** 3)


def probe_guest() -> tuple[bool, str]:
    try:
        virtual = subprocess.run(
            ["systemd-detect-virt", "--vm"], capture_output=True, text=True,
            check=False, timeout=4
        )
        machine = virtual.stdout.strip()
        if virtual.returncode or machine not in ("kvm", "qemu", "bochs"):
            return False, (
                "Installer Lab only runs inside a disposable QEMU/KVM VM. "
                "Installation on physical SSDs/USB media is not approved for TitanOS Alpha."
            )
        disk_result = subprocess.run(
            ["lsblk", "--bytes", "--nodeps", "--json",
             "-o", "NAME,TYPE,SIZE,MODEL"], capture_output=True,
            text=True, check=True, timeout=5
        )
        devices = json.loads(disk_result.stdout).get("blockdevices", [])
        # QEMU's empty, legacy floppy controller can expose fd0 as a 4 KiB
        # "disk". That is not an installable hard drive. Ignore ONLY this
        # exact tiny floppy; any other additional disk still locks the lab.
        writable = [
            d for d in devices
            if d.get("type") == "disk" and not (
                d.get("name") == "fd0"
                and 0 <= int(d.get("size", -1)) <= 4096
            )
        ]
        if len(writable) != 1:
            return False, (
                "Only one virtual hard disk may be attached. "
                "Remove any additional data or host drives before testing."
            )
        disk = writable[0]
        if disk.get("name") != "vda":
            return False, (
                "The only authorized test target is the VM's virtio /dev/vda. "
                "The current disk has an unexpected name."
            )
        size = int(disk.get("size", 0))
        if not (MIN_DISK <= size <= MAX_DISK):
            return False, (
                "The virtio test disk must be 16–128 GiB; this disk is outside "
                "the approved test range."
            )
        return True, f"VM target: /dev/vda ({size // (1024 ** 3)} GiB), explicitly disposable"
    except (OSError, ValueError, TypeError, KeyError,
            subprocess.SubprocessError) as exc:
        return False, f"Disk safety probe could not verify the VM: {exc}"
