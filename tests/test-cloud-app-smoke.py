#!/usr/bin/env python3
"""Protect the real five-app, diskless QEMU cloud smoke-test wiring."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
commands = (ROOT / "scripts/vm-guest-ui-smoke.pl").read_text()
workflow = (ROOT / ".github/workflows/iso-smoke.yml").read_text()
packages = (ROOT / "config/package-lists/titan-desktop.list.chroot").read_text()
apps = {
    "calculator": ("galculator", "galculator"),
    "image_viewer": ("ristretto", "ristretto"),
    "media_player": ("parole", "parole"),
    "calendar": ("gsimplecal", "gsimplecal"),
}
for action, (command, package) in apps.items():
    assert re.search(
        rf'^\s*{action}\s*=>\s*"DISPLAY=:0 {command}"\s*,',
        commands, re.MULTILINE), (action, "not a fixed GUI command")
    assert re.search(rf"^{package}(?:\s|$)", packages, re.MULTILINE), package
assert "for app in calculator image_viewer media_player calendar software_center; do" in workflow
assert 'software_center => "DISPLAY=:0 python3 /usr/local/share/titanos/software_center.py",' in commands
assert 'graphics_qualifier => "DISPLAY=:0 python3 /usr/local/share/titanos/qualify-stage5-graphics.py --benchmark 8",' in commands
for action in ('enable', 'disable'):
    assert f'picom_{action} => "$theme_bus python3 /usr/local/share/titanos/picom-session.py {action}"' in commands
assert "zram_swap => 'cat /proc/swaps'" in (ROOT / 'scripts/vm-guest-readonly.pl').read_text()
assert (ROOT / "config/includes.chroot/usr/local/share/titanos/software_center.py").is_file()
assert (ROOT / "config/includes.chroot/usr/local/share/titanos/qualify-stage5-graphics.py").is_file()
assert ".vm-state/cloud-app-*.png" in workflow
assert 'name: Upload cloud-boot screenshot and VM diagnostics' in workflow
assert 'continue-on-error: true' in workflow.split(
    'name: Upload cloud-boot screenshot and VM diagnostics', 1)[1]
# Upload quota is optional, but the actual guest framebuffer/GTK checks remain fatal.
assert 'set -euo pipefail' in workflow
assert 'if [[ "$theme_painted" != 1 ]]' in workflow
assert "test_apps:" in workflow and "APPS_SMOKE:" in workflow
assert "TITANOS_VM_INSTALL_TEST=0" in workflow
assert "TITANOS_VM_HEADLESS=1" in workflow
assert '1920x1080) ram=2048' in workflow
assert '3840x2160) ram=3072' in workflow
assert 'Application smoke requires 1920x1080' not in workflow
assert "key('ctrl', 'c')" in commands
# These are six fixed guest-only Xfce user-appearance actions, not arbitrary
# shell input, host driver changes or a substitute for screenshot review.
assert "XDG_RUNTIME_DIR=/run/user/1000" in commands
assert "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus" in commands
for theme in ("original", "obsidian", "aurora", "pearl", "imperial", "cosmos"):
    assert re.search(
        rf'^\s*theme_{theme}\s*=>\s*"\$theme_bus python3 '
        rf'/usr/local/share/titanos/appearance.py --apply {theme}"\s*,',
        commands, re.MULTILINE), theme
assert 'for theme in original obsidian aurora pearl imperial cosmos original; do' in workflow
assert 'if [[ "$THEMES_SMOKE" == 1 && "$GUEST_MODE" != 1920x1080 ]]' in workflow
assert '.vm-state/cloud-theme-*.png' in workflow
assert 'cloud-boot-1920x1080-late.png' in workflow, (
    '1080p TCG requires a late GTK-body visual capture before acceptance')
assert 'tests/verify-live-welcome-frame.py' in workflow
assert '--theme "$theme"' in workflow
assert 'if [[ "$theme_painted" != 1 ]]' in workflow
assert 'gir1.2-gdkpixbuf-2.0' in workflow
assert 'perl scripts/vm-guest-readonly.pl theme_current' in workflow
assert "THEMES_SMOKE:" in workflow and "test_themes:" in workflow
print("PASS: 5 installed-app GUIs and all 6 safe theme actions are available for diskless cloud smoke")
