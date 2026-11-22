#!/usr/bin/env python3
"""Validate TitanOS App Hub against real packaged launcher commands.

No package installs, display launch, network use or host mutations.
"""
from __future__ import annotations
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "config/includes.chroot/usr/local/share/titanos/welcome.py"
CHROOT = ROOT / "config/includes.chroot"
tree = ast.parse(SRC.read_text(encoding="utf-8"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Welcome")
app_page = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "apps_page")
calls = [n for n in ast.walk(app_page)
         if isinstance(n, ast.Call)
         and isinstance(n.func, ast.Attribute)
         and n.func.attr == "cards"]
assert len(calls) == 1, "App Hub must contain exactly one primary card collection"
cards = ast.literal_eval(calls[0].args[0])
assert len(cards) >= 14
expected = {
    "python3", "thunar", "firefox-esr", "mousepad", "xfce4-terminal",
    "xfce4-appfinder", "xfce4-taskmanager", "xfce4-screenshooter",
    "file-roller", "xfce4-settings-manager",
    "parole", "ristretto", "galculator", "gsimplecal",
}
actual = {args[0] for title, desc, icon, args in cards}
assert actual == expected, f"Unexpected/missing App Hub executables: {actual ^ expected}"
assert all(title and desc and icon and len(args) >= 1 for title, desc, icon, args in cards)
assert any(args == ["python3", "/usr/local/share/titanos/software_center.py"] for title, desc, icon, args in cards)
# Every Featured App symbol must be present as real source art in the original
# and all four recolored variants, not an absent system icon fallback.
for title, desc, icon, args in cards:
    for theme_name in ("Titan-Cosmos", "Titan-Obsidian", "Titan-Aurora",
                       "Titan-Pearl", "Titan-Imperial"):
        path = CHROOT / "usr/share/icons" / theme_name / "scalable/apps" / (icon + ".svg")
        assert path.is_file(), (title, theme_name, icon)
assert "if shutil.which(argv[0]):" in SRC.read_text(), "Do not advertise missing apps"
assert "Gio.AppInfo.get_all()" in SRC.read_text(), "All installed applications must be dynamically discoverable"
assert "info.should_show()" in SRC.read_text(), "Respect NoDisplay/hidden app entries"
assert "app.launch([], None)" in SRC.read_text(), "Native installed app cards must really launch"
assert "ALL INSTALLED APPLICATIONS" in SRC.read_text(), "App Hub must expose native application catalog"

launch = (CHROOT / "usr/share/applications/titanos-software.desktop").read_text()
assert "Exec=python3 /usr/local/share/titanos/software_center.py" in launch
assert "TryExec=python3" in launch
pkg = (ROOT / "config/package-lists/titan-desktop.list.chroot").read_text().splitlines()
for required in (
    "gnome-software", "gnome-software-plugin-deb", "packagekit", "appstream",
    "firefox-esr", "mousepad", "thunar", "file-roller", "xfce4-terminal",
    "xfce4-taskmanager", "xfce4-screenshooter",
    "parole", "ristretto", "galculator", "gsimplecal",
):
    assert required in pkg, required
# The installed build root may be absent from GitHub Actions checkout.
build_root = ROOT / "chroot/usr/bin"
if build_root.exists():
    # Existing local build predates the four new utility package additions.
    # The fresh isolated cloud ISO build must verify them in its own manifest.
    old_core = expected - {"parole", "ristretto", "galculator", "gsimplecal"}
    for command in sorted(old_core):
        assert (build_root / command).exists(), f"Not present in built root: {command}"
    print("PASS: all 10 established App Hub executables present in prior build root")
else:
    print("SOURCE-ONLY: no built chroot available in this environment")

manifest = ROOT / "titanos-amd64.packages"
if manifest.is_file():
    names = {line.split()[0] for line in manifest.read_text().splitlines() if line.strip()}
    for mandatory in ("gnome-software", "packagekit", "appstream", "xfce4", "firefox-esr"):
        assert mandatory in names, f"Missing in old/fresh ISO manifest: {mandatory}"
    print("PASS: core App Hub packages appear in ISO package manifest")

shell = (CHROOT / "usr/local/share/titanos/apply-desktop.sh").read_text()
assert "'/commands/custom/<Super>a' string 'python3 /usr/local/share/titanos/software_center.py'" in shell
assert "'/commands/custom/<Super><Shift>s' string xfce4-screenshooter" in shell
print("PASS: App Hub cards, actual launch commands, accessibility safeguards and shortcuts")
