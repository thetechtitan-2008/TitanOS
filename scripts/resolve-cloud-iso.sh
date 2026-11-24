#!/usr/bin/env bash
# Resolve the newest private, successful cloud-ISO release on this branch's
# ancestry. Documentation/QA-only commits do not trigger expensive rebuilds.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v gh >/dev/null || { echo "GitHub CLI required." >&2; exit 1; }
git rev-parse --verify HEAD >/dev/null
found=""
while IFS= read -r tag; do
  if [[ "$tag" =~ ^titanos-iso-([0-9a-f]{12})$ ]]; then
    short="${BASH_REMATCH[1]}"
    if git cat-file -e "$short^{commit}" 2>/dev/null &&
       git merge-base --is-ancestor "$short" HEAD; then
      found="$short"
      break
    fi
  fi
done < <(gh release list --repo thetechtitan-2008/TitanOS \
         --limit 100 --json tagName --jq '.[].tagName')
[[ -n "$found" ]] || {
  echo "No successful commit-ancestor TitanOS ISO prerelease found yet." >&2
  echo "The automated cloud ISO job may still be building or have failed." >&2
  exit 1
}
printf '%s\n' "$found"
