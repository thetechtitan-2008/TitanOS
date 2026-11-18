#!/usr/bin/env bash
# Validate TitanOS live-build package names against the host's Debian APT cache.
# Host WSL may only use "main": verify missing firmware package names against
# Debian trixie's non-free-firmware index WITHOUT changing host APT sources.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "=== Checking Debian 13 package candidates ==="
shopt -s nullglob
lists=(config/package-lists/*.list.chroot)
(( ${#lists[@]} > 0 )) || { echo "No package lists found." >&2; exit 1; }
missing=0
firmware=()
for list in "${lists[@]}"; do
  echo "-- $list"
  while IFS= read -r pkg; do
    case "$pkg" in ''|\#*) continue ;; esac
    candidate="$(apt-cache policy "$pkg" | awk '/Candidate:/ {print $2; exit}')"
    if [[ -n "$candidate" && "$candidate" != "(none)" ]]; then
      echo "OK $pkg $candidate"
    elif [[ "$pkg" == firmware-* || "$pkg" == bluez-firmware ]]; then
      firmware+=("$pkg")
      echo "CHECK non-free-firmware: $pkg (not indexed by host APT)"
    else
      echo "UNAVAILABLE $pkg" >&2
      missing=$((missing + 1))
    fi
  done < "$list"
done

if (( ${#firmware[@]} > 0 )); then
  if ! grep -q '^LB_ARCHIVE_AREAS=.*non-free-firmware' config/bootstrap; then
    echo "Missing non-free-firmware in live-build archive areas" >&2
    exit 1
  fi
  command -v curl >/dev/null || { echo "curl is required for firmware index verification" >&2; exit 1; }
  command -v xzcat >/dev/null || { echo "xzcat is required for firmware index verification" >&2; exit 1; }
  temp="$(mktemp -d)"
  trap 'rm -rf -- "$temp"' EXIT
  url='https://deb.debian.org/debian/dists/trixie/non-free-firmware/binary-amd64/Packages.xz'
  echo "Checking Debian repository: $url"
  curl -fLsS --retry 2 --max-time 45 "$url" -o "$temp/Packages.xz"
  xzcat "$temp/Packages.xz" | sed -n 's/^Package: //p' > "$temp/packages"
  for pkg in "${firmware[@]}"; do
    if grep -Fxq "$pkg" "$temp/packages"; then
      echo "OK $pkg (Debian non-free-firmware)"
    else
      echo "UNAVAILABLE in trixie non-free-firmware: $pkg" >&2
      missing=$((missing + 1))
    fi
  done
fi
if (( missing > 0 )); then
  echo "$missing package(s) have no verified candidate; do not rebuild." >&2
  exit 1
fi
echo "PASS: All desktop and firmware packages verified."
