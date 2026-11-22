#!/usr/bin/env python3
"""Guard reliable ISO delivery when GitHub Actions artifact storage is full.

No external writes or release creation are performed by this test.
"""
from pathlib import Path

root=Path(__file__).resolve().parents[1]
flow=(root/".github/workflows/iso-build.yml").read_text()
assert "sha256sum -c titanos-amd64.hybrid.iso.sha256" in flow
assert 'test "$bytes" -lt 2147483648' in flow
assert "id: artifact" in flow
assert "continue-on-error: true\n        uses: actions/upload-artifact@v4" in flow
assert "id: publish" in flow
assert "gh release create" in flow
assert "--prerelease" in flow
assert "if: steps.publish.outcome == 'failure' && steps.artifact.outcome == 'success'" in flow
assert "name: Require at least one verified private ISO delivery" in flow
assert "if: always()" in flow
assert "steps.publish.outcome" in flow and "steps.artifact.outcome" in flow
assert 'if [[ "$RELEASE_OUTCOME" == success || "$ARTIFACT_OUTCOME" == success ]]' in flow
assert "exit 1" in flow
print("PASS: full ISO verification and quota-safe release/artifact delivery; fail if both channels fail")
