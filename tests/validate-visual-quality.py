#!/usr/bin/env python3
"""Source-only design-system smoke checks; not a substitute for native-resolution UI tests."""
import ast
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CHROOT = ROOT / "config/includes.chroot"
WELCOME = CHROOT / "usr/local/share/titanos/welcome.py"
source = WELCOME.read_text(encoding="utf-8")
tree = ast.parse(source, filename=str(WELCOME))

# Test session mode logic without importing GTK or connecting to the user's VM.
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "is_live_session")
module = ast.Module(body=[fn], type_ignores=[])
ast.fix_missing_locations(module)
class FakePath:
    live_medium = False
    cmdline = ""
    def __init__(self, name):
        self.name = name
    def exists(self):
        return self.name == "/run/live/medium" and self.live_medium
    def read_text(self):
        assert self.name == "/proc/cmdline"
        return self.cmdline
namespace = {"Path": FakePath}
exec(compile(module, str(WELCOME), "exec"), namespace)
is_live_session = namespace["is_live_session"]
assert not is_live_session(), "Installed system must not claim to be live"
FakePath.cmdline = "BOOT_IMAGE=/boot/vmlinuz root=UUID=... boot=live quiet"
assert is_live_session(), "Live boot flag must be detected"
FakePath.cmdline = "BOOT_IMAGE=/boot/vmlinuz root=UUID=... quiet"
FakePath.live_medium = True
assert is_live_session(), "Live media mount must be detected"
FakePath.live_medium = False

assert "Welcome to your installed TitanOS desktop." in source
assert "You are trying the live edition." in source
assert 'if is_live_session():\n            actions.insert(0, ("Installer Lab"' in source, "Installed Welcome must not promote installer"
assert "letter-spacing:" not in source, "GTK3 does not accept browser-style letter spacing"
assert 'image.set_pixel_size(54)' in source, "Welcome card icons must be readable"
assert '.titan .icon-well {' in source, "Welcome must style its icon surfaces consistently"
assert 'font-size: 16px; font-weight: 700;' in source, "Card titles must stay legible"
assert 'color: #b5c3d9; font-size: 14px;' in source, "Body copy must stay legible"
assert 'Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC' in source, "Small windows must scroll"

# Both modern XRandR-output keys and legacy index keys are mandatory.
# Xfce's 1440p live session used the legacy desktop-base fallback despite
# the modern Virtual-1 setting being correct; seed both on new profiles.
wallpaper = "/usr/share/backgrounds/titanos/cinematic-blackhole.png"
desktop_defaults = ET.parse(
    CHROOT / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml"
).getroot()
assert desktop_defaults.attrib.get("name") == "xfce4-desktop"
for number in (0, 1):
    legacy = desktop_defaults.find(
        f"./property[@name='backdrop']/property[@name='screen0']/property[@name='monitor{number}']")
    assert legacy is not None, f"Missing legacy monitor{number} fallback"
    for key in ("image-path", "last-image", "last-single-image"):
        assert legacy.find(f"./property[@name='{key}']").get("value") == wallpaper
    assert legacy.find("./property[@name='image-style']").get("value") == "5"
    assert legacy.find("./property[@name='image-show']").get("value") == "true"
for workspace in (0, 1):
    base = desktop_defaults.find(
        "./property[@name='backdrop']/property[@name='screen0']/"
        "property[@name='monitorVirtual-1']/"
        f"property[@name='workspace{workspace}']")
    assert base is not None and base.find("./property[@name='last-image']").get("value") == wallpaper

skel = CHROOT / "etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
xml = ET.parse(skel).getroot()
panels = xml.find("./property[@name='panels']")
assert panels is not None
top = panels.find("./property[@name='panel-1']")
dock = panels.find("./property[@name='panel-2']")
def setting(panel, name):
    return int(panel.find(f"./property[@name='{name}']").attrib["value"])
assert setting(top, "size") >= 40 and setting(top, "icon-size") >= 20
assert setting(dock, "icon-size") >= 40 and setting(dock, "size") >= 60
software_plugin = xml.find("./property[@name='plugins']/property[@name='plugin-26']")
assert software_plugin is not None, "Real software centre must have a dock launcher"
assert software_plugin.find(".//value").get("value") == "titanos-software.desktop"

theme = CHROOT / "usr/share/icons/Titan-Cosmos"
store_icon = theme / "scalable/apps/titanos-software.svg"
root = ET.parse(store_icon).getroot()
assert root.attrib.get("viewBox") == "0 0 256 256", "Original software symbol must be scalable"
software_entry = (CHROOT / "usr/share/applications/titanos-software.desktop").read_text()
assert "Exec=python3 /usr/local/share/titanos/software_center.py" in software_entry and "TryExec=python3" in software_entry
assert '"titanos-software", ["python3", "/usr/local/share/titanos/software_center.py"]' in source, "Welcome Software card must launch the responsive package browser"
packages = (ROOT / "config/package-lists/titan-desktop.list.chroot").read_text().splitlines()
for required in ("gnome-software", "gnome-software-plugin-deb", "appstream", "packagekit", "mesa-utils"):
    assert required in packages, f"Missing genuine software backend: {required}"
# The actual Xfce dock launchers ask for org.xfce.* icon IDs, not the
# generic icons that our first design pass supplied. Aliases must be exact.
aliases = {
    "org.xfce.filemanager": "system-file-manager",
    "org.xfce.thunar": "system-file-manager",
    "org.xfce.webbrowser": "web-browser",
    "org.xfce.terminalemulator": "utilities-terminal",
    "org.xfce.terminal": "utilities-terminal",
    "org.xfce.settings.manager": "preferences-system",
}
for alias, original in aliases.items():
    new_path = theme / "scalable/apps" / f"{alias}.svg"
    old_path = theme / "scalable/apps" / f"{original}.svg"
    assert new_path.read_bytes() == old_path.read_bytes(), f"Missing/stale Xfce icon alias: {alias}"
for name in ("org.xfce.mousepad", "org.xfce.appfinder"):
    icon_path = theme / "scalable/apps" / f"{name}.svg"
    icon_root = ET.parse(icon_path).getroot()
    assert icon_root.attrib.get("viewBox") == "0 0 128 128", name
assert "Noto Sans 11" in (CHROOT / "usr/local/share/titanos/apply-desktop.sh").read_text()
assert "Noto Sans 11" in (CHROOT / "etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml").read_text()
xfsettings = ET.parse(CHROOT / "etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml").getroot()
xft = xfsettings.find("./property[@name='Xft']")
assert xft is not None
for name, value in {"Antialias": "1", "Hinting": "1", "HintStyle": "hintslight", "RGBA": "none"}.items():
    assert xft.find(f"./property[@name='{name}']").get("value") == value, name

# Compact status glyphs remain recognizable at small panel sizes without the
# heavy background badge used by the full-size app icon family.
status_dir = theme / "scalable/status"
for icon_name in ("network-wireless-symbolic", "audio-volume-high-symbolic",
                  "audio-volume-muted-symbolic", "battery-good-symbolic"):
    symbol = ET.parse(status_dir / f"{icon_name}.svg").getroot()
    assert symbol.attrib.get("viewBox") == "0 0 32 32"
    assert len(list(symbol.iter())) <= 9, f"Over-detailed 16px icon: {icon_name}"
# Icon artwork must retain distinct readable silhouettes at 16 and 24px.
compact_groups = {
    "titanos": (),
    "system-file-manager": ("org.xfce.filemanager", "org.xfce.thunar"),
    "web-browser": ("org.xfce.webbrowser",),
    "utilities-terminal": ("org.xfce.terminal", "org.xfce.terminalemulator"),
    "preferences-system": ("org.xfce.settings.manager",),
    "org.xfce.mousepad": (),
    "org.xfce.appfinder": (),
    "titanos-software": (),
}
for px in (16, 24):
    directory = theme / f"{px}x{px}/apps"
    for icon, group in compact_groups.items():
        original = directory / f"{icon}.svg"
        assert ET.parse(original).getroot().attrib.get("viewBox") == "0 0 32 32"
        for alias in group:
            assert (directory / f"{alias}.svg").read_bytes() == original.read_bytes()
print("PASS: live/installed Welcome, typography, panel sizing, status and compact icons.")
