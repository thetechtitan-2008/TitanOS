#!/usr/bin/env bash
# Source-only GTK verification under WSLg; no sudo, VM or disk writes.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ -n "${DISPLAY:-}" ]] || { echo "WSLg/X display required" >&2; exit 1; }
export PYTHONPATH="$ROOT/chroot/usr/lib/python3/dist-packages"
export GI_TYPELIB_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu/girepository-1.0"
export LD_LIBRARY_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu:$ROOT/chroot/lib/x86_64-linux-gnu"
export XDG_DATA_DIRS="$ROOT/config/includes.chroot/usr/share:$ROOT/chroot/usr/share:/usr/share"
export GDK_BACKEND=x11
"$ROOT/chroot/usr/bin/python3" tests/validate-gtk-css.py
"$ROOT/chroot/usr/bin/python3" tests/validate-gtk-icons-runtime.py
"$ROOT/chroot/usr/bin/python3" tests/validate-premium-wallpapers-runtime.py
"$ROOT/chroot/usr/bin/python3" tests/validate-premium-gtk-ui.py
"$ROOT/chroot/usr/bin/python3" tests/validate-welcome-live-themes.py
"$ROOT/chroot/usr/bin/python3" tests/validate-installed-app-catalog-runtime.py
# Separate real GTK runtime processes with 2× device-pixel scaling. This
# checks both actual app windows (not merely theme definitions). 4K physical
# output, dock and proprietary third-party apps still require live-guest QA.
GDK_SCALE=2 "$ROOT/chroot/usr/bin/python3" tests/validate-premium-gtk-ui.py
GDK_SCALE=2 "$ROOT/chroot/usr/bin/python3" tests/validate-welcome-live-themes.py
