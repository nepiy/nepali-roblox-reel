"""Hair: broad, pointed locks melted into one full mass over a solid body of hair.  Paths are in small units (1 body unit = U)."""
import bpy,math,numpy as np,openvdb
from mathutils import Vector as V
A=lambda *v:np.array(v,np.float32); U=.185
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def hexcol(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3295 for i in (0,2,4)]
def link(o,parent=None): bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def surface(name,f,lo,hi,step,m,parent=None,tint=None):
    """Mesh where f(P)=0 inside the box lo..hi. tint(P) -> rgb per vertex (linear)."""
    ax=[np.arange(l,h+step,step,dtype=np.float32) for l,h in zip(lo,hi)]
    D=np.empty([len(a) for a in ax],np.float32)
    for i in range(0,len(ax[0]),24): D[i:i+24]=f(np.stack(np.meshgrid(ax[0][i:i+24],ax[1],ax[2],indexing="ij"),-1))
    g=openvdb.FloatGrid(4*step); g.copyFromArray(np.clip(D,-4*step,4*step)); v,q=g.convertToQuads()
    v=v*step+A(*lo); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],q[:,::-1].tolist()); me.materials.append(m)
    me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool))
    if tint is not None:
        c=np.ones((len(v),4),np.float32); c[:,:3]=tint(v.astype(np.float32)); at=me.color_attributes.new("tint","FLOAT_COLOR","POINT"); at.data.foreach_set("color",c.ravel())
    me.update(); return link(bpy.data.objects.new(name,me),parent)
def principled(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree,next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
def grad(f,P,e=.002): return np.stack([f(P+A(*(e if i==j else 0 for j in range(3))))-f(P-A(*(e if i==j else 0 for j in range(3)))) for i in range(3)],-1)/(2*e)
class RHead:      # the rounded Roblox head as a smooth field, in small units
    def __init__(s,dims,p=2.35): s.d=[v*U/2 for v in dims]; s.p=p
    def base(s,P): q=np.abs(P)/A(*s.d); h=np.sqrt(q[...,0]**2+q[...,1]**2); k=(h**s.p+q[...,2]**s.p+1e-9)**(1/s.p); return (k-1)*min(s.d)
def hairpaint(name):
    m,nt,b=principled(name); a=nt.nodes.new("ShaderNodeVertexColor"); a.layer_name="tint"; nt.links.new(a.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.5; b.inputs["Specular IOR Level"].default_value=.3; return m
def line(front,temple,ear,nape):
    """Hairline height (small units) round the head: front, temples, over the ears, nape."""
    def f(P): a=np.abs(np.degrees(np.arctan2(P[...,0],-P[...,1]))); return np.interp(a,[0,28,52,72,95,125,180],[front,front,temple,ear,ear,(ear+nape)/2,nape])
    return f
def mirror(Q): return np.concatenate([Q,Q*A(-1,1,1)])
def sway(Q,amp,turns,ph=0,start=.25):
    """Side-to-side wave that grows towards the tip."""
    Q=np.asarray(Q,np.float32); u=np.linspace(0,1,len(Q)); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-7; r=Q*A(1,1,.3); r/=np.linalg.norm(r,axis=1)[:,None]+1e-6; s=np.cross(T,r); g=np.clip((u-start)/(1-start),0,1)
    return Q+s*(np.sin(ph+u*turns*2*math.pi)*amp*g)[:,None]+r*(np.sin(ph+1.3+u*turns*2*math.pi)*amp*.5*g)[:,None]
def shell(rh,hl,H,m,t,k=.010):
    """Smooth body of hair under the locks."""
    lim=rh.d; o=surface("undercoat",lambda P:smax(rh.base(P)-(t(P) if callable(t) else t)*(.12+.88*np.clip((P[...,2]-hl(P)-.004)/.030,0,1)),hl(P)-P[...,2],.003),[-x-.04 for x in lim],[x+.04 for x in lim],.003,m,H); o.scale=(1/U,)*3; return o
def softpaint(name,rough=.72,lo=.62,hi=1.42):
    m=hairpaint(name); nt=m.node_tree; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=.18
    a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name="strand"; z=nt.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=1; z.inputs["Detail"].default_value=3; nt.links.new(a.outputs["Vector"],z.inputs["Vector"])
    r=nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=lo; r.inputs["To Max"].default_value=hi; nt.links.new(z.outputs[0],r.inputs["Value"])
    v=nt.nodes.new("ShaderNodeVectorMath"); v.operation="SCALE"; t=next(n for n in nt.nodes if n.type=="VERTEX_COLOR"); nt.links.new(t.outputs[0],v.inputs[0]); nt.links.new(r.outputs[0],v.inputs["Scale"]); nt.links.new(v.outputs[0],b.inputs["Base Color"]); return m
def mass(name,rh,L,H,m,dark,light,seed=1,R=.105,rnd=.42,point=1.7,full=.45):
    """L: (path Kx3, half-width, thickness, shade). Like locks(), but the normals follow the head, so neighbours melt together."""
    rng=np.random.default_rng(seed); O=11; I=5; M=O+I; V_,F_,C_,N_,S_=[],[],[],[],[]; dk,lt=A(*hexcol(dark)),A(*hexcol(light)); o=0
    a=np.linspace(-1,1,O); b=np.linspace(1,-1,I+2)[1:-1]; cx=np.concatenate([a,b]); hgt=np.concatenate([(1-a**2)**.7,-.15*(1-b**2)]); out=np.concatenate([np.ones(O),-np.ones(I)])
    for id_,(Q,w,th,sh) in enumerate(L):
        Q=np.asarray(Q,np.float32); K=len(Q); T=np.gradient(Q,axis=0); ds=np.linalg.norm(T,axis=1); T/=ds[:,None]+1e-7; n=grad(rh.base,Q); low=np.clip((-.02-Q[:,2])/.05,0,1)[:,None]*(not getattr(rh,'free',False)); r_=Q*A(1,1,0); r_/=np.linalg.norm(r_,axis=1)[:,None]+1e-6; n=n*(1-low)+r_*low; h=n/(np.linalg.norm(n,axis=1)[:,None]+1e-6)
        n=n-(n*T).sum(1)[:,None]*T; n/=np.linalg.norm(n,axis=1)[:,None]+1e-6; s=np.cross(T,n); u=np.linspace(0,1,K); W=w*np.where(u<.25,.6+.4*np.sin(np.minimum(u/.25,1)*math.pi/2),np.maximum(1-np.clip((u-full)/(1-full),0,1)**point,.012)); t=th*np.maximum(W/w,.05)
        V_.append((Q[:,None]+s[:,None]*(cx*W[:,None])[...,None]+n[:,None]*(hgt*t[:,None]-(cx*W[:,None])**2/(2*R))[...,None]).reshape(-1,3))
        nn=(h*.55+n*.45)[:,None]+s[:,None]*(cx*rnd)[None,:,None]; nn/=np.linalg.norm(nn,axis=-1)[...,None]; N_.append((nn*out[None,:,None]).reshape(-1,3))
        x=np.clip(.36+.34*u[:,None]**1.2+sh*.15-.14*np.abs(cx)**5-.22*(1-np.clip(u/.2,0,1))[:,None]-.3*(out<0),0,1)[...,None]; C_.append((dk*(1-x)+lt*x).reshape(-1,3))
        S_.append(np.stack([cx*W[:,None]*520+0*u[:,None],np.broadcast_to(np.cumsum(ds)[:,None]*14,(K,M)),np.full((K,M),id_*7.3)],-1).reshape(-1,3))
        i=np.arange(K-1)[:,None]*M; j=np.arange(M)[None]; k=(j+1)%M; F_.append((o+np.stack([i+j,i+k,i+M+k,i+M+j],-1)).reshape(-1,4)); o+=K*M
    v=np.concatenate(V_)/U; f=np.concatenate(F_); c=np.ones((len(v),4),np.float32); c[:,:3]=np.concatenate(C_); me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.materials.append(m); me.polygons.foreach_set("use_smooth",np.ones(len(f),bool))
    me.color_attributes.new("tint","FLOAT_COLOR","POINT").data.foreach_set("color",c.ravel()); me.attributes.new("strand","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.concatenate(S_).astype(np.float32).ravel()); me.update(); me.normals_split_custom_set_from_vertices(np.concatenate(N_).tolist()); return link(bpy.data.objects.new(name,me),H)
