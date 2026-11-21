#!/usr/bin/env python3
"""Coalesced and serialized per-user Xfce theme refresh.

Never edits theme selections, Xfconf, graphics drivers, or boot configuration.
Slow software-rendered guests may take time to repaint; only the newest
requested theme should be the last refresh to finish.
"""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path
import subprocess
import tempfile

STATE = Path(os.environ.get(
    "XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "titanos"
REQUEST = "appearance-refresh-request.json"
DONE = "appearance-refresh-done.json"
COMMANDS = (("xfdesktop", "--reload"), ("xfce4-panel", "-r"))


def read_generation(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("generation")
        return value if isinstance(value, str) and 0 < len(value) <= 80 else None
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def atomic_done(path, generation):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent,
        prefix=".refresh-", suffix=".tmp", delete=False
    ) as handle:
        temp = Path(handle.name)
        json.dump({"generation": generation}, handle)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def refresh_queue(state=STATE, runner=None):
    """One flock serializes refresh workers; late requests always win."""
    runner = runner or subprocess.run
    state.mkdir(parents=True, exist_ok=True)
    request = state / REQUEST
    done = state / DONE
    # Lock is per-user and retained; no global session or system changes.
    with (state / "appearance-refresh.lock").open("a+") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        for _ in range(8):
            generation = read_generation(request)
            if generation is None:
                return 0
            if generation == read_generation(done):
                return 0
            succeeded = True
            for command in COMMANDS:
                try:
                    result = runner(
                        list(command), stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL, timeout=60, check=False)
                    if result.returncode:
                        succeeded = False
                except (OSError, subprocess.TimeoutExpired):
                    succeeded = False
            # Mark only a successfully completed generation, not a timed-out
            # command or a mere request that hasn't repainted yet.
            if succeeded:
                atomic_done(done, generation)
            if read_generation(request) == generation:
                return 0 if succeeded else 1
        return 1


if __name__ == "__main__":
    raise SystemExit(refresh_queue())
