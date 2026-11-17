#!/usr/bin/env python3
"""Exercise delayed backdrop initialization without a running Xfce session."""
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
        "WALLPAPER=/usr/share/backgrounds/titanos/nebula.svg",
        f"WALLPAPER={wallpaper}"))
    mock = commands / "xfconf-query"
    mock.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
root = Path(os.environ['TEST_ROOT'])
args = sys.argv[1:]
with (root / 'calls').open('a') as out:
    out.write(repr(args) + '\\n')
if args == ['-c', 'xfce4-desktop', '-l']:
    countfile = root / 'count'
    count = int(countfile.read_text()) + 1 if countfile.exists() else 1
    countfile.write_text(str(count))
    if count >= 3 and os.environ.get('NO_BACKDROP') != '1':
        print('/backdrop/screen0/monitorVirtual-1/workspace0/last-image')
sys.exit(0)
""")
    mock.chmod(0o755)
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
    assert int((root / "count").read_text()) == 3
    calls = (root / "calls").read_text()
    assert "Virtual-1/workspace0/last-image" in calls
    subprocess.run(["sh", str(script)], env=env, check=True)
    assert (root / "calls").read_text() == calls, "Existing preferences overwritten"
    marker.unlink()
    result = subprocess.run(["sh", str(script)], env=dict(env, NO_BACKDROP="1"))
    assert result.returncode != 0
    assert not marker.exists(), "Failed setup must be retryable"
print("PASS: waits for real backdrop; preserves existing setup; failed setup retries.")
