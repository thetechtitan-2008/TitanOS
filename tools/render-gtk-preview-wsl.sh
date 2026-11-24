#!/usr/bin/env bash
# Development-only GTK source rendering under WSLg (no VM, sudo or disk images).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -n "${DISPLAY:-}" ]] || { echo "WSLg/X display required" >&2; exit 1; }
[[ -r chroot/usr/lib/python3/dist-packages/gi/__init__.py ]] || { echo "Missing bundled GTK GI dependency" >&2; exit 1; }
export PYTHONPATH="$ROOT/chroot/usr/lib/python3/dist-packages"
export GI_TYPELIB_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu/girepository-1.0"
export LD_LIBRARY_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu:$ROOT/chroot/lib/x86_64-linux-gnu"
export XDG_DATA_DIRS="$ROOT/config/includes.chroot/usr/share:$ROOT/chroot/usr/share:/usr/share"
export GDK_BACKEND=x11
exec "$ROOT/chroot/usr/bin/python3" "$ROOT/tools/render-gtk-preview.py" "$@"
