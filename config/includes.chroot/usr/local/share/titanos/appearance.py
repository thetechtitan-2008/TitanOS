#!/usr/bin/env python3
"""TitanOS Appearance: five durable, reversible Xfce themes for the current OS.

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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # / in installed system; config/includes.chroot in source
THEMES = json.loads((HERE / "themes.json").read_text(encoding="utf-8"))["themes"]
THEME_BY_ID = {entry["id"]: entry for entry in THEMES}
BEGIN = "/* BEGIN TITANOS MANAGED PALETTE */"
END = "/* END TITANOS MANAGED PALETTE */"
STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
CSS_PATH = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config"))) / "gtk-3.0/gtk.css"


def asset_locations(theme):
    return (ROOT / "usr/share/backgrounds/titanos" / ("titan-" + theme["id"] + ".svg"),
            ROOT / "usr/share/themes" / ("Titan-" + theme["id"].title()) / "xfwm4")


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
    return issues


def run(argv, required=True):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=8, check=False)
    if required and result.returncode:
        raise RuntimeError(f"{argv[0]} failed: {result.stderr.strip()}")
    return result


def display_outputs():
    output = run(["xrandr", "--query"]).stdout
    screen = re.search(r"^Screen\s+(\d+):", output, re.MULTILINE)
    devices = [cols[0] for line in output.splitlines()
               if len(cols := line.split()) >= 2 and cols[1] == "connected"]
    if not screen or not devices:
        raise RuntimeError("No connected XRandR display; open TitanOS in an Xfce desktop.")
    return screen.group(1), devices


def xfget(channel, key):
    result = run(["xfconf-query", "-c", channel, "-p", key], required=False)
    return result.stdout.strip() if result.returncode == 0 else None


def xfset(channel, key, kind, value):
    command = ["xfconf-query", "-c", channel, "-p", key]
    if xfget(channel, key) is None:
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


def session_refresh():
    # Existing applications need not be closed. They may pick up theme CSS
    # only when opened again; panel is restarted to update its CSS.
    run(["xfdesktop", "--reload"], required=False)
    try:
        subprocess.Popen(["xfce4-panel", "-r"], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


def apply_theme(theme_id):
    theme = THEME_BY_ID[theme_id]
    errors = validate_assets()
    if errors:
        raise RuntimeError("; ".join(errors))
    wallpaper, frame = asset_locations(theme)
    screen, monitors = display_outputs()
    changes = [
        ("xsettings", "/Net/ThemeName", "string", theme["gtk"]),
        ("xsettings", "/Net/IconThemeName", "string", theme["icon"]),
        ("xfwm4", "/general/theme", "string", "Titan-" + theme_id.title()),
        ("xfwm4", "/general/use_compositing", "bool", "true"),
        ("xfwm4", "/general/show_frame_shadow", "bool", "true"),
        ("xfce4-panel", "/panels/dark-mode", "bool", str(not theme["light"]).lower()),
    ]
    for index, monitor in enumerate(monitors):
        for workspace in (0, 1):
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
    css_before = CSS_PATH.read_text(encoding="utf-8") if CSS_PATH.exists() else ""
    css_next = managed_css(css_before, palette_css(theme))
    original = set_properties(changes)
    try:
        for channel, key, kind, value in changes:
            xfset(channel, key, kind, value)
        atomic_write(CSS_PATH, css_next)
        STATE.mkdir(parents=True, exist_ok=True)
        atomic_write(STATE / "appearance-rollback.json", json.dumps(
            {"settings": original, "css": css_before}, indent=2))
        atomic_write(STATE / "appearance-current.json", json.dumps(
            {"theme": theme_id, "name": theme["name"]}, indent=2))
    except Exception:
        restore_properties(original)
        atomic_write(CSS_PATH, css_before)
        raise
    session_refresh()


def rollback():
    source = STATE / "appearance-rollback.json"
    if not source.is_file():
        raise RuntimeError("No earlier TitanOS theme settings are saved.")
    saved = json.loads(source.read_text(encoding="utf-8"))
    restore_properties(saved["settings"])
    atomic_write(CSS_PATH, saved["css"])
    current = STATE / "appearance-current.json"
    if current.exists():
        current.unlink()
    session_refresh()


def current_theme():
    try:
        return json.loads((STATE / "appearance-current.json").read_text())["name"]
    except (OSError, KeyError, ValueError):
        return "Custom / original settings"


def gui():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gdk, Gtk

    app = Gtk.Window(title="TitanOS Appearance")
    app.set_icon_name("preferences-desktop-theme")
    app.set_default_size(770, 670)
    app.set_position(Gtk.WindowPosition.CENTER)
    app.connect("destroy", Gtk.main_quit)
    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
    outer.set_border_width(24)
    app.add(outer)

    def label(value):
        widget = Gtk.Label(label=value, xalign=0)
        widget.set_line_wrap(True)
        return widget

    heading = label("TITANOS  /  APPEARANCE")
    heading.set_markup("<span size='x-large' weight='bold'>TitanOS Appearance</span>")
    outer.pack_start(heading, False, False, 0)
    outer.pack_start(label("Five coordinated desktops. Original 4K vector art, window borders, dock accents and fonts."), False, False, 0)
    status = label("Current: " + current_theme())
    outer.pack_start(status, False, False, 0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    outer.pack_start(scroll, True, True, 0)
    items = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
    scroll.add(items)

    def error(exc):
        dlg = Gtk.MessageDialog(transient_for=app, modal=True, message_type=Gtk.MessageType.ERROR,
                                buttons=Gtk.ButtonsType.CLOSE, text="Could not change TitanOS Appearance")
        dlg.format_secondary_text(str(exc))
        dlg.run()
        dlg.destroy()

    def activate(_button, theme_id):
        try:
            apply_theme(theme_id)
            status.set_text("Current: " + current_theme() + " — saved in your user profile")
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            error(exc)

    for t in THEMES:
        line = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        line.set_border_width(10)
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
        select.connect("clicked", activate, t["id"])
        line.pack_end(select, False, False, 0)
        items.pack_start(line, False, False, 0)
    undo = Gtk.Button(label="Restore previous appearance")
    def undo_action(_button):
        try:
            rollback()
            status.set_text("Restored earlier appearance settings")
        except (OSError, ValueError, RuntimeError) as exc:
            error(exc)
    undo.connect("clicked", undo_action)
    outer.pack_start(undo, False, False, 0)
    outer.pack_start(label("Themes persist on installed TitanOS. Live ISO sessions reset on power-off. "
                           "Existing apps may need reopening to refresh GTK styling. Native Xfce does not offer true blur."),
                     False, False, 0)
    app.show_all()
    Gtk.main()


def main():
    parser = argparse.ArgumentParser(description="TitanOS five-theme Appearance")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--apply", choices=sorted(THEME_BY_ID))
    parser.add_argument("--restore", action="store_true")
    options = parser.parse_args()
    if options.list:
        for t in THEMES:
            print(t["id"], t["name"])
    elif options.validate:
        errors = validate_assets()
        if errors:
            print("\n".join(errors), file=sys.stderr)
            raise SystemExit(1)
        print("PASS: five TitanOS wallpaper and Xfwm4 asset sets exist")
    elif options.apply:
        apply_theme(options.apply)
        print("Applied " + THEME_BY_ID[options.apply]["name"])
    elif options.restore:
        rollback()
        print("Restored previous appearance")
    else:
        gui()


if __name__ == "__main__":
    main()
