#!/usr/bin/env python3
"""Actual two-process Linux flock regression with fake Xfce tools, no host changes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / "config/includes.chroot/usr/local/share/titanos/refresh-desktop.py"
with tempfile.TemporaryDirectory() as dirname:
    temp = Path(dirname)
    user_state = temp / "state" / "titanos"
    user_state.mkdir(parents=True)
    tools = temp / "bin"
    tools.mkdir()
    log = temp / "commands.log"
    fake = """#!/bin/sh
printf 'begin %s\\n' "${0##*/}" >> "$TITANOS_REFRESH_LOG"
sleep 0.6
printf 'end %s\\n' "${0##*/}" >> "$TITANOS_REFRESH_LOG"
"""
    for executable in ("xfdesktop", "xfce4-panel"):
        path = tools / executable
        path.write_text(fake)
        path.chmod(0o755)
    env = dict(os.environ, XDG_STATE_HOME=str(temp / "state"),
               TITANOS_REFRESH_LOG=str(log))
    env["PATH"] = str(tools) + os.pathsep + env.get("PATH", "")
    request = user_state / "appearance-refresh-request.json"
    request.write_text(json.dumps({"generation": "imperial"}))
    first = subprocess.Popen([sys.executable, str(WORKER)], env=env)
    time.sleep(0.25)
    request.write_text(json.dumps({"generation": "original"}))
    second = subprocess.Popen([sys.executable, str(WORKER)], env=env)
    assert first.wait(timeout=15) == 0
    assert second.wait(timeout=15) == 0
    done = json.loads((user_state / "appearance-refresh-done.json").read_text())
    assert done["generation"] == "original", done
    output = log.read_text().splitlines()
    cycle = ["begin xfdesktop", "end xfdesktop",
             "begin xfce4-panel", "end xfce4-panel"]
    # Under a loaded host, the first process may start only after the
    # second request was queued. Correct latest-wins behavior then performs
    # ONE refresh rather than needlessly repainting an obsolete theme.
    # Both one and two serialized full cycles are valid; interleaving,
    # partial refreshes or an extra stale cycle are not.
    assert output in (cycle, cycle * 2), (output, cycle)
print("PASS: two real Linux refresh workers serialize and coalesce latest theme without host Xfce")
