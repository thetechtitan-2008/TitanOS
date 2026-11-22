#!/usr/bin/env bash
# Read-only QMP framebuffer progress check for a running disposable TitanOS VM.
# Identical images trigger a warning, NOT an automatic shutdown or workaround.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
SECONDS_BETWEEN="${1:-65}"
[[ "$SECONDS_BETWEEN" =~ ^[0-9]+$ ]] && (( SECONDS_BETWEEN >= 60 && SECONDS_BETWEEN <= 600 )) || {
  echo "Usage: bash scripts/check-preview-liveness.sh [seconds: 60..600]" >&2
  exit 2
}
[[ ! -L .vm-state && ! -L .vm-state/screen.png ]] || {
  echo "Unsafe preview state symlink; refusing QMP capture" >&2
  exit 2
}
perl scripts/vm-monitor.pl status >/dev/null || {
  echo "No connected TitanOS QMP session" >&2
  exit 2
}
DIR="$(mktemp -d "$ROOT/.vm-state/preview-liveness.XXXXXXXX")"
echo "Capturing two guest screenshots $SECONDS_BETWEEN seconds apart."
echo "Evidence location: $DIR"
perl scripts/vm-monitor.pl screenshot >/dev/null
cp -- .vm-state/screen.png "$DIR/before.png"
sleep "$SECONDS_BETWEEN"
perl scripts/vm-monitor.pl screenshot >/dev/null
cp -- .vm-state/screen.png "$DIR/after.png"
echo "Guest CPU threads (host accounting; not a GPU benchmark):"
ps -C qemu-system-x86_64 -o pid,etime,%cpu,%mem,stat --no-headers || true
PYTHON="$ROOT/chroot/usr/bin/python3"
if command -v python3 >/dev/null 2>&1; then PYTHON="$(command -v python3)"; fi
exec "$PYTHON" tests/verify-preview-liveness.py "$DIR/before.png" "$DIR/after.png" --size 1920x1080 --min-elapsed "$SECONDS_BETWEEN"
