"""The one clock: where every line, word, shot and caption falls.  Real recordings are used when they exist; until then the times are estimated,
so looks and shots can be tried before any voice is recorded.  python clock.py prints the list."""
import os,re,json,random,types,subprocess,numpy as np,story
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=30; SR=48000; L=story.LINES; WHO={n:q["who"] for n,q in L.items()}; SAYS={n:q["say"] for n,q in L.items()}
def syl(t): t=re.sub(r"\[.*?\]","",t); return max(1,len(re.findall(r"[अ-औ]|[क-ह](?!्)",t)))
def guess(n):
    ws=re.findall(r"\S+",L[n]["text"]); s=SAYS[n].split(); k=[syl(w) for w in ws] if len(ws)==len(s) else [1]*len(s); t=0; w=[]
    for q in k: w.append((round(t,3),round(t+q*.15,3))); t+=q*.15+.05
    r=random.Random(n); return dict(len=t+.1,env=[r.choice((.01,.07,.16)) for _ in range(int((t+.1)*30))],words=w)
_M=f"{HERE}/audio/lines/marks.json"; _C=f"{HERE}/audio/clock.json"; REAL=os.path.exists(_M)
if REAL and (not os.path.exists(_C) or os.path.getmtime(_C)<os.path.getmtime(_M)):
    def _load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
    M=json.load(open(_M)); D={}
    for n in L:
        if n not in M: D[n]=guess(n); print("no recording yet for",n); continue
        y=_load(f"{HERE}/audio/lines/{n}.wav"); D[n]=dict(len=len(y)/SR,env=[round(float(np.sqrt(np.mean(y[i*1600:i*1600+1600]**2))),4) for i in range(int(len(y)/SR*30))],words=M[n]["words"])
    json.dump(D,open(_C,"w"))
D=json.load(open(_C)) if REAL else {n:guess(n) for n in L}; AT={}; LEN={n:D[n]["len"] for n in L}; ENV={n:D[n]["env"] for n in L}; _t=0
for n in L:
    AT[n]=_t+L[n]["gap"]; _t=AT[n]+LEN[n]
    if len(SAYS[n].split())!=len(D[n]["words"]): raise SystemExit(f"{n}: {len(SAYS[n].split())} caption words but {len(D[n]['words'])} spoken words. Make them match in story.py.")
def W(n,i): return AT[n]+D[n]["words"][i][0]
def Z(n): return AT[n]+LEN[n]
END=round((_t+story.END_HOLD)*FPS)/FPS; START={}; me=types.SimpleNamespace(AT=AT,LEN=LEN,W=W,Z=Z,END=END,START=START)
SHOTS=[(n,l,round(max(0,t)*FPS)/FPS) for n,l,t in story.SHOTS(me)]; START.update({n:t for n,_,t in SHOTS}); LIGHT={n:l for n,l,_ in SHOTS}
DUR=me.DUR={s[0]:round((e-s[2])*FPS)/FPS for s,e in zip(SHOTS,[q[2] for q in SHOTS[1:]]+[END])}
if min(DUR.values())<=.5: raise SystemExit(f"Shots must be longer than half a second: {DUR}")
STOP=min(END,story.FREEZE(me)) if story.FREEZE else END; LAST=min(round(END*FPS)-1,round(STOP*FPS))      # last frame that is rendered
def _cap(n): return [(x,AT[n]+a,c) for (x,_,c),(a,b) in zip((w.partition("/") for w in SAYS[n].split()),D[n]["words"])],Z(n)+.12
CAP=[_cap(n) for n in L]; CAP=[(r,min(e,CAP[i+1][0][0][1]) if i+1<len(CAP) else e) for i,(r,e) in enumerate(CAP)]
def shot_at(T): return max((s for s in START if START[s]<=T+1e-6),key=START.get)
def loud(who,T):
    """How open this person's mouth is at second T: 0 shut, 1 a little, 2 wide; None when they are not speaking."""
    for n in L:
        if WHO[n]==who and AT[n]<=T<Z(n)-.02: v=ENV[n][min(len(ENV[n])-1,int((T-AT[n])*30))]; return 0 if v<.02 else 1 if v<.10 else 2
    return None
if __name__=="__main__":
    print("times from","the recordings" if REAL else "an estimate (no recordings yet)")
    for s,l,t in SHOTS: print(f"{s:14}{l:9}{t:6.2f} +{DUR[s]:.2f}")
    for n in L: print(n,round(AT[n],2)," ".join(f"{w[0]}@{w[1]-AT[n]:.2f}" for w in _cap(n)[0]),"length",round(LEN[n],2))
    print("reel",round(END,2),"s",round(END*30),"frames;",{k:round(sum(DUR[s] for s in DUR if LIGHT[s]==k)*30) for k in dict.fromkeys(LIGHT.values())})
