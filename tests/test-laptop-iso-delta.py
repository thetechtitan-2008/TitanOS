#!/usr/bin/env python3
"""Reject unsafe or incompletely delivered Stage 5 laptop ISO updates."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
flow = (root / ".github/workflows/stage5-iso-delta.yml").read_text()
required = (
    "workflow_dispatch:", "target_build_run:", "required: true",
    "contents: write", "actions: read",
    "workflowDatabaseId", "headBranch", "== success",
    "iso-build.yml", "titanos-iso-$sha",
    "gh run watch", "sha256sum -c",
    "titanos-iso-85f905363d4d", "gh release download",
    "rsync --protocol=31", "--only-write-batch=", "--read-batch=",
    "titan-update.rsync", "gh release upload",
    "steps.release_patch.outcome", "steps.artifact_patch.outcome",
    "Require verified delta delivery", "retention-days: 2",
)
for required_text in required:
    assert required_text in flow, f"Missing verified-delta property: {required_text}"
for forbidden in ("sudo ", "/dev/sda", "/dev/nvme", "mount -o",
                  "mkfs.", "parted ", "wsl.exe", "TITANOS_VM_INSTALL_TEST=1"):
    assert forbidden not in flow, forbidden
assert "on:\n  workflow_dispatch:" in flow
assert 'BUILD_RUN: ${{ inputs.target_build_run }}' in flow
assert "if: always()" in flow
assert '"$RELEASE_RESULT" == success || "$ARTIFACT_RESULT" == success' in flow
assert "git push" not in flow
print("PASS: manual exact-build delta, private-release artifact quota fallback, byte-replay SHA and delivery guard")
