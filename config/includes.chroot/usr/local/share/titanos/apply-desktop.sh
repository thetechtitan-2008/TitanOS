#!/bin/sh
# Apply defaults once per user; never reset later personal preferences.
set -u
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/titanos"
MARKER="$STATE/desktop-v3"
WALLPAPER=/usr/share/backgrounds/titanos/cinematic-blackhole.png
[ -r "$WALLPAPER" ] || WALLPAPER=/usr/share/backgrounds/titanos/titan-cosmos.svg
[ -r "$WALLPAPER" ] || WALLPAPER=/usr/share/backgrounds/titanos/nasa-binary-cosmos.png
[ -f "$MARKER" ] && exit 0
# If a user selected a premium theme while first-run wallpaper detection
# was unavailable, never overwrite that choice on a later login/reboot.
# Their explicit selection is stronger than incomplete automatic defaults.
if [ -s "$STATE/appearance-current.json" ]; then
    mkdir -p "$STATE" || exit 1
    touch "$MARKER"
    exit 0
fi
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
# GTK4/libadwaita apps use the GNOME color-scheme preference rather than
# the Xfce GTK3 theme. Set it only for brand-new profiles on first login;
# never reset a saved preference when users later customize the desktop.
if command -v gsettings >/dev/null 2>&1; then
    if [ "$(gsettings writable org.gnome.desktop.interface color-scheme 2>/dev/null)" = true ]; then
        gsettings set org.gnome.desktop.interface color-scheme prefer-dark >/dev/null 2>&1 || true
    fi
fi
set_setting xsettings /Net/IconThemeName string Titan-Cosmos
set_setting xsettings /Net/FontName string "Noto Sans 11"
set_setting xfwm4 /general/theme string Titan-Cosmos
set_setting xfwm4 /general/use_compositing bool true
set_setting xfwm4 /general/show_frame_shadow bool true
set_setting xfwm4 /general/title_font string "Noto Sans Bold 10"
set_setting xfwm4 /general/workspace_count int 2
set_setting xfce4-desktop /desktop-icons/style int 0
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>e' string thunar
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>Return' string xfce4-terminal
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>space' string xfce4-appfinder
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>a' string 'python3 /usr/local/share/titanos/software_center.py'
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super><Shift>s' string xfce4-screenshooter
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>g' string 'python3 /usr/local/share/titanos/capture.py'
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super><Alt>Print' string 'python3 /usr/local/share/titanos/capture.py --screenshot'
set_setting xfce4-keyboard-shortcuts '/commands/custom/<Super>i' string 'python3 /usr/local/share/titanos/desktop-extras.py'


attempt=0
while [ "$attempt" -lt 15 ]; do
    # Xfce 4.20 can resolve either named outputs or legacy monitor-index
    # wallpaper keys depending on its session/config migration state.
    # Configure both representations, only on first login.
    outputs="$(xrandr --query 2>/dev/null)" || outputs=""
    screen="$(printf '%s\n' "$outputs" | awk '/^Screen [0-9]+:/{gsub(":", "", $2); print $2; exit}')"
    monitors="$(printf '%s\n' "$outputs" | awk '$2 == "connected" {print $1}')"
    applied=false
    if [ -n "$screen" ] && [ -n "$monitors" ]; then
        applied=true
        legacy_index=0
        for monitor in $monitors; do
            # The default desktop above creates two workspaces. Modern Xfce
            # uses the physical output name (Virtual-1, eDP-1, HDMI-1).
            for workspace in 0 1; do
                prefix="/backdrop/screen$screen/monitor$monitor/workspace$workspace"
                set_setting xfce4-desktop "$prefix/last-image" string "$WALLPAPER" || applied=false
                set_setting xfce4-desktop "$prefix/image-style" int 5 || applied=false
            done
            # Some Xfce 4.20 sessions still display monitor0's legacy
            # image-path/last-image, even when modern monitorVirtual-1
            # entries have been accepted. Set both on FIRST login only.
            # This also covers display managers that migrate profiles later.
            legacy="/backdrop/screen$screen/monitor$legacy_index"
            set_setting xfce4-desktop "$legacy/image-path" string "$WALLPAPER" || applied=false
            set_setting xfce4-desktop "$legacy/last-image" string "$WALLPAPER" || applied=false
            set_setting xfce4-desktop "$legacy/last-single-image" string "$WALLPAPER" || applied=false
            set_setting xfce4-desktop "$legacy/image-show" bool true || applied=false
            set_setting xfce4-desktop "$legacy/image-style" int 5 || applied=false
            legacy_index=$((legacy_index + 1))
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
