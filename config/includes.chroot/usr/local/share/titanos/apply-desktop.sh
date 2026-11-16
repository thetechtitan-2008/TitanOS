#!/bin/sh
# Applied inside the graphical live session; affects only the active user.
WALLPAPER=/usr/share/backgrounds/titanos/nebula.svg
command -v xfconf-query >/dev/null 2>&1 || exit 0
[ -f "$WALLPAPER" ] || exit 0
# Wait briefly for xfdesktop to populate monitor-specific backdrop settings.
sleep 3
PROPERTIES="$(xfconf-query -c xfce4-desktop -lv 2>/dev/null | awk '$1 ~ /\\/last-image$/ {print $1}')"
for property in $PROPERTIES; do
  xfconf-query -c xfce4-desktop -p "$property" -s "$WALLPAPER" >/dev/null 2>&1 || true
done
# Use a generic screen/monitor path if the session has no existing backdrop entries.
if [ -z "$PROPERTIES" ]; then
  xfconf-query -c xfce4-desktop -p /backdrop/screen0/monitor0/workspace0/last-image -n -t string -s "$WALLPAPER" >/dev/null 2>&1 || true
fi
