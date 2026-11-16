#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "ERROR: live-build requires elevated Linux permissions." >&2
  echo "Please run manually from Debian: sudo bash scripts/build.sh" >&2
  exit 1
fi
if [[ ! -f config/common ]]; then
  echo "ERROR: first run: bash scripts/configure.sh (as your normal Debian user)" >&2
  exit 1
fi

mkdir -p .buildlogs
LOG=".buildlogs/build-$(date -u +%Y%m%dT%H%M%SZ).log"
echo "Starting TitanOS image build. This can download several GB."
echo "Build log: $LOG"
set +e
lb build 2>&1 | tee "$LOG"
code=${PIPESTATUS[0]}
set -e
if [[ "$code" -ne 0 ]]; then
  echo "BUILD FAILED: check $LOG. No success is claimed." >&2
  exit "$code"
fi

ISO="$(find . -maxdepth 1 -type f -name '*.iso' -print | head -n 1)"
if [[ -z "$ISO" ]]; then
  echo "Build finished, but no ISO was found. Inspect $LOG." >&2
  exit 2
fi
sha256sum "$ISO" | tee "${ISO}.sha256"
ls -lh "$ISO"
echo "ISO produced at: $ROOT/${ISO#./}"
echo "NEXT: test it in QEMU before writing any USB."
