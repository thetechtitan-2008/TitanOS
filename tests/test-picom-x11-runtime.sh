#!/usr/bin/env bash
# Exercise real Debian 13 Picom with full native and fast software presets
# against a disposable virtual X11 display. Run in isolated Debian CI only.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v picom >/dev/null
command -v Xvfb >/dev/null
command -v xdpyinfo >/dev/null
export DISPLAY=:85
Xvfb :85 -screen 0 1280x800x24 -nolisten tcp -ac > /tmp/titanos-picom-xvfb.log 2>&1 &
xpid=$!
picom_pid=
cleanup() {
  if [[ -n "$picom_pid" ]]; then
    kill "$picom_pid" 2>/dev/null || true
    wait "$picom_pid" 2>/dev/null || true
  fi
  kill "$xpid" 2>/dev/null || true
  wait "$xpid" 2>/dev/null || true
}
trap cleanup EXIT
ready=0
for i in $(seq 1 40); do
  if xdpyinfo -display :85 >/dev/null 2>&1; then ready=1; break; fi
  sleep .25
done
test "$ready" = 1 || { cat /tmp/titanos-picom-xvfb.log; exit 1; }
python3 tests/check-x11-compositor-owner.py inactive
config_root="$PWD/config/includes.chroot/usr/local/share/titanos"
for config in picom-base.conf picom-motion.conf picom-software-fast.conf picom-software-motion.conf picom-intel-fast.conf; do
  echo "TEST: Picom under live X11 with $config"
  args=(--config "$config_root/$config" --log-level debug)
  if [[ "$config" == picom-intel-fast.conf ]]; then
    # Xvfb has no native Intel GLX. Override only the backend to validate
    # the exact new config file syntax/rules and real compositor lifecycle.
    # This is not a hardware GLX acceleration or frame pacing proof.
    args+=(--backend xrender)
  fi
  picom "${args[@]}" > "/tmp/titanos-$config.log" 2>&1 &
  picom_pid=$!
  sleep 3
  if ! kill -0 "$picom_pid" 2>/dev/null; then
    cat "/tmp/titanos-$config.log"
    echo "FAIL: Picom exited during startup with $config" >&2
    exit 1
  fi
  # Check actual X11 _NET_WM_CM_S0 selection ownership, not just the PID.
  python3 tests/check-x11-compositor-owner.py active
  # Inspect the Picom log as a supplementary startup check.
  if ! grep -Eiq 'redirect|composit|render|backend' "/tmp/titanos-$config.log"; then
    cat "/tmp/titanos-$config.log"
    echo "FAIL: no compositor startup evidence" >&2
    exit 1
  fi
  kill "$picom_pid"
  wait "$picom_pid" 2>/dev/null || true
  picom_pid=
  sleep .2
  python3 tests/check-x11-compositor-owner.py inactive
  echo "PASS: Picom remained active and exited cleanly for $config"
done
echo "PASS: all five real Picom 12.5 X11 compositor presets (Intel GLX file parsed with virtual XRender backend)"
