#!/usr/bin/env python3
"""Native, time-bounded TitanOS signature after graphical login."""
from array import array
import argparse
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import wave

STATE = Path(os.environ.get("XDG_STATE_HOME", str(Path.home()/".local/state"))) / "titanos"
TITLE = "Welcome to TitanOS"
CREDIT = "Powered by Abhiram R Ajay"
DURATION = 5.6
REDUCED_DURATION = 2.2
RATE = 44100

def clamp(x):
    return max(0.,min(1.,x))

def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)

def timeline(t,reduced=False):
    if reduced:
        return TITLE,CREDIT,smooth(t/.3)*(1-smooth((t-1.8)/.4)),0.,clamp(t/REDUCED_DURATION)
    return (TITLE[:int(clamp((t-.45)/1.65)*len(TITLE))],
            CREDIT[:int(clamp((t-2.35)/1.25)*len(CREDIT))],
            smooth(t/.35)*(1-smooth((t-5.02)/.58)),
            max(0.,1-abs(t-1.02)/.11,1-abs(t-2.18)/.13),
            clamp(t/DURATION))

def synth():
    """Original quiet glass-like notes and brief typewriter accents."""
    notes=((.10,220.,.9,.075),(.46,329.63,1.,.065),
           (.94,440.,1.12,.06),(1.44,659.25,1.05,.048),
           (2.12,880.,1.3,.046),(2.54,110.,1.3,.065))
    data=array("h")
    for i in range(int(RATE*4.2)):
        t=i/RATE
        v=0.
        for onset,hz,length,amp in notes:
            x=t-onset
            if 0<=x<length:
                env=min(1.,x/.028)*math.exp(-3.3*x/length)*min(1.,(length-x)/.12)
                v+=amp*env*(math.sin(2*math.pi*hz*x)+.19*math.sin(4*math.pi*hz*x))
        for begin,step,count in ((.46,.092,len(TITLE)),(2.35,.052,len(CREDIT))):
            j=int((t-begin)/step)
            if t>=begin and 0<=j<count:
                x=t-begin-j*step
                if x<.022:
                    v+=.016*math.exp(-185*x)*math.sin(2*math.pi*1640*x)
        data.append(int(max(-.25,min(.25,v))*32767))
    if sys.byteorder!="little":
        data.byteswap()
    return data.tobytes()

def write_sound(path):
    with wave.open(str(path),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(RATE)
        out.writeframes(synth())

def background(cr,w,h):
    import cairo
    cx,cy=w/2,h/2
    bg=cairo.RadialGradient(cx,cy*.9,0,cx,cy*.9,max(w,h)*.7)
    bg.add_color_stop_rgb(0,.052,.085,.15)
    bg.add_color_stop_rgb(.55,.018,.031,.065)
    bg.add_color_stop_rgb(1,.004,.008,.021)
    cr.set_source(bg);cr.paint()


def draw(cr,w,h,t,reduced=False, backdrop=None):
    import cairo
    title,credit,alpha,glitch,progress=timeline(t,reduced)
    cx,cy=w/2,h/2
    s=min(w/1920,h/1080)
    def rgba(r,g,b,a):
        cr.set_source_rgba(r,g,b,a*alpha)
    def text(value,x,y,size,color,bold=False,mono=False,center=True):
        cr.select_font_face("DejaVu Sans Mono" if mono else "Noto Sans",
            cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(size)
        e=cr.text_extents(value)
        if center:
            x-=e.width/2+e.x_bearing
        rgba(*color);cr.move_to(x,y);cr.show_text(value)
    if backdrop is None:
        background(cr,w,h)
    else:
        cr.set_source_surface(backdrop,0,0);cr.paint()
    m=72*s
    cr.set_line_width(max(1.,s))
    rgba(.28,.53,.78,.27)
    for x,y,dx,dy in ((m,m,1,1),(w-m,m,-1,1),(m,h-m,1,-1),(w-m,h-m,-1,-1)):
        cr.move_to(x+dx*42*s,y);cr.line_to(x,y);cr.line_to(x,y+dy*42*s);cr.stroke()
    for i in range(1,9):
        rgba(.38,.60,.83,.024);cr.move_to(m,h*i/9);cr.line_to(w-m,h*i/9);cr.stroke()
    phase=0 if reduced else t*.19
    for j in range(3):
        rgba(.27,.61,.97,.10)
        cr.arc(cx,cy-46*s,(235+36*j)*s,phase+j*.7,phase+j*.7+math.pi*1.56);cr.stroke()
    rgba(.44,.78,1,.38);cr.arc(cx,cy-46*s,271*s,phase+1.7,phase+2.08);cr.stroke()
    yy=cy-185*s
    cr.set_line_width(2.5*s);rgba(.54,.81,1,.86)
    for i in range(6):
        a=-math.pi/2+i*math.pi/3
        point=(cx+33*s*math.cos(a),yy+33*s*math.sin(a))
        if i==0: cr.move_to(*point)
        else: cr.line_to(*point)
    cr.close_path();cr.stroke()
    cr.move_to(cx-16*s,yy-9*s);cr.line_to(cx+16*s,yy-9*s)
    cr.move_to(cx,yy-9*s);cr.line_to(cx,yy+19*s);cr.stroke()
    text("T I T A N   /   S E S S I O N",cx,yy-55*s,15*s,(.55,.73,.91,.78),mono=True)
    size=104*s
    cr.select_font_face("Noto Sans",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    size*=min(1.,w*.83/max(1.,cr.text_extents(TITLE).width))
    cr.set_font_size(size)
    e=cr.text_extents(TITLE);x=cx-e.width/2-e.x_bearing;baseline=cy+12*s
    if glitch>.05:
        text(title,x-glitch*7*s,baseline,size,(.24,.66,1,.42),True,center=False)
        text(title,x+glitch*7*s,baseline+2*s,size,(.69,.38,1,.31),True,center=False)
    text(title,x,baseline,size,(.95,.97,1,1),True,center=False)
    if not reduced and len(title)<len(TITLE) and t>.44 and int(t*4)%2==0:
        advance=cr.text_extents(title).x_advance
        rgba(.40,.83,1,.95);cr.rectangle(x+advance+7*s,baseline-size*.73,3*s,size*.76);cr.fill()
    rgba(.31,.60,.91,.60);cr.rectangle(cx-104*s,baseline+38*s,208*s*smooth((t-1.9)/.65),1.4*s);cr.fill()
    text(credit,cx,baseline+99*s,28*s,(.70,.83,.96,1))
    text("DESIGNED FOR THE EXTRAORDINARY",cx,baseline+144*s,13*s,(.44,.60,.80,.76),mono=True)
    barw=min(w*.43,710*s);bary=h-130*s
    rgba(.26,.47,.71,.24);cr.rectangle(cx-barw/2,bary,barw,2*s);cr.fill()
    rgba(.51,.81,1,.9);cr.rectangle(cx-barw/2,bary,barw*progress,2*s);cr.fill()
    text("SESSION STARTING" if t<4.05 else "WELCOME",cx,bary-19*s,15*s,(.59,.77,.95,.85),mono=True)
    text("ESC TO SKIP  ·  M TO MUTE",cx,bary+41*s,12*s,(.53,.66,.82,.70),mono=True)

def play(silent=False):
    import gi
    gi.require_version("Gtk","3.0")
    from gi.repository import Gtk,Gdk,GLib
    settings=Gtk.Settings.get_default()
    reduced=bool(settings and not settings.get_property("gtk-enable-animations"))
    duration=REDUCED_DURATION if reduced else DURATION
    muted=silent or (STATE/"intro-muted").exists() or reduced
    win=Gtk.Window(title=TITLE)
    win.set_decorated(False);win.set_keep_above(True)
    win.set_skip_taskbar_hint(True);win.set_skip_pager_hint(True)
    area=Gtk.DrawingArea();win.add(area)
    finished=False
    process=None
    temp=None
    started=time.monotonic()
    def stop_audio():
        nonlocal process
        if process is not None:
            if process.poll() is None:
                process.terminate()
            try:
                process.wait(timeout=.3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            process=None
    def finish(*args):
        nonlocal finished
        if not finished:
            finished=True;stop_audio();win.hide();Gtk.main_quit()
        return False
    def key(_window,event):
        if event.keyval in (Gdk.KEY_Escape,Gdk.KEY_Return,Gdk.KEY_space):
            finish();return True
        if event.keyval in (Gdk.KEY_m,Gdk.KEY_M):
            stop_audio()
            try:
                STATE.mkdir(parents=True,exist_ok=True)
                (STATE/"intro-muted").touch()
            except OSError:
                pass
            return True
        return False
    cache = [None, None]
    def render(widget,cr):
        import cairo
        width,height=widget.get_allocated_width(),widget.get_allocated_height()
        scale=max(1,widget.get_scale_factor())
        identity=(width,height,scale)
        # Keep the same background at physical pixel resolution; bound memory.
        if cache[0]!=identity:
            cache[:]=[identity,None]
            if 0<width*height*scale*scale<=16_000_000:
                surface=cairo.ImageSurface(cairo.FORMAT_RGB24,width*scale,height*scale)
                surface.set_device_scale(scale,scale)
                background(cairo.Context(surface),width,height)
                cache[1]=surface
        draw(cr,width,height,time.monotonic()-started,reduced,cache[1])
        return False
    last=[0.]
    def tick(widget,clock):
        now=time.monotonic()
        if finished or now-started>=duration:
            return finish()
        if now-last[0]>=((1/30 if reduced else 1/60)-.001):
            last[0]=now;widget.queue_draw()
        return True
    def audio():
        nonlocal process,temp
        if finished or muted or (STATE/"intro-muted").exists():
            return False
        try:
            temp=tempfile.TemporaryDirectory(prefix="titanos-intro-")
            path=Path(temp.name)/"signature.wav"
            # Generate audio in a short-lived child instead of stalling GTK.
            process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),
                                     "--sound-child",str(path)],
                                     stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except (OSError,ValueError,subprocess.SubprocessError):
            pass
        return False
    area.connect("draw",render);win.connect("key-press-event",key)
    win.connect("delete-event",lambda *_:(finish(),True)[1])
    win.fullscreen();win.show_all();win.present()
    started=time.monotonic();area.add_tick_callback(tick)
    GLib.timeout_add(int(duration*1000)+250,finish)
    if not muted: GLib.timeout_add(100,audio)
    try:
        Gtk.main()
    finally:
        stop_audio()
        if temp is not None: temp.cleanup()
        win.destroy()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--silent",action="store_true")
    parser.add_argument("--sound-child",type=Path,help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.sound_child:
        write_sound(args.sound_child)
        os.execvp("paplay",["paplay",str(args.sound_child)])
    try:
        play(args.silent)
    except Exception as exc:
        print("TitanOS intro skipped:",exc,file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
