"""Ten Potions models. Metres, Y up, characters face local +Z, right is +X.

Pose inputs follow hd.human. Call boss/knight before reading the solved anchors.
Props are independent so animation can carry, release and replace them.
"""
import math

import numpy as np

from nightkit import face, hd
from examples.quest_egg_assets import knight as series_knight, shield as star_shield

V = np.array
I = np.eye(3)
RED = (177, 51, 45)
RUST = (134, 40, 41)
HORN = (232, 192, 142)
GOLD = (213, 158, 64)
IRON = (63, 61, 81)
CLOTH = (107, 66, 49)
HAIR = (27, 20, 28)
DARK = (35, 29, 39)
BOSS_SPEC = hd.spec(h=2.49, build=1.59, skin=RED, hair_style="bald",
                   eye=(250, 192, 44), brow=(71, 26, 35), lip=(105, 35, 41),
                   tunic=IRON, tunic2=(60, 52, 67), sleeves="short",
                   skirt=.36, pants=(53, 40, 57), boots=(46, 37, 51),
                   belt=(112, 53, 53), buckle=GOLD, detail=.85)
MERCHANT_SPEC = dict(BOSS_SPEC, skin=(183, 100, 70), tunic=CLOTH, tunic2=(98, 58, 42), sleeves="long",
                     skirt=.41, pants=(82, 52, 44), boots=(65, 49, 45),
                     belt=(77, 48, 38))
POSES = ("idle", "wave", "bell", "rub", "pour", "whisper", "offer",
         "leap", "sit", "pant", "rip", "roar", "swipe", "run", "crawl", "slide")


def _unit(x):
    return max(0., min(1., float(x)))


def _lerp(a, b, u):
    return (1-u)*V(a, float)+u*V(b, float)


def _path(points, steps=3):
    """Round polyline corners while preserving both sockets."""
    points = [V(p, float) for p in points]
    out = [points[0]]
    for i in range(len(points)-1):
        a, b = points[i:i+2]
        prev = points[max(i-1, 0)]
        after = points[min(i+2, len(points)-1)]
        for j in range(1, steps+1):
            u = j/steps
            out.append(.5*((2*a)+(b-prev)*u+(2*prev-5*a+4*b-after)*u**2
                            +(-prev+3*a-3*b+after)*u**3))
    return out


def _shell(centres, rotation, sizes, color, *, angle=(0., math.tau), n=14):
    return hd.loft(centres, [rotation[:, 0]]*len(centres),
                   [rotation[:, 2]]*len(centres), sizes, n, color,
                   th0=angle[0], th1=angle[1], cap0=False, cap1=False, closed=False,
                   colfn=lambda i,j: hd.shade(color, (.83, 1., 1.08, .95, .91)[j % 5]))


def _horn_points(head, R, side, k):
    return [head+R@V((side*x*k, y*k, z*k)) for x,y,z in
            ((.080,.057,-.022),(.144,.119,-.053),(.197,.20,-.063),(.189,.263,-.038))]


def _tube(pts, radii, color):
    frames = [hd.frame_for(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)], (0,1,0))
              for i in range(len(pts))]
    return hd.loft(pts, [R[0] for R in frames], [R[1] for R in frames],
                   [(r,r) for r in radii], 8, color,
                   colfn=lambda i,j: hd.shade(color, (.83,.95,1.10,1.03)[j % 4]))


def _armor(P):
    ch,R = P["_chest"], P["_RW"]
    out = hd.ellip(ch+R@V((0,-.05,.112)),R,(.245,.27,.122),10,6,IRON,
                   colfn=lambda i,j,_: hd.shade(IRON, (1.20,1.03,.83,1.09)[j % 4]))
    out += hd.poly_decal(ch+R@V((0,.006,.238)),R[:,2],R[:,1],
                         ((0,.078),(.054,0),(0,-.084),(-.054,0)), (249,104,63),emit=True)
    for side in (-1,1):
        c = ch+R@V((side*.366,.126,-.015))
        out += hd.ellip(c,R@hd.Rz(-side*.30),(.19,.104,.162),9,5,IRON,
                        colfn=lambda i,j,_: (107,89,103) if i==2 else hd.shade(IRON,1.17))
        out += hd.limb(c+R@V((side*.035,.04,0)),c+R@V((side*.185,.158,-.022)),
                       .074,.006,(119,99,116),n=6,m=1)
    return out


def _hood(P, disguise):
    C,R,k = P["_head"],P["_RH"],P["_hk"]
    def at(x,y,z):
        return C+R@V((x*k,y*k,z*k))
    rings=[]
    centers=[]
    for rx,ry,offset,z in ((.112,.121,.009,.084),(.160,.182,.047,.011),
                          (.158,.173,.041,-.068),(.104,.126,.031,-.139),
                          (.038,.060,.030,-.173)):
        ring=[]
        for j in range(20):
            a=math.tau*j/20
            x=rx*math.cos(a)
            y=ry*math.sin(a)+offset
            y += .065*math.exp(-((abs(x)-.117)/.032)**2)*max(0.,math.sin(a))*disguise
            ring.append(at(x,y,z))
        rings.append(ring)
        centers.append(at(0,offset,z))
    out=hd.rings_mesh(rings,CLOTH,centers,cap0=False,cap1=True,
                       colfn=lambda i,j: (151,103,64) if i==0 else hd.shade(CLOTH,.83+.09*(j%4)))
    for i in range(20):
        a,b=rings[0][i],rings[0][(i+1)%20]
        out+=hd.limb(a,b,.008,.008,(168,118,69),n=4,m=1)
    # Small open rims keep the eyes and brows visible.
    for side in (-1,1):
        ring=[at(side*.053+.035*math.cos(j*math.tau/12),
                 .014+.027*math.sin(j*math.tau/12),.115) for j in range(12)]
        for a,b in zip(ring,ring[1:]+ring[:1]):
            out+=hd.limb(a,b,.0038*k,.0038*k,(158,106,62),n=4,m=1)
        out+=hd.limb(at(side*.086,.024,.109),at(side*.108,.032,.069),
                     .004,.004,(158,106,62),n=4,m=1)
    out+=hd.limb(at(-.019,.021,.116),at(.019,.021,.116),.0045,.0045,(168,112,65),n=5,m=1)
    return out


def _cloak(P, phase):
    R=hd.Ry(P.get("yaw",0.))
    neck,ch,pel=P["_neck"],P["_chest"],P["_pel"]
    hem=pel+R@V((.037*math.sin(phase),-max(.31,min(.62,pel[1]-P["base"][1]-.14)),-.13))
    centers=[neck+R@V((0,.035,-.04)),ch+R@V((0,.11,-.08)),
             pel+R@V((0,.01,-.13)),hem]
    radii=[(.167,.146),(.363,.235),(.366,.248),(.465,.25)]
    out=_shell(centers,R,radii,CLOTH,angle=(.04,-math.pi-.04))
    for side in (-1,1):
        local=[(.13,.05,.098),(.22,-.10,.17),(.16,-.35,.176),(.24,-.69,.159)]
        pts=[neck+R@V((side*x,y,z)) for x,y,z in local]
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            outer0=a+R@V((side*.074,0,-.042))
            outer1=b+R@V((side*.095,0,-.052))
            face=hd.face((a,outer0,outer1,b), hd.shade(CLOTH,1.12+.08*(i%2)),closed=False)
            if face:
                out.append(face)
            out+=hd.limb(a,b,.015,.012,(152,103,64),n=5,m=1)
    out += hd.ellip(ch+R@V((0,.14,.183)),R,(.043,.042,.021),8,5,(164,113,64))
    return out


def moustache(center, rotation=I, *, tilt=0., amount=1.):
    """Fake moustache centred just under the nose, or carried at a solved grip."""
    a=_unit(amount)
    if not a:
        return []
    R=V(rotation)@hd.Rz(float(np.clip(tilt,-1.,1.))*.38)
    c=V(center,float)
    out=[]
    for side in (-1,1):
        points=[c+R@V((side*x*a,y*a,z*a)) for x,y,z in
                ((0,0,0),(.067,.002,.016),(.129,-.019,.003),(.174,.006,-.024),
                 (.197,.042,-.028))]
        radii=[a*x for x in (.028,.047,.036,.023,.004)]
        out+=_tube(points,radii,HAIR)
    return out


mustache = moustache


def _tail(P, phase, swipe, target):
    R=hd.Ry(P.get("yaw",0.))
    root=P["_pel"]+P["_RP"]@V((0,-.072,-.127))
    ground=P["base"][1]
    root_y=root[1]-ground
    # Off-centre hook for the shop tell, behind the leg and forward around the end of the counter.
    relaxed=[(0,root_y,-.02),(.09,root_y-.19,-.40),
             (.52,max(.26,root_y-.52),-.65),(.91,.36,-.46),
             (1.24,.36,-.05),(1.47,.51,.33),(1.53,.79,.55)]
    sweep=[(0,root_y,-.02),(.10,root_y-.11,-.40),(.49,.85,-.62),
           (1.05,.83,-.48),(1.60,.85,-.15),(2.02,.90,.35),(2.19,.94,.78)]
    a=_unit(swipe)
    pts=[]
    for i,(rest,hit) in enumerate(zip(relaxed,sweep)):
        p=_lerp(rest,hit,a)
        u=i/(len(relaxed)-1)
        p[0]+=.19*u*math.sin(phase-u*3.6)*(1-a)
        p[1]+=.13*u*math.sin(phase*.84-u*3.9)*(1-a)
        p[2]+=.26*u*math.cos(phase-u*3.2)*(1-a)
        if P.get("tail_trail"):
            p[0]*=.45
            p[2]-=1.34*u
        pts.append(root+R@V((p[0],p[1]-root_y,p[2])))
    point_offset=R@V((.012,.103,.04))
    if target is not None:
        bend=V(target,float)-pts[-1]-point_offset
        pts=[point+bend*(i/(len(pts)-1))**2.5 for i,point in enumerate(pts)]
        approach=pts[-1]-root
        approach[1]=0.
        pts[-2]=pts[-1]-hd.nz(approach)*.37+V((0,.055,0))
    pts=_path(pts,3)
    radii=np.interp(np.linspace(0,1,len(pts)),[0,.25,.62,.88,1],[.149,.151,.111,.075,.009])
    out=_tube(pts,radii,(219,53,47))
    for i in (4,6,8,10,12,14,16,17):
        back=hd.nz(pts[i]-pts[i-1])
        up=hd.nz(V((0,1,0))-back*back[1])
        c=pts[i]+up*radii[i]*.84
        lr=hd.nz(np.cross(back,up))
        tip=c+up*(.135+.32*radii[i])+back*.07
        out+=hd.limb(c,tip,.65*radii[i],.005,HORN if i%4==0 else (250,142,88),n=4,m=1,flat=.56,ref=lr)
    out+=hd.limb(pts[-2],pts[-1]+point_offset,.082,.003,(248,93,66),n=4,m=1,flat=.7)
    P["tail_tip"]=pts[-1]+point_offset
    P["tail_points"]=np.asarray(pts)
    P["tail_sweep_plane"]=(np.array((root[0],ground+.90,root[2])),np.array((0.,1.,0.)))
    return out


def boss(P, *, disguise=0., mustache=0., mustache_tilt=0., cloak_scrap=0.,
         tail_wag=0., tail_swipe=0., tail_target=None, expression=None):
    """Return the same demon in either costume. 0..1 costume controls, wag in radians.

    The rig accepts named expression via P['expression'] or the keyword. Public
    solved anchors include tail_tip, tail_sweep_plane and mustache_in_hand.
    For the shelf gag a nearby world-space tail_target drives the tip.
    """
    d=_unit(disguise)
    P.setdefault("base",(0.,0.,0.))
    mode=expression or P.get("expression", "grin" if d>.5 else "roar")
    expressions={
        "grin":("smug",dict(open=.16,smR=.77,smL=.55)),
        "roar":("angry",dict(open=.94,jaw=.65)),
        "pant":("neutral",dict(open=.48,round=.65,eyesR=.7,eyesL=.7,cheekR=.44,cheekL=.44)),
        "whisper":("smug",dict(open=.21,round=.47)),
        "neutral":("neutral",dict(open=.04)),
    }
    P.setdefault("head_scale",1.14)
    P.setdefault("rfingers","grip")
    P.setdefault("lfingers","relaxed")
    preset,overrides=expressions[mode]
    P.setdefault("face",face.expr(preset,**overrides))
    if d:
        P.setdefault("crouch",.47*d)
        P.setdefault("lean",.35*d)
    spec=MERCHANT_SPEC if d>=.5 else BOSS_SPEC
    out=hd.human(spec,P)
    C,R,k=P["_head"],P["_RH"],P["_hk"]
    if d>=.5:
        out+=_cloak(P,tail_wag)+_hood(P,d)
    else:
        out+=_armor(P)
        for side in (-1,1):
            points=_horn_points(C,R,side,k)
            out+=_tube(points,[.087,.067,.035,.004],HORN)
            if side==1 and cloak_scrap>0:
                a=_unit(cloak_scrap)
                p=points[1]
                scrap=[p+R@V(q)*a for q in ((-.048,.068,.032),(.075,.034,.045),
                       (.158,-.024,.031),(.123,-.219,.021),(.07,-.150,.051),
                       (.053,-.236,.013),(.014,-.126,.061),(-.032,-.043,.042))]
                for i in range(1,len(scrap)-1):
                    facet=hd.face((scrap[0],scrap[i],scrap[i+1]),hd.shade(CLOTH,(1.16,.93)[i%2]),closed=False)
                    if facet:
                        out.append(facet)
    for side in ("r","l"):
        if P.get(side+"fingers") in ("open","relaxed") and d<.5:
            D=P["_"+side+"dir"]
            for tip in P["_"+side+"tips"][:4]:
                out+=hd.limb(tip-.004*D,tip+.040*D,.017,.002,HORN,n=5,m=1)
    lip=C+R@V((0,-.029*k,.125*k))
    P["mustache_mount"]=lip
    tips=P["_rtips"]
    P["mustache_in_hand"]=(tips[0]+tips[1])*.5
    P["mustache_rip_target"]=lip+R@V((.115,-.017,.007))
    P["mustache_rotation"]=R
    P["mouth_anchor"]=C+R@V((0,-.066*k,.106*k))
    out+=moustache(lip,R,tilt=mustache_tilt,amount=mustache)
    out+=_tail(P,tail_wag,tail_swipe,tail_target)
    return [q for q in out if q]


def boss_pose(mode,base=(0.,0.,0.),yaw=0.,*,t=0.,u=0.,disguise=0.):
    """Reference blocking, local positions in metres. u moves from pose entry to exit."""
    a=_unit(u)
    wave=math.sin(t*7.)
    p=dict(base=base,yaw=yaw,crouch=.47*disguise+.012*wave,
           lean=.35*disguise,head=(.035*wave,.02,-.037*wave),
           rpole=(1.,-.40,-.58),lpole=(-1.,-.40,-.58),expression="grin" if disguise else "neutral")
    if mode=="idle":
        return p
    if mode=="wave":
        p.update(rh=(.70,1.83+.095*wave,.35),lh=(-.48,1.09,.30),rfingers="open",rpalm=(0,0,1))
    elif mode=="bell":
        p.update(rh=(.43,1.225+.13*(1-a),.60),lh=(-.49,1.37,.31),rfingers="point")
    elif mode=="rub":
        p.update(rh=(.15,1.49+.024*wave,.65),lh=(-.13,1.42-.023*wave,.62),
                 rfingers="relaxed",lfingers="relaxed",rpalm=(-1.,0.,0.),lpalm=(1.,0.,0.))
    elif mode=="pour":
        p.update(twist=.22*a,rh=(.62,1.51-.21*a,-.14+.24*a),lh=(-.57,1.36,.08),rfingers="grip")
    elif mode=="whisper":
        p.update(crouch=.54,lean=.52,head=(.08,.09,-.09),
                 rh=(.38,1.49,.55),lh=(-.46,1.20,.39),rpalm=(-1.,.3,.1),
                 rfingers="open",expression="whisper")
    elif mode=="offer":
        p.update(rh=(.33,1.31+.14*a,.55+.27*a),lh=(-.49,1.33,.36),rpalm=(-1.,0.,0.))
    elif mode=="leap":
        p.update(crouch=.17+.20*a,rh=(.82,1.48+.46*a,.52),lh=(-.80,1.48+.46*a,.49),
                 rf=(.35,.18+.26*a,.31),lf=(-.37,.14+.26*a,-.21),rfingers="open",expression="pant")
    elif mode in ("sit","pant","rip"):
        p.update(crouch=.62+.017*wave,lean=.13,rf=(.40,.089,.54),lf=(-.42,.089,.51),
                 rkpole=(.40,0,1),lkpole=(-.40,0,1),rh=(.67,1.12,.25),
                 lh=(-.67,1.13,.29),expression="pant" if mode!="sit" else "neutral")
        if mode=="rip":
            p.update(rh=(.258+.462*a,1.513-.10*a,.365+.178*a),head=(-.11,.05,.04),
                     rfingers="pinch",rpalm=(-1,0,0))
    elif mode in ("roar","swipe"):
        p.update(crouch=.13,lean=.19,twist=-.31+.59*a if mode=="swipe" else 0,
                 rh=(.90,1.85-.28*a,.37),lh=(-.86,1.69,.41),rfingers="open",lfingers="open",
                 expression="roar")
    elif mode in ("run","crawl"):
        low=mode=="crawl"
        swing=math.sin(t*13)
        p.update(crouch=.44 if low else .14,lean=.81 if low else .48,walk=t*13,
                 stride=.40,lift=.18,rh=(.43,.96-.36*low,.43+.19*swing),
                 lh=(-.45,.96-.36*low,.43-.19*swing),tail_trail=True,
                 head=(.05,.32,-.03),expression="pant")
    elif mode=="slide":
        p.update(crouch=.54,lean=-.25+.48*a,rf=(.36,.089,.56),lf=(-.37,.089,-.22),
                 rh=(.63,1.43,.32),lh=(-.66,1.43,.29),expression="pant")
    else:
        raise ValueError(f"Unknown Boss Shop pose {mode!r}")
    return p


def anchors(P):
    """Solved prop contacts, in world space."""
    return {**{key:P[key] for key in ("tail_tip","tail_points","tail_sweep_plane",
                                     "mustache_mount","mustache_rip_target","mustache_in_hand",
                                     "mustache_rotation","mouth_anchor")},
            "right_grip":P["_rgrip"],"left_grip":P["_lgrip"],
            "right_axis":P["_rdir"],"left_axis":P["_ldir"]}


def knight(P, helmet_on=True):
    P.setdefault("rfingers","grip")
    P.setdefault("lfingers","grip")
    q=series_knight(P,helmet_on=helmet_on)
    P["potion_grip"]=P["_rgrip"]
    P["potion_axis"]=P["_rdir"]
    return q


def potion_grip(P, side="r"):
    return P["_"+side+"grip"]


def knight_shield(P, facing=None):
    """Series star shield strapped across the solved left forearm."""
    arm=hd.nz(P["_lwrist"]-P["_lel"])
    outward=V(facing,float) if facing is not None else -P["_lpalm"]
    normal=hd.nz(outward-arm*float(outward@arm))
    if np.linalg.norm(normal)<1e-5:
        normal=hd.frame_for(arm,P["_RW"][:,2])[0]
    right=hd.nz(np.cross(arm,normal))
    rotation=np.column_stack((right,arm,normal))
    center=(P["_lwrist"]+P["_lel"])*.5+normal*.114
    return star_shield(center,rotation)


def knight_sword(P, axis=None):
    """Series sword at the solved right grip, independent from its drink hand pose."""
    R=P["_RW"]
    axis=R@V((.20,-.87,.31)) if axis is None else V(axis,float)
    return hd.sword(P["_rgrip"],axis,R[:,2])


def potion(grip, rotation=I, fill=1., *, color=(93,237,103)):
    """Grip at shoulder of bottle, local +Y to cork. Height .31 m."""
    R=V(rotation,float)
    grip=V(grip,float)
    return hd.potion(grip-R@V((0,.195,0)),R,liquid=color,
                     glass=hd.mix(color,(203,223,226),.53),fill=_unit(fill),glow=.72,
                     cork=(182,126,69),scale=1.96)


def coin(center, rotation=I, *, radius=.062):
    p=V(center,float)
    R=V(rotation,float)
    y=R[:,1]
    q=hd.limb(p-.011*y,p+.011*y,radius,radius,GOLD,n=10,m=1,ref=R[:,2])
    q+=hd.limb(p+.0115*y,p+.013*y,radius*.76,radius*.76,(199,143,52),n=10,m=1,ref=R[:,2])
    q+=hd.bx(p+.014*y,R,(radius*.29,.003,radius*.081),(248,202,112))
    return q


def coin_stack(center, n=5, rotation=I):
    p,R=V(center,float),V(rotation,float)
    out=[]
    for i in range(max(0,int(n))):
        out+=coin(p+R@V((.009*math.sin(i*1.52),.022*i,.009*math.cos(i*1.4))),R@hd.Ry(.47*i))
    return out


def coins(n, center=(0.,0.,0.), yaw=0., *, scatter=.19, seed=51):
    p,R=V(center,float),hd.Ry(yaw)
    rng=np.random.default_rng(seed)
    out=[]
    for _ in range(max(0,int(n))):
        x,z=rng.uniform(-scatter,scatter,2)
        out+=coin(p+R@V((x,rng.uniform(.015,.045),z)),
                  R@hd.Ry(rng.uniform(0,math.tau))@hd.Rx(rng.uniform(-.27,.27)))
    return out


def skull(center, rotation=I, *, scale=1., color=(235,206,156)):
    c,R=V(center,float),V(rotation,float)
    k=scale
    def p(x,y,z):
        return c+R@V((x*k,y*k,z*k))
    q=hd.ellip(p(0,.056,0),R,(.136*k,.127*k,.063*k),10,6,color)
    q+=hd.bx(p(0,-.064,.009),R,(.084*k,.055*k,.041*k),color)
    for side in (-1,1):
        q+=hd.ellip(p(side*.054,.083,.050),R,(.033*k,.035*k,.017*k),8,4,DARK)
    q+=hd.poly_decal(p(0,.014,.065),R[:,2],R[:,1],
                     ((0,.020*k),(-.019*k,-.015*k),(.018*k,-.015*k)),DARK)
    for x in (-.042,0,.042):
        q+=hd.bx(p(x,-.077,.052),R,(.004*k,.038*k,.002*k),DARK)
    return q


def star_purse(center, rotation=I):
    c,R=V(center,float),V(rotation,float)
    blue=(46,100,178)
    q=hd.ellip(c,R,(.177,.124,.101),12,6,blue,
               colfn=lambda i,j,_:hd.shade(blue,.84+.09*(j%4)))
    q+=hd.limb(c+R@V((0,.079,-.01)),c+R@V((0,.148,-.024)),
               .069,.051,(51,87,164),n=9,m=2)
    q+=hd.limb(c+R@V((0,.096,-.014)),c+R@V((0,.112,-.017)),
               .071,.067,GOLD,n=9,m=1)
    star=[]
    for i in range(10):
        a=math.pi/2+math.pi*i/5
        r=.090 if i%2==0 else .042
        star.append((r*math.cos(a),r*math.sin(a)))
    for i in range(10):
        q+=hd.poly_decal(c+R@V((0,-.003,.105)),R[:,2],R[:,1],
                         ((0,0),star[i],star[(i+1)%10]),(246,198,75))
    return q


CHEST_RIM=.51
CHEST_DEPTH=.36
PURSE_OFFSET=(.15,.808,.13)


def skull_chest(center, yaw=0., fill=0., lid=0.):
    """Base on floor, lid 0 shut to 1 open. Fill 1 stacks and spills and reveals the star purse."""
    p,R=V(center,float),hd.Ry(yaw)
    amount,opened=_unit(fill),_unit(lid)
    q=[]
    def box(x,y,z,h,col):
        return hd.bx(p+R@V((x,y,z)),R,h,col)
    q+=box(0,.057,0,(.60,.052,CHEST_DEPTH),DARK)
    for side in (-1,1):
        q+=box(side*.543,.286,0,(.054,.227,.36),IRON)
        q+=box(0,.286,side*.315,(.54,.226,.046),(48,42,51))
        for x in (-.48,.48):
            q+=box(x,.280,side*.362,(.040,.230,.014),GOLD)
            for y in (.123,.425):
                q+=box(x,y,side*.380,(.022,.019,.015),(236,183,88))
    for y in (.103,.477):
        q+=box(0,y,.365,(.591,.029,.021),GOLD)
    pivot=p+R@V((0,CHEST_RIM,-.337))
    L=R@hd.Rx(-opened*1.78)
    q+=hd.bx(pivot+L@V((0,.075,.34)),L,(.608,.075,.353),DARK)
    for x in (-.49,.49):
        q+=hd.bx(pivot+L@V((x,.151,.34)),L,(.039,.013,.351),GOLD)
    for z in (.020,.670):
        q+=hd.bx(pivot+L@V((0,.143,z)),L,(.597,.015,.024),GOLD)
    q+=skull(pivot+L@V((0,.090,.704)),L,scale=1.16)
    q+=skull(pivot+L@V((0,.166,.357)),L@hd.Rx(-math.pi/2),scale=1.05)
    if amount>0 and opened>.02:
        rng=np.random.default_rng(22)
        for i in range(34):
            x,z=rng.uniform(-.46,.46),rng.uniform(-.249,.25)
            heap=max(0.,1-.78*abs(x)-1.35*abs(z))
            height=.085+amount*(.31+.26*heap)
            q+=coin(p+R@V((x,height,z)),R@hd.Ry(rng.uniform(0,6.28))@hd.Rx(rng.uniform(-.62,.62)),
                    radius=rng.uniform(.067,.118))
        q+=hd.ellip(p+R@V((0,.095+amount*.27,0)),R,(.48,.055+amount*.14,.271),11,5,(180,114,37))
    if amount>=1 and opened>.45:
        q+=coins(26,p+R@V((0,.002,.57)),yaw,scatter=.44,seed=89)
        q+=coins(8,p+R@V((.67,.006,.21)),yaw,scatter=.29,seed=24)
        q+=star_purse(p+R@V(PURSE_OFFSET),R@hd.Ry(.29)@hd.Rx(-.57))
    return q


def shop_bell(center, press=0.):
    p=V(center,float)
    q=hd.lathe(p,I,[(.105,0),(.105,.021),(.082,.035),(.082,.055),(.076,.084),
                    (.061,.115),(.031,.142),(.014,.145)],12,GOLD,
               colfn=lambda i,j:hd.shade(GOLD,(1.,1.18,.84,.91)[j%4]))
    q+=hd.limb(p+V((0,.137,0)),p+V((0,.187-.026*_unit(press),0)),
               .025,.028,(245,196,92),n=9,m=1)
    return q


def jar(center, broken=0., *, rotation=I):
    """Ceramic jar, local origin at base. broken is 0 intact, then 0..1 shard travel."""
    c,R=V(center,float),V(rotation,float)
    t=_unit(broken)
    profiles=((0,.075),(.032,.095),(.116,.122),(.214,.116),
              (.280,.074),(.309,.079),(.332,.084),(.337,.064))
    colors=((168,105,131),(194,127,143),(141,86,114),(220,152,146))
    if t==0:
        out=hd.lathe(c,R,[(r,y) for y,r in profiles],12,colors[0],cap1=False,
                     colfn=lambda i,j: colors[j%4] if i not in (3,4) else (224,164,139))
        out+=hd.lathe(c,R,((.063,.265),(.064,.329),(.064,.337)),12,(92,56,83),cap0=False,cap1=False)
        return out
    out=[]
    for i in range(11):
        a=i*math.tau/11
        d=V((math.cos(a),0,math.sin(a)))
        part=c+d*(.07+(.54+.12*(i%3))*t)
        part[1]+=.042+math.sin(math.pi*t)*(.15+.032*(i%6))
        L=hd.Ry(a+t*3)@hd.Rz(.44+i*.71+t*3)
        vertices=[part+L@V(v) for v in ((-.04,-.019,0),(.044,-.004,.028),
                   (.035,.052,0),(-.025,.119,-.012))]
        f=hd.face(vertices,colors[i%4],closed=False)
        if f:
            out.append(f)
    return out
