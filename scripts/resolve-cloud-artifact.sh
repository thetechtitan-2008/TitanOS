#!/usr/bin/env bash
# Select newest successful private Actions ISO artifact from this branch.
# This fallback is needed if GITHUB_TOKEN receives HTTP 403 on prerelease creation.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
command -v gh >/dev/null || { echo "GitHub CLI required." >&2; exit 1; }
head_sha="$(git rev-parse --verify HEAD)"
while IFS=$'\t' read -r sha run_id; do
  [[ "$sha" =~ ^[0-9a-f]{40}$ && "$run_id" =~ ^[0-9]+$ ]] || continue
  git cat-file -e "$sha^{commit}" 2>/dev/null || continue
  git merge-base --is-ancestor "$sha" "$head_sha" || continue
  artifact_name="titanos-iso-$sha"
  if gh api "repos/thetechtitan-2008/TitanOS/actions/runs/$run_id/artifacts" \
      --jq '.artifacts[].name' 2>/dev/null | grep -Fxq "$artifact_name"; then
    printf '%s %s\n' "$sha" "$run_id"
    exit 0
  fi
done < <(gh run list --repo thetechtitan-2008/TitanOS \
  --workflow iso-build.yml --branch feature/cinematic-wallpapers-and-installer-guard \
  --limit 50 --json headSha,databaseId,conclusion \
  --jq '.[] | select(.conclusion == "success") | [.headSha, (.databaseId | tostring)] | @tsv')
echo "No verified artifact-producing TitanOS ISO workflow on this branch yet." >&2
exit 1
