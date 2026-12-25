"""One caption word at a time over the rendered frames, then the finished video.   python captions.py frames audio/mix.wav out.mp4 [frame numbers -> stills into the folder out.mp4]
python captions.py cover <raw picture> <out.jpg>  adds the cover title from story.py."""
import sys,os,math,subprocess,clock,story
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
FPS=30; W,H=1080,1920; N=round(clock.END*FPS); BASE,SIZE,GAP=1390,150,24; _F="/System/Library/Fonts/Supplemental/Futura.ttc"; FONT=(_F,4) if os.path.exists(_F) else (os.path.join(clock.HERE,"fonts","Poppins-ExtraBold.ttf"),0)
COL={"":"#FFFFFF","Y":"#FFE12E","R":"#FF5A4D","G":"#3BE477","O":"#FFB82E","B":"#6FD3FF","P":"#FF8FC7"}; cache={}
def words(ws,end,least=.24):
    """A word too short to read shares the screen with its neighbour."""
    out=[]
    for q,e in zip(ws,[q[1] for q in ws[1:]]+[end]):
        if out and out[-1][1]-out[-1][0][0][1]<least: out[-1][0].append(q); out[-1][1]=e
        else: out.append([[q],e])
    if len(out)>1 and out[-1][1]-out[-1][0][0][1]<least: l=out.pop(); out[-1][0].extend(l[0]); out[-1][1]=l[1]
    return out
SHOW=[g for (ws,e),n in zip(clock.CAP,[c[0][0][1] for c in clock.CAP[1:]]+[clock.END]) for g in words(ws,min(e,n))]
def text(s,size,col):
    k=(s,size,col)
    if k not in cache: f=ImageFont.truetype(FONT[0],size,index=FONT[1]); e=max(6,size//11); x0,_,x1,_=f.getbbox(s,stroke_width=e); _,y0,_,y1=f.getbbox("H",stroke_width=e); im=Image.new("RGBA",(round(x1-x0)+8,round(y1-y0)+2*(size//6)),(0,0,0,0)); ImageDraw.Draw(im).text((4-x0,size//6-y0),s,font=f,fill=col,stroke_width=e,stroke_fill="#000000"); cache[k]=im
    return cache[k]
def row(ws):
    z=SIZE
    while True:
        g=[text(q[0],z,COL[q[2]]) for q in ws]; w=sum(x.width for x in g)+GAP*(len(g)-1)
        if w<=960: break
        z-=4
    pic=Image.new("RGBA",(w,g[0].height),(0,0,0,0)); x=0
    for p in g: pic.alpha_composite(p,(x,0)); x+=p.width+GAP
    return pic
def frame(a):
    f,src=a; t=f/FPS; im=Image.open(f"{src}/{min(f,clock.LAST):05d}.jpg").convert("RGB"); im=im if im.size==(W,H) else im.resize((W,H),Image.BICUBIC); w=max([0]+[.75*(1-abs(t-q)/(.16 if t>=q else .07)) for q in story.FLASHES(clock)])
    if story.FREEZE and t>=clock.STOP: u=t-clock.STOP; z=1+.10*min(1,u/.10)+.012*u; cw,ch=W/z,H/z; im=im.resize((W,H),Image.BICUBIC,box=((W-cw)*.5,(H-ch)*.35,(W-cw)*.5+cw,(H-ch)*.35+ch)); w=max(w,.6*(1-u/.18))      # the freeze: a small punch in
    if w>.01: im=Image.blend(im,Image.new("RGB",im.size,"#FFFFFF"),w)
    q=sum(k*math.exp(-12*(t-a_))*math.sin((t-a_)*60) for a_,k in story.JOLTS(clock) if a_<=t<a_+.4)*14
    if abs(q)>.3: im=im.resize((W,H),Image.BICUBIC,box=(8,14+q,W-8,H-14+q))
    for i,(ws,e) in enumerate(SHOW):
        s=ws[0][1]
        if s-.01<=t<e-.01: x=t-s+1/FPS; k=1-.5*math.exp(-14*x)*math.cos(20*x); u=min(1,(e-t)/min(.12,.3*(e-s))); u=1-(1-u)**2; k*=.7+.3*u; al=u*min(1,x/.06); p=row(ws); p=p.resize((round(p.width*k),round(p.height*k)),Image.LANCZOS) if abs(k-1)>.003 else p; im.paste(p,(round(W/2-p.width/2),round(BASE-p.height/2)),p.getchannel("A").point(lambda v:int(v*al)) if al<.99 else p)
    return im
if __name__=="__main__":
    a=sys.argv[1:]
    if a[0]=="cover":
        im=Image.open(a[1]).convert("RGB").resize((W,H),Image.LANCZOS); im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.05)).enhance(1.08)
        for s,y,z,c in story.COVER["title"]: p=text(s,z,c); im.paste(p,(round(W/2-p.width/2),round(y-p.height/2)),p)
        im.save(a[2],quality=95); sys.exit()
    src,mix,out=a[:3]
    if len(a)>3: os.makedirs(out,exist_ok=True); [frame((f,src)).save(f"{out}/{f:05d}.jpg") for f in map(int,a[3:])]; sys.exit()
    from multiprocessing import Pool
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",mix,"-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",out],stdin=subprocess.PIPE)
    with Pool(max(1,min(6,(os.cpu_count() or 2)-1))) as pool:
        for im in pool.imap(frame,((f,src) for f in range(N)),chunksize=4): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
