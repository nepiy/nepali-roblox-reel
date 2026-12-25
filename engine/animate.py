"""THE ACTING: one function per shot in story.py.  People face whoever they talk to, never the camera.
Poses are ((raise, spread, elbow) for the right arm, the same for the left).  See stage.py for every helper."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import stage
from cast import boy,girl
from places import place
def build(kind):
    P["A"]=boy(); P["B"]=girl(); scenery(lambda:place(kind))
WAVE=((150,-14,30),(10,0,10)); AX,BX=(-1.75,0),(1.75,.2)
def two(a="smile",b="smile"): A=place_("A",*AX,0,toward(*AX,*BX)-18,a); B=place_("B",*BX,0,toward(*BX,*AX)+18,b); return A,B
place_=stage.place      # stand someone at x,y,z, turned to yaw degrees
def s1(t,d):
    A,B=two(); u=t-at("a01"); sign(A,u,[(-.15,WAVE),(1.1,REST)],.25); add(A,"shoulderR",0,0,14*sin(t*13)*(0<u<1.0)); nod(A,u,1.2,1,8); arms(B,((34,14,46),(34,14,46))); head(B,0,5*sin(t*2)); push((.3,-11.5,4.6),(0,1,4.0),32,t,d,.08)
def s2(t,d):
    A,B=two(b="happy" if t>.9 else "smile"); u=t-at("b01"); sign(B,u,[(-.1,((60,24,50),(34,14,46))),(.8,((34,14,46),(34,14,46)))],.25); nod(B,u,.2,2,8); push((-3.4,-6.2,5.0),(1.45,.3,4.35),38,t,d,.08)
if __name__=="__main__": run({"1_wide":s1,"2_her":s2},build)
