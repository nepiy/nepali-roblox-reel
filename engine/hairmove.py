"""Hair and ponytails that move, and natural blinks."""
import math,random,numpy as np
import bpy
from mathutils import Vector as V
N=8; FPS=30; _cache={}
class Hair:
    def __init__(s,J,long=False,amp=1.0):
        s.J=J; s.long=long; s.amp=amp; s.o=next(o for o in J["head"].children_recursive if o.name.startswith("hair") and o.type=="MESH"); me=s.o.data; n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get("co",a); s.P=a.reshape(-1,3); s.rec=[]
        P=s.P; az=np.arctan2(P[:,0],-P[:,1])/(2*math.pi)*N%N; s.i=az.astype(int)%N; s.f=(az-np.floor(az))[:,None]; z1=P[:,2].min(); z0=.05 if long else 0
        if long: u=np.clip((z0-P[:,2])/(z0-z1),0,1); s.wm=(4*u*(1-u)*np.where(u<.5,1,1))[:,None]; s.wt=np.where(u<.5,0,(2*u-1)**1.0*1)[:,None]; s.wm=np.where(u<.5,np.sin(u*math.pi/1)**1.5,1-(2*u-1))[:,None]; s.rows=((z0+z1)/2,z1)
        else:
            bpy.context.view_layer.update(); sk=next(o for o in J["head"].children_recursive if o.name.startswith("headmesh") and o.type=="MESH"); T=s.o.matrix_world.inverted()@sk.matrix_world; b=np.array([T@v.co for v in sk.data.vertices]); m=np.abs(b).max(0); r=np.linalg.norm(P/m,axis=1); u=np.clip((r-1.10)/.30,0,1); s.wm=(u**1.3)[:,None]; s.wt=np.zeros_like(s.wm); s.rows=(P[:,2].max()*.8,P[:,2].max())
        R=np.abs(P[:,:2]).max(0)*.85; s.C=[[V((math.sin(k/N*2*math.pi)*R[0],-math.cos(k/N*2*math.pi)*R[1],z)) for k in range(N)] for z in s.rows]
        s.K=((90,7.5),(42,5.2)) if long else ((420,16),(420,16)); s.follow=(.45,.75) if long else (0,0); s.X=None
    def targets(s):
        """Where each control point wants to be: part rigid with the head, part hanging from the body."""
        H=s.o.matrix_world; B=s.J["body"].matrix_world
        if s.X is None: s.rel=s.rest_rel if hasattr(s,"rest_rel") else B.inverted()@H
        G=B@s.rel; return [[(H@c)*(1-w)+(G@c)*w for c in row] for row,w in zip(s.C,s.follow)]
    def step(s,dt,cut=False):
        T=s.targets()
        if s.X is None or cut: s.X=[[p.copy() for p in r] for r in T]; s.Vv=[[V((0,0,0)) for _ in r] for r in T]
        n=6; h=dt/n
        for r in range(2):
            k,c=s.K[r]
            for j in range(N):
                for _ in range(n): s.Vv[r][j]+=((T[r][j]-s.X[r][j])*k-s.Vv[r][j]*c*2)*h; s.X[r][j]+=s.Vv[r][j]*h
        Hi=s.o.matrix_world.inverted().to_3x3(); H=s.o.matrix_world; lim=(.35,.62) if s.long else (.10,.10); D=np.zeros((2,N,3),np.float32)
        for r in range(2):
            for j in range(N): d=Hi@(s.X[r][j]-H@s.C[r][j])*s.amp; q=d.length; D[r,j]=d*(lim[r]*math.tanh(q/lim[r])/q if q>1e-6 else 1)
        s.rec.append(D)
    def apply(s,k):
        D=s.rec[k]; g=lambda r:D[r][s.i]*(1-s.f)+D[r][(s.i+1)%N]*s.f; P=s.P+g(0)*s.wm+g(1)*s.wt; s.o.data.vertices.foreach_set("co",P.astype(np.float32).ravel()); s.o.data.update()
class Tail:
    """A ponytail (mesh named tail...): the tip hangs from a soft spring and swings after her head."""
    def __init__(s,J): s.J=J; s.o=next(o for o in J["head"].children_recursive if o.name.startswith("tail") and o.type=="MESH"); a=np.empty(len(s.o.data.vertices)*3,np.float32); s.o.data.vertices.foreach_get("co",a); s.P=a.reshape(-1,3); z=s.P[:,2]; s.w=np.clip((z.max()-.12*np.ptp(z)-z)/(.88*np.ptp(z)),0,1)[:,None]**1.4; s.c=V(s.P[z<np.percentile(z,8)].mean(0).tolist()); s.X=None; s.rec=[]
    def step(s,dt,cut=False):
        H=s.o.matrix_world; B=s.J["body"].matrix_world; T=(H@s.c)*.45+(B@s.rel@s.c)*.55; n=6; h=dt/n
        if s.X is None or cut: s.X=T.copy(); s.v=V((0,0,0))
        for _ in range(n): s.v+=((T-s.X)*70-s.v*8.5)*h; s.X+=s.v*h
        d=H.inverted().to_3x3()@(s.X-H@s.c); q=d.length; m=.30*(s.P[:,2].max()-s.P[:,2].min()); s.rec.append(np.array(d*(m*math.tanh(q/m)/q if q>1e-6 else 1),np.float32))
    def apply(s,k): s.o.data.vertices.foreach_set("co",(s.P+s.rec[k]*s.w).astype(np.float32).ravel()); s.o.data.update()
def _times(name,length=120.0):
    if name in _cache: return _cache[name]
    r=random.Random(sum(map(ord,name))*31); t=r.uniform(.4,2.0); out=[]
    while t<length:
        out.append(t)
        if r.random()<.15: out.append(t+.28)      # double blink
        t+=r.uniform(2.2,4.8)
    _cache[name]=out; return out
def blink(name,T):
    for t0 in _times(name):
        f=int(round((T-t0)*FPS))
        if 0<=f<4: return ("half","blink","blink","half")[f]
        if t0>T: break
    return None
