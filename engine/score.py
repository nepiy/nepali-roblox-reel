"""Original music, made note by note in code, so it needs no licence: soft nylon guitar with a hand drum in 6/8.  python score.py -> audio/song.wav
story.py decides where it plays (MUSIC) and where it stops dead (STOPS).  Change PROG and TUNE for a new song."""
import os,subprocess,numpy as np,clock as c,story
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
SR=48000; E=.235; N=int((c.END+1)*SR); rng=np.random.default_rng(10)
CH=dict(C=(48,55,60,64,67),Am=(45,57,60,64,69),F=(41,53,57,60,65),G=(43,55,59,62,67),Em=(40,55,59,64,67))
PROG=["C","Em","F","G","Am","F","G","C"]
TUNE=[(67,0,72,76,0,0),(71,0,67,0,0,0),(69,0,72,77,0,76),(74,0,0,71,0,0),(72,0,76,81,0,79),(77,0,76,72,0,0),(74,0,71,67,0,71),(72,0,0,0,0,0)]      # eighth notes, 0 = let it ring
PICK=(0,2,3,4,3,2); DRUM=((0,1,.9),(2,0,.45),(3,0,.7),(4,1,.5),(5,0,.35))
hz=lambda m:440*2**((m-69)/12)
def pluck(m,dur,v=1.0,soft=.5):
    """One nylon string: a burst of filtered noise going round a damped loop."""
    f=hz(m); n=int(dur*SR); w=float(np.clip(.5-(m-52)*.014,.10,.5)); per=SR/f-w; L=int(per); fr=per-L; x=np.zeros(n); b=rng.uniform(-1,1,L); a=soft+.32*(1-v); b=lfilter([1-a],[1,-a],b); b=lfilter([1-a],[1,-a],b); b-=b.mean(); x[:L]=b[:min(L,n)]; p=int(L*.17); y=x.copy(); y[p:]-=.8*x[:-p]
    g=10**(-3/(f*np.interp(m,[40,60,80],[3.6,4.0,3.2]))); den=np.zeros(L+3); den[0]=1; k=np.convolve([1-w,w],[1-fr,fr])*g; den[L:L+3]-=k[:3]; y=lfilter([1],den,y); y/=np.abs(y).max()+1e-9; r=int(.03*SR); y[-r:]*=np.linspace(1,0,r); return y*v
def drum(low,v):
    n=int((.30 if low else .14)*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*(88*t+1.6*(1-np.exp(-t*30))))*np.exp(-t*13) if low else np.sin(2*np.pi*330*t)*np.exp(-t*38)+.18*sosfilt(butter(2,[500,2600],"band",fs=SR,output="sos"),rng.normal(size=n))*np.exp(-t*70); return y*np.minimum(1,t/.002)*v
def into(x,t,y): i=max(0,int(t*SR)); y=y[:max(0,N-i)]; x[i:i+len(y)]+=y
gtr=np.zeros(N); drm=np.zeros(N); DEAD=sorted(story.STOPS(c)); off=0
for a,b,p,m,d,slow in story.MUSIC(c):
    for q in DEAD: b=q if a<q<b else b
    x=np.zeros(N); z=np.zeros(N); e=E*slow; k=0
    while a+k*e<b-.10:
        t=a+k*e+rng.normal(0,.003); bar=off+k//6; q=k%6; ch=CH[PROG[bar%8]]; into(x,t,pluck(ch[PICK[q]],2.0 if q else 2.6,p*(1.15 if q==0 else .72 if q!=3 else .85)*rng.uniform(.92,1.05),.42 if q else .55))
        if m and TUNE[bar%8][q]: into(x,t+.005,pluck(TUNE[bar%8][q],1.8,m*rng.uniform(.93,1.05),.30))
        if d: [into(z,t,drum(low,v*d*rng.uniform(.9,1.08))) for s,low,v in DRUM if s==q]
        k+=1
    j=min(N,int(b*SR)); f=int((.05 if b in DEAD else .5)*SR); n=min(f,N-j)
    for y in (x,z): y[j:j+n]*=np.linspace(1,0,f)[:n]**1.5; y[j+n:]=0
    gtr+=x; drm+=z; off+=k//6
def room(x,wet=.15,sec=1.2):
    n=int(sec*SR); t=np.arange(n)/SR; out=[]
    for _ in range(2): h=rng.normal(size=n)*np.exp(-t*4.6); h=sosfilt(butter(2,[250,4200],"band",fs=SR,output="sos"),h); h/=np.sqrt((h**2).sum()); out.append(x+wet*fftconvolve(x,h)[:len(x)])
    return np.stack(out,1)
g=sosfilt(butter(2,5200,"low",fs=SR,output="sos"),gtr+sum(k*sosfilt(butter(1,[f/(1+.5/q),f*(1+.5/q)],"band",fs=SR,output="sos"),gtr) for f,q,k in ((105,3.0,.9),(215,3.5,.7),(420,3.0,.35)))); song=room(g/(np.abs(g).max()+1e-9)+.42*drm/(np.abs(drm).max()+1e-9))
for d in DEAD: nxt=min([q[0] for q in story.MUSIC(c) if q[0]>d]+[c.END]); i=int((d+.03)*SR); j=int(nxt*SR); f=min(int(.22*SR),max(1,j-i)); song[i:i+f]*=np.linspace(1,0,f)[:,None]; song[i+f:j]=0      # the echo stops as well
os.makedirs(c.HERE+"/audio",exist_ok=True); song=song/(np.abs(song).max()+1e-9)*.7; subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-",c.HERE+"/audio/song.wav"],input=song.astype(np.float32).tobytes(),check=True); print("song",round(N/SR,1),"s")
