#!/usr/bin/env bash
# Archive the current ISO, reset generated stages, reconfigure and rebuild.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ "$(id -u)" -ne 0 ]]; then
  echo "Run from Debian: sudo bash scripts/rebuild.sh" >&2
  exit 1
fi
[[ -f scripts/configure.sh && -f config/common ]] || {
  echo "Missing project configuration; aborting." >&2; exit 1;
}
ISO=titanos-amd64.hybrid.iso
if [[ -f "$ISO" ]]; then
  mkdir -p releases
  ARCHIVE="$(mktemp -d "$ROOT/releases/build-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")"
  echo "Preserving current image in $ARCHIVE"
  cp --reflink=auto -- "$ISO" "$ARCHIVE/$ISO"
  if [[ -f "$ISO.sha256" ]]; then
    cp -- "$ISO.sha256" "$ARCHIVE/$ISO.sha256"
    (cd "$ARCHIVE" && sha256sum -c "$ISO.sha256")
  else
    (cd "$ARCHIVE" && sha256sum "$ISO" > "$ISO.sha256")
  fi
fi
echo "Cleaning generated stages while retaining package caches."
lb clean --all
# clean removes the config stage marker even though config/common remains.
bash scripts/configure.sh
bash scripts/build.sh
