"""Real steps.  Feet are planted in the world and legs bend to reach them, so nobody slides, floats or sinks.
ankles(J) once per person; walk(J,path,t,...) in a shot; settle(J) after every pose (stage.py does it)."""
import math; from mathutils import Vector as V,Matrix,Euler
sin,cos,pi=math.sin,math.cos,math.pi; clamp=lambda x,a=0,b=1:max(a,min(b,x)); sm=lambda x:(lambda u:u*u*(3-2*u))(clamp(x))
SHOES=("shoe","toe","sole","lace","shaft","heel","sock","strap","tongue","boot"); H=.17      # the ankle sits this far above the end of the shin
def ankles(J,joint):
    """Give both feet a joint of their own at the ankle, and note how the person stands."""
    for S in "LR":
        k=J["knee"+S]; L=[o for o in k.children if o.name.startswith(SHOES)]; z=-abs(k.location.z)+H; a=J["ankle"+S]=joint("ankle"+S,k,(0,0,z))
        for o in L: o.parent=a; o.location.z-=z
    r=J["root"]; b=J["body"].location; J["stand"]={S:foot_(J,S) for S in "LR"}
def foot_(J,S):
    """Ankle position in the person's own space, from the pose the joints have now."""
    return (J["body"].matrix_basis@J["hip"+S].matrix_basis@J["knee"+S].matrix_basis@V(J["ankle"+S].location))
def neutral(J,S,x,y,z,yaw):
    s=J["root"].scale; q=J["stand"][S]; r=math.radians(yaw); a,b=q.x*s.x,q.y*s.y; return V((x+a*cos(r)-b*sin(r),y+a*sin(r)+b*cos(r),z+q.z*s.z))
def feet(J,W,t):
    """Where both ankles are at time t of a walk: planted, or swinging to the next place."""
    out={}; C=2*W["tau"]; sw=C*(1-W["beta"]); p=W["path"]
    for S,off in (("L",0),("R",W["tau"])):
        n=math.floor((t-W["t0"]-off)/C); a=W["t0"]+off+n*C; g=lambda k:(lambda q:(neutral(J,S,q[0],q[1],q[3] if len(q)>3 else W["z"],q[2]),q[2]))(p(W["t0"]+off+k*C+sw+(C-sw)*.5)); A,ya=g(n-1); u=max(0,(t-a)/sw)
        if u>=1 or a+sw<W["from"]: B,yb=g(n); out[S]=(B,yb,0,1.); continue
        B,yb=g(n); dy=(yb-ya+180)%360-180; e=u-sin(2*pi*u)/(2*pi)*.75; far=(B-A).length; up=max(W["least"],W["lift"]*clamp(far/1.1)); P=A.lerp(B,e); P.z+=up*sin(pi*u**.85); k=clamp(up/.35); out[S]=(P,ya+dy*e,k*(34*sin(pi*clamp(u/.55))-16*sin(pi*clamp((u-.55)/.45))),sm(1-2*u) if u<.5 else sm(2*u-1))
    return out
def walk(J,path,t,tau=.42,beta=.60,lift=.34,arm=22,lean=2,least=0,t0=-3.,z=0,start=-99,hop=0,armsk=(1,1)):
    """path(t) -> (x,y,yaw) or (x,y,yaw,ground).  tau: seconds from one foot to the other; beta: share of the time a foot stays down (under .5 is a run)."""
    W=J["walk"]=dict(t=t,path=path,tau=tau,beta=beta,lift=lift,least=least,t0=t0-t0%(2*tau) if 0 else t0,z=z,**{"from":start}); C=2*tau; r=lambda a,j,x:setattr(J[j].rotation_euler,a,getattr(J[j].rotation_euler,a)+math.radians(x))
    q0,q1=path(t-.04),path(t+.04); v=math.hypot(q1[0]-q0[0],q1[1]-q0[1])/.08; g=1 if least else clamp(v/1.6); fw=[cos(2*pi*((t-t0-o)/C-(1-beta))) for o in (0,tau)]
    r("x","shoulderL",-arm*fw[1]*g*armsk[0]); r("x","shoulderR",-arm*fw[0]*g*armsk[1]); r("x","elbowL",-arm*(.8+.3*fw[1])*g*armsk[0]); r("x","elbowR",-arm*(.8+.3*fw[0])*g*armsk[1]); r("x","body",lean*g); r("x","head",-lean*.6*g); r("z","body",4*fw[1]*g); r("z","head",-4*fw[1]*g)
    def drop(s):      # how far the hips must come down for the standing leg to reach
        q=path(s); F=feet(J,W,s); z=0; n=.0001
        for S in "LR": P,_,_,k=F[S]; N=neutral(J,S,q[0],q[1],q[3] if len(q)>3 else W["z"],q[2]); h=math.hypot(P.x-N.x,P.y-N.y); L=J["leg"]; z+=(math.sqrt(max(.2,L*L-h*h))-L)*k; n+=k
        return z/n
    J["body"].location.z+=clamp(sum(drop(t+i*.035) for i in (-2,-1,0,1,2))/5,-.42,0)/J["root"].scale.z-.03+hop*(1+cos(2*pi*(t-t0+tau*.25)/tau))*.5*g; return J
def solve(J,S,A,yaw,pitch,again=2):
    """Turn hip and knee until the ankle is at world point A, then keep the sole at `pitch` degrees to the ground."""
    B=J["root"].matrix_basis@J["body"].matrix_basis; h,k,a=J["hip"+S],J["knee"+S],J["ankle"+S]; sc=J["root"].scale.z; tall=h.scale.z; l1=abs(k.location.z)*sc*tall; l2=abs(a.location.z)*sc*tall; Hp=B@h.location; v=B.to_3x3().normalized().inverted()@(A-Hp); d=math.hypot(v.x,v.z); L=clamp(math.hypot(d,v.y),abs(l1-l2)+.05,l1+l2-.002); al=math.atan2(-v.y,d)
    hx=-(al+math.acos(clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1))); kx=pi-math.acos(clamp((l1*l1+l2*l2-L*L)/(2*l1*l2),-1,1)); hy=math.atan2(-v.x,-v.z); X=[hx,hy,kx]
    f=lambda X:B@Matrix.LocRotScale(h.location,Euler((X[0],X[1],0)),h.scale)@Matrix.LocRotScale(k.location,Euler((X[2],0,0)),k.scale)
    def e(X): return f(X)@a.location-A
    for _ in range(4):
        c=e(X)
        if c.length<.004: break
        M=Matrix([(e([x+(.01 if i==j else 0) for j,x in enumerate(X)])-c)/.01 for i in range(3)]).transposed(); N=M.transposed()@M; [N[i].__setitem__(i,N[i][i]+.02) for i in range(3)]; D=N.inverted()@(M.transposed()@c); X=[x-clamp(q,-.4,.4) for x,q in zip(X,D)]; X[2]=max(.0,X[2])
    h.rotation_euler=(X[0],X[1],0); k.rotation_euler=(X[2],0,0); K=f(X).to_3x3().normalized(); a.rotation_euler=(K.inverted()@(Euler((0,0,math.radians(yaw))).to_matrix()@Euler((math.radians(pitch),0,0)).to_matrix())).to_euler()
    if again and pitch==0 and abs(tall-1)>.02:      # long legs are stretched bones: check where the sole itself ends up
        o=(f(X)@Matrix.LocRotScale(a.location,a.rotation_euler,a.scale)@V((0,0,-J["stand"][S].z/tall))).z-(A.z-J["stand"][S].z*sc)
        if abs(o)>.01: return solve(J,S,A-V((0,0,o)),yaw,pitch,again-1)
    return (f(X)@a.location-A).length
def lower(J,Q):
    """Bring the hips down (never up) until both feet can be reached."""
    B=J["root"].matrix_basis@J["body"].matrix_basis; L=J["leg"]; x=0
    for S in Q: h=B@J["hip"+S].location; A=Q[S][0]; g=math.hypot(h.x-A.x,h.y-A.y); x=max(x,h.z-A.z-math.sqrt(max(.1,L*L*.99-g*g)))
    J["body"].location.z-=x/J["root"].scale.z
def settle(J,t):
    """Put the feet down: where the walk has them, where the shot planted them, or right under someone who stands."""
    W=J.pop("walk",None); Q=J.pop("plants",None); r=J["root"]; yaw=math.degrees(r.rotation_euler.z)
    if W: [solve(J,S,*q[:3]) for S,q in feet(J,W,W["t"]).items()]; return
    if Q: J.pop("rising",0) and lower(J,Q); [solve(J,S,*Q[S]) for S in Q]; return
    if any(abs(J["hip"+S].rotation_euler.x)>1.2 for S in "LR"): return      # sitting
    J["body"].location.z-=.03; l=r.location
    for S in "LR":
        if abs(J["hip"+S].rotation_euler.x)<.02: solve(J,S,neutral(J,S,l.x,l.y,l.z,yaw),yaw,0)
def plants(J,out,side=0):
    """Stand with the feet apart: out/side = {"L": .., "R": ..} ahead of and beside where they would stand."""
    r=J["root"]; yaw=math.degrees(r.rotation_euler.z); y=r.rotation_euler.z; J["plants"]={S:(neutral(J,S,r.location.x+sin(y)*out[S],r.location.y-cos(y)*out[S],r.location.z,yaw),yaw,0) for S in "LR"}
