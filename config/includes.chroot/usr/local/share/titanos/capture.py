#!/usr/bin/env python3
"""TitanOS Capture: native X11 recorder, no background encoder until Start."""
import datetime
import os
from pathlib import Path
import re
import subprocess
import time
import sys

def output_monitor():
    try:
        default = subprocess.check_output(["pactl","get-default-sink"], text=True, timeout=4).strip()
        sources = subprocess.check_output(["pactl","list","short","sources"], text=True, timeout=4)
        monitor = default + ".monitor"
        if any(len(row.split()) >= 2 and row.split()[1] == monitor for row in sources.splitlines()):
            return monitor
    except (OSError, subprocess.SubprocessError):
        pass
    return None

def screen_dimensions():
    output = subprocess.check_output(["xrandr","--current"], text=True, timeout=4)
    match = re.search(r"current\s+(\d+)\s+x\s+(\d+)", output)
    if not match:
        raise RuntimeError("Could not read the active X11 desktop dimensions")
    return int(match[1]), int(match[2])

def record_command(display, width, height, path, full=False, monitor=None, *, quality=None):
    if not display or not (64 <= width <= 8192 and 64 <= height <= 8192):
        raise ValueError("Unsupported X11 screen")
    # Legacy calls use the old performance/high mode. New UI defaults to native.
    quality = quality or ("native" if full else "performance")
    if quality not in ("native", "lossless", "balanced", "performance"):
        raise ValueError("Unsupported recording quality")
    fps = 60 if quality in ("native", "lossless") else 30
    args = ["ffmpeg","-hide_banner","-loglevel","warning","-nostats","-n",
            "-thread_queue_size","128","-f","x11grab","-framerate",str(fps),
            "-video_size",f"{width}x{height}","-draw_mouse","1","-i",display]
    if monitor:
        args += ["-thread_queue_size","128","-f","pulse","-i",monitor]
    args += ["-map","0:v:0"]
    if monitor:
        args += ["-map","1:a:0"]
        if quality == "lossless":
            args += ["-c:a","flac"]
        else:
            args += ["-c:a","aac","-b:a","320k"]
    if quality == "lossless":
        # FFV1 preserves RGB pixels without chroma subsampling or resizing.
        args += ["-c:v","ffv1","-level","3","-pix_fmt","bgr0","-threads","4"]
    else:
        if quality == "performance":
            args += ["-vf","scale=-2:trunc(min(ih\\,720)/2)*2",
                     "-preset","ultrafast","-crf","23","-threads","2"]
        else:
            # Pad at most one pixel for 4:2:0 compatibility; do not downscale.
            args += ["-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2",
                     "-preset","veryfast","-crf","15","-threads","4"]
        args += ["-c:v","libx264","-pix_fmt","yuv420p"]
    return args + [str(path)]

def screenshot_command(display, width, height, path):
    if not display or not (64 <= width <= 8192 and 64 <= height <= 8192):
        raise ValueError("Unsupported X11 screen")
    return ["ffmpeg","-hide_banner","-loglevel","error","-n","-f","x11grab",
            "-video_size",f"{width}x{height}","-draw_mouse","0","-i",display,
            "-frames:v","1","-c:v","png","-pix_fmt","rgb24","-compression_level","6",
            "-update","1",str(path)]

def screenshot():
    width,height = screen_dimensions()
    folder = video_folder()
    folder.mkdir(parents=True,exist_ok=True)
    path = folder / (datetime.datetime.now().strftime("TitanOS-%Y%m%d-%H%M%S-%f") + ".png")
    subprocess.run(screenshot_command(os.environ.get("DISPLAY"),width,height,path),
                   check=True,timeout=15)
    return path

def video_folder():
    try:
        folder = subprocess.check_output(["xdg-user-dir","VIDEOS"], text=True, timeout=3).strip()
        if folder and Path(folder).is_absolute():
            return Path(folder) / "TitanOS Captures"
    except (OSError, subprocess.SubprocessError):
        pass
    return Path.home() / "Videos" / "TitanOS Captures"

def main():
    import gi
    gi.require_version("Gtk","3.0")
    from gi.repository import Gtk, Gio, GLib, Gdk

    class Capture(Gtk.Application):
        def __init__(self):
            super().__init__(application_id="org.titanos.Capture")
            self.win = None
            self.proc = None
            self.pending = False
            self.stopping = False
            self.screenshot_pending = False
            self.log = None
        def do_activate(self):
            if self.win is not None:
                self.win.show_all()
                self.reveal.set_reveal_child(True)
                self.win.present()
                return
            self.win = Gtk.ApplicationWindow(application=self, title="TitanOS · Capture")
            self.win.set_default_size(680, 285)
            self.win.set_keep_above(True)
            self.win.set_resizable(False)
            self.win.connect("delete-event", self.close)
            outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            outer.set_border_width(16)
            self.win.add(outer)
            heading = Gtk.Label()
            heading.set_markup("<span size='xx-large' weight='bold'>●  TITAN CAPTURE</span>")
            heading.set_xalign(0)
            outer.pack_start(heading, False, False, 0)
            self.reveal = Gtk.Revealer()
            self.reveal.set_transition_type(Gtk.RevealerTransitionType.SLIDE_DOWN)
            self.reveal.set_transition_duration(160)
            outer.pack_start(self.reveal, True, True, 0)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            self.reveal.add(box)
            self.status = Gtk.Label(label="Win + G · Native capture · 60 FPS high quality")
            self.status.set_line_wrap(True)
            self.status.set_xalign(0)
            box.pack_start(self.status, False, False, 0)
            options = Gtk.Box(spacing=8)
            self.quality = Gtk.ComboBoxText()
            self.quality_modes = ("native", "lossless", "balanced", "performance")
            self.quality.append_text("Native resolution · 60 FPS · High quality")
            self.quality.append_text("Native resolution · 60 FPS · Lossless RGB")
            self.quality.append_text("Native resolution · 30 FPS · High quality")
            self.quality.append_text("720p · 30 FPS · Performance")
            self.quality.set_active(0)
            options.pack_start(self.quality, True, True, 0)
            self.audio = Gtk.CheckButton(label="Desktop audio")
            self.audio.set_active(True)
            options.pack_start(self.audio, False, False, 0)
            box.pack_start(options, False, False, 0)
            buttons = Gtk.Box(spacing=10)
            self.start = Gtk.Button(label="●  Start recording")
            self.start.get_style_context().add_class("suggested-action")
            self.start.connect("clicked", self.begin)
            self.stop = Gtk.Button(label="■  Stop & save")
            self.stop.set_sensitive(False)
            self.stop.connect("clicked", self.end)
            folder = Gtk.Button(label="Open recordings")
            folder.connect("clicked", self.open_folder)
            self.shot = Gtk.Button(label="PNG screenshot")
            self.shot.connect("clicked", self.take_shot)
            for btn in (self.start,self.stop,self.shot,folder):
                buttons.pack_start(btn, True, True, 0)
            box.pack_start(buttons, False, False, 0)
            note = Gtk.Label(label="Live sessions are temporary. Copy recordings off TitanOS before shutdown.")
            note.set_line_wrap(True)
            note.set_xalign(0)
            box.pack_start(note, False, False, 0)
            self.win.show_all()
            self.reveal.set_reveal_child(True)
            self.win.present()
        def take_shot(self, *_):
            if self.screenshot_pending:
                return
            self.screenshot_pending = True
            self.shot.set_sensitive(False)
            self.start.set_sensitive(False)
            self.win.hide()
            def done(message):
                self.screenshot_pending = False
                self.shot.set_sensitive(True)
                self.start.set_sensitive(self.proc is None and not self.pending)
                self.status.set_text(message)
                self.win.show_all()
                self.win.present()
                return False
            def capture_frame():
                import threading
                def worker():
                    try:
                        message = "Lossless PNG saved: " + screenshot().name
                    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as exc:
                        message = "Screenshot failed: " + str(exc)
                    GLib.idle_add(done, message)
                threading.Thread(target=worker, daemon=True).start()
                return False
            GLib.timeout_add(300,capture_frame)
        def close(self, *_):
            if self.proc is not None or self.pending or self.screenshot_pending:
                self.win.hide()
                return True
            self.win = None
            return False
        def open_folder(self, *_):
            try:
                folder = video_folder()
                folder.mkdir(parents=True, exist_ok=True)
                subprocess.Popen(["xdg-open", str(folder)])
            except (OSError,subprocess.SubprocessError) as exc:
                self.status.set_text("Could not open recordings: " + str(exc))
        def busy(self, recording):
            self.start.set_sensitive(not recording and not self.screenshot_pending)
            self.stop.set_sensitive(self.proc is not None and not self.stopping)
            self.audio.set_sensitive(not recording)
            self.quality.set_sensitive(not recording)
        def begin(self, *_):
            if self.proc is not None or self.pending or self.screenshot_pending:
                return
            self.pending = True
            self.busy(True)
            self.status.set_text("Preparing recording. Press Win + G to stop.")
            self.win.hide()
            GLib.timeout_add(500, self.launch_encoder)
        def launch_encoder(self):
            self.pending = False
            try:
                width,height = screen_dimensions()
                monitor = output_monitor() if self.audio.get_active() else None
                folder = video_folder()
                folder.mkdir(parents=True, exist_ok=True)
                stem = datetime.datetime.now().strftime("TitanOS-%Y%m%d-%H%M%S") + "-" + str(os.getpid())
                self.path = folder / (stem + ".mkv")
                self.logpath = folder / (stem + ".log")
                args = record_command(os.environ.get("DISPLAY"),width,height,self.path,monitor=monitor,quality=self.quality_modes[self.quality.get_active()])
                self.log = self.logpath.open("wb")
                self.proc = subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=self.log)
                self.started = time.monotonic()
                self.stopping = False
                self.busy(True)
                self.audio_note = " · desktop audio" if monitor else " · video only"
                GLib.timeout_add(500,self.tick)
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
                if self.log:
                    self.log.close()
                    self.log = None
                self.status.set_text("Recording could not start: " + str(exc))
                self.busy(False)
                self.win.show_all()
                self.win.present()
            return False
        def tick(self):
            code = self.proc.poll()
            if code is None:
                seconds = int(time.monotonic()-self.started)
                self.status.set_text(("Saving…" if self.stopping else f"Recording {seconds//60:02d}:{seconds%60:02d}")+self.audio_note)
                return True
            if self.log:
                self.log.close()
                self.log = None
            if self.proc.stdin is not None:
                try:
                    self.proc.stdin.close()
                except (OSError, ValueError):
                    pass
            self.proc = None
            self.stopping = False
            self.busy(False)
            if code == 0 and self.path.is_file() and self.path.stat().st_size > 0:
                self.status.set_text("Saved: " + self.path.name)
            else:
                self.status.set_text("Encoder stopped with status " + str(code) + ". Check " + self.logpath.name)
            self.win.show_all()
            self.win.present()
            return False
        def end(self,*_):
            if self.proc is None or self.stopping:
                return
            self.stopping = True
            self.stop.set_sensitive(False)
            try:
                self.proc.stdin.write(b"q\n")
                self.proc.stdin.flush()
            except (OSError,ValueError):
                pass
            process = self.proc
            def timeout():
                if self.proc is process and process.poll() is None:
                    process.terminate()
                    GLib.timeout_add_seconds(5, force_stop)
                return False
            def force_stop():
                if self.proc is process and process.poll() is None:
                    process.kill()
                return False
            GLib.timeout_add_seconds(10,timeout)
    Capture().run(None)

if __name__ == "__main__":
    if sys.argv[1:] == ["--screenshot"]:
        print(screenshot())
    else:
        main()
