"""Continuous Ten Potions set: Y up, metres, positive Z on the shop side.

Counter fronts +Z. The two portals in the same wall lead to the throne room
and the tunnel. Geometry and lighting can be called independently.
"""
from functools import lru_cache
import math

import numpy as np

from nightkit import font, hd
from .bossshop_assets import jar, potion, shop_bell, skull, skull_chest

V=np.array
I=np.eye(3)
FLOOR_Y=0.
CEILING_Y=4.48
COUNTER=(1.18,0.,3.50)
COUNTER_TOP=1.115
BEHIND_COUNTER=(1.54,0.,2.57)
CRYSTAL=(-1.97,0.,3.04)
DOOR=(-.77,0.,.40)
DOOR_HALF=1.44
DOOR_HEIGHT=3.30
THRONE=(-.78,0.,-6.28)
THRONE_SEAT=(-.78,.69,-6.12)
THRONE_ACTOR=(-.78,.14,-6.03)
SIDE_DOOR=(1.42,0.,-3.78)
TUNNEL_MOUTH=(2.70,0.,.38)
TUNNEL_PATH=((-0.02,0.,-3.90),(.93,0.,-3.82),
             SIDE_DOOR,(2.38,0.,-3.76),(2.70,0.,-3.18),
             (2.70,0.,-1.02),TUNNEL_MOUTH,(2.56,0.,1.63),
             (2.06,0.,2.28),BEHIND_COUNTER)
KNIGHT_ARRIVE=(1.34,0.,5.35)
SHOP_BELL=(1.860,COUNTER_TOP,3.377)
CHEST=(.48,0.,2.32)
CHEST_YAW=-.19
SHELF_JAR=(3.615,1.492,3.08)
JAR_TAIL_CONTACT=tuple(V(SHELF_JAR)+V((-.113,.226,0.)))
MONTAGE_CAMERA=((.55,2.59,8.96),(.47,1.42,1.58),49.)
SKY=(41,48,71)
AMBIENT=.45
STONE=((73,79,100),(85,92,114),(81,87,105),(94,93,114),(67,75,97))
MORTAR=(46,51,71)
TRIM=((103,101,120),(94,98,121),(123,115,130))
WOOD=((114,65,38),(145,88,48),(129,73,41),(159,100,56),(107,61,37))
BRASS=(185,123,60)
MAROON=(116,48,61)
LANTERNS=((.22,1.43,3.51),(2.16,1.43,3.40))
TORCHES=((-2.97,2.02,1.96),(-3.04,2.06,5.53),(-1.97,2.20,.75),
         (3.87,2.22,-1.06),(2.85,2.10,-3.49),(-2.93,2.30,-3.90))
BRAZIERS=((-2.04,0.,-5.31),(.47,0.,-5.45))


def _clamp(v):
    return max(0.,min(1.,float(v)))


def _quad(verts, color, *, emit=False):
    f=hd.face(verts,color,closed=False,emit=emit)
    return [f] if f else []


def _masonry(a,b,n,seed,height=CEILING_Y):
    a,b,n=V(a,float),V(b,float),V(n,float)
    d=hd.nz(b-a)
    length=np.linalg.norm(b-a)
    R=np.column_stack((d,(0,1,0),np.cross(d,(0,1,0))))
    out=hd.bx((a+b)/2+V((0,height/2,0))-.18*n,R,(length/2,height/2,.15),MORTAR)
    rng=np.random.default_rng(seed)
    row_count=math.ceil(height/.33)
    for row in range(row_count):
        lo,hi=height*row/row_count,height*(row+1)/row_count
        at=0.
        while at<length-.015:
            width=min(length-at,rng.uniform(.32,.90))
            c=a+d*(at+width/2)+V((0,(lo+hi)/2,0))-.11*n
            out+=hd.bx(c,R,(max(.004,width/2-.012),(hi-lo)/2-.011,
                            rng.uniform(.124,.151)),STONE[rng.integers(0,len(STONE))])
            at+=width
    return out


def _paving():
    q=[]
    for z in range(-10,11):
        for x in range(-5,6):
            for i in range(2):
                for j in range(2):
                    a,b=x+.50*i,z+.50*j
                    tint=STONE[(x*23+z*15+i*29+j*13+x*z)%len(STONE)]
                    q+=_quad(((a+.010,-.004,b+.012),(a+.49,-.004,b+.009),
                              (a+.487,-.004,b+.489),(a+.010,-.004,b+.489)),hd.shade(tint,.83))
    q+=_quad(((-5,-.018,-10),(6,-.018,-10),(6,-.018,11),(-5,-.018,11)),MORTAR)
    return q


def _portal(pos, half, spring, rise, yaw=0.):
    p,R=V(pos,float),hd.Ry(yaw)
    q=[]
    for side in (-1,1):
        for j in range(7):
            y=(j+.5)*spring/7
            q+=hd.bx(p+R@V((side*(half+.15),y,0)),R,
                      (.15,spring/14-.008,.258),TRIM[j%3])
        q+=hd.bx(p+R@V((side*(half+.145),.085,0)),R,(.19,.085,.288),TRIM[1])
    for i in range(13):
        a,b=math.pi*(i+.035)/13,math.pi*(i+.965)/13
        ring=[p+R@V((rx*math.cos(t),spring+ry*math.sin(t),z))
              for z in (-.245,.245) for rx,ry,t in
              ((half,rise,a),(half+.29,rise+.26,a),(half+.29,rise+.26,b),(half,rise,b))]
        q+=hd.rings_mesh((ring[:4],ring[4:]),TRIM[i%3])
    return q


def _header(position, half, top, yaw=0.):
    p,R=V(position,float),hd.Ry(yaw)
    q=hd.bx(p+R@V((0,(top+CEILING_Y)/2,0)),R,
            (half,(CEILING_Y-top)/2,.227),MORTAR)
    for i in range(5):
        x=(i-2)*half*.39
        q+=hd.bx(p+R@V((x,top+.21,.229)),R,(half*.19,.199,.045),STONE[i])
    return q


def door_leaves(open_amount=0.):
    """Two hinged oak leaves. Returns faces and world-space player grip/lip anchors."""
    p=V(DOOR)
    u=_clamp(open_amount)
    q=[]
    grips={}
    for side in (-1,1):
        pivot=p+V((side*DOOR_HALF,0.,0.))
        R=hd.Ry(-side*u*1.47)
        # Local +Z is corridor side; both leaves swing into the throne room.
        def at(x,y,z):
            return pivot+R@V((-side*x,y,z))
        for i in range(8):
            depth=(i+.5)*DOOR_HALF/8
            world_x=side*(DOOR_HALF-depth)
            top=2.10+1.10*math.sqrt(max(0.,1-(world_x/DOOR_HALF)**2))-.039
            q+=hd.bx(at(depth,top/2,.016),R,(DOOR_HALF/16-.004,top/2,.081),WOOD[(i+side)%5])
            q+=hd.bx(at(depth,top-.022,.102),R,(DOOR_HALF/16-.003,.045,.017),IRON_DOOR)
        for y in (.27,1.17,1.96):
            q+=hd.bx(at(.715,y,.104),R,(.719,.053,.028),IRON_DOOR)
            for i in range(5):
                q+=hd.ellip(at(.133+i*.287,y,.135),R,(.032,.032,.014),6,3,BRASS)
        q+=hd.bx(at(.034,1.09,.0),R,(.055,1.08,.104),IRON_DOOR)
        handle=at(1.21,1.38,.155)
        grips["right" if side==1 else "left"]=handle
        q+=hd.ellip(handle,R,(.078,.076,.040),8,5,BRASS)
        # Split heraldic badge sits on the leaves; the lintel skull stays visible when open.
        if side==-1:
            q+=skull(at(1.05,2.06,.119),R,scale=1.65)
    return q,grips


IRON_DOOR=(64,66,82)


def _counter():
    p=V(COUNTER)
    q=[]
    for i in range(11):
        x=-1.06+.21*i
        q+=hd.bx(p+V((x,.515,.325)),I,(.101,.47,.055),WOOD[i%5])
    for x in (-1.047,1.047):
        q+=hd.bx(p+V((x,.50,-.018)),I,(.071,.50,.396),WOOD[0])
        for z in (-.37,.35):
            q+=hd.bx(p+V((x,.105,z)),I,(.080,.100,.078),IRON_DOOR)
    for i in range(5):
        q+=hd.bx(p+V((0,COUNTER_TOP-.057,-.401+i*.178)),I,(1.15,.057,.087),WOOD[(i+2)%5])
    for y in (.155,.878):
        q+=hd.bx(p+V((0,y,.392)),I,(1.12,.046,.044),WOOD[1])
    for x in (-1.032,-.69,-.34,0,.34,.69,1.032):
        q+=hd.ellip(p+V((x,.877,.439)),I,(.027,.027,.018),6,4,BRASS)
    # Front fabric, folded edge, and a little bottle mark put the shop in the world.
    q+=hd.bx(p+V((-.28,.62,.423)),I,(.37,.245,.022),(45,94,95))
    q+=hd.bx(p+V((-.28,.397,.453)),I,(.37,.024,.011),BRASS)
    q+=hd.poly_decal(p+V((-.28,.61,.448)),(0,0,1),(0,1,0),
                      ((-.08,-.12),(.08,-.12),(.103,-.069),(.077,.036),
                       (.027,.082),(-.027,.082),(-.077,.036),(-.102,-.069)),
                      (237,194,113))
    q+=hd.bx(p+V((-.28,.707,.451)),I,(.026,.049,.004),(237,194,113))
    return q


def _word(origin,label,pix):
    u,v=V((-1,0,0)),V((0,1,0))
    c=V(origin)
    q=[]
    for j,ch in enumerate(label):
        for i,row in enumerate(font.FONT[ch]):
            for k,on in enumerate(row):
                if on=="1":
                    p=c+u*((j*6+k-(len(label)*6-1)/2)*pix)-i*pix*v
                    q+=_quad((p,p+u*pix,p+(u-v)*pix,p-v*pix),(255,223,144),emit=True)
    return q


def _sign():
    c=V((1.61,2.54,3.011))
    q=hd.bx(c,I,(.501,.207,.069),WOOD[0])
    q+=hd.bx(c+V((0,0,.064)),I,(.465,.178,.016),(49,87,87))
    for x in (-.473,.473):
        q+=hd.bx(c+V((x,0,.076)),I,(.017,.192,.016),BRASS)
    for y in (-.184,.184):
        q+=hd.bx(c+V((0,y,.076)),I,(.481,.016,.015),BRASS)
    for x in (-.39,.39):
        q+=hd.limb(c+V((x,.183,0)),c+V((x,3.68-c[1],0)),.015,.015,IRON_DOOR,n=5,m=1)
    q+=_word(c+V((.020,.117,.084)),"SHOP",.039)
    return q


def _shelves():
    q=[]
    for z in (2.32,3.82):
        q+=hd.bx((3.94,1.36,z),I,(.072,1.30,.072),WOOD[0])
    for y in (.56,1.44,2.11):
        q+=hd.bx((3.79,y,3.07),I,(.29,.052,.82),WOOD[1])
        q+=hd.bx((3.49,y-.01,3.07),I,(.045,.052,.83),WOOD[0])
    colors=((99,221,121),(235,86,70),(111,159,238),(237,172,72))
    for i in range(18):
        row,j=divmod(i,6)
        if row==1 and j in (2,3):
            continue
        y=(.612,1.492,2.162)[row]
        p=(3.66+.11*(j%2),y+.195,2.43+j*.245)
        q+=potion(p,hd.Ry(i*.83),fill=.79,color=colors[(row+j)%4])
    return q


def _throne():
    p=V(THRONE)
    q=[]
    for y,z,xr,zr in ((.08,.09,1.05,.82),(.208,-.025,.90,.68)):
        q+=hd.bx(p+V((0,y,z)),I,(xr,.085,zr),TRIM[y>.1])
    q+=hd.bx(p+V((0,.45,-.047)),I,(.71,.223,.53),IRON_DOOR)
    q+=hd.bx(p+V((0,.681,-.032)),I,(.61,.074,.48),MAROON)
    q+=hd.bx(p+V((0,1.32,-.49)),I,(.69,.86,.146),IRON_DOOR)
    q+=hd.bx(p+V((0,1.39,-.338)),I,(.514,.671,.052),MAROON)
    q+=hd.poly_decal(p+V((0,1.57,-.279)),(0,0,1),(0,1,0),
                     ((0,.35),(.22,.12),(0,-.23),(-.22,.12)),(170,68,70))
    for s in (-1,1):
        q+=hd.limb(p+V((s*.65,.21,-.46)),p+V((s*.65,2.47,-.46)),
                   .105,.061,BRASS,n=7,m=1)
        q+=hd.limb(p+V((s*.64,2.44,-.46)),p+V((s*.73,2.83,-.52)),.117,.003,TRIM[2],n=5,m=1)
        q+=hd.bx(p+V((s*.69,1.005,-.032)),I,(.110,.085,.575),IRON_DOOR)
        q+=skull(p+V((s*.69,1.01,.543)),I,scale=.78)
    q+=skull(p+V((0,2.235,-.433)),I,scale=1.20)
    return q


def _column(x,z):
    p=V((x,0,z))
    return hd.lathe(p,I,((.40,0),(.40,.16),(.31,.20),(.29,.34),
                        (.21,3.64),(.31,3.73),(.31,3.95),(.38,4.14),(.38,4.48)),
                    9,TRIM[1],colfn=lambda i,j:TRIM[(i+j)%3])


def _light_hardware():
    q=[]
    for x,y,z in LANTERNS:
        p=V((x,y,z))
        q+=hd.bx(p+V((0,-.262,0)),I,(.120,.054,.121),IRON_DOOR)
        q+=hd.bx(p+V((0,.045,0)),I,(.107,.031,.108),BRASS)
        q+=hd.limb(p+V((0,.067,0)),p+V((0,.167,0)),.112,.025,IRON_DOOR,n=4,m=1)
        for dx in (-.098,.098):
            for dz in (-.098,.098):
                q+=hd.bx(p+V((dx,-.119,dz)),I,(.016,.144,.016),BRASS)
    for x,y,z in TORCHES:
        p=V((x,y,z))
        q+=hd.limb(p+V((0,-.32,-.05)),p+V((0,-.022,0)),.036,.079,WOOD[1],n=7,m=1)
        q+=hd.lathe(p+V((0,-.062,0)),I,((.052,0),(.082,.055),(.093,.098)),8,IRON_DOOR)
    for x,y,z in BRAZIERS:
        q+=hd.lathe((x,y,z),I,((.282,0),(.288,.09),(.161,.13),(.115,.42),
                            (.232,.59),(.302,.70),(.314,.779),(.254,.80)),
                    10,IRON_DOOR,colfn=lambda i,j: BRASS if i in (1,6) else IRON_DOOR)
    return q


@lru_cache(maxsize=1)
def _static():
    q=_paving()
    walls=(
        ((-3.30,0,-8.30),(-3.30,0,10.55),(1,0,0),7),
        ((4.28,0,-8.30),(4.28,0,10.55),(-1,0,0),8),
        ((-3.30,0,-8.30),(4.28,0,-8.30),(0,0,1),11),
        ((-3.30,0,.40),(DOOR[0]-DOOR_HALF,0,.40),(0,0,1),14),
        ((DOOR[0]+DOOR_HALF,0,.40),(1.61,0,.40),(0,0,1),16),
        ((3.79,0,.40),(4.28,0,.40),(0,0,1),19),
        ((1.42,0,.32),(1.42,0,SIDE_DOOR[2]+1.11),(-1,0,0),22),
        ((1.42,0,SIDE_DOOR[2]-1.11),(1.42,0,-8.30),(-1,0,0),25),
    )
    for a,b,n,s in walls:
        q+=_masonry(a,b,n,s)
    q+=_portal(DOOR,DOOR_HALF,2.10,1.12)
    q+=_header(DOOR,DOOR_HALF,3.40)
    q+=skull((DOOR[0],3.52,.686),I,scale=1.24)
    for pos,yaw in ((SIDE_DOOR,math.pi/2),(TUNNEL_MOUTH,0.)):
        q+=_portal(pos,1.08,2.27,.51,yaw)
        q+=_header(pos,1.09,2.99,yaw)
    q+=_quad(((-3.30,CEILING_Y,-8.30),(4.28,CEILING_Y,-8.30),
              (4.28,CEILING_Y,10.55),(-3.30,CEILING_Y,10.55)),(50,55,78))
    for z in (-7.7,-5.2,-2.8,1.0,4.65,7.9):
        q+=hd.bx((.48,4.37,z),I,(3.75,.144,.168),TRIM[1])
    for x,z in ((-2.85,-6.3),(1.03,-6.3),(-2.85,-3.0),(-2.93,1.35),(3.96,5.42)):
        q+=_column(x,z)
    for z in (-2.0,-3.5,-5.0):
        q+=hd.bx((THRONE[0],.004,z),I,(.732,.009,.75),MAROON)
        for x in (-.726,.726):
            q+=hd.bx((THRONE[0]+x,.014,z),I,(.028,.004,.75),BRASS)
    for z in (1.92,4.64):
        q+=hd.bx((1.37,.002,z),I,(1.23,.008,.54),(77,55,55))
        for side in (-1,1):
            q+=hd.bx((1.37,.011,z+side*.441),I,(1.13,.002,.017),(146,98,63))
            q+=hd.bx((1.37+side*1.113,.011,z),I,(.017,.002,.455),(146,98,63))
    for x,z,s in ((3.61,4.5,.66),(3.75,5.17,.52),(-2.81,5.31,.49),(3.67,-2.43,.38)):
        p=V((x,0,z))
        q+=hd.bx(p+V((0,s/2,0)),I,(s/2,s/2,s/2),WOOD[0])
        for dx in (-.36*s,.36*s):
            q+=hd.bx(p+V((dx,s/2,.503*s)),I,(.057*s,s/2,.025),WOOD[2])
        for y in (.09*s,.89*s):
            q+=hd.bx(p+V((0,y,.514*s)),I,(s/2,.036*s,.030),WOOD[1])
    q+=_counter()+_shelves()+_sign()+_throne()+_light_hardware()
    return tuple(q)


def _flame(p,t,phase,size):
    p=V(p,float)
    wobble=math.sin(t*12+phase)*.051*size
    height=size*(1+.15*math.sin(t*16+phase)+.08*math.cos(t*23-phase))
    a=p+V((wobble,.38*height,0))
    b=p+V((-.55*wobble,height,0))
    q=hd.limb(p,a,.135*size,.215*size,(234,82,44),n=6,m=1)
    q+=hd.limb(a,b,.215*size,.007,(255,131,47),n=6,m=1)
    q+=hd.ellip(p+V((0,.245*height,.017)),I,(.142*size,.267*height,.133*size),
                7,5,(255,218,117),closed=False)
    return q


def checkpoint(t, flash=0.):
    p=V(CRYSTAL)
    a=_clamp(flash)
    q=hd.lathe(p,I,((.463,0),(.463,.077),(.38,.116),(.32,.152)),12,TRIM[1])
    rot=t*1.44
    R=hd.Ry(rot)@hd.Rz(.114*math.sin(t*1.7))
    c=p+V((0,.68+.052*math.sin(t*2.8),0))
    for i in range(6):
        a0,a1=i*math.tau/6,(i+1)*math.tau/6
        l=c+R@V((.243*math.cos(a0),-.032,.243*math.sin(a0)))
        r=c+R@V((.243*math.cos(a1),-.032,.243*math.sin(a1)))
        tint=((92,203,250),(63,156,233),(139,224,251),(56,112,202))[i%4]
        q+=_quad((l,r,c+R@V((0,.526,0))),hd.mix(tint,(230,253,255),a),emit=True)
        q+=_quad((r,l,c+R@V((0,-.423,0))),hd.shade(tint,.78+.20*a),emit=True)
    for i in range(24):
        x,z=math.cos(i*math.tau/24),math.sin(i*math.tau/24)
        u,v=math.cos((i+.81)*math.tau/24),math.sin((i+.81)*math.tau/24)
        radius=.557+.145*a
        h=.021+.021*a
        q+=_quad([p+V((xx*s,h,zz*s)) for xx,zz,s in
                  ((x,z,radius),(u,v,radius),(u,v,radius+.052+.02*a),(x,z,radius+.052+.02*a))],
                 hd.mix((77,170,237),(211,253,255),a),emit=True)
    for i in range(7):
        rad=.29+.16*a
        angle=rot+i*math.tau/7
        cp=p+V((rad*math.cos(angle),.23+((.28*t+i/7)%1.)*.76,rad*math.sin(angle)))
        q+=hd.bx(cp,hd.Ry(angle),(.019+.019*a,.029+.035*a,.018),(120,211,251),emit=True)
    return q


def _life(t):
    q=[]
    for phase,p in enumerate(LANTERNS):
        q+=_flame(V(p)+V((0,-.23,0)),t,phase*2.4,.31)
    for phase,p in enumerate(TORCHES):
        q+=_flame(p,t,phase*2.6,.47)
    for phase,p in enumerate(BRAZIERS):
        for k in range(3):
            p0=V(p)+V(((k-1)*.11,.736,.074*math.sin(k*2.3)))
            q+=_flame(p0,t,phase*2.4+k,.64-.12*abs(k-1))
        for i in range(9):
            age=(t*(.48+.01*i)+i*.174+phase*.4)%1.
            c=V(p)+V((.27*math.sin(age*3+i)+.13*age,.80+age*1.43,.23*math.cos(i+age*2)))
            q+=hd.bx(c,hd.Ry(age+i),(.016*(1.03-age),.026*(1.03-age),.018*(1.03-age)),
                      hd.mix((255,161,75),(134,53,46),age),emit=True)
    for i in range(18):
        c=V((-.98+2.37*math.sin(i*2.215),.20+(i*.719+t*.092)%3.35,
             -.17+5.94*(.5+.5*math.cos(i*4.13+t*.096))))
        q+=hd.bx(c,I,(.008,.010,.008),(179,157,138),emit=True)
    for i,base in enumerate(((-2.58,3.99,2.42),(3.75,4.16,1.27),(2.26,3.11,-2.14))):
        age=(t*.61+i*.34)%1.
        p=V(base)+V((0,-2.81*age**2,0))
        q+=hd.limb(p,p+V((0,.045+.085*age,0)),.012,.004,(139,186,209),n=4,m=1)
    for i,p in enumerate(((3.99,3.67,4.66),(1.52,3.14,1.03),(-2.83,3.51,-7.46))):
        origin=V(p)
        rays=[V((-.72*math.cos(k*.214),-.63*math.sin(k*.214),.068*math.cos(t*1.8+k+i))) for k in range(8)]
        for ray in rays:
            q+=hd.limb(origin,origin+ray,.0042,.002,(153,154,167),n=3,m=1)
        for width in (.32,.57,.82,1.):
            for a,b in zip(rays,rays[1:]):
                q+=hd.limb(origin+a*width,origin+b*width,.0035,.003,(132,139,154),n=3,m=1)
    glint=(.5+.5*math.sin(t*2.9))**13
    c=V((3.467,2.318,2.64+.056*math.cos(t*2.9)))
    axis=.023+.048*glint
    q+=_quad((c+V((0,axis,0)),c+V((0,0,.014)),c-V((0,axis,0)),c-V((0,0,.014))),
             (255,231,166),emit=True)
    q+=_quad((c+V((0,.012,0)),c+V((0,0,axis)),c-V((0,.012,0)),c-V((0,0,axis))),
             (255,231,166),emit=True)
    return q


def _hanging_cloak(t):
    p=V((3.62,2.86,2.22))
    q=hd.limb(p+V((0,0,-.27)),p+V((0,0,.27)),.032,.032,WOOD[2],n=5,m=1)
    for i in range(7):
        z=(i-3)*.08
        y=-.97-.067*math.cos(i*1.23)
        a=p+V((0,-.016,z))
        b=p+V((0,-.016,z+.08))
        c=p+V((.073*math.sin(t*3+i*.62),y,z+.08))
        d=p+V((.072*math.sin(t*3+i*.62),y,z))
        q+=_quad((a,b,c,d),WOOD[i%5])
    return q


def dungeon_environment(t=0.,*,door=0.,crystal=0.,fill=0.,lid=0.,bell=0.,
                        jar_present=True,hanging_cloak=False):
    """Set, door leaves, animated lights' meshes and optional counter dressing."""
    q=list(_static())
    q+=door_leaves(door)[0]+checkpoint(t,crystal)+_life(t)
    q+=shop_bell(SHOP_BELL,bell)+skull_chest(CHEST,CHEST_YAW,fill,lid)
    if jar_present:
        q+=jar(SHELF_JAR)
    if hanging_cloak:
        q+=_hanging_cloak(t)
    return q


def dungeon_lights(t=0.,*,crystal=0.,extra=()):
    """Warm shop, cool dungeon, red throne room. Add shot keys via extra."""
    s=_clamp(crystal)
    q=[((.49,3.73,4.84),(139,168,244),1.14),
       ((1.03,2.45,3.48),(255,199,131),.84),
       ((-.47,3.44,-3.69),(252,150,143),1.22),
       ((-.51,2.92,-7.08),(255,76,73),2.19),
       ((-2.83,2.89,7.39),(118,156,235),1.35),
       ((2.79,2.63,.64),(255,171,112),.52),
       ((2.93,2.78,-3.33),(115,155,235),1.13)]
    q.append(((CRYSTAL[0],.91,CRYSTAL[2]),(91,194,255),.65+4.7*s))
    for i,(x,y,z) in enumerate(LANTERNS):
        q.append(((x,y,z+.26),(255,195,103),.49+.076*math.sin(t*12.4+i*2.3)))
    for i,(x,y,z) in enumerate(BRAZIERS):
        q.append(((x,y+1.12,z+.22),(255,109,71),.65+.105*math.sin(t*11.1+i*2.6)))
    return tuple(q)+tuple(extra)
