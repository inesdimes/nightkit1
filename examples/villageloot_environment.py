"""Help Yourself living sets. Metres, Y up; cottage door is at local -Z.

From +Z looking -Z, +X is screen-left. FOV is horizontal. The cottage has
one fixed transform in the street so both sides of the door are continuous.
"""
from functools import lru_cache
import math

import numpy as np
from examples import dragon_taxes as series, village_respawn as village
from examples import villageloot_assets as a, waterfall_environment as foliage
from nightkit import fx, hd
from nightkit.engine import transform

V = np.asarray
I = np.eye(3)
FLOOR_Y = 0.0
SKY = (175, 207, 220)
SUN = ((-5., 12., 3.5), (252, 224, 187), 11.6)
STREET_LIGHTS = (SUN, ((4.10, 5., -2.9), (182, 212, 230), 3.6))
COTTAGE_ORIGIN = (5.84, 0, -5.23)
COTTAGE_YAW = math.pi / 2
COTTAGE_R = hd.Ry(COTTAGE_YAW)
COTTAGE_DOOR = (-1.62, 0., -2.65)
DOOR_WIDTH = 1.95
CHAIR = (1.09, 0., -1.08)
CHAIR_YAW = -.36
POT_SHELF = (-.72, 1.12, -2.37)
RING_POT = (-.74, 1.145, -2.33)
SWORD_HOOK = (.16, 2.07, -2.159)
SWORD_ROTATION = hd.Rz(-1.475)
FIREPLACE = (.78, .12, -2.28)
TABLE = (1.92, .0, .58)
COTTAGE_ACTOR = (-.77, 0, -1.52)
COTTAGE_CAMERA = ((.12, 1.15, 1.55), (.02, 1.18, -1.70), 65)
GATE = (0, 0, village.SIGN_Z)
HOUSES = {
    "man": ((-5.32, 0., -.84), -math.pi/2, 1),
    "farmer": ((5.58, 0., .74), math.pi/2, 2),
    "child": ((-5.55, 0., 4.51), -math.pi/2, 3),
}
MARKS = {
    "man": {"actor": (.50, .0, .385), "item": (-.64, .79, .03)},
    "farmer": {"actor": (.48, 0, -.35), "item": (-.62, .79, .15), "chicken": (.47, .0, -.88)},
    "child": {"actor": (-.51, 0, -.20), "item": (.68, .956, .19)},
}
WOOD = (127, 83, 61)
DARK_WOOD = (93, 62, 55)
PLASTER = ((213, 178, 139), (210, 185, 159), (185, 187, 152), (204, 170, 154))
STONE = ((138, 127, 116), (115, 116, 114), (155, 141, 121), (116, 119, 124))
ROOF = ((148, 74, 61), (116, 86, 88), (116, 113, 79), (161, 93, 76))


def _valid(q):
    return [f for f in q if f is not None]


def _face(pts, color, emit=False):
    q = hd.face(pts, color, emit=emit)
    if q is not None and emit:
        q["nobias"] = True
    return q


def _place(faces, base, yaw):
    r, o = hd.Ry(yaw), V(base, float)
    return transform([f.copy() for f in faces], lambda p: tuple(o + r @ V(p)))


def to_street(point):
    return V(COTTAGE_ORIGIN) + COTTAGE_R @ V(point)


def to_cottage(point):
    return COTTAGE_R.T @ (V(point) - V(COTTAGE_ORIGIN))


def cottage_in_street(layers):
    return tuple(_place(layer, COTTAGE_ORIGIN, COTTAGE_YAW) for layer in layers)


def house_point(role, key):
    base, yaw, _ = HOUSES[role]
    return V(base) + hd.Ry(yaw) @ V(MARKS[role][key])


def house_rotation(role):
    return hd.Ry(HOUSES[role][1])


def house_threshold(role):
    base, yaw, i = HOUSES[role]
    return V(base) + hd.Ry(yaw) @ V((0., 0., -1.85))


def _box(q, c, size, color, r=I):
    q.extend(hd.bx(c, r, size, color))


def _planks(x0, x1, z0, z1, *, seed):
    rng = np.random.default_rng(seed)
    floor = []
    steps = np.linspace(x0, x1, 18 if x1 - x0 > 4 else 13)
    _box(floor, (.5*(x0+x1), -.075, .5*(z0+z1)), (.5*(x1-x0), .065, .5*(z1-z0)), DARK_WOOD)
    for ix,(x,xx) in enumerate(zip(steps,steps[1:])):
        points = [z0]
        while points[-1]+.55 < z1:
            points.append(min(z1, points[-1]+float(rng.uniform(.6,1.45))))
        if points[-1] < z1:
            points.append(z1)
        for j,(z,zz) in enumerate(zip(points,points[1:])):
            tone = ((156,111,77),(135,91,65),(166,120,82),(145,101,73),(153,109,77))[(ix*7+j*3)%5]
            y = .012 + .003 * float(rng.random())
            floor.append(_face(((x+.008,y,z+.008),(xx-.006,y,z+.007),(xx-.006,y,zz-.009),
                                (x+.007,y,zz-.009)), tone))
            if zz-z > .28:
                u = x+.071+.053*float(rng.random())
                fz = z+.10+ .064*float(rng.random())
                floor.append(_face(((u,y+.003,fz),(u+.017,y+.003,fz+.062),
                                    (u+.023,y+.003,zz-.129),(u+.008,y+.003,zz-.12)),hd.shade(tone,.84)))
    return _valid(floor)


def _front(w, z, dx, height, variant):
    q = []
    half, dh, frame = w*.50, .975 if variant == 0 else 1.025, WOOD
    for x1,x2 in ((-half,dx-dh),(dx+dh,half)):
        _box(q, ((x1+x2)*.5,height*.5,z),((x2-x1)*.5,height*.5,.111),PLASTER[variant])
        for xx in (x1+.068,x2-.069):
            _box(q,(xx,height*.5,z-.108),(.075,height*.50,.066),frame)
    _box(q,(dx,(height+2.28)*.5,z),(dh,(height-2.28)*.5,.112),PLASTER[variant])
    _box(q,(0,height-.055,z-.102),(half,.079,.065),frame)
    _box(q,(dx,2.275,z), (dh+.119,.097,.190),DARK_WOOD)
    for sign in (-1,1):
        _box(q,(dx+sign*(dh+.034),1.127,z),(.084,1.15,.179),frame)
    _box(q,(dx,-.035,z-.031),(dh+.077,.060,.325),STONE[variant])
    # Swing the leaf out, flat against the outside wall. Keep the whole aperture open.
    p = V((dx+dh-.014,0,z-.156))
    r = hd.Ry(math.radians(-96))
    for i in range(6):
        _box(q,p+r@V((0,1.015,-.121-.236*i)),(.052,1.007,.117),
             ((103,81,68),(113,91,76),(128,104,82))[i%3],r)
    for y in (.27,1.74):
        _box(q,p+r@V((-.055,y,-.714)),(.016,.044,.72),DARK_WOOD,r)
    return q


def _shell(w, back, front, height, dx, variant):
    q = _front(w, front, dx, height, variant)
    half = w*.50
    for x in (-half,half):
        _box(q,(x,height*.5,.5*(front+back)),(.115,height*.5,.5*(back-front)),PLASTER[variant])
        for z in np.linspace(front+.25,back-.21,5):
            _box(q,(x*.96,height*.5,z),(.061,height*.5,.089),WOOD)
        _box(q,(x*.965,.35,.5*(front+back)),(.065,.061,.50*(back-front)),DARK_WOOD)
    _box(q,(0,height*.5,back),(half,height*.5,.11),PLASTER[variant])
    for x in np.linspace(-half+.23,half-.20,5):
        _box(q,(x,height*.5,back-.127),(.082,height*.5,.057),WOOD)
    mid = .50*(back+front)
    for s in (-1,1):
        pitch = .45
        span = half + .34
        r = hd.Rz(-s*pitch)
        y = height+.48
        _box(q,(s*span*.50,y,mid),(span*.57,.097,.50*(back-front)+.28),ROOF[variant],r)
        for i in range(9):
            z = front-.19+i*(back-front+.39)/9
            line = V((s*span*.5,y+.114,z))
            _box(q,line,(span*.554,.020,.023),hd.shade(ROOF[variant],.77+.062*(i%3)),r)
    _box(q,(0,height+1.08,mid),(.12,.087,.50*(back-front)+.29),DARK_WOOD)
    for z in np.linspace(front+.42,back-.46,4):
        _box(q,(0,height-.097,z),(half,.088,.078),DARK_WOOD)
    for z in (front+.28,back-.21):
        _box(q,(0,height-.175,z),(half,.067,.059),WOOD)
    for z in (front-.02,back+.02):
        q.append(_face(((-half,height-.01,z),(half,height-.01,z),(0,height+1.11,z)),PLASTER[variant]))
        _box(q,(0,height+.54,z),(.058,.55,.07),WOOD)
    _box(q,(-half*.49,height+.57,mid+.27),(.207,.63,.223),STONE[variant])
    _box(q,(-half*.49,height+1.17,mid+.27),(.284,.063,.283),STONE[(variant+2)%4])
    return _valid(q)


def _table(base, dims, height=.76):
    x,y,z=base
    w,d=dims
    q=[]
    for s in (-1,1):
        for v in (-1,1):
            _box(q,(x+s*(w-.08),y+(height-.075)/2,z+v*(d-.066)),
                 (.061,(height-.075)/2,.060),DARK_WOOD)
    for i in range(6):
        _box(q,(x-w+(i+.5)*w/3,y+height-.031,z),
             (w/6-.002,.036,d),(156+7*(i%3),104+5*(i%3),69))
    return q


def _fireplace():
    x,_,z=FIREPLACE
    q=[]
    for row in range(5):
        for side in (-1,1):
            _box(q,(x+side*.57,.17+.217*row,z-.19),(.24,.101,.195),STONE[(row+side)%4])
            _box(q,(x+side*.57,.17+.217*row,z+.13),(.24,.101,.147),STONE[(row+side+1)%4])
    _box(q,(x,.027,z+.018),(.785,.04,.424),STONE[2])
    _box(q,(x,.412,z-.302),(.38,.409,.126),(58,53,65))
    for j in range(7):
        d = -.48 + .16*j
        _box(q,(x+d,1.07+.205*math.sqrt(max(0,1-(d/.56)**2)),z+.015),
             (.084,.113,.225),STONE[(j+1)%4],hd.Rz(-d*.46))
    for j in range(4):
        _box(q,(x,.151+j*.042,z+.063),(.247,.035,.066),(95+9*j,63+6*j,55),
             hd.Ry(j*2.39))
    _box(q,(x,1.365,z+.040),(.905,.079,.305),DARK_WOOD)
    _box(q,(x,1.448,z+.060),(.875,.018,.28),WOOD)
    for row in range(5):
        for k in range(4):
            _box(q,(x-.45+k*.29,1.54+.216*row,z-.059),(.138,.101,.130),
                 STONE[(row*3+k)%4])
    return q


def _shelves():
    q=[]
    for x in (-1.39,-.26):
        _box(q,(x,1.14,-2.40),(.049,1.07,.229),DARK_WOOD)
    for y in (.38,.78,1.115,1.58,1.99):
        _box(q,(-.824,y,-2.419),(.574,.043,.236),WOOD)
    for i,(p,r) in enumerate((((-1.19,.826,-2.385),-.1),
                              ((-.61,.424,-2.33),.4),
                              ((-.99,1.626,-2.43),.2),
                              ((-.42,2.036,-2.414),.6))):
        small=a.breakable_pot(p,hd.Ry(r))
        q+=small
    return q


def _rug(base, radius, aspect, col):
    c=V(base,float)
    q=[]
    for i in range(26):
        z=math.tau*i/26
        for r0,r1,f in ((0,.72,.92),(.72,.77,.65),(.77,.82,1.15),(.82,.94,.85),(.94,1.0,.69)):
            pts=(c+ (radius*r*math.cos(u),.020,radius*aspect*r*math.sin(u))
                 for r,u in ((r0,z),(r1,z),(r1,z+math.tau/26),(r0,z+math.tau/26)))
            q.append(_face(pts,hd.shade(col,f+.065*(i%3))))
    return _valid(q)


@lru_cache(maxsize=1)
def _cottage_static():
    floor=_planks(-2.70,2.70,-2.65,2.81,seed=813)+_rug((.38,0,-.25),1.39,.694,(132,80,89))
    q=_shell(5.40,2.81,-2.65,2.95,COTTAGE_DOOR[0],0)
    for i in range(20):
        x=-2.58+i*.267
        _box(q,(x,2.821,.05),(.132,.041,2.668),
             ((123,84,68),(138,96,74),(111,77,67),(148,104,80))[i%4])
        if i%4==1:
            _box(q,(x,2.769,.05),(.024,.046,2.654),(100,71,64))
    q+=_fireplace()+_shelves()+_table(TABLE,(.60,.34),height=.78)
    q+=a.breakable_pot((1.85,.786,.67),hd.Ry(.4))
    for i in range(3):
        q+=hd.lathe((1.83+.14*i,.785,.66), I,((.043,0),(.053,.033),(.050,.095),(.040,.094)),
                    8,(160,114,102))
    for i,(x,z) in enumerate(((2.17,-2.115),(2.30,1.78),(-2.21,1.9))):
        q+=_table((x,0,z),(.377,.25),height=.44+.17*(i%2))
        q+=a.breakable_pot((x,.449+.17*(i%2),z))
    for i in range(6):
        q += hd.bx((1.93+.058*i,.112+.037*(i%3),-2.29+.073*(i%2)),hd.Ry(.36*i),
                   (.055,.051,.167),(129+7*(i%3),87,64))
    q+=hd.bx((.78,1.42,-2.115),I,(.177,.033,.188),(162,111,85))
    for x,y in ((.18,1.99),(.73,2.09)):
        q+=hd.limb((x,y,-2.271),(x,y,-2.131),.018,.016,(85,60,57),n=6,m=1)
    for x,z in ((1.69,-2.021),(1.96,-2.16),(2.22,-.614)):
        q+=hd.lathe((x,.09,z),I,((.074,0),(.111,.084),(.091,.239),(.078,.25)),
                    9,(145,98,85),cap1=False)
    for j in range(8):
        tip=(1.69+.098*math.sin(j*3.1),.55+.08*(j%3),-2.02+.086*math.cos(j*2.8))
        q+=hd.limb((1.69,.28,-2.02),tip,.009,.006,(106,125,83),n=5,m=1)
        q+=hd.ellip(tip,I,(.036,.022,.026),6,3,(178,143,91))
    return floor,_valid(q)


def _interior_grade(layer,sick):
    s=float(np.clip(sick,0,1))
    return [{**f,"col":hd.mix(f["col"],hd.shade((83,105,139),.53+.0018*sum(f["col"])/3),.52*s)}
            if not f["emit"] else f for f in layer]


def _mantle(t,sick):
    o=V(FIREPLACE)+V((0,.114,.03))
    z=1-.43*float(np.clip(sick,0,1))
    q=fx.flames(t,o,w=.30,h=.56,n=5,k=z,seed=831)
    q+=fx.embers(t,o,box=(.50,.86,.38),n=12,seed=81)
    return _valid(q)


def cottage_environment(t=0., *, sick=1., pot=True, sword=True, chair=True):
    """Local cottage layers; animated stewing embers and the same rocking chair in S1/S8."""
    floor,world=_cottage_static()
    props=[]
    if chair:
        props+=a.rocking_chair(CHAIR,CHAIR_YAW,t=t)
    if pot:
        props+=a.breakable_pot(RING_POT,I,t=t,ring_inside=True)
    if sword:
        props+=a.old_sword(SWORD_HOOK,SWORD_ROTATION)
    return (_interior_grade(floor,sick),_interior_grade(world,sick),props,_mantle(t,sick))


def cottage_lights(t=0., sick=1.):
    u=float(np.clip(sick,0,1))
    palette=hd.mix((248,205,163),(164,192,228),u)
    return (((-.26,2.41,.86),palette,1.62-.38*u),
            ((-1.56,1.87,-2.20),(177,206,230),1.26-.28*u),
            ((.79,.91,-1.89),(255,176,109),(1-u*.62)*(1.67+.12*math.sin(10.8*t))))


def _bed():
    q=[]
    for x in (.17,.86):
        for z in (.24,1.27):
            _box(q,(x,.27,z),(.067,.28,.060),DARK_WOOD)
    _box(q,(.51,.343,.79),(.415,.059,.59),WOOD)
    _box(q,(.51,.445,.79),(.392,.072,.545),(202,188,167))
    _box(q,(.51,.684,1.34),(.419,.278,.067),WOOD)
    q+=hd.ellip((.51,.562,1.105),I,(.30,.084,.143),10,5,(219,200,177))
    return q


@lru_cache(maxsize=4)
def _room(role):
    variant=HOUSES[role][2]
    shell=_shell(4.31,1.81,-1.85,2.75,0.0,variant)
    floor=_planks(-2.13,2.13,-1.85,1.81,seed=816+variant)
    props=[]
    if role=="man":
        props+=_bed()+_table((-.64,0,.03),(.37,.25),height=.814)
        props+=a.breakable_pot((1.20,0,.90))
        props+=_rug((0,0,-.51),.75,.83,(104,109,144))
    elif role=="farmer":
        props+=_table((-.63,0,.167),(.50,.269),height=.721)
        props+=village.bucket((1.28,0,.75))+_rug((.36,0,-.43),.76,.73,(147,125,76))
        for i in range(9):
            pos=(1.30+.12*(i%3),.104+.051*(i%4),.17+.147*(i//3))
            _box(props,pos,(.102,.052,.182),(155+7*(i%3),123+4*(i%3),67),hd.Ry(.17*i))
        props+=hd.limb((1.69,.08,.89),(1.54,1.36,1.35),.025,.017,WOOD,n=7,m=1)
    else:
        props+=_table((.68,0,.19),(.412,.245),height=.956)
        props+=_rug((-.36,0,-.47),.85,.69,(134,90,115))
        for i in range(5):
            _box(props,(-1.12+.137*(i%3),.113+.063*(i%2),.54+.084*(i//3)),
                 (.059,.051,.065),((176,108,94),(109,134,115),(190,147,94))[i%3],hd.Ry(i*.31))
        props+=a.breakable_pot((1.42,0,.63))
    # Colour the interior faces separately from the exterior facades.
    # The liner sits on the room side of the plaster, behind the visible beam trim.
    walls = []
    tint = ((142,161,166),(149,151,125),(154,139,159))[variant-1]
    for x in (-2.15,2.15):
        tx=x*.945
        _box(walls,(tx,1.37,-.02),(.034,1.37,1.79),tint)
        for z in (-1.55,-.48,.63,1.55):
            _box(walls,(tx*.973,1.33,z),(.043,1.34,.046),DARK_WOOD)
    _box(walls,(0,1.36,1.571),(2.039,1.36,.049),tint)
    _box(walls,(0,2.685,-.01),(2.036,.045,1.74),hd.shade(tint,.84))
    for x in (-1.67,-.52,.57,1.68):
        _box(walls,(x,1.352,1.49),(.053,1.352,.043),DARK_WOOD)
    if role=="man":
        for i in range(8):
            _box(props,(.51,.557+.016*(i%3),.21+i*.062),(.374,.019,.031),
                 ((108,134,159),(129,152,170),(109,123,149))[i%3])
        _box(props,(-.75,1.653,1.451),(.232,.196,.036),WOOD)
        _box(props,(-.75,1.654,1.401),(.183,.153,.017),(115,145,147))
    elif role=="farmer":
        for i in range(4):
            x=-1.21+.27*i
            _box(props,(x,1.19,1.41),(.114,.036,.125),WOOD)
            props+=village.bucket((x,1.22,1.40))
    else:
        _box(props,(.60,1.30,1.372),(.61,.045,.18),WOOD)
        for j in range(5):
            x=.18+.178*j
            _box(props,(x,1.43,1.42),(.062,.081+.029*(j%3),.078),
                 ((134,91,112),(191,127,93),(118,141,113))[j%3])
    return shell, _valid(floor+walls+props)


def _change_set(sick,role):
    return sick.get(role,1.) if hasattr(sick,"get") else sick


@lru_cache(maxsize=1)
def _street_base():
    # Reuse Millbrook ground and vista. Replace the front facades themselves
    # so a sealed original wall can never occlude one of the open examples.
    removed=set()
    for i in (0,1,3,4,5):
        removed.update(tuple(f["p"]) for f in village.house2(*village.HOUSES[i]))
    ground=[f for f in village.village_static() if tuple(f["p"]) not in removed]
    q=list(ground)+village.sign_q()
    for role in HOUSES:
        shell,_=_room(role)
        pos,yaw,_=HOUSES[role]
        q+=_place(shell,pos,yaw)
    q+=_place(_cottage_static()[1],COTTAGE_ORIGIN,COTTAGE_YAW)
    for i in range(22):
        sign=-1 if i%2 else 1
        z=-7.1+.735*i
        x=sign*(2.00+.21*math.sin(i*2.8))
        q+=foliage._rock((x,.017,z),(.085+.03*(i%4),.057,.126),i+32)
        if i%3!=2:
            q+=foliage._fern((x+sign*.19,0,z+.104),.20+.032*(i%6),i*1.26)
    for i, (x,z) in enumerate(((-8.35,-3.06),(7.41,4.07),(-8.60,7.20),(8.38,-8.5),(4.81,7.3),(-6.75,-6.43))):
        q+=series.tree(x,z,3.62+.29*(i%4),col=((105,152,83),(123,159,81),(84,135,88))[i%3],
                       trunk=(119,82,58),seed=i+358)
    return _valid(q)


def _street_life(t):
    q=series.birds(t+.5)
    for i in range(14):
        s=-1 if i%2 else 1
        x=s*(2.38+.123*(i%3))
        z=-7.06+1.125*i
        q+=foliage._plant((x,0,z),.19+.068*(i%4),i*.95,t,
                          flower=((231,174,99),(193,129,155),(225,209,141))[i%3])
    for i,(x,z) in enumerate(((-2.55,-3.90),(2.67,3.43),(-2.88,7.0))):
        q+=hd.limb((x,0,z),(x,2.48,z),.039,.037,DARK_WOOD,n=6,m=1)
        q+=hd.limb((x,2.425,z),(x+.55,2.425,z),.021,.020,WOOD,n=6,m=1)
        for j in range(8):
            u,v=j/8,(j+1)/8
            def pp(k,high):
                return (x+.53*k,2.415-(0 if high else .35+.10*(1-k)),z+.105*k*math.sin(t*4.41+i+k*4))
            q.append(_face((pp(u,True), pp(v,True), pp(v,False), pp(u,False)),
                           ((153,82,110),(69,124,130),(191,126,81))[i]))
    chimneys=[to_street((-2.70*.49,4.19,.35))]
    for pos,yaw,_ in HOUSES.values():
        chimneys.append(V(pos)+hd.Ry(yaw)@V((-2.155*.49,3.995,.25)))
    for idx,anchor in enumerate(chimneys):
        for j in range(7):
            u=(t*.31+j*.164+idx*.187)%1
            p=anchor+V((-.79*u+.085*math.sin(idx+j)*u,1.67*u,.33*u))
            size=.045+.132*u
            color=hd.mix((154,148,153),(190,192,201),.5+.45*u)
            q+=hd.ellip(p,I,(size*1.31,size*.73,size),6,3,color,closed=False)
    for i in range(9):
        u=(t*.051+i*.084+.12)%1
        x=-6.1+u*11.2
        y=4.0+.75*math.sin(i*1.31)+.25*math.sin(u*10)
        z=5.9+.66*i
        for side in (-1,1):
            q.append(_face(((x-.052,y,z),(x+.10,y,z+.038),
                            (x+.044,y+.096*math.sin(t*9.2+i),z+side*.183)), (74,83,95)))
    return _valid(q)


def street_environment(t=0., *, sick=1., items=("amulet","cheese","doll"),
                       cottage=True, sword=True, pot=True):
    """World coordinates. sick can be a scalar or a mapping woman/man/farmer/child."""
    q=[_street_base(),_street_life(t)]
    item_names={"man":"amulet","farmer":"cheese","child":"doll"}
    for role,mark in item_names.items():
        base,yaw,_=HOUSES[role]
        _,inside=_room(role)
        name="cursed_"+mark
        prop=getattr(a,name)(MARKS[role]["item"],t=t) if mark in items else []
        q.append(_place(_interior_grade(inside,_change_set(sick,role))+prop,base,yaw))
    if cottage:
        # The timber shell is already in the combined street layer.
        f, _, props, fire=cottage_environment(t,sick=_change_set(sick,"woman"),pot=pot,sword=sword)
        q.extend(cottage_in_street((f,props,fire)))
    return tuple(q)


def house_lights(role,t=0.,sick=1.):
    u=float(np.clip(sick,0,1))
    tint=hd.mix((243,183,127),(151,176,213),u)
    base,yaw,_=HOUSES[role]
    pos=V(base)+hd.Ry(yaw)@V((0,2.1,.41))
    return ((tuple(pos),tint,1.96-u*.91),)

