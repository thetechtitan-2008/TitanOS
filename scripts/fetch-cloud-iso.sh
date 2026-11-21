#!/usr/bin/env bash
# Download a private GitHub Actions-built TitanOS ISO without sudo.
# Keeps the previously working local ISO completely untouched.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v gh >/dev/null || { echo "GitHub CLI required." >&2; exit 1; }
# GitHub may deny prerelease creation (HTTP 403) despite a fully verified
# Debian build. Prefer a newer successful PRIVATE Actions artifact when one
# exists. Never accept an ISO from a non-ancestor branch commit.
artifact_selection="$(bash scripts/resolve-cloud-artifact.sh 2>/dev/null || true)"
artifact_sha=""
artifact_run=""
if [[ -n "$artifact_selection" ]]; then
  read -r artifact_sha artifact_run <<< "$artifact_selection"
fi
release_short="$(bash scripts/resolve-cloud-iso.sh 2>/dev/null || true)"
if [[ -n "$artifact_sha" ]]; then
  if [[ -z "${1:-}" || "${1:-}" == "${artifact_sha:0:12}" ]]; then
    if [[ -z "$release_short" ]] ||
       git merge-base --is-ancestor "$release_short" "$artifact_sha"; then
      bash scripts/fetch-cloud-artifact.sh "$artifact_selection"
      exit 0
    fi
  fi
fi
# Use the newest successful ISO built from a commit in this branch's
# ancestry. README/docs-only commits intentionally do not trigger rebuilds.
short="${1:-$(bash scripts/resolve-cloud-iso.sh)}"
[[ "$short" =~ ^[0-9a-f]{12}$ ]] || { echo "Unsafe release identifier" >&2; exit 1; }
git cat-file -e "$short^{commit}" 2>/dev/null &&
  git merge-base --is-ancestor "$short" HEAD || {
    echo "Refusing an ISO not built from this branch's ancestry." >&2
    exit 1
  }
tag="titanos-iso-$short"
# The legacy releases/ archive belongs to root after sudo live-build. Never
# change its ownership, permissions, or contents to make cloud testing work.
# Keep unattended downloads in the existing user-owned disposable VM area.
[[ ! -L "$ROOT/.vm-state" ]] || { echo "Unsafe VM state symlink" >&2; exit 1; }
mkdir -p "$ROOT/.vm-state/cloud-releases"
dest="$ROOT/.vm-state/cloud-releases/cloud-$short"
mkdir -p "$dest"
echo "Retrieving private, commit-pinned TitanOS ISO $tag"
if [[ -f "$dest/titanos-amd64.hybrid.iso" &&
      -f "$dest/titanos-amd64.hybrid.iso.sha256" ]] &&
   (cd "$dest" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null); then
  echo "Reusing previously verified cloud ISO; skipping redundant download."
else
  gh release download "$tag" --repo thetechtitan-2008/TitanOS \
    --pattern "titanos-amd64.hybrid.iso" \
    --pattern "titanos-amd64.hybrid.iso.sha256" \
    --dir "$dest" --clobber
fi
(
  cd "$dest"
  sha256sum -c titanos-amd64.hybrid.iso.sha256
)
# Check ISO boot catalog without mutating the currently installed local ISO.
bash "$ROOT/scripts/release-check.sh" "$dest/titanos-amd64.hybrid.iso"
echo "Verified isolated download at $dest"
echo "Existing $ROOT/titanos-amd64.hybrid.iso was not replaced."
