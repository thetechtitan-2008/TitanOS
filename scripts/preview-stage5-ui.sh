#!/usr/bin/env bash
# Fast, isolated source-level TitanOS GTK preview under WSLg.
# Not a booted OS, installed guest, benchmark, or substitute for a fresh ISO.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "${1:-}" == "--help" ]]; then
  echo "Usage: bash scripts/preview-stage5-ui.sh [original|obsidian|aurora|pearl|imperial|cosmos]"
  echo "Opens the current TitanOS Welcome GTK design without starting a virtual machine."
  exit 0
fi
[[ $# -le 1 ]] || { echo "Expected at most one theme ID" >&2; exit 2; }
SELECTED="${1:-}"
case "$SELECTED" in
  ""|original|obsidian|aurora|pearl|imperial|cosmos) ;;
  *) echo "Unknown TitanOS theme; no setting was changed" >&2; exit 2 ;;
esac
[[ -n "${DISPLAY:-}" ]] || {
  echo "TitanOS UI preview requires a WSLg graphical DISPLAY." >&2
  exit 1
}
[[ -x "$ROOT/chroot/usr/bin/python3" ]] || {
  echo "TitanOS GTK runtime unavailable; the ISO was not changed." >&2
  exit 1
}
# Never redirect state to an unrelated user directory through a symlink.
[[ ! -L "$ROOT/.vm-state" && ! -L "$ROOT/.vm-state/stage5-ui-preview" ]] || {
  echo "Refusing symlinked preview state directory" >&2
  exit 1
}
PRIVATE="$ROOT/.vm-state/stage5-ui-preview"
mkdir -p "$PRIVATE/config" "$PRIVATE/cache" "$PRIVATE/state/titanos" "$PRIVATE/data"
if [[ -n "$SELECTED" ]]; then
  TEMP="$(mktemp "$PRIVATE/state/titanos/.theme-preview.XXXXXXXX")"
  printf '{"theme":"%s"}\n' "$SELECTED" > "$TEMP"
  mv -f "$TEMP" "$PRIVATE/state/titanos/appearance-current.json"
fi
export XDG_CONFIG_HOME="$PRIVATE/config"
export XDG_CACHE_HOME="$PRIVATE/cache"
export XDG_STATE_HOME="$PRIVATE/state"
export XDG_DATA_HOME="$PRIVATE/data"
export PYTHONPATH="$ROOT/chroot/usr/lib/python3/dist-packages"
export GI_TYPELIB_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu/girepository-1.0"
export LD_LIBRARY_PATH="$ROOT/chroot/usr/lib/x86_64-linux-gnu:$ROOT/chroot/lib/x86_64-linux-gnu"
export XDG_DATA_DIRS="$ROOT/config/includes.chroot/usr/share:$ROOT/chroot/usr/share:/usr/share"
export GDK_BACKEND=x11

echo "Opening CURRENT TitanOS Welcome GTK UI, separate from all host settings."
echo "This is not a booted OS: app launches, Xfce dock and GPU FPS require ISO testing."
exec "$ROOT/chroot/usr/bin/python3" \
  "$ROOT/config/includes.chroot/usr/local/share/titanos/welcome.py"
