#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
echo "=== Checking Debian package candidates ==="
missing=0
while IFS= read -r pkg; do
  case "$pkg" in ''|\#*) continue ;; esac
  candidate="$(apt-cache policy "$pkg" | awk '/Candidate:/ {print $2; exit}')"
  if [[ -z "$candidate" || "$candidate" == "(none)" ]]; then
    echo "UNAVAILABLE $pkg"
    missing=$((missing + 1))
  else
    echo "OK $pkg $candidate"
  fi
done < config/package-lists/titan-desktop.list.chroot
if [[ "$missing" -gt 0 ]]; then
  echo "$missing packages have no candidate; fix the list before building" >&2
  exit 1
fi
echo "All desktop package names have Debian candidates."
