#!/usr/bin/env bash
# Run TitanOS source QA without root privileges or changing the host distro.
# On an intentionally minimal WSL host, reuse the live-build Python binary
# and GTK runtime already present under ignored chroot/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if command -v python3 >/dev/null 2>&1; then
  PYTHON="$(command -v python3)"
else
  PYTHON="$ROOT/chroot/usr/bin/python3"
  [[ -x "$PYTHON" ]] || { echo "Python 3 is unavailable (including chroot fallback)" >&2; exit 1; }
  [[ ! -L .vm-state ]] || { echo "Refusing symlink .vm-state directory" >&2; exit 1; }
  mkdir -p .vm-state/local-qa-bin
  LINK="$ROOT/.vm-state/local-qa-bin/python3"
  if [[ -e "$LINK" || -L "$LINK" ]]; then
    [[ -L "$LINK" && "$(readlink "$LINK")" == "$PYTHON" ]] || {
      echo "Refusing to replace an existing Python QA executable" >&2
      exit 1
    }
  else
    ln -s "$PYTHON" "$LINK"
  fi
  export PATH="$ROOT/.vm-state/local-qa-bin:$PATH"
  echo "TitanOS QA: reusing build-root Python, no system installation"
fi

for check in \
  tests/validate-assets.py \
  tests/validate-visual-quality.py \
  tests/validate-installer-branding.py \
  tests/test-installer-probe.py \
  tests/test-vm-launch-guards.py \
  tests/test-live-zstd-performance.py \
  tests/test-native-polish.py \
  tests/test-login-intro.py \
  tests/validate-window-theme.py \
  tests/validate-app-hub.py \
  tests/validate-software-center.py \
  tests/test-cloud-app-smoke.py \
  tests/test-premium-appearance.py \
  tests/test-wallpaper-monitor-alias.py \
  tests/test-theme-refresh-queue.py \
  tests/test-theme-refresh-process.py \
  tests/test-stage5-gpu-probe.py \
  tests/test-stage5-physical-graphics.py \
  tests/test-preview-liveness.py \
  tests/test-picom-effects.py \
  tests/test-fast-graphics-and-zram.py \
  tests/test-display-renderer-diagnostics.py \
  tests/test-installed-greeter-runner.py \
  tests/test-installed-profile-release-fallback.py \
  tests/test-installed-release-exact-tag.py \
  tests/test-theme-icon-families.py \
  tests/test-premium-contrast.py \
  tests/test-display-advice-and-autostart.py \
  tests/test-cloud-release-selection.py \
  tests/test-cloud-artifact-selection.py \
  tests/test-laptop-iso-delta.py \
  tests/test-iso-delivery-fallback.py \
  tests/test-qa-progress-watchdog.py \
  tests/test-appearance-persistence-process.py \
  tests/test-real-xfconf-session.py \
  tests/desktop-startup.py
do
  "$PYTHON" "$check"
done

# Check that all six themes, boot art and launchers are represented in the
# ISO contents manifest without requiring an elevated live-build rebuild.
"$PYTHON" tests/verify-graphics-in-iso.py --source-only

sh -n config/includes.chroot/usr/local/share/titanos/apply-desktop.sh
sh -n config/includes.chroot/usr/local/share/titanos/sync-appearance.sh
sh -n config/includes.chroot/usr/local/share/titanos/diagnose-system.sh
sh -n config/includes.chroot/usr/local/share/titanos/diagnose-display.sh
find scripts -maxdepth 1 -type f -name '*.sh' -exec bash -n {} +
bash tests/rebuild-flow.sh
if command -v perl >/dev/null 2>&1; then
  perl -c scripts/vm-monitor.pl
  perl -c scripts/vm-guest-readonly.pl
  perl -c scripts/vm-guest-ui-smoke.pl
  perl -c scripts/vm-guest-appearance-smoke.pl
fi

if [[ -n "${DISPLAY:-}" ]]; then
  bash tools/validate-gtk-runtime-wsl.sh
else
  echo "SKIP: native GTK runtime requires a graphical DISPLAY (CI checks it)"
fi

if command -v qemu-system-x86_64 >/dev/null 2>&1; then
  bash tests/test-qemu-video-device.sh
fi

git diff --check
echo "PASS: local TitanOS source QA (not a guest boot or ISO rebuild)"
