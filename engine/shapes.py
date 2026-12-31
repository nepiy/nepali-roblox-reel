"""Building blocks for people: rounded shapes, bodies, painted clothes, hair guides, faces and poses.  Used inside Blender."""
import bpy,math,os,sys,glob,random,numpy as np
from mathutils import Vector as V
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+"/tex"; sys.path.insert(0,HERE); import hair as HR
C=sys.modules[__name__]; A=HR.A; CAST=[]      # CAST: every character built, in order
T=(1.9,.95,1.9); AW=.92; AL=1.9; LL=1.9; HEAD=(1.28,1.28,1.22); EDGE=dict(r=.06,n=14); RE,RP=2.0,3.4      # torso, arm width and length, leg length, head, edges, head roundness
def mat(name, col, rough=.6, tex=None, emit=0, tile=1):
    key=f"{name}{col}{tex}"
    if key in bpy.data.materials: return bpy.data.materials[key]
    m=bpy.data.materials.new(key); m.use_nodes=True; nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    c=[((int(col[i:i+2],16)/255+.055)/1.055)**2.4 if int(col[i:i+2],16)>10 else int(col[i:i+2],16)/3295 for i in (0,2,4)]+[1]
    b.inputs["Base Color"].default_value=c; b.inputs["Roughness"].default_value=rough
    if emit: b.inputs["Emission Color"].default_value=c; b.inputs["Emission Strength"].default_value=emit
    if tex:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(f"{TEX}/{tex}.png",check_existing=True)
        if tex.startswith("face"):   # face art over skin, front half only (back UVs sit outside the image)
            t.extension="CLIP"; x=nt.nodes.new("ShaderNodeMix"); x.data_type="RGBA"
            x.inputs[6].default_value=c
            nt.links.new(t.outputs["Alpha"],x.inputs[0]); nt.links.new(t.outputs["Color"],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs["Base Color"])
        else: nt.links.new(t.outputs["Color"],b.inputs["Base Color"])
    return m
def mesh(name, verts, faces, m, parent, loc=(0,0,0), rot=(0,0,0), uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(m)
    me.polygons.foreach_set("use_smooth",[len(f)==4 for f in faces])
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for i in p.loop_indices: l.data[i].uv=uv(me.vertices[me.loops[i].vertex_index].co,p)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    o.parent=parent; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; return o
def block(name, size, m, parent, loc=(0,0,0), r=.08, n=9, top=1, rot=(0,0,0), face=False, tile=0):
    """Rounded superellipse box centred on loc. n: 2=cylinder .. 9=box. top: width of top vs bottom."""
    w,d,h=size; r=min(r,h/2-.001,w/2-.001,d/2-.001); N=64; A=6; rings=[]
    for end in (-1,1):
        for k in (range(A+1) if end<0 else range(A,-1,-1)):
            a=k/A*math.pi/2; rings.append((end*(h/2-r*(1-math.cos(a))), r*(1-math.sin(a))))
    vs=[]
    for z,ins in rings:
        s=1+(top-1)*(z/h+.5)
        for i in range(N):
            t=2*math.pi*i/N; c,q=math.cos(t),math.sin(t)
            vs.append((math.copysign(abs(c)**(2/n),c)*(w/2*s-ins), math.copysign(abs(q)**(2/n),q)*(d/2*s-ins), z))
    R=len(rings); fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(R-1) for i in range(N)]
    fs+=[tuple(range(N-1,-1,-1)),tuple((R-1)*N+i for i in range(N))]
    uv=None
    if face: uv=lambda c,p:(c.x/w/1.18+.5,(c.z/h+.08)/1.18+.42) if p.center.y<0 else (5,5)
    if tile: uv=lambda c,p:((c.x+c.y)*tile,c.z*tile)
    return mesh(name,vs,fs,m,parent,loc,rot,uv)
def joint(name,parent,loc):
    o=bpy.data.objects.new(name,None); o.empty_display_size=.1; bpy.context.collection.objects.link(o); o.parent=parent; o.location=loc; return o
def on_head(v,lift=0):
    """Push any direction out to the head surface (head units)."""
    x,y,z=v; e=2.3; h=(abs(x)**e+abs(y)**e)**(1/e); r=(h**5+abs(z)**5)**(-1/5); return V(v)*r*.5*(1.07+lift)
def studio(cam,target,lens,res,bg="9CCBE0"):
    sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform="Standard"
    e=sc.eevee; e.taa_render_samples=64; e.use_raytracing=True
    g=mat("floor",bg,.9); bpy.ops.mesh.primitive_plane_add(size=2000); bpy.context.object.data.materials.append(g)
    sc.world=sc.world or bpy.data.worlds.new("W"); sc.world.use_nodes=True; b=next(n for n in sc.world.node_tree.nodes if n.type=="BACKGROUND"); b.inputs[0].default_value=(.80,.90,.95,1); b.inputs[1].default_value=.75
    for kind,en,rot,col,ang in (("SUN",2.2,(48,0,-32),(1,.93,.82),.12),("SUN",.9,(60,0,140),(.75,.88,1),.3)):
        l=bpy.data.lights.new("l",kind); l.energy=en; l.color=col; l.angle=ang; o=bpy.data.objects.new("l",l); bpy.context.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in rot]
    c=bpy.data.cameras.new("c"); c.lens=lens; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=cam; o.rotation_euler=(V(target)-V(cam)).to_track_quat("-Z","Y").to_euler(); sc.camera=o
def smooth(o): o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o

def build(name,x=0,face=None,skin="D9A06F",top="E0A22E",pants="2F4468",shoe="3B6FB5",glasses=None,scale=1,yaw=0):
    """The plain base body: every part hangs on a joint (body, head, shoulderL/R, elbowL/R, hipL/R, kneeL/R), so one pose fits everyone."""
    tw,td,th=T; aw,al,ll=AW,AL,LL; hd=HEAD; k=EDGE; sk=mat("skin",skin,.55); tp=mat("top",top,.8); pt=mat("pants",pants,.85)
    J={"name":name,"skin":skin}; CAST.append(J); R=J["root"]=joint(name,None,(x,0,0)); R.scale=[scale]*3; R.rotation_euler.z=math.radians(yaw); B=J["body"]=joint("body",R,(0,0,ll+.12)); block("torso",(tw,td,th),tp,B,(0,0,th/2),**k)
    for q,S in ((-1,"L"),(1,"R")):
        sh=J["shoulder"+S]=joint("shoulder"+S,B,(q*(tw/2+aw/2+.01),0,th-aw*.35)); u=al*.78; block("upper",(aw,aw,u+aw*.35),tp,sh,(0,0,-u/2+aw*.175),**k)
        e=J["elbow"+S]=joint("elbow"+S,sh,(0,0,-u)); J["hand"+S]=block("hand",(aw*.99,.99*aw,al*.23),sk,e,(0,0,-al*.11),**k)
        lw=tw/2-.02; hp=J["hip"+S]=joint("hip"+S,B,(q*(lw/2+.01),0,0)); t=ll*.5; block("thigh",(lw,td*.95,t+.12),pt,hp,(0,0,-t/2),**k); kn=J["knee"+S]=joint("knee"+S,hp,(0,0,-t)); c=ll*.5
        block("shin",(lw*.95,td*.92,c*.9),pt,kn,(0,0,-c*.42),**k); block("shoe",(lw*1.02,td*1.28,.26),mat("shoe",shoe,.5),kn,(0,-td*.14,-c+.06),r=.11,n=4)
    hz=J["head"]=joint("head",B,(0,0,th)); w,dp,h=hd; H=joint("skull",hz,(0,0,h/2+.04)); block("neck",(w*.38,dp*.38,.3),sk,hz,(0,0,0),r=.05,n=2); J["face"]=block("headmesh",hd,mat("face",skin,.55,"face_"+(face or name+"_neutral")),H,r=.2,n=2.3,face=True)
    if glasses:
        g=mat("frame",glasses,.3)
        for q in (-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=w*.17,minor_radius=.03,major_segments=40); o=bpy.context.object; o.parent=H; o.location=(q*w*.150,-dp*.5-.03,.092*h); o.scale=(.7,.7,.75); o.rotation_euler=(math.pi/2,0,0); o.data.materials.append(g); smooth(o)
        block("bridge",(w*.04,.05,.05),g,H,(0,-dp*.5-.05,.105*h),r=.02)
    return J
def expressions():
    """Load every face painted for each character (tex/face_<name>_<look>.png), matte, ready for show()."""
    for J in CAST:
        n=J["name"]; faces(J,[os.path.basename(p)[len(f"face_{n}_"):-4] for p in glob.glob(f"{TEX}/face_{n}_*.png")],n)
        for o in [J["face"]]+list(J["faces"].values()):
            for m in o.data.materials: b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=.75; b.inputs["Coat Weight"].default_value=0; b.inputs["Specular IOR Level"].default_value=.15
def mood(J,e):
    for q in (e,"neutral"):
        if q in J["faces"]: return show(J,q)
def head(p): globals()["RP"]=p      # 2.2 = very round, 3.4 = squarer
def tex(name,rough=.85):
    """A painted garment or fabric from tex/<name>.png as a material."""
    m=bpy.data.materials.get("cloth "+name)
    if m: return m
    m=mat("cloth "+name,"FFFFFF",rough); m.name="cloth "+name; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(f"{TEX}/{name}.png",check_existing=True); t.extension="REPEAT"; nt.links.new(t.outputs["Color"],b.inputs["Base Color"]); b.inputs["Specular IOR Level"].default_value=.2; return m
X=lambda:mat("x","000000")
def bare(J): return skull(J),HR.RHead(HEAD,RP)      # the head to put hair on, and its shape as a field

def rot(J,j,x=0,y=0,z=0): J[j].rotation_euler=[math.radians(a) for a in (x,y,z)]
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def stride(J,ph,legs,arms,lean=0):
    """One walking pose. The body drops as the legs spread, so the planted foot stays on the ground."""
    a=math.sin(ph)*legs; rot(J,"hipL",a-lean); rot(J,"hipR",-a-lean)
    rot(J,"shoulderL",-math.sin(ph)*arms); rot(J,"shoulderR",math.sin(ph)*arms)
    J["body"].location.z=LL*math.cos(math.radians(a))+.12; rot(J,"body",lean,0,math.sin(ph)*5); rot(J,"head",-lean*.7,0,-math.sin(ph)*5)
def faces(J,names,who="hero"):
    """Extra copies of the head skin, one per expression; show() picks one per frame."""
    b=J["face"]; J["faces"]={}
    for n in names:
        o=b.copy(); o.data=b.data.copy(); bpy.context.collection.objects.link(o); o.data.materials[0]=mat("face",J["skin"],.55,f"face_{who}_{n}"); J["faces"][n]=o
    b.hide_render=True
def show(J,n):
    for k,o in J["faces"].items(): o.hide_render=k!=n
def put(J,x,y,z=0,yaw=None):
    J["root"].location=(x,y,z)
    if yaw is not None: J["root"].rotation_euler.z=math.radians(yaw)
def sit(J,z,yaw=None):
    J["body"].location.z=z; rot(J,"hipL",-88,0,-4); rot(J,"hipR",-88,0,4)
def shaped(f,tw=1.9,td=.95,aw=.92,head=(1.28,1.28,1.22),**k):
    """Build someone with their own shoulders, arms and head shape; leg and arm lengths stay, so every pose still fits."""
    old=C.T,C.AW,C.HEAD; C.T,C.AW,C.HEAD=(tw,td,1.9),aw,head
    try: J=f(**k)
    finally: C.T,C.AW,C.HEAD=old
    return J
def skull(J): return next(o for o in J["head"].children if o.name.startswith("skull"))
def round_on_head(v,lift=0):
    """Like on_head, but for the rounded head: push a direction out to the ovoid surface (head units)."""
    x,y,z=v; h=(abs(x)**RE+abs(y)**RE)**(1/RE); r=(h**RP+abs(z)**RP)**(-1/RP); return V(v)*r*.5*(1.07+lift)
def roundhead(J):
    """Replace the beveled-box head with a smooth ovoid; the face is projected from the front so it follows the curve."""
    old=J["face"]; H=old.parent; m=old.data.materials[0]; w,dp,h=C.HEAD; bpy.data.objects.remove(old)
    L,N=28,48; vs=[]
    for i in range(L+1):
        th=math.pi*i/L
        for j in range(N):
            ph=2*math.pi*j/N; d=V((math.sin(th)*math.sin(ph),-math.sin(th)*math.cos(ph),math.cos(th))); p=round_on_head(d)/1.07
            vs.append((p.x*w,p.y*dp,p.z*h))
    fs=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(L) for j in range(N)]
    uv=lambda c,p:(c.x/w/1.18+.5,(c.z/h+.08)/1.18+.42) if p.center.y<0 else (5,5)
    o=mesh("headmesh",vs,fs,m,H,uv=uv); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    sub=o.modifiers.new("soft","SUBSURF"); sub.levels=sub.render_levels=1; J["face"]=o
    for e in [e for e in H.children if e.name.startswith("ear")]: bpy.data.objects.remove(e)      # Roblox heads have no ears; the hair covers the sides
    return J
def rounded(f):
    """Build with the rounded head: hair is laid on the new surface while f runs, then the head mesh is swapped."""
    def g(**k):
        g0=globals()["on_head"]; c0=C.on_head; C.on_head=globals()["on_head"]=round_on_head
        try: J=f(**k)
        finally: C.on_head=c0; globals()["on_head"]=g0
        return roundhead(J)
    return g
def loft(name,rings,m,parent,n=2.3,N=40,cap=True,tile=0):
    """Smooth tube through rings (z, width, depth, y-offset): superellipse cross-sections, so it reads ovoid, not a raw cylinder."""
    vs=[]
    for z,w,d,y in rings:
        for i in range(N):
            t=2*math.pi*i/N; c,q=math.cos(t),math.sin(t); vs.append((math.copysign(abs(c)**(2/n),c)*w/2,y+math.copysign(abs(q)**(2/n),q)*d/2,z))
    R=len(rings); fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(R-1) for i in range(N)]
    if cap: fs+=[tuple(range(N-1,-1,-1)),tuple((R-1)*N+i for i in range(N))]
    o=mesh(name,vs,fs,m,parent,uv=(lambda c,p:((c.x+c.y)*tile,c.z*tile)) if tile else None); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
def claw(name,m,parent,R=.12,rx=.13,rr=.065,z=-.12):
    """Roblox-style C-claw hand: a soft open ring, thick finger arc round the back, shorter thinner thumb arc in front,
    a rounded notch between them facing forward and down. Hangs from the wrist (parent origin)."""
    A=36; M=20; vs=[]; th0,th1=262,552      # angles from the top: 90 back, 180 bottom, 270 front; the gap sits at ~225
    for k in range(A+1):
        th=math.radians(th0+(th1-th0)*k/A); u=k/A; nrm=V((0,math.sin(th),math.cos(th))); c=V((0,0,z))+nrm*R
        fat=.72+.28*min(1,u*2.2)      # thumb end (start) thinner, fingers full
        end=min(1,math.sin(math.pi*min(u,1-u)*3.2)+.35) if (u<.12 or u>.88) else 1      # round the tips off
        for j in range(M):
            a=2*math.pi*j/M; vs.append(tuple(c+V((1,0,0))*math.cos(a)*rx*fat*end+nrm*math.sin(a)*rr*fat*end))
    fs=[(k*M+j,k*M+(j+1)%M,(k+1)*M+(j+1)%M,(k+1)*M+j) for k in range(A) for j in range(M)]+[tuple(range(M-1,-1,-1)),tuple(A*M+j for j in range(M))]
    o=mesh(name,vs,fs,m,parent); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    sub=o.modifiers.new("soft","SUBSURF"); sub.levels=sub.render_levels=1; return o
def figure(J,top,skin,legs=None,shoe=None,chest=1.0,waist=.66,hip=1.04,arm=.36,tall=1.26,heel=False):
    """Stylized doll body: smooth hourglass torso, slim tapered arms, C-claw hands, beveled block legs with flat feet.
    Same joints as the old body, so every pose and face still works. chest/waist/hip are widths; arm is the shoulder thickness."""
    B=J["body"]; sk=mat("skin",skin,.55); tp=mat("top",top,.8) if top else sk; lg=mat("pants",legs,.8) if legs else sk
    keep=("lock","scalp","headmesh","ear","face","braid","band","bun","buntie","pote")
    for j in [B]+[J[x+S] for x in ("shoulder","elbow","hip","knee") for S in "LR"]:
        for o in list(j.children):
            if o.type=="MESH" and not o.name.startswith(keep): bpy.data.objects.remove(o)
    TH=1.9; w,c,h=chest,waist,hip; d=.56
    # hourglass: flat-ish hips -> cinched waist -> chest -> gently sloped narrow shoulders -> neck
    loft("torso",[(.02,h*.86,d*.9,0),(.22,h,d*1.02,0),(.5,h*.9,d*.94,0),(.82,c,d*.8,0),(1.12,w*.86,d*.9,0),(1.42,w,d*1.02,-.02),(1.66,w*.94,d*.9,0),(1.8,w*.78,d*.72,0),(1.9,w*.5,d*.5,0),(1.98,.36,.3,0),(2.06,.31,.27,0),(2.3,.3,.27,0)],tp,B,n=2.4)      # flares smoothly into the neck
    J["head"].location.z=TH+.04
    for S,q in (("L",-1),("R",1)):
        sh=J["shoulder"+S]; sh.location=(q*(w*.47),0,TH-.2); sh.rotation_euler.y=math.radians(-q*17)      # relaxed A-pose
        u=AL*.78; a=arm*.62
        loft("upper",[(.16,a*.5,a*.5,0),(.12,a*1.05,a*1.0,0),(0,a*1.22,a*1.12,0),(-u*.3,a*1.02,a*.98,0),(-u*.6,a*.84,a*.82,0),(-u-.02,a*.66,a*.64,0),(-u-.08,a*.68,a*.64,0)],sk,sh,n=2.05,N=28)      # round cap, full upper arm, smooth taper to the wrist
        loft("cap",[(-.02,0,0,0),(.06,a*1.0,a*.95,0),(.14,a*1.5,a*1.2,0),(.22,a*1.3,a*1.05,0),(.28,a*.6,a*.5,0)],sk,sh,n=2.2,N=28).location.x=-q*.1      # shoulder cap blends arm into torso
        J["hand"+S]=claw("hand",sk,J["elbow"+S],R=.15,rx=a*.8,rr=.08,z=-.16)      # 25% bigger, a little thicker, so the claw reads at full-body distance
        hp=J["hip"+S]; hp.location=(q*h*.23,0,.06); hp.scale.z=tall; t=LL*.5; cl=LL*.5
        block("thigh",(.42,.46,t+.16),lg,hp,(0,0,-t/2),r=.07,n=6)      # beveled blocks, wider than the arms
        block("shin",(.42,.46,cl+.04),lg if legs else sk,J["knee"+S],(0,0,-cl/2-.02),r=.06,n=6)      # flat-bottomed, no sculpted shoe
        if shoe and heel:      # strappy sandal: thin sole, two straps over the toes, an ankle strap and a small heel
            sm=mat("shoe",shoe,.4); kn=J["knee"+S]; z0=-cl-.02
            block("sole",(.46,.58,.07),sm,kn,(0,-.04,z0),r=.03,n=6); block("heel",(.12,.12,.16),sm,kn,(0,.19,z0-.1),r=.03,n=4)
            for zz,yy in ((.08,-.2),(.1,-.06)): block("strap",(.47,.05,.05),sm,kn,(0,yy,z0+zz),r=.02,n=6)
            block("ankle",(.45,.49,.05),sm,kn,(0,0,z0+.3),r=.02,n=4)
        elif shoe: block("shoe",(.44,.5,.2),mat("shoe",shoe,.45),J["knee"+S],(0,-.02,-cl+.08),r=.05,n=6)
    B.location.z+=LL*(tall-1); J["tall"]=LL*(tall-1)
    return J
def drop(J,*names):
    for o in list(J["root"].children_recursive):
        if o.name.startswith(names): bpy.data.objects.remove(o)
def ring(name,m,parent,loc,R,r,rot=(0,0,0),sc=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=48,minor_segments=16); o=bpy.context.object; o.name=name; o.parent=parent; o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; o.scale=sc; o.data.materials.append(m); return smooth(o)
def ovoid(name,m,parent,loc,size,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.5,segments=40,ring_count=24); o=bpy.context.object; o.name=name; o.parent=parent; o.location=loc; o.scale=size; o.rotation_euler=[math.radians(a) for a in rot]; o.data.materials.append(m); return smooth(o)
def surf(rh,az,el,lift):
    """Point over the head: az degrees from the front (+ = the character's left), el degrees up, lift in small units."""
    a,e=math.radians(az),math.radians(el); d=A(math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)); k=float(rh.base(d[None])[0]/min(rh.d)+1); return d*(1/k)+d*lift
def spline(pts,n=16):
    P=np.array([pts[0]]+list(pts)+[pts[-1]],np.float32); out=[]
    for s in np.linspace(0,len(pts)-1-1e-6,n): i=int(s); f=s-i; a,b,c,d=P[i:i+4]; out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(out,np.float32)
def way(az,el): a,e=math.radians(az),math.radians(el); return A(math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))
def over(rh,d0,d1,lifts,sweep=0,n=9):
    """Guide from direction d0 to d1 across the head; lifts = height above the scalp along it; sweep bends it sideways."""
    d0,d1=d0/np.linalg.norm(d0),d1/np.linalg.norm(d1); w=math.acos(float(np.clip(d0@d1,-1,1))); sd=np.cross(d0,d1); sd/=np.linalg.norm(sd)+1e-6; out=[]
    for t in np.linspace(0,1,n):
        d=(math.sin((1-t)*w)*d0+math.sin(t*w)*d1)/math.sin(w)+sd*sweep*math.sin(math.pi*t); d/=np.linalg.norm(d); k=float(rh.base(d[None])[0]/min(rh.d)+1); out.append(d/k+d*np.interp(t,np.linspace(0,1,len(lifts)),lifts))
    return spline(out)
def sway(rh,q,a,t,ph): return HR.sway(q,a,t,ph,.1)
def crop(rh,c,g,front,side,back,tiers,twist=(4,16),wav=0,turns=1.5,bend=(-.10,.02)):
    """Short layered hair from the crown. tiers: (count, how much shorter, height, half-width, thickness, tip lift)."""
    L=[]
    for t,(n,cut,up,w,th,tip) in enumerate(tiers):
        for i in range(n):
            az=-180+360*(i+.5*(t%2)+g.uniform(-.25,.25))/n; e=np.interp(abs(az),[0,34,50,64,76,94,118,180],[front,front-1,front-8,side+8,side,side+2,(side+back)/2,back])+cut*(1 if abs(az)>50 else .55)+g.uniform(-4,4)
            q=over(rh,c,way(az+g.uniform(*twist),e),[.006,up+.002,up+.005,max(up*.8,.009),tip*g.uniform(.6,1.3)+.005],g.uniform(*bend)); L.append((sway(rh,q,wav,turns,g.uniform(0,6)) if wav else q,w*g.uniform(.85,1.15),th,g.uniform(-1,1)))
    return L
def temple(rh,c,g,up,w,th,wav=0):
    """Locks lying over the temples and in front of the ears."""
    L=[]
    for q in (-1,1):
        for k,(az,e) in enumerate(((44,14),(50,9),(56,3),(62,-4),(68,-11),(74,-17),(80,-15),(87,-13))):
            p=over(rh,c,way(q*az+g.uniform(-2,2),e+g.uniform(-3,3)),[.006,up,up+.004,up,.006],g.uniform(-.03,.03)); L.append((sway(rh,p,wav,1.7,g.uniform(0,6)) if wav else p,w*g.uniform(.9,1.1),th,g.uniform(-.8,.8)))
    return L
def topd(a,b): v=A(math.tan(math.radians(a)),-math.tan(math.radians(b)),1.0); return v/np.linalg.norm(v)
def wrap(o,name,v0=0,v1=1,flip=False,plain=0):
    """Put a painted garment on a part: front half of the picture on the front, back half on the sides and back. plain>0: repeat fabric instead."""
    me=o.data; me.materials.clear(); me.materials.append(tex(name)); C_=np.array([v.co for v in me.vertices]); lo,hi=C_.min(0),C_.max(0); s=np.maximum(hi-lo,1e-6); uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
    mid=(lo+hi)/2; sg=1 if sum((p.center.x-mid[0])*p.normal.x+(p.center.y-mid[1])*p.normal.y for p in me.polygons)>=0 else -1
    for p in me.polygons:
        nx,ny=p.normal.x*sg,p.normal.y*sg
        for l in p.loop_indices:
            q=(C_[me.loops[l].vertex_index]-lo)/s; x=1-q[0] if flip else q[0]; v=v0+(v1-v0)*min(max(q[2],.012),.988)
            if plain: uv.data[l].uv=((C_[me.loops[l].vertex_index][0]+C_[me.loops[l].vertex_index][1])*plain,C_[me.loops[l].vertex_index][2]*plain); continue
            u=x/2 if ny<-abs(nx)*.9 else (.5+(1-x)/2 if ny>abs(nx)*.9 else .5+q[1]/2); uv.data[l].uv=(min(max(u,.003 if u<.5 else .503),.497 if u<.5 and ny<-abs(nx)*.9 else .997),v)
    return o
def trouser(J,S,q,name,w,d,hem,t,c):
    """One whole trouser leg, boxy like Roblox: flat thigh, a square knee corner when it bends, straight shin narrowing to a turned-up cuff."""
    N,K=72,90; z0,z1=.07,-(t+c*.86); kn=-t; g_=np.linspace(-1,1,K); g_=np.sign(g_)*np.abs(g_)**1.5; Z=np.where(g_<0,kn-g_*(z0-kn),kn-g_*(kn-z1)); f_=lambda *v:np.interp(-Z,[-z0,.10,t*.6,t,t+c*.4,-z1],v)
    W_=f_(.93,1.0,.99,.96,.90,.84*hem)*w; D_=f_(.93,1.0,.98,.95,.86,.78*hem)*d; ang=2*math.pi*np.arange(N)/N; cs,sn=np.cos(ang),np.sin(ang); n=11; X_=np.sign(cs)*np.abs(cs)**(2/n); Y_=np.sign(sn)*np.abs(sn)**(2/n); H=np.zeros((K,N))
    for zc,a0,th,wd,sl,am in ((kn+.30,0,.022,.45,.16,.012),(kn+.30,180,.022,.45,-.16,.012),(kn-.24,0,.022,.45,-.14,.011),(kn-.24,180,.022,.45,.14,.011),(-.16,262,.024,.5,.22,.011),(-.24,282,.024,.5,-.20,.009),(z1+.14,275,.022,.8,.06,.012),(z1+.22,262,.022,.7,-.05,.010),(z1+.17,90,.024,.8,.05,.012)):      # shallow, sharp cloth folds that never change the outline
        u=(ang-math.radians(a0)+math.pi)%(2*math.pi)-math.pi; H+=am*np.exp(-((Z[:,None]-zc-sl*u)/th)**2)*np.exp(-(u/wd)**2)
    bx=X_[None]*(W_[:,None]/2+H); by=Y_[None]*(D_[:,None]/2+H); vs=np.stack([bx,by,np.repeat(Z[:,None],N,1)],-1); fs=[(k*N+i,(k+1)*N+i,(k+1)*N+(i+1)%N,k*N+(i+1)%N) for k in range(K-1) for i in range(N)]+[tuple(range(N)),tuple((K-1)*N+i for i in range(N-1,-1,-1))]
    hp=J["hip"+S]; o=wrap(smooth(mesh("thigh",[tuple(map(float,v)) for v in vs.reshape(-1,3)],fs,X(),hp)),name,0,1,q<0)
    ar=bpy.data.armatures.new("leg"); R=bpy.data.objects.new("legrig"+S,ar); bpy.context.collection.objects.link(R); R.parent=hp; R.hide_render=True; bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode="EDIT")
    for nm,z in (("thighb",0),("shinb",-t)): b=ar.edit_bones.new(nm); b.head=(0,0,z); b.tail=(0,.3,z); b.roll=0
    bpy.ops.object.mode_set(mode="OBJECT"); p=R.pose.bones["shinb"].constraints.new("COPY_TRANSFORMS"); p.target=J["knee"+S]
    ga,gb=o.vertex_groups.new(name="thighb"),o.vertex_groups.new(name="shinb"); U=np.clip((kn+.10-Z)/.20,0,1); U=U*U*(3-2*U)
    for k in range(K): ids=list(range(k*N,k*N+N)); ga.add(ids,float(1-U[k]),"REPLACE"); gb.add(ids,float(U[k]),"REPLACE")
    # the shape at a full bend: both halves stay flat and meet in a mitred corner; stored as a shape key that follows the knee
    full=math.radians(84); tn=math.tan(full/2); s_=kn-Z; g=np.clip(1-np.abs(s_)/.72,0,1)[:,None]; sh=-by*tn*g; T=np.empty_like(vs); T[...,0]=bx; up=s_[:,None]<=0; zt=s_[:,None]+sh; zs=s_[:,None]-sh
    T[...,1]=np.where(up,by,by*math.cos(full)+zs*math.sin(full)); T[...,2]=kn+np.where(up,-zt,by*math.sin(full)-zs*math.cos(full))
    near=np.clip(1-np.abs(s_)/.12,0,1)[:,None,None]
    for _ in range(3): M_=T.copy(); M_[1:-1]=(T[:-2]+T[1:-1]*2+T[2:])/4; T=T*(1-near)+M_*near      # just takes the razor edge off the corner
    ph=2*np.arctan2(U*math.sin(full/2),(1-U)+U*math.cos(full/2))[:,None]; y,z=T[...,1],T[...,2]-kn; Q=T.copy(); Q[...,1]=y*np.cos(ph)+z*np.sin(ph); Q[...,2]=kn-y*np.sin(ph)+z*np.cos(ph)
    o.shape_key_add(name="Basis",from_mix=False); sk=o.shape_key_add(name="bent",from_mix=False); sk.data.foreach_set("co",Q.astype(np.float32).ravel()); sk.slider_max=1.15; dr=sk.driver_add("value").driver; dr.type="SCRIPTED"; v=dr.variables.new(); v.name="k"; v.targets[0].id=J["knee"+S]; v.targets[0].data_path="rotation_euler[0]"; dr.expression="k*%.5f"%(1/full)
    m=o.modifiers.new("bend","ARMATURE"); m.object=R; m.use_deform_preserve_volume=True; m.use_vertex_groups=True
    cw,cd=float(W_[-1]),float(D_[-1]); cuff=block("cuff",(cw+.07,cd+.07,.19),X(),J["knee"+S],(0,0,z1+t+.065),r=.03,n=11); wrap(cuff,name+"_cuff",plain=.7); return o
lerp_=lambda a,b,k:a+(b-a)*k
def coattail(J,o,lap=None,coat=False):
    """Make a coat's lower half swing with the legs, so a thigh never cuts through it."""
    B=J["body"]; ar=bpy.data.armatures.new("coat"); R=bpy.data.objects.new("coatrig",ar); bpy.context.collection.objects.link(R); R.parent=B; R.hide_render=True; bpy.context.view_layer.objects.active=R; bpy.ops.object.mode_set(mode="EDIT")
    for nm,p in (("still",(0,0,0)),("L",J["hipL"].location),("R",J["hipR"].location)): b=ar.edit_bones.new(nm); b.head=p; b.tail=V(p)+V((0,.3,0)); b.roll=0
    bpy.ops.object.mode_set(mode="OBJECT"); g={n:o.vertex_groups.new(name=n) for n in ("still","L","R")}; w=max(v.co.x for v in o.data.vertices)
    for S in "LR": c=R.pose.bones[S].constraints.new("COPY_TRANSFORMS"); c.target=J["hip"+S]
    for v in o.data.vertices: u=min(1,max(0,(-.03-v.co.z)/.26)); r=min(1,max(0,.5+v.co.x/(w*.30))); r=r*r*(3-2*r); g["still"].add([v.index],1-u,"REPLACE"); g["L"].add([v.index],u*(1-r),"REPLACE"); g["R"].add([v.index],u*r,"REPLACE")
    # sitting: the back of the coat gathers on the seat instead of hanging through it (a shape that follows the hip)
    co=np.array([v.co for v in o.data.vertices]); y_=np.ptp(co[:,1])/2; b_=np.clip((co[:,1]+y_*.45)/(y_*.8),0,1); b_=b_*b_*(3-2*b_); lo=co[:,2]<0; T2=co.copy(); T2[lo,2]=co[lo,2]*(1-.93*b_[lo]); T2[lo,1]=np.where(co[lo,1]>0,co[lo,1]*(1-.10*b_[lo]),co[lo,1])
    if lap or coat: ring_={}; [ring_.setdefault(round(float(v[2]),3),[]).append(abs(float(v[0]))) for v in co]; W_=np.array([max(ring_[round(float(v[2]),3)]) for v in co]); ry={}; [ry.setdefault(round(float(v[2]),3),[]).append(abs(float(v[1]))) for v in co]; D_=np.array([max(ry[round(float(v[2]),3)]) for v in co]); k1=np.clip(-co[:,2]/.30,0,1); k1=k1*k1*(3-2*k1)
    if lap:      # a skirt: lies close over the thighs, lap=(half width, half depth) of both legs together
        T2[:,0]=co[:,0]*(1+(lap[0]/W_-1)*k1); f_=co[:,1]<=0; T2[f_,1]=(co[:,1]*(1+(lap[1]/D_-1)*k1))[f_]; T2[~f_,1]=np.minimum(T2[~f_,1],lerp_(T2[~f_,1],lap[1],k1[~f_]))
    if coat:      # an open coat: both fronts slide off the lap, and all of it settles on the seat round him
        d=-co[:,2]; h_=C.T[0]/2; sp=np.maximum(d-.40,0)*.30; fr=np.clip((-co[:,1]+.05)/.30,0,1); q_=np.sign(co[:,0]+1e-6); xw=co[:,0]*(1+sp*.35); xw=xw*(1-fr*k1)+q_*(h_+.10+sp*.6)*fr*k1; yw=np.where(co[:,1]<0,co[:,1]*(1-.55*k1)-sp*.2,co[:,1]+sp*.5); zw=-np.minimum(d,C.T[1]*.42+.02*np.sin(co[:,0]*14)); m_=d>.02; T2=co.copy(); g1=np.clip((d-.03)/.26,0,1); T2[m_,0]=xw[m_]; T2[m_,1]=((1-g1)*yw-g1*zw)[m_]; T2[m_,2]=((1-g1)*zw+g1*yw)[m_]
    o.shape_key_add(name="Basis",from_mix=False); k_=o.shape_key_add(name="tuck",from_mix=False); k_.data.foreach_set("co",T2.astype(np.float32).ravel()); dr=k_.driver_add("value").driver; dr.type="SCRIPTED"
    for nm in "LR": v_=dr.variables.new(); v_.name=nm; v_.targets[0].id=J["hip"+nm]; v_.targets[0].data_path="rotation_euler[0]"
    dr.expression="min(1,max(0,(-max(L,R)-.7)/.6))"
    m=o.modifiers.new("swing","ARMATURE"); m.object=R; m.use_deform_preserve_volume=True; o.modifiers.move(len(o.modifiers)-1,0); return o
def baggy(J,name,wide=1.0,hem=1.12,shoe="F4F1EA",sole="FFFFFF",trim="1B1B1F"):
    """Loose straight trousers over chunky trainers."""
    tw,td,th=C.T; lw=tw/2-.02; t=c=LL*.5
    for S,q in (("L",-1),("R",1)):
        for j in ("hip","knee"): [bpy.data.objects.remove(o) for o in list(J[j+S].children) if o.type=="MESH"]
        trouser(J,S,q,name,lw*wide,td*.98,hem,t,c)
        k=J["knee"+S]; block("shoe",(lw*.98,td*1.32,.30),mat("shoe9"+shoe,shoe,.5),k,(0,-td*.17,-c+.10),r=.13,n=5); block("toe",(lw*.86,.30,.13),mat("toe9"+sole,sole,.5),k,(0,-td*.72,-c+.05),r=.06,n=5); block("sole",(lw*1.03,td*1.38,.13),mat("sole9"+sole,sole,.6),k,(0,-td*.17,-c-.055),r=.05,n=5); block("lace",(lw*.40,.34,.05),mat("lace9"+trim,trim,.6),k,(0,-td*.52,-c+.25),r=.02,n=5,rot=(18,0,0))
def shirt(J,who,flare=1.10,hand=.90):
    """Painted jacket or hoodie on the torso and arms."""
    tw,td,th=C.T; B=J["body"]; aw=C.AW; u=AL*.78
    for o in list(B.children):
        if o.type=="MESH" and o.name.startswith(("torso","hem","pocket","collar","vest")): bpy.data.objects.remove(o)
    wrap(block("torso",(tw,td*.98,th+.02),X(),B,(0,0,th/2-.01),r=.08,n=14),who+"_torso")
    for S,q in (("L",-1),("R",1)):
        sh=J["shoulder"+S]; [bpy.data.objects.remove(o) for o in list(sh.children) if o.name.startswith("upper")]; wrap(block("upper",(aw*flare,aw*1.04*flare,u+aw*.35),X(),sh,(0,0,-u/2+aw*.175),r=.07,n=14,top=1/flare),who+"_sleeve",0,1,q<0); h=J["hand"+S]; h.scale=(hand,hand,1)
def neckring(B,name,z,R,r,y=0,tilt=8): o=ring("collar9",X(),B,(0,y,z),R,r,(tilt,0,0),(1,.92,1.5)); return wrap(o,name,plain=.9)
def openloft(name,rings,m,parent,n=2.4,N=72,thick=.05):
    """Open-fronted garment: rings (z, width, depth, y, half gap in degrees)."""
    vs=[]
    for z,w,d,y,gp in rings:
        for i in range(N): t=math.radians(-90+gp+(360-2*gp)*i/(N-1)); c,q=math.cos(t),math.sin(t); vs.append((math.copysign(abs(c)**(2/n),c)*w/2,y+math.copysign(abs(q)**(2/n),q)*d/2,z))
    fs=[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(len(rings)-1) for i in range(N-1)]; o=smooth(mesh(name,vs,fs,m,parent)); s=o.modifiers.new("thick","SOLIDIFY"); s.thickness=thick; s.offset=1; b=o.modifiers.new("soft","BEVEL"); b.width=.018; b.segments=2; b.limit_method="ANGLE"; return o
def puffy(J,who):
    """Real padded rolls for a puffer jacket, in the shape of the painted quilting."""
    tw,td,th=C.T; aw=C.AW; u=AL*.78; X=X(); R=6.2; K=62
    def rings(w,d,z0,z1,b): return [(z0+(z1-z0)*k/K,w*(1+b*abs(math.sin(math.pi*R*(1-k/K)))**.6),d*(1+b*1.5*abs(math.sin(math.pi*R*(1-k/K)))**.6),0) for k in range(K+1)]
    for o in list(J["body"].children):
        if o.name.startswith("torso"): bpy.data.objects.remove(o)
    wrap(loft("torso",rings(tw*.97,td*.98,-.02,th,.055),X,J["body"],n=7,N=72),who+"_torso")
    for S,q in (("L",-1),("R",1)):
        sh=J["shoulder"+S]; [bpy.data.objects.remove(o) for o in list(sh.children) if o.name.startswith("upper")]; wrap(loft("upper",rings(aw*1.02,aw*1.04,-u,aw*.35,.07),X,sh,n=6,N=56),who+"_sleeve",0,1,q<0)
def outward(o):
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def cyl(o,name,ku=4,kv=.5,top_from=10**9):
    """Repeat fabric wrapped round the part: ku repeats round it, kv per unit of height, so patterns never smear at the sides."""
    outward(o); me=o.data; me.materials.clear(); me.materials.append(tex(name)); uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new(); co=np.array([v.co for v in me.vertices]); mx,my=(co[:,0].max()+co[:,0].min())/2,(co[:,1].max()+co[:,1].min())/2; W_=max(np.ptp(co[:,0]),1e-6); D_=max(np.ptp(co[:,1]),1e-6)
    for p in me.polygons:
        a=[math.atan2((me.vertices[i].co.x-mx)/W_,-(me.vertices[i].co.y-my)/D_) for i in p.vertices]; top=p.index>=top_from
        for l,i,t in zip(p.loop_indices,p.vertices,a):
            if t-a[0]>math.pi: t-=2*math.pi
            elif a[0]-t>math.pi: t+=2*math.pi
            v=me.vertices[i].co; uv.data[l].uv=((v.x/W_*ku/math.pi,v.y/W_*ku/math.pi) if top else (t/(2*math.pi)*ku,v.z*kv))
    return o
def collar(J,name,w,d,h=.15,y=-.02,gap=9):
    th=C.T[2]; return wrap(openloft("stand",[(th-.06,w,d,y,gap),(th+h,w*.95,d*.96,y,gap+4)],X(),J["body"],n=2.4,thick=.06),name,plain=.5)
def kurta(J,name,drop=.62):
    tw,td,th=C.T; return coattail(J,wrap(openloft("skirt",[(z,tw*(1.10-.06*(z+drop)/drop),td*(1.42-.26*(z+drop)/drop),0,0) for z in np.linspace(-drop,-.02,12)]+[(.03,tw*1.03,td*1.08,0,0),(.12,tw*1.015,td*1.01,0,0)],X(),J["body"],n=8,thick=.03),name,plain=.45))
def seated(J,x,y,top,yaw=0):
    """Sit J with the seat top at height `top`."""
    s_=J["root"].scale.x; put(J,x,y,top-LL*s_,yaw); sit(J,LL+.12); rot(J,"kneeL",84); rot(J,"kneeR",84)
