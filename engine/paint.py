"""Paints clothes and fabrics (no Blender needed).  Every garment picture is 1024x1024: left half = front of the part, right half = back.
cloth() makes fabric, P is the painter (coordinates 0..1 across one half, 0..1 down), jacket()/sleeve()/jeans() are ready garments."""
import os,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
import words
D=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(D,"tex"); os.makedirs(O,exist_ok=True); W=1024
hx=lambda h:np.array([int(h[i:i+2],16) for i in (0,2,4)],float)
fq=np.fft.fftfreq(W)[:,None]**2+np.fft.rfftfreq(W)[None]**2
blur=lambda a,r:np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(math.pi*r)**2*fq),s=(W,W))
def noise(rng,sx,sy): a=rng.normal(size=(W,W)); a=np.asarray(Image.fromarray(a.astype(np.float32)).resize((max(2,W//sx),max(2,W//sy)),Image.BOX).resize((W,W),Image.BICUBIC)); return a/(a.std()+1e-6)
def cloth(col,kind="cotton",seed=1,folds=.10,fade=0):
    """Fabric with grain, soft folds and washed-out patches."""
    r=np.random.default_rng(seed); L=np.zeros((W,W))
    if kind=="denim": L+=.050*noise(r,2,26)+.030*noise(r,14,2)+.035*noise(r,60,90)
    elif kind=="knit": x,y=np.meshgrid(np.arange(W),np.arange(W)); L+=.028*np.sin(x/W*2*math.pi*40)+.018*np.sin(y/W*2*math.pi*70+np.abs(np.sin(x/W*math.pi*56))*2.2)
    elif kind=="wool": L+=.03*noise(r,3,3)+.010*noise(r,40,40)
    else: L+=.012*noise(r,2,2)+.007*noise(r,50,70)
    im=Image.new("F",(W,W),0); d=ImageDraw.Draw(im)      # creases: long soft strokes, light beside dark
    for _ in range(26):
        x,y=r.uniform(0,W,2); a=r.uniform(-.7,.7)+(math.pi if r.random()<.5 else 0); l=r.uniform(70,230); w=int(r.uniform(5,16)); e=(x+math.cos(a)*l,y+math.sin(a)*l*.8+20); d.line([(x,y),e],fill=-1.0,width=w); d.line([(x,y-w),(e[0],e[1]-w)],fill=.8,width=w)
    L+=folds*blur(np.array(im),9)
    if fade: L+=fade*np.clip(blur(noise(r,90,140),30),0,2)*.5
    y=np.linspace(0,1,W)[:,None]; L+=.05*(.5-y); c=hx(col)[None,None]*(1+L[...,None]*1.6); c+=np.maximum(L,0)[...,None]*30
    return Image.fromarray(np.clip(c,0,255).astype(np.uint8)).convert("RGB")
class P:      # painter: coordinates 0..1 across one half (0 front, 1 back), 0..1 down
    def __init__(s,im): s.im=im; s.d=ImageDraw.Draw(im,"RGBA")
    def xy(s,p,b=0): return ((p[0]+b)*W/2,p[1]*W)
    def poly(s,pts,c,b=0): s.d.polygon([s.xy(p,b) for p in pts],fill=c)
    def line(s,pts,c,w=3,b=0): s.d.line([s.xy(p,b) for p in pts],fill=c,width=w,joint="curve")
    def seam(s,pts,dark=(0,0,0,110),thread=None,b=0,off=.012):
        s.line(pts,dark,5,b); s.line([(x+.004,y+.006) for x,y in pts],(255,255,255,30),3,b)
        if thread:      # stitches beside the seam
            Q=np.array(pts,float)
            for i in range(len(Q)-1):
                a,e=Q[i],Q[i+1]; v=(e-a)*[.5,1]; l=np.linalg.norm(v); n=max(1,int(l/.013)); k=np.array([-v[1],v[0]/2])/max(l,1e-6)*off*[2,2]
                for j in range(n): s.line([a+(e-a)*(j/n)+k,a+(e-a)*((j+.58)/n)+k],thread,3,b)
    def button(s,x,y,r=11,c=(214,216,222),b=0):
        X,Y=s.xy((x,y),b); s.d.ellipse([X-r-2,Y-r+3,X+r+3,Y+r+6],fill=(0,0,0,120)); s.d.ellipse([X-r,Y-r,X+r,Y+r],fill=tuple(int(v*.72) for v in c)); s.d.ellipse([X-r*.8,Y-r*.85,X+r*.7,Y+r*.6],fill=c); s.d.ellipse([X-r*.45,Y-r*.55,X,Y-r*.1],fill=(255,255,255))
    def paste(s,tex,pts,b=0):
        m=Image.new("L",(W,W),0); ImageDraw.Draw(m).polygon([s.xy(p,b) for p in pts],fill=255); sh=m.filter(ImageFilter.GaussianBlur(7)); s.im.paste(Image.new("RGB",(W,W)),(0,3),sh.point(lambda v:int(v*.5))); s.im.paste(tex,(0,0),m); s.d=ImageDraw.Draw(s.im,"RGBA")
    def shade(s):      # darker towards the edges of each half
        x=np.abs(((np.arange(W)%(W//2))/(W/2)-.5)*2)**5; s.im.paste(Image.new("RGB",(W,W)),(0,0),Image.fromarray(np.repeat((x[None]*80).astype(np.uint8),W,0)))
    def save(s,n): s.im.convert("RGB").save(f"{O}/{n}.png")
def ribs(p,y0,y1,c,b,x0=0,x1=1,n=40):
    p.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,b)
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n; p.line([(x,y0),(x,y1)],(0,0,0,46),3,b)
    p.line([(x0,y0),(x1,y0)],(0,0,0,90),4,b)
def jacket(n,col,kind,inner,thread,open_=(.36,.64),btn=(214,216,222),pockets=True,seed=1,fade=.10,collar=None,hem=True):
    """Open denim-style jacket over a tee."""
    p=P(cloth(col,kind,seed,fade=fade)); a,z=open_
    p.poly([(a-.012,0),(z+.012,0),(z+.012,1),(a-.012,1)],(0,0,0,120)); p.paste(inner,[(a-.05,0),(z+.05,0),(z,.13),(z,1),(a,1),(a,.13)])
    for q,e in ((a,-1),(z,1)):
        p.seam([(q+e*.05,.13),(q+e*.05,1)],thread=thread); p.seam([(q+e*.05,.20),(.5+e*.5,.20)],thread=thread)
        p.seam([(q+e*.12,.42),(q+e*.075,.92)],thread=thread); p.seam([(.5+e*.43,.42),(.5+e*.40,.92)],thread=thread)
        for y in (.24,.42,.60,.78): p.button(q+e*.025,y,9,btn)
        if pockets:
            c0,c1=sorted((q+e*.09,.5+e*.45)); m=(c0+c1)/2; p.poly([(c0,.30),(c1,.30),(c1,.36),(m,.40),(c0,.36)],(0,0,0,38)); p.seam([(c0,.30),(c1,.30),(c1,.36),(m,.40),(c0,.36),(c0,.30)],thread=thread); p.button(m,.365,8,btn)
        if collar: p.paste(collar,[(q-e*.03,0),(q+e*.16,0),(q+e*.15,.10),(q+e*.03,.17)]); p.seam([(q-e*.03,0),(q+e*.03,.17),(q+e*.15,.10),(q+e*.16,0)])
    p.seam([(0,.20),(1,.20)],thread=thread,b=1); [p.seam([(x,.20),(x+(.04 if x<.5 else -.04),.92)],thread=thread,b=1) for x in (.27,.73)]
    if hem: [p.seam([(0,.92),(a-.0,.92)] if b==0 else [(0,.92),(1,.92)],thread=thread,b=b) for b in (0,1)]; p.seam([(z,.92),(1,.92)],thread=thread)
    p.shade(); p.save(n)
def sleeve(n,col,kind,thread=None,cuff=.90,seed=2,fade=.08,cuffcol=None):
    p=P(cloth(col,kind,seed,folds=.14,fade=fade))
    for b in (0,1):
        if cuffcol: ribs(p,cuff,1,cuffcol,b,n=26)
        else: p.seam([(0,cuff),(1,cuff)],thread=thread,b=b); p.seam([(.5,cuff),(.5,1)],thread=thread,b=b); p.seam([(.98,0),(.98,cuff)],thread=thread,b=b)
    p.shade(); p.save(n)
def jeans(n,col,thread,seed=3,rip=False,fray=None,fade=.25,knee=.30,pocket=False):
    """One whole leg: hip at the top, hem at the bottom."""
    p=P(cloth(col,"denim",seed,folds=.16,fade=fade)); im=np.asarray(p.im).astype(float); y,x=np.mgrid[0:W,0:W]/W; u=(x*2)%1; g=np.exp(-((u-.5)/.22)**2-((y-knee)/.22)**2)[...,None]; im[...,:3]=np.clip(im[...,:3]*(1+.35*fade/.25*g)+g*26*fade/.25,0,255); p=P(Image.fromarray(im.astype(np.uint8)))
    for b in (0,1): p.seam([(.965,0),(.965,1)],thread=thread,b=b); p.seam([(.02,0),(.02,1)],b=b); p.seam([(0,.955),(1,.955)],thread=thread,b=b)
    p.seam([(.98,.02),(.70,.085),(.62,0)],thread=thread); r=np.random.default_rng(seed)
    if pocket:
        for b in (0,1): p.poly([(.55,.34),(.97,.34),(.97,.56),(.55,.56)],(0,0,0,40),b); p.seam([(.55,.34),(.97,.34),(.97,.56),(.55,.56),(.55,.34)],thread=thread,b=b); p.seam([(.55,.40),(.97,.40)],thread=thread,b=b); p.button(.76,.385,8,(150,150,154),b)
    if rip:
        for cy,h in ((knee+.05,.040),(knee+.15,.022)):
            for k in range(60): x=r.uniform(.24,.74); w=r.uniform(.05,.16); yy=cy+r.normal()*h*.5; p.line([(x-w/2,yy),(x+w/2,yy+r.uniform(-.004,.004))],(int(206+r.uniform(-20,30)),)*3+(150,),2)
    if fray:
        for b in (0,1):
            p.poly([(0,.975),(1,.975),(1,1),(0,1)],fray+(255,),b)
            for k in range(200): x=r.uniform(0,1); p.line([(x,.955+r.uniform(0,.02)),(x+r.uniform(-.006,.006),.99)],fray+(200,),2,b)
    p.shade(); p.save(n)
def dhaka(seed=1,rows=9,cols=14):
    """Woven Dhaka-style pattern: bands of stepped diamonds and triangles."""
    im=Image.new("RGB",(W,W),(247,240,226)); d=ImageDraw.Draw(im); pal=[(196,38,44),(24,26,34),(232,136,34),(20,112,104),(196,38,44)]; h=W/rows; w=W/cols
    for r in range(rows):
        bg=[(247,240,226),(24,26,34),(196,38,44)][r%3]; d.rectangle([0,r*h,W,(r+1)*h],fill=bg)
        for c in range(cols+1):
            col=pal[(c+r)%5]; col=(247,240,226) if col==bg else col; x=c*w+(w/2 if r%2 else 0); y=(r+.5)*h
            for st in range(5): a=(5-st)/5; d.rectangle([x-w*.5*(st+1)/5,y-h*.42*a,x+w*.5*(st+1)/5,y+h*.42*a],fill=col)
            d.rectangle([x-w*.10,y-h*.12,x+w*.10,y+h*.12],fill=(247,240,226) if bg!=(247,240,226) else (24,26,34))
        for k in range(cols*3): d.rectangle([k*w/3,r*h,k*w/3+w/6,r*h+6],fill=(232,136,34))
    g=np.asarray(im).astype(float)*np.asarray(cloth("F0F0F0","denim",seed,folds=.05).convert("L"))[...,None]/240; return Image.fromarray(np.clip(g,0,255).astype(np.uint8))
def panel(p,tex,pts,b=0,thread=None): p.paste(tex,pts,b); p.seam(list(pts)+[pts[0]],thread=thread,b=b)
def zip_(p,x,y0,y1,c=(206,208,214)):
    p.poly([(x-.022,y0),(x+.022,y0),(x+.022,y1),(x-.022,y1)],(20,20,24,255)); n=int((y1-y0)*90)
    for i in range(n): y=y0+(y1-y0)*(i+.2)/n; p.poly([(x-.010,y),(x+.010,y),(x+.010,y+.005),(x-.010,y+.005)],c+(255,))
def reopen(n): return P(Image.open(f"{O}/{n}.png").convert("RGB"))
def border(p,y0,y1,b,gold=(222,170,62),base=(120,24,40),n=22):
    """Woven gold border with little diamonds."""
    p.poly([(0,y0),(1,y0),(1,y1),(0,y1)],base+(255,),b); h=y1-y0
    for y in (y0,y1-h*.12): p.poly([(0,y),(1,y),(1,y+h*.12),(0,y+h*.12)],gold+(255,),b)
    for i in range(n): x=(i+.5)/n; m=(y0+y1)/2; w=.36/n; p.poly([(x-w,m),(x,m-h*.27),(x+w,m),(x,m+h*.27)],gold+(255,),b)

def text(p,t,x,y,size,c,b=0,edge=None,rot=0):
    """Nepali or English words on a garment, centred on x,y of half b."""
    X,Y=p.xy((x,y),b); l=Image.new("L",(W,W),0); w=words.mask(t,size); l.paste(w,(round(X-w.width/2),round(Y-w.height/2))); l=l.rotate(rot,center=(X,Y),resample=Image.BICUBIC) if rot else l
    if edge: p.im.paste(Image.new("RGB",(W,W),edge),(0,0),l.filter(ImageFilter.MaxFilter(13)))
    p.im.paste(Image.new("RGB",(W,W),c),(0,0),l); p.d=ImageDraw.Draw(p.im,"RGBA")
def bricks(n="brick",col="A9573A",gap="C9B8A2",rows=16,cols=8):
    r=np.random.default_rng(3); im=Image.new("RGB",(W,W),"#"+gap); d=ImageDraw.Draw(im); h=W/rows; w=W/cols
    for j in range(rows):
        for i in range(-1,cols): x=(i+.5*(j%2))*w; k=1+r.uniform(-.14,.12); d.rounded_rectangle([x+4,j*h+4,x+w-4,(j+1)*h-4],radius=6,fill=tuple(int(min(255,v*k)) for v in hx(col)))
    im.save(f"{O}/{n}.png")
def rooftiles(n="tiles",col="8C4A34",rows=12,cols=12):
    r=np.random.default_rng(5); im=Image.new("RGB",(W,W),"#4A2820"); d=ImageDraw.Draw(im); h=W/rows; w=W/cols
    for j in range(rows):
        for i in range(-1,cols+1): x=(i+.5*(j%2))*w; k=1+r.uniform(-.16,.16); c=tuple(int(min(255,v*k)) for v in hx(col)); d.rounded_rectangle([x+3,j*h-20,x+w-3,(j+1)*h-6],radius=22,fill=c); d.line([x+12,(j+1)*h-12,x+w-12,(j+1)*h-12],fill=tuple(int(v*.72) for v in c),width=5)
    im.save(f"{O}/{n}.png")

