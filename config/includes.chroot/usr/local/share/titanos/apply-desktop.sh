#!/bin/sh
# Configure the TitanOS background for the current XFCE live session.
# This script is run by /etc/xdg/autostart/titanos-desktop.desktop.
# XFCE monitor identifiers vary across QEMU, physical displays and live sessions.
set -u
WALLPAPER=/usr/share/backgrounds/titanos/nebula.svg
[ -r "$WALLPAPER" ] || exit 0
command -v xfconf-query >/dev/null 2>&1 || exit 0

# XFCE creates backdrop keys asynchronously; retry while the session starts.
attempt=0
while [ "$attempt" -lt 8 ]; do
  PROPERTIES="$(xfconf-query -c xfce4-desktop -lv 2>/dev/null | awk '$1 ~ /last-image$/ {print $1}')"
  if [ -n "$PROPERTIES" ]; then
    for property in $PROPERTIES; do
      xfconf-query -c xfce4-desktop -p "$property" -s "$WALLPAPER" >/dev/null 2>&1 || true
    done
    command -v xfdesktop >/dev/null 2>&1 && xfdesktop --reload >/dev/null 2>&1 || true
    exit 0
  fi
  attempt=$((attempt + 1))
  sleep 2
done

# No monitor-specific key available yet. Do not invent a monitor name.
# The next login can retry when XFCE has created the appropriate keys.
exit 0
