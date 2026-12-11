"""CAST CATALOG - one still of the batch characters (11 Dec 2026): town_guard, hero_clone (red / green), tavern_keeper, escort_npc,
tutorial_rat (walking + sitting with the stopwatch). Out: ../renders/catalog/cast_v2.png.   python tools/cast_catalog.py"""
import os,sys; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); os.chdir(ROOT); sys.path.insert(0,os.path.join(ROOT,'examples')); sys.path.insert(0,ROOT)
from sh_common import *
import scenes.moonlit_courtyard as MC
from scenes.kit import box
from nightkit.ps1 import render_textured
from assets.town_guard import GUARD, town_guard
from assets.hero_clone import hero_clone
from assets.tavern_keeper import KEEPER, keeper, coffee_mug
from assets.escort_npc import NOBLE, escort_npc
from assets.tutorial_rat import tutorial_rat
W2,H2=320,180
R=Renderer(W2,H2,fog=(26,24,40))
def pose(spec,g,base,yaw,t=1.0,**kw):
    P=body.Performer(spec,[(-5,g)]).at(t); P['base']=base; P['yaw']=yaw+PI; P['cape_t']=t; P.update(kw); return P
A_=body.arm
Q=[]
Q+=town_guard(pose(GUARD,dict(r=A_(0.2,-0.2,0.25,palm=(-1,0,0),fingers='fist'),l=body.mirror(body.REST),face=('neutral',dict(eyesR=0.3,eyesL=0.3))),(-2.6,0,6.0),0.25),1.0,'hand',True)
Q+=hero_clone(pose(KS,dict(body.GESTURES['proud']),(-1.3,0,6.2),0.1),'red')
Q+=hero_clone(pose(KS,dict(body.GESTURES['wave']),(0.0,0,6.3),-0.1),'green')
Q+=keeper(pose(KEEPER,dict(r=A_(0.16,-0.05,0.3,palm=(-1,0.3,0.3),fingers='fist'),l=body.mirror(body.REST),face='deadpan'),(1.3,0,6.2),-0.2))
P=pose(NOBLE,dict(r=body.REST,l=body.mirror(body.REST),face=('smug',dict(smR=0.6))),(2.6,0,6.0),-0.35); Q+=escort_npc(P,1.0)
Q+=tutorial_rat((-0.6,0,4.9),PI+0.4,1.0,t=1.0)+tutorial_rat((0.7,0,4.8),PI-0.5,1.0,t=1.4,sit=1.0,stopwatch=True)
L=[((0,4,2),(255,246,230),3.0),((-3,3,4),(200,210,255),1.5),((3,3,4),(255,220,200),1.5)]
floor=box(-6,6,-0.02,0.0,2,12,(60,58,72))+box(-6,6,0,6,11.5,11.6,(40,38,60))
img,vi,zb=render_textured(R,Camera.look((0,1.35,0.9),(0,1.0,6.0)),[floor,Q],L,fov=72,fog_start=20,fog_end=40,ambient=0.3,return_z=True)
from nightkit import post
arr=post.upscale(post.ps1(img),6); im=Image.fromarray(arr.astype('uint8'))
d=ImageDraw.Draw(im)
for x,s in ((60,'TOWN GUARD'),(330,'HERO CLONE R'),(660,'HERO CLONE G'),(1050,'TAVERN KEEPER'),(1450,'ESCORT NPC')):
    font.text(d,s,x,40,(255,214,70),4,(0,0,0))
font.text(d,'TUTORIAL RATS',760,1000,(255,214,70),4,(0,0,0))
os.makedirs('../renders/catalog',exist_ok=True); im.save('../renders/catalog/cast_v2.png'); print('ok')
