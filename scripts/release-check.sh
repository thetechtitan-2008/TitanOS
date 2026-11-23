#!/usr/bin/env bash
# Read-only verification of an existing TitanOS ISO. NEVER writes or mounts disks.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
ISO="${1:-titanos-amd64.hybrid.iso}"
if [[ ! -f "$ISO" ]]; then
    echo "FAIL: ISO not found: $ISO" >&2
    exit 1
fi
if [[ ! -r "$ISO" ]]; then
    echo "FAIL: ISO unreadable: $ISO" >&2
    exit 1
fi
if [[ "$ISO" != titanos-amd64.hybrid.iso ]]; then
    echo "Custom ISO path specified: $ISO"
    echo "Run your own trusted checksum verification for this custom file."
else
    [[ -f "$ISO.sha256" ]] || { echo "FAIL: checksum file missing" >&2; exit 1; }
    echo "Verifying cryptographic integrity..."
    sha256sum -c "$ISO.sha256"
fi

command -v xorriso >/dev/null || { echo "FAIL: xorriso missing" >&2; exit 1; }
echo "Inspecting ISO boot catalog (read-only)..."
catalog="$(xorriso -indev "$ISO" -report_el_torito plain 2>&1)"
if ! grep -Eq '^El Torito boot img :.* BIOS ' <<<"$catalog"; then
    echo "FAIL: BIOS boot image not found in El Torito catalog" >&2; exit 1
fi
if ! grep -Eq '^El Torito boot img :.* UEFI ' <<<"$catalog"; then
    echo "FAIL: UEFI boot image not found in El Torito catalog" >&2; exit 1
fi
echo "PASS: both BIOS and UEFI El Torito boot entries present"

if [[ "$ISO" == titanos-amd64.hybrid.iso && -r titanos-amd64.packages ]]; then
    manifest=titanos-amd64.packages
    echo "Checking required installed package entries in manifest..."
    required=(live-boot live-config xfce4 lightdm network-manager
        firefox-esr blueman bluez firmware-realtek xfce4-taskmanager
        calamares calamares-settings-debian
        gnome-software gnome-software-plugin-deb appstream packagekit
        mesa-utils firmware-intel-graphics libgl1-mesa-dri
        mesa-vulkan-drivers intel-media-va-driver
        parole ristretto galculator gsimplecal)
    for package in "${required[@]}"; do
        # Debian manifests architecture-qualify multiarch packages (e.g.
        # libgl1-mesa-dri:amd64), while architecture-independent packages
        # have plain names. Require an exact package name with either form.
        if ! grep -Eq "^${package}(:[a-z0-9]+)?[[:space:]]" "$manifest"; then
            echo "FAIL: no package manifest entry for $package" >&2
            exit 1
        fi
    done
    echo "PASS: all required packages recorded in ISO manifest"
else
    echo "NOTE: package manifest skipped for this file"
fi
if [[ "$ISO" == titanos-amd64.hybrid.iso ]]; then
    if command -v python3 >/dev/null 2>&1; then
        PYTHON=python3
    elif [[ -x chroot/usr/bin/python3 ]]; then
        PYTHON=chroot/usr/bin/python3
    else
        echo "FAIL: Python unavailable; cannot compare bundled graphics against source" >&2
        exit 1
    fi
    command -v unsquashfs >/dev/null || { echo "FAIL: unsquashfs missing" >&2; exit 1; }
    echo "Checking graphics assets against live filesystem..."
    "$PYTHON" tests/verify-graphics-in-iso.py
fi
printf '\n'
echo "Static ISO verification PASS."
echo "NOT YET PROVEN: successful installation; reboot from disk; Wi-Fi/Bluetooth"
echo "on physical hardware; release security/stability; full ISO/source reproducibility."
echo "This script never mounts, partitions, flashes, modifies or boots an OS."
