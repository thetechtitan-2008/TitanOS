#!/usr/bin/env python3
"""Real but isolated X11 encoding: no host screen or microphone recording."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile

assert os.environ.get("DISPLAY"), "This test must run under the workflow's isolated Xvfb"
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("capture", ROOT/"config/includes.chroot/usr/local/share/titanos/capture.py")
capture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(capture)
width, height = capture.screen_dimensions()
assert (width, height) == (1280,720)
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/"isolated-test.mkv"
    command = capture.record_command(os.environ["DISPLAY"], width, height, path)
    command[-1:-1] = ["-t","1.5"]
    subprocess.run(command, check=True, timeout=35, stdin=subprocess.DEVNULL)
    result = subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=codec_name,width,height,avg_frame_rate","-show_entries","format=duration,size","-of","json",str(path)],text=True,timeout=15)
    report = json.loads(result)
    video = report["streams"][0]
    assert video["codec_name"] == "h264"
    assert (video["width"], video["height"]) == (1280,720)
    assert video["avg_frame_rate"] == "30/1"
    assert float(report["format"]["duration"]) >= 1
    assert int(report["format"]["size"]) > 1000
    print("PASS: isolated real X11 capture creates valid 720p/30 H264 MKV; audio and physical load require separate test")
