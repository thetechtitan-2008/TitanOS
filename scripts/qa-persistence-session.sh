#!/bin/bash
# Runs only in the disposable image created by the Stage 5 CI workflow.
set -euo pipefail
exec > /dev/ttyS1 2>&1
trap 'echo "QA_FAILURE line=$LINENO"' ERR
boot=$(cat /proc/sys/kernel/random/boot_id)
echo "QA_DESKTOP $boot"
sleep 25
app=/usr/local/share/titanos/appearance.py
if [[ ! -e "$HOME/.qa-first-boot" ]]; then
    python3 "$app" --apply pearl
    python3 "$app" --scale 2
    python3 "$app" --motion reduced
    python3 "$app" --effects balanced
    printf '%s\n' "$boot" > "$HOME/.qa-first-boot"
    sync
    echo "QA_SEEDED $boot"
else
    test "$(cat "$HOME/.qa-first-boot")" != "$boot"
    test "$(id -un)" = titanqa
    test "$(xfconf-query -c xfwm4 -p /general/theme)" = Titan-Pearl
    test "$(xfconf-query -c xsettings -p /Net/IconThemeName)" = Titan-Pearl
    test "$(xfconf-query -c xsettings -p /Gdk/WindowScalingFactor)" = 2
    test "$(xfconf-query -c xsettings -p /Gtk/EnableAnimations)" = false
    test "$(xfconf-query -c xfwm4 -p /general/show_frame_shadow)" = true
    test "$(xfconf-query -c xfwm4 -p /general/shadow_opacity)" = 44
    xfconf-query -c xfce4-desktop -lv | grep -E 'workspace0/last-image[[:space:]]+/usr/share/backgrounds/titanos/titan-pearl.png'
    echo "QA_PERSISTED $boot"
fi

# Allow the host to capture the successful desktop before clean shutdown.
sleep 30
touch "$XDG_RUNTIME_DIR/titanqa-finished"
