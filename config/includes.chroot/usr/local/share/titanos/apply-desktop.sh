#!/bin/sh
# Apply TitanOS styling in an XFCE live session (the desktop may create
# monitor-specific keys at runtime). Never write outside the current session.
set -u
WALLPAPER=/usr/share/backgrounds/titanos/nebula.svg
[ -r "$WALLPAPER" ] || exit 0
command -v xfconf-query >/dev/null 2>&1 || exit 0

set_setting() {
    channel=$1
    property=$2
    type=$3
    value=$4
    if xfconf-query -c "$channel" -p "$property" >/dev/null 2>&1; then
        xfconf-query -c "$channel" -p "$property" -s "$value" >/dev/null 2>&1 || true
    else
        xfconf-query -c "$channel" -p "$property" --create -t "$type" -s "$value" >/dev/null 2>&1 || true
    fi
}

# Apply a coherent theme. The requested packages ship both Arc-Dark and Papirus-Dark.
set_setting xsettings /Net/ThemeName string Arc-Dark
set_setting xsettings /Net/IconThemeName string Papirus-Dark
set_setting xsettings /Net/FontName string "Noto Sans 10"
set_setting xfwm4 /general/theme string Arc-Dark

# Xfce 4.20 uses different monitor key names on different displays. Try
# existing properties first, then use xrandr names as a first-login fallback.
attempt=0
while [ "$attempt" -lt 10 ]; do
    existing="$(xfconf-query -c xfce4-desktop -lv 2>/dev/null | awk '$1 ~ /\/(last-image|image-path)$/ {print $1}')"
    if [ -n "$existing" ]; then
        for property in $existing; do
            set_setting xfce4-desktop "$property" string "$WALLPAPER"
        done
    fi

    if command -v xrandr >/dev/null 2>&1; then
        monitors="$(xrandr --query 2>/dev/null | awk '/ connected/{print $1}')"
        for monitor in $monitors; do
            # Initial keys for new users may be absent until this first session.
            set_setting xfce4-desktop "/backdrop/screen0/monitor${monitor}/workspace0/last-image" string "$WALLPAPER"
            set_setting xfce4-desktop "/backdrop/screen0/monitor${monitor}/workspace0/image-style" int 5
        done
    fi

    if [ -n "$existing" ]; then
        command -v xfdesktop >/dev/null 2>&1 && xfdesktop --reload >/dev/null 2>&1 || true
        exit 0
    fi
    attempt=$((attempt + 1))
    sleep 2
done
exit 0
