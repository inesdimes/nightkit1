"""Continuous Marcel set and phone-sized asset previews.

Metres, Y up. -X is the playable meadow and +X is the unfinished map.
The same geometry and lights are present as the lens crosses X=0.
"""
import argparse
from functools import lru_cache
import math
from pathlib import Path

import numpy as np

from examples import dragon_taxes, gorm_environment as meadow, invisiblewall_assets as cast
from nightkit import fx, hd
from nightkit.engine import Camera, Renderer, transform
from nightkit.zraster import zrender

V = np.array
I = np.eye(3)
TAU = math.tau
UP = V((0.,1.,0.))
WALL_X = cast.WALL_X
FLOOR_Y = 0.
VOID_Y = -.18
AMBIENT = .48
SKY = (157,184,203)
MARCEL_SPOT = (.410,VOID_Y,.0)
KNIGHT_SPOT = (-.72,0.,-.26)
CASTLE = cast.CASTLE_BASE
TODO_TREE = cast.TODO_BASE
WALL_CONTACT = (WALL_X,1.37,.018)
BOX_CENTER = (.024,1.17,.037)
CASTLE_TRIP = tuple(cast.castle_anchors(CASTLE)["trip"])
PLAYABLE = (-16.,0.,-12.,13.)
LIGHTS = (
    ((-17.,21.,-12.),(255,235,205),91.),
    ((-2.3,3.5,-3.3),(247,227,206),1.04),
    ((3.2,3.7,1.2),(190,197,255),1.29),
)
OPENING = ((-1.80,.73,-1.93),(.00,1.24,.56),58.)
REVEAL = ((4.77,1.75,-2.55),(1.81,1.26,.38),65.)
PROFILE = ((.54,1.47,-2.31),(-.12,1.18,.12),53.)
MIME_CLOSE = ((-1.34,1.50,-1.52),(.22,1.25,.04),49.)
BLINK_CAMERA = ((-.96,1.61,-1.83),(.19,1.30,.10),48.)
BOX_CAMERA = ((-.86,1.92,-2.38),(.12,1.20,.08),55.)
FALL_CAMERA = ((3.74,1.34,-2.48),(1.84,.86,.25),59.)
GRASS = ((116,152,91),(131,166,97),(124,158,93),(108,148,89),(150,173,104))
LEAF = ((89,134,74),(105,150,80),(123,153,76))
STONE = ((138,139,128),(141,146,132),(121,131,121))
GRID = (97,96,126)


def _face(q,points,color,*,emit=False):
    f = hd.face(points,color,emit=emit)
    if f is not None:
        if emit:
            f["nobias"] = True
        q.append(f)


def _area(meadow_side=True):
    rng = np.random.default_rng(123)
    left,right = (-21.,0.) if meadow_side else (0.,29.)
    near,far = -18.,17.
    xstep = 1.1 if meadow_side else 1.5
    zstep = 1.1 if meadow_side else 1.5
    xs = np.linspace(left,right,math.ceil((right-left)/xstep)+1)
    zs = np.linspace(near,far,math.ceil((far-near)/zstep)+1)
    grid = []
    for x in xs:
        row = []
        for z in zs:
            xx = x+rng.uniform(-.26,.26) if meadow_side and left<x<right else x
            zz = z+rng.uniform(-.26,.26) if meadow_side and near<z<far else z
            row.append((xx,FLOOR_Y if meadow_side else VOID_Y,zz))
        grid.append(row)
    q = []
    for i,(a,b) in enumerate(zip(grid,grid[1:])):
        for j,(p,r) in enumerate(zip(a,a[1:])):
            t,u = b[j+1],b[j]
            if meadow_side:
                color = GRASS[(i+2*j)%len(GRASS)]
                if abs((p[2]+t[2])*.50+.24*(p[0]+t[0]))<.61:
                    color = hd.mix(color,(175,155,108),.42)
                _face(q,(p,u,r),color)
                _face(q,(r,u,t),hd.shade(color,.982 if (i+j)%2 else 1.01))
            else:
                distance = min(1.,i/15)
                base = hd.mix((77,78,111),(110,108,144),distance)
                _face(q,(p,u,t,r),hd.shade(base,.95+.027*((i+j)%3)))
    return q


@lru_cache(maxsize=1)
def _grid_lines():
    q = []
    y = VOID_Y+.009
    for ix in range(1,29):
        x = ix*1.04
        v = hd.mix((135,136,174),(96,107,148),ix/29)
        w = .012 if ix%4 else .020
        _face(q,((x-w,y,-18.),(x+w,y,-18.),(x+w,y,17.),(x-w,y,17.)),v)
    for iz in range(-16,17):
        z = iz*1.04
        for ix in range(6):
            a,b = ix*4.8,(ix+1)*4.8
            v = hd.mix((139,136,165),(95,105,142),(ix+1)/6)
            w = .010 if iz%4 else .018
            _face(q,((a,y,z-w),(b,y,z-w),(b,y,z+w),(a,y,z+w)),v)
    return q


def _fence():
    q = []
    a = V((-2.06,0.,2.64))
    b = V((-2.13,0.,3.43))
    c = V((-2.03,0.,4.20))
    for p,top in ((a,.45),(b,.69),(c,.79)):
        q += hd.limb(p,p+V((.02,top,-.03)),.055,.047,(147,115,77),n=4,m=1)
    for y in (.283,.51):
        start,end = b+V((.04,y,0.)),c+V((.04,y+.024,0.))
        q += hd.limb(start,end,.052,.044,(170,132,86),n=4,m=1,flat=.62)
    q += hd.limb(b+V((.039,.278,-.010)),a+V((.04,.43,.29)),.063,.026,(155,119,80),n=4,m=1,flat=.57)
    return q


def _grove():
    q = []
    rng = np.random.default_rng(37)
    for j,x0 in enumerate((-7.2,-12.8,-19.4)):
        for i in range(12):
            z = -14.+2.65*i+rng.uniform(-.86,.61)
            x = x0+rng.uniform(-1.10,.57)
            if j==0 and abs(z)<4.5:
                continue
            h = rng.uniform(3.6,5.6)
            q += dragon_taxes.tree(x,z,h,col=((82,126,103),(93,139,103),(96,139,110))[(i+j)%3],
                                  trunk=(107,91,72),seed=i+j*17)
    return q


@lru_cache(maxsize=1)
def _scenery():
    q = _area()+_area(False)+_fence()+_grove()+_grid_lines()+cast.todo_tree(TODO_TREE)
    for z in range(-17,17):
        _face(q,((0.,VOID_Y,z),(0.,VOID_Y,z+1),(0.,0.,z+1),(0.,0.,z)),(119,103,81))
    rng = np.random.default_rng(48)
    for i in range(48):
        x,z = rng.uniform(-9.,-.3),rng.uniform(-8.,8.)
        r = rng.uniform(.025,.072)
        q += hd.ellip((x,r*.28,z),hd.Ry(i), (r,.46*r,.83*r),6,3,STONE[i%3])
    # Low grassy foreground bank gives the front camera an occlusion edge.
    # The stage still has a continuous world mesh on both sides of X=0.
    for i in range(26):
        z0,z1=-8.+i*.62,-8.+(i+1)*.62
        top0=.47+.103*math.sin(1.4*z0)+.041*math.sin(3.7*z0)
        top1=.47+.103*math.sin(1.4*z1)+.041*math.sin(3.7*z1)
        if abs((z0+z1)*.50)<.86:
            top0*=.22
            top1*=.22
        a,b=(-.46,0.,z0),(-.46,0.,z1)
        c,d=(.038,top0,z0),(.038,top1,z1)
        _face(q,(a,b,d),GRASS[i%4])
        _face(q,(a,d,c),GRASS[(i+1)%4])
        _face(q,(c,d,(.038,VOID_Y,z1),(.038,VOID_Y,z0)),(107,102,86))
    return q


def _vegetation(t):
    q = []
    rng = np.random.default_rng(12)
    for i in range(150):
        x,z = rng.uniform(-10.,-.14),rng.uniform(-9.,9.)
        if i<70:
            x,z = rng.uniform(-4.1,-.13),rng.uniform(-4.9,5.4)
        if -.75<x<0 and abs(z)<1.13:
            continue
        p = V((x,.008,z))
        wave = math.sin(t*2.9+.91*x+.87*z)
        h = rng.uniform(.075,.266)
        for j in range(3):
            a = i*2.5+j*TAU/3
            d = V((math.sin(a),0.,math.cos(a)))
            tip = p+UP*h*(.62+.21*j)+d*.081+V((.066*wave,0.,.022*wave))
            v = np.cross(d,UP)*.020
            _face(q,(p-v,p+v,tip),LEAF[j%3])
        if i%5==0:
            q += meadow.foliage._plant(tuple(p),h+.077,i*2.83,t,flower=meadow.PETALS[i%4])
    for butterfly in meadow._butterflies(t):
        p = butterfly["c"]
        if -6.4 < p[2] < 6.3:
            q += transform([dict(butterfly)],lambda pt:(pt[0]*.38-2.51,pt[1]+.08,pt[2]-.38))
    q += transform([dict(f) for f in meadow.birds(t)],lambda pt:(pt[0]*.75-3.27,pt[1],pt[2]-7.5))
    # One near butterfly makes the opening's world visibly alive on a phone.
    pos = V((-.99-.28*math.sin(t*1.22),.58+.24*math.sin(t*2.27),-.62+.56*math.sin(t*1.31)))
    for side in (-1,1):
        flap=math.sin(t*29.8)
        _face(q,(pos,pos+V((.024,.038,side*.083)),pos+V((-.024,flap*.065,side*.119)),
                 pos+V((-.068,.021,side*.054))),(244,186,96))
    return q


def _floating_tiles(t):
    q = []
    for i,(x,y,z) in enumerate(((3.87,.39,2.62),(5.07,.77,-2.43),(6.61,.42,.78),
                                (8.22,1.06,-3.92),(4.93,.24,4.07),(11.30,.72,3.90))):
        c = V((x,y+.052*math.sin(t*1.9+i),z))
        r = hd.Ry(.22*i+.037*math.sin(t*1.2+i))@hd.Rx(.08*math.sin(t*1.1+i))
        width = .28+.11*fx.hsh(i,38)
        q += hd.bx(c,r,(width,.075,width),(106,87,110))
        q += hd.bx(c+r[:,1]*.087,r,(width*.997,.022,width*.997),(113,146,100))
        for j in range(3):
            p = c+r@V((-.17+.17*j,.11,.13-.14*j))
            _face(q,(p-r[:,2]*.026,p+r[:,2]*.022,p+r@V((.045,.136+.018*j,.016))),
                  (127,154,103))
    return q


def grid_glimmer(t, amount=1.):
    q = []
    if amount<=0:
        return q
    for i in range(4):
        x = 2.+((t*.80+i*4.7)%18.)
        z = (i-1.5)*2.71
        shade = hd.mix((126,126,157),(176,167,217),min(1.,amount)*(.32+.42*math.sin(t*1.9+i)**2))
        _face(q,((x,VOID_Y+.021,z-.019),(x+1.15,VOID_Y+.021,z-.019),
                 (x+1.15,VOID_Y+.021,z+.019),(x,VOID_Y+.021,z+.019)),shade,emit=True)
    return q


def map_environment(t=0., *, castle_tip=0., glimmer=1.):
    """One fixed set, with animated foliage and tiles from the same scene time."""
    return _scenery()+_vegetation(t)+_floating_tiles(t)+grid_glimmer(t,glimmer)+cast.cardboard_castle(CASTLE,tip=castle_tip)


def map_lights(extra=()):
    return LIGHTS+tuple(extra)


def crossing_camera(u):
    """Reference camera glide across X=0, with world vertices held in place."""
    p = fx.sm(min(1.,max(0.,u)))
    start = V(MIME_CLOSE[0])
    end = V(REVEAL[0])
    pos = start*(1.-p)+end*p
    pos[2] -= .50*math.sin(math.pi*p)
    a = V(MIME_CLOSE[1])*(1.-p)+V(REVEAL[1])*p
    return tuple(pos),tuple(a),MIME_CLOSE[2]+(REVEAL[2]-MIME_CLOSE[2])*p


STUDIES = (
    ("opening",.41,"01   Air bonk"),
    ("blink",3.13,"02   Marcel flickers in"),
    ("crossing",7.15,"03   Camera at wall"),
    ("reveal",8.76,"04   Back of the map"),
    ("push",10.35,"05   Palms on the wall"),
    ("shuffle",13.00,"06   Looking for a gap"),
    ("lean",14.00,"07   First lean"),
    ("ceiling",17.63,"08   Jump spam"),
    ("vibrate",21.14,"09   Forum glitch"),
    ("box",23.97,"10   Boxed blast"),
    ("soot",24.62,"11   Soot and blink"),
    ("sit",28.12,"12   Give up"),
    ("fall",31.30,"13   Sideways fall"),
    ("flat",33.40,"14   Flat castle"),
    ("rest",35.72,"15   Part 2 pose"),
)


def scene_layers(shot,t):
    """Blocking references in final seconds. The production scene owns animation."""
    mode = {"shuffle":"shuffle","lean":"lean","ceiling":"ceiling","vibrate":"vibrate",
            "box":"box","soot":"soot","sit":"release","fall":"fall","flat":"exhausted","rest":"exhausted",
            "reveal":"sweat","blink":"strain"}.get(shot,"push")
    t= float(t)
    base = V(MARCEL_SPOT)
    if shot=="shuffle":
        base[2] += .22*math.sin(t*3.1)
    if shot in ("fall","flat","rest"):
        base += V((.64,0.,-.53))
    mime_yaw = math.pi if shot in ("fall","flat","rest") else cast.MARCEL_YAW
    sag = .62 if shot=="blink" else .22+.20*math.sin(t*9.2) if shot=="ceiling" else .12
    mime = cast.marcel_pose(mode,base,mime_yaw,t=t,u=fx.seg(t,30.54,31.57) if shot=="fall" else 1.,
                            sag=sag,box_center=BOX_CENTER)
    visible = 0. if shot=="opening" else fx.seg(t,3.0,3.045)*(1.-fx.seg(t,3.21,3.25)) if shot=="blink" else 1.
    mime_mesh = cast.marcel(mime,vis=visible)
    hero_mode = {"opening":"bonk","blink":"bounce","shuffle":"shuffle","ceiling":"jump",
                 "vibrate":"glitch","box":"throw","soot":"throw","sit":"sit","fall":"sit",
                 "flat":"turn","rest":"turn"}.get(shot,"run")
    hero_base = V(KNIGHT_SPOT)+V((-.08,0.,0.))
    if shot=="opening":
        hero_base[0] -= fx.seg(t,.41,.75)*.74
    elif shot=="blink":
        hero_base += V((-.08,0.,-.30))
    elif shot=="shuffle":
        hero_base[2] += base[2]+.12
    hero = cast.knight_pose(hero_mode,hero_base,math.pi+1.10 if shot=="sit" else math.pi/2,t=t,
                            u=(.50+.38*math.sin(t*11)) if shot in ("ceiling","vibrate") else .81)
    knight_mesh = cast.knight(hero)
    props = []
    if shot in ("opening","blink"):
        props += cast.glove_prints(WALL_CONTACT,t,.38 if shot=="opening" else 3.,
                                   separation=.57,size=.255)
        props += cast.impact_stars(hero["_head"],t)
    elif shot=="box":
        if t<23.58:
            props += cast.bomb(BOX_CENTER,t)
        else:
            props += cast.boxed_smoke(BOX_CENTER,t,23.58)
    tip = fx.seg(t,31.38,32.13) if shot=="fall" else float(shot in ("flat","rest"))
    shadows = cast.quest.contact_shadow(hero_base[0],hero_base[2],.32,.25,
                                        y=FLOOR_Y+.013,color=(93,121,77))
    if visible and shot not in ("fall","flat","rest"):
        shadows += cast.quest.contact_shadow(base[0]+.04,base[2],.32,.25,
                                             y=VOID_Y+.012,color=(67,61,86))
    layers = [map_environment(t,castle_tip=tip)+shadows,knight_mesh,mime_mesh,props]
    return layers,mime,hero


def preview(shot,t,size=(270,480),*,side=False):
    layers,mime,_ = scene_layers(shot,t)
    views = {
        "opening":OPENING,"blink":BLINK_CAMERA,"reveal":REVEAL,"push":MIME_CLOSE,
        "shuffle":PROFILE,"lean":PROFILE,"ceiling":PROFILE,"vibrate":PROFILE,
        "box":BOX_CAMERA,"soot":MIME_CLOSE,"sit":OPENING,
        "fall":FALL_CAMERA,"flat":OPENING,"rest":((2.22,.96,-3.20),(1.83,.20,-.50),53.)
    }
    a,b,fov = crossing_camera(fx.seg(t,6.5,8.05)) if shot=="crossing" else views[shot]
    if side:
        a = V(b)+hd.Ry(math.radians(49))@(V(a)-V(b))
    light=map_lights()
    renderer = Renderer(*size,fog=SKY)
    return zrender(renderer,Camera.look(a,b),layers,lights=light,fov=fov,
                   fog_start=5.0,fog_end=23.0,ambient=AMBIENT)[0]


def main():
    from PIL import Image, ImageDraw
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("out/invisiblewall"))
    parser.add_argument("--scale",type=int,choices=(1,2),default=1)
    parser.add_argument("--side",action="store_true")
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    w,h=270*args.scale,480*args.scale
    sheet=Image.new("RGB",(5*w,3*(h+21)),(28,31,44))
    draw=ImageDraw.Draw(sheet)
    for i,(shot,t,label) in enumerate(STUDIES):
        img=preview(shot,t,(w,h),side=args.side)
        x,y=i%5*w,i//5*(h+21)
        sheet.paste(img,(x,y))
        draw.text((x+7,y+h+4),label,fill=(244,233,208))
        img.save(args.out/f"{i+1:02d}_{shot}.png")
    sheet.save(args.out/"contact.png")


if __name__=="__main__":
    main()

