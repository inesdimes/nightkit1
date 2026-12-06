"""Hold Still dusk camp and 9:16 asset studies.

World units are metres, Y up, character local +Z forward. From +Z, +X is
screen-left. Camp geometry stays frozen when paused, including fire and dust.
"""
import argparse
from functools import lru_cache
import math
from pathlib import Path

import numpy as np

from examples import dragon_taxes, pausefreeze_assets as cast
from nightkit import fx, hd
from nightkit.engine import Camera, Renderer
from nightkit.zraster import zrender

V = np.array
I = np.eye(3)
FLOOR_Y = 0.
SKY = (86, 83, 119)
AMBIENT = .42
GRIK_SPOT = (.32, .89, .39)
KNIGHT_SPOT = (-.29, 0., .96)
SKELETON_SPOT = (1.37, 0., -1.67)
SLIME_SPOT = (2.19, .39, -2.34)
BAT_SPOT = (2.22, 2.14, -2.65)
GOBLIN_SPOTS = ((-.92, 0., -1.76), (-1.69, 0., -2.51))
CAMPFIRE = (.02, 0., -3.96)
TENT = (-2.93, 0., -5.11)
TORCHES = ((-1.81, 1.37, -2.75), (2.86, 1.64, -3.73), (.32, 1.47, -6.12))
DUST_ORIGIN = (GRIK_SPOT[0], .052, GRIK_SPOT[2]-.05)
OPENING = ((-.29, .79, 3.05), (.016, 1.36, .27), 55.)
GRIK_CLOSE = ((.45, 1.69, 1.54), (.36, 1.64, .37), 50.)
SKELETON_CLOSE = ((.87, 1.12, .56), (1.40, 1.28, -1.94), 50.)
FLY_CLOSE = ((.39, 1.91, 1.38), (.32, 1.70, .46), 34.)
EAR_CLOSE = ((.36, 1.89, 1.37), (.27, 1.70, .47), 39.)
WIDE = ((.63, 1.48, 4.29), (.06, 1.19, -1.16), 55.)
CAMP_LIGHTS = (
    ((.26, 3.24, 2.39), (242, 231, 213), 1.36),
    ((2.91, 4.50, -1.48), (148, 181, 255), 2.04),
    ((-2.43, 2.66, .37), (199, 205, 253), .69),
    ((CAMPFIRE[0], .81, CAMPFIRE[2]), (255, 155, 75), .95),
    *((p, (252, 155, 73), .43) for p in TORCHES),
)
SOIL = ((95, 79, 68), (111, 90, 72), (116, 98, 75), (102, 84, 64))
GRASS = ((72, 96, 67), (88, 111, 70), (78, 106, 71), (110, 122, 72))
WOOD = (107, 74, 56)
STONE = ((99, 102, 107), (123, 117, 103), (93, 94, 105))
CANVAS = (163, 110, 69)


def _face(q, points, color, inside=None):
    f = hd.face(points, color, inside)
    if f is not None:
        q.append(f)


def _ground():
    q = []
    rows = []
    for iz in range(25):
        rows.append([(-12.+ix+.39*(fx.hsh(ix+37*iz, 6)-.5), 0.,
                      -19.+iz+.39*(fx.hsh(ix+37*iz, 8)-.5)) for ix in range(25)])
    for iz, (near, far) in enumerate(zip(rows, rows[1:])):
        for ix, (a, b) in enumerate(zip(near, near[1:])):
            c, d = far[ix+1], far[ix]
            center = (a[0]+c[0])/2
            green = abs(center + .29*a[2]) > 1.75 + .48*math.sin(a[2]*1.1)
            colors = GRASS if green else SOIL
            _face(q, (a, d, b), colors[(ix+iz*3)%4])
            _face(q, (b, d, c), colors[(ix+iz*3+1)%4])
    return q


def _log(a, b, radius):
    a, b = V(a), V(b)
    r = cast.bones.axis_frame(b-a)
    q = hd.limb(a, b, radius, radius*.93, WOOD, n=9, m=2,
                colfn=lambda i, j: hd.shade(WOOD, .76+.095*(j%5)))
    for center, sign in ((a, -1), (b, 1)):
        for i in range(3):
            pos = center+r[:, 2]*sign*(.002+i*.002)
            q += hd.decal(pos, r[:, 2]*sign, r[:, 1], radius*(1.67-i*.43),
                          radius*(1.67-i*.43), ((149, 110, 70), (125, 87, 59), (162, 125, 78))[i],
                          lift=0.)
    return q


def _tent():
    center = V(TENT)
    r = hd.Ry(.29)
    q = []
    def at(p):
        return center+r@V(p)
    # Two ridge-to-ground panels with folds and a shaded triangular opening.
    ridge = (0., 1.75, 1.23)
    for side in (-1, 1):
        eave = (side*1.20, .07, 1.29)
        for i in range(5):
            z = -1.27+i*.50
            fold = .045*math.sin(i*2.1)
            a, b = at((0., 1.75, z)), at((0., 1.75, z+.50))
            c, d = at((side*(1.20+fold), .07, z+.50)), at((side*1.20, .07, z))
            _face(q, (a, b, c), hd.shade(CANVAS, .79+.07*i+.06*side))
            _face(q, (a, c, d), hd.shade(CANVAS, .86+.065*i+.06*side))
        lip = (side*.27, .04, 1.33)
        fold = (side*.29, .94, 1.28)
        _face(q, (at(ridge), at(eave), at(lip), at(fold)), hd.shade(CANVAS, 1.13))
        q += hd.limb(at(ridge), at(eave), .022, .018, (206, 144, 88), n=5, m=1)
        q += hd.limb(at((side*.93, .37, 1.24)), at((side*1.57, .035, 1.67)),
                     .013, .009, (179, 147, 100), n=5, m=1)
        q += hd.bx(at((side*1.58, .038, 1.67)), r@hd.Rz(side*.28), (.028, .062, .030), WOOD)
    _face(q, (at((0., 1.73, -1.27)), at((-1.20, .05, -1.27)),
              at((1.20, .05, -1.27))), (98, 57, 52))
    _face(q, (at((0., 1.51, .85)), at((-.68, .026, .85)), at((.68, .026, .85))), (49, 41, 54))
    q += hd.limb(at((0., .03, 1.37)), at((0., 1.88, 1.25)), .034, .024, WOOD, n=6, m=1)
    return q


def _torch(p, phase):
    p = V(p)
    q = hd.limb((p[0], 0., p[2]), p, .045, .039, WOOD, n=7, m=1)
    q += hd.lathe(p-V((0., .125, 0.)), I, ((.046, 0.), (.058, .061), (.135, .129),
                                      (.118, .153), (.091, .112)), 8, (92, 76, 73), cap1=False)
    q += fx.flames(phase, tuple(p+V((0., .066, 0.))), w=.29, h=.40, n=4, seed=17)
    for i in range(4):
        a = i*1.81+phase
        q += fx.cube(p+V((.19*math.cos(a), .24+i*.092, .094*math.sin(a))),
                     .013-i*.001, (248, 158+i*10, 67), True)
    return q


@lru_cache(maxsize=8)
def _fires(phase):
    q = []
    c = V(CAMPFIRE)
    for i in range(10):
        a = math.tau*i/10
        p = c+V((.58*math.cos(a), .10, .55*math.sin(a)))
        q += hd.ellip(p, hd.Ry(a), (.223, .131, .145), 7, 4, STONE[i%3])
    for i in range(5):
        d = V((math.cos(i*1.41), .18, math.sin(i*1.41)))
        q += _log(c+V((0., .09+i*.019, 0.))-d*.43, c+V((0., .09+i*.019, 0.))+d*.43, .074)
    q += fx.flames(phase, tuple(c+V((0., .16, 0.))), w=.83, h=.87, n=6, seed=81)
    for i in range(8):
        a = i*2.40+phase*2.2
        q += fx.cube(c+V((.32*math.cos(a), .56+i*.064, .30*math.sin(a))),
                     .020-i*.001, (255, 169+i*6, 77), True)
    for i, p in enumerate(TORCHES):
        q += _torch(p, phase+i*.13)
    return q


def frozen_dust(center=DUST_ORIGIN, *, phase=.26):
    """Paused takeoff cloud, including the flecks hanging over the ground."""
    c = V(center)
    q = []
    spread = .14+.28*fx.sm(fx.seg(phase,0.,.88))
    for i in range(11):
        a = i*2.4
        size = .037+.066*fx.hsh(i,27)
        dist = fx.hsh(i,41)*spread
        p = c+V((dist*math.cos(a), .025+.18*fx.hsh(i,28), dist*math.sin(a)))
        q += hd.ellip(p,hd.Ry(a),(size,size*.55,size*.74),7,4,
                      (136+i*2,108+i*2,85+i))
    return q


@lru_cache(maxsize=1)
def _dressing():
    q = _ground()
    sky_bands = ((176,120,109),(141,102,115),(109,88,120),(84,79,119),
                 (67,67,107),(55,55,96))
    for i,(low,high) in enumerate(zip(sky_bands,sky_bands[1:])):
        for j in range(7):
            a = (i*7+j)*.79
            color = hd.mix(low,high,j/7)
            f = hd.bx((0.,a+.402,-23.),I,(33.,.407,.025),color,emit=True)
            for panel in f:
                panel["nobias"] = True
            q += f
    top = hd.face(((-55.,26.55,-23.),(55.,26.55,-23.),(55.,125.,-23.),(-55.,125.,-23.)),
                  sky_bands[-1],emit=True)
    top["nobias"] = True
    q.append(top)
    q += _tent()
    rng = np.random.default_rng(52)
    for iz, depth in enumerate((-5.8, -9., -13.3, -17.4)):
        for ix in range(-6, 7):
            x = ix*2.03 + rng.uniform(-.63, .63)
            if iz == 0 and abs(x) < 3.25:
                continue
            z = depth + rng.uniform(-.61, .57)
            h = rng.uniform(4.2, 6.8)
            tone = ((51, 74, 75), (53, 82, 76), (61, 83, 78), (68, 89, 83))[(ix+iz)%4]
            q += dragon_taxes.tree(x, z, h, col=tone, trunk=(75, 67, 72), seed=ix+17*iz)
    for i in range(88):
        x, z = rng.uniform(-8., 8.), rng.uniform(-11., 3.7)
        if abs(x + .27*z) < 1.25 and z > -3.4:
            continue
        origin = V((x, .004, z))
        for j in range(4):
            a = rng.uniform(-math.pi, math.pi)
            h, w = rng.uniform(.080, .285), rng.uniform(.015, .031)
            d = V((math.cos(a), 0., math.sin(a)))
            tip = origin+d*h*.50+V((0., h, 0.))
            ortho = np.cross(d, (0., 1., 0.))
            _face(q, (origin-ortho*w, origin+ortho*w, tip), GRASS[(i+j)%4])
    for i in range(63):
        x, z = rng.uniform(-6., 6.), rng.uniform(-8., 3.6)
        r = rng.uniform(.028, .086)
        q += hd.ellip((x, r*.21, z), hd.Ry(i*.76), (r, r*.37, r*.68),
                      6, 4, STONE[i%3])
    for a, b, size in (((-.98,.18,-3.46),(-1.89,.18,-3.86),.18),
                       ((1.30,.22,-4.74),(2.63,.22,-4.40),.22),
                       ((-3.21,.34,-2.81),(-4.41,.23,-3.56),.30)):
        q += _log(a, b, size)
    for x, z, roll in ((2.03,-1.01,.21), (-1.43,-1.13,-.28), (.79,-3.45,.33)):
        axis = hd.Rz(roll)@V((0., -1., 0.))
        q += hd.sword((x,.77,z), axis, (0.,0.,1.), length=.67)
    for x, z, s in ((2.95,-1.35,.40), (-2.65,-1.18,.29), (-2.33,1.90,.25), (1.74,2.37,.19)):
        q += hd.ellip((x,s*.27,z), hd.Ry(x), (s,s*.56,s*.75), 9, 5, STONE[0])
        for i in range(3):
            p = V((x + (i-1)*s*.44, .065, z+s*.6))
            q += hd.ellip(p, I, (.09, .084+.026*i, .088), 7, 4, GRASS[i])
    return q


def camp_environment(t=0., *, paused=True, freeze_time=.47, dust=True):
    """One face list. Lights, smoke embers, flames and grass are held for pause."""
    phase = freeze_time if paused else t
    fires = _fires(phase) if paused else _fires.__wrapped__(phase)
    return _dressing() + fires + (frozen_dust() if dust else [])


def camp_lights(*, brightness=1., extra=()):
    """Apply a scene brightness multiplier or add scene-specific lights."""
    return tuple((p, col, gain*max(0., brightness)) for p, col, gain in CAMP_LIGHTS) + tuple(extra)


def _goblin_pair(t, tension):
    wobble = tension*.018*math.sin(t*math.tau*6.3)
    for i, base in enumerate(GOBLIN_SPOTS):
        sign = 1-2*i
        p = dict(base=base, yaw=-.17-sign*.45, lean=.09+sign*wobble,
                 head=(-sign*.46, -.05, .13*sign), side=wobble*sign,
                 rh=(.29,.56+sign*wobble,.16), lh=(-.29,.58-sign*wobble,.17))
        other = V(GOBLIN_SPOTS[1-i])+V((0.,.98,0.))
        yield cast.background_goblin(p,t,tremble=tension,eyes_track=other,
                                     color=((91,140,126),(145,111,95))[i])


def _preview_scene(t, shot):
    tension = fx.sm(fx.seg(t, 3., 4.))
    if shot == "scratch":
        tension = .48
    p = cast.grik_pose(base=GRIK_SPOT, yaw=-.11, t=t,
                       tremble=tension*min(1.,.29+.030*t))
    if shot == "rest":
        p = cast.grik_pose("exhausted", base=(.32,.09,.39), t=t, yaw=-.11)
    arrival = fx.sm(fx.seg(t, 30.65, 31.05))
    ear = fx.sm(fx.seg(t, 11.15, 11.53))*(1-fx.sm(fx.seg(t, 12.1, 12.43)))
    controls = dict(sweat=.93, strain=.28+.69*tension, cheeks_puff=tension*.50+.49*arrival,
                    squint=.95*(1-abs(t-20.65)/.7) if abs(t-20.65)<.7 else 0.,
                    nose_twitch=arrival, sneeze=fx.seg(t, 38., 38.90) if shot=="sneeze" else 0.)
    p["panic"] = max(.17, arrival)
    p["ear_droop"]=.69*fx.sm(fx.seg(t, 23.5, 26.6))
    p["sweat_drop"]=fx.seg(t, 3., 3.49) if 3.<=t<3.51 else 0.
    def fly_target(solved):
        return cast.fly_position(solved, t, path=.47 if shot == "opening" else None,
                                 land=max(arrival,ear), perch="ear_l" if ear else "nose")
    grik = cast.grik(p, eyes_track=fly_target if shot != "rest" else None, **controls)
    target = fly_target(p)
    knight = cast.knight_pose(KNIGHT_SPOT, .02, eyes_track=target,
                               blink=.96*max(0.,1.-abs(t-1.38)/.09),
                               yawn=max(0.,1.-abs(t-24.05)/.59))
    arm = cast.grik_club(p["_rgrip"], p["_club_axis"]) if shot != "rest" else []
    fly = cast.fly(target, t, land=max(arrival,ear), yaw=.18)
    if shot == "rest":
        fly = []
    slate = [camp_environment(t, dust=shot!="rest"), grik, arm, fly, cast.knight(knight)]
    slate += [cast.skeleton(SKELETON_SPOT, -.11,
                            scratch=fx.seg(t, 7.8, 8.99), delete=fx.seg(t, 9., 9.83)),
              cast.slime(SLIME_SPOT,t,tremble=.20+.55*tension),
              cast.bat(BAT_SPOT,t,yaw=-.22,tremble=.24+.66*tension),
              *_goblin_pair(t, .24+.65*tension)]
    if shot == "camp":
        slate = slate[:1] + slate[5:]
    return slate, p, knight


STUDIES = (
    ("opening", 0.0, "01  Opening"),
    ("grip", 3.23, "02  Grip and sweat"),
    ("scratch", 8.34, "03  Nose scratch"),
    ("scratch", 9.42, "04  Deleted"),
    ("close", 11.76, "05  Ear perch"),
    ("wide", 24.05, "06  Camp and yawn"),
    ("close", 31.20, "07  Fly on nose"),
    ("sneeze", 38.48, "08  Part 2 sneeze"),
    ("rest", 2.30, "09  Part 2 exhausted"),
    ("camp", 0.0, "10  Frozen campground"),
)


def preview(shot, t, size=(270,480), *, side=False):
    """Render one isolated staging study. See the handoff for camera starting points."""
    layers, p, _ = _preview_scene(t,shot)
    front = {"opening": OPENING,"grip": GRIK_CLOSE,"scratch": SKELETON_CLOSE,
             "close": FLY_CLOSE,"wide": WIDE,"sneeze": FLY_CLOSE,
             "rest": ((.94,.76,1.42),(.30,.20,-.19),38.),
             "camp": ((.04,1.54,.72),(-.47,1.02,-4.24),62.)}
    a,b,fov = EAR_CLOSE if shot=="close" and 11.15<=t<12.43 else front[shot]
    if side:
        a = V(b) + hd.Ry(math.radians(57))@(V(a)-V(b))
    light = camp_lights()
    if shot in ("close", "sneeze"):
        light += ((p["_head"]+V((.54,.51,.76)),(251,226,197),.16),)
    return zrender(Renderer(*size, fog=SKY), Camera.look(a,b), layers,
                   lights=light, fov=fov, fog_start=3.5, fog_end=19.5, ambient=AMBIENT)[0]


def main():
    from PIL import Image, ImageDraw
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/pausefreeze"))
    parser.add_argument("--scale", type=int, choices=(1,2), default=1)
    parser.add_argument("--side", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    w,h = 270*args.scale,480*args.scale
    sheet = Image.new("RGB", (3*w,math.ceil(len(STUDIES)/3)*(h+22)), (29,28,39))
    d = ImageDraw.Draw(sheet)
    for i,(shot,t,label) in enumerate(STUDIES):
        im = preview(shot,t,(w,h),side=args.side)
        x,y=i%3*w,i//3*(h+22)
        sheet.paste(im,(x,y))
        d.text((x+8,y+h+4),label,fill=(246,233,200))
        im.save(args.out/f"{i+1:02d}_{shot}.png")
    sheet.save(args.out/"contact.png")


if __name__ == "__main__":
    main()

