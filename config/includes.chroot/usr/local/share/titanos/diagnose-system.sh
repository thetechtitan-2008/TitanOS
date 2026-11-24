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
printf '\n[Display resolution and scaling — read only]\n'
if command -v xrandr >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ]; then
  xrandr --current 2>/dev/null | awk '/^Screen [0-9]+:/{print} / connected/{print} /[0-9]+x[0-9]+.*\*/{print "  Active mode: " $1}' || true
fi
if command -v xfconf-query >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ]; then
  xfconf-query -c xsettings -p /Xft/DPI 2>/dev/null | awk '{print "Xfce DPI override: " $0}' || true
  xfconf-query -c xsettings -p /Net/FontName 2>/dev/null | awk '{print "UI font: " $0}' || true
fi
printf '\n[Graphics driver and compositor — read only]\n'
if [ -r /proc/fb ]; then
  printf 'Kernel framebuffer: '
  tr '\n' ' ' </proc/fb
  printf '\n'
fi
if command -v lspci >/dev/null 2>&1; then
  lspci 2>/dev/null | grep -Ei 'vga|3d controller|display controller' || true
fi
if command -v xrandr >/dev/null 2>&1 && [ -n "${DISPLAY:-}" ]; then
  xrandr --listproviders 2>/dev/null | head -n 12 || true
fi
for process in xfwm4 xfce4-panel xfdesktop Xorg; do
  if command -v pgrep >/dev/null 2>&1; then
    pgrep -a -x "$process" 2>/dev/null | head -n 3 || true
  fi
done
printf '\n[Session diagnostics]\n'
if command -v loginctl >/dev/null 2>&1 && [ -n "${XDG_SESSION_ID:-}" ]; then
  loginctl show-session "$XDG_SESSION_ID" -p Type -p State -p Active 2>/dev/null || true
fi
printf '%s\n' 'For crisp full-screen graphics, match the guest display mode to the actual monitor instead of enlarging a 1280x800 image.'
printf '%s\n' 'Use Settings > Display to select a supported native mode; this report never changes resolution.'
printf '\n[Reminder]\n'
printf '%s\n' 'The default QEMU VM exposes virtual Ethernet, not the laptop Wi-Fi or Bluetooth.'
printf '%s\n' 'This report is local only. It neither uploads telemetry nor changes settings.'
