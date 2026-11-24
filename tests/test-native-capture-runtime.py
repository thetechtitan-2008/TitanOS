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
    folder=Path(tmp)
    for mode,codec,fps in (("performance","h264","30/1"),("native","h264","60/1"),("lossless","ffv1","60/1")):
        path=folder/(mode+".mkv")
        command=capture.record_command(os.environ["DISPLAY"],width,height,path,quality=mode)
        command[-1:-1]=["-t","1.5"]
        subprocess.run(command,check=True,timeout=40,stdin=subprocess.DEVNULL)
        result=subprocess.check_output(["ffprobe","-v","error","-show_entries",
            "stream=codec_name,width,height,avg_frame_rate","-show_entries","format=duration,size","-of","json",str(path)],text=True,timeout=15)
        report=json.loads(result)
        video=report["streams"][0]
        assert video["codec_name"]==codec,(mode,video)
        assert (video["width"],video["height"])==(1280,720)
        assert video["avg_frame_rate"]==fps,(mode,video)
        assert float(report["format"]["duration"])>=1
        assert int(report["format"]["size"])>1000
        print("PASS:",mode,codec,fps,"native 1280x720 Xvfb recording")
    png=folder/"desktop.png"
    subprocess.run(capture.screenshot_command(os.environ["DISPLAY"],width,height,png),check=True,timeout=15)
    raw=png.read_bytes()
    assert raw[:8]==b"\x89PNG\r\n\x1a\n"
    assert int.from_bytes(raw[16:20],"big")==width and int.from_bytes(raw[20:24],"big")==height
    assert raw[24:26]==bytes((8,2)), "Expected native 8-bit RGB PNG"
    print("PASS: native-resolution lossless RGB PNG screenshot")
