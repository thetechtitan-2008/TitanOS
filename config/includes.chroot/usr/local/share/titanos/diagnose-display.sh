#!/bin/sh
# TitanOS read-only display report. Runs *inside* the live Xfce guest.
# No resolution switch, driver changes, installs, privileged commands or disk writes.
set -u
printf '\n=== TITANOS — DISPLAY & GRAPHICS CHECK ===\n'
printf 'Session: %s | Display: %s | Desktop: %s\n' \
    "${XDG_SESSION_TYPE:-unknown}" "${DISPLAY:-not-set}" "${XDG_CURRENT_DESKTOP:-unknown}"
printf '\n--- Actual connected outputs, modes and active resolution ---\n'
if command -v xrandr >/dev/null 2>&1; then
    xrandr --current 2>&1 | sed -n '1,70p'
else
    printf 'XRandR not installed in this session.\n'
fi
printf '\n--- Xfce compositor and decoration ---\n'
if command -v xfconf-query >/dev/null 2>&1; then
    for setting in /general/theme /general/use_compositing /general/show_frame_shadow; do
        printf 'xfwm4 %s: ' "$setting"
        xfconf-query -c xfwm4 -p "$setting" 2>/dev/null || printf 'not configured\n'
    done
    for setting in /Net/ThemeName /Net/IconThemeName /Net/FontName /Xft/Antialias /Xft/Hinting /Xft/RGBA /Gdk/WindowScalingFactor; do
        printf 'xsettings %s: ' "$setting"
        xfconf-query -c xsettings -p "$setting" 2>/dev/null || printf 'not configured\n'
    done
fi
printf '\n--- Renderer ---\n'
if command -v glxinfo >/dev/null 2>&1; then
    glxinfo -B 2>&1 | sed -n '1,38p'
else
    printf 'glxinfo unavailable: GPU hardware acceleration NOT verified.\n'
fi
printf '\n--- Graphics adapters exposed to this guest ---\n'
if command -v lspci >/dev/null 2>&1; then
    lspci -nn 2>/dev/null | grep -Ei 'VGA|3D|Display' || true
fi
printf '\nRead-only report complete. Use the Xfce Display Settings app for user-controlled resolution/scaling changes.\n'
