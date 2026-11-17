#!/usr/bin/env bash
# Regression checks use a tiny fake project and stub all build commands.
# No privileged command, package install, mount, or real ISO build is run.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_ROOT="$(mktemp -d)"
trap 'rm -rf -- "$TEST_ROOT"' EXIT
mkdir -p "$TEST_ROOT/project/scripts" "$TEST_ROOT/project/config" "$TEST_ROOT/bin"
cp "$ROOT/scripts/rebuild.sh" "$TEST_ROOT/project/scripts/"
touch "$TEST_ROOT/project/config/common"
cat > "$TEST_ROOT/bin/id" <<'STUB'
#!/bin/sh
echo 0
STUB
cat > "$TEST_ROOT/bin/lb" <<'STUB'
#!/bin/sh
echo "$*" >> "$TEST_TRACE"
STUB
cat > "$TEST_ROOT/project/scripts/configure.sh" <<'STUB'
#!/bin/sh
echo configure >> "$TEST_TRACE"
STUB
cat > "$TEST_ROOT/project/scripts/build.sh" <<'STUB'
#!/bin/sh
echo build >> "$TEST_TRACE"
STUB
chmod +x "$TEST_ROOT/bin/id" "$TEST_ROOT/bin/lb"
export PATH="$TEST_ROOT/bin:$PATH"
export TEST_TRACE="$TEST_ROOT/trace"
cd "$TEST_ROOT/project"
printf 'test image\n' > titanos-amd64.hybrid.iso
sha256sum titanos-amd64.hybrid.iso > titanos-amd64.hybrid.iso.sha256
bash scripts/rebuild.sh >/dev/null
bash scripts/rebuild.sh >/dev/null
printf 'clean --all\nconfigure\nbuild\nclean --all\nconfigure\nbuild\n' > "$TEST_ROOT/expected"
cmp "$TEST_TRACE" "$TEST_ROOT/expected"
[[ "$(find releases -name '*.iso' | wc -l)" -eq 2 ]]
for image in releases/*/*.iso; do
    cmp titanos-amd64.hybrid.iso "$image"
done
# A bad checksum must abort before cleaning and preserve the current ISO.
printf 'changed image\n' >> titanos-amd64.hybrid.iso
cp titanos-amd64.hybrid.iso "$TEST_ROOT/before.iso"
if bash scripts/rebuild.sh >/dev/null 2>&1; then
    echo "FAIL: invalid checksum accepted" >&2; exit 1
fi
cmp "$TEST_TRACE" "$TEST_ROOT/expected"
cmp titanos-amd64.hybrid.iso "$TEST_ROOT/before.iso"
echo "PASS: clean/configure/build order; unique archives; checksum failure preserves current ISO."
