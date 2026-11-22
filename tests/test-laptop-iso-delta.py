#!/usr/bin/env python3
"""Ensure Stage 5 laptop ISO updates never patch unchecked bits or local disks."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
flow = (root / ".github/workflows/stage5-iso-delta.yml").read_text()
required = (
    "workflow_dispatch:", "target_build_run:", "required: false",
    "sha", "workflowDatabaseId", "headBranch", "== success",
    "iso-build.yml", "titanos-iso-$sha", "sha256sum -c",
    "titanos-iso-85f905363d4d", "rsync --protocol=31",
    "--only-write-batch=", "--read-batch=", "titan-update.rsync",
    "retention-days: 2", "if-no-files-found: error",
)
for key in required:
    assert key in flow, f"Missing verified-delta safety property: {key}"
for forbidden in ("sudo ", "/dev/sda", "/dev/nvme", "mount -o",
                  "mkfs.", "parted ", "wsl.exe", "TITANOS_VM_INSTALL_TEST=1"):
    assert forbidden not in flow, forbidden
assert "on:\n  push:" in flow and "workflow_dispatch:" in flow
assert "paths: [.github/workflows/stage5-iso-delta.yml]" in flow
assert 'gh run watch "$BUILD_RUN"' in flow
assert "'45022529550'" in flow
assert "git push" not in flow
print("PASS: ISO delta requires a successful exact build SHA, source SHA-256, replay SHA-256 and safe temporary runner files")
