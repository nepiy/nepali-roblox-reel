"""THE CAST: one function per character.   Run looks.py first.   blender -b -P cast.py -- <lineup | heads | name> [scale] -> pictures/look_<which>.png
Give everyone their own face, hair outline, build and clothes.  boy() and girl() are plain examples: replace them."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shapes import *
def hair_boy(J):      # short layered crop, a loose fringe swept to one side
    H,rh=bare(J); g=np.random.default_rng(21); hl=HR.line(.088,.062,-.004,-.040); HR.shell(rh,hl,H,mat("scalp boy","1C1512",.8),.012); c=way(170,74)
    L=crop(rh,c,g,20,-10,-30,((28,-3,.014,.028,.008,.004),(24,10,.028,.030,.010,.012),(18,26,.040,.031,.011,.020),(12,46,.047,.030,.011,.026)),twist=(6,20))+temple(rh,c,g,.018,.020,.008)
    for a in np.linspace(-34,38,10): L.append((over(rh,topd(a*.6-10,30),way(a+12,g.uniform(15,23)),[.030,.046,.040,.014],g.uniform(-.10,-.02)),.026*g.uniform(.85,1.15),.011,g.uniform(-.4,1)))
    HR.mass("hair",rh,L,H,HR.softpaint("hair boy",.7),"0E0A09","43332B",full=.42)
def hair_girl(J):      # smooth shoulder-length bob, ends turned in, soft fringe
    H,rh=bare(J); g=np.random.default_rng(9); hl=HR.line(.094,.060,-.010,-.070); HR.shell(rh,hl,H,mat("scalp girl","2E1C16",.8),.014); L=[]
    for q in (-1,1):
        m=A(q,1,1)
        for lay,(step,z1,lift,w) in enumerate(((13,-.165,.020,.044),(15,-.150,.032,.044),(18,-.135,.042,.042))):
            for az in np.arange(58+lay*5,184,step):
                a=math.radians(az); x,y=math.sin(a),-math.cos(a)*.84; r=.140+lift*.5; P=[surf(rh,min(az,150)*.4+4,84,.020+lift*.4),surf(rh,az*.95,58,lift+.010),surf(rh,az,28,lift+.010),surf(rh,az,-2,lift+.004),A(x*(r+.006),y*(r+.006),-.075),A(x*(r+.004),y*(r+.004),z1+.030),A(x*(r-.020),y*(r-.020),z1+g.uniform(-.006,.006))]
                L.append((spline(P,28)*m,w,.012,g.uniform(-.7,.6)+lay*.2))
    for a in np.linspace(-40,40,13): L.append((over(rh,topd(a*.5,24),way(a*1.05,g.uniform(13,18)-(5 if abs(a)>30 else 0)),[.026,.040,.034,.012],.02*np.sign(a)),.026*g.uniform(.9,1.1),.010,g.uniform(-.4,.9)))
    HR.mass("hair",rh,L,H,HR.softpaint("hair girl",.62),"1C100C","6A4332",full=.55)
def boy(x=0,**k):
    head(3.0)
    def f():
        J=build("boy",x,**{**dict(skin="D9A077",scale=1.0),**k}); shirt(J,"boy",1.06); baggy(J,"boy_leg",hem=1.02,shoe="F6F2E8",sole="F2785C",trim="3A4664"); neckring(J["body"],"boy_rib",C.T[2]+.02,.40,.10); hair_boy(J); return J
    return shaped(rounded(f),1.72,.90,.78,(1.30,1.24,1.32))
def girl(x=0,**k):      # slim, smooth body with rounded C-shaped hands
    head(2.35)
    def f():
        J=build("girl",x,**{**dict(skin="E3B088",scale=.95),**k}); figure(J,None,"E3B088",chest=.96,waist=.68,hip=.96,arm=.33,tall=1.22); B=J["body"]; a=.33*.62; u=AL*.78
        cyl(loft("kurti",[(.02,1.07,.70,0),(.10,1.05,.68,0),(.50,.94,.62,0),(.84,.80,.55,0),(1.14,.90,.59,0),(1.42,1.02,.64,-.02),(1.64,.96,.57,-.01),(1.76,.74,.50,0)],X(),B,n=2.4,N=64),"girl_print",ku=4,kv=.55)
        k_=np.linspace(-.95,.08,14); coattail(J,cyl(openloft("skirt",[(z,float(np.interp(z,[-.95,-.45,.08],[1.36,1.22,1.07])),float(np.interp(z,[-.95,-.45,.08],[1.02,.86,.70])),0,-1.5) for z in k_],X(),B,n=2.4,thick=.035),"girl_print",ku=4,kv=.55),lap=(.62,.335)); coattail(J,cyl(openloft("skirthem",[(z,1.40-.02*i,1.06-.02*i,0,-1.5) for i,z in enumerate((-.99,-.92,-.85))],X(),B,n=2.4,thick=.045),"girl_edge"),lap=(.635,.35))      # the skirt drapes over her lap when she sits
        for S,q in (("L",-1),("R",1)):
            sh=J["shoulder"+S]; cyl(loft("sleeve",[(.27,a*.5,a*.45,0),(.23,a*1.4,a*1.2,0),(.13,a*1.8,a*1.5,0),(0,a*1.74,a*1.6,0),(-u*.42,a*1.62,a*1.55,0),(-u*.44,a*1.2,a*1.2,0)],X(),sh,n=2.1,N=32),"girl_print",ku=2,kv=.55).location.x=-q*.03; t=c=LL*.5
            for j in ("hip","knee"): [bpy.data.objects.remove(o) for o in list(J[j+S].children) if o.type=="MESH"]
            trouser(J,S,q,"girl_white",.45,.52,.98,t,c); kn=J["knee"+S]; block("shoe",(.40,.60,.20),mat("shoe girl","B8432F",.5),kn,(0,-.12,-c+.04),r=.09,n=4); block("sole",(.44,.66,.10),mat("sole girl","F3E6D0",.6),kn,(0,-.12,-c-.06),r=.04,n=4)
        hair_girl(J); return J
    return shaped(rounded(f),1.5,.78,.6,(1.34,1.28,1.26))
PEOPLE=dict(boy=boy,girl=girl)
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]; which=a[0]; q=float(a[1]) if len(a)>1 else .7; bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(2); R=lambda w,h:(int(w*q),int(h*q)); os.makedirs(HERE+"/pictures",exist_ok=True); fs=list(PEOPLE.values()) if which in ("lineup","heads") else [PEOPLE[which]]*4; n=len(fs); gap=3.3 if which=="heads" else 4.0
    for i,f in enumerate(fs): put(f(),(i-(n-1)/2)*gap,0,0,0 if which=="lineup" else -14 if which=="heads" and i%2==0 else 14 if which=="heads" else (0,-35,-90,180)[i])      # one name: front, three-quarter, side, back
    expressions(); [mood(J,"neutral") for J in CAST]; bpy.context.view_layer.update(); z=max(J["face"].matrix_world.translation.z for J in CAST); w=max(n,2)
    if which=="heads": studio((0,-6-3.6*w,z+.3),(0,0,z-.3),50,R(560*w,900),"E9C893")
    else: studio((0,-12-4.4*w,4.6),(0,0,3.6),52,R(520*w,1100),"E9C893")
    bpy.context.scene.render.filepath=f"{HERE}/pictures/look_{which}.png"; bpy.ops.render.render(write_still=True); print("done",which)
