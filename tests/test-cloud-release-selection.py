#!/usr/bin/env python3
"""No-network checks for selecting a trusted cloud ISO from Git ancestry."""
from __future__ import annotations
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/resolve-cloud-iso.sh"
HEAD = subprocess.check_output(["git", "rev-parse", "--short=12", "HEAD"],
                               cwd=ROOT, text=True).strip()
PARENT = subprocess.check_output(["git", "rev-parse", "--short=12", "HEAD^"],
                                 cwd=ROOT, text=True).strip()

with tempfile.TemporaryDirectory(prefix="titanos-fake-gh-") as tmp:
    bin_path = Path(tmp)
    gh = bin_path / "gh"
    gh.write_text("#!/bin/sh\nprintf '%s\\n' \"$TITANOS_FAKE_RELEASES\"\n")
    gh.chmod(0o700)
    env = dict(os.environ)
    env["PATH"] = str(bin_path) + os.pathsep + env["PATH"]

    def choose(tags):
        env["TITANOS_FAKE_RELEASES"] = tags
        return subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env,
                              text=True, capture_output=True, timeout=10)

    # Newest release is preferred; SHA must be reachable from HEAD.
    result = choose("titanos-iso-000000000000\n"
                    f"titanos-iso-{HEAD}\n"
                    f"titanos-iso-{PARENT}")
    assert result.returncode == 0 and result.stdout.strip() == HEAD, result
    result = choose(f"unrelated-release\ntitanos-iso-{PARENT}")
    assert result.returncode == 0 and result.stdout.strip() == PARENT, result
    result = choose("titanos-iso-deadbeefdead\ninvalid\n")
    assert result.returncode != 0 and "No successful" in result.stderr, result
    result = choose("")
    assert result.returncode != 0, result

print("PASS: unattended ISO selector chooses only genuine ancestral release commits")
