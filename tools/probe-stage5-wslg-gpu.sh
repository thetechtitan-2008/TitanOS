#!/usr/bin/env bash
# Read-only process-scoped WSLg D3D12 graphics probe for TitanOS UI development.
# NEVER configures the host GPU/Windows, guest ISO, compositor or bootloader.
# A positive WSLg result is NOT native TitanOS GPU or 4K/60FPS acceptance.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "TitanOS Stage 5 — read-only WSLg development graphics probe"
echo "This tests only WSLg's host-visible OpenGL stack, NOT the installed OS."
[[ -n "${DISPLAY:-}" && -e /dev/dxg ]] || {
  echo "SKIP: WSLg X11 display or /dev/dxg unavailable"; exit 0;
}
BIN="$ROOT/chroot/usr/bin/glxinfo"
[[ -x "$BIN" ]] || { echo "SKIP: build-root glxinfo unavailable"; exit 0; }
LIBS="$ROOT/chroot/usr/lib/x86_64-linux-gnu:$ROOT/chroot/lib/x86_64-linux-gnu"
probe() {
  local label="$1"
  shift
  echo "-- $label --"
  # Keep all overrides scoped to this child process; no ~/.bashrc, registry,
  # global LIBGL configuration, GPU module, kernel or user Xfce state changes.
  timeout --signal=TERM --kill-after=3s 15s \
    env LD_LIBRARY_PATH="$LIBS" "$@" "$BIN" -B \
    | grep -E '^(name of display:|direct rendering:|[[:space:]]*(Vendor:|Device:|Accelerated:)|OpenGL renderer string:)' || return 1
}
DEFAULT_REPORT="$(probe "Default Mesa renderer")" || {
  echo "Default renderer probe did not complete"; exit 1;
}
printf '%s\n' "$DEFAULT_REPORT"
D3D12_REPORT="$(probe "Per-process Mesa D3D12 on Intel GPU (diagnostic ONLY)" \
  GALLIUM_DRIVER=d3d12 MESA_LOADER_DRIVER_OVERRIDE=d3d12)" || {
    echo "D3D12 renderer probe failed; no driver settings were changed"; exit 1;
  }
printf '%s\n' "$D3D12_REPORT"
if [[ "$D3D12_REPORT" == *"OpenGL renderer string: D3D12"* &&
      "$D3D12_REPORT" == *"Accelerated: yes"* ]]; then
  echo "PASS: WSLg exposes hardware-accelerated D3D12 (host developer preview ONLY)."
else
  echo "NOT ACCEPTED: GPU driver override did not report D3D12 acceleration." >&2
  exit 1
fi
echo "GPU diagnostic complete: no GPU setting was changed."
