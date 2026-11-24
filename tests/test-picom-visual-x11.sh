#!/usr/bin/env bash
# Probe actual X11 pixels from Picom's compositor, not merely a live PID.
# Runs ONLY in a disposable, isolated GitHub CI Xvfb screen.
set -euo pipefail
cd "$(dirname "$0")/.."
for app in Xvfb xsetroot xmessage xdotool xwd convert picom; do
  command -v "$app" >/dev/null
done
export DISPLAY=:86
lab="$(mktemp -d)"
xpid=
backdrop_pid=
window_pid=
picom_pid=
cleanup() {
  [[ -z "$picom_pid" ]] || kill "$picom_pid" 2>/dev/null || true
  [[ -z "$window_pid" ]] || kill "$window_pid" 2>/dev/null || true
  [[ -z "$backdrop_pid" ]] || kill "$backdrop_pid" 2>/dev/null || true
  [[ -z "$xpid" ]] || kill "$xpid" 2>/dev/null || true
  [[ -z "$picom_pid" ]] || wait "$picom_pid" 2>/dev/null || true
  [[ -z "$window_pid" ]] || wait "$window_pid" 2>/dev/null || true
  [[ -z "$backdrop_pid" ]] || wait "$backdrop_pid" 2>/dev/null || true
  [[ -z "$xpid" ]] || wait "$xpid" 2>/dev/null || true
  rm -rf -- "$lab"
}
trap cleanup EXIT
Xvfb :86 -screen 0 1024x768x24 -nolisten tcp -ac >"$lab/xvfb.log" 2>&1 &
xpid=$!
ready=0
for i in $(seq 1 50); do
  if xdpyinfo >/dev/null 2>&1; then ready=1; break; fi
  sleep .1
done
test "$ready" = 1 || { cat "$lab/xvfb.log"; exit 1; }
xsetroot -solid '#718599'
# Xvfb may retain a black root backing pixmap even after xsetroot.
# Paint a real, opaque light-blue X11 client underneath the probe window,
# so a black Picom shadow produces measurable exterior pixel changes.
xmessage -bg '#718599' -fg '#718599' -geometry 1000x740+12+12 \
  -title 'TitanOS-Backdrop' 'background' >"$lab/backdrop.log" 2>&1 &
backdrop_pid=$!
sleep .4
xmessage -center -geometry 310x220+330+260 -title "TitanOS-Compositor-Probe" \
  "Compositor visual smoke test" >"$lab/window.log" 2>&1 &
window_pid=$!
wid=
for i in $(seq 1 40); do
  wid="$(xdotool search --name TitanOS-Compositor-Probe 2>/dev/null | head -1 || true)"
  [[ -z "$wid" ]] || break
  sleep .1
done
[[ -n "$wid" ]] || { cat "$lab/window.log"; exit 1; }
eval "$(xdotool getwindowgeometry --shell "$wid")"
# X11 coordinates and dimensions are measurements from the isolated app.
[[ "$X" =~ ^[0-9]+$ && "$Y" =~ ^[0-9]+$ &&
   "$WIDTH" =~ ^[0-9]+$ && "$HEIGHT" =~ ^[0-9]+$ ]]
sleep .4
xwd -root -screen -silent -out "$lab/baseline.xwd"
convert "$lab/baseline.xwd" "$lab/baseline.png"
picom --config "$PWD/config/includes.chroot/usr/local/share/titanos/picom-base.conf" \
  --log-level debug >"$lab/picom.log" 2>&1 &
picom_pid=$!
sleep 3
kill -0 "$picom_pid"
python3 tests/check-x11-compositor-owner.py active
xwd -root -screen -silent -out "$lab/composited.xwd"
convert "$lab/composited.xwd" "$lab/composited.png"
if [[ -n "${TITANOS_EFFECTS_CAPTURE:-}" ]]; then
  mkdir -p "$TITANOS_EFFECTS_CAPTURE"
  cp "$lab/baseline.png" "$TITANOS_EFFECTS_CAPTURE/baseline.png"
  cp "$lab/composited.png" "$TITANOS_EFFECTS_CAPTURE/composited.png"
  cp "$lab/picom.log" "$TITANOS_EFFECTS_CAPTURE/picom.log"
  printf "%s %s %s %s\\n" "$X" "$Y" "$WIDTH" "$HEIGHT" > "$TITANOS_EFFECTS_CAPTURE/window-geometry.txt"
fi
python3 - "$lab/baseline.png" "$lab/composited.png" "$X" "$Y" "$WIDTH" "$HEIGHT" <<'PY'
from PIL import Image, ImageChops
import sys
before=Image.open(sys.argv[1]).convert("RGB")
after=Image.open(sys.argv[2]).convert("RGB")
x,y,w,h=map(int,sys.argv[3:])
assert before.size==after.size==(1024,768)
print("Observed framebuffer pixel difference bounds:",
      ImageChops.difference(before,after).getbbox(), flush=True)
print("Window interior before/after:",
      before.getpixel((x+w//2,y+h//2)),after.getpixel((x+w//2,y+h//2)),flush=True)
points=[]
# Shadow should darken an exterior band around the actual, measured window.
for yy in range(max(0,y+8),min(768,y+h-8),5):
    for xx in list(range(max(0,x-18),x-1,2))+list(range(x+w+1,min(1024,x+w+18),2)):
        points.append((xx,yy))
for xx in range(max(0,x+8),min(1024,x+w-8),5):
    for yy in list(range(max(0,y-18),y-1,2))+list(range(y+h+1,min(768,y+h+18),2)):
        points.append((xx,yy))
baseline_exterior=[before.getpixel(p) for p in points]
print("Baseline exterior sample:", baseline_exterior[len(baseline_exterior)//2],flush=True)
if not any(max(v)>40 for v in baseline_exterior):
    raise SystemExit("INCONCLUSIVE: no visible light backdrop behind test window")
# The background window itself has Picom opacity 0.98. Comparing only
# before/after exterior pixels gives a false-positive shadow across the
# entire backdrop. Instead measure the *extra edge-darkening* relative to a
# far-field reference on that same composited background, and subtract the
# corresponding pre-compositor edge contrast. This isolates actual shadow.
def contrast(frame, near, far):
    return sum(abs(a-b) for a,b in zip(frame.getpixel(near),frame.getpixel(far)))/3
shadow_changes=[]
for yy in range(y+12,y+h-12,5):
    for offset in (2,3,4,5,6,7,8):
        near,far=(x-offset,yy),(x-40,yy)
        shadow_changes.append(contrast(after,near,far)-contrast(before,near,far))
for xx in range(x+12,x+w-12,5):
    for offset in (2,3,4,5,6,7,8):
        near,far=(xx,y-offset),(xx,y-40)
        shadow_changes.append(contrast(after,near,far)-contrast(before,near,far))
count=sum(delta>=2 for delta in shadow_changes)
print(f"Picom edge shadow vs far-field backdrop: {count}/{len(shadow_changes)} "
      "samples additionally darkened >=2 RGB levels",flush=True)
if count<40:
    raise SystemExit("FAIL: compositor has no measurable near-window shadow beyond background opacity")
center=(x+w//2,y+h//2)
before_center, after_center=before.getpixel(center),after.getpixel(center)
if not all(1<=before_color-after_color<=15
           for before_color,after_color in zip(before_center,after_center)):
    raise SystemExit("FAIL: configured translucent window opacity did not paint")
print("PASS: genuine Picom shadow and translucent window pixels rendered in X11")
PY
echo "PASS: Picom X11 visual effect under disposable Xvfb"
