"""Not Past the Line characters and props. Metres, world Y up, local +Z front.

Gorm uses the broad build and earth palette of Bridge Troll's hd.human rig.
Mama uses the same rig at twice the scale. The animation dictionaries take
world metres and existing hd.human keys, and receive the solved '_*' anchors.
"""
import math

import numpy as np

from examples import quest_egg_assets as quest
from nightkit import face, facerig, fx, hands, hd
from nightkit.engine import transform

V = np.array
I = np.eye(3)
TAU = math.tau
GORM_H = 2.43
MAMA_SCALE = 2.
MAMA_H = 4.60
CLUB_LENGTH = 1.48
BOWL_RADIUS = .178
SKIN = (108, 128, 75)
MAMA_SKIN = (121, 141, 92)
TUNIC = (100, 72, 53)
DRESS = (128, 70, 92)
APRON = (223, 202, 159)
PINK = (217, 142, 137)
GOLD = (209, 162, 70)
HAIR = (105, 85, 72)
TUSK = (234, 223, 179)
PARTY_COLORS = ((116, 91, 158), (72, 118, 70), (222, 218, 187))


GORM_SPEC = hd.spec(
    h=GORM_H, build=1.92, skin=SKIN, hair=SKIN, hair_style="bald",
    eye=(210, 174, 73), lip=(105, 113, 67), brow=(56, 61, 37),
    tunic=TUNIC, tunic2=(91, 60, 43), sleeves="none", skirt=0.,
    pants=(119, 128, 76), boots=(91, 82, 52), belt=(145, 117, 75),
    buckle=(148, 119, 71),
)
MAMA_SPEC = hd.spec(
    h=MAMA_H/MAMA_SCALE, build=1.99, fem=.51, skin=MAMA_SKIN,
    hair=HAIR, hair_style="bald", eye=(178, 156, 78), lip=(129, 112, 83),
    brow=(75, 65, 56), tunic=DRESS, tunic2=(119, 68, 87), sleeves="short",
    skirt=0., pants=(138, 102, 104), boots=(113, 77, 62),
    belt=(178, 139, 107), buckle=(165, 126, 79),
)
PARTY_SPECS = (
    hd.spec(h=1.81, hair=(96, 87, 78), beard=(160, 145, 132), tunic=PARTY_COLORS[0], skirt=.38),
    hd.spec(h=1.78, fem=.55, tunic=(103, 116, 70), cloak=PARTY_COLORS[1], cloak_len=.66),
    hd.spec(h=1.83, tunic=PARTY_COLORS[2], tunic2=(181, 163, 134), skirt=.46, belt=(149, 122, 75)),
)
LOCAL_POSITIONS = {"rh","lh","rf","lf","pel","rhc","lhc","rshrug","lshrug"}
WORLD_POSITIONS = {"rh_w","lh_w","rf_w","lf_w"}
SOLVED_VECTORS = {"_RH","_RW","_RP","_rdir","_ldir","_rpalm","_lpalm","_hlw"}


def _clamp(x):
    return float(np.clip(x, 0, 1))


def _expression(p, mom):
    supplied = p.get("face")
    config = face.expr(supplied) if isinstance(supplied, str) else face.expr(**(supplied or {}))
    opening = p.get("mouth")
    grin = _clamp(p.get("smile" if mom else "grin", 0.))
    pout = _clamp(p.get("frown" if mom else "pout", 0.))
    clench = _clamp(p.get("clench", 0.))
    pucker = _clamp(p.get("pucker", 0.))
    if isinstance(opening, (int,float)):
        config["open"] = _clamp(opening)
        config["jaw"] = max(config["jaw"], .68*config["open"])
    config["teeth"] = max(config["teeth"], .93*clench, .51*grin)
    config["press"] = max(config["press"], .75*clench)
    config["round"] = max(config["round"], .92*pucker, .64*pout)
    config["open"] = max(config["open"], .07*pucker, .13*clench, .16*grin)
    config["wide"] = max(config["wide"], .73*clench, .67*grin)
    config["fill"] = max(config["fill"], .64*grin)
    for side in ("R","L"):
        config["sm"+side] += .82*grin - .63*pout
        config["cheek"+side] += .61*grin
        config["inner"+side] += .60*pout - .74*clench
        config["brow"+side] += p.get("brow"+side, p.get("brow", 0.)) - .33*clench
    config["bold"] = max(1.8, config["bold"])
    config["eye_size"] = max(1.21, config["eye_size"])
    config["_fx"] = ()
    return config


def _petal(q, c, r, size, color):
    for i in range(6):
        a = i*math.tau/6
        x, y = math.cos(a), math.sin(a)
        petal = V((x,y,0.))
        v = V((-y,x,0.))
        pts = [c+r @ (size*(u*petal+w*v)) for u,w in ((.14,-.12),(.60,-.28),(.99,0),(.60,.28),(.14,.12))]
        q.append(hd.face(pts,color,emit=True))
    q.extend(hd.ellip(c+r@V((0,0,.005)),r,(size*.27,size*.27,size*.105),8,4,(231,175,70)))


def _head_details(q, p, expression, mom):
    c, r, k = p["_head"], p["_RH"], p["_hk"]
    skin = MAMA_SKIN if mom else SKIN

    def pt(x, y, z):
        return c+r@V((x*k,y*k,z*k))

    nose = (.029,.026,.027) if mom else (.035,.030,.038)
    q += hd.ellip(pt(0,-.027,.093),r,V(nose)*k,9,6,hd.shade(skin,.96))
    for side in (-1,1):
        a,b,d = (pt(side*x,y,z) for x,y,z in ((.076,.025,-.009),(.078,-.026,.003),(.134,.035,-.032)))
        front=pt(side*.090,.005,.019)
        q.extend(hd.face(points,col) for points,col in (((a,front,d),skin),((front,b,d),hd.shade(skin,.82)),((b,a,d),skin)))
        q.append(hd.face((pt(side*.091,.006,.020),pt(side*.108,.015,.001),pt(side*.097,-.004,.012)),
                         hd.shade(skin,.76)))
        q += hd.ellip(pt(side*.021,-.040,.112),r,(.005*k,.003*k,.004*k),6,4,hd.shade(skin,.56))
        y=-.076-.010*expression["open"]
        ridge=facerig.on([[side*.023,y]],.004,expression)[0]
        base=c+r@(k*ridge)
        tip=base+r@V((side*.003*k,(.021 if mom else .032)*k,.007*k))
        q += hd.limb(base,tip,.0074*k,.0011*k,TUSK,n=6,m=1)
    if mom:
        for x,y,z,rx,ry,rz in ((0,.071,-.039,.092,.065,.073),
                              (-.069,.057,-.016,.032,.058,.055),
                              (.066,.066,-.014,.028,.056,.067),
                              (.041,.135,-.048,.067,.058,.062)):
            q += hd.ellip(pt(x,y,z),r,np.asarray((rx,ry,rz))*k,10,5,HAIR,
                          colfn=lambda i,j,_: (119,97,80) if (i+2*j)%9==0 else HAIR)
        flower=pt(.063,.117,.070)
        _petal(q,flower,r@hd.Rz(.21),.067*k,(254,236,200))
    else:
        q += hd.ellip(pt(-.026,.104,-.016),r@hd.Rz(.13),(.041*k,.019*k,.032*k),8,5,(77,86,48))
        q += hd.ellip(pt(.024,.105,-.026),r@hd.Rz(-.33),(.025*k,.014*k,.027*k),8,5,(84,91,53))
        q.append(hd.face((pt(.056,.066,.065),pt(.070,.039,.054),pt(.059,.042,.066)),(143,138,81)))


def _garment(q,p,mom):
    """Drape the skirt around the solved thighs, including in the deep bow."""
    rp=p["_RP"]
    pelvis=p["_pel"]
    side=hd.nz(V((rp[0,0],0,rp[2,0])))
    front=V((-side[2],0,side[0]))
    hips=[p["_rhip"],p["_lhip"]]
    knees=[p["_rknee"],p["_lknee"]]
    rings=[]
    n=20
    fractions=(.04,.47,.78,.96) if mom else (.02,.232,.408,.51)
    for j,u in enumerate(fractions):
        refs=[h+(k-h)*u for h,k in zip(hips,knees)]
        c=np.mean(refs,axis=0)
        c[1]=min(c[1]-(.032+.023*j),pelvis[1]-.075*j)
        if j==0:
            c=pelvis+V((0.,.052,0.))
        spread=abs((refs[0]-refs[1])@side)*.5
        depth=abs((refs[0]-refs[1])@front)*.5
        rx=max(.301+.031*j,spread+.157+.020*j) if mom else max(.329+.014*j,spread+.141+.022*j)
        rz=max(.212+.022*j,depth+.163+.037*j)
        front_of_knee=max(float((k-c) @ front) for k in knees)
        drape = _clamp((p.get("crouch",0.)-.40)/.24) if mom else 0.
        stretch = max(0.,front_of_knee+.20-rz) * drape * (.46,.84,1.,1.)[j]
        row=[]
        for i in range(n):
            theta=TAU*i/n
            d=math.sin(theta)
            wave=(1+.032*math.sin(i*2.51+j*.73))
            hem_drop=(.015 if mom else .011)*math.sin(3.7*i+.18*j)*j
            z=rz*d+stretch*max(0,d)**.61
            row.append(c+side*(rx*math.cos(theta)*wave)+front*(z*wave)+V((0,-hem_drop,0)))
        rings.append(row)
    for j in range(len(rings)-1):
        for i in range(n):
            following=(i+1)%n
            surface=(rings[j][i],rings[j][following],rings[j+1][following],rings[j+1][i])
            facing=math.sin(TAU*(i+.5)/n)
            cloth=(DRESS if mom else TUNIC)
            apron=mom and facing>.63
            tone=APRON if apron else cloth
            if j==len(rings)-2 and apron:
                tone=hd.shade(APRON,.93)
            q.append(hd.face(surface,hd.shade(tone,.80+.065*(i%4))))
            if mom and not apron and (j+2*i)%4==0:
                c=np.mean(surface,axis=0)
                norm=hd.nz(side*math.cos(TAU*(i+.5)/n)+front*facing)
                r=np.column_stack((np.cross(V((0.,1.,0.)),norm),V((0.,1.,0.)),norm))
                _petal(q,c+norm*.009,r,.034,(202,151,139))


def _tunic_details(q, p, mom):
    waist, rw = p["_waist"], p["_RW"]
    c, r = p["_chest"], p["_RW"]
    _garment(q,p,mom)
    if mom:
        hi=waist+rw@V((0.,.206,.230))
        lo=p["_pel"]+p["_RP"]@V((0.,.050,.254))
        for i in range(8):
            u,v=(i-4)/4,(i-3)/4
            edge=lambda c,r,x,w:c+r@V((x*w,0,-.041*x*x))
            q.append(hd.face((edge(hi,rw,u,.163),edge(hi,rw,v,.163),
                              edge(lo,p["_RP"],v,.232),edge(lo,p["_RP"],u,.232)),
                             hd.shade(APRON,.91+.032*(i%3))))
        for sd in (-1,1):
            start=c+r@V((sd*.151,.151,.120))
            end=hi+rw@V((sd*.149,-.037,.013))
            q+=hd.limb(start,end,.014,.013,(183,145,106),n=5,m=1)
        q+=hd.bx(lo+V((0.,-.043,.018)),p["_RP"],(.15,.013,.009),(177,137,112))
        return
    for side in ("r","l"):
        sh,el,wr=(p["_"+side+key] for key in ("sh","el","wrist"))
        q+=hd.limb(sh+.17*(el-sh),el,.091,.057,SKIN,n=8,m=2,bulge=.14)
        q+=hd.limb(el+.054*(wr-el),wr,.056,.034,SKIN,n=8,m=2,bulge=.16)
        q+=hd.limb(wr+.056*(el-wr),wr+.17*(el-wr),.040,.043,(102,76,55),n=7,m=1)
    belt_center=p["_pel"]+p["_RP"]@V((0,.081,0))
    rp=p["_RP"]
    for i in range(3):
        q += hd.loft([belt_center+rp@V((0,(i-1)*.014,0)),belt_center+rp@V((0,(i-1)*.014+.012,0))],
                     [rp[:,0]]*2,[rp[:,2]]*2,[(.319,.218)]*2,16,
                     (157,127,82),cap0=False,cap1=False)
    q += hd.ellip(belt_center+rp@V((-.17,0,.192)),rp,(.038,.036,.034),7,4,(155,128,86))
    for fasten in (-1,1):
        begin=belt_center+rp@V((-.164+fasten*.014,-.003,.206))
        q += hd.limb(begin,begin+rp@V((fasten*.018,-.132,.025)),.009,.006,(156,126,82),n=5,m=1)
    for cx,cy,cz,tilt in ((-.192,.038,.171,.18),(.195,-.185,.128,-.17)):
        rr=rw@hd.Ry(2.1*cx)@hd.Rz(tilt)
        loc=c+rw@V((cx,cy,cz))
        q += hd.bx(loc,rr,(.054,.061,.010),(151,103,68))
        for sd in (-1,1):
            for idx in range(3):
                q += hd.bx(loc+rr@V((.052*sd,.045-idx*.045,.012)),rr,(.008,.003,.002),(203,155,101))


def _bracelet(wrist, forearm_direction, scale=1.):
    rot=fx._rot_to(forearm_direction)@hd.Rx(math.pi/2)
    p=V(wrist)-V(forearm_direction)*.061*scale
    # Closed faceted cuff with inset outer hoop. Diameter is .28 m on Mama.
    prof=[(.044,-.032),(.068,-.032),(.075,-.020),(.070,.024),(.062,.031),(.044,.031)]
    q=hd.lathe(p,rot,[(r*scale,h*scale) for r,h in prof],12,GOLD,cap0=False,cap1=False,
               colfn=lambda i,j: (243,207,115) if i in (1,3) or j%5==0 else (174,126,47))
    q += hd.lathe(p,rot,[(.070*scale,.003*scale),(.078*scale,.006*scale),(.072*scale,.012*scale)],
                  12,(250,216,127),cap0=False,cap1=False)
    return q, p


def _solved(p, rig, base, scale):
    for key,value in rig.items():
        if not key.startswith("_") or value is None:
            continue
        if key in SOLVED_VECTORS:
            p[key]=value
        elif key=="_hk":
            p[key]=value*scale
        elif key=="_torso":
            p[key]=[(base+c*scale,r,rx*scale,rz*scale) for c,r,rx,rz in value]
        elif key.endswith("tips"):
            p[key]=[base+V(point)*scale for point in value]
        elif isinstance(value,np.ndarray) and value.shape==(3,):
            p[key]=base+value*scale


def _body(p, mom):
    scale=MAMA_SCALE if mom else 1.
    base=V(p.get("base",(0.,0.,0.)),float)
    rig={key: value for key,value in p.items() if not key.startswith("_")}
    rig["base"]=(0.,0.,0.)
    for key in LOCAL_POSITIONS.intersection(rig):
        if rig[key] is not None:
            rig[key]=V(rig[key],float)/scale
    for key in WORLD_POSITIONS.intersection(rig):
        if rig[key] is not None:
            rig[key]=(V(rig[key],float)-base)/scale
    for key in ("crouch","stride","lift"):
        if key in rig:
            rig[key] /= scale
    expression=_expression(p,mom)
    rig.update(face=expression,head_scale=p.get("head_scale",1.32 if mom else 1.34))
    rig.setdefault("rpole",(1.,-.38,-.52))
    rig.setdefault("lpole",(-1.,-.38,-.52))
    rig.setdefault("rfingers","relaxed")
    rig.setdefault("lfingers","relaxed")
    q=hd.human(MAMA_SPEC if mom else GORM_SPEC,rig)
    _head_details(q,rig,expression,mom)
    _tunic_details(q,rig,mom)
    if mom:
        cuff,c=_bracelet(rig["_lwrist"],rig["_ldir"])
        q+=cuff
        rig["_bracelet"]=c
        rt=rig["_ltips"]
        rig["_pinch"]=.5*(rt[0]+rt[1])
    rig["_nose"]=rig["_head"]+rig["_RH"]@V((0,-.028,.120))*rig["_hk"]
    rig["_kiss"]=rig["_head"]+rig["_RH"]@V((0,-.052,.103))*rig["_hk"]
    _solved(p,rig,base,scale)
    return transform([f for f in q if f],lambda point:tuple(base+V(point)*scale))


def gorm(P):
    """Populate solved hands, nose, head and pelvis. Mouth, pout, grin, clench 0..1."""
    return _body(P,False)


def mama(P):
    """Populate shared joints plus '_bracelet', '_pinch', '_kiss'. Smile/frown/pucker 0..1."""
    return _body(P,True)


def gorm_pose(mode,base=(0.,0.,0.),yaw=0.,*,t=0.,u=0.):
    """Named reference blocking poses. t in seconds, u is the scene's 0..1 motion progress."""
    u=_clamp(u)
    d=dict(base=base,yaw=yaw,rfingers="grip",lfingers="relaxed",head=(.03,0.,0.))
    sin=math.sin
    if mode=="run":
        d.update(walk=t*11.4,stride=.53,lift=.24,lean=.32+.04*sin(t*20),
                 rh=(.47,1.97,.29),lh=(-.50,1.19,.16+.34*sin(t*11.4)),
                 browR=-.2,mouth=.26,clench=.49)
    elif mode=="freeze":
        d.update(rf=(.26,.097,.38),lf=(-.35,.34+.08*sin(t*11),-.42),
                 rh=(.59,1.76,.64),lh=(-.68,1.54,.19+.14*sin(t*11)),
                 lean=.12,roll=.037*sin(t*13),mouth=.34,pout=.63)
    elif mode=="sulk":
        d.update(walk=t*6.4,stride=.34,lift=.10,lean=.25,
                 rh=(.47,1.05,.24),lh=(-.52,1.07,.09),head=(.04,-.29,.015),pout=.85)
    elif mode=="slurp":
        y=1.48+.46*u
        d.update(crouch=.12,lean=.17,head=(0,-.15-.26*u,.055),mouth=.25+.24*u,pout=.32,
                 rh=(.274,y,.51),lh=(-.274,y,.51),rfingers="open",lfingers="open",
                 rpalm=(-.81,.25,.11),lpalm=(.81,.25,.11))
    elif mode=="skid":
        d.update(crouch=.18,lean=-.27,rf=(.26,.097,.39),lf=(-.28,.097,-.17),
                 rh=(.57,1.62,.38),lh=(-.57,1.44,.41),head=(.10,.02,-.04),clench=.88)
    elif mode in ("shrink","scuff"):
        d.update(crouch=.19+.10*u,lean=.19,head=(.14,-.22,-.09),pout=.68,
                 rh=(.34,1.22,-.31),lh=(-.36,1.23,-.31),rfingers="relaxed",
                 rshrug=(.068,.028),lshrug=(.068,.028))
        if mode=="scuff":
            d.update(rf=(.29,.106+.042*sin(t*7.)**2,.14+.22*sin(t*7.)),
                     lf=(-.27,.097,-.081))
    elif mode=="paw":
        d.update(crouch=.17,lean=.36,rf=(.29,.12+.068*sin(t*11)**2,.15+.30*sin(t*11)),
                 lf=(-.30,.10,-.15),rh=(.57,1.71,.36),lh=(-.50,.97,.16),grin=.79)
    else:
        raise ValueError(f"Unknown Gorm pose {mode!r}")
    return d


def mama_pose(mode,base=(0.,0.,0.),yaw=0.,*,t=0.,u=0.):
    """Rising, hands on hips, nose kiss, collar reach, toss, kick and return presets."""
    u=_clamp(u)
    d=dict(base=base,yaw=yaw,head=(.02,-.04,0),smile=.47)
    if mode=="rise":
        d.update(crouch=.98*(1-u),lean=.29*(1-u),
                 rh=(.95,2.44-.62*(1-u),.12),lh=(-.94,2.69-.76*(1-u),.42),
                 smile=.26,browL=.25)
    elif mode=="hips":
        d.update(rh=(.850,2.48,.11),lh=(-.850,2.48,.11),
                 rpole=(1.,-.39,-.32),lpole=(-1.,-.39,-.32),frown=.31,browL=.42)
    elif mode=="kiss":
        d.update(crouch=.34+.58*u,lean=.34+1.11*u,head=(0,.31+.62*u,.015),
                 rf=(.46,.16,.13+.49*u),lf=(-.45,.16,-.13-.54*u),
                 rh=(1.09,2.70-.81*u,.43+.17*u),lh=(-1.09,2.70-.81*u,.42+.17*u),pucker=u)
    elif mode in ("reach","toss"):
        rz=.78+.67*u if mode=="reach" else .86-.73*u
        ly=3.14-.51*u if mode=="reach" else 2.65+1.21*u
        d.update(lean=.22+.26*u if mode=="reach" else .22-.37*u,
                 twist=-.28 if mode=="reach" else -.24+1.1*u,
                 lh=((- .61-.26*u) if mode=="reach" else (-.99+.07*u),ly,rz),rh=(1.06,2.59,.33-.12*u),
                 lfingers="pinch",lpalm=(.34,.56,-.24),head=(-.082,-.24,.03))
    elif mode=="kick":
        d.update(crouch=.12,lean=-.14,rf=(.45,.16+.47*u,.13+.61*u),lf=(-.43,.181,-.10),
                 rh=(.90,2.67,.16),lh=(-.93,2.67,.25),head=(.12,-.39,.04))
    elif mode=="walk":
        d.update(walk=t*5.9,stride=.65,lift=.21,lean=.13,head=(.03,-.09,.02))
    else:
        raise ValueError(f"Unknown Mama pose {mode!r}")
    return d


def anchors(P):
    """World-space grips, face contacts and left bracelet/pinch (Mama)."""
    return {label:P[key] for label,key in (
        ("right_grip","_rgrip"),("left_grip","_lgrip"),("nose","_nose"),("head","_head"),
        ("kiss","_kiss"),("bracelet","_bracelet"),("pinch_grip","_pinch")) if key in P}


def bracelet_glint(center,t,t0,*,rotation=I):
    """Short four-point gold highlight, usable on Mama or her isolated hand."""
    u=(t-t0)/.24
    if not 0<=u<1:
        return []
    c=V(center,float)
    r=V(rotation)
    extent=.216*math.sin(math.pi*u)**.72
    points=[c+r@V((x*extent,y*extent,.145)) for x,y in
            ((1,0),(.15,.15),(0,1),(-.15,.15),(-1,0),(-.15,-.15),(0,-1),(.15,-.15))]
    center=c+r@V((0,0,.147))
    q=[hd.face((center,points[i],points[(i+1)%8]),(253,227,143),emit=True) for i in range(8)]
    for f in q:
        if f:
            f["nobias"]=True
    return [f for f in q if f]


def club_rotation(axis, roll=0.):
    """Orient local +Y toward the striking end."""
    d=hd.nz(V(axis,float))
    face_out,_=hd.frame_for(d,(0.,0.,1.))
    return np.column_stack((np.cross(d,face_out),d,face_out)) @ hd.Ry(roll)


def club_anchors(grip,rotation=I):
    axis=V(rotation)[:,1]
    return dict(grip=V(grip,float),axis=axis,tip=V(grip)+axis*1.25)


def ogre_club(grip,rotation=I):
    """Nailed wood, 1.48 m along local Y, with the origin in Gorm's grip."""
    c,r=V(grip,float),V(rotation)
    wood=((119,81,54),(139,96,58),(100,66,43),(151,106,68))
    q=hd.lathe(c,r,[(.063,-.23),(.083,-.205),(.051,-.134),(.051,.29),(.101,.61),(.174,.91),
                    (.180,1.103),(.133,1.225),(.067,1.25)],10,wood[0],colfn=lambda i,j:wood[(j+i//4)%4])
    for i in range(6):
        q+=hd.lathe(c+r@V((0.,-.145+i*.052,0.)),r,[(.060,0.),(.061,.023)],10,
                    (81,69,53) if i%2 else (105,89,62),cap0=False,cap1=False)
    for i in range(10):
        theta=math.tau*(i/5+.073*(i//5))
        y=.87+.19*(i//5)+.021*math.sin(3*i)
        rr=r@hd.Ry(theta)
        h=c+r@V((.158*math.sin(theta),y,.158*math.cos(theta)))
        q+=hd.bx(h+rr@V((0,0,.033)),rr,(.024,.023,.038),(118,119,105))
        q+=hd.bx(h+rr@V((0.,0,.066)),rr,(.032,.029,.015),(166,162,135))
    return q


def soup_bowl(center,rotation=I,*,steam=None):
    """Wooden bowl at its bottom centre. steam=None switches steam off."""
    c,r=V(center,float),V(rotation)
    q=hd.lathe(c,r,[(.065,0.),(.102,.009),(.142,.053),(.171,.104),(.178,.128),
                    (.162,.136),(.153,.112),(.128,.071),(.057,.025)],12,(136,88,48),
                cap1=False,colfn=lambda i,j:(172,113,64) if (i==4 or j%4==0) else (125,84,49))
    q+=hd.lathe(c,r,[(.140,.096),(.147,.106)],12,(188,129,54),cap0=False)
    for i in range(6):
        angle=2.4*i
        pos=c+r@V((.108*math.cos(angle),.107,.108*math.sin(angle)))
        q+=hd.bx(pos,r@hd.Ry(angle),(.017,.002,.010),(211,174,90) if i%3 else (119,139,72))
    if steam is not None:
        for i in range(8):
            a=(steam*.84+i*.193)%1
            d=V((.074*math.sin(a*6+i),.15+a*.30,.045*math.cos(a*5+i)))
            sz=.023*math.sin(math.pi*a)
            q+=hd.ellip(c+r@d,r,(sz*.75,sz*1.39,sz),(6),(4),(228,223,193)) if sz>.003 else []
    return q


def bowl_from_hands(P):
    r,l=P["_rgrip"],P["_lgrip"]
    return .5*(r+l)+V((0,-.021,.017))


def mama_arm(shoulder,wrist,*,pole=(.29,-.40,1.), palm=(0,1,0)):
    """Left arm alone for the soup hand-off. Returns (faces, bowl-bottom anchor, bracelet anchor)."""
    shoulder,wrist=V(shoulder,float),V(wrist,float)
    k=MAMA_H/1.78
    elbow,end=hd.ik2(shoulder,wrist,.29*k,.255*k,V(pole,float))
    d=hd.nz(end-elbow)
    q=hd.limb(shoulder,elbow,.192,.085,DRESS,n=9,m=2,bulge=.04)
    q+=hd.limb(elbow,end,.080,.061,MAMA_SKIN,n=9,m=2,bulge=.035)
    cuff,brace=_bracelet(end,d,MAMA_SCALE)
    q+=cuff
    info={}
    q+=hands.hand(end,d,palm,"open",MAMA_SKIN,k,side=-1,out=info)
    bowl=end+info["d"]*(.073*k)+info["pn"]*(.011*k)
    return [f for f in q if f],bowl,brace


def knight_collar(P):
    """Attachment behind the series knight's neck; call the existing knight first."""
    return P["_neck"]+P["_RW"]@V((0.,.006,-.064))


def knight_gear(P):
    """Optional reference helper, uses the series sword and star shield."""
    orientation=P["_RW"]
    sword=P.get("_rgrip",P["_rwrist"]+P["_rdir"]*.062)
    shield=P["_lwrist"]+orientation@V((-.042,-.052,.035))
    return hd.sword(sword,orientation@V((.23,.85,.47)),orientation[:,2]),quest.shield(shield,orientation)


def party(center,yaw=math.pi,*,t=0.):
    q=[]
    for i,(spec,offset) in enumerate(zip(PARTY_SPECS,(-1.05,.10,1.22))):
        amp=.09*math.sin(t*9.4+i*.87)
        base=V(center,float)+V((offset,0,.28*(i%2)))
        p=dict(base=base,yaw=yaw,rh=(.43,1.66+amp,.29),lh=(-.34,1.01,.22),
               rfingers="wave",rpole=(1,-.29,-.43),head=(.07*math.sin(t*2+i),.03,0.))
        q+=hd.human(spec,p)
        if i==0:
            c=p["_head"]+p["_RH"]@V((0.,.083,0.))
            q+=hd.lathe(c,p["_RH"],[(.17,0),(.173,.022),(.092,.037),(.055,.205),(.014,.34)],
                        10,PARTY_COLORS[0],colfn=lambda i,j:(140,119,175) if i<2 else PARTY_COLORS[0])
        elif i==2:
            q+=hd.bx(p["_chest"]+p["_RW"]@V((0,0,.13)),p["_RW"],(.027,.046,.010),(221,182,93))
    return [f for f in q if f]
