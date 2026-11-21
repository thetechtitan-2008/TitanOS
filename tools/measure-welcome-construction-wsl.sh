#!/usr/bin/env bash
# Reproducible native WSLg GTK first-window-construction microbenchmark.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
[[ -n "$DISPLAY" ]] || { echo "Requires a graphical WSLg/X11 display." >&2; exit 1; }
export PYTHONPATH="$ROOT/chroot/usr/lib/python3/dist-packages"
export GI_TYPELIB_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu/girepository-1.0"
export LD_LIBRARY_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu:$ROOT/chroot/lib/x86_64-linux-gnu"
export XDG_DATA_DIRS="$ROOT/config/includes.chroot/usr/share:$ROOT/chroot/usr/share:/usr/share"
export GDK_BACKEND=x11
exec "$ROOT/chroot/usr/bin/python3" "$ROOT/tools/measure-welcome-construction.py"
