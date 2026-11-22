#!/bin/bash
# Only runs inside the isolated disposable disk in GitHub Stage 5 CI.
set -euo pipefail
exec > /dev/ttyS1 2>&1
trap 'rc=$?; echo "QA_FAILURE line=$LINENO exit=$rc"; systemctl --user status titanos-picom.service --no-pager || true; journalctl --user -u titanos-picom.service -n 30 --no-pager || true' ERR
boot=$(cat /proc/sys/kernel/random/boot_id)
echo "QA_DESKTOP $boot"
sleep 25
app=/usr/local/share/titanos/appearance.py
picom=/usr/local/share/titanos/picom-session.py
store="$HOME/.local/state/titanos"
unit=titanos-picom.service

if [[ ! -e "$HOME/.qa-first-boot" ]]; then
    python3 "$app" --apply pearl
    python3 "$app" --scale 2
    python3 "$app" --motion reduced
    python3 "$app" --effects balanced
    # Verify both compositor modes on the actual running X11 session.
    previous=$(xfconf-query -c xfwm4 -p /general/use_compositing)
    [[ "$previous" == true || "$previous" == false ]]
    printf '%s\n' "$previous" > "$HOME/.qa-xfwm-before"
    python3 "$picom" enable
    test "$(systemctl --user is-active "$unit")" = active
    test "$(xfconf-query -c xfwm4 -p /general/use_compositing)" = false
    test "$(cat "$store/xfwm-before-picom")" = "$previous"
    test -f "$store/picom-enabled"
    pid=$(systemctl --user show "$unit" -p MainPID --value)
    [[ "$pid" =~ ^[0-9]+$ && "$pid" -gt 1 ]]
    ps -p "$pid" -o comm= | grep -q picom
    echo "QA_PICOM_ENABLED pid=$pid"
    # Restart Picom via TitanOS Appearance's existing motion toggle;
    # after switching reduced motion back, Picom must still be live.
    python3 "$app" --motion smooth
    test "$(systemctl --user is-active "$unit")" = active
    python3 "$app" --motion reduced
    test "$(systemctl --user is-active "$unit")" = active
    echo "QA_PICOM_REDUCED_MOTION"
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
    # Picom must resume from its opt-in marker after a full guest power cycle,
    # and disabling it must restore the user's exact previous preference.
    test -f "$store/picom-enabled"
    test "$(systemctl --user is-active "$unit")" = active
    test "$(xfconf-query -c xfwm4 -p /general/use_compositing)" = false
    echo "QA_PICOM_REBOOT_PERSISTED"
    python3 "$picom" disable
    test "$(systemctl --user is-active "$unit")" = inactive
    test ! -f "$store/picom-enabled"
    test ! -f "$store/xfwm-before-picom"
    test "$(xfconf-query -c xfwm4 -p /general/use_compositing)" = "$(cat "$HOME/.qa-xfwm-before")"
    echo "QA_PICOM_XFWM_RESTORED"
    # Force a Picom-only crash INSIDE THE DISPOSABLE CLOUD GUEST.
    # systemd must restore Xfwm4 and clear the opt-in to avoid re-crashing
    # every login. This command never runs on the user's computer.
    python3 "$picom" enable
    pid=$(systemctl --user show "$unit" -p MainPID --value)
    [[ "$pid" =~ ^[0-9]+$ && "$pid" -gt 1 ]]
    ps -p "$pid" -o comm= | grep -q picom
    kill -KILL "$pid"
    recovered=0
    for i in $(seq 1 40); do
        if [[ ! -e "$store/picom-enabled" && ! -e "$store/xfwm-before-picom" ]] &&
           [[ "$(xfconf-query -c xfwm4 -p /general/use_compositing)" == "$(cat "$HOME/.qa-xfwm-before")" ]]; then
            recovered=1
            break
        fi
        sleep .5
    done
    test "$recovered" = 1
    test "$(systemctl --user is-active "$unit" 2>/dev/null || true)" != active
    echo "QA_PICOM_CRASH_SAFE"
    # Test real Xfce user-session theme changes (not an isolated tty2
    # D-Bus daemon). Verify each newly committed Xfwm + icon theme and the
    # matching Xfdesktop wallpaper path after choosing the palette.
    for theme in original obsidian aurora pearl imperial cosmos original; do
        python3 "$app" --apply "$theme"
        if [[ "$theme" == original ]]; then
            wallpaper=cinematic-blackhole.png
            icon=Titan-Cosmos
            frame=Titan-Cosmos
        else
            wallpaper="titan-$theme.png"
            icon="Titan-${theme^}"
            frame="Titan-${theme^}"
        fi
        test "$(xfconf-query -c xsettings -p /Net/IconThemeName)" = "$icon"
        test "$(xfconf-query -c xfwm4 -p /general/theme)" = "$frame"
        xfconf-query -c xfce4-desktop -lv | grep -F "/usr/share/backgrounds/titanos/$wallpaper"
        echo "QA_THEME_APPLIED $theme"
    done
    echo "QA_SIX_THEMES_GRAPHICAL_SESSION"
    echo "QA_PERSISTED $boot"
fi
