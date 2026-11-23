#!/usr/bin/env python3
"""Guard source-matched installed profile test against artifact quota regressions."""
from pathlib import Path

root=Path(__file__).resolve().parents[1]
wf=(root/".github/workflows/stage5-installed-profile.yml").read_text()
assert 'gh run view "$run" --json headSha,status' in wf
assert 'gh run view "$run" --json conclusion' in wf
assert 'git diff --quiet "$sha" HEAD -- config scripts/configure.sh scripts/build.sh' in wf
assert 'tag="titanos-iso-${sha:0:12}"' in wf
assert 'gh release view "$tag"' in wf
assert 'gh release download "$tag"' in wf
assert "titanos-amd64.hybrid.iso.sha256" in wf
assert 'gh run download "$run" -n "titanos-iso-$sha"' in wf
assert "sha256sum -c titanos-amd64.hybrid.iso.sha256" in wf
assert "gh release list" not in wf
assert "continue-on-error: true" in wf and "actions/upload-artifact@v4" in wf
script=(root/"scripts/qa-persistence-boot.py").read_text()
for marker in ("QA_BOOT_FAILURE boot=", "QA_BOOT_DIAGNOSTIC", "kernel-{n}.log", "session-{n}.log", "QA_BOOT_SCREENSHOT"):
    assert marker in script, marker
assert 'wait_for(lambda: seen(expected), 660' in script
assert 'progress_file=log, idle_limit=240' in script
assert 'capture_failure_frame(sock,' in script
assert 'boot(1, "QA_SEEDED")' in script and 'boot(2, "QA_PERSISTED")' in script
print("PASS: installed profile ISO resolver is exact-run pinned, release fallback, checksum verified; boot failure logs survive artifact quota")
