#!/usr/bin/env bash
set -u
echo "=== TITAN OS / Development Check ==="
printf 'Debian: '; source /etc/os-release && echo "$PRETTY_NAME"
printf 'Architecture: '; uname -m
printf 'Current folder: '; pwd
echo '--- Required tooling ---'
missing=0
for tool in git lb debootstrap xorriso mksquashfs qemu-system-x86_64; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "OK $tool"
  else
    echo "MISSING $tool"; missing=$((missing+1))
  fi
done
echo '--- Build configuration ---'
if [[ -e config/common ]]; then echo 'CONFIG PRESENT'; else echo 'CONFIG MISSING'; fi
echo '--- Disk capacity ---'
df -h .
echo '--- Memory ---'
free -h
if [[ "$missing" -gt 0 ]]; then exit 1; fi
