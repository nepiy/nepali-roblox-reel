"""THE PLACES: one function per place.   blender -b -P places.py -- <place>:<view> <light> [scale] -> pictures/place_<place>_<view>_<light>.jpg
Every camera direction needs something behind it.  lane() is a plain example: replace it."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scenery import *
CAMS=dict(lane=[((0,-11,4.4),(0,4,4.0),30),((5,9,4.6),(-1,-6,3.8),30)])
def lane(kind="day"):
    """A wide village lane: brick houses on both sides, trees, flags, marigolds, wooded hills and snow peaks."""
    light(kind); ground("8FB565"); stones(-6,6,-26,34)
    for i,y in enumerate((-20,-9,2,13,24)): house(-12.5,y,90,"brick" if i%2 else "F1E2C4",2); house(12.5,y+3,-90,"EBC9A0" if i%2 else "brick",2)
    for x,y,s in ((-7.6,8,1.0),(7.8,-5,.95),(-7.4,-14,1.0),(8,20,1.1),(-6,36,1.5),(5,38,1.6),(-5,-32,1.5),(6,-34,1.6)): tree(x,y,s)
    for x,y,c in ((-6.6,3,"2F8FC4"),(6.7,2,"E8542F"),(-6.6,-6,"57A845"),(6.7,11,"2F8FC4")): tin(x,y,0,c)
    for y in (6,17): flags((-9,y,10.5),(9,y+1,10.5),1.4)
    forest(-70,120,90,50,34,1); forest(75,125,90,50,38,2); forest(0,-120,150,50,32,3); mountains(330,2.2,((-90,62,.9),(-40,84,.8),(10,70,.9),(55,96,.75),(105,66,.9)))
    m=mat("sign board","FFFFFF",.8); m=tex("sign"); o=mesh("pic sign",[(-1.9,0,-.7),(1.9,0,-.7),(1.9,0,.7),(-1.9,0,.7)],[(0,1,2,3)],m,None,(-8.75,2,6.1),(0,0,90),uv=lambda c,p:(c.x/3.8+.5,c.z/1.4+.5)); o.location.x=-8.55
def place(kind,name="lane",view=0):
    globals()[name](kind); p,q,l=CAMS[name][view]; camera(p,q,l); haze=dict(day=(.74,.86,.95),sunset=(1,.72,.55)).get(kind,(1,.82,.66)); finish(haze,40,420,.62,focus=11,blur=1.4)
if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]; n,_,v=a[0].partition(":"); kind=a[1]; bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(2); place(kind,n,int(v or 0)); sc=bpy.context.scene; sc.render.resolution_percentage=int(float(a[2] if len(a)>2 else .4)*100); os.makedirs(HERE+"/pictures",exist_ok=True); sc.render.image_settings.file_format="JPEG"; sc.render.filepath=f"{HERE}/pictures/place_{n}_{v or 0}_{kind}.jpg"; bpy.ops.render.render(write_still=True); print("done",a[0])
