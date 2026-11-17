#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
echo "=== Checking all Debian package-list candidates ==="
shopt -s nullglob
lists=(config/package-lists/*.list.chroot)
if (( ${#lists[@]} == 0 )); then
  echo "No Debian package lists found." >&2
  exit 1
fi
missing=0
for list in "${lists[@]}"; do
  echo "-- $list"
  while IFS= read -r pkg; do
    case "$pkg" in ''|\#*) continue ;; esac
    candidate="$(apt-cache policy "$pkg" | awk '/Candidate:/ {print $2; exit}')"
    if [[ -z "$candidate" || "$candidate" == "(none)" ]]; then
      echo "UNAVAILABLE $pkg"
      missing=$((missing + 1))
    else
      echo "OK $pkg $candidate"
    fi
  done < "$list"
done
if (( missing > 0 )); then
  echo "$missing packages have no install candidate; fix lists before building." >&2
  exit 1
fi
echo "All listed Debian packages have install candidates."
