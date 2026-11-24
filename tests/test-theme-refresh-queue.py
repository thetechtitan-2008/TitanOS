#!/usr/bin/env python3
"""Isolated latest-wins desktop refresh worker regressions; never touch host Xfce."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "config/includes.chroot/usr/local/share/titanos/refresh-desktop.py"
spec = importlib.util.spec_from_file_location("theme_refresh_worker", PATH)
worker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)

with tempfile.TemporaryDirectory() as tmp:
    state = Path(tmp) / "state"
    state.mkdir()
    request = state / worker.REQUEST
    done = state / worker.DONE
    request.write_text(json.dumps({"generation": "imperial"}))
    calls = []

    def successful_run(command, **kwargs):
        calls.append(tuple(command))
        assert kwargs.get("timeout") == 60
        if len(calls) == 1:
            request.write_text(json.dumps({"generation": "original"}))
        return subprocess.CompletedProcess(command, 0)

    assert worker.refresh_queue(state, successful_run) == 0
    assert calls == list(worker.COMMANDS) * 2, calls
    assert worker.read_generation(done) == "original"
    assert worker.refresh_queue(state, successful_run) == 0
    assert len(calls) == 4, "Duplicate queued worker repainted settled theme"

    # A failed external desktop daemon must never receive a false DONE mark.
    request.write_text(json.dumps({"generation": "pearl"}))
    def failed_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, 60)

    assert worker.refresh_queue(state, failed_run) == 1
    assert worker.read_generation(done) == "original"
    assert worker.read_generation(request) == "pearl"
    request.write_text("broken json")
    assert worker.refresh_queue(state, successful_run) == 0
    assert worker.read_generation(done) == "original"

print("PASS: serialized desktop repaints coalesce obsolete theme generations and do not mark failed refreshes complete")
