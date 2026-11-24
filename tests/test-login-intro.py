#!/usr/bin/env python3
"""Test bounded intro timeline and audio, and optional actual GTK rendering."""
import importlib.util
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import wave
ROOT=Path(__file__).resolve().parents[1]
CH=ROOT/"config/includes.chroot"
APP=CH/"usr/local/share/titanos"
path=APP/"login-intro.py"
spec=importlib.util.spec_from_file_location("intro",path)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
assert mod.timeline(0)[0]==""
assert mod.timeline(2.3)[0]==mod.TITLE
assert mod.timeline(4)[1]==mod.CREDIT
assert mod.timeline(mod.DURATION)[2]<.00001
assert mod.timeline(1,True)[3]==0
assert mod.timeline(1,True)[0]==mod.TITLE
assert mod.DURATION<=6 and mod.REDUCED_DURATION<=3
pcm=mod.synth()
assert len(pcm)==int(mod.RATE*4.2)*2
samples=struct.unpack("<"+"h"*(len(pcm)//2),pcm)
assert 500<max(abs(x) for x in samples)<=8192
with tempfile.TemporaryDirectory() as tmp:
    out=Path(tmp)/"signature.wav";mod.write_sound(out)
    with wave.open(str(out),"rb") as w:
        assert w.getnchannels()==1 and w.getframerate()==44100 and w.getsampwidth()==2
assert "timeout --kill-after=2s 10s" in (APP/"login-intro.sh").read_text()
assert "welcome.py --first-run" in (APP/"login-intro.sh").read_text()
assert "login-intro.sh" in (CH/"etc/xdg/autostart/titanos-welcome.desktop").read_text()
print("PASS: bounded intro timeline, original sound, motion reduction and Welcome fallback")
if "--runtime" in sys.argv:
    import cairo
    assert os.environ.get("DISPLAY")
    for w,h in ((1920,1080),(1280,720)):
        surf=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
        frames=[]
        for t in (.7,2.4,4.5):
            mod.draw(cairo.Context(surf),w,h,t)
            surf.flush();frames.append(bytes(surf.get_data()))
        assert len(set(frames))==3
        assert len(set(frames[-1][::4]))>25
        # Cached native-resolution artwork must retain the same visible pixels.
        bg=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
        mod.background(cairo.Context(bg),w,h)
        cached=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
        mod.draw(cairo.Context(cached),w,h,4.5,backdrop=bg)
        cached.flush()
        # Compare RGB rather than the undefined padding byte of RGB24.
        actual=bytes(cached.get_data())
        expected=frames[-1]
        assert all(actual[offset:offset+3]==expected[offset:offset+3]
                   for offset in range(0,len(actual),4))
    subprocess.run([sys.executable,str(path),"--silent"],check=True,timeout=10)
    print("PASS: real 1080p/720p Cairo frames and bounded GTK replay")
