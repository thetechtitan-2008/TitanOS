#!/usr/bin/env python3
"""Test private GitHub Actions ISO artifact selection without network access."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HEAD = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
PARENT = subprocess.check_output(["git","rev-parse","HEAD^"],cwd=ROOT,text=True).strip()

with tempfile.TemporaryDirectory(prefix="titanos-cloud-artifact-") as tmp:
    fake = Path(tmp) / "gh"
    fake.write_text("""#!/bin/sh
if [ "$1" = "run" ] && [ "$2" = "list" ]; then
  printf "%s\\t%s\\n" "$TITANOS_FAKE_SHA" "778899"
elif [ "$1" = "api" ]; then
  printf "%s\\n" "$TITANOS_FAKE_ARTIFACT"
else
  exit 1
fi
""")
    fake.chmod(0o700)
    env = dict(os.environ)
    env["PATH"] = tmp + os.pathsep + os.environ["PATH"]
    script = str(ROOT / "scripts/resolve-cloud-artifact.sh")

    def select(sha, artifact):
        env["TITANOS_FAKE_SHA"] = sha
        env["TITANOS_FAKE_ARTIFACT"] = artifact
        return subprocess.run(["bash", script], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=12)

    r = select(HEAD, "titanos-iso-" + HEAD)
    assert r.returncode == 0 and r.stdout.strip() == HEAD + " 778899", r
    r = select(PARENT, "titanos-iso-" + PARENT)
    assert r.returncode == 0 and r.stdout.strip() == PARENT + " 778899", r
    r = select("a" * 40, "titanos-iso-" + "a" * 40)
    assert r.returncode != 0, r
    r = select(HEAD, "irrelevant-artifact")
    assert r.returncode != 0, r
print("PASS: Actions ISO artifacts require a real ancestor commit and exact artifact name")
