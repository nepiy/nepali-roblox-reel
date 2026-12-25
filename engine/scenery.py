"""Building blocks for places: skies and light, houses, trees, hills, mountains, flags, flowers, paving.  Used inside Blender.
Call light(kind) first, then build the place, then camera(...), and finish(...) last."""
from shapes import *
from math import sin,cos,pi
from mathutils import noise
def sky(top,low,amb,sun,srot,scol,ang=.05):
    sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"; sc.view_settings.view_transform="Standard"; sc.eevee.use_raytracing=True; sc.eevee.taa_render_samples=64
    w=sc.world=bpy.data.worlds.new("W"); w.use_nodes=True; nt=w.node_tree; b=next(n for n in nt.nodes if n.type=="BACKGROUND"); lp=nt.nodes.new("ShaderNodeLightPath"); k=nt.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY_ADD"; k.inputs[1].default_value=1-amb; k.inputs[2].default_value=amb; nt.links.new(lp.outputs["Is Camera Ray"],k.inputs[0]); nt.links.new(k.outputs[0],b.inputs[1])
    c=nt.nodes.new("ShaderNodeTexCoord"); s=nt.nodes.new("ShaderNodeSeparateXYZ"); r=nt.nodes.new("ShaderNodeValToRGB"); L=nt.links.new
    L(c.outputs["Generated"],s.inputs[0]); L(s.outputs[2],r.inputs[0]); L(r.outputs[0],b.inputs[0]); e=r.color_ramp.elements; e[0].color=(*low,1); e[1].color=(*top,1); e[0].position=.02; e[1].position=.55
    l=bpy.data.lights.new("sun","SUN"); l.energy=sun; l.color=scol; l.angle=ang; o=bpy.data.objects.new("sun",l); bpy.context.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in srot]
def lamp(loc,en,col,r=.5):
    l=bpy.data.lights.new("lamp","POINT"); l.energy=en; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new("lamp",l); bpy.context.collection.objects.link(o); o.location=loc
def camera(p,q,lens):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.clip_end=2000; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=(V(q)-V(p)).to_track_quat("-Z","Y").to_euler()
    sc=bpy.context.scene; sc.camera=o; sc.render.resolution_x,sc.render.resolution_y=1080,1920
def finish(haze,start,end,most,focus=14,blur=.55):
    """Last step for a set: weather the scenery, fade it with distance, and soften what is out of focus."""
    plain=("skin","face","hair","num","top","sleeve","pants","glow","fire","flame","lantern","rain","pic","cloud","water","eye","screen","snow","steam","foam")
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next((n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"),None); out=next((n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"),None)
        if not b or not out: continue
        if not m.name.startswith(plain):
            g=N("ShaderNodeNewGeometry"); z=N("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=.55; z.inputs["Detail"].default_value=6; z.inputs["Roughness"].default_value=.65; L(g.outputs["Position"],z.inputs["Vector"])
            v=N("ShaderNodeMapRange"); v.inputs["From Min"].default_value=.3; v.inputs["From Max"].default_value=.7; v.inputs["To Min"].default_value=.74; v.inputs["To Max"].default_value=1.16; L(z.outputs[0],v.inputs["Value"])
            h=N("ShaderNodeHueSaturation"); L(v.outputs[0],h.inputs["Value"]); c=b.inputs["Base Color"]
            if c.is_linked: L(c.links[0].from_socket,h.inputs["Color"])
            else: h.inputs["Color"].default_value=c.default_value
            L(h.outputs[0],c); f=N("ShaderNodeTexNoise"); f.inputs["Scale"].default_value=5; f.inputs["Detail"].default_value=4; L(g.outputs["Position"],f.inputs["Vector"]); u=N("ShaderNodeBump"); u.inputs["Strength"].default_value=.22; u.inputs["Distance"].default_value=.12; L(f.outputs[0],u.inputs["Height"]); L(u.outputs[0],b.inputs["Normal"])
        d=N("ShaderNodeCameraData"); k=N("ShaderNodeMapRange"); k.interpolation_type="SMOOTHSTEP"; k.inputs["From Min"].default_value=start; k.inputs["From Max"].default_value=end; k.inputs["To Max"].default_value=most*(.6 if m.name.startswith("cloud") else 1); L(d.outputs["View Distance"],k.inputs["Value"])
        e=N("ShaderNodeEmission"); e.inputs[0].default_value=(*haze,1); x=N("ShaderNodeMixShader"); L(k.outputs[0],x.inputs[0]); L(b.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0])
    c=bpy.context.scene.camera.data; c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=blur
def copies(src,spots):
    """Cheap repeats of one object: (x, y, z, turn, scale)."""
    for x,y,z,a,k in spots: o=src.copy(); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler.z=a; o.scale=[k]*3
WOOD=lambda:mat("wood","6B4128",.75)
DARK=lambda:mat("darkwood","3F261A",.8)
def box(size,m,loc,par=None,r=.04,tile=0,**k): return block("b",size,m,par,loc,r=r,n=k.pop("n",24),tile=tile,**k)
def grass(spots,col="5FA348",k=1):
    vs=[];fs=[]
    for i in range(9):
        a=i*2.4; q=.05+.025*i; bx,by=math.cos(a)*q,math.sin(a)*q; h=.45+.3*((i*7)%5)/5; n=len(vs); sx,sy=-math.sin(a)*.05,math.cos(a)*.05; vs+=[(bx-sx,by-sy,0),(bx+sx,by+sy,0),(bx*3.2,by*3.2,h)]; fs.append((n,n+1,n+2))
    o=mesh("grass",vs,fs,mat("grass",col,.9),None,(0,0,-50)); copies(o,[(x,y,z,random.random()*6,k*random.uniform(.8,1.7)) for x,y,z in spots])
def blooms(spots):
    for x,y,z in spots: box((.05,.05,.5),mat("grass","5FA348",.9),(x,y,z+.25),r=.01,n=3); box((.26,.26,.12),mat("petal",random.choice(("F4F1E8","F58A1F","E86A92","F2C230")),.8),(x,y,z+.52),r=.05,n=2)
def line(a,b,sag,n=12): return [V(a).lerp(V(b),i/n)-V((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
def rope(pts,m,r=.03):
    for a,b in zip(pts,pts[1:]): o=block("rope",(r*2,r*2,(b-a).length),m,None,(a+b)/2,r=r*.5,n=2); o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
def flags(a,b,sag=1):
    P=line(a,b,sag,16); rope(P,mat("cord","EDE6D6"))
    for i,p in enumerate(P[1:-1]): box((.75,.03,.8),mat("flag",("2E6FC0","F4F1E8","D6322E","2F9A55","F2C230")[i%5],.8),p-V((0,0,.45)),r=.01,rot=(random.uniform(-12,12),random.uniform(-6,6),random.uniform(-8,8)))
def garland(a,b,sag,par=None,n=14):
    for i,p in enumerate(line(a,b,sag,n)): box((.24,.24,.22),mat("marigold",("F58A1F","FFB52E")[i%2],.8),p,par,r=.1,n=2)
def pot(x,y,s=1):
    box((.8*s,.8*s,.7*s),mat("clay","B5633E",.85),(x,y,.35*s),r=.08,n=2,top=1.3); box((1*s,1*s,.5*s),mat("leaf2","3F8A45",.9),(x,y,.9*s),r=.2*s,n=2.5)
    for i in range(6): a=i*1.05; box((.26*s,)*3,mat("marigold",("F58A1F","FFB52E")[i%2],.8),(x+math.cos(a)*.35*s,y+math.sin(a)*.35*s,1.18*s+.1*(i%2)),r=.12*s,n=2)
def window(x,z,par,y,w=1.7,h=2):
    box((w+.5,.3,h+.5),DARK(),(x,y,z),par); box((w+1.1,.45,.28),WOOD(),(x,y-.05,z+h/2+.32),par); box((w+.9,.5,.2),WOOD(),(x,y-.06,z-h/2-.28),par); box((w,.1,h),mat("glow","FFCE7A",.6,emit=.25),(x,y-.13,z),par)
    for i in range(3): box((.1,.12,h),WOOD(),(x-w/2+w*(i+1)/4,y-.19,z),par,r=.02)
    for i in range(3): box((w,.12,.1),WOOD(),(x,y-.2,z-h/2+h*(i+1)/4),par,r=.02)
def house(x,y,yaw,style,floors,w=8.4,d=7,k=1):
    """Front faces local -Y. style: brick, or the hill-village red mud below and white above."""
    R=joint("house",None,(x,y,0)); R.scale=[k]*3; R.rotation_euler.z=math.radians(yaw); fh=6.3; H=fh*floors; f=-d/2
    if style=="brick": box((w,d,H),tex("brick"),(0,0,H/2),R,tile=.28)
    else: box((w,d,fh*.45),mat("ochre","A8502F",.95),(0,0,fh*.225),R); box((w-.04,d-.04,H-fh*.45),mat("lime",style,.95),(0,0,fh*.45+(H-fh*.45)/2),R)
    box((w+.5,d+.5,.35),mat("plinth","8D8378",.95),(0,0,.17),R); dx=-w*.22
    box((2.9,.35,5.3),DARK(),(dx,f,2.8),R); box((2.3,.2,4.8),mat("door",("2F6E8E","357A52","8C3B2E")[int(abs(y))%3],.7),(dx,f-.15,2.6),R); box((.07,.1,4.8),DARK(),(dx,f-.25,2.6),R,r=.01); box((3.6,.5,.35),WOOD(),(dx,f-.06,5.5),R); garland((dx-1.4,f-.35,5.35),(dx+1.4,f-.35,5.35),.7,R)
    window(w*.24,3.3,R,f)
    for k in range(1,floors):
        for q in (-.26,.24): window(q*w,k*fh+3.2,R,f)
        box((w*.96,1.3,.22),WOOD(),(0,f-.6,k*fh+.35),R)
        for i in range(13): box((.12,.12,1.1),WOOD(),(-w*.46+i*w*.0767,f-1.15,k*fh+1),R,r=.02)
        box((w*.96,.2,.16),WOOD(),(0,f-1.15,k*fh+1.6),R)
    pitch=30; s=(d/2+1.5)/math.cos(math.radians(pitch)); rise=math.tan(math.radians(pitch))*(d/2+1.5)
    for q in (-1,1): o=box((w+1.4,.3,s),tex("tiles"),(0,q*(d/2+1.5)/2,H+rise/2-.55),R,tile=.25,rot=(q*(90-pitch),0,0))
    mesh("gable",[(q*(w/2-.02),y_,z) for q in (-1,1) for y_,z in ((-d/2,H-.05),(d/2,H-.05),(0,H+rise*.72))],[(0,2,1),(3,4,5)],mat("ochre","A8502F",.95),R)
def ground(col,z=-.12): o=box((900,900,.2),mat("ground",col,.95),(0,300,z-.1)); return o
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
def paintedclouds(col=(1,.95,.90),shade=(.93,.80,.80)):
    """Soft painted clouds in the sky itself instead of long bars."""
    nt=bpy.context.scene.world.node_tree; N=nt.nodes.new; L=nt.links.new; bg=next(n for n in nt.nodes if n.type=="BACKGROUND"); base=bg.inputs[0].links[0].from_socket; tc=N("ShaderNodeTexCoord"); s=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],s.inputs[0])
    d=N("ShaderNodeMath"); d.operation="ADD"; d.inputs[1].default_value=.16; L(s.outputs[2],d.inputs[0]); c=N("ShaderNodeCombineXYZ")
    for i,k in ((0,.75),(1,1.5)): q=N("ShaderNodeMath"); q.operation="DIVIDE"; L(s.outputs[i],q.inputs[0]); L(d.outputs[0],q.inputs[1]); r=N("ShaderNodeMath"); r.operation="MULTIPLY"; r.inputs[1].default_value=k; L(q.outputs[0],r.inputs[0]); L(r.outputs[0],c.inputs[i])
    z=N("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=1.5; z.inputs["Detail"].default_value=7; z.inputs["Roughness"].default_value=.52; z.inputs["Distortion"].default_value=.25; L(c.outputs[0],z.inputs["Vector"])
    a=N("ShaderNodeMapRange"); a.interpolation_type="SMOOTHSTEP"; a.inputs["From Min"].default_value=.50; a.inputs["From Max"].default_value=.66; a.inputs["To Max"].default_value=.92; L(z.outputs[0],a.inputs["Value"])
    f=N("ShaderNodeMapRange"); f.inputs["From Min"].default_value=.04; f.inputs["From Max"].default_value=.20; L(s.outputs[2],f.inputs["Value"]); m=N("ShaderNodeMath"); m.operation="MULTIPLY"; L(a.outputs[0],m.inputs[0]); L(f.outputs[0],m.inputs[1])
    cc=N("ShaderNodeMix"); cc.data_type="RGBA"; g=N("ShaderNodeMapRange"); g.inputs["From Min"].default_value=.56; g.inputs["From Max"].default_value=.76; L(z.outputs[0],g.inputs["Value"]); rg=lambda n:[i for i in n.inputs if i.type=="RGBA"]; o=lambda n:next(i for i in n.outputs if i.type=="RGBA"); L(g.outputs[0],cc.inputs[0]); rg(cc)[0].default_value=(*shade,1); rg(cc)[1].default_value=(*col,1)
    x=N("ShaderNodeMix"); x.data_type="RGBA"; L(m.outputs[0],x.inputs[0]); L(base,rg(x)[0]); L(o(cc),rg(x)[1]); L(o(x),bg.inputs[0])
def leafball(col,n=230,seed=1,leaf=.22):
    k="leafball"+col+str(n)+str(leaf)+str(seed); me=bpy.data.meshes.get(k)
    if me: return me
    g=np.random.default_rng(seed); d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; c=d*(g.uniform(.55,1.0,n)**.6)[:,None]*np.array([1,1,.80]); a=g.normal(size=(n,3)); a-=(a*d).sum(1)[:,None]*d*.65; a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(d,a); b/=np.linalg.norm(b,axis=1)[:,None]+1e-6; s=(leaf*g.uniform(.7,1.3,n))[:,None]
    P=np.stack([c-a*s,c+b*s*.55,c+a*s,c-b*s*.55],1).reshape(-1,3); core=len(P); V_=[tuple(p) for p in P]; F=[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]; N_=[tuple(x) for x in np.repeat(d*.85+np.array([0,0,.25]),4,0)]
    for j in range(7):
        for i in range(12): t=math.pi*j/6; p=2*math.pi*i/12; q=(math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t)); V_.append((q[0]*.72,q[1]*.72,q[2]*.58)); N_.append(q)
    F+=[(core+j*12+i,core+(j+1)*12+i,core+(j+1)*12+(i+1)%12,core+j*12+(i+1)%12) for j in range(6) for i in range(12)]
    me=bpy.data.meshes.new(k); me.from_pydata(V_,[],F); m=mat("leaf"+col,col,.85); m.use_backface_culling=False; bsdf(m).inputs["Emission Color"].default_value=(*[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)],1); bsdf(m).inputs["Emission Strength"].default_value=.34; bsdf(m).inputs["Specular IOR Level"].default_value=.15; me.materials.append(m); dk="%02X%02X%02X"%tuple(int(int(col[i:i+2],16)*.74) for i in (0,2,4)); me.materials.append(mat("leafcore"+col,dk,.95)); me.polygons.foreach_set("material_index",[0]*n+[1]*72); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.normals_split_custom_set_from_vertices([V(q).normalized() for q in N_]); return me
def inst(me,x,y,z,k,a=0,sq=1): o=bpy.data.objects.new("leaves",me); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.scale=(k,k,k*sq); o.rotation_euler.z=a; return o

def ramp(at,col): nt=bpy.context.scene.world.node_tree; e=next(n for n in nt.nodes if n.type=="VALTORGB").color_ramp.elements.new(at); e.color=(*col,1)
GREEN=("5C9E40","76B44A","94C85A","4F9040")

def tree(x,y,s=1,z=0,tones=GREEN,seed=0,spread=1.0,balls=16,trunk=3.4,n=230,leaf=.22):
    r=random.Random(seed*31+int(x*7+y*3)); b=mat("bark","6E4C34",.95); H=trunk*s; box((.75*s,.75*s,H+1.4*s),b,(x,y,z+H/2+.4*s),r=.2*s,n=2.5,top=.6)
    for i in range(4): a=i*1.57+r.uniform(-.4,.4); box((.28*s,.28*s,2.6*s),b,(x+math.cos(a)*.75*s,y+math.sin(a)*.75*s,z+H+.9*s),r=.1*s,n=2.2,rot=(-math.sin(a)*38,math.cos(a)*38,0))
    for i in range(balls): a=i*2.4; q=(.35+.65*math.sqrt((i%11)/10))*2.3*s*spread*(1 if i<11 else .5); h=H+1.1*s+(1-(q/(2.4*s*spread))**2)*2.0*s*(1 if i%2 else .55)+r.uniform(0,.5)*s; inst(leafball(tones[(i+int(i*.4))%len(tones)],n,1+i%3,leaf),x+math.cos(a)*q,y+math.sin(a)*q,z+h,s*r.uniform(1.15,1.6),r.uniform(0,6),.85)
def mountains(y,s,peaks,W=420,D=120,NX=300,NY=60,z=0,seed=3):
    """Snow range with ridges, snow lit warm, rock on the steep faces."""
    vs=[]
    for j in range(NY+1):
        for i in range(NX+1):
            x=(i/NX-.5)*W; v=j/NY; e=math.sin(v*math.pi)**.9; h=max(H*max(.0,1-abs(x-px)/(H*w)) for px,H,w in peaks); q=noise.ridged_multi_fractal(V((x*.040,v*3.0,seed)),1,2.1,6,1,2); vs.append((x*s,y+(v-.5)*D*s,z+s*(max(h,20)*e*(.72+.14*q))))
    f=[(a,a+1,a+NX+2,a+NX+1) for j in range(NY) for i in range(NX) for a in (j*(NX+1)+i,)]; o=mesh("himal",vs,f,mat("snow","EFE8E6",.8),None); o.data.materials.append(mat("rock","B2AFCC",1)); o.data.polygons.foreach_set("use_smooth",[False]*len(f)); o.data.update()
    for p in o.data.polygons: c=p.center; p.material_index=1 if c.z<s*(34+14*noise.noise(V((c.x*.05/s,c.y*.05/s,0)))) or p.normal.z<.29 else 0
def forest(x,y,w,d,h,seed=1,cols=("4F8A46","5E9A4C","6FA854","457C42"),trees=260,far=1.0,N=80):
    """A wooded hill: lumpy ground with rounded tree crowns all over it."""
    r=random.Random(seed); H=lambda u,v:h*max(0,1-(abs(u)**2.2+abs(v)**2.0))**1.15*(1+.35*noise.noise(V((u*2.1+seed,v*2.0,seed)))+.10*noise.noise(V((u*7+seed,v*6,seed)))); vs=[(x+(i/N*2-1)*w,y+(j/N*2-1)*d,H(i/N*2-1,j/N*2-1)-1.4) for j in range(N+1) for i in range(N+1)]; f=[(a,a+1,a+N+2,a+N+1) for j in range(N) for i in range(N) for a in (j*(N+1)+i,)]
    o=mesh("hill",vs,f,mat("hillg"+cols[0],cols[0],.95),None); o.data.materials.append(mat("hillg"+cols[2],cols[2],.95)); o.data.polygons.foreach_set("use_smooth",[True]*len(f)); o.data.update()
    for p in o.data.polygons: p.material_index=int(noise.noise(V((p.center.x*.03,p.center.y*.03,seed)))>.12)
    for i in range(trees): u,v=r.uniform(-.92,.92),r.uniform(-.98,.25); k=r.uniform(3.2,6.0)*far; z=H(u,v)-1.4; z>0 and inst(leafball(r.choice(cols),90,1+i%3,.42),x+u*w,y+v*d,z+k*.35,k,r.uniform(0,6),.9)
def stones(x0,x1,y0,y1,cs=("B9A591","AC9884","C6B39E","A39181"),s=.85,seed=4):
    """Finer street paving than sets.paving: stones about the size of a foot-and-a-half."""
    r=random.Random(seed); y=y0
    while y<y1:
        x=x0+r.uniform(-s,0)
        while x<x1: w=r.uniform(s*.8,s*1.5); box((w-.08,s*.92,.14),mat("stone",r.choice(cs),.95),(x+w/2,y,-.07),r=.05,n=7); x+=w
        y+=s
def lamppost(x,y,on=False):
    box((.3,.3,8),mat("post","3A3A40",.9),(x,y,4)); box((.9,.9,.6),mat("glow lamp" if on else "lamp glass","FFE2A0" if on else "D8D2C0",.4,emit=6 if on else 0),(x,y,8.3),r=.25)
    if on: lamp((x,y+1,7.6),600,(1,.82,.55),1)
def light(kind):
    mid=ramp
    if kind=="day": sky((.16,.46,.88),(1,.93,.80),.66,3.9,(48,0,-38),(1,.93,.80),.10); mid(.14,(.74,.87,.96)); paintedclouds()
    elif kind=="sunset": sky((.30,.32,.66),(1,.62,.30),.64,3.8,(76,0,-66),(1,.66,.38),.12); mid(.10,(1,.62,.40)); mid(.24,(.98,.62,.58)); mid(.38,(.62,.48,.72)); paintedclouds((1,.70,.50),(.92,.48,.50))
    else: sky((.30,.46,.76),(1,.66,.34),.62,4.4,(66,0,-60),(1,.76,.48),.10); mid(.09,(1,.76,.46)); mid(.22,(1,.76,.58)); mid(.38,(.72,.68,.76)); paintedclouds((1,.86,.66),(1,.62,.48))
def sundisc(big=1.0,az=-86,el=7):
    """The huge orange sun in the west; made after finish() so haze never dulls it."""
    a,e=math.radians(az),math.radians(el); D=880; c=V((sin(a)*cos(e),cos(a)*cos(e),sin(e)))*D; N=64
    for k,R_ in enumerate((60*big,300*big)):
        m=mat("glow sun"+str(k),"FF8A2A",1,emit=1); nt=m.node_tree; N_=nt.nodes.new; L=nt.links.new; out=next(n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"); tc=N_("ShaderNodeTexCoord"); ln=N_("ShaderNodeVectorMath"); ln.operation="LENGTH"; L(tc.outputs["Object"],ln.inputs[0]); q=N_("ShaderNodeMath"); q.operation="DIVIDE"; q.inputs[1].default_value=R_; L(ln.outputs["Value"],q.inputs[0]); rp=N_("ShaderNodeValToRGB"); L(q.outputs[0],rp.inputs[0]); e=rp.color_ramp.elements; em=N_("ShaderNodeEmission")
        if k==0: e[0].position=.0; e[0].color=(1,.52,.13,1); e[1].position=1; e[1].color=(1,.27,.045,1); L(rp.outputs[0],em.inputs[0]); L(em.outputs[0],out.inputs[0])
        else:
            rp.color_ramp.interpolation="EASE"; e[0].position=.12; e[0].color=(.62,)*3+(1,); e[1].position=1; e[1].color=(0,0,0,1); x_=e.new(.42); x_.color=(.16,)*3+(1,); em.inputs[0].default_value=(1,.42,.12,1); tr=N_("ShaderNodeBsdfTransparent"); mx=N_("ShaderNodeMixShader"); L(rp.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0]); m.surface_render_method="BLENDED"
        o=mesh("sun disc",[(R_*cos(i*2*pi/N),R_*sin(i*2*pi/N),0) for i in range(N)],[tuple(range(N))],m,None,c*(1+.01*k)); o.rotation_euler=(-c).to_track_quat("Z","Y").to_euler(); o.visible_shadow=False
def tin(x,y,z=0,col="2F8FC4",flower="F58A1F",s=1,seed=0):
    """Marigolds growing in an old painted oil tin."""
    r=random.Random(seed+int(x*9)); box((1.15*s,1.15*s,1.35*s),mat("oil tin",col,.45),(x,y,z+.68*s),r=.08); box((1.2*s,1.2*s,.12),mat("tin rim","E9E2D2",.4),(x,y,z+1.30*s),r=.04)
    for i in range(4): inst(leafball(GREEN[i%3],110,1+i%3,.30),x+cos(i*1.6)*.3*s,y+sin(i*1.6)*.3*s,z+1.85*s,.62*s,i)
    for i in range(10): a,q=r.uniform(0,6.3),r.uniform(.15,.72)*s; m=box((.36*s,.36*s,.28*s),mat("petal",flower if i%4 else "FFC93C",.8),(x+cos(a)*q,y+sin(a)*q,z+(2.42-.42*(q/s)**2+r.uniform(-.1,.12))*s),r=.13*s,n=2)
def washing(name,x,y,z,w,h,m,par=None,yaw=0,seed=0,trim=None):
    """Washing on a line: hangs from z, folds and all."""
    N,M=14,8; vs=[(w*(i/N-.5),.10*sin(i*1.25+seed)*(.35+j/M)+.05*sin(j*.9+seed),-h*j/M) for j in range(M+1) for i in range(N+1)]; f=[(j*(N+1)+i,(j+1)*(N+1)+i,(j+1)*(N+1)+i+1,j*(N+1)+i+1) for j in range(M) for i in range(N)]; o=mesh(name,vs,f,m,par,(x,y,z),(0,0,yaw)); o.data.polygons.foreach_set("use_smooth",[True]*len(f))
    if trim: o.data.materials.append(trim); [setattr(p,"material_index",1) for k,p in enumerate(o.data.polygons) if k//N==M-1 or k%N in (0,N-1)]
    t=o.modifiers.new("t","SOLIDIFY"); t.thickness=.04; return o
