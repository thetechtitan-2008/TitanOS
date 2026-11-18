#!/bin/sh
# Read-only diagnostics; never changes a device, service, repository or setting.
set -u
printf '%s\n' '========================================'
printf '%s\n' ' TitanOS — local system performance report'
printf '%s\n' '========================================'
date -u '+Timestamp (UTC): %Y-%m-%d %H:%M:%S' 2>/dev/null || true
printf '\n[Kernel and architecture]\n'
uname -srmo 2>/dev/null || true
printf '\n[CPU]\n'
if command -v lscpu >/dev/null 2>&1; then
  lscpu | grep -E '^(Architecture|CPU\(s\)|Model name|Virtualization):' || true
fi
printf '\n[Memory]\n'
free -h 2>/dev/null || true
printf '\n[CPU load and uptime]\n'
uptime 2>/dev/null || true
printf '\n[Boot timing]\n'
if command -v systemd-analyze >/dev/null 2>&1; then
  systemd-analyze time 2>/dev/null || true
  systemd-analyze blame --no-pager 2>/dev/null | head -n 10 || true
fi
printf '\n[Disk space]\n'
df -h / 2>/dev/null || true
printf '\n[Network devices (no passwords)]\n'
if command -v nmcli >/dev/null 2>&1; then
  nmcli -f DEVICE,TYPE,STATE device status 2>/dev/null || true
fi
printf '\n[Bluetooth adapters (if hardware exists)]\n'
if command -v bluetoothctl >/dev/null 2>&1; then
  bluetoothctl list 2>/dev/null || true
fi
printf '\n[Graphics backend]\n'
printf 'XDG_SESSION_TYPE=%s\n' "${XDG_SESSION_TYPE:-unknown}"
printf 'XDG_CURRENT_DESKTOP=%s\n' "${XDG_CURRENT_DESKTOP:-unknown}"
printf '\n[Reminder]\n'
printf '%s\n' 'The default QEMU VM exposes virtual Ethernet, not the laptop Wi-Fi or Bluetooth.'
printf '%s\n' 'This report is local only. It neither uploads telemetry nor changes settings.'
