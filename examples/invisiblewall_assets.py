"""Marcel cast and props. Metres, Y up, local +Z forward, horizontal FOV.

The wall is X=0 by default. The game is on -X. A +Z camera sees +X at left.
Face lists use NightKit zrender. Actor builders write solved anchors to poses.
"""
from functools import lru_cache
import math

import numpy as np

from examples import bossshop_assets, quest_egg_assets as quest
from nightkit import face, facerig, font, fx, hands, hd
from nightkit.engine import transform

V = np.array
I = np.eye(3)
UP = V((0.,1.,0.))
TAU = math.tau
WALL_X = 0.
MARCEL_YAW = -math.pi/2
SHIRT = (226,221,218)
INK = (40,39,53)
PAINT = (234,226,220)
GLOVE = (249,244,232)
HAND_PROXY = (228,192,171)
HAND_PROXY_COLORS = {HAND_PROXY, hd.shade(HAND_PROXY,.90), hd.shade(HAND_PROXY,.97),
                     hd.mix(HAND_PROXY,(255,236,226),.35)}
MIME = hd.spec(h=1.75,build=.76,skin=PAINT,hair=PAINT,hair_style="bald",
               eye=(88,66,70),brow=(49,39,52),lip=(147,85,91),
               tunic=SHIRT,tunic2=SHIRT,sleeves="long",pants=(53,50,63),
               boots=(36,34,47),belt=(47,42,55),buckle=(143,117,78),gloves=HAND_PROXY)
MODES = ("push","strain","sweat","shuffle","ceiling","vibrate","box","soot","lean","release","fall","exhausted")
HERO_MODES = ("run","bonk","bounce","shuffle","jump","glitch","throw","sit","turn")
BOX_HALF = (.34,.37,.37)
CASTLE_BASE = (2.68,-.18,1.72)
CASTLE_HALF_WIDTH = 2.04
TODO_BASE = (3.09,-.18,-.94)


def _clamp(x):
    return max(0.,min(1.,float(x)))


def _tri(q, points, color, *, emit=False):
    item = hd.face(points,color,emit=emit)
    if item is not None:
        if emit:
            item["nobias"] = True
        q.append(item)


def marcel_pose(mode="push", base=(.405,0.,0.), yaw=MARCEL_YAW, *, t=0., u=0.,
                sag=0., wall_x=WALL_X, box_center=None, ceiling_y=1.685):
    """Named mime blocking. u traverses the gesture, sag controls the hit reaction."""
    if mode not in MODES:
        raise ValueError(f"Unknown Marcel pose {mode!r}")
    u, sag = _clamp(u), _clamp(sag)
    phase = t*4.1
    breath = math.sin(phase)
    shake = math.sin(TAU*7.3*t) if mode=="vibrate" else .12*breath
    b = V(base,float)
    r = hd.Ry(yaw)
    p = dict(base=b,yaw=yaw,t=t,mode=mode,u=u,head_scale=1.10,
             crouch=.037+.068*sag,lean=.045+.08*sag,
             head=(.15*math.sin(t*1.2),-.04,.08*sag),
             rpole=(.74,-.95,-.37),lpole=(-.74,-.95,-.37),
             rf=(.15,.075,-.10),lf=(-.15,.075,.15),
             rh=(.25,1.13,.22),lh=(-.25,1.12,.22),
             rpalm=(0.,0.,1.),lpalm=(0.,0.,1.),
             _hand_dir=(UP,UP),_hand_normal=(r[:,2],r[:,2]),_spread="spread",
             strain=.30+.53*sag,sweat=0.,soot=0.,blink=0.,shake=shake,
             wall_x=wall_x)
    if mode in ("push","strain","sweat","shuffle","vibrate","lean"):
        side = .038*math.sin(t*7.4) if mode=="shuffle" else 0.
        offset = .018 if mode=="vibrate" else 0.
        for name, sign in (("r",1),("l",-1)):
            hand = b+r@V((sign*(.295+side)+shake*.024,1.45+sign*.041-.055*sag+
                          sign*offset*shake,.38))
            hand[0] = wall_x+.020
            p[name+"h_w"] = hand
        if mode == "shuffle":
            p.update(walk=t*8.5,stride=.18,lift=.064,
                     rf=(.158+.06*math.cos(t*8.5),.075+.058*max(0.,math.sin(t*8.5)),-.10),
                     lf=(-.158+.06*math.cos(t*8.5+math.pi),.075+.058*max(0.,-math.sin(t*8.5)),.13))
        if mode == "lean":
            p.update(side=-.30*u,twist=-.18*u,head=(.14,.05,-.21*u),strain=.11)
    elif mode == "ceiling":
        for name, sign in (("r",1),("l",-1)):
            target = b+r@V((sign*.255,0.,.245))
            target[1] = ceiling_y-.020-.066*sag
            p[name+"h_w"] = target
        p.update(_hand_dir=(r[:,2],r[:,2]),_hand_normal=(UP,UP),
                 head=(.06,.22,-.02),rpole=(1.,.12,-.68),lpole=(-1.,.12,-.68),
                 crouch=.025+.064*sag,sweat=.60,strain=.72)
    elif mode == "box":
        box = V(box_center if box_center is not None else b+r@V((0.,1.24,.42)))
        spread = .15*(1.-fx.sm(u))
        for name, sign in (("r",1),("l",-1)):
            p[name+"h_w"] = box+r[:,0]*sign*(BOX_HALF[2]+spread)
        p.update(_hand_dir=(UP,UP),_hand_normal=(-r[:,0],r[:,0]),_spread="open",strain=.78)
    elif mode == "soot":
        p.update(rh=(.36,1.12,.16),lh=(-.36,1.16,.18),head=(.19,-.03,.15),
                 _hand_dir=(None,None),_spread="relaxed",soot=1.,strain=.46)
    elif mode == "release":
        p.update(rh=(.28,.78,.21),lh=(-.28,.78,.20),head=(.25,-.13,.15),
                 _hand_dir=(None,None),_spread="relaxed",strain=.21,sweat=.48)
    elif mode == "fall":
        roll = 1.43*fx.sm(u)
        p.update(base=b+V((.18*math.sin(roll),.228*math.sin(roll),0.)),
                 roll=roll,lean=.03,head=(-.27,.13,.11),strain=.65+.30*u,
                 rh=(.38,1.32,.18),lh=(-.35,1.17,.27),rf=(.13,.11,-.09),lf=(-.16,.13,.13),
                 _hand_dir=(None,None),_spread="open")
    elif mode == "exhausted":
        p.update(base=b+V((0.,.203,0.)),roll=1.47,lean=.01,crouch=.0,
                 rh=(.32,.84,.15),lh=(-.11,1.31,.29),
                 rf=(.16,.093,.01),lf=(-.16,.087,.025),
                 head=(.17,.03,.19),strain=.18+.08*breath,
                 _hand_dir=(None,None),_spread="relaxed")
    if mode in ("strain","sweat","vibrate"):
        p["strain"] = .75+.20*sag
        p["sweat"] = .75 if mode=="sweat" else .25
    return p


def _band_clip(points, origin, axis, value, keep_above):
    result = []
    for a,b in zip(points,points[1:]+points[:1]):
        da,db = (a-origin)@axis-value,(b-origin)@axis-value
        inside_a,inside_b = ((da>=0.,db>=0.) if keep_above else (da<=0.,db<=0.))
        if inside_a:
            result.append(a)
        if inside_a != inside_b:
            result.append(a+(b-a)*(da/(da-db)))
    return result


def _stripes(q,p):
    """Recolour the actual shirt surface while following the posed sleeves."""
    result = []
    body_origin, body_axis = p["_pel"], p["_RW"][:,1]
    arms = []
    for key in ("r","l"):
        sh,el,wr = (p["_"+key+joint] for joint in ("sh","el","wrist"))
        arms.extend(((sh,hd.nz(el-sh),np.linalg.norm(el-sh),0.),
                     (el,hd.nz(wr-el),np.linalg.norm(wr-el),np.linalg.norm(el-sh))))
    for item in q:
        if item["col"] != SHIRT:
            result.append(item)
            continue
        origin,axis,shift = body_origin,body_axis,0.
        c = item["c"]
        if abs((c-body_origin)@p["_RW"][:,0])>.148:
            segment = min(arms,key=lambda arm: np.linalg.norm(
                c-arm[0]-arm[1]*np.clip((c-arm[0])@arm[1],0.,arm[2])))
            origin,axis,_,shift = segment
        poly = [V(v,float) for v in item["p"]]
        spacing = .052
        distance = [(v-origin)@axis+shift for v in poly]
        first,last = math.floor(min(distance)/spacing),math.floor(max(distance)/spacing)
        for band in range(first,last+1):
            pts = _band_clip(poly,origin,axis,band*spacing-shift,True)
            pts = _band_clip(pts,origin,axis,(band+1)*spacing-shift,False)
            if len(pts)>=3:
                piece = hd.face(pts,SHIRT if band%2==0 else INK)
                if piece is not None:
                    result.append(piece)
    return result


def _costume(q,p,expr,soot):
    head,r,k = p["_head"],p["_RH"],p["_hk"]
    beret = head + r@V((-.030,.106,-.018))*k
    rr = r@hd.Rz(-.18)@hd.Rx(-.12)
    q += hd.lathe(beret,rr,((.093,0.),(.113,.018),(.120,.030),
                            (.107,.052),(.037,.062),(.006,.060)),14,INK,
                  colfn=lambda i,j: (51,48,62) if (j+i)%5==0 else INK)
    q += hd.limb(beret+rr@V((-.008,.056,0.)),beret+rr@V((-.022,.085,-.010)),
                 .012,.009,(49,44,59),n=6,m=1)
    # Makeup is drawn on the deformed face, so the tear follows the cheek.
    mesh = facerig.Mesh(head,r*k)
    for side in (-1,1):
        xy = V(((side*.044,.017),(side*.054,.021),(side*.045,.011),(side*.040,.010)))
        a,b,c,d = facerig.on(xy,.0037,expr)
        mesh.tri(a,b,c,(50,40,52))
        mesh.tri(a,c,d,(50,40,52))
    tear = facerig.on(((.044,.000),(.049,-.014),(.046,-.019),(.041,-.014)),.0045,expr)
    mesh.fan(np.mean(tear,axis=0),tear,(57,44,58))
    if soot>.01:
        for i in range(10):
            x = (.032+.037*fx.hsh(i,86))*(1 if i%2 else -1)
            y = -.022 + .054*(fx.hsh(i,87)-.5)
            n = .006+.008*soot*fx.hsh(i,85)
            xy = [(x+n*math.cos(a*TAU/6),y+n*.75*math.sin(a*TAU/6)) for a in range(6)]
            ring = facerig.on(xy,.0053,expr)
            mesh.fan(np.mean(ring,axis=0),ring,hd.mix(PAINT,(55,52,62),soot*.88))
        for i in range(5):
            a = head+r@V(((i-2)*.037,.128,.028))
            q += hd.limb(a,a+r@V(((i-1.8)*.014,.064+.016*(i%2),.020)),
                         .018,.002,(41,35,46),n=5,m=1)
    q.extend(mesh.Q)
    neck,rf = p["_neck"],p["_RW"]
    q += hd.lathe(neck-rf[:,1]*.026,rf,((.077,-.010),(.079,.011),(.068,.030)),
                  12,(168,41,52),cap0=False,cap1=False)
    knot = neck+rf@V((-.040,-.037,.087))
    q += hd.ellip(knot,rf,(.044,.026,.023),8,4,(178,49,60))
    for a,b,c in (((-.016,0.,0.),(-.105,-.086,.035),(-.039,-.117,.062)),
                  (((.021,0.,0.),(-.017,-.116,.049),(.018,-.086,.032)))):
        _tri(q,[knot+rf@V(x) for x in (a,b,c)],(181,53,63))
    for side in (-1,1):
        ribbon = []
        for center,frame,rx,rz in p["_torso"][:-1]:
            x = side*.085
            depth = rz*math.sqrt(max(0.,1.-(x/rx)**2))+.009
            ribbon.append((center+frame@V((x-.013,0.,depth)),
                           center+frame@V((x+.013,0.,depth))))
        for a,b in zip(ribbon,ribbon[1:]):
            _tri(q,(a[0],a[1],b[1],b[0]),(47,42,59))
        button = sum(ribbon[1])/2
        q += hd.ellip(button+rf[:,2]*.005,rf,(.014,.014,.007),7,4,(157,123,76))


def marcel(p, *, vis=1., strain=None, sweat=None, blink=None, look=None, soot=None):
    """Solve Marcel and return visible faces. Zero leaves all anchors available."""
    effort = _clamp(p.get("strain",.3) if strain is None else strain)
    perspire = _clamp(p.get("sweat",0.) if sweat is None else sweat)
    soot = _clamp(p.get("soot",0.) if soot is None else soot)
    t = p.get("t",0.)
    blink = max(_clamp(p.get("blink",0.) if blink is None else blink),
                .93*max(0.,1.-abs(t%3.7-1.32)/.086))
    eye = (1.10-.34*effort)*(1.-blink)
    expr = face.expr(eyesR=eye,eyesL=eye,eye_size=1.30,furrow=.71*effort,
                     browR=.29-.61*effort,browL=.47-.65*effort,innerR=.65*effort,
                     innerL=.70*effort,smR=-.35*effort,smL=-.57*effort,press=.37*effort,teeth=.46*effort,
                     open=.06+.21*effort+.06*math.sin(t*5.6),look=tuple(look if look is not None else (.38*math.sin(t*1.38),.05)))
    rig = dict(p,face=expr,rfingers="open",lfingers="open")
    q = [f for f in hd.human(MIME,rig) if f["col"] not in HAND_PROXY_COLORS]
    p.update({key:value for key,value in rig.items() if key.startswith("_")})
    q = _stripes(q,p)
    _costume(q,p,expr,soot)
    directions = p.get("_hand_dir",(None,None))
    normals = p.get("_hand_normal",(p["_RW"][:,2],p["_RW"][:,2]))
    for i,key in enumerate(("r","l")):
        direction = p["_"+key+"dir"] if directions[i] is None else directions[i]
        wrist = p["_"+key+"wrist"]
        solved = {}
        glove = hands.hand(wrist,direction,normals[i],p.get("_spread","relaxed"),
                           GLOVE,MIME["h"]/1.78,side=1-2*i,out=solved)
        q += glove
        p["_"+key+"tips"] = solved["tips"]
        p["_"+key+"grip"] = solved["grip"]
        p["_"+key+"contact"] = wrist + .064*solved["d"] + .016*solved["pn"]
        p["_"+key+"normal"] = solved["pn"]
        if p.get("mode")=="vibrate":
            for lag in (-1,1):
                jitter = V((0.,lag*.013,lag*.025))*p.get("shake",0.)
                if np.linalg.norm(jitter)>.009:
                    c = p["_"+key+"contact"]+jitter
                    q += hd.decal(c,solved["pn"],solved["d"],.097,.142,(183,180,205),lift=-.014)
    if perspire>.03:
        head,r = p["_head"],p["_RH"]
        for i in range(2):
            age = (t*(1.8+i*.43)+i*.47)%1.
            c = head+r@V(((.077+i*.023)*(1-2*i),.032-age*.25,.081+.023*age))
            q += hd.ellip(c,r,(.008,.020,.006),7,4,hd.mix((126,184,226),(198,229,244),1-age))
    amount = _clamp(vis)
    if amount == 0.:
        return []
    if amount == 1.:
        return q
    # Stable spatial groups give an intentional stepped reveal in an opaque renderer.
    base = V(p["base"])
    return [f for f in q if fx.hsh(int(math.floor((f["c"][1]-base[1])*20))*31+
                                     int(math.floor((f["c"][2]-base[2])*17)),41)<amount]


def anchors(p):
    """Wall stamp, palms and face in world space after the mime solve."""
    return dict(head=p["_head"],wall_bar=p["_head"]+UP*.213,
                right_palm=p["_rcontact"],left_palm=p["_lcontact"],
                right_normal=p["_rnormal"],left_normal=p["_lnormal"])


_HAND = ((-.33,-.45),(-.46,-.20),(-.64,.04),(-.60,.20),(-.50,.23),(-.32,.04),
         (-.28,.15),(-.29,.61),(-.24,.73),(-.15,.71),(-.12,.58),(-.12,.23),
         (-.055,.27),(-.050,.81),(.02,.91),(.105,.86),(.115,.29),(.175,.28),
         (.213,.75),(.285,.81),(.355,.73),(.323,.23),(.383,.20),(.44,.59),
         (.51,.62),(.58,.55),(.525,.061),(.434,-.20),(.278,-.47))


def glove_prints(center, t, t0, *, duration=.4, separation=.57, size=.255):
    """Two flat white handprints and a restrained ripple. All geometry lies at the wall."""
    if not t0<=t<t0+duration:
        return []
    c = V(center)
    u = (t-t0)/duration
    light = hd.mix((253,254,246),(117,157,196),fx.sm(u))
    q = []
    for side in (-1,1):
        def at(x,y):
            return c+V((-.004,y*size,side*(separation*.5+size*x)))
        # A concave palm outline triangulated by a fan centered inside the palm.
        points = [at(x,y) for x,y in _HAND]
        for a,b in zip(points,points[1:]+points[:1]):
            _tri(q,(at(.04,-.095),a,b),light,emit=True)
    radius = .34+.55*fx.ease_out(u)
    width = .017*(1.-u)+.003
    ring = hd.mix((201,232,243),(108,149,186),min(1.,.24+.83*u))
    for i in range(32):
        a,b = i*TAU/32,(i+1)*TAU/32
        def pt(r,v):
            return c+V((-.013,r*math.sin(v)*.70,r*math.cos(v)))
        _tri(q,(pt(radius,a),pt(radius,b),pt(radius-width,b),pt(radius-width,a)),ring,emit=True)
    return q


def knight_pose(mode="run", base=(-1.,0.,0.), yaw=math.pi/2, *, t=0., u=0.):
    """Series knight blocking. Animate root travel independently of the gait."""
    if mode not in HERO_MODES:
        raise ValueError(f"Unknown knight pose {mode!r}")
    u = _clamp(u)
    p = dict(base=V(base,float),yaw=yaw,t=t,u=u,mode=mode,lean=.16,cape_sway=.31*math.sin(t*5.),
             rpole=(.87,-.36,-.57),lpole=(-.87,-.45,-.61),
             rfingers="grip",lfingers="grip",rh=(.31,1.05,.24),lh=(-.34,1.16,.22),
             rf=(.17,.08,-.19),lf=(-.17,.08,.19),helmet=0.)
    if mode=="run":
        p.update(walk=t*13.,stride=.46,lift=.18,lean=.22,rh=(.31,1.16,-.03+.22*math.sin(t*13.)))
    elif mode in ("bonk","bounce"):
        p.update(lean=-.24-.10*u,head=(.83,.15,.17),rh=(.40,1.45,.22),
                 lh=(-.35,1.40,.27),rf=(.19,.12,-.28),lf=(-.20,.17,.19),
                 helmet=.95,rfingers="spread",yelp=.74)
    elif mode=="shuffle":
        p.update(lean=.08,side=.08*math.sin(t*9),head=(.34,-.04,.08),
                 lf=(-.16-.15*abs(math.sin(t*7)),.075+.055*max(0.,math.sin(t*7)),.13))
    elif mode in ("jump","glitch"):
        lift = .37*math.sin(math.pi*u)**1.2
        p["base"] += UP*lift
        p.update(crouch=.16*(1.-math.sin(math.pi*u)),rh=(.32,1.39,.19),
                 lh=(-.34,1.25,.22),rf=(.18,.146,-.15),
                 lf=(-.18,.20,.17),lean=.12 if mode=="jump" else -.16+.32*u)
        if mode=="glitch":
            p["yaw"]+=TAU*fx.sm(u)
    elif mode=="throw":
        a = math.sin(math.pi*.70*u)
        p.update(twist=.36-.71*u,rh=(.33,1.43+.34*a,-.16+.60*u),
                 rpole=(.96,-.44,-.65),lean=.09+.12*u,
                 rfingers="grip" if u<.72 else "open")
    elif mode in ("sit","turn"):
        p.update(crouch=.67,lean=.11,rf=(.25,.084,.54),lf=(-.24,.084,.52),
                 rh=(.28,.72,.25),lh=(-.36,.77,.23),
                 head=(.57*u,.16*u,.09),yelp=.86*u if mode=="turn" else 0.)
    return p


def knight(p, *, shield=True, sword=False):
    p.setdefault("rfingers","grip")
    p.setdefault("lfingers","grip")
    mouth = p.get("yelp",0.)
    p["face"] = face.expr(eyesR=1.+.25*mouth,eyesL=1.+.25*mouth,
                          open=.75*mouth,round=.61*mouth,jaw=.54*mouth)
    tilt = _clamp(p.get("helmet",0.))
    q = quest.knight(p,helmet_on=tilt==0.)
    if tilt:
        turn = p["_RH"]@hd.Rz(-.35*tilt)@hd.Ry(.24*tilt)
        pos = p["_head"]+p["_RH"]@V((.016,.016,0.))*tilt
        q += quest.knight_assets().knight_helmet({"_head":pos,"_RH":turn})
    if shield:
        q += bossshop_assets.knight_shield(p, facing=hd.Ry(p.get("yaw",0.))@V((.93,.08,.32)))
    if sword:
        q += bossshop_assets.knight_sword(p)
    return q


def impact_stars(head, t, strength=1.):
    q = []
    for i in range(4):
        a = t*8.+i*TAU/4
        pos = V(head)+V((.229*math.cos(a),.20+.058*math.sin(2*a),.23*math.sin(a)))
        for ray in range(5):
            aa = ray*TAU/5
            def point(f,r):
                return pos + V((.009*r*math.sin(f+a),r*math.sin(f),r*math.cos(f)))
            s = .057*strength
            _tri(q,(pos,point(aa-.52,.39*s),point(aa,s),point(aa+.52,.39*s)),
                 (254,221,91),emit=True)
    return q


def bomb(center, t, *, lit=True):
    """Stylised black game prop, .26 m diameter, with a visible spark."""
    c = V(center)
    q = hd.ellip(c,I,(.132,.139,.132),13,8,(47,47,59),
                 colfn=lambda i,j,_: (78,77,92) if i<3 and j in (0,1,2,11,12) else (46,47,58))
    q += hd.lathe(c+UP*.100,I,((.052,0.),(.050,.053),(.042,.062)),9,(119,89,64))
    end = c+V((.068,.225,.009))
    q += hd.limb(c+UP*.151,end,.012,.009,(190,150,101),n=6,m=2)
    if lit:
        q += fx.cube(end,.029+.009*math.sin(t*40.),(254,217,109),True)
        for i in range(5):
            angle = i*TAU/5+t*24
            p = end+V((.054*math.cos(angle),.043+.037*math.sin(2*angle),.053*math.sin(angle)))
            q += fx.cube(p,.008,(250,157+i*14,66),True)
    return q


def bomb_grip(p):
    return p["_rgrip"] + p["_rpalm"]*.105 + UP*.074


def boxed_smoke(center, t, t0, *, half=BOX_HALF, duration=1.31):
    """A stylised cloud filling a fixed cube silhouette."""
    if not t0<=t<t0+duration:
        return []
    u = (t-t0)/duration
    c, h = V(center),V(half)
    q = []
    swell = fx.ease_out(min(1.,u/.37))
    for i in range(27):
        anchor = V((i%3-1,i//3%3-1,i//9-1),float)
        jitter = V([fx.hsh(i,j+61)-.5 for j in range(3)])
        size = h*(.28+.04*fx.hsh(i,67))*max(.40,swell)
        pos = c + (anchor*.63+.19*jitter)*h*swell + UP*.026*math.sin(u*math.pi)
        size = np.minimum(size,h-np.abs(pos-c))
        color = hd.mix((139,123,146),(102,98,129),min(1.,u+.28*fx.hsh(i,70)))
        if u<.24:
            color = hd.mix(color,(255,177,93),.39*(1-u/.24))
        q += hd.bx(pos,I,size,color)
    # Fill the limit plane with patches at peak, then leave only the clumps.
    if .20 < u < .72:
        fill = .94*fx.sm(fx.seg(u,.20,.39))*(1.-.32*fx.seg(u,.56,.72))
        for off,tint in ((-.22,(125,109,137)),(.19,(144,127,148))):
            pos = c+V((off*h[0],0.,0.))
            size=np.minimum(h-np.abs(pos-c),h*V((.70,1.,1.))*fill)
            q += hd.bx(pos,I,size,tint)
    for i in range(12):
        if i/12 < u:
            continue
        p = c+(V([fx.hsh(i,j+74)*2.-1. for j in range(3)])*.83)*h*swell
        q += fx.cube(p,.008+.006*(1-u),(255,182,111),True)
    return q


def _panel(q,x,points,col):
    _tri(q,[(x,y,z) for z,y in points],col)


def _rect(q,x,z0,z1,y0,y1,c):
    _panel(q,x,((z0,y0),(z1,y0),(z1,y1),(z0,y1)),c)


def _word(q,text,origin,cell,*,side=1,color=(67,46,50)):
    x,y,z = origin
    for i,ch in enumerate(text):
        for j,row in enumerate(font.FONT[ch]):
            for k,pixel in enumerate(row):
                if pixel=="1":
                    a = z+side*(i*6+k)*cell
                    b = a+side*cell*1.01
                    _rect(q,x,a,b,y-cell*(j+1),y-cell*j,color)


def _castle_outline(q,x,y=0.):
    # Scenic cutout bottom and central wall. High contrast gives a distant,
    # sunny landmark even when the panel occupies few phone pixels.
    _panel(q,x,((-2.04,.01),(2.04,.01),(2.04,.42),(.0,.83),(-1.24,.70),(-2.04,.39)),(124,161,94))
    _panel(q,x-.002,((-2.04,.03),(-2.04,.24),(-1.29,.44),(-.36,.41),(.65,.53),(2.04,.28),(2.04,.03)),(145,175,103))
    _panel(q,x-.003,((-1.58,.22),(-.67,.42),(-.31,.74),(.16,1.07),(.41,1.07),(.12,.79),(.12,.42),(.58,.20)),(186,179,127))
    _rect(q,x-.006,-.91,.91,.76,1.56,(216,195,155))
    _rect(q,x-.008,-.50,.55,1.32,2.39,(221,205,167))
    _rect(q,x-.010,-.48,-.28,1.35,2.36,(177,157,139))
    _panel(q,x-.010,((-.63,2.33),(.66,2.33),(.46,2.48),(.01,2.82),(-.37,2.53)),(84,105,153))
    _panel(q,x-.011,((-.63,2.33),(.0,2.33),(.01,2.82),(-.37,2.53)),(99,131,183))
    for i,(z,h,w) in enumerate(((-1.16,1.80,.29),(.98,1.89,.30),(.55,2.46,.16),(-.54,2.31,.16))):
        xx=x-.012-i*.001
        _rect(q,xx,z-w,z+w,.65,h,(224,205,168))
        _rect(q,xx-.001,z-w,z-w*.55,.65,h,(183,167,149))
        _rect(q,xx-.002,z-w*1.12,z+w*1.12,h-.045,h+.044,(238,215,172))
        _panel(q,xx-.003,((z-w*1.25,h),(z+w*1.25,h),(z,h+.66 if w>.2 else h+.51)),(87,116,172))
        _panel(q,xx-.004,((z-w*1.25,h),(z,h),(z,h+.66 if w>.2 else h+.51)),(109,141,188))
        cap=h+(.66 if w>.2 else .51)
        _rect(q,xx-.005,z-.011,z+.013,cap,cap+.23,(191,157,93))
        _panel(q,xx-.006,((z,cap+.23),(z+.29,cap+.16),(z,cap+.08)),(201,82,75))
        for j in range(2):
            wy=h-.36-j*.38
            _panel(q,xx-.007,((z-.054,wy-.16),(z+.054,wy-.16),(z+.054,wy),
                              (z,wy+.052),(z-.054,wy)),(82,80,105))
    for z in np.linspace(-.81,.81,9):
        _rect(q,x-.024,z-.052,z+.052,1.47,1.66,(231,211,174))
    _panel(q,x-.024,((-.21,.69),(.22,.69),(.22,1.04),(.14,1.21),(0.,1.28),(-.15,1.20),(-.21,1.05)),
           (110,83,84))
    for i in range(14):
        z=-1.95+i*.297
        h=.16+.21*fx.hsh(i,87)
        y=.20+.28*(1-abs(z)/2.)
        _panel(q,x-.029,((z-.078,y),(z+.09,y),(z+.02,y+h)),(62,121,87))


@lru_cache(maxsize=1)
def _castle_local():
    q = []
    _castle_outline(q,-.031)
    # The back is unpainted board. Short rear struts stay on +X.
    for z0,z1,y0,y1 in ((-2.04,2.04,.015,.40),(-1.55,1.36,.36,1.5),
                        (-.76,.72,1.49,2.31),(-.45,.50,2.30,2.57),
                        (-1.46,-.86,1.46,1.83),(.69,1.29,1.45,1.91),
                        (-1.43,-.98,1.82,2.09),(.79,1.16,1.90,2.17),
                        (-.15,.18,2.54,2.72),(-.66,-.34,2.31,2.63),(.40,.71,2.31,2.78)):
        _rect(q,.019,z0,z1,y0,y1,(138,105,80))
    for z in (-1.29,1.22):
        q += hd.limb((.02,1.37,z),(.68,.032,z),.049,.057,(111,76,57),n=4,m=1)
        q += hd.bx((.05,.77,z),I,(.042,.757,.043),(130,95,68))
        q += hd.bx((.38,.025,z),I,(.40,.029,.081),(111,77,56))
    q += hd.bx((.043,.36,0.),I,(.031,.047,1.94),(126,89,64))
    q += hd.bx((.050,1.38,.02),I,(.033,.031,1.12),(114,82,63))
    for z in (-.55,.57):
        _rect(q,.056,z-.075,z+.075,1.16,1.42,(225,197,134))
        _rect(q,.057,z-.054,z+.038,1.36,1.39,(197,169,115))
    q += hd.bx((-.10,.104,-1.96),hd.Rz(.19),(.43,.034,.050),(136,94,66))
    _rect(q,.054,-.53,.53,1.54,1.87,(181,135,98))
    _word(q,"PROP",(.060,1.81,-.40),.034,side=1,color=(116,56,57))
    return q


def cardboard_castle(base=CASTLE_BASE, *, tip=0.):
    """Painted scenic flat on -X, stage braces on +X. Tips toward the meadow."""
    r = hd.Rz(math.pi*.50*fx.sm(_clamp(tip)))
    pivot = V(base)+UP*.12
    mesh = [dict(f) for f in _castle_local()]
    return transform(mesh,lambda p:tuple(pivot+r@(V(p)-UP*.12)))


def castle_anchors(base=CASTLE_BASE, tip=0.):
    r = hd.Rz(math.pi*.50*fx.sm(_clamp(tip)))
    pivot = V(base)+UP*.12
    return {name:pivot+r@(V(p)-UP*.12) for name,p in
            (("trip",(-.42,.127,-1.96)),("prop",(.077,1.87,0.)),("crest",(-.027,2.58,.04)))}


TODO_SIGN_OFFSET = V((.46,.45,.42))


def todo_anchors(base=TODO_BASE):
    """Stable world points for the in-world TODO sign and its overlay arrow."""
    root=V(base)
    return {"sign": root+TODO_SIGN_OFFSET, "crown": root+V((0.,2.40,0.))}


def todo_tree(base=TODO_BASE):
    c = V(base)
    q = []
    trunk = [(0.,0.,0.),(.031,.68,.032),(-.052,1.38,.061),(-.031,1.88,.039)]
    for i,(a,b) in enumerate(zip(trunk,trunk[1:])):
        q += hd.limb(c+V(a),c+V(b),.151-i*.036,.116-i*.034,(120,93,85),n=7,m=2)
    for i,(x,y,z,size) in enumerate(((.04,1.96,.04,.37),(-.23,1.65,.20,.25),
                                     (.20,1.75,-.28,.29),(-.20,2.23,-.18,.23),(.18,2.35,.14,.20))):
        q += hd.bx(c+V((x,y,z)),hd.Ry(i*.28),(size,.73*size,size),
                   ((143,137,159),(157,150,173),(119,118,147))[i%3])
    sign = c+TODO_SIGN_OFFSET
    q += hd.bx(sign-UP*.22,I,(.031,.26,.034),(99,86,93))
    q += hd.bx(sign,I,(.024,.144,.48),(198,190,177))
    _word(q,"TODO: TREE",(sign[0]+.025,sign[1]+.085,sign[2]-.42),.0145,side=1)
    return q


if __name__=="__main__":
    from examples.invisiblewall_environment import main
    main()

