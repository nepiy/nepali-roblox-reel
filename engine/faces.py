"""Paints faces -> tex/face_<name>_<look>.png (no Blender needed).  face(name, look, **features) draws one; paint_all(PEOPLE) draws every look for everyone.
Looks: neutral blink half talk talk2 smile happy sad cry teary shock angry annoyed tired smug determined squint cat laugh sideeye dots cool easy soft wise, and <feeling>talk / <feeling>talk2 for speaking."""
import os,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"tex")
# look: lid, lid tilt, lower lid, inner brow, outer brow, mouth, (gaze x, y), closed-eye shape
E=dict(neutral=(.10, 0, 0,    0,   0,  "neutral",(0,0),None), blink=(0,0,0,0,0,"neutral",(0,0),"line"),
       talk=(.10,0,0,8,4,"talk",(0,0),None), talk2=(.08,0,0,12,6,"o",(0,0),None),
       smile=(.12,0,.22,14,10,"smile",(0,0),None), happy=(0,0,0,30,22,"happy",(0,0),"arc"),
       sad=(.30,-.12,0,55,-30,"sad",(0,40),None), cry=(0,0,0,70,-40,"cry",(0,0),"squeeze"),
       teary=(.20,-.08,.12,40,-20,"wobble",(0,25),None), shock=(-.06,0,0,70,60,"o_big",(0,0),None),
       angry=(.28,.16,.05,-60,30,"angry",(0,0),None), annoyed=(.40,0,.04,-20,6,"flat",(30,0),None),
       tired=(.46,-.05,0,14,-8,"flat",(0,18),None),
       smug=(.44,0,.1,6,26,"smirk",(28,0),None), determined=(.16,.12,.06,-36,22,"grin",(0,0),None),
       squint=(0,0,0,24,14,"happy",(0,0),"chevron"),
       cat=(.12,0,.12,10,6,"cat",(0,0),None), laugh=(0,0,0,30,20,"laugh",(0,0),"arc"),
       sideeye=(.36,0,.06,-4,18,"smirk",(60,0),None), dots=(0,0,0,8,4,"smile",(0,0),"dot"))
E.update(half=(.56,0,0,0,0,"neutral",(0,62),None),cool=(.17,.07,0,-34,16,"frown",(0,0),None),easy=(.05,0,.05,8,6,"smile",(0,0),None),soft=(.17,0,0,12,4,"smile",(0,0),None),wise=(.10,0,.10,10,6,"smirk",(0,0),None))
for e in ("sad","teary","smile","annoyed","shock","laugh","soft","determined"): a=E[e]; E[e+"talk"]=a[:5]+("talk",)+a[6:]; E[e+"talk2"]=a[:5]+("o",)+a[6:]
# blinking while sad keeps the sad brows, mouth and tears
E.update(sadhalf=(.58,-.07,0,55,-30,"sad",(0,62),None),sadblink=(0,0,0,55,-30,"sad",(0,0),"line"),tearyhalf=(.57,-.05,.12,40,-20,"wobble",(0,62),None),tearyblink=(0,0,0,40,-20,"wobble",(0,0),"line"))
Z=3; S=1024*Z; INK=(24,17,20)
def bz(a,b,c,n=30): t=np.linspace(0,1,n)[:,None]; a,b,c=map(np.array,(a,b,c)); return (1-t)**2*a+2*(1-t)*t*b+t*t*c
def poly(d,P,c): d.polygon([(float(x)*Z,float(y)*Z) for x,y in P],fill=c)
def stroke(d,P,w,c):
    """Line whose thickness follows w (a list along its length); round ends."""
    P=np.array(P,float); W=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(w)),w)
    for i in range(len(P)-1):
        for t in np.linspace(0,1,max(2,int(np.hypot(*(P[i+1]-P[i]))))): x,y=(P[i]*(1-t)+P[i+1]*t)*Z; r=(W[i]*(1-t)+W[i+1]*t)*Z/2; d.ellipse([x-r,y-r,x+r,y+r],fill=c)
def smx(a,b,k): h=np.clip(.5+.5*(a-b)/k,0,1); return b+(a-b)*h+k*h*(1-h)
def glow(im,x,y,rx,ry,c,b): l=Image.new("RGBA",(S//4,S//4),c[:3]+(0,)); q=Z/4; ImageDraw.Draw(l).ellipse([(x-rx)*q,(y-ry)*q,(x+rx)*q,(y+ry)*q],fill=c); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(b*q)).resize((S,S),Image.BICUBIC))
def face(who,expr,anime=False,x=165,y=455,w=88,h=66,iris=(40,28,24),ir=.42,lid0=0,brow=INK,bw=20,bh=50,mouth=(512,650),mw=44,lip=(66,34,34),blush=0,age=0,freckle=False,rest="neutral",tilt0=0,dot=0,line=10,cross=0,lash=True,solid=False,tooth=False):
    e=E[rest] if expr=="neutral" else E[expr]; lid,tilt,low,bi,bo,mo,(gx,gy),closed=e; lid=max(lid+lid0,0) if lid<.55 else lid; tilt+=tilt0
    if anime: low*=.45
    im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); skin=(120,62,44)
    if blush:
        for s in (-1,1): glow(im,512+s*(x+45),y+h+52,62,30,(238,104,100,int(150*blush)),16)
    if anime: glow(im,512,y+h+28,14,8,skin+(120,),5)
    for s in (-1,1):
        cx=512+s*x; u=np.linspace(-1,1,90); X=cx+s*u*w      # u: -1 inner corner, 1 outer corner
        big=1.12 if expr.startswith("shock") else 1; H=h*big
        if closed:
            if closed in ("arc",): stroke(d,bz((cx-w*.9,y+16),(cx,y-H*.95),(cx+w*.9,y+16)),[8,15,8],INK)
            elif closed=="chevron": stroke(d,[(cx+s*w*.7,y-38),(cx-s*w*.5,y),(cx+s*w*.7,y+38)],[9,15,9],INK)
            elif closed=="dot": d.ellipse([(cx-20)*Z,(y-26)*Z,(cx+20)*Z,(y+26)*Z],fill=INK)
            else: stroke(d,bz((cx-s*w*.95,y+H*.15),(cx,y+H*.62),(cx+s*w*1.0,y+H*.05)),[6,14,14] if anime else [9,12,9],INK)
            if anime and lash and closed in("line","arc"):
                b=y+H*(.1 if closed=="line" else .2)
                for k in (0,1): stroke(d,[(cx+s*w*(.78+k*.2),b+6-k*4),(cx+s*w*(1.02+k*.2),b+20-k*16)],[9,3],INK)
        else:
            p=2.3 if anime else 2.05; arch=np.clip(1-np.abs(u)**p,0,1)**(.62 if anime else .5); cor=(-u*.10*H if anime else 0)      # outer corner a little higher on anime eyes
            top=y+cor-H*arch; bot=y+cor+H*arch*(.86 if anime else 1); L=y-H+2*H*lid-tilt*H*2.2*u-.10*H*(1-u*u)*(lid<.55)
            top=np.minimum(smx(top,L,10),bot+0) if lid>0 or tilt else top
            if low: bot=np.maximum(-smx(-bot,-(y+H-2*H*low-.12*H*(1-u*u)),10),top)
            P=list(zip(X,top))+list(zip(X[::-1],bot[::-1])); m=Image.new("L",(S,S),0); poly(ImageDraw.Draw(m),P,255)
            l=Image.new("RGBA",(S,S),(255,253,250,255)); q=ImageDraw.Draw(l); ix,iy=cx+gx*.55,y+gy*.5+(H*.06 if anime else 0); E_=lambda a,b,rx,ry,c:q.ellipse([(a-rx)*Z,(b-ry)*Z,(a+rx)*Z,(b+ry)*Z],fill=c)
            sc=.8 if expr.startswith("shock") else 1
            if solid:
                q.rectangle([0,0,S,S],fill=(22,15,18,255))
                for k in range(20): t=k/19; E_(cx,y+H*(.50+.18*t),w*(.80-.45*t),H*(.42-.24*t),tuple(int(22*(1-t)+iris[j]*t) for j in range(3))+(255,))
                E_(cx-w*.30+gx*.2,y-H*.40+gy*.3,w*.34,H*.23,(255,255,255,255)); E_(cx+w*.34+gx*.2,y+H*.30+gy*.2,w*.16,H*.10,(255,255,255,225))
            elif anime:
                rx,ry=w*.74*sc,H*.98*sc; dark=tuple(int(v*.38) for v in iris); E_(ix,iy,rx,ry,dark+(255,))
                for k in range(26):      # deep at the top, glowing at the bottom
                    t=k/25; c=tuple(int(dark[j]*(1-t)+min(255,iris[j]*1.45+34)*t) for j in range(3)); E_(ix,iy+ry*(.04+.30*t),rx*(.92-.40*t),ry*(.90-.42*t),c+(255,))
                E_(ix,iy-ry*.06,rx*.40,ry*.42,(20,12,16,255)); E_(ix-rx*.36,iy-ry*.42,rx*.30,ry*.25,(255,255,255,255)); E_(ix+rx*.38,iy+ry*.36,rx*.15,ry*.12,(255,255,255,235))
                sh=Image.new("RGBA",(S,S),(0,0,0,0)); poly(ImageDraw.Draw(sh),list(zip(X,top-4))+list(zip(X[::-1],top[::-1]+H*.36)),(40,22,40,130)); l.alpha_composite(sh)
            else:
                r=H*ir*sc
                if dot: ix-=s*cross; E_(ix,iy,dot*sc,dot*1.12*sc,INK+(255,)); E_(ix-dot*.34,iy-dot*.40,dot*.26,dot*.26,(255,255,255,255))
                else: E_(ix,iy,r*1.02,r*1.08,INK+(255,)) ; E_(ix,iy,r*.82,r*.88,iris+(255,)); E_(ix,iy,r*.45,r*.5,(12,8,10,255)); E_(ix-r*.32,iy-r*.38,r*.24,r*.26,(255,255,255,255))
            im.paste(l,(0,0),m); d=ImageDraw.Draw(im); n=len(u)
            if anime:
                stroke(d,list(zip(X,top)),[13,26,33,34,28] if lash else [9,17,21,20,13],INK); stroke(d,[(a_,b_-24) for a_,b_ in list(zip(X,top))[18:78]],[1,4,5,1],(120,70,60)); tp=(X[-1],top[-1]); lash and stroke(d,bz(tp,(tp[0]+s*16,tp[1]+2),(tp[0]+s*36,tp[1]-20)),[23,3],INK)
                for f in (.80,.93) if lash else (): i=int(f*(n-1)); stroke(d,bz((X[i],top[i]),(X[i]+s*14,top[i]-10),(X[i]+s*34,top[i]-22)),[13,2],INK)
                stroke(d,list(zip(X,bot))[int(n*.45):int(n*.97)],[2,6,4],(92,54,50))
            else: stroke(d,list(zip(X,top)),[line,line*1.25,line],INK); stroke(d,list(zip(X,bot)),[line,line*.9,line],INK)
            if expr=="teary" or expr.startswith("teary"): stroke(d,list(zip(X,bot-6))[10:-10],[5,9,5],(168,222,250)); d.ellipse([(cx+s*w*.5-10)*Z,(y+H+8)*Z,(cx+s*w*.5+10)*Z,(y+H+38)*Z],fill=(150,215,250,235))
        if expr=="tearyblink": d.ellipse([(cx+s*w*.5-10)*Z,(y+h+8)*Z,(cx+s*w*.5+10)*Z,(y+h+38)*Z],fill=(150,215,250,235))
        if expr=="cry": stroke(d,[(cx,y+30),(cx+s*4,y+190)],[14,24],(140,210,250,225))
        by=y-h-bh; a=(cx-s*w*.86,by-bi*.42+4); b=(cx+s*w*1.02,by-bo*.42+12); mid=((a[0]+b[0])/2+s*8,min(a[1],b[1])-17); stroke(d,bz(a,mid,b),[bw*.8,bw,bw*.72,bw*.25],brow)
        if age: stroke(d,bz((cx-s*w*.5,y+h+20),(cx+s*w*.2,y+h+30),(cx+s*w*.8,y+h+12)),[2,5,2],skin+(120,)); stroke(d,[(cx+s*(w+22),y-4),(cx+s*(w+46),y-14)],[5,2],skin+(120,)); stroke(d,[(cx+s*(w+22),y+12),(cx+s*(w+46),y+16)],[5,2],skin+(120,)); stroke(d,bz((512+s*78,mouth[1]-52),(512+s*100,mouth[1]-20),(512+s*92,mouth[1]+14)),[2,6,2],skin+(110,))
        if freckle:
            for fx,fy in ((-22,0),(4,-9),(26,4),(-2,14)): d.ellipse([(cx+fx-4)*Z,(y+h+42+fy-4)*Z,(cx+fx+4)*Z,(y+h+42+fy+4)*Z],fill=(120,66,42,200))
    X0,Y0=mouth; k=mw/44; lc=lip; P=lambda px,py:(X0+px*k,Y0+py*k)
    if mo=="neutral": stroke(d,bz(P(-34,2),P(0,9),P(34,-2)),[5,9,5],lc)
    elif mo=="smile": stroke(d,bz(P(-50,-9),P(0,34),P(50,-9)),[5,11,5],lc)
    elif mo=="smirk": stroke(d,bz(P(-42,8),P(18,20),P(52,-18)),[5,11,7],lc)
    elif mo=="flat": stroke(d,bz(P(-36,5),P(0,-3),P(36,3)),[6,10,6],lc)
    elif mo=="sad": stroke(d,bz(P(-42,18),P(0,-16),P(42,18)),[5,10,5],lc)
    elif mo=="frown": stroke(d,bz(P(-34,13),P(4,-13),P(38,7)),[7,12,6],lc)
    elif mo=="wobble": u=np.linspace(-1,1,60); stroke(d,[P(46*v,6*math.sin(v*9)) for v in u],[5,9,5],lc)
    elif mo=="cat": [stroke(d,bz(P(0,0),P(s*18,26),P(s*36,0)),[8,8,4],lc) for s in (-1,1)]
    else:      # open mouths
        t=np.linspace(0,2*math.pi,90)
        if mo in ("talk","happy","laugh","grin"):
            a,b={"talk":(40,40),"happy":(60,62),"laugh":(70,80),"grin":(58,34)}[mo]; T=bz(P(-a,-12),P(0,-2),P(a,-12)); B=bz(P(a,-12),P(a*.9,b),P(0,b)); C=bz(P(0,b),P(-a*.9,b),P(-a,-12)); M=np.concatenate([T,B,C])
        elif mo=="angry": M=np.array([P(56*np.sign(math.cos(v))*abs(math.cos(v))**.5,8+26*np.sign(math.sin(v))*abs(math.sin(v))**.5) for v in t])
        elif mo=="cry": M=np.concatenate([bz(P(-52,30),P(0,-52),P(52,30)),bz(P(52,30),P(0,22),P(-52,30))])
        else: a,b=(20,25) if mo=="o" else (28,40); M=np.array([P(a*math.cos(v),12+b*math.sin(v)) for v in t])
        m=Image.new("L",(S,S),0); poly(ImageDraw.Draw(m),M,255); l=Image.new("RGBA",(S,S),(92,26,36,255)); q=ImageDraw.Draw(l); y0,y1=M[:,1].min(),M[:,1].max()
        if tooth:      # one proud tooth, a little off centre
            if mo not in ("o","o_big"): q.rounded_rectangle([(X0+2*k)*Z,(y0-14)*Z,(X0+25*k)*Z,(y0+(y1-y0)*.50+4)*Z],radius=7*k*Z,fill=(255,250,236,255))
        elif mo in ("angry","grin"): q.rectangle([0,0,S,S],fill=(255,253,250,255))
        elif mo not in ("o","o_big"): q.rectangle([0,0,S,(y0+(y1-y0)*.30+4)*Z],fill=(255,253,250,255))
        if mo in ("talk","happy","laugh","cry"): q.ellipse([(X0-30*k)*Z,(y1-20*k)*Z,(X0+30*k)*Z,(y1+26*k)*Z],fill=(232,104,112,255))
        if mo in ("angry","grin") and not tooth: q.line([((X0-60*k)*Z,(y0+y1)/2*Z),((X0+60*k)*Z,(y0+y1)/2*Z)],fill=(170,150,150,255),width=4*Z)
        im.paste(l,(0,0),m); d=ImageDraw.Draw(im); stroke(d,np.concatenate([M,M[:1]]),[7,7],lc)
    im.resize((1024,1024),Image.LANCZOS).save(f"{OUT}/face_{who}_{expr}.png")

def _one(a): os.makedirs(OUT,exist_ok=True); face(a[0],a[1],**a[2])
def paint_all(people,looks=None):
    from multiprocessing import Pool
    with Pool(max(1,min(6,(os.cpu_count() or 2)-1))) as p: p.map(_one,[(w,e,k) for w,k in people.items() for e in looks or E])

