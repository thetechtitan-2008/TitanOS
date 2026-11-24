#!/usr/bin/env python3
"""TitanOS Appearance: six durable, reversible Xfce themes for the current OS.

Changes only the current user's Xfce preferences. Never writes physical
storage, guest partitions, system boot files or unrelated application data.
The LIVE edition does not persist changes after a VM power-off.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # / in installed system; config/includes.chroot in source
THEMES = sorted(json.loads((HERE / "themes.json").read_text(encoding="utf-8"))["themes"],
                key=lambda theme: theme["id"] != "original")
THEME_BY_ID = {entry["id"]: entry for entry in THEMES}
BEGIN = "/* BEGIN TITANOS MANAGED PALETTE */"
END = "/* END TITANOS MANAGED PALETTE */"
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
CSS_PATH = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "gtk-3.0/gtk.css"


def asset_locations(theme):
    return (ROOT / "usr/share/backgrounds/titanos" / theme.get("wallpaper", "titan-" + theme["id"] + ".svg"),
            ROOT / "usr/share/themes" / theme.get("xfwm", "Titan-" + theme["id"].title()) / "xfwm4")


def validate_assets():
    issues = []
    for t in THEMES:
        wallpaper, frame = asset_locations(t)
        if not wallpaper.is_file():
            issues.append("Missing wallpaper: " + str(wallpaper))
        if not (frame / "themerc").is_file():
            issues.append("Missing XFWM theme: " + str(frame))
        if not (frame / "close-active.png").is_file():
            issues.append("Missing window buttons: " + str(frame))
        icon_theme = ROOT / "usr/share/icons" / t["icon"]
        if not (icon_theme / "index.theme").is_file():
            issues.append("Missing vector icon theme: " + str(icon_theme))
    return issues


def run(argv, required=True, timeout=8):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    if required and result.returncode:
        raise RuntimeError(f"{argv[0]} failed: {result.stderr.strip()}")
    return result


def _cached_display_outputs():
    """Reuse a recent, same-DISPLAY XRandR result only during transient stalls.

    Never trust arbitrary cached monitor names, stale/moved sessions or
    unbounded workspace/output counts. Fresh XRandR remains authoritative.
    """
    path = STATE / "display-outputs-last-good.json"
    try:
        if not 0 <= time.time() - path.stat().st_mtime <= 900:
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("display") != os.environ.get("DISPLAY", ""):
            return None
        screen, monitors = data["screen"], data["monitors"]
        if not isinstance(screen, str) or not re.fullmatch(r"[0-9]{1,2}", screen):
            return None
        if not isinstance(monitors, list) or not 1 <= len(monitors) <= 8:
            return None
        if len(set(map(str, monitors))) != len(monitors):
            return None
        if any(not isinstance(name, str) or not
               re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", name)
               for name in monitors):
            return None
        return screen, monitors
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def display_outputs():
    try:
        output = run(["xrandr", "--query"]).stdout
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        # Slow software-rendered Xfce can temporarily stall XRandR. Reuse
        # only a recently verified monitor profile from this DISPLAY.
        saved = _cached_display_outputs()
        if saved is not None:
            return saved
        raise RuntimeError(
            "Display query unavailable and no recent monitor snapshot exists; "
            "retry when the Xfce desktop responds.") from exc
    screen = re.search(r"^Screen\s+(\d+):", output, re.MULTILINE)
    devices = [cols[0] for line in output.splitlines()
               if len(cols := line.split()) >= 2 and cols[1] == "connected"]
    if not screen or not devices:
        raise RuntimeError("No connected XRandR display; open TitanOS in an Xfce desktop.")
    screen_id = screen.group(1)
    if len(devices) <= 8 and re.fullmatch(r"[0-9]{1,2}", screen_id) and all(
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", name)
            for name in devices):
        try:
            atomic_write(STATE / "display-outputs-last-good.json", json.dumps({
                "display": os.environ.get("DISPLAY", ""),
                "screen": screen_id, "monitors": devices}))
        except OSError:
            # Cache is optional; usable live XRandR need not have writable home.
            pass
    return screen_id, devices


def xfget(channel, key):
    result = run(["xfconf-query", "-c", channel, "-p", key], required=False)
    return result.stdout.strip() if result.returncode == 0 else None


def workspace_indices():
    """Cover current workspaces without modifying the user's workspace count.

    Xfce starts with two in our desktop template. Users can add workspaces;
    restricting wallpaper changes to 0/1 would leave later workspaces using
    an unrelated theme. Clamp malformed or extreme Xfconf values for safety.
    """
    raw = xfget("xfwm4", "/general/workspace_count")
    try:
        count = int(raw)
    except (TypeError, ValueError):
        count = 2
    if not 1 <= count <= 16:
        count = 2
    return range(count)


def xfset(channel, key, kind, value):
    command = ["xfconf-query", "-c", channel, "-p", key]
    if xfget(channel, key) is None:
        command += ["--create", "-t", kind]
    run(command + ["-s", str(value)])


def set_property_from_snapshot(channel, key, kind, value, previous):
    """Apply from the transaction snapshot without a second xfconf process.

    A theme first reads all prior values for full rollback. Re-querying the
    same value for every property doubled the read-side round trips, which is
    costly under CPU-emulated guest graphics. Keep --create for missing keys
    and skip unchanged values; failures still use the existing rollback path.
    """
    if previous == str(value):
        return
    command = ["xfconf-query", "-c", channel, "-p", key]
    if previous is None:
        command += ["--create", "-t", kind]
    run(command + ["-s", str(value)])


def set_properties(changes):
    original = []
    for channel, key, kind, value in changes:
        original.append((channel, key, kind, xfget(channel, key)))
    return original


def restore_properties(snapshot):
    for channel, key, kind, previous in snapshot:
        try:
            if previous is None:
                run(["xfconf-query", "-c", channel, "-p", key, "-r"], required=False)
            else:
                xfset(channel, key, kind, previous)
        except (OSError, RuntimeError, subprocess.SubprocessError):
            pass


def gnome_color_scheme():
    """Optional GTK4/libadwaita preference, never a hard dependency."""
    try:
        result = run(["gsettings", "get", "org.gnome.desktop.interface",
                      "color-scheme"], required=False)
        scheme = result.stdout.strip().strip("'")
        if result.returncode == 0 and scheme in (
                "default", "prefer-dark", "prefer-light"):
            return scheme
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def set_gnome_color_scheme(value):
    # Do not let an unavailable GNOME schema break the Xfce theme transaction.
    # Only called when gsettings get already proved this key is supported.
    if value is not None:
        result = run(["gsettings", "set", "org.gnome.desktop.interface",
                      "color-scheme", value], required=False)
        if result.returncode != 0:
            raise RuntimeError("Could not update the GNOME application color preference")


def palette_css(t):
    # Lightweight, compositor-compatible translucency rather than an
    # unsupported Xfce blur shader. Hover changes use GTK native easing.
    def glass(value, opacity):
        r, g, b = (int(value[i:i + 2], 16) for i in (1, 3, 5))
        return f"rgba({r},{g},{b},{opacity})"

    panel_glass = glass(t["panel"], .96)
    dock_glass = glass(t["dock"], .95)
    # Existing CSS is preserved verbatim outside one explicitly marked block.
    return f"""
{BEGIN}
@define-color titanos-accent {t["accent"]};
.xfce4-panel, #XfcePanelWindow-1 {{
  background-image: none; background-color: {panel_glass}; color: {t["fg"]};
}}
#XfcePanelWindow-2 {{
  background-image: none; background-color: {dock_glass};
  border-color: {t["accent2"]}; border-radius: 20px;
}}
.xfce4-panel button {{ color: {t["fg"]};
  transition: background-color 150ms ease-out, border-color 180ms ease-out;
}}
.xfce4-panel button:hover, .xfce4-panel button:checked {{
  background-image: none; background-color: {t["surface"]};
  border-color: {t["accent"]};
}}
window.background, dialog.background {{
  background-color: {t["bg"]}; color: {t["fg"]};
}}
headerbar, .titlebar {{
  background-image: none; background-color: {t["surface"]};
  color: {t["fg"]}; border-color: {t["accent2"]};
}}
entry, spinbutton, menu, popover {{
  background-image: none; background-color: {t["surface"]};
  color: {t["fg"]}; border-color: {t["accent2"]};
}}
entry:focus, spinbutton:focus, button:focus {{ border-color: {t["accent"]}; }}
menuitem:hover, button:hover {{ background-color: {t["dock"]}; }}
window.titan {{ background-color: {t["bg"]}; color: {t["fg"]}; }}
.titan label, .titan .brand, .titan .hero, .titan .section, .titan .card-title {{
  color: {t["fg"]};
}}
.titan .sidebar {{ background-image: none; background-color: {t["panel"]}; }}
.titan .card, .titan .notice, .titan .facts {{
  background-color: {t["surface"]}; color: {t["fg"]}; border-color: {t["accent2"]};
}}
.titan .card:hover, .titan .nav:hover, .titan .nav:checked {{
  background-color: {t["dock"]}; border-color: {t["accent"]};
}}
.titan .muted {{ color: {t["muted"]}; }}
.titan .eyebrow {{ color: {t["accent"]}; }}
{END}
"""


def managed_css(current, palette):
    if BEGIN in current or END in current:
        if current.count(BEGIN) != 1 or current.count(END) != 1:
            raise RuntimeError("Conflicting managed CSS markers; refusing to edit your GTK stylesheet.")
        start = current.index(BEGIN)
        finish = current.index(END) + len(END)
        if start >= finish:
            raise RuntimeError("Malformed TitanOS CSS section.")
        current = current[:start] + current[finish:]
    return current.rstrip("\n") + "\n\n" + palette


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False,
        prefix=".titanos-", suffix=".tmp"
    ) as tmp:
        tmp.write(content)
        temp_name = tmp.name
    os.replace(temp_name, path)


def save_user_preference(channel, key, kind, value, filename, data):
    """Transactional, per-user Xfce preference with a login recovery copy."""
    path = STATE / filename
    prior = xfget(channel, key)
    prior_file = path.read_text(encoding="utf-8") if path.exists() else None
    try:
        xfset(channel, key, kind, value)
        atomic_write(path, json.dumps(data, indent=2))
    except Exception:
        restore_properties([(channel, key, kind, prior)])
        if prior_file is None:
            path.unlink(missing_ok=True)
        else:
            atomic_write(path, prior_file)
        raise


def session_refresh():
    """Queue a latest-wins repaint without blocking a committed theme choice.

    Launching independent xfdesktop reloads for consecutive themes allowed an
    older 4K software-rendered repaint to overtake a newer selection. A small
    unprivileged worker serializes refreshes with a per-user file lock and
    coalesces duplicate requests; the saved Xfce settings remain authoritative.
    """
    try:
        atomic_write(STATE / "appearance-refresh-request.json",
                     json.dumps({"generation": uuid.uuid4().hex}))
        subprocess.Popen([sys.executable, str(HERE / "refresh-desktop.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        # Never roll back an already saved theme solely because the desktop
        # session is unavailable; next-login theme sync will still recover it.
        pass


def theme_property_changes(theme):
    wallpaper, frame = asset_locations(theme)
    screen, monitors = display_outputs()
    workspaces = tuple(workspace_indices())
    changes = [
        ("xsettings", "/Net/ThemeName", "string", theme["gtk"]),
        ("xsettings", "/Net/IconThemeName", "string", theme["icon"]),
        ("xfwm4", "/general/theme", "string", frame.parent.name),
        # Preserve the user-selected compositor state. Enabling effects on an
        # unstable or software-rendered GPU can hang the live desktop.
        ("xfce4-panel", "/panels/dark-mode", "bool", str(not theme["light"]).lower()),
    ]
    for index, monitor in enumerate(monitors):
        for workspace in workspaces:
            key = f"/backdrop/screen{screen}/monitor{monitor}/workspace{workspace}"
            changes.extend([
                ("xfce4-desktop", key + "/last-image", "string", str(wallpaper)),
                ("xfce4-desktop", key + "/image-style", "int", "5"),
            ])
        legacy = f"/backdrop/screen{screen}/monitor{index}"
        changes.extend([
            ("xfce4-desktop", legacy + "/image-path", "string", str(wallpaper)),
            ("xfce4-desktop", legacy + "/last-image", "string", str(wallpaper)),
            ("xfce4-desktop", legacy + "/last-single-image", "string", str(wallpaper)),
            ("xfce4-desktop", legacy + "/image-style", "int", "5"),
        ])
    # XRandR and Xfdesktop can expose distinct names for the same monitor
    # (e.g. VGA-1 vs Virtual-1 in software QEMU). If the ORIGINAL TitanOS
    # profile already contains the Virtual-1 wallpaper slot, maintain it too
    # instead of leaving the visible desktop stuck on the previous art.
    # Never create an alias on systems that do not already have that slot.
    if "Virtual-1" not in monitors:
        alias = f"/backdrop/screen{screen}/monitorVirtual-1"
        try:
            exists = xfget("xfce4-desktop", alias + "/workspace0/last-image") is not None
        except (OSError, RuntimeError, subprocess.SubprocessError):
            exists = False
        if exists:
            for workspace in workspaces:
                key = alias + f"/workspace{workspace}"
                changes.extend([
                    ("xfce4-desktop", key + "/last-image", "string", str(wallpaper)),
                    ("xfce4-desktop", key + "/image-style", "int", "5"),
                ])
    return changes


def apply_theme(theme_id):
    theme = THEME_BY_ID[theme_id]
    errors = validate_assets()
    if errors:
        raise RuntimeError("; ".join(errors))
    changes = theme_property_changes(theme)
    css_before = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    css_next = managed_css(css_before, palette_css(theme))
    previous_rollback = STATE / "appearance-rollback.json"
    previous_current = STATE / "appearance-current.json"
    rollback_before = previous_rollback.read_text(encoding="utf-8") if previous_rollback.exists() else None
    current_before = previous_current.read_text(encoding="utf-8") if previous_current.exists() else None
    original = set_properties(changes)
    previous_gnome_scheme = gnome_color_scheme()
    try:
        for (channel, key, kind, value), (_, _, _, prior) in zip(changes, original):
            set_property_from_snapshot(channel, key, kind, value, prior)
        # Keep GTK4/libadwaita applications coordinated with light/dark Xfce
        # without replacing GNOME Software or its working native components.
        if previous_gnome_scheme is not None:
            set_gnome_color_scheme("prefer-light" if theme["light"] else "prefer-dark")
        atomic_write(CSS_PATH, css_next)
        STATE.mkdir(parents=True, exist_ok=True)
        atomic_write(previous_rollback, json.dumps(
            {"settings": original, "css": css_before, "previous_theme": current_before,
             "gnome_scheme": previous_gnome_scheme}, indent=2))
        atomic_write(previous_current, json.dumps(
            {"theme": theme_id, "name": theme["name"]}, indent=2))
    except Exception:
        restore_properties(original)
        if previous_gnome_scheme is not None:
            try:
                set_gnome_color_scheme(previous_gnome_scheme)
            except (OSError, RuntimeError, subprocess.SubprocessError):
                # Always restore the Xfce/CSS rollback snapshot, even if the
                # optional GNOME settings service itself stopped responding.
                pass
        atomic_write(CSS_PATH, css_before)
        # A failed theme change must not overwrite a previously working
        # rollback checkpoint or the user's last successful theme choice.
        for path, old_content in ((previous_rollback, rollback_before),
                                  (previous_current, current_before)):
            if old_content is None:
                path.unlink(missing_ok=True)
            else:
                atomic_write(path, old_content)
        raise
    session_refresh()


def rollback():
    source = STATE / "appearance-rollback.json"
    if not source.is_file():
        raise RuntimeError("No earlier TitanOS theme settings are saved.")
    saved = json.loads(source.read_text(encoding="utf-8"))
    restore_properties(saved["settings"])
    if saved.get("gnome_scheme") is not None:
        set_gnome_color_scheme(saved["gnome_scheme"])
    atomic_write(CSS_PATH, saved["css"])
    current = STATE / "appearance-current.json"
    previous_theme = saved.get("previous_theme")
    if previous_theme is None:
        current.unlink(missing_ok=True)
    else:
        atomic_write(current, previous_theme)
    session_refresh()


def current_theme():
    try:
        return json.loads((STATE / "appearance-current.json").read_text())["name"]
    except (OSError, KeyError, ValueError):
        return "Titan Original (default on new profiles)"


def animations_enabled():
    """Read the existing Xfce GTK animation preference without changing it."""
    try:
        return xfget("xsettings", "/Gtk/EnableAnimations") != "false"
    except (OSError, RuntimeError, subprocess.SubprocessError):
        return True


def set_animations(enabled):
    """Opt-in per-user motion setting, saved separately for login recovery."""
    if not isinstance(enabled, bool):
        raise ValueError("Expected a boolean animation preference.")
    save_user_preference("xsettings", "/Gtk/EnableAnimations", "bool",
                         "true" if enabled else "false", "motion-preference.json",
                         {"enabled": enabled})
    if (STATE / "picom-enabled").exists():
        run([sys.executable, str(HERE / "picom-session.py"), "reload"], timeout=35)


def display_scale():
    """Read persistent HiDPI; in minimal WSL previews, default safely to 1×."""
    try:
        result = xfget("xsettings", "/Gdk/WindowScalingFactor")
        return 2 if result == "2" else 1
    except (OSError, RuntimeError, subprocess.SubprocessError):
        return 1


def set_display_scale(scale):
    """Opt-in per-user HiDPI scaling; never alters display mode or drivers."""
    if type(scale) is not int or scale not in (1, 2):
        raise ValueError("TitanOS supports only 1x or 2x integer GTK scaling.")
    save_user_preference("xsettings", "/Gdk/WindowScalingFactor", "int",
                         str(scale), "scale-preference.json", {"scale": scale})


def auto_display_scale():
    """Choose 2× only for a brand-new profile on exclusively 4K displays.

    An explicit 1×/2× choice, any existing Xfconf scaling value, missing
    XRandR, or mixed-resolution outputs always wins. This runs once per
    new user configuration, never overrides a previously selected scale,
    and never changes XRandR resolution, hardware drivers or compositor.
    """
    if (STATE / "scale-preference.json").exists():
        return "Existing TitanOS scale preserved"
    if xfget("xsettings", "/Gdk/WindowScalingFactor") is not None:
        return "Existing Xfce scale preserved"
    try:
        response = run(["xrandr", "--query"], required=False)
        if response.returncode:
            return "No connected screen detected; scaling unchanged"
        active = []
        for line in response.stdout.splitlines():
            if not re.match(r"^\S+\s+connected\b", line):
                continue
            size = re.search(r"\b(\d{3,5})x(\d{3,5})\+\d+\+\d+", line)
            if size:
                w, h = (int(value) for value in size.groups())
                active.append((w, h))
        if not active:
            return "No active display mode; scaling unchanged"
        if all(max(w, h) >= 3000 and min(w, h) >= 1700 for w, h in active):
            set_display_scale(2)
            return "Automatically saved 2× GTK scale for new 4K-only profile"
    except (OSError, RuntimeError, subprocess.SubprocessError):
        return "Auto-scale unavailable; scaling unchanged"
    return "Standard or mixed-resolution screens; scaling unchanged"


def display_scale_advice():
    """Conservative guidance, never silently changes a display or setting."""
    try:
        response = run(["xrandr", "--query"], required=False)
        if response.returncode:
            return "Display detection unavailable; choose 1× or 2× manually."
        sizes = []
        for line in response.stdout.splitlines():
            if not re.match(r"^\S+\s+connected\b", line):
                continue
            match = re.search(r"\b(\d{3,5})x(\d{3,5})\+\d+\+\d+", line)
            if match:
                sizes.append(tuple(map(int, match.groups())))
        if not sizes:
            return "Active monitor dimensions unavailable; scaling is manual."
        hi_dpi = [max(w, h) >= 3000 and min(w, h) >= 1700 for w, h in sizes]
        if all(hi_dpi):
            return "HiDPI display detected: 2× GTK scaling is a useful starting point."
        if any(hi_dpi):
            return "Mixed-resolution monitors: GTK scaling is global. Choose carefully."
        return "Standard-resolution display: 1× GTK scaling is a useful starting point."
    except (OSError, RuntimeError, subprocess.SubprocessError):
        return "Display detection unavailable; choose 1× or 2× manually."


WINDOW_EFFECT_PRESETS = {
    # Xfwm4-supported knobs only (Debian/Xfce own xfwm4 defaults).
    # Do NOT switch the compositor on, since the VM may be software-rendered.
    "balanced": [
        ("xfwm4", "/general/show_frame_shadow", "bool", "true"),
        ("xfwm4", "/general/show_popup_shadow", "bool", "true"),
        ("xfwm4", "/general/show_dock_shadow", "bool", "true"),
        ("xfwm4", "/general/shadow_opacity", "int", "44"),
        ("xfwm4", "/general/frame_opacity", "int", "100"),
        ("xfwm4", "/general/inactive_opacity", "int", "100"),
        ("xfwm4", "/general/move_opacity", "int", "100"),
        ("xfwm4", "/general/resize_opacity", "int", "100"),
    ],
    "minimal": [
        ("xfwm4", "/general/show_frame_shadow", "bool", "false"),
        ("xfwm4", "/general/show_popup_shadow", "bool", "false"),
        ("xfwm4", "/general/show_dock_shadow", "bool", "false"),
        ("xfwm4", "/general/shadow_opacity", "int", "0"),
        ("xfwm4", "/general/frame_opacity", "int", "100"),
        ("xfwm4", "/general/inactive_opacity", "int", "100"),
        ("xfwm4", "/general/move_opacity", "int", "100"),
        ("xfwm4", "/general/resize_opacity", "int", "100"),
    ],
}


def current_window_effects():
    try:
        saved = json.loads((STATE / "window-effects.json").read_text(encoding="utf-8"))
        if saved.get("profile") in WINDOW_EFFECT_PRESETS:
            return saved["profile"]
    except (OSError, AttributeError, ValueError):
        pass
    return "system"


def set_window_effects(profile):
    """Persist tested Xfwm4 settings, without touching GPU or compositing mode.

    The saved preference can be restored on next login, but a disabled or
    unsupported compositor is always left unchanged for guest safety.
    """
    if profile not in WINDOW_EFFECT_PRESETS:
        raise ValueError("Choose balanced or minimal TitanOS window effects.")
    changes = WINDOW_EFFECT_PRESETS[profile]
    previous = set_properties(changes)
    save = STATE / "window-effects.json"
    prior_save = save.read_text(encoding="utf-8") if save.is_file() else None
    try:
        for channel, key, kind, value in changes:
            if xfget(channel, key) != value:
                xfset(channel, key, kind, value)
        atomic_write(save, json.dumps({"profile": profile}, indent=2))
    except Exception:
        restore_properties(previous)
        if prior_save is None:
            save.unlink(missing_ok=True)
        else:
            atomic_write(save, prior_save)
        raise


def sync_saved_session():
    """Repair only missing/different settings after Xfce logs in.

    Never rewrites appearance-rollback.json, never enables compositing, and
    does not override preferences unless the user explicitly saved TitanOS
    selections. This is idempotent and safe to retry on another login.
    """
    changes = []
    theme = None
    desired_css = None
    saved_css = None
    saved_gnome = None
    target_gnome = None
    theme_changes_needed = False

    for filename, field, channel, key, kind, valid in (
        ("scale-preference.json", "scale", "xsettings",
         "/Gdk/WindowScalingFactor", "int", (1, 2)),
        ("motion-preference.json", "enabled", "xsettings",
         "/Gtk/EnableAnimations", "bool", (True, False)),
    ):
        try:
            value = json.loads((STATE / filename).read_text(encoding="utf-8"))[field]
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if filename == "scale-preference.json" and type(value) is int and value in valid:
            desired = str(value)
        elif filename == "motion-preference.json" and type(value) is bool:
            desired = "true" if value else "false"
        else:
            continue
        if xfget(channel, key) != desired:
            changes.append((channel, key, kind, desired))

    effect_id = current_window_effects()
    if effect_id in WINDOW_EFFECT_PRESETS:
        for channel, key, kind, value in WINDOW_EFFECT_PRESETS[effect_id]:
            if xfget(channel, key) != value:
                changes.append((channel, key, kind, value))

    selected_id = None
    try:
        candidate = json.loads((STATE / "appearance-current.json").read_text(encoding="utf-8"))
        if candidate.get("theme") in THEME_BY_ID:
            selected_id = candidate["theme"]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    if selected_id is not None:
        theme = THEME_BY_ID[selected_id]
        if validate_assets():
            raise RuntimeError("Saved TitanOS theme cannot be synced: missing artwork.")
        for channel, key, kind, value in theme_property_changes(theme):
            if xfget(channel, key) != value:
                changes.append((channel, key, kind, value))
                theme_changes_needed = True
        saved_css = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
        desired_css = managed_css(saved_css, palette_css(theme))
        if desired_css != saved_css:
            theme_changes_needed = True
        saved_gnome = gnome_color_scheme()
        target_gnome = "prefer-light" if theme["light"] else "prefer-dark"
        if saved_gnome == target_gnome:
            target_gnome = None

    if not changes and not theme_changes_needed and target_gnome is None:
        return 0

    previous = set_properties(changes)
    try:
        for channel, key, kind, value in changes:
            xfset(channel, key, kind, value)
        if target_gnome is not None and saved_gnome is not None:
            set_gnome_color_scheme(target_gnome)
        if desired_css is not None and desired_css != saved_css:
            atomic_write(CSS_PATH, desired_css)
    except Exception:
        restore_properties(previous)
        if saved_css is not None and desired_css != saved_css:
            atomic_write(CSS_PATH, saved_css)
        if saved_gnome is not None and target_gnome is not None:
            try:
                set_gnome_color_scheme(saved_gnome)
            except (OSError, RuntimeError, subprocess.SubprocessError):
                pass
        raise
    if theme_changes_needed:
        session_refresh()
    return len(changes) + int(desired_css is not None and desired_css != saved_css) + int(target_gnome is not None)


def current_theme_id():
    """Existing selection for Appearance panel colors; safe on first boot."""
    try:
        saved = json.loads((STATE / "appearance-current.json").read_text())
        if saved.get("theme") in THEME_BY_ID:
            return saved["theme"]
    except (OSError, ValueError, AttributeError):
        pass
    return "original"


def panel_css(theme):
    """Small theme-aware GTK3 Appearance palette; independent of compositor."""
    return f"""
window.titan-appearance {{ background-color: {theme['bg']}; color: {theme['fg']}; }}
.titan-appearance label {{ color: {theme['fg']}; }}
.titan-appearance .titan-kicker {{ color: {theme['accent']}; font-size: 12px; font-weight: 700; }}
.titan-appearance .titan-subtle {{ color: {theme['muted']}; }}
.titan-appearance .titan-state {{ background-color: {theme['surface']}; padding: 12px 14px;
  border: 1px solid {theme['accent2']}; border-radius: 12px; }}
.titan-appearance .titan-theme-row {{ background-color: {theme['surface']};
  border: 1px solid {theme['accent2']}; border-radius: 16px; padding: 10px;
  transition: background-color 160ms ease-out, border-color 180ms ease-out; }}
.titan-appearance .titan-theme-row:hover {{ background-color: {theme['dock']};
  border-color: {theme['accent']}; }}
.titan-appearance button.titan-action {{ background-image: none;
  background-color: {theme['dock']}; color: {theme['fg']};
  border: 1px solid {theme['accent']}; border-radius: 10px; padding: 9px 16px;
  transition: background-color 150ms ease-out; }}
.titan-appearance button.titan-action:hover {{ background-color: {theme['panel']}; }}
.titan-appearance button.titan-restore {{ background-image: none;
  background-color: {theme['surface']}; color: {theme['fg']};
  border-radius: 10px; border: 1px solid {theme['accent2']}; padding: 8px 14px; }}
""".encode("utf-8")


def appearance_geometry(screen_width, screen_height):
    """Fit available GTK logical pixels rather than the physical framebuffer.

    At 2× scaling, 1920×1080 becomes roughly 960×540 logical pixels.
    Compact screens scroll ALL theme and control rows without losing
    Restore/Reduced Motion/HiDPI access off the bottom of the display.
    """
    sw, sh = max(320, screen_width), max(280, screen_height)
    compact = sw < 840 or sh < 680
    width = min(sw - 8, 770 if not compact else max(400, sw - 48))
    height = min(sh - 8, 670 if not compact else max(300, sh - 40))
    return width, height, compact


def gui():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gdk, Gtk

    app = Gtk.Window(title="TitanOS Appearance")
    app.get_style_context().add_class("titan-appearance")
    app.set_icon_name("preferences-desktop-theme")
    # Keep the entire panel on screen at compact laptop sizes and HiDPI.
    screen = Gdk.Screen.get_default()
    width, height, compact = appearance_geometry(
        screen.get_width(), screen.get_height())
    app.set_default_size(width, height)
    app.set_size_request(min(width, 440), min(height, 290))
    app.set_position(Gtk.WindowPosition.CENTER)
    appearance_css = panel_css(THEME_BY_ID[current_theme_id()])
    provider = Gtk.CssProvider()
    provider.load_from_data(appearance_css)
    Gtk.StyleContext.add_provider_for_screen(
        screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    app.connect("destroy", lambda _win: Gtk.StyleContext.remove_provider_for_screen(
        screen, provider))
    app.connect("destroy", Gtk.main_quit)
    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    outer.set_border_width(12 if compact else 24)
    app.add(outer)

    def label(value):
        widget = Gtk.Label(label=value, xalign=0)
        widget.set_line_wrap(True)
        return widget

    heading = label("TITANOS  /  APPEARANCE")
    heading.get_style_context().add_class("titan-kicker")
    outer.pack_start(heading, False, False, 0)
    hero = label("TitanOS Appearance")
    hero.set_markup("<span size='xx-large' weight='bold'>Make it yours.</span>")
    outer.pack_start(hero, False, False, 0)
    description = label("Six coordinated desktops, including Titan Original. Matching vector icons, wallpapers, windows and dock accents.")
    description.get_style_context().add_class("titan-subtle")
    outer.pack_start(description, False, False, 0)
    status = label("Current: " + current_theme())
    status.get_style_context().add_class("titan-state")
    outer.pack_start(status, False, False, 0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    outer.pack_start(scroll, True, True, 0)
    items = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
    scroll.add(items)
    # On HiDPI laptop screens all controls must remain reachable via the
    # scroll area. On larger desktops retain the familiar pinned controls.
    controls_parent = items if compact else outer

    def error(exc):
        dlg = Gtk.MessageDialog(transient_for=app, modal=True, message_type=Gtk.MessageType.ERROR,
                                buttons=Gtk.ButtonsType.CLOSE, text="Could not change TitanOS Appearance")
        dlg.format_secondary_text(str(exc))
        dlg.run()
        dlg.destroy()

    def activate(_button, theme_id):
        try:
            apply_theme(theme_id)
            provider.load_from_data(panel_css(THEME_BY_ID[theme_id]))
            status.set_text("Current: " + current_theme() + " — saved in your user profile")
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)

    for t in THEMES:
        line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        line.set_border_width(10)
        line.get_style_context().add_class("titan-theme-row")
        swatch = Gtk.DrawingArea()
        swatch.set_size_request(68, 65)
        def paint(_widget, cr, theme=t):
            from gi.repository import Gdk
            for x, color in enumerate((theme["bg"], theme["surface"], theme["accent"], theme["accent2"])):
                rgba = Gdk.RGBA()
                rgba.parse(color)
                Gdk.cairo_set_source_rgba(cr, rgba)
                cr.rectangle(x * 17, 0, 17, 65)
                cr.fill()
            return False
        swatch.connect("draw", paint)
        line.pack_start(swatch, False, False, 0)
        description = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        name = label(t["name"])
        name.set_markup("<b>" + t["name"] + "</b>")
        description.pack_start(name, False, False, 0)
        description.pack_start(label(t["description"]), False, False, 0)
        line.pack_start(description, True, True, 0)
        select = Gtk.Button(label="Apply")
        select.get_style_context().add_class("titan-action")
        select.connect("clicked", activate, t["id"])
        line.pack_end(select, False, False, 0)
        items.pack_start(line, False, False, 0)
    undo = Gtk.Button(label="Restore previous appearance")
    undo.get_style_context().add_class("titan-restore")
    def undo_action(_button):
        try:
            rollback()
            provider.load_from_data(panel_css(THEME_BY_ID[current_theme_id()]))
            status.set_text("Restored earlier appearance settings")
        except (OSError, ValueError, RuntimeError) as exc:
            error(exc)
    undo.connect("clicked", undo_action)
    controls_parent.pack_start(undo, False, False, 0)
    motion = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
    motion_status = label("Motion: " + ("Smooth" if animations_enabled() else "Reduced"))
    motion.pack_start(motion_status, True, True, 0)
    def select_motion(_button, enabled):
        try:
            set_animations(enabled)
            motion_status.set_text("Motion: " + ("Smooth" if enabled else "Reduced") +
                                   " — saved for this user")
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)
    for text_value, enabled in (("Smooth motion", True), ("Reduce motion", False)):
        button = Gtk.Button(label=text_value)
        button.get_style_context().add_class("titan-restore")
        button.connect("clicked", select_motion, enabled)
        motion.pack_end(button, False, False, 0)
    controls_parent.pack_start(motion, False, False, 0)

    effects = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
    effect_status = label("Window effects: " +
                          ("Picom (optional)" if (STATE / "picom-enabled").exists()
                           else current_window_effects().title()))
    effects.pack_start(effect_status, True, True, 0)
    def select_effects(_button, preset):
        try:
            set_window_effects(preset)
            active = xfget("xfwm4", "/general/use_compositing") != "false"
            if (STATE / "picom-enabled").exists():
                effect_status.set_text("Window effects: Picom active — " +
                                       "Xfwm4 fallback preference saved")
            else:
                effect_status.set_text("Window effects: " + preset.title() +
                                       (" — saved" if active else
                                        " — saved (compositor currently off)"))
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)
    for text_value, preset in (("Balanced shadows", "balanced"),
                               ("Minimal effects", "minimal")):
        button = Gtk.Button(label=text_value)
        button.get_style_context().add_class("titan-restore")
        button.connect("clicked", select_effects, preset)
        effects.pack_end(button, False, False, 0)
    controls_parent.pack_start(effects, False, False, 0)

    compositor = Gtk.Button()
    def update_compositor():
        enabled = (STATE / "picom-enabled").exists()
        compositor.set_label("Restore standard Xfwm4 effects" if enabled else
                             "Enable optional Picom blur and window animations")
        effect_status.set_text("Window effects: " +
                               ("Picom (optional)" if enabled else
                                current_window_effects().title()))
    def select_compositor(_button):
        action = "disable" if (STATE / "picom-enabled").exists() else "enable"
        try:
            run([sys.executable, str(HERE / "picom-session.py"), action], timeout=35)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)
        update_compositor()
    update_compositor()
    compositor.connect("clicked", select_compositor)
    items.pack_start(compositor, False, False, 0)

    scaling = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
    scaling_status = label("Display: " + str(display_scale()) + "× GTK")
    scaling.pack_start(scaling_status, True, True, 0)

    def select_scaling(_button, factor):
        try:
            set_display_scale(factor)
            scaling_status.set_text("Display: " + str(factor) +
                                    "× saved — reopen apps to apply")
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)

    for text_value, factor in (("Standard 1×", 1), ("4K HiDPI 2×", 2)):
        button = Gtk.Button(label=text_value)
        button.get_style_context().add_class("titan-restore")
        button.connect("clicked", select_scaling, factor)
        scaling.pack_end(button, False, False, 0)
    controls_parent.pack_start(scaling, False, False, 0)
    scaling_advice = label(display_scale_advice())
    scaling_advice.get_style_context().add_class("titan-subtle")
    controls_parent.pack_start(scaling_advice, False, False, 0)
    controls_parent.pack_start(label("Themes, motion and integer HiDPI scaling persist on installed TitanOS. "
                           "Reopen GTK apps (or sign out and back in) after changing 1×/2× scaling. "
                           "A live ISO resets on power-off. Native Xfce does not offer true blur."),
                     False, False, 0)
    app.show_all()
    Gtk.main()


def main():
    parser = argparse.ArgumentParser(description="TitanOS six-theme Appearance")
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--validate", action="store_true")
    actions.add_argument("--list", action="store_true")
    actions.add_argument("--apply", choices=sorted(THEME_BY_ID))
    actions.add_argument("--restore", action="store_true")
    actions.add_argument("--scale", type=int, choices=(1, 2),
                         help="Set per-user GTK scaling to 1x or 2x; reopen apps")
    actions.add_argument("--motion", choices=("smooth", "reduced"),
                         help="Set the per-user reduced-motion preference")
    actions.add_argument("--effects", choices=sorted(WINDOW_EFFECT_PRESETS),
                         help="Use supported Xfwm4 shadows; never enables the compositor")
    actions.add_argument("--sync", action="store_true",
                         help="Restore explicit TitanOS user settings after login")
    actions.add_argument("--display-advice", action="store_true",
                         help="Read display sizes and recommend a starting GTK scale")
    actions.add_argument("--auto-scale", action="store_true",
                         help="First-login 4K-only detection; preserve existing user scaling")
    options = parser.parse_args()
    if options.list:
        for t in THEMES:
            print(t["id"], t["name"])
    elif options.validate:
        errors = validate_assets()
        if errors:
            print("\n".join(errors), file=sys.stderr)
            raise SystemExit(1)
        print("PASS: six TitanOS wallpaper and Xfwm4 asset sets exist")
    elif options.apply:
        apply_theme(options.apply)
        print("Applied " + THEME_BY_ID[options.apply]["name"])
    elif options.restore:
        rollback()
        print("Restored previous appearance")
    elif options.scale is not None:
        set_display_scale(options.scale)
        print(f"Saved {options.scale}x GTK scaling; reopen applications to apply.")
    elif options.motion:
        set_animations(options.motion == "smooth")
        print(f"Saved {options.motion} motion preference.")
    elif options.effects:
        set_window_effects(options.effects)
        print(f"Saved {options.effects} Xfwm4 effects without enabling compositing.")
    elif options.sync:
        repaired = sync_saved_session()
        print(f"TitanOS restored {repaired} saved setting(s) after login.")
    elif options.display_advice:
        print(display_scale_advice())
    elif options.auto_scale:
        print(auto_display_scale())
    else:
        gui()


if __name__ == "__main__":
    main()
