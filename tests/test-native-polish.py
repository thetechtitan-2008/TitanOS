#!/usr/bin/env python3
"""Source-level, mocked native-device and capture tests: never touch hardware."""
import ast
import importlib.util
from pathlib import Path
import subprocess
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "config/includes.chroot"
APP = CH / "usr/local/share/titanos"
def load(name,filename):
    spec = importlib.util.spec_from_file_location(name,APP/filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
d = load("extras","desktop-extras.py")
c = load("capture","capture.py")
for f in (APP/"desktop-extras.py",APP/"capture.py",APP/"software_center.py"):
    ast.parse(f.read_text())
assert d.parse_bluetooth_sinks("5 alsa_output.pci.analog-stereo x\n6 bluez_output.AA.1 x\n7 bluez_sink.BB x") == ["bluez_output.AA.1","bluez_sink.BB"]
assert d.choose_new({"bluez_output.AA.1"}, ["bluez_output.AA.1"]) is None
assert d.choose_new({"bluez_output.AA.1"}, ["bluez_output.AA.1","bluez_output.BB.1"]) == "bluez_output.BB.1"
assert not d.route("alsa_output.pci")
def result(stdout="",code=0):
    return subprocess.CompletedProcess([],code,stdout,"")
with patch.object(d,"run",side_effect=[result("11\n12\n"),result("Device Enabled (1): 1"),result("libinput Tapping Enabled (23): 0"),result()]) as mock:
    assert d.apply_tapping(True)==1
    assert mock.call_args.args == ("xinput","set-prop","12","libinput Tapping Enabled","1")
with patch.object(d,"run",side_effect=[result(),result("21 4 8\n22 4 8"),result(),result()]) as mock:
    assert d.route("bluez_output.AA.1")
    assert mock.call_args.args==("pactl","move-sink-input","22","bluez_output.AA.1")
video=c.record_command(":0",1920,1080,Path("/tmp/test.mkv"))
assert "x11grab" in video and "-n" in video and "720" in video[video.index("-vf")+1]
assert "pulse" not in video and video[-1]=="/tmp/test.mkv"
audio=c.record_command(":0",1920,1080,Path("/tmp/test.mkv"),True,"bluez_output.AA.1.monitor")
assert "pulse" in audio and "1:a:0" in audio and "1080" in audio[audio.index("-vf")+1]
assert "ultrafast" in audio and audio[audio.index("-threads")+1]=="2"
try:
    c.record_command("",1920,1080,Path("/tmp/x.mkv"))
except ValueError:
    pass
else:
    raise AssertionError("Missing X11 display accepted")
packages=(ROOT/"config/package-lists/titan-desktop.list.chroot").read_text().splitlines()
for package in ("libspa-0.2-bluetooth","pipewire-pulse","pulseaudio-utils","xinput","ffmpeg","gdebi","galculator"):
    assert package in packages,package
xml=ET.parse(CH/"etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml")
dock=xml.find(".//property[@name='panel-2']")
assert int(dock.find("./property[@name='icon-size']").get("value"))>=56
assert int(dock.find("./property[@name='size']").get("value"))>=78
assert xml.find(".//property[@name='plugin-27']/property/value").get("value") == "galculator.desktop"
assert xml.find(".//property[@name='plugin-28']/property/value").get("value") == "titanos-capture.desktop"
assert "galculator.desktop" in (CH/"etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml").read_text()
assert "titanos-capture.desktop" in (CH/"etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml").read_text()
assert "<Super>g" in (APP/"apply-desktop.sh").read_text()
assert "Exec=python3 /usr/local/share/titanos/capture.py" in (CH/"usr/share/applications/titanos-capture.desktop").read_text()
print("PASS: native polish source/mocked touchpad, event-driven Bluetooth, low-overhead capture, larger dock and packages")
