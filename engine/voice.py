"""Voices: finished ElevenLabs takes -> clean lines.   python voice.py add <saved results or .mp3 files...>   |   python voice.py clean
add: reads saved tool results (text or JSON holding the prompt, url and words of each take) and downloads the takes, or copies mp3 files named <line id>.mp3.
clean: trims the ends, shortens only real silences, evens the level, and speeds a line up only if story.py allows it (never past 1.4x, pitch kept)."""
import sys,os,re,json,shutil,subprocess,urllib.request,numpy as np
from story import LINES as L
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+"/audio/takes"; O=HERE+"/audio/lines"; SR=48000; TOP=1.4
SOFT="highpass=f=80,equalizer=f=3600:t=q:w=1.4:g=-1,acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=2"
def load(p,af="anull"): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
def write(p,y): subprocess.run(["ffmpeg","-v","error","-y","-f","f64le","-ar",str(SR),"-ac","1","-i","-",p],input=np.clip(y,-1,1).tobytes(),check=True)
env=lambda y,w=.01:np.sqrt(np.convolve(y**2,np.ones(int(w*SR))/int(w*SR),"same"))
key=lambda t:re.sub(r"\s+","",re.sub(r"\[.*?\]","",t or ""))
def syl(t): return max(1,len(re.findall(r"[अ-औ]|[क-ह](?!्)",re.sub(r"\[.*?\]","",t))))
def add(files):
    os.makedirs(T,exist_ok=True); by={key(q["text"]):n for n,q in L.items()}; F={}; wp=HERE+"/audio/words.json"; W=json.load(open(wp,encoding="utf-8")) if os.path.exists(wp) else {}
    def walk(o):
        if isinstance(o,dict):
            [walk(v) for v in o.values()]; n=by.get(key(o.get("prompt") or o.get("text") if isinstance(o.get("prompt") or o.get("text"),str) else ""))
            if n and o.get("url"): F[n]=o
        elif isinstance(o,list): [walk(v) for v in o]
        elif isinstance(o,str) and '"url"' in o and o.lstrip()[:1] in "{[":
            try: walk(json.loads(o))
            except ValueError: pass
    for f in files:
        n=os.path.splitext(os.path.basename(f))[0]
        if f.lower().endswith(".mp3"):
            if n in L: shutil.copy(f,f"{T}/{n}.mp3"); print("copied",n)
            else: print("not a line id, skipped:",n)
            continue
        s=open(f,encoding="utf-8",errors="ignore").read(); d=json.JSONDecoder(); i=0
        while (m:=re.compile(r"[{\[]").search(s,i)):
            try: o,i=d.raw_decode(s,m.start()); walk(o)
            except ValueError: i=m.start()+1
    for n,o in F.items():
        if not o["url"].startswith("https://"): print("skipped, not a secure address:",n); continue
        with urllib.request.urlopen(o["url"],timeout=60) as r: open(f"{T}/{n}.mp3","wb").write(r.read())
        if o.get("words"): W[n]=[(w["text"],w["start"],w["end"]) for w in o["words"]]
        print("saved",n)
    json.dump(W,open(wp,"w",encoding="utf-8"),ensure_ascii=False,indent=0); print("still missing:",[n for n in L if not os.path.exists(f"{T}/{n}.mp3")])
def clean(n):
    """The cleaned line, and a function from raw seconds to cleaned seconds."""
    y=load(f"{T}/{n}.mp3"); y*=.25/np.percentile(env(y),95); th=.25*10**(-38/20); on=np.where(env(y)>th)[0]; a=max(0,on[0]-int(.04*SR)); y=y[a:min(len(y),on[-1]+int(.12*SR))]; q=env(y)<th; most=int(.26*SR); keep=[]; i=0
    while i<len(y):
        j=i
        while j<len(y) and q[j]==q[i]: j+=1
        keep+=[(i,i+most//2),(j-most//2,j)] if q[i] and j-i>most and i>0 and j<len(y) else [(i,j)]; i=j
    out=[]; r=[]; o=0; f=int(.012*SR)
    for k,(i,j) in enumerate(keep):
        p=y[i:j].copy(); r+=[(i+a,o),(j+a,o+j-i)]; o+=j-i
        if k and keep[k-1][1]!=i: p[:f]*=np.linspace(0,1,f)
        if k+1<len(keep) and keep[k+1][0]!=j: p[-f:]*=np.linspace(1,0,f)
        out.append(p)
    tmp=f"{O}/{n}.raw.wav"; write(tmp,np.concatenate(out)); y=load(tmp,SOFT); os.remove(tmp); g=int(.02*SR); y[:g]*=np.linspace(0,1,g); y[-g*2:]*=np.cos(np.linspace(0,np.pi/2,g*2))**2
    return y,lambda t:float(np.interp(t*SR,[p[0] for p in r],[p[1] for p in r]))/SR
def talk(y): e=env(y); return max(.2,(e>np.percentile(e,95)*10**(-38/20)).sum()/SR)
def spread(n,y):
    """No word times came with the take: share the spoken time out by syllables."""
    ws=L[n]["text"].split(); k=[syl(w) for w in ws]; t=.04; d=(len(y)/SR-.16)/sum(k); out=[]
    for q in k: out.append((round(t,3),round(t+q*d*.9,3))); t+=q*d
    return out
def main():
    import reel; os.makedirs(O,exist_ok=True); wp=HERE+"/audio/words.json"; W=json.load(open(wp,encoding="utf-8")) if os.path.exists(wp) else {}; M={}; jobs=[]; Y={}
    for n,q in L.items():
        if not os.path.exists(f"{T}/{n}.mp3"): print("missing",n); continue
        y,f=clean(n); cap=min(TOP,max(1,q["speed"])); k=round(min(cap,max(1,7/(syl(q["text"])/talk(y)))),3); k=1 if k<=1.02 else k; write(f"{O}/{n}.wav",y)
        ws=[w for w in W.get(n,[]) if "[" not in w[0] and "]" not in w[0]]; ws=[(f(s),f(e)) for _,s,e in ws] if ws else spread(n,y); M[n]=dict(speed=k,words=[(round(s/k,3),round(e/k,3)) for s,e in ws])
        if k>1: os.replace(f"{O}/{n}.wav",f"{O}/{n}.slow.wav"); jobs+=[f"{O}/{n}.slow.wav",f"{O}/{n}.wav",str(k)]
    if jobs: reel.blender("faster.py",*jobs); [os.remove(p) for p in jobs[::3]]
    t=0; out=[]
    for n in M: y=load(f"{O}/{n}.wav"); y*=.12/np.sqrt(np.mean(y[np.abs(y)>.01]**2)); y*=min(1,.95/np.abs(y).max()); write(f"{O}/{n}.wav",y); out+=[np.zeros(int(L[n]["gap"]*SR)),y]; print(f"{n:5} x{M[n]['speed']:<5} {len(y)/SR:5.2f} s  {syl(L[n]['text'])/talk(y):4.1f} syllables a second")
    if out: write(HERE+"/audio/voices_all.mp3",np.concatenate(out)); json.dump(M,open(O+"/marks.json","w")); print("listen: audio/voices_all.mp3")
if __name__=="__main__": add(sys.argv[2:]) if sys.argv[1:2]==["add"] else main()
