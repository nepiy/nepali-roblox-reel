"""One command for every step.  Run it inside a reel folder with the Python that setup installed:
  new <folder>            start a reel (copies the tools there)
  doctor                  is everything installed?
  looks [name|heads]      paint faces and clothes, then a picture of the cast
  place <name:view> <light>   a picture of a place
  voices [files...]       bring in finished ElevenLabs takes and clean them
  clock                   list every shot and word with its time
  stills [shots] [parts]  a small picture of each shot, e.g.  stills 1_wide .1,.5,.9
  frames 120,121 <folder> full-size pictures of chosen frames
  draft                   quick low-quality video of the whole reel
  render                  every frame, full size; safe to stop and start again
  status                  how many frames are done
  sound                   music and final mix
  finish <out.mp4>        check, captions and the finished video
  cover <out.jpg>         the cover picture"""
import sys,os,glob,shutil,subprocess,time
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); HOME=os.path.join(os.path.expanduser("~"),".nepali-reel"); PY=sys.executable; os.environ["PATH"]=os.path.join(HOME,"bin")+os.pathsep+os.environ["PATH"]
os.environ["PYTHONUTF8"]="1"; sys.stdout.reconfigure(encoding="utf-8",errors="replace"); sys.stderr.reconfigure(encoding="utf-8",errors="replace")      # Windows would otherwise fail on many non-English letters
CRASH="\nBlender itself stopped, most often because of the graphics driver. Update the driver from the maker of the graphics card (NVIDIA, AMD or Intel) and restart. If it still stops, set BLENDER_ARGS to --gpu-backend opengl or --gpu-backend vulkan and try again."
def find():
    c=[os.environ.get("BLENDER"),HOME+"/Blender.app/Contents/MacOS/Blender",*glob.glob(HOME+"/blender*/blender.exe"),"/Applications/Blender.app/Contents/MacOS/Blender",os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),*sorted(glob.glob(os.path.join(os.environ.get("ProgramFiles",r"C:\Program Files"),"Blender Foundation","Blender 5.*","blender.exe")),reverse=True),shutil.which("blender")]
    return next((p for p in c if p and os.path.isfile(p) and os.path.basename(p).lower() in ("blender","blender.exe")),None)
def blender(script,*a,log=None,**env):
    r=subprocess.run([find(),"-b",*os.environ.get("BLENDER_ARGS","").split(),"--python-exit-code","3","-P",script,"--",*map(str,a)],cwd=HERE,env={**os.environ,**{k:str(v) for k,v in env.items()}},capture_output=True,text=True,encoding="utf-8",errors="replace"); t=r.stdout+r.stderr
    if log: os.makedirs(HERE+"/logs",exist_ok=True); open(f"{HERE}/logs/{log}.log","w",encoding="utf-8").write(t)
    if r.returncode: raise SystemExit(f"{script} stopped (code {r.returncode}):\n"+"\n".join(t.strip().splitlines()[-14:])+(CRASH if os.name=="nt" and r.returncode not in (1,3) else ""))
    return next((l for l in t.splitlines() if l.startswith("done")),"")
def py(*a): r=subprocess.run([PY,*a],cwd=HERE); r.returncode and sys.exit(r.returncode)
def memory():
    try: return os.sysconf("SC_PAGE_SIZE")*os.sysconf("SC_PHYS_PAGES")/2**30
    except (AttributeError,ValueError,OSError): pass
    try:      # Windows
        import ctypes; m=(ctypes.c_ulonglong*8)(64); ctypes.windll.kernel32.GlobalMemoryStatusEx(m); return m[1]/2**30
    except Exception: return 8
def awake():
    """Windows: do not fall asleep while this runs (the screen may still turn off)."""
    if os.name=="nt": import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
def lights(): import clock; return list(dict.fromkeys(clock.LIGHT.values()))
def every(out,**env):
    """All frames, a few Blenders at a time, each starting afresh every 110 frames so memory stays flat."""
    awake(); n=int(os.environ.get("WORKERS") or max(1,min(3,int(memory()*.55/3))))
    def part(a):
        l,k=a
        while int(blender("animate.py",out,l,log=f"{l}_{k}",PART=f"{k}/{n}",**env).split()[-1])>=110: pass
    with ThreadPoolExecutor(n) as p: list(p.map(part,[(l,k) for l in lights() for k in range(n)]))
def done(d="frames"): return len([f for f in glob.glob(f"{HERE}/{d}/*.jpg") if os.path.basename(f)[:-4].isdigit()])
def doctor():
    ok=True; from importlib.util import find_spec
    for n,v in (("Blender",find()),("ffmpeg",shutil.which("ffmpeg")),*((m,find_spec(m)) for m in ("numpy","scipy","PIL","uharfbuzz","freetype"))): print(("ok       " if v else "MISSING  ")+n); ok&=bool(v)
    if find(): print("        ",subprocess.run([find(),"-v"],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout.splitlines()[0])
    print("everything is ready" if ok else "run the setup script again"); return ok
def main():
    a=sys.argv[1:]; c=a.pop(0) if a else "help"; t=time.time()
    if c=="new":
        d=os.path.abspath(os.path.expanduser(a[0]))
        if os.path.exists(d) and os.listdir(d): raise SystemExit("That folder already has files in it. Choose a new name.")
        shutil.copytree(HERE,d,dirs_exist_ok=True,ignore=shutil.ignore_patterns("__pycache__","tex","pictures","audio","frames","logs","stills","draft*","*.mp4")); print("started in",d)
    elif c=="doctor": sys.exit(not doctor())
    elif c=="looks": py("looks.py"); print(blender("cast.py",a[0] if a else "lineup",.7),"-> pictures")
    elif c=="place": print(blender("places.py",*a),"-> pictures")
    elif c=="voices": a and py("voice.py","add",*a); py("voice.py")
    elif c=="clock": py("clock.py")
    elif c=="stills":
        shutil.rmtree(HERE+"/stills",ignore_errors=True); e=dict(TEST=1,SCALE=.35)
        if a and a[0]!="all": e["SHOTS"]=a[0]
        if len(a)>1: e["AT"]=a[1]
        [blender("animate.py","stills",l,log="stills_"+l,**e) for l in lights()]; py("check.py","sheet","stills")
    elif c=="frames": [blender("animate.py",a[1],l,log="frames_"+l,FRAMES=a[0]) for l in lights()]; print("->",a[1])
    elif c=="draft": shutil.rmtree(HERE+"/draft",ignore_errors=True); every("draft",SCALE=.25); py("score.py"); py("mix.py"); py("captions.py","draft","audio/mix.wav","draft.mp4"); print("-> draft.mp4")
    elif c=="render": every("frames"); print("frames done:",done())
    elif c=="status": import clock; print(f"{done()} of {clock.LAST+1} frames, {100*done()/(clock.LAST+1):.0f}%")
    elif c=="sound": py("score.py"); py("mix.py")
    elif c=="finish": py("check.py","frames"); py("captions.py","frames","audio/mix.wav",a[0]); print("->",a[0])
    elif c=="cover": import clock,story; q=story.COVER; blender("animate.py","pictures",clock.LIGHT[q["shot"]],log="cover",COVER=q["shot"],AT=q["at"]); py("captions.py","cover","pictures/cover_raw.jpg",a[0]); print("->",a[0])
    else: print(__doc__); return
    if c not in ("status","new"): print(f"({time.time()-t:.0f} s)")
if __name__=="__main__": main()
