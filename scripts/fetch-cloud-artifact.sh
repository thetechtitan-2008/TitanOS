#!/usr/bin/env bash
# Download/verify a commit-pinned private Actions artifact as release-403 fallback.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v gh >/dev/null || exit 1
selection="${1:-$(bash scripts/resolve-cloud-artifact.sh)}"
read -r sha run_id <<< "$selection"
[[ "$sha" =~ ^[0-9a-f]{40}$ && "$run_id" =~ ^[0-9]+$ ]] || {
  echo "Invalid verified artifact reference" >&2; exit 1;
}
git cat-file -e "$sha^{commit}" 2>/dev/null &&
  git merge-base --is-ancestor "$sha" HEAD || {
    echo "Artifact commit is not in current TitanOS branch history." >&2; exit 1;
  }
[[ ! -L "$ROOT/.vm-state" ]] || { echo "Unsafe VM state symlink" >&2; exit 1; }
short="${sha:0:12}"
dest="$ROOT/.vm-state/cloud-releases/cloud-$short"
mkdir -p "$dest"
if [[ -f "$dest/titanos-amd64.hybrid.iso" &&
      -f "$dest/titanos-amd64.hybrid.iso.sha256" ]] &&
   (cd "$dest" && sha256sum -c titanos-amd64.hybrid.iso.sha256 >/dev/null); then
  echo "Reusing verified ISO from private workflow artifact."
else
  echo "Downloading verified private Actions artifact from build run $run_id."
  # Some laptop connections stall on the ~1.8 GB private Actions ZIP with no
  # bytes written. Avoid hanging an unattended user session indefinitely.
  # A failed/partial transfer must never replace the previous working ISO.
  if ! timeout --signal=TERM --kill-after=5s 1200 \
      gh run download "$run_id" --repo thetechtitan-2008/TitanOS \
      --name "titanos-iso-$sha" --dir "$dest"; then
    echo "Cloud artifact download did not complete; existing ISO untouched." >&2
    echo "The verified cloud build remains available in GitHub Actions run $run_id." >&2
    exit 1
  fi
fi
(cd "$dest" && sha256sum -c titanos-amd64.hybrid.iso.sha256)
bash scripts/release-check.sh "$dest/titanos-amd64.hybrid.iso"
echo "Verified cloud Actions ISO in $dest; previous working ISO unchanged."
