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
# One Bluetooth snapshot per manual selection; disconnects are harmless.
with patch.object(d,"sinks",return_value=None) as snapshot, patch.object(d,"route") as select:
    assert not d.route_current_bluetooth()
    snapshot.assert_called_once_with()
    select.assert_not_called()
with patch.object(d,"sinks",return_value=["bluez_output.AA.1"]) as snapshot, patch.object(d,"route",return_value=True) as select:
    assert d.route_current_bluetooth()
    snapshot.assert_called_once_with()
    select.assert_called_once_with("bluez_output.AA.1")
extras=(APP/"desktop-extras.py").read_text()
assert "fcntl.LOCK_EX | fcntl.LOCK_NB" in extras
assert "delay = min(30, delay * 2)" in extras
assert "previous = None" in extras
capture_source=(APP/"capture.py").read_text()
assert "self.screenshot_pending" in capture_source
assert "self.stop.set_sensitive(self.proc is not None and not self.stopping)" in capture_source
assert "GLib.idle_add(done, message)" in capture_source
assert "process.kill()" in capture_source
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
assert "pulse" in audio and "1:a:0" in audio
assert audio[audio.index("-framerate")+1]=="60"
assert "pad=" in audio[audio.index("-vf")+1] and "scale=" not in audio[audio.index("-vf")+1]
assert audio[audio.index("-crf")+1]=="15"
assert video[video.index("-threads")+1]=="2"
lossless=c.record_command(":0",1920,1080,Path("/tmp/test.mkv"),monitor="bluez_output.AA.1.monitor",quality="lossless")
assert "ffv1" in lossless and "bgr0" in lossless and "flac" in lossless and "-vf" not in lossless
shot=c.screenshot_command(":0",1920,1080,Path("/tmp/test.png"))
assert "1920x1080" in shot and "png" in shot and "rgb24" in shot and "-vf" not in shot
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

login=(CH/"etc/live/config.conf.d/titanos.conf").read_text()
assert "LIVE_USERNAME=abhi" in login and 'LIVE_USER_FULLNAME="ABHI"' in login
hook=CH/"usr/lib/live/config/0045-titanos-live-password"
assert hook.stat().st_mode & 0o111
text=hook.read_text()
assert "boot=live" in text and "id -u abhi" in text and "chpasswd -e" in text and "/var/lib/live/config/user-setup" in text
assert "Jai Hind" not in text
assert "live-config.noautologin" in (ROOT/"scripts/configure.sh").read_text()
assert "live-config.noautologin" in (ROOT/"config/binary").read_text()
assert "greeter-hide-users=false" in (CH/"etc/lightdm/lightdm.conf.d/60-titanos-login.conf").read_text()
print("PASS: ABHI live-only identity, encrypted password hook, login screen and full-resolution PNG/recording command guards")
