#!/usr/bin/env python3
"""Check active-output wallpaper setup without a running desktop."""
import os
from pathlib import Path
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] /
          "config/includes.chroot/usr/local/share/titanos/apply-desktop.sh").read_text()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    commands = root / "bin"
    commands.mkdir()
    wallpaper = root / "wall.svg"
    wallpaper.touch()
    script = root / "apply.sh"
    script.write_text(source.replace(
        "WALLPAPER=/usr/share/backgrounds/titanos/cinematic-blackhole.png",
        f"WALLPAPER={wallpaper}"))
    mock = commands / "xfconf-query"
    mock.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
args = sys.argv[1:]
with (Path(os.environ['TEST_ROOT']) / 'calls').open('a') as out:
    out.write(repr(args) + '\\n')
if '-p' in args and '/backdrop/' in args[args.index('-p')+1]:
    if '-s' not in args:
        sys.exit(1)  # Modern properties do not exist on first boot.
    if os.environ.get('FAIL_WRITE') == '1':
        sys.exit(1)
""")
    mock.chmod(0o755)
    # Never let the desktop startup regression write real host GNOME settings.
    gsettings = commands / "gsettings"
    gsettings.write_text("""#!/bin/sh
if [ "$1" = "writable" ]; then echo true; exit 0; fi
if [ "$1" = "set" ]; then echo "$*" >> "$TEST_ROOT/gsettings-calls"; exit 0; fi
exit 1
""")
    gsettings.chmod(0o755)
    randr = commands / "xrandr"
    randr.write_text("""#!/usr/bin/env python3
import os
from pathlib import Path
root = Path(os.environ['TEST_ROOT'])
counter = root / 'count'
count = int(counter.read_text()) + 1 if counter.exists() else 1
counter.write_text(str(count))
print('Screen 0: minimum 320 x 200, current 1280 x 800')
if count >= 3 and os.environ.get('NO_DISPLAY') != '1':
    print('Virtual-1 connected 1280x800+0+0')
    print('HDMI-1 connected 1280x800+1280+0')
    print('DP-1 disconnected')
""")
    randr.chmod(0o755)
    for name in ("sleep", "xfdesktop"):
        path = commands / name
        path.write_text("#!/bin/sh\nexit 0\n")
        path.chmod(0o755)
    env = dict(os.environ, TEST_ROOT=tmp, HOME=tmp,
               XDG_STATE_HOME=str(root / "state"),
               PATH=str(commands) + ":" + os.environ["PATH"])
    subprocess.run(["sh", str(script)], env=env, check=True)
    marker = root / "state/titanos/desktop-v3"
    assert marker.exists()
    pref_calls = (root / "gsettings-calls").read_text()
    assert "org.gnome.desktop.interface color-scheme prefer-dark" in pref_calls
    assert int((root / "count").read_text()) == 3
    calls = (root / "calls").read_text()
    assert str(wallpaper) in calls, "New users must receive Titan Original wallpaper"
    for monitor in ("Virtual-1", "HDMI-1"):
        for workspace in (0, 1):
            assert f"monitor{monitor}/workspace{workspace}/last-image" in calls
    assert "monitorDP-1" not in calls
    # Reproduces the live 1440p guest defect: Xfce's monitor0/monitor1
    # legacy paths were still pointing to desktop-base's fallback artwork
    # even while modern monitorVirtual-1 paths were correctly populated.
    for number in (0, 1):
        for field in ("image-path", "last-image", "last-single-image",
                      "image-show", "image-style"):
            assert f"monitor{number}/{field}" in calls
    # set_setting first probes then creates each property on the mock first boot.
    assert calls.count("monitor0/last-image") >= 2
    assert calls.count("monitor1/last-image") >= 2
    subprocess.run(["sh", str(script)], env=env, check=True)
    assert (root / "calls").read_text() == calls
    assert (root / "gsettings-calls").read_text() == pref_calls, "Do not override returning-user theme choices"
    for failure in ("NO_DISPLAY", "FAIL_WRITE"):
        marker.unlink(missing_ok=True)
        result = subprocess.run(["sh", str(script)], env=dict(env, **{failure: "1"}))
        assert result.returncode != 0
        assert not marker.exists()
    # A user may customize their appearance before first-run wallpaper
    # detection ever finishes. That choice must survive the next login,
    # even when there is no display connected at startup.
    theme_state = root / "state/titanos/appearance-current.json"
    theme_state.write_text('{"theme":"pearl","name":"Titan Pearl"}')
    previous_calls = (root / "calls").read_text()
    previous_gsettings = (root / "gsettings-calls").read_text()
    subprocess.run([ "sh", str(script)], env=dict(env, NO_DISPLAY="1"), check=True)
    assert marker.exists()
    assert (root / "calls").read_text() == previous_calls
    assert (root / "gsettings-calls").read_text() == previous_gsettings
    assert '"theme":"pearl"' in theme_state.read_text()
print("PASS: delayed/multiple displays, both workspaces, preserved preferences, retryable failures and user-theme reboot guard.")
