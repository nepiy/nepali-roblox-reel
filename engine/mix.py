"""Voices + music + soft effects, all on the clock's times -> audio/mix.wav.   python mix.py [music dB below the voice, 18]
Every effect is made in code; story.py says which and when.  Finishes at -14 LUFS with the peaks under -1 dB."""
import sys,os,json,subprocess,numpy as np,clock as c,story
from scipy.signal import butter,sosfilt
SR=48000; H=c.HERE; M=float(sys.argv[1]) if len(sys.argv)>1 else 18; N=int(round(c.END*SR)); T=np.arange(N)/SR; rng=np.random.default_rng(3)
def load(p,ch=2): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).astype(float)
rms=lambda x:np.sqrt(np.mean(x**2))+1e-9; level=lambda x,db:x/rms(x)*10**(db/20); flt=lambda x,k,f,o=2:sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0); tt=lambda d:np.arange(int(d*SR))/SR; nz=lambda t:rng.normal(size=len(t))
def thud(): t=tt(.14); return np.sin(2*np.pi*135*t*(1-.8*t))*np.exp(-t*40)+.25*flt(nz(t),"low",1800)*np.exp(-t*90)
def tick(): t=tt(.06); return (np.sin(2*np.pi*2400*t)+.5*np.sin(2*np.pi*3700*t))*np.exp(-t*110)
def pop(): t=tt(.12); return np.sin(2*np.pi*(520*t+2200*t*t))*np.exp(-t*36)*np.minimum(1,t/.003)
def bell(): t=tt(.9); return (np.sin(2*np.pi*1318*t)+.35*np.sin(2*np.pi*2650*t))*np.exp(-t*5)*np.minimum(1,t/.004)
def paper(): t=tt(.28); return flt(nz(t),"band",[1400,6500])*np.interp(t,np.linspace(0,.28,9),[0,1,.3,.8,.2,.7,.4,.3,0])
def flap(): t=tt(.5); return flt(nz(t),"band",[180,1500])*np.abs(np.sin(np.pi*4*t/.5))**3*(1-t/.5)
def twang(): t=tt(.35); return np.sin(2*np.pi*(420*t+260*t*t))*np.exp(-t*16)+.5*np.sin(2*np.pi*848*t)*np.exp(-t*26)
def whoosh(): t=tt(.55); x=nz(t); k=np.sin(np.pi*t/.55); return (flt(x,"band",[250,900])*(1-k)+flt(x,"band",[700,2600])*k)*k**2
FX=dict(thud=thud,tick=tick,pop=pop,bell=bell,paper=paper,flap=flap,twang=twang,whoosh=whoosh); v=np.zeros((N,2)); fx=np.zeros_like(v)
for n,t in c.AT.items():
    p=f"{H}/audio/lines/{n}.wav"
    if os.path.exists(p): y=load(p); i=int(t*SR); y=y[:N-i]; v[i:i+len(y)]+=y
on=np.sqrt(np.convolve(np.abs(v).max(1)**2,np.ones(2400)/2400,"same"))>.03; talk=on.any(); Vd=20*np.log10(rms(v[on])) if talk else -18.5; duck=np.convolve(on.astype(float),np.ones(int(.4*SR))/int(.4*SR),"same")[:,None]
song=load(H+"/audio/song.wav")[:N]; lit=np.abs(song).max(1)>.01; bed=song/(rms(song[lit]) if lit.any() else 1)*10**((Vd-M)/20)*10**((4-6*duck)/20)      # a little up where nobody speaks, down under the words
for t,n,db,pan in story.EFFECTS(c): y=FX[n](); f=int(.02*SR); y[-f:]*=np.linspace(1,0,f); y=level(np.repeat(y[:,None],2,1),Vd+db)*[1-max(0,pan),1+min(0,pan)]; i=max(0,int(t*SR)); y=y[:max(0,N-i)]; fx[i:i+len(y)]+=y
y=v+bed+fx; y*=np.minimum(1,np.minimum(T/.03,(c.END-T)/.4)).clip(0)[:,None]
def ln(e): return ["ffmpeg","-v","info","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af",e]
def meas(raw): r=subprocess.run(ln("loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json")+["-f","null","-"],input=raw,capture_output=True).stderr.decode(); return json.loads(r[r.rindex("{"):r.rindex("}")+1])
raw=y.astype(np.float32).tobytes(); g=-14-float(meas(raw)["input_i"]); subprocess.run(ln(f"volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=disabled")+["-ar",str(SR),H+"/audio/mix.wav"],input=raw,capture_output=True,check=True); j=meas(load(H+"/audio/mix.wav").astype(np.float32).tobytes())
print("mix",round(c.END,2),"s;",j["input_i"],"LUFS, peak",j["input_tp"],"dB","" if talk else "(no voices recorded yet)")
if talk: print("each line above music and effects, dB:",{n:round(float(20*np.log10(rms(v[int(t*SR):int(c.Z(n)*SR)])/rms((bed+fx)[int(t*SR):int(c.Z(n)*SR)]))),1) for n,t in c.AT.items()})
