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
print("PASS: installed profile ISO resolver is exact-run pinned, release fallback, checksum verified")
