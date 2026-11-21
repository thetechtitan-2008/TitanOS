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
    # Read XRandR framebuffer geometry, not the size of the VM viewer.
    # A 16:9 guest on a 16:9 host can still look blurry if the host
    # stretches a 1536x864 image across a 1920x1080 physical LCD.
    xrandr --current 2>/dev/null | awk '/^Screen [0-9]+:/ {
        for (i = 1; i < NF - 2; i++)
            if ($i == "current") {
                w = $(i+1); h = $(i+3); gsub(",", "", h)
                if (w+0 > 0 && h+0 > 0)
                    printf "Guest source: %sx%s; aspect %.4f; compare with native physical monitor pixels.\n", w, h, w/h
                exit
            }
    }'
else
    printf 'XRandR not installed in this session.\n'
fi
printf '\n--- Xfce compositor and decoration ---\n'
if command -v xfconf-query >/dev/null 2>&1; then
    for setting in /general/theme /general/use_compositing /general/show_frame_shadow /general/show_dock_shadow /general/show_popup_shadow /general/shadow_opacity /general/inactive_opacity; do
        printf 'xfwm4 %s: ' "$setting"
        xfconf-query -c xfwm4 -p "$setting" 2>/dev/null || printf 'not configured\n'
    done
    for setting in /Net/ThemeName /Net/IconThemeName /Net/FontName /Gtk/EnableAnimations /Xft/Antialias /Xft/Hinting /Xft/HintStyle /Xft/RGBA /Xft/DPI /Gdk/WindowScalingFactor; do
        printf 'xsettings %s: ' "$setting"
        xfconf-query -c xsettings -p "$setting" 2>/dev/null || printf 'not configured\n'
    done
fi
printf '\n--- Application scaling environment ---\n'
printf 'GDK_SCALE=%s GDK_DPI_SCALE=%s QT_SCALE_FACTOR=%s\n' \
    "${GDK_SCALE:-unset}" "${GDK_DPI_SCALE:-unset}" "${QT_SCALE_FACTOR:-unset}"
printf 'Native 1920x1080 Windows panel at 125%% DPI: 1536x864 is the logical size, NOT the physical size.\n'
printf 'Selecting a matching 16:9 mode prevents geometric stretch; matching physical pixels avoids upscaling blur.\n'
printf '\n--- Conservative TitanOS display-scaling guidance ---\n'
if command -v python3 >/dev/null 2>&1 &&
   [ -r /usr/local/share/titanos/appearance.py ]; then
    python3 /usr/local/share/titanos/appearance.py --display-advice 2>/dev/null ||
        printf 'Display guidance unavailable; no settings changed.\n'
fi
printf 'Xfwm shadows require compositing; TitanOS never enables it automatically.\n'
printf 'Native Xfwm4 cannot provide real-time background blur or macOS-style window physics.\n'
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
