#!/usr/bin/env bash
# Safely import an original PNG into the next TitanOS ISO source tree.
# No system installation, privilege escalation, disks, or Windows changes.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ $# -ne 1 ]]; then
  echo "Usage: bash scripts/import-cinematic-wallpaper.sh /path/to/downloaded/image.png" >&2
  exit 2
fi
SOURCE="$1"
if [[ ! -f "$SOURCE" || -L "$SOURCE" ]]; then
  echo "Select a real, readable PNG file; symlinks are not accepted." >&2
  exit 1
fi
command -v file >/dev/null || { echo "Missing file(1) utility." >&2; exit 1; }
TYPE="$(file --brief --mime-type "$SOURCE")"
if [[ "$TYPE" != "image/png" ]]; then
  echo "Only PNG artwork is accepted (received $TYPE)." >&2
  exit 1
fi
SIZE="$(wc -c < "$SOURCE")"
if (( SIZE > 31457280 || SIZE < 51200 )); then
  echo "PNG size must be between 50 KiB and 30 MiB." >&2
  exit 1
fi
DEST="$ROOT/config/includes.chroot/usr/share/backgrounds/titanos/cinematic-blackhole.png"
mkdir -p "$(dirname "$DEST")"
# Writes only to the tracked project's wallpaper source directory.
cp -- "$SOURCE" "$DEST"
chmod 0644 "$DEST"
echo "Cinematic artwork imported into TitanOS source."
sha256sum "$DEST"
echo "Cosmic Canvas will list it, and new live sessions will select it by default."
echo "The current ISO does not change. A locally authorized rebuild is required."
