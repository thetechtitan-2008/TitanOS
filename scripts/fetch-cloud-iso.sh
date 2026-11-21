#!/usr/bin/env bash
# Download a private GitHub Actions-built TitanOS ISO without sudo.
# Keeps the previously working local ISO completely untouched.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v gh >/dev/null || { echo "GitHub CLI required." >&2; exit 1; }
commit="$(git rev-parse --verify HEAD)"
short="${commit:0:12}"
tag="titanos-iso-$short"
dest="$ROOT/releases/cloud-$short"
mkdir -p "$dest"
echo "Retrieving private, commit-pinned TitanOS ISO $tag"
gh release download "$tag" --repo thetechtitan-2008/TitanOS \
  --pattern "titanos-amd64.hybrid.iso" \
  --pattern "titanos-amd64.hybrid.iso.sha256" \
  --dir "$dest" --clobber
(
  cd "$dest"
  sha256sum -c titanos-amd64.hybrid.iso.sha256
)
# Check ISO boot catalog without mutating the currently installed local ISO.
bash "$ROOT/scripts/release-check.sh" "$dest/titanos-amd64.hybrid.iso"
echo "Verified isolated download at $dest"
echo "Existing $ROOT/titanos-amd64.hybrid.iso was not replaced."
