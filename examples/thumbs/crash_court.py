"""CRASH COURT - thumbnail (1280x720) rebuilt with the channel's own look instead of an AI image:
procedural low-poly boxes (nightkit zrender), PS1 colour reduction + ordered dither at 320x180, nearest-neighbour x4,
labels and title in the channel's 5x7 pixel font. Run: python examples/thumbs/crash_court.py [out.png]"""
import os, sys, math
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path.insert(0,ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, quad
from nightkit.engine import box as _ebox
from nightkit.zraster import zrender
from nightkit import post, font

IW,IH,S=320,180,4; W,H=IW*S,IH*S
def box(x0,x1,y0,y1,z0,z1,col,emit=False,xf=None):
    Q=_ebox(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1),col,xf=xf,emit=emit)
    for q in Q: q['wind']=-1
    return Q
def flat(x0,x1,z0,z1,y,col,emit=False):
    q=quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],col,emit); q.pop('wind',None); return [q]

ASPH=(80,84,94); ASPH2=(72,76,86); WALK=(150,152,158); WALK_D=(128,130,138); GRASS=(92,150,70); GRASS2=(82,138,62)
WHITE=(225,226,228); YEL=(226,180,46)
R=7.0                                                   # half width of each road (two lanes each way)
def ground():
    Q=[]
    Q+=flat(-60,60,-60,60,0.0,ASPH)
    for sx in (-1,1):                                   # four corner blocks: sidewalk + grass
        for sz in (-1,1):
            x0,x1=sorted((sx*R,sx*60)); z0,z1=sorted((sz*R,sz*60))
            Q+=box(x0,x1,0,0.18,z0,z1,WALK)
            gx0,gx1=sorted((sx*(R+2.2),sx*60)); gz0,gz1=sorted((sz*(R+2.2),sz*60))
            Q+=box(gx0,gx1,0.18,0.24,gz0,gz1,GRASS if (sx*sz)>0 else GRASS2)
    # lane markings
    for axis in ('x','z'):
        for side in (-1,1):
            a,b=(R+2.0,60)
            lo,hi=sorted((side*a,side*b))
            for off in (-0.18,0.18):                    # double yellow centre line
                if axis=='x': Q+=flat(lo,hi,off-0.08,off+0.08,0.06,YEL,True)
                else: Q+=flat(off-0.08,off+0.08,lo,hi,0.06,YEL,True)
            for k in np.arange(a,b,4.0):               # white dashed lane lines
                k0,k1=sorted((side*k,side*(k+2.0)))
                for lane in (-R/2,R/2):
                    if axis=='x': Q+=flat(k0,k1,lane-0.1,lane+0.1,0.06,WHITE,True)
                    else: Q+=flat(lane-0.1,lane+0.1,k0,k1,0.06,WHITE,True)
            s0,s1=sorted((side*(R+0.6),side*(R+1.2)))   # stop line on the incoming half
            if axis=='x': Q+=flat(s0,s1,0 if side>0 else -R,R if side>0 else 0,0.07,WHITE,True)
            else: Q+=flat(-R if side>0 else 0,0 if side>0 else R,s0,s1,0.07,WHITE,True)
    return Q
def car(x,z,yaw,col):
    c,s=math.cos(yaw),math.sin(yaw)
    def xf(p): px,py,pz=p; return (x+px*c-pz*s,py,z+px*s+pz*c)
    dark=tuple(int(v*0.62) for v in col)
    Q=box(-2.2,2.2,0.45,1.25,-1.0,1.0,col,xf=xf)+box(-1.2,1.1,1.25,1.95,-0.92,0.92,col,xf=xf)
    Q+=box(-1.15,1.05,1.3,1.9,-0.94,0.94,(40,48,62),xf=xf)                       # windows band
    Q+=box(-1.25,1.15,1.95,2.02,-0.9,0.9,dark,xf=xf)                             # roof edge
    for wx in (-1.4,1.4):
        for wz in (-1.0,1.0): Q+=box(wx-0.45,wx+0.45,0.0,0.75,wz-0.22,wz+0.22,(28,28,32),xf=xf)
    Q+=box(2.2,2.25,0.75,0.95,-0.85,-0.55,(255,236,170),emit=True,xf=xf)+box(2.2,2.25,0.75,0.95,0.55,0.85,(255,236,170),emit=True,xf=xf)
    Q+=box(-2.25,-2.2,0.8,0.95,-0.85,-0.55,(200,40,40),emit=True,xf=xf)+box(-2.25,-2.2,0.8,0.95,0.55,0.85,(200,40,40),emit=True,xf=xf)
    return Q
def tree(x,z,s=1.0):
    return box(x-0.3*s,x+0.3*s,0.2,1.8*s,z-0.3*s,z+0.3*s,(96,66,40))+box(x-1.3*s,x+1.3*s,1.6*s,3.4*s,z-1.3*s,z+1.3*s,(66,128,56))+box(x-0.9*s,x+0.9*s,3.4*s,4.3*s,z-0.9*s,z+0.9*s,(78,146,64))
def lamp(x,z,ax,az):
    return box(x-0.15,x+0.15,0.2,6.0,z-0.15,z+0.15,(110,112,120))+box(min(x,x+ax),max(x,x+ax)+0.15,5.85,6.1,min(z,z+az)-0.1,max(z,z+az)+0.1,(110,112,120))+box(x+ax-0.4,x+ax+0.4,5.6,5.9,z+az-0.25,z+az+0.25,(255,226,150),emit=True)
def signal(x,z):
    return box(x-0.15,x+0.15,0.2,4.2,z-0.15,z+0.15,(90,92,100))+box(x-0.4,x+0.4,4.2,5.9,z-0.35,z+0.35,(36,36,40))+box(x-0.22,x+0.22,5.3,5.7,z+0.36,z+0.4,(230,50,40),emit=True)+box(x-0.22,x+0.22,4.5,4.9,z+0.36,z+0.4,(40,60,40))
def stop_sign(x,z):
    Q=box(x-0.1,x+0.1,0.2,3.0,z-0.1,z+0.1,(140,142,150))
    r=0.75; pts=[(x,3.2+r*math.sin(a),z+r*math.cos(a)) for a in np.linspace(0,2*math.pi,9)[:-1]+math.pi/8]
    for i in range(8):                                  # octagon as a fan of quads, both sides
        p0,p1=pts[i],pts[(i+1)%8]; c=(x,3.2,z)
        q=quad([c,p0,p1,p1],(205,40,38)); q.pop('wind',None); Q.append(q)
    return Q
def scene():
    Q=ground()
    Q+=car(10.5,-3.5,math.pi,(40,84,210))              # blue car (screen bottom-left), heading -x toward the crossing
    Q+=car(3.5,10.5,-math.pi/2,(210,44,40))             # red car (screen bottom-right), heading -z toward the crossing
    Q+=car(-3.5,-16.0,math.pi/2,(170,172,180))          # grey traffic far away
    Q+=car(-17.0,3.5,0.0,(160,162,170))
    for x,z,s in ((-13,-13,1.1),(13,-13,1.0),(-14,14,1.0),(16,16,1.2),(-24,-6,0.9),(9,-24,0.9)): Q+=tree(x,z,s)
    Q+=lamp(-8.4,-8.4,1.6,0)+lamp(8.4,-8.6,0,1.6)+signal(-8.2,8.2)+signal(8.2,-8.2)+stop_sign(8.8,9.4)
    return Q

def render():
    Rr=Renderer(IW,IH,fog=(150,170,190))
    cam=Camera.look((22,20,22),(3.5,0,3.5))
    img,_=zrender(Rr,cam,[scene()],[((-30,60,20),(255,248,230),1.1)],fov=50,fog_start=60,fog_end=140,ambient=0.5)
    return post.ps1(img)
def label(d,x,y,parts,px=4):
    w=sum(font.width(s,1)*px for s,_ in parts)+(len(parts)-1)*8*px+20; h=7*px+16
    d.rectangle([x,y,x+w,y+h],fill=(250,250,248),outline=(30,30,36),width=4); cx=x+10
    for i,(s,col) in enumerate(parts):
        font.text(d,s,cx,y+8,col,px,None); cx+=font.width(s,1)*px
        if i<len(parts)-1: d.rectangle([cx+3*px,y+8,cx+3*px+px-1,y+8+7*px],fill=(30,30,36)); cx+=8*px
def big(d,s,cy,px,col=(255,255,255)):
    x=(W-font.width(s,1)*px)//2; o=max(4,px//2)
    for ox in range(-o,o+1,2):
        for oy in range(-o,o+1,2): font.text(d,s,x+ox,cy+oy,(24,26,34),px,None)
    font.text(d,s,x,cy,col,px,None)
def main(out):
    im=Image.fromarray(post.upscale(render(),S).astype(np.uint8)); d=ImageDraw.Draw(im)
    big(d,'CRASH COURT',40,16); big(d,"WHO'S AT FAULT?",180,9)
    label(d,70,440,[('BLUE CAR',(40,84,210)),('35 MPH',(30,30,36))]); label(d,W-470,560,[('RED CAR',(210,44,40)),('40 MPH',(30,30,36))])
    im.save(out); print(out)
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'deliverables','crash_court_thumb.png'))
