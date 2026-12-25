"""Looks for problems in the finished frames, and makes numbered contact sheets.   python check.py [frames]   |   python check.py sheet <folder> [every]"""
import os,sys,glob,numpy as np,clock as c
from multiprocessing import Pool; from PIL import Image,ImageDraw
D=sys.argv[1] if len(sys.argv)>1 else "frames"; cuts={round(v*30) for v in c.START.values()}
def one(f):
    p=f"{D}/{f:05d}.jpg"
    if not os.path.exists(p): return f,"missing",None
    try: im=Image.open(p); im.load()
    except Exception as e: return f,"unreadable "+str(e)[:40],None
    return f,None if im.size==(1080,1920) else f"size {im.size}",np.asarray(im.convert("RGB").resize((54,96),Image.BOX),np.float32)
def sheet(d,every=1,w=270,h=480,cols=7,rows=2):
    F=sorted(f for f in glob.glob(d+"/*.jpg") if os.path.basename(f)[:5].isdigit())[::every]
    for p in range(0,len(F),cols*rows):
        S=Image.new("RGB",(cols*(w+4),rows*(h+4)))
        for i,f in enumerate(F[p:p+cols*rows]): n=int(os.path.basename(f)[:5]); im=Image.open(f).convert("RGB").resize((w,h),Image.LANCZOS); ImageDraw.Draw(im).text((5,4),f"{n} {c.shot_at(n/30)}",fill="white",stroke_width=2,stroke_fill="black"); S.paste(im,(i%cols*(w+4),i//cols*(h+4)))
        S.save(f"{d}/sheet{p//(cols*rows)}.jpg",quality=90); print(f"{d}/sheet{p//(cols*rows)}.jpg")
if __name__=="__main__":
    if D=="sheet": sheet(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1); sys.exit()
    with Pool(max(1,min(6,(os.cpu_count() or 2)-1))) as p: R=p.map(one,range(c.LAST+1),chunksize=16)
    bad=[(f,e) for f,e,_ in R if e]; print("frames",c.LAST+1,"problems",len(bad),bad[:12]); A={f:a for f,_,a in R if a is not None}; print("dark or flat:",[f for f,a in A.items() if a.mean()<25 or a.std()<12][:12]); d={f:float(np.abs(A[f]-A[f-1]).mean()) for f in A if f-1 in A}
    print("jumps (camera changes inside a shot are fine, snapping poses are not):",[(f,round(d[f],1),c.shot_at(f/30)) for f in d if f not in cuts and f-1 in d and f+1 in d and d[f]>6 and d[f]>3.5*max(.6,min(d[f-1],d[f+1]))])
    print("flicker:",[(f,c.shot_at(f/30)) for f in A if f-1 in A and f+1 in A and f not in cuts and f+1 not in cuts and np.abs(A[f+1]-A[f-1]).mean()*2.2+.8<np.abs(A[f]-(A[f-1]+A[f+1])/2).mean()][:20]); print("still:",[f for f in d if d[f]<.02][:12]); sys.exit(bool(bad))
