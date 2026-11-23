#!/usr/bin/env python3
"""Static guard: installed profile accepts only exact verified private ISOs."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
flow = (root / ".github/workflows/stage5-installed-profile.yml").read_text()
assert "release_tag:" in flow
assert "RELEASE_TAG: ${{ inputs.release_tag }}" in flow
assert '[[ -z "$SELECTED" ]]' in flow
assert '[[ "$RELEASE_TAG" =~ ^titanos-iso-[0-9a-f]{12}$ ]]' in flow
assert 'gh api "repos/$GITHUB_REPOSITORY/git/ref/tags/$RELEASE_TAG"' in flow
assert '[[ "$tag_sha" =~ ^[0-9a-f]{40}$ ]]' in flow
assert '[[ "${tag_sha:0:12}" == "${RELEASE_TAG#titanos-iso-}" ]]' in flow
assert 'git merge-base --is-ancestor "$tag_sha" HEAD' in flow
assert 'git diff --quiet "$tag_sha" HEAD -- config scripts/configure.sh scripts/build.sh' in flow
assert 'gh release download "$RELEASE_TAG" --repo "$GITHUB_REPOSITORY"' in flow
assert "(cd \"$RUNNER_TEMP/iso\" && sha256sum -c titanos-amd64.hybrid.iso.sha256)" in flow
assert "echo \"PASS: exact owner-published source-matched ISO verified before installed profile test\"" in flow
assert "exit 0" in flow
assert "LATEST_RELEASE" not in flow
print("PASS: installed reboot QA enforces exact tagged owner release, source ancestry and SHA verification")
