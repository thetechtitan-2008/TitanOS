#!/usr/bin/env bash
# Measure actual Picom motion frames on a disposable Xvfb display.
# Never uses host display, physical disks, installed guest or GPU drivers.
set -euo pipefail
cd "$(dirname "$0")/.."
for app in Xvfb xdpyinfo xsetroot xmessage xdotool xwd convert picom python3; do
  command -v "$app" >/dev/null
done
export DISPLAY=:88
lab="$(mktemp -d)"
xpid= backdrop_pid= window_pid= picom_pid=
cleanup() {
  for pid in "$picom_pid" "$window_pid" "$backdrop_pid" "$xpid"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
  done
  for pid in "$picom_pid" "$window_pid" "$backdrop_pid" "$xpid"; do
    if [[ -n "$pid" ]]; then wait "$pid" 2>/dev/null || true; fi
  done
  rm -rf -- "$lab"
}
trap cleanup EXIT
Xvfb :88 -screen 0 1024x768x24 -nolisten tcp -ac >"$lab/xvfb.log" 2>&1 &
xpid=$!
ready=0
for i in $(seq 1 50); do
  if xdpyinfo >/dev/null 2>&1; then ready=1; break; fi
  sleep .1
done
test "$ready" = 1 || { cat "$lab/xvfb.log"; exit 1; }
xsetroot -solid '#718599'
xmessage -bg '#718599' -fg '#718599' -geometry 1000x740+12+12 \
  -title TitanOS-Motion-Backdrop background >"$lab/backdrop.log" 2>&1 &
backdrop_pid=$!
sleep .4
xmessage -bg '#dcd8cf' -fg '#172330' -geometry 340x250+300+220 \
  -title TitanOS-Motion-Window "TitanOS smooth minimize test" >"$lab/window.log" 2>&1 &
window_pid=$!
wid=
for i in $(seq 1 50); do
  wid="$(xdotool search --name TitanOS-Motion-Window 2>/dev/null | head -1 || true)"
  if [[ -n "$wid" ]]; then break; fi
  sleep .1
done
[[ -n "$wid" ]] || { cat "$lab/window.log"; exit 1; }
picom --config "$PWD/config/includes.chroot/usr/local/share/titanos/picom-motion.conf" \
 --log-level debug >"$lab/picom.log" 2>&1 &
picom_pid=$!
sleep 3
kill -0 "$picom_pid"
python3 tests/check-x11-compositor-owner.py active
xwd -root -screen -silent -out "$lab/before.xwd"
# Trigger an actual X11 hide (the config's 'hide' motion preset).
xdotool windowunmap "$wid"
for n in $(seq 0 14); do
  xwd -root -screen -silent -out "$lab/frame-$n.xwd"
  sleep .012
done
sleep .3
xwd -root -screen -silent -out "$lab/after.xwd"
convert "$lab/before.xwd" "$lab/before.png"
convert "$lab/after.xwd" "$lab/after.png"
for n in $(seq 0 14); do
  convert "$lab/frame-$n.xwd" "$lab/frame-$n.png"
done
if [[ -n "${TITANOS_MOTION_CAPTURE:-}" ]]; then
  mkdir -p "$TITANOS_MOTION_CAPTURE"
  cp "$lab"/before.png "$lab"/after.png "$lab"/frame-*.png \
     "$lab/picom.log" "$TITANOS_MOTION_CAPTURE/"
fi
python3 - "$lab" <<'PY'
from PIL import Image, ImageChops, ImageStat
from pathlib import Path
import sys
p=Path(sys.argv[1])
crop=(280,180,690,550)
def open_image(name):
    return Image.open(p/name).convert("RGB").crop(crop)
before=open_image("before.png")
after=open_image("after.png")
def mean_delta(a,b):
    stats=ImageStat.Stat(ImageChops.difference(a,b))
    return sum(stats.mean)/3
full=mean_delta(before,after)
assert full>7, f"FAIL: test window did not visibly hide (change {full:.2f})"
rows=[]
intermediates=[]
for n in range(15):
    frame=open_image(f"frame-{n}.png")
    db=mean_delta(frame,before)
    da=mean_delta(frame,after)
    rows.append((n,round(db,2),round(da,2)))
    if db>1.5 and da>1.5 and db<full-1 and da<full-1:
        intermediates.append(n)
print(f"Window hide full-scene MAE {full:.2f}, frames (index, from visible, from hidden): {rows}")
if not intermediates:
    raise SystemExit("NOT ACCEPTED: Picom motion did not produce an observable intermediate hide frame under Xvfb")
print("PASS: animated hide rendered intermediate X11 framebuffer states:",intermediates)
print("This proves low-resolution X11 animation rendering, not 4K/60 FPS or GPU acceleration")
PY
