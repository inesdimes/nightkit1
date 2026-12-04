"""Help Yourself v2 props and cast. Metres, Y up, local +Z is front.

From a camera at +Z looking -Z, +X is screen-left. FOV is horizontal.
All mesh builders return NightKit faces. Solved character anchors are written
into the supplied pose dict, as in hd.human. Pass continuous build time t.
"""
import math

import numpy as np

from examples import dragon_taxes as series, lostfound_assets as loot
from examples import quest_egg_assets as quest, skeleton_archer_assets as archer
from nightkit import fx, hands, hd

I = np.eye(3)
V = np.asarray
UP = V((0., 1., 0.))
COLD_SKIN = (164, 177, 145)
GOLD = (220, 158, 75)
RUST = (137, 85, 64)
LINEN = (190, 151, 110)
CLOTH = (77, 117, 118)
CURSE = (224, 146, 243)
CHAIR_SEAT_Y = .485
ITEM_NAMES = ("ring", "amulet", "cheese", "doll")
VILLAGERS = {
    "woman": {**series.WOMAN, "cloak": None, "skirt": .49, "tunic": (123, 74, 87),
              "tunic2": (91, 56, 76), "collar": (153, 111, 114)},
    "man": {**series.VIL1, "tunic": (57, 92, 116), "tunic2": (49, 71, 92), "hair": (157, 140, 121)},
    "farmer": {**series.VIL3, "tunic": (115, 121, 76), "tunic2": (81, 91, 65), "apron": None},
    "child": {**series.KID, "tunic": (167, 106, 73), "tunic2": (139, 83, 62), "hair": (132, 81, 55)},
}


def _unit(u):
    return float(np.clip(u, 0, 1))


def _smooth(u):
    u = _unit(u)
    return u*u*(3 - 2*u)


def _valid(q):
    return [f for f in q if f is not None]


def _face(verts, c, *, glowing=False):
    q = hd.face(verts, c, emit=glowing)
    if q is not None and glowing:
        q["nobias"] = True
    return q


def _hand(p, side):
    if "_" + side + "grip" in p:
        return p["_" + side + "grip"]
    return p["_" + side + "wrist"] + p["_" + side + "dir"] * .066 + p["_" + side + "palm"] * .020


def curse_sparks(center, t, radius=.21, *, seed=0):
    c = V(center, float)
    q = []
    for i in range(7):
        u = (t * (.78 + .05 * (i % 3)) + i * .227 + seed * .091) % 1
        az = i * 2.399963 + t * 1.72
        r = radius * (.54 + u * .68)
        p = c + (r * math.cos(az), -.06 + .23 * u, r * math.sin(az))
        size = .0045 + .010 * math.sin(math.pi * u)
        q += hd.bx(p, hd.Rz(az), (size * .69, size * 1.46, size * .65),
                   hd.mix((116, 68, 170), CURSE, math.sin(math.pi * u)), emit=True)
    return q


def _loop(center, rotation, radius, tube, col, *, n=22):
    c, r = V(center, float), V(rotation)
    rings = []
    for i in range(n):
        u = math.tau * i / n
        rings.append([c + r @ V(((radius + tube * math.cos(v)) * math.cos(u),
                                  (radius + tube * math.cos(v)) * math.sin(u), tube * math.sin(v)))
                      for v in np.linspace(0, math.tau, 7)[:-1]])
    q = []
    for a, b in zip(rings, rings[1:] + rings[:1]):
        q += hd.rings_mesh((a, b), col, cap0=False, cap1=False,
                          colfn=lambda i, j: hd.shade(col, .82 + .13 * (j % 3)))
    return q


def cursed_ring(center, rotation=I, *, t=0., sparkling=True):
    """Readable gift-size ring. Local +Z is its display face."""
    c, r = V(center, float), V(rotation)
    q = _loop(c, r, .071, .012, GOLD)
    q += hd.bx(c + r @ V((0, .068, .003)), r @ hd.Rz(math.pi / 4),
               (.028, .028, .017), (121, 70, 175))
    q += hd.bx(c + r @ V((0, .076, .021)), r @ hd.Rz(math.pi / 4),
               (.017, .017, .006), (221, 141, 247), emit=True)
    if sparkling:
        q += curse_sparks(c, t, .12, seed=21)
    return q


def cursed_amulet(center, rotation=I, *, t=0., sparkling=True):
    c, r = V(center, float), V(rotation)
    q = _loop(c + r @ V((0, .115, -.006)), r, .089, .009, (173, 122, 80))
    for i, half in enumerate(((.084, .081, .017), (.067, .064, .027), (.051, .049, .033))):
        q += hd.bx(c + r @ V((0, -.032, .012 * i)), r @ hd.Rz(math.pi / 4),
                   half, (195, 139, 86) if not i else (99 + 38 * i, 52 + 20 * i, 152 + 30 * i),
                   emit=i == 2)
    if sparkling:
        q += curse_sparks(c, t, .18, seed=35)
    return q


def cursed_cheese(center, rotation=I, *, t=0., sparkling=True):
    c, r = V(center, float), V(rotation)
    q = hd.lathe(c, r, ((.169, -.062), (.195, -.046), (.197, .043), (.176, .064)),
                  16, (229, 168, 65), colfn=lambda i, j: (214 + 12 * (j % 3), 144 + 13 * i, 67))
    q += hd.lathe(c, r, ((.170, .066), (.172, .068)), 16, (240, 202, 109))
    for i in range(10):
        a = i * 2.399
        radius = .024 + .119 * ((i * .431) % 1)
        p = c + r @ V((radius * math.cos(a), .070, radius * math.sin(a)))
        q += hd.ellip(p, r, (.012 + .011 * (i % 3), .002, .016 + .007 * (i % 3)),
                      8, 3, (174, 116, 57), v1=math.pi / 2)
    if sparkling:
        q += curse_sparks(c, t, .242, seed=41)
    return q


def cursed_doll(base, rotation=I, *, turn=0., t=0., sparkling=True):
    """A 0.31 m porcelain doll. Head turns smoothly through 152 degrees."""
    b, r = V(base, float), V(rotation)
    p = lambda x, y, z: b + r @ V((x, y, z))
    q = []
    for s in (-1, 1):
        q += hd.ellip(p(s * .035, .030, .029), r, (.027, .028, .045), 8, 4, (117, 56, 67))
        q += hd.limb(p(s * .036, .159, .0), p(s * .079, .090, .020), .022, .012, (231, 201, 183), n=7, m=2)
        q += hd.ellip(p(s * .079, .086, .024), r, (.016, .019, .015), 7, 3, (240, 216, 200))
    q += hd.lathe(p(0, .046, 0), r, ((.075, 0), (.079, .013), (.061, .038),
                                     (.040, .093), (.042, .129), (.028, .151)),
                  12, (119, 79, 141), colfn=lambda i, j: ((169, 113, 168), (117, 80, 140),
                                                        (136, 93, 155))[(i + j) % 3])
    q += hd.bx(p(0, .143, .039), r, (.031, .038, .009), (197, 144, 178))
    head = p(0, .243, 0)
    rh = r @ hd.Ry(-2.65 * (1 - _smooth(turn)))
    q += hd.ellip(head, rh, (.057, .067, .049), 11, 6, (237, 216, 200))
    q += hd.ellip(head + rh @ V((0, .022, -.010)), rh, (.063, .060, .055),
                  10, 5, (111, 65, 67), v1=math.pi * .51)
    for side in (-1, 1):
        q += hd.ellip(head + rh @ V((side * .047, .035, -.018)), rh,
                      (.028, .029, .028), 8, 4, (139, 83, 73))
        eye = head + rh @ V((side * .019, .007, .047))
        q += hd.bx(eye, rh, (.009, .012, .003), (48, 44, 59))
        q += hd.bx(eye + rh @ V((-.002, .005, .003)), rh, (.0028, .003, .002), (235, 223, 229))
        q += hd.bx(head + rh @ V((side * .029, -.016, .045)), rh, (.009, .004, .002), (203, 122, 136))
    q += hd.bx(head + rh @ V((0, -.031, .044)), rh, (.012, .003, .002), (157, 67, 93))
    if sparkling:
        q += curse_sparks(head, t, .131, seed=50)
    return q


def breakable_pot(base, rotation=I, *, broken=0., t=0., ring_inside=False):
    """Intact pot with thick rim, or deterministic ballistic shards. broken=seconds since impact."""
    c, r = V(base, float), V(rotation)
    clay = ((177, 108, 79), (183, 120, 87), (152, 94, 74))
    if broken <= 0:
        q = hd.lathe(c, r, ((.083, .0), (.134, .04), (.161, .125), (.139, .228),
                             (.083, .270), (.095, .284), (.095, .302), (.069, .303),
                             (.069, .268), (.099, .216), (.121, .125), (.076, .025)),
                      12, clay[0], colfn=lambda i, j: clay[(i // 2 + j * 2) % 3])
        q += hd.lathe(c + (r @ V((0, .188, 0))), r, ((.152, 0), (.147, .030)), 12,
                      (221, 164, 106), cap0=False, cap1=False)
        if ring_inside:
            q += curse_sparks(c + r @ V((0, .21, 0)), t, .077, seed=91)
        return q
    q = []
    for i in range(16):
        az = i * 2.399
        seconds = max(0, float(broken))
        radial = min(.75, (.72 + .11 * (i % 5)) * seconds)
        height = max(.011, (.8 + .28 * (i % 6)) * seconds - 3.9 * seconds * seconds)
        d = c + r @ V((radial * math.cos(az), height, radial * math.sin(az)))
        rr = r @ hd.Ry(az + min(.5, seconds) * 5) @ hd.Rz(min(1.1, seconds * 2.3))
        p = ((-.039, .008, 0), (-.015, .066, 0), (.040, .038, 0), (.030, -.017, 0))
        q += hd.rings_mesh(([d + rr @ V(x) for x in p],
                            [d + rr @ V((x, y, z + .011)) for x, y, z in p]), clay[i % 3])
    return q


def cloud_glide(src, dst, progress, *, lift=.12):
    """Interpolate world head anchors, adding .50 m clearance above the head."""
    u = _smooth(progress)
    return V(src, float) * (1 - u) + V(dst, float) * u + (0, .50 + lift * math.sin(math.pi * u), 0)


def rain_cloud(center, *, t=0., zap=0., target=None, scale=1.):
    c = V(center, float)
    q = []
    for i, (x, y, z, rx, ry, rz) in enumerate(((-.166, -.010, .024, .152, .096, .093),
                                               (.013, .019, -.010, .191, .124, .126),
                                               (.168, -.017, .013, .139, .093, .098),
                                               (-.070, .080, .035, .128, .121, .087))):
        pulse = .013 * math.sin(t * 4 + 2.1 * i)
        q += hd.ellip(c + scale * V((x, y + pulse, z)), hd.Ry(i * .39),
                      (rx * scale, ry * scale, rz * scale), 10, 5,
                      ((99, 102, 157), (84, 87, 134), (118, 115, 166), (114, 115, 164))[i],
                      colfn=lambda ring, j, _: (76, 84, 135) if ring > 3 else (108 + i * 6, 114 + i * 4, 161))
    for i in range(16):
        u = (2.3 * t + i * .173) % 1
        x = .25 * math.sin(i * 2.4)
        z = .089 * math.cos(i * 1.77)
        h = -.10 - .315 * u
        p0 = c + scale * V((x + u * .018, h, z))
        q += hd.limb(p0, p0 + scale * V((.010, -.055 - .029 * u, 0)),
                     .0049 * scale, .0027 * scale, (125, 186, 224), n=4, m=1)
    if zap > 0:
        tip = V(target, float) if target is not None else c + (0.03, -.51, .01)
        pts = [c + (0, -.090, .025), c * .72 + tip * .28 + (.075, 0, .017),
               c * .48 + tip * .52 + (-.056, 0, 0), tip]
        for p0, p1 in zip(pts, pts[1:]):
            for f in hd.limb(p0, p1, .018 * scale, .013 * scale,
                             hd.mix((124, 122, 204), (255, 229, 139), _unit(zap)), n=5, m=1):
                f["emit"] = True
                q.append(f)
    return _valid(q)


def chicken(base, yaw=0., *, t=0., peck=0., speed=1.):
    """Short leg IK-free gait with hinged neck and down-to-ground peck."""
    r, p = hd.Ry(yaw), V(base, float)
    phase = t * (4.0 + 7.1 * max(0, speed))
    bob = .018 * min(1, speed) * abs(math.sin(phase))
    lean = _smooth(peck)
    def pt(x, y, z):
        return p + r @ V((x, y + bob, z))
    q = hd.ellip(pt(0, .238, 0), r, (.142, .132, .179), 11, 6, (233, 212, 176))
    for s in (-1, 1):
        q += hd.ellip(pt(.106*s, .243, -.029), r @ hd.Rz(.27 * s),
                      (.048, .077, .129), 8, 5, (221, 189, 146))
        z = .039 + .044 * math.sin(phase + (math.pi if s < 0 else 0)) * min(speed, 1)
        y = .012 + max(0, .032 * math.cos(phase + (math.pi if s < 0 else 0))) * min(speed, 1)
        ankle = pt(.056*s, y, z)
        q += hd.limb(pt(.065*s, .172, .025), pt(.056*s, .09, z - .010), .020, .013,
                     (197, 127, 69), n=6, m=1)
        q += hd.limb(pt(.056*s, .09, z - .010), ankle, .013, .010, (198, 129, 64), n=5, m=1)
        for j in (-1, 0, 1):
            q += hd.limb(ankle, ankle + r @ V((.022*j, -.007, .040 + .005*(1-abs(j)))),
                         .007, .0025, (216, 145, 68), n=4, m=1)
    for i in range(4):
        p0 = pt((i - 1.5) * .039, .26, -.107)
        q += hd.limb(p0, pt((i - 1.5) * .050, .38 + .028 * (i % 2), -.239), .029, .006,
                     (198, 146, 100) if i % 2 else (234, 210, 166), n=6, m=2, flat=.64)
    head = pt(0, .409 - .274 * lean, .151 + .117 * lean)
    rh = r @ hd.Rx(.87 * lean)
    q += hd.limb(pt(0, .266, .071), head, .069, .051, (233, 213, 173), n=8, m=2)
    q += hd.ellip(head, rh, (.071, .068, .071), 10, 5, (245, 225, 191))
    q += hd.limb(head + rh @ V((0, -.008, .044)), head + rh @ V((0, -.020, .119)),
                 .034, .004, (233, 159, 60), n=7, m=1, flat=.66)
    q += hd.ellip(head + rh @ V((0, -.044, .064)), rh, (.021, .023, .026), 7, 4, (181, 58, 55))
    for i in range(3):
        q += hd.ellip(head + rh @ V((.0, .055 + .010 * i, -.032 + .028 * i)), rh,
                      (.017, .028, .028), 7, 4, (209, 60, 57))
    for s in (-1, 1):
        q += hd.ellip(head + rh @ V((s*.060, .010, .026)), rh, (.013, .016, .015), 7, 4, (48, 41, 53))
    return _valid(q)


def chicken_glide(src, dst, u, *, t=0.):
    src, dst = V(src,float), V(dst,float)
    p = src + _smooth(u) * (dst - src)
    d = dst - src
    return chicken(p, math.atan2(d[0], d[2]), t=t, speed=1.2)


def hiccup_hop(progress):
    """Vertical displacement in metres, with a 10 cm apex."""
    return .10 * math.sin(math.pi * _unit(progress)) ** 2


def chair_rock(t):
    return .072 * math.sin(t * math.tau / 2.55)


def chair_frame(base, yaw=0., t=0.):
    o = V(base, float)
    pivot = o + (0, .075, 0)
    r = hd.Ry(yaw) @ hd.Rx(chair_rock(t))
    return pivot + r @ V((0, -.075, 0)), r


def rocking_chair(base, yaw=0., *, t=0.):
    origin, r = chair_frame(base, yaw, t)
    p = lambda x, y, z: origin + r @ V((x, y, z))
    q = []
    wood = (122, 78, 57)
    for s in (-1, 1):
        for i in range(12):
            zs = [-.61 + j*.091 for j in (i, i + 1)]
            a, b = (p(s*.263, .047 + .172*z*z, z) for z in zs)
            q += hd.limb(a, b, .039, .039, wood, n=7, m=1)
        for z in (-.27, .267):
            q += hd.limb(p(s*.252, .085, z), p(s*.270, .48, z), .041, .045, wood, n=7, m=1)
        q += hd.limb(p(s*.269, .436, -.30), p(s*.276, 1.17, -.438), .045, .048, wood, n=7, m=1)
        q += hd.limb(p(s*.315, .672, -.36), p(s*.315, .69, .295), .035, .035, wood, n=7, m=1)
        q += hd.limb(p(s*.313, .49, .226), p(s*.315, .686, .25), .022, .023, wood, n=6, m=1)
    for i in range(6):
        q += hd.bx(p(0, .454, -.258 + .095*i), r, (.279, .046, .047),
                   ((137, 89, 62),(159, 103, 67))[i % 2])
    for i in range(5):
        y = .75 + i *.084
        q += hd.bx(p(0, y, -.338 - .057*i), r @ hd.Rx(-.16), (.265, .028, .042), (143, 92, 65))
    q += hd.ellip(p(0, .500, 0), r, (.270, .039, .274), 12, 5, CLOTH, v1=math.pi*.62)
    return q


def knitting(center, rotation=I, *, t=0.):
    c, r = V(center, float), V(rotation)
    q = []
    for row in range(8):
        y = -.027*row
        for cell in range(7):
            x = -.104 + cell*.034
            z = .012 * math.sin(.6 * row + cell + t)
            shade = ((166, 104, 108),(184, 124, 125),(143, 86, 104))[(cell+row)%3]
            p0 = c + r @ V((x, y, z + .014))
            p1 = c + r @ V((x + .018, y - .030, z + .009))
            q += hd.limb(p0, p1, .013, .010, shade, n=5, m=1)
    for side in (-1, 1):
        q += hd.limb(c + r @ V((side*.186, -.031, -.013)),
                     c + r @ V((-side*.101, .107, .032 + side *.018)),
                     .007, .002, (184, 156, 112), n=5, m=1)
    return _valid(q)


def _blanket(p, *, wide=.32, color=CLOTH):
    """Draped lap cloth follows solved knees and sits above their armor."""
    c = p["_pel"]
    sweep = p["_RP"]
    k = .5 * (p["_rknee"] + p["_lknee"])
    end = .5 * (p["_rankle"] + p["_lankle"])
    side = sweep[:, 0]
    out = hd.nz(sweep[:, 2] - UP * float(sweep[:, 2] @ UP))
    rows = (c + .12 * out + .026*UP, .50*(c+k) + .092*UP + .108*out,
            k + .101*UP + .103*out, .64*k + .36*end + .137*out + .030*UP)
    q = []
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(10):
            x, xx = 2*j/10 - 1, 2*(j+1)/10 - 1
            sag = -.033 * abs(x) ** 2
            gap = .007 * (j % 2)
            pts = (a + side*x*wide + (sag+gap)*UP, a + side*xx*wide + (sag-gap)*UP,
                   b + side*xx*wide + (sag-gap)*UP, b + side*x*wide + (sag+gap)*UP)
            tint = hd.shade(color,.83+.13*(j%3))
            if i == 2 and j % 3 == 0:
                tint = hd.mix(tint,(190,150,120),.36)
            q.append(_face(pts,tint))
    return _valid(q)


def seated_pose(base, yaw=0., *, t=0., h=1.84, sick=0.):
    """Rock with the chair; ankle locations are floor-side of the curved runners."""
    o, r = chair_frame(base, yaw, t)
    k = h / 1.78
    a = hd.Ry(yaw)
    tremor = .011 * _unit(sick) * math.sin(t * 22.1)
    return dict(base=o, yaw=yaw, crouch=.93*k - .529, lean=.15 + .12*sick,
                rf_w=V(base) + a @ V((.20,.077,.485)), lf_w=V(base) + a @ V((-.20,.077,.53)),
                rh=(.183, .78 + .024 * math.sin(t*6)+tremor, .34),
                lh=(-.19, .805 + .017 * math.cos(t*6)-tremor, .34),
                rfingers="pinch", lfingers="pinch", head=(.05, -.30, chair_rock(t)*.65),
                rpole=(.82, -.42, -.22), lpole=(-.82,-.42,-.22), eyes="open", mouth="o")


def _rust_armor(p, *, helmet=False):
    c,r = p["_chest"],p["_RW"]
    q = hd.ellip(c + r @ V((0, -.02, .066)),r,(.172,.153,.09),12,6,RUST,
                  keep=lambda f: f[2] > -.021,
                  colfn=lambda i,j,_: ((143,87,68),(169,103,77),(114,88,81))[j%3])
    for s in (-1,1):
        q += hd.ellip(c+r @ V((s*.149,.057,-.002)),r @ hd.Rz(s*.20),
                      (.090,.061,.079),9,5,(135,103,91),v1=math.pi*.58)
    if helmet:
        h = p["_head"]
        rr = p["_RH"]
        q += hd.ellip(h + rr @ V((0,.032,-.009)),rr,(.100,.107,.101),12,6,(143,103,83),v1=math.pi*.48)
        q += hd.lathe(h+rr@V((0,.05,0)),rr,((.10,0),(.115,.009),(.109,.026)), 12,(155,121,99))
    return q


def villager(role, pose, *, sick=0., shawl=False, armor=False, blanket=False, t=0.):
    sick = _unit(sick)
    p = dict(pose)
    p["side"] = p.get("side", 0.) + .026 * sick * math.sin(29 * t)
    p["twist"] = p.get("twist", 0.) + .017 * sick * math.sin(38 * t + .4)
    spec = dict(VILLAGERS[role])
    spec["skin"] = hd.mix(spec["skin"], COLD_SKIN, sick)
    spec["lip"] = hd.mix(spec["lip"] or hd.shade(spec["skin"], .77), (122, 116, 105), sick)
    q = hd.human(spec,p)
    if role == "woman" and shawl:
        c,r=p["_neck"],p["_RW"]
        q += hd.ellip(c + r @ V((0,-.037,-.011)),r,(.251,.097,.116),12,6,(133,105,130),
                      v1=math.pi*.67, colfn=lambda i,j,_: (156,128,146) if j%3 else (124,91,116))
        q += hd.bx(c+r@V((0,-.067,.108)),r @ hd.Rz(.34),(.024,.021,.009),(195,139,113))
    if armor:
        q += _rust_armor(p,helmet=role=="farmer")
    if blanket:
        q += _blanket(p, wide=.30, color=(111, 135, 119) if role == "woman" else CLOTH)
    pose.update((key, value) for key, value in p.items() if key.startswith("_"))
    return _valid(q)


def knight_pose(base, yaw=0., *, t=0., weak=0., walk=True, hiccup=0.):
    w = _unit(weak)
    d = V(base, float) + (0,hiccup_hop(hiccup),0)
    p = dict(base=d,yaw=yaw,lean=.065+.42*w,crouch=.01+.10*w,
             head=(.04,.07-.19*w,.084*w), mouth="o" if w>.5 else "smile", eyes="open",
             rh=(.37,.97-.35*w,.31),lh=(-.38,1.05-.39*w,.25),
             rpole=(1,-.48,-.18),lpole=(-1,-.48,-.18),rgrip=.88,lgrip=.82)
    if walk:
        p.update(walk=t*(10.-4.4*w),stride=.36-.16*w,lift=.12-.069*w)
    return p


def knight(pose, *, weak=0., apron=False, blanket=False, red=False):
    """Original series armor and rig with palette, aprons and lap cloth as optional overlays."""
    p = pose
    mesh = quest.knight(p)
    if weak or red:
        w = _unit(weak)
        head = p["_head"]
        faces = []
        for f in mesh:
            col = f["col"]
            x,y,z = f["c"]
            if w and abs(y-head[1]) < .148 and col[0] > col[1] * 1.08 and col[1] > col[2] * 1.13:
                col = hd.mix(col, COLD_SKIN, .61*w)
            if red and col[2] > col[1] * 1.52 and col[1] > col[0] * 1.40:
                col = (min(238,col[2]+22), int(col[1]*.62), int(col[0]*.96))
            faces.append({**f,"col":col})
        mesh = faces
    if apron:
        c,r=p["_chest"],p["_RW"]
        def a(x,y,z): return c+r@V((x,y,z))
        widths=((.138,.05,.151),(.152,-.135,.190),(.178,-.337,.203))
        for index,(lo,hi) in enumerate(zip(widths,widths[1:])):
            for j in range(8):
                u,v = j/4-1,(j+1)/4-1
                q = lambda v,p: a(p[0]*v,p[1],p[2]-.038*v*v+.007*(j%2))
                mesh.append(_face((q(u,lo),q(v,lo),q(v,hi),q(u,hi)),hd.shade(LINEN,.90+.099*(j%3))))
        mesh += hd.bx(a(0,-.204,.204), r,(.070,.040,.009),(147,111,87))
        for side in (-1,1):
            mesh += hd.limb(a(.106*side,.083,.135),a(.146*side,-.169,.169),
                            .013,.013,(150,110,81),n=5,m=1)
    if blanket:
        mesh += _blanket(p,wide=.36,color=(106,132,134))
    return _valid(mesh)


def knight_gear(pose, *, weak=0., sword=True, shield=True):
    """Drive a dragging sword and a lowered shield from the solved wrists."""
    w = _unit(weak)
    rw = pose["_RW"]
    yaw = hd.Ry(pose.get("yaw", 0.))
    r, l = _hand(pose,"r"), _hand(pose,"l")
    q = []
    if sword:
        dy = min(.99, max(0., (r[1] - .037) / .86))
        trail = -yaw[:, 2] * math.sqrt(max(0., (1 - dy*dy)))
        down = hd.nz(trail + V((0,-dy,0)))
        up = hd.nz(yaw@V((.45,.70,.43)))
        axis = hd.nz((1-w)*up + w*down)
        face, _ = hd.frame_for(axis,yaw[:,2])
        rot = np.column_stack((np.cross(axis,face),axis,face))
        q += loot.old_sword(r,rot)
    if shield:
        rr = yaw@hd.Rz(-.44*w)@hd.Rx(-.21-.48*w)
        center = l + yaw@V((-.071,-.047-.07*w,.074))
        q += quest.shield(center,rr)
    return _valid(q)


def anchors(pose):
    return {"right_grip":_hand(pose,"r"),"left_grip":_hand(pose,"l"),
            "head":pose["_head"],"head_frame":pose["_RH"],"pelvis":pose["_pel"],
            "lap":.46*(pose["_lknee"]+pose["_rknee"])+.08*pose["_pel"]+(0,.128,0)}


def old_sword(grip, rotation=I):
    return [{**f,"col":hd.mix(f["col"],(146,95,72),.25)} for f in loot.old_sword(grip,rotation)]


def retired_bow(grip, aim=(0,1,0)):
    return archer.bow(grip,aim,draw=0.)


def wooden_sword(grip, rotation=I):
    return loot.tutorial_stick(grip,rotation)


def old_shield(center, rotation=I):
    return quest.shield(center,rotation)

