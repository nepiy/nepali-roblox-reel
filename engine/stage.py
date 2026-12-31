"""The stage: posing helpers, camera moves and the render loop.  animate.py imports this, defines one function per shot, and calls run().
Shot functions are called as f(t, d): t = seconds into the shot, d = its length.  P[letter] = a character, X[name] = a prop.
Frames: blender -b -P animate.py -- <out folder> <light>     (reel.py calls this for you)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from scenery import *
import shapes as _sh,inspect,clock,gait
from mathutils import Matrix,Euler
from clock import START,DUR,SHOTS,AT,LEN,LIGHT,END,STOP,LAST,W as word,Z as line_end,loud
from hairmove import Hair,Tail,blink
FPS=30; P={}; X={}; ON=set(); FREE_=[]; NOW=SHOTS[0][0]; TT=0.0; R_=math.radians; CAST.clear()
def lerp(a,b,k): return a+(b-a)*k
def mix(a,b,k): return V(a).lerp(V(b),k)
def rise(t,a,d=.3): return ease((t-a)/d)                      # 0 before a, 1 after a+d
def bump(t,a,d): return sin(pi*max(0,min(1,(t-a)/d)))         # up and back down
def at(n,i=None): return (AT[n] if i is None else word(n,i))-START[NOW]
def rel(T): return T-START[NOW]
def toward(x,y,tx,ty,j=0): return math.degrees(math.atan2(tx-x,-(ty-y)))+j
def up(): bpy.context.view_layer.update()
def cam(p,q,lens,roll=0):
    c=bpy.context.scene.camera; p,q=V(p),V(q); c.location=p; r=(q-p).to_track_quat("-Z","Y"); c.rotation_euler=(r@Euler((0,0,R_(roll))).to_quaternion()).to_euler(); c.data.lens=lens; c.data.dof.focus_distance=min((q-p).length,16)
def push(p,q,lens,t,d,k=.06,side=0,roll=0):
    """Camera that keeps easing in on what it looks at."""
    p,q=V(p),V(q); u=ease(t/d)*.5+.5*min(1,t/d); r=(q-p).cross(V((0,0,1))).normalized(); cam(p+(q-p)*k*u+r*side*u,q,lens,roll)
def add(J,j,x=0,y=0,z=0): r=J[j].rotation_euler; r.x+=R_(x); r.y+=R_(y); r.z+=R_(z)
def who(n): ON.add(n); return P[n]
def place(n,x,y,z=0,yaw=0,face="neutral"): J=who(n); put(J,x,y,z,yaw); J["want"]=face; return J
def sit_(n,x,y,top,yaw=0,face="neutral"): J=who(n); seated(J,x,y,top,yaw); J["want"]=face; return J
def expr(J,e): J["want"]=e if e in J["faces"] else "neutral"
def head(J,x=0,z=0,y=0): add(J,"head",x,y,z)      # x>0 looks down, z>0 turns towards +x of the body
def nod(J,t,a,n=2,amp=11,f=2.2): u=(t-a)*f; head(J,amp*max(0,sin(u*2*pi)) if 0<u<n else 0)
def walk(n,path,t,z=0,face="neutral",**k):
    """Real steps: path(t) -> (x, y, yaw). Each foot stays where it lands while the body moves over it."""
    x,y,a=path(t)[:3]; J=place(n,x,y,z,a,face); gait.walk(J,path,t,**{**dict(tau=.44,beta=.61,lift=.26,arm=15,lean=2,z=z),**k}); return J
def step_(J,ph,legs,arms_,lean=0,bob=.10):
    a=sin(ph); add(J,"hipL",legs*a); add(J,"hipR",-legs*a); add(J,"kneeL",max(0,-cos(ph))*legs*1.1); add(J,"kneeR",max(0,cos(ph))*legs*1.1); add(J,"shoulderL",-arms_*a); add(J,"shoulderR",arms_*a); add(J,"elbowL",-arms_*.5); add(J,"elbowR",-arms_*.5)
    J["body"].location.z+=bob*abs(cos(ph))-bob*.6; add(J,"body",lean,0,3*a); add(J,"head",-lean*.6,0,-3*a)
O=(0,0,0); REST=(O,O); GRIP=((50,20,58),(50,20,58)); PINCH=((88,14,34),(46,30,62)); HEART=((74,48,24),(20,10,10)); COVER=((112,4,26),(112,4,26)); CHEER=((158,-34,6),(158,-34,6))
def arms(J,p,k=1):
    for S,q,(r,w,e) in (("R",-1,p[0]),("L",1,p[1])): f=max(0,min(1,(r-120)/30)); add(J,"shoulder"+S,-r*k,q*w*1.1*f*k,q*w*(1-f)*k); add(J,"elbow"+S,-e*k)
def sign(J,t,keys,move=.20):
    """keys: [(time, pose)...]; the arms travel to each pose in `move` seconds with a small settle, and rest there."""
    cur=REST
    for a,p in keys:
        if t<a: break
        u=(t-a)/move; k=ease(u)+(.07*sin((u-1)*7)*math.exp(-(u-1)*3) if u>1 else 0); cur=tuple(tuple(lerp(x,y,k) for x,y in zip(c,d)) for c,d in zip(cur,p))
    arms(J,cur)
def tip_(J,S,off=(0,0,0)): up(); return J["hand"+S].matrix_world@V(off)
# ---------- props ----------
def vis(n,on=True):
    for o in [X[n]]+list(X[n].children_recursive): o.hide_render=not on
    return X[n]
def hold(n,J,S=None,off=(0,-.15,-.10)):
    """Keep prop n in hand S ("L"/"R"), or between both hands."""
    up(); o=vis(n); q=J["root"].rotation_euler.z; h=[J["hand"+s].matrix_world.translation for s in (S or "LR")]; o.location=sum(h,V((0,0,0)))/len(h)+Matrix.Rotation(q,3,"Z")@V(off); o.rotation_euler=(0,0,q); return o
# ---------- building ----------
_src=inspect.getsource(_sh.block).replace("def block(","def lean(").replace("N=64; A=6;","small=max(w,d)<2.6 and r<.14; N,A=(32,3) if small else (64,6);"); assert "small" in _src; exec(_src,_sh.__dict__)
def scenery(build):
    """Small pieces of scenery get a quarter of the polygons (people keep all of theirs): same picture, far less memory."""
    M=[m for m in list(sys.modules.values()) if getattr(m,"block",None) is _sh.block]; old=_sh.block
    for m in M: m.block=_sh.lean
    try: return build()
    finally:
        for m in M: m.block=old
def join_static():
    """Scenery that never moves becomes one mesh; anything a shot moves stays apart."""
    keep=set()
    for J in CAST: keep|={J["root"]}|set(J["root"].children_recursive)
    for k,v in X.items():
        if isinstance(v,bpy.types.Object): keep|={v}|set(v.children_recursive)
    st=[o for o in bpy.data.objects if o.type=="MESH" and o not in keep and not o.modifiers and not o.children and o.parent is None and not o.hide_render and not o.name.startswith(("leaves","grass","himal","hill","water","pic","sun disc"))]
    for o in st: o.data=o.data.copy() if o.data.users>1 else o.data
    with bpy.context.temp_override(active_object=st[0],selected_editable_objects=st,selected_objects=st): bpy.ops.object.join()
MOUTHS={"neutral":("neutral","talk2","talk"),"dots":("dots","talk2","talk"),"happy":("happy","smiletalk2","smiletalk"),"smug":("smug","smiletalk2","smiletalk"),"squint":("squint","annoyedtalk2","annoyedtalk"),"tired":("tired","sadtalk2","sadtalk"),"shock":("shocktalk2","shocktalk2","shocktalk")}
def face(J,n,T):
    e=J.get("want","neutral"); v=loud(n,int(T*15)/15)
    if v is not None: a=MOUTHS.get(e,(e,e+"talk2",e+"talk")); q=a[v]; q=q if q in J["faces"] else ("neutral","talk2","talk")[v]
    else: b=blink(J["name"],T); r="teary" if e.startswith("teary") else "sad" if e.startswith("sad") else ""; q=b if b and e not in ("happy","laugh","shock","dots","squint","cry") else e; q=r+b if b and r and r+b in J["faces"] else q      # sad people stay sad while they blink
    show(J,q if q in J["faces"] else "neutral")
def run(MOVE,build,cover=None):
    """build(light) puts everyone in P, props in X, builds the place and the camera."""
    a=sys.argv[sys.argv.index("--")+1:]; out,kind=os.path.abspath(a[0]),a[1]; os.makedirs(out,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(2); CAST.clear(); build(kind); [gait.ankles(J,joint) or J.__setitem__("leg",(abs(J["kneeL"].location.z)+abs(J["ankleL"].location.z))*J["hipL"].scale.z*J["root"].scale.z) for J in CAST]; expressions(); [mood(J,"neutral") for J in CAST]; join_static(); env=os.environ.get
    if set(MOVE)!=set(START): raise SystemExit(f"Shots in story.py and animate.py differ: {set(MOVE)^set(START)}")
    sc=bpy.context.scene; vl=bpy.context.view_layer; vl.update(); PROPS=[k for k,v in X.items() if isinstance(v,bpy.types.Object)]
    mov=[o for J in P.values() for o in [J["root"]]+[v for v in J.values() if isinstance(v,bpy.types.Object)]]+[X[k] for k in PROPS]+FREE_; rest=[(o,o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for o in mov]; HA={}
    for k,J in P.items():
        names=[o.name for o in J["head"].children_recursive if o.type=="MESH"]
        if any(n.startswith("tail") for n in names): HA[k]=Tail(J)
        elif any(n.startswith("hair") for n in names): HA[k]=Hair(J,J.get("long",False),J.get("bounce",.8))
    for h in HA.values(): h.rel=h.rest_rel=h.J["body"].matrix_world.inverted()@h.o.matrix_world
    def pose(s,t,f=None):
        global NOW,TT; NOW=s; ON.clear(); [J.pop(q,0) for J in P.values() for q in ("walk","plants","rising")]; T=TT=START[s]+t
        for o,l,r,k in rest: o.location=l; o.rotation_euler=r; o.scale=k
        for k in PROPS: vis(k,False)
        (f or MOVE[s])(max(0,t),DUR[s])
        for i,(k,J) in enumerate(P.items()):
            if k not in ON: J["root"].location=(400,400,-50)
            else: J["body"].location.z+=.018*sin(T*2.4+i)*(T<STOP); h=J["head"].rotation_euler; h.z=max(-1.2,min(1.2,h.z)); gait.settle(J,t)      # feet on the ground, necks inside human limits
        vl.update()
    sc.eevee.taa_render_samples=24; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95; sc.render.resolution_x,sc.render.resolution_y=1080,1920
    if env("COVER"):
        s=env("COVER"); t=float(env("AT",".5"))*DUR[s]; sc.eevee.taa_render_samples=64
        for i in range(8):
            pose(s,t,cover); [h.step(1/FPS,i==0 or n not in ON) for n,h in HA.items()]
        [h.apply(-1) for n,h in HA.items() if n in ON]; [show(P[n],P[n]["want"] if P[n].get("want") in P[n]["faces"] else "neutral") for n in ON]; sc.render.filepath=out+"/cover_raw.jpg"; bpy.ops.render.render(write_still=True); print("done",kind,1); return
    mine=[s for s in START if LIGHT[s]==kind]; frames=[(round(START[s]*FPS)+f,s,f/FPS) for s in mine for f in range(round(DUR[s]*FPS))]; k,m=map(int,env("PART","0/1").split("/")); test,fr,only=env("TEST"),env("FRAMES"),env("SHOTS"); scale=float(env("SCALE","1")); sc.render.resolution_percentage=round(scale*100)
    if scale<.5: sc.eevee.taa_render_samples=8      # a draft: small and quick
    if test: sc.eevee.taa_render_samples=12; want=[round(START[s]*FPS)+min(round(DUR[s]*FPS)-1,int(DUR[s]*FPS*float(u))) for s in mine if not only or s in only.split(",") for u in env("AT",".12,.5,.92").split(",")][k::m]
    elif fr: q={f for f,_,_ in frames}; want=[f for f in map(int,fr.split(",")) if f in q][k::m]
    else: want=[f for i in range(0,len(frames),40) if (i//40)%m==k for f,_,_ in frames[i:i+40]]; want=[f for f in want if not (f>LAST or os.path.exists(f"{out}/{f:05d}.jpg") and os.path.getsize(f"{out}/{f:05d}.jpg"))][:int(env("MOST","110"))]      # a fresh Blender every 110 frames keeps memory flat
    want_=set(want); need={s for f,s,_ in frames if f in want_}; REC={}
    for s in mine:      # hair, in order, only as far as this Blender needs
        if s not in need: continue
        z=round(START[s]*FPS); mw=sorted(f-z for f,q,_ in frames if q==s and f in want_); runs=[range(f-6,f+1) for f in mw] if (test or fr) else [range(-12,mw[-1]+1)]
        for f,first in ((f,R[0]) for R in runs for f in R):
            pose(s,f/FPS)
            for n,h in HA.items():
                h.step(1/FPS,f==first or n not in ON); r=h.rec.pop()
                if f>=0 and z+f in want_: REC[(n,z+f)]=r
    for f,s,t in [q for q in frames if q[0] in want_]:
        pose(s,t); T=f/FPS
        for n,h in HA.items():
            if n in ON: h.rec=[REC[(n,f)]]; h.apply(0)
        for n in ON: face(P[n],n,T)
        tmp=f"{out}/{f:05d}.{os.getpid()}.jpg"; sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); os.replace(tmp,f"{out}/{f:05d}.jpg")
    print("done",kind,len(want))
