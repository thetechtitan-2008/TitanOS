#!/bin/sh
# Apply defaults once per user; never reset later personal preferences.
set -u
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/titanos"
MARKER="$STATE/desktop-v3"
WALLPAPER=/usr/share/backgrounds/titanos/nebula.svg
[ -f "$MARKER" ] && exit 0
[ -r "$WALLPAPER" ] || exit 1
command -v xfconf-query >/dev/null 2>&1 || exit 1
mkdir -p "$STATE" || exit 1

set_setting() {
    if xfconf-query -c "$1" -p "$2" >/dev/null 2>&1; then
        xfconf-query -c "$1" -p "$2" -s "$4"
    else
        xfconf-query -c "$1" -p "$2" --create -t "$3" -s "$4"
    fi
}
set_setting xsettings /Net/ThemeName string Arc-Dark
set_setting xsettings /Net/IconThemeName string Papirus-Dark
set_setting xsettings /Net/FontName string "Noto Sans 10"
set_setting xfwm4 /general/theme string Arc-Dark
set_setting xfwm4 /general/title_font string "Noto Sans Bold 10"
set_setting xfwm4 /general/workspace_count int 2
set_setting xfce4-desktop /desktop-icons/style int 0
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>e' string thunar
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>Return' string xfce4-terminal
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>space' string xfce4-appfinder

attempt=0
while [ "$attempt" -lt 15 ]; do
    properties="$(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep -E '/(last-image|image-path)$' || true)"
    applied=false
    if [ -n "$properties" ]; then
        for property in $properties; do
            if set_setting xfce4-desktop "$property" string "$WALLPAPER"; then
                applied=true
            fi
        done
    else
        monitors="$(xrandr --query 2>/dev/null | awk '/ connected/{print $1}')"
        for monitor in $monitors; do
            prefix="/backdrop/screen0/monitor$monitor/workspace0"
            if set_setting xfce4-desktop "$prefix/last-image" string "$WALLPAPER"; then
                set_setting xfce4-desktop "$prefix/image-style" int 5
                applied=true
            fi
        done
    fi
    if [ "$applied" = true ]; then
        xfdesktop --reload >/dev/null 2>&1 || true
        touch "$MARKER"
        exit 0
    fi
    attempt=$((attempt + 1))
    sleep 2
done
echo "TitanOS: backdrop unavailable; defaults will retry next login." >&2
exit 1
