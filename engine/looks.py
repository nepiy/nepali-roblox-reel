"""THE LOOKS: paints the faces and clothes of the cast -> tex/*.png.   python looks.py [quick]
Change everything here for a new cast: names, eyes, colours, fabrics.  Clothes pictures: <name>_torso, <name>_sleeve, <name>_leg and any fabric."""
import sys
if __name__=="__main__":
    from paint import *; import faces
    boy=dict(anime=True,lash=False,x=140,y=500,w=82,h=76,iris=(96,66,44),bw=19,bh=22,mouth=(512,684),mw=48,lip=(56,28,26),rest="easy")
    girl=dict(anime=True,x=160,y=562,w=102,h=102,iris=(124,80,52),brow=(58,38,32),bw=9,bh=16,mouth=(512,722),mw=32,lip=(150,64,66),blush=.4,rest="soft")
    faces.paint_all(dict(boy=boy,girl=girl),["neutral","smile","smiletalk","smiletalk2","talk","talk2","happy","blink","half"] if "quick" in sys.argv else None)
    # boy: plain sky-blue sweatshirt with a coral band, dark jeans
    a,c=cloth("6FA9D6","cotton",11,folds=.13),cloth("F2785C","cotton",12,folds=.10); p=P(a.copy()); [panel(p,c,[(0,.34),(1,.34),(1,.50),(0,.50)],b) for b in (0,1)]; [ribs(p,.94,1,(62,104,140,255),b,n=60) for b in (0,1)]; p.shade(); p.save("boy_torso")
    p=P(a.copy()); [(panel(p,c,[(0,.30),(1,.30),(1,.42),(0,.42)],b),ribs(p,.92,1,(62,104,140,255),b,n=26)) for b in (0,1)]; p.shade(); p.save("boy_sleeve"); cloth("4F86B3","knit",13,folds=.04).save(O+"/boy_rib.png"); jeans("boy_leg","3A4664",(190,170,130,190),seed=14,fade=.18); cloth("5A668A","denim",15,folds=.03).save(O+"/boy_leg_cuff.png")
    # girl: marigold kurti, white trousers
    p=P(cloth("EDA53A","cotton",21,folds=.10)); [p.d.ellipse([x*64+32*(y%2)-7,y*64+25,x*64+32*(y%2)+7,y*64+39],fill=(255,240,206,255)) for x in range(17) for y in range(16)]; p.save("girl_print"); cloth("FBF6EC","cotton",22,folds=.16).save(O+"/girl_white.png"); cloth("EFE4CE","cotton",24,folds=.03).save(O+"/girl_white_cuff.png"); cloth("B8432F","cotton",23,folds=.06).save(O+"/girl_edge.png")
    bricks(); rooftiles(); dhaka(31).save(O+"/dhaka.png"); words.sign(O+"/sign.png",1024,384,[("चिया पसल",210,512,192,"FFF6DC")],bg="2C6E63"); print("looks painted")
