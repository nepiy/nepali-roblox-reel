"""Nepali and English lettering with correct joined letters on any computer (Pillow alone puts the short-i sign in the wrong place).
mask(text,size) -> grey picture of the words.  sign("tex/name.png",1024,512,[(text,size,x,y,"RRGGBB")],bg="RRGGBB" or None) paints a sign."""
import os,numpy as np,uharfbuzz as hb,freetype as ft
from PIL import Image
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts","Poppins-ExtraBold.ttf")
def mask(text,size,font=FONT):
    f=hb.Font(hb.Face(hb.Blob.from_file_path(font))); up=f.face.upem; b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(f,b); face=ft.Face(open(font,"rb")); face.set_pixel_sizes(0,size); k=size/up; x=0; G=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        face.load_glyph(i.codepoint,ft.FT_LOAD_RENDER|ft.FT_LOAD_NO_HINTING); g=face.glyph; m=g.bitmap
        if m.width: G.append((round(x+p.x_offset*k)+g.bitmap_left,-round(p.y_offset*k)-g.bitmap_top,np.array(m.buffer,np.uint8).reshape(m.rows,m.pitch)[:,:m.width]))
        x+=p.x_advance*k
    x0=min(a for a,_,_ in G); y0=min(b for _,b,_ in G); out=np.zeros((max(b+m.shape[0] for _,b,m in G)-y0,max(a+m.shape[1] for a,_,m in G)-x0),np.uint8)
    for a,b_,m in G: s=out[b_-y0:b_-y0+m.shape[0],a-x0:a-x0+m.shape[1]]; np.maximum(s,m,out=s)
    return Image.fromarray(out)
def sign(path,w,h,lines,bg=None):
    im=Image.new("RGBA",(w,h),"#"+bg if bg else (0,0,0,0))
    for t,s,x,y,c in lines: m=mask(t,s); im.paste(Image.new("RGBA",m.size,"#"+c),(round(x-m.width/2),round(y-m.height/2)),m)
    os.makedirs(os.path.dirname(path) or ".",exist_ok=True); im.save(path)
