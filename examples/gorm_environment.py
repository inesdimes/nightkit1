"""Gorm's living meadow. Metres, ground Y = 0, the painted line is Z = 0.

Gorm's half is -Z. The party waves on +Z. Set layers and animated details
can be rendered independently. Door 0 is closed, 1 is swung into the house.
"""
from functools import lru_cache
import math

import numpy as np

from examples import dragon_taxes as series
from examples import quest_egg_assets as quest
from examples import waterfall_environment as foliage
from nightkit import fx, hd

V = np.array
I = np.eye(3)
TAU = math.tau
GROUND_Y = FLOOR_Y = 0.
LINE_Z = 0.
LINE_WIDTH = .25
LINE_X = (-30.,30.)
BOULDER = (1.18,0.,-8.07)
BOULDER_HEIGHT = 4.30
CAVE_DOOR = (-3.40,0.,-10.88)
CAVE_DOOR_HEIGHT = 4.44
MAMA_HIDE = (1.14,0.,-9.46)
SPAWN = (.66,0.,-5.05)
PARTY_SPOT = (-.40,0.,25.05)
SKY = (177,205,217)
SUN_DIRECTION = hd.nz(V((.181,.418,-.890)))
SUN_POSITION = tuple(SUN_DIRECTION*46)
SUN = (SUN_POSITION,(249,230,198),373.)
MEADOW_LIGHTS = (SUN,((4.8,6.2,4.1),(182,209,232),7.3))
AMBIENT = .55
PAINT = (246,245,218)
GREEN = ((120,141,83),(126,146,91),(132,152,96),(127,146,91),(121,143,86))
LEAF = ((94,122,62),(108,139,71),(113,136,73),(91,124,76))
ROCK = ((120,117,111),(135,131,121),(129,122,113),(111,112,104))
SOIL = ((162,131,94),(175,149,111),(158,144,104),(169,148,113))
WOOD = ((134,92,55),(148,105,60),(117,79,47),(154,114,73))
PETALS = ((248,240,208),(242,230,199),(248,219,143),(220,167,156))
CAVEX,CAVEY,CAVEZ = CAVE_DOOR
CHIMNEY = (-5.61,4.64,-13.54)
DOOR_HALF = 1.36
DOOR_SPRING = 3.09


def _good(q):
    return [f for f in q if f]


def _quad(points,col,emit=False):
    q=hd.face(points,col,emit=emit)
    if q and emit:
        q["nobias"]=True
    return q


def _terrain():
    q=[]
    cols,rows=49,41
    grid=[[
        (-36+1.5*i+.49*(fx.hsh(i+109*j,141)-.5),0.,
         -24+1.5*j+.51*(fx.hsh(i+109*j,142)-.5))
        for i in range(cols)] for j in range(rows)]
    for j in range(rows-1):
        for i in range(cols-1):
            tint=.58+.26*math.sin(i*.72+j*.39)+.14*math.sin(j*.51-i*.32)
            a,b,c,d=grid[j][i],grid[j+1][i],grid[j+1][i+1],grid[j][i+1]
            tone=hd.mix(GREEN[0],GREEN[2],tint)
            q.append(_quad((a,b,c,d),hd.shade(tone,.98+.04*fx.hsh(i+77*j,144))))

    for i in range(46):
        x=-30+i*1.30
        z=LINE_Z
        # Tight continuous line with visible paint at grazing angles.
        q.append(_quad(((x,.020,z-.125),(x+1.30,.020,z-.125),(x+1.30,.020,z+.125),(x,.020,z+.125)),
                       PAINT if i%5 else (243,240,213),True))
    q.append(_quad(((29.8,.020,-.125),(30.,.020,-.125),(30.,.020,.125),(29.8,.020,.125)),PAINT,True))
    for i in range(43):
        x=-28.5+i*1.35
        z=.069*(2*fx.hsh(i,29)-1)
        width=.055+.07*fx.hsh(i,30)
        q.append(_quad(((x,.021,z),(x+width,.021,z-.015),(x+width*.8,.021,z+.014)),(216,207,181),True))
    return _good(q)


def _patch(center,rx,rz,palette,seed):
    out=[]
    center=V(center,float)
    edges=[]
    mid=[]
    for i in range(22):
        a=TAU*i/22
        jag=.79+.33*fx.hsh(i,seed)
        p=V((rx*math.cos(a)*jag,0,rz*math.sin(a)*jag))
        edges.append(center+p)
        mid.append(center+p*(.43+.15*fx.hsh(i,seed+1)))
    for i in range(22):
        j=(i+1)%22
        c=palette[int(fx.hsh(i,seed+11)*len(palette))]
        out.append(_quad((center,mid[i],mid[j]),c))
        out.append(_quad((mid[i],edges[i],edges[j],mid[j]),hd.mix(c,GREEN[i%len(GREEN)],.25)))
    return _good(out)


def _boulder():
    x,y,z=BOULDER
    q=[]
    r=hd.Ry(-.17)
    lower=[V((x,0.,z))+r@V((a,0,b)) for a,b in (
        (-1.43,.97),(-.84,1.44),(.80,1.25),(1.53,.72),(1.69,-.52),(.78,-1.43),(-.66,-1.59),(-1.67,-.59))]
    mid=[]
    shoulder=[]
    crown=[]
    for i,p in enumerate(lower):
        off=p-V((x,0,z))
        mid.append(V((x,.91+.40*fx.hsh(i,3),z))+1.24*off)
        shoulder.append(V((x-.23,2.89+.39*fx.hsh(i,4),z-.23))+.93*off)
        crown.append(V((x-.29,3.69+.59*fx.hsh(i,5),z-.17))+.49*off)
    q+=hd.rings_mesh([lower,mid,shoulder,crown],ROCK[0],
                     colfn=lambda i,j:hd.shade(ROCK[(j+2*i)%4],.92+.15*fx.hsh(j,14+i)))
    for ix,j in enumerate((0,1,2,4,6,7)):
        k=(j+1)%len(lower)
        a,b,c,d = mid[j],mid[k],shoulder[k],shoulder[j]
        centre=(a+b+c+d)*.25
        side=hd.nz((a+b)-(c+d))
        tangent=hd.nz(a-b)
        outer=hd.nz(centre - V((x,centre[1],z)))
        for i in range(3):
            loc=centre+tangent*(.25*(-1)**i+.17*i)+side*(.18-.16*i)+outer*.011
            pts=[loc+tangent*(.41*math.cos(.9*n)) + side*(.30*math.sin(.9*n)) for n in range(7)]
            q.append(_quad(pts,(105,122,78) if (i+ix)%2 else (116,128,83)))
    return _good(q)


def _arch(a, sx, height, z, x=CAVEX, y=DOOR_SPRING):
    return V((x+sx*math.cos(a),y+height*math.sin(a),z))


def _wall():
    # Radial roof joins the rectangular jambs with an actual open entrance.
    q=[]
    z=CAVEZ-.08
    for j in range(16):
        a,b=math.pi*j/16,math.pi*(j+1)/16
        q.append(_quad((_arch(a,1.39,1.32,z),_arch(b,1.39,1.32,z),
                        _arch(b,3.36,2.58,z-.39),_arch(a,3.36,2.58,z-.39)),ROCK[j%4]))
        q.append(_quad((_arch(a,1.58,1.5,z+.09),_arch(b,1.58,1.5,z+.09),
                        _arch(b,1.36,1.34,z+.12),_arch(a,1.36,1.34,z+.12)),WOOD[(j//2)%4]))
        q.append(_quad((_arch(a,1.38,1.34,z-.12),_arch(a,1.36,1.34,z+.12),
                        _arch(b,1.36,1.34,z+.12),_arch(b,1.38,1.34,z-.12)),WOOD[j%4]))
    for side in (-1,1):
        for i in range(6):
            y0=DOOR_SPRING*i/6
            y1=DOOR_SPRING*(i+1)/6
            a=CAVEX+side*1.40
            b=CAVEX+side*(3.47+(.12 if i%2 else .0))
            q.append(_quad(((a,y0,z),(b,y0,z-.52),(b,y1,z-.52),(a,y1,z)),ROCK[(i+side)%4]))
        q+=hd.bx((CAVEX+side*1.47,DOOR_SPRING*.49,z+.01),I,(.124,DOOR_SPRING*.51,.147),WOOD[0 if side<0 else 1])
    q+=hd.bx((CAVEX,.025,z+.12),I,(1.54,.036,.58),(157,132,96))
    # Enclosed visible volume behind the opening.
    q+=hd.bx((CAVEX,1.98,z-3.46),I,(1.69,2.,.23),(60,57,48))
    q+=hd.bx((CAVEX, .12,z-1.84),I,(1.51,.04,1.70),(123,97,66))
    for side in (-1,1):
        q+=hd.bx((CAVEX+side*1.64,2.0,z-1.73),I,(.18,2.01,1.72),(83,78,61))
    for i in range(5):
        q+=hd.bx((CAVEX-.90, .60+i*.273,z-2.19),I,(.58,.042,.13),(118,84,58))
    return _good(q)


def _door(door):
    rot=hd.Ry(1.65*float(np.clip(door,0,1)))
    hinge=V((CAVEX-1.32,.057,CAVEZ+.105))
    q=[]
    for i in range(12):
        l=2.64*i/12+.006
        r=2.64*(i+1)/12-.006
        hh=lambda a:3.04+1.286*math.sqrt(max(0,1-((a-1.32)/1.34)**2))
        outline=((l,0.,.011),(r,0.,.011),(r,hh(r),.011),(l,hh(l),.011))
        for dep,col in ((.027,WOOD[i%4]),(-.061,hd.shade(WOOD[i%4],.83))):
            q.append(_quad(tuple(hinge+rot@(V(point)+V((0,0,dep))) for point in outline),col))
        for x in (l,r):
            q.append(_quad(tuple(hinge+rot@V(point) for point in ((x,0,-.061),(x,0,.04),
                          (x,hh(x),.04),(x,hh(x),-.061))),WOOD[(i+1)%4]))
        for j in range(2):
            x=l+.041+j*.074
            start=.31+fx.hsh(i,j)*.25
            q.append(_quad(tuple(hinge+rot@V(p) for p in ((x,start,.041),(x+.013,start+.17,.042),
                                 (x+.008,2.95+.2*fx.hsh(i,j+4),.042))),hd.shade(WOOD[i%4],.82)))
    for y in (.63,2.19):
        q+=hd.bx(hinge+rot@V((1.30,y,.063)),rot,(1.28,.066,.039),(108,81,55))
        for px in (.29, .88,1.48,2.17):
            q+=hd.bx(hinge+rot@V((px,y,.103)),rot,(.025,.025,.012),(131,129,106))
    c=hinge+rot@V((2.28,1.69,.075))
    q+=hd.bx(c,rot,(.08,.12,.028),(105,102,91))
    q+=hd.ellip(c+rot@V((.0,-.01,.103)),rot,(.067,.065,.069),8,5,(182,143,68))
    return _good(q)


def _window():
    q=[]
    c=V((CAVEX-2.02,2.13,CAVEZ-.26))
    for i in range(13):
        a,b=TAU*i/13,TAU*(i+1)/13
        rp=lambda r,t:c+V((r*math.cos(t),r*math.sin(t),0.))
        q.append(_quad((rp(.60,a),rp(.60,b),rp(.45,b),rp(.45,a)),WOOD[i%4]))
        q.append(_quad((c+V((0,0,.005)),rp(.44,a)+V((0,0,.005)),rp(.44,b)+V((0,0,.005))),
                       (236,173,83) if i<6 else (196,138,71),True))
    q+=hd.bx(c+V((0.,0,.05)),I,(.046,.456,.055),WOOD[2])
    q+=hd.bx(c+V((0.,0,.052)),I,(.457,.048,.068),WOOD[2])
    q+=hd.bx(c+V((0.,-.47,.14)),I,(.59,.074,.25),WOOD[1])
    return _good(q)


def _house_static():
    q=_wall()+_window()
    for i,(x,y,z,rx,ry,rz) in enumerate(((-3.67,2.79,-15.85,4.52,2.92,4.24),
                                         (-6.20,1.52,-13.2,2.63,2.44,2.79),
                                         (-.95,1.61,-15.4,2.63,2.32,2.94))):
        q+=hd.ellip((x,y,z), I, (rx,ry,rz),13,7,ROCK[i],
                    colfn=lambda a,b,_: (130,144,97) if a<3 else ROCK[(a+b)%4])
    x,y,z=CHIMNEY
    for i in range(6):
        q+=hd.bx((x,y+i*.17,z),hd.Ry(-.10),(.32+.025*(i%3),.093,.29),ROCK[(i+2)%4])
    q+=hd.bx((x,y+.96,z),hd.Ry(-.10),(.43,.095,.38),(142,121,94))
    q+=hd.bx((x,y+1.06,z),I,(.24,.011,.19),(65,61,52))
    return _good(q)


LAUNDRY=((-7.28,2.97,-8.82),(-4.33,2.90,-8.78))


def _rope(x):
    u=(x-LAUNDRY[0][0])/(LAUNDRY[1][0]-LAUNDRY[0][0])
    return V((x,2.97-.07*u-.31*math.sin(math.pi*u),-8.82+.04*u))


def _laundry_static():
    q=[]
    for x,y,z in LAUNDRY:
        q+=hd.limb((x,.02,z),(x,y+.14,z),.105,.12,WOOD[2],n=7,m=1)
        q+=hd.bx((x,y+.16,z),I,(.13,.065,.127),WOOD[1])
    pts=[_rope(x) for x in np.linspace(LAUNDRY[0][0],LAUNDRY[1][0],13)]
    for a,b in zip(pts[:-1],pts[1:]):
        q+=fx.rod(a,b,.016,(148,123,86),glow=False)
    return _good(q)


def _socks(t):
    q=[]
    for i,x in enumerate((-6.61,-5.89,-5.07)):
        c=_rope(x)
        tilt=.16*math.sin(t*2.25+i)
        rot=hd.Rx(.21*math.sin(t*2.94+i))@hd.Rz(tilt)
        foot=-1 if i==1 else 1
        poly=((- .19,0),(.19,0),(.16,-.44),(.17+foot*.22,-.48),(.14+foot*.24,-.69),
              (-.05+foot*.24,-.75),(-.22,-.67))
        points=[c+rot@V((a,b,0)) for a,b in poly]
        col=((199,171,133),(168,133,163),(176,167,123))[i]
        q.append(_quad(points[:3]+[points[-1]],col))
        q.append(_quad((points[2],points[3],points[4],points[5],points[6]),hd.shade(col,.89)))
        for j in range(2):
            q+=hd.bx(c+rot@V((0,-.052-.076*j,.003)),rot,(.191,.024,.013),hd.shade(col,.81))
        q+=hd.bx(c,I,(.036,.066,.047),WOOD[2])
    return _good(q)


def _garden():
    q=[]
    for i in range(3):
        centre=(-6.4+i*.63,.023,-10.3-.47*i)
        q+=_patch(centre,.42,.70,SOIL,70+i)
        for j in range(3):
            x,y,z=centre
            for sd in (-1,1):
                p=V((x+sd*.093,y+.01,z-.39+.37*j))
                q+=hd.ellip(p+(.015,.088,0),hd.Ry(i+.4*j),(.096,.11,.079),6,4,LEAF[(i+j)%4])
    for i in range(7):
        x=-7.58+i*.54
        q+=hd.bx((x,.23,-9.89-.24*i),hd.Ry(.07),(.037,.24,.041),WOOD[2])
        if i<6:
            for y in (.14,.36):
                q+=fx.rod((x,y,-9.89-.24*i),(x+.54,y,-10.13-.24*i),.026,WOOD[0],glow=False)
    return _good(q)


def _tree_layers():
    q=[]
    for i in range(66):
        side=-1 if i%2 else 1
        x=side*(2.6+31*fx.hsh(i,117))
        z=27.5+8.2*fx.hsh(i,118)
        q+=series.tree(x,z,3.56+4.6*fx.hsh(i,99),col=LEAF[i%4],seed=i+71)
    for i in range(25):
        side=-1 if i%2 else 1
        x=side*(9.1+17*fx.hsh(i,86))
        z=-20+9.6*fx.hsh(i,88)
        q+=series.tree(x,z,3.18+4.2*fx.hsh(i,99),col=LEAF[(i+1)%4],seed=i+191)
    for i in range(34):
        side=-1 if i%2 else 1
        x=side*(25.4+6.0*fx.hsh(i,82))
        z=-19+45*fx.hsh(i,80)
        q+=series.tree(x,z,4.25+3.34*fx.hsh(i,81),col=LEAF[i%4],seed=201+i)
    return _good(q)


@lru_cache(maxsize=1)
def _fixed():
    dirt=_patch(V(SPAWN)+V((0.0,.021,0.0)),1.48,1.15,SOIL,60)
    for j in range(4):
        dirt+=_patch((-2.45+.49*j,.019,-8.1+.53*j),.44,.62,SOIL,112+j)
    return _terrain(), dirt, _boulder(), _house_static(), _laundry_static()+_garden(), _tree_layers()


def _tufts(t):
    q=[]
    for i in range(158):
        x=20*(fx.hsh(i,77)-.5)
        z=22*fx.hsh(i,74)-13
        if abs(z)<LINE_WIDTH*.85 or (abs(x-SPAWN[0])<1.38 and abs(z-SPAWN[2])<.92):
            continue
        h=.12+.29*fx.hsh(i,76)
        phase=t*3.1+fx.hsh(i,75)*TAU
        for j in range(3):
            a=j*TAU/3+i
            sx,sz=.087*math.cos(a),.088*math.sin(a)
            foot=V((x+sx,.004,z+sz))
            tip=foot+V((sx*.81+.042*math.sin(phase),h*(.44+.24*j),sz*.79+.028*math.cos(phase)))
            n=V((-.018*math.cos(a),0,.020*math.sin(a)))
            q.append(_quad((foot-n,foot+n,tip),LEAF[(i+j)%4]))
        if i%14==0:
            q+=foliage._plant((x,.003,z),h+.08,phase,t,flower=PETALS[i%4])
    return _good(q)


def _daisies(t):
    q=[]
    for side in (-1,1):
        for i in range(72):
            x=-29.55+i*.827+.25*(fx.hsh(i,side+92)-.5)
            z=side*(.28+.19*fx.hsh(i,side+53))
            h=.125+.16*fx.hsh(i,54)
            if abs(x)>8.3 and i%2:
                continue
            q+=foliage._plant((x,.007,z),h,i*.79+side,t,flower=PETALS[i%2])
    return q


def _butterflies(t):
    q=[]
    for i in range(5):
        ph=t*(1.05+.063*i)+i
        x=1.3+i*.79+.89*math.sin(ph)
        y=.58+.17*math.sin(ph*1.77+i)+.14*(i%2)
        z=-2.1+1.04*i+.84*math.cos(ph*1.04+i)
        p=V((x,y,z))
        rot=hd.Ry(-ph)
        for side in (-1,1):
            flap=.29+.72*math.sin(t*26+i*.73)
            q.append(_quad((p,p+rot@V((side*.073,.048*flap,.053)),
                              p+rot@V((side*.10,.071*flap,-.012)),p+rot@V((side*.042,.027*flap,-.045))),
                            (222,164,94) if i%2 else (221,197,123)))
    return _good(q)


def birds(t,scare_t=None):
    """Small flock. scare_t is the build second of Mama's first loud step."""
    q=[]
    scare=max(0.,t-scare_t) if scare_t is not None else 0.
    burst=fx.ease_out(min(1.,scare/2.1))
    for i in range(6):
        ph=i*.78+.25*t
        x=-8.4+i*1.13+1.06*math.sin(ph)+5.8*burst
        y=3.35+.23*math.sin(ph*2)+.25*i+4.7*burst
        z=-1.3+.79*i+3.11*math.sin(.37*ph)-7.1*burst
        p=V((x,y,z))
        flap=.069*math.sin(t*(10.3 if scare else 5.3)+i)
        for side in (-1,1):
            q.append(_quad((p,(x+side*.15,y+flap,z-.05),(x+side*.25,y+.59*flap,z+.056),
                              (x+side*.09,y-.012,z+.101)),(103,107,110)))
    return _good(q)


def _smoke(t):
    q=[]
    x,y,z=CHIMNEY
    for i in range(6):
        a=(.285*t+i/6)%1
        h=.95+a*2.61
        r=math.sin(math.pi*a)*.33+.04
        q+=hd.ellip((x+.79*a+.21*math.sin(a*3.9+t*.7),y+h,z+.19*a),I,(r,r*.71,r*.88),
                    6,4,hd.mix((175,181,174),SKY,a))
    return q


def meadow_environment(t=0.,*,door=0.,scare_t=None):
    """Return ordered NightKit face layers. Reuse the static faces as read-only."""
    return (*_fixed(),_door(door),_socks(t),_smoke(t),_tufts(t),_daisies(t),_butterflies(t),birds(t,scare_t))


def _clip_z(poly,edge,above):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        a,b=(p[2]>=edge,q[2]>=edge) if above else (p[2]<=edge,q[2]<=edge)
        if a:
            out.append(p)
        if a!=b:
            out.append(p+(q-p)*((edge-p[2])/(q[2]-p[2])))
    return out


def _shadow_point(p):
    p=V(p,float)
    return p-SUN_DIRECTION*(p[1]-.037)/SUN_DIRECTION[1]


def _footprint_shadow(center,rx,ry,rz):
    # Top and side silhouette vertices, projected in the same direction as SUN.
    angles=np.linspace(0,TAU,13)[:-1]
    sun_xz=hd.nz(V((SUN_DIRECTION[0],0.,SUN_DIRECTION[2])))
    xz=V((sun_xz[2],0.,-sun_xz[0]))
    vertical=V((0.,ry,0.))
    forward=V((sun_xz[0]*rz,0.,sun_xz[2]*rz))
    return [_shadow_point(center+xz*(rx*math.cos(a))+(vertical+forward*.3)*math.sin(a)) for a in angles]


def mama_shadow(P,amount=1.):
    """Projected silhouette on the meadow. P must have been solved by mama()."""
    q=[]
    amount=float(np.clip(amount,0,1))
    if amount<.001:
        return q
    silhouettes=[]
    for key,rx,ry,rz in (("_head",.29,.37,.25),("_chest",.58,.54,.38),("_pel",.56,.45,.30),
                          ("_rsh",.19,.25,.10),("_lsh",.19,.25,.10),("_rwrist",.14,.17,.14),
                          ("_lwrist",.14,.17,.14),("_lknee",.19,.30,.18),("_rknee",.19,.30,.18)):
        silhouettes.append(_footprint_shadow(P[key],rx,ry,rz))
    bones=[("_head","_chest",.23,.50),("_chest","_pel",.50,.54)]
    for side in ("r","l"):
        bones.extend(("_"+side+a,"_"+side+b,k,l) for a,b,k,l in
                     (("sh","el",.20,.13),("el","wrist",.13,.091),
                      ("hip","knee",.18,.13),("knee","ankle",.13,.095)))
    for p,r,w0,w1 in bones:
        a,b=(_shadow_point(P[key]) for key in (p,r))
        d=hd.nz(b-a)
        n=V((-d[2],0.,d[0]))
        silhouettes.append([a-w0*n,b-w1*n,b+w1*n,a+w0*n])
    for poly in silhouettes:
        for lo,hi,paint in ((-1e4,-.125,False),(-.125,.125,True),(.125,1e4,False)):
            segment=_clip_z(_clip_z(poly,lo,True),hi,False)
            if segment:
                target=PAINT if paint else GREEN[0]
                tone=hd.mix(target,(106,108,85) if paint else (79,91,69),.67*amount)
                q.append(_quad(segment,tone,True))
    return _good(q)
