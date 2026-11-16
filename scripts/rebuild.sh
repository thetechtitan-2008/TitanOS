#!/usr/bin/env bash
# Preserve the verified Alpha 0.1 ISO, reset live-build stages, and build Alpha 0.2.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ "$(id -u)" -ne 0 ]]; then
  echo "Must run from Debian as: sudo bash scripts/rebuild.sh" >&2
  exit 1
fi
if [[ ! -f config/common ]]; then
  echo "Missing live-build configuration; aborting." >&2
  exit 1
fi

ISO="titanos-amd64.hybrid.iso"
if [[ -f "$ISO" ]]; then
  mkdir -p releases/alpha-0.1
  if [[ -e "releases/alpha-0.1/$ISO" ]]; then
    echo "Archive already exists: releases/alpha-0.1/$ISO" >&2
    echo "No files moved; inspect the archive before repeating the rebuild." >&2
    exit 1
  fi
  echo "Preserving the verified Alpha 0.1 ISO."
  mv -- "$ISO" "releases/alpha-0.1/$ISO"
  if [[ -f "$ISO.sha256" ]]; then
    mv -- "$ISO.sha256" "releases/alpha-0.1/$ISO.sha256"
  fi
fi

echo "Cleaning previous generated build stages; retaining cached packages and source configs."
lb clean --all

echo "Starting TitanOS Alpha 0.2 build."
bash scripts/build.sh
