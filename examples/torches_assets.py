"""Tibs assets for NightKit. Metres, Y up; character forward is local +Z.

From +Z, +X is screen-left. The rig right hand is local +X. Horizontal FOV.
Functions return zrender face lists. Character builders populate solved anchors
on the supplied pose dict, following the hd.human convention.
"""
import math

import numpy as np

from examples import boss_waits, boss_wanted
from nightkit import hands, hd

I = np.eye(3)
V = np.asarray
TIBS = {**boss_waits.GOB, "h": .90, "build": .77, "tunic": (120, 81, 61),
        "tunic2": (83, 54, 52), "pants": (66, 62, 76), "boots": (91, 66, 52),
        "belt": (72, 45, 42), "skirt": .088, "collar": (150, 108, 73)}
SKIN = TIBS["skin"]
IRON = (63, 77, 96)
EDGE = (116, 133, 145)
BRASS = (209, 151, 77)
HORN = (203, 175, 118)
POLE_TIP = np.array((0, 1.36, 0.0))
POLE_BUTT = np.array((0, -.24, 0.0))
POLE_RADIUS = .012
BOX_SIZE = np.array((.284, .153, .081))
NORMAL = np.array((0, 0, 1.0))
ACTIONS = ("run", "reach", "hop", "thumbs_up", "wipe", "panic", "spin",
           "collapse", "strike", "kneeling_point", "catch", "point_pole")
MANAGER_ACTIONS = ("wall_pose", "turn", "glare", "sigh", "throw", "point")


def _valid(faces):
    return [f for f in faces if f is not None]


def _smooth(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def _hand(p, side):
    return V(p["_" + side + "grip"] if "_" + side + "grip" in p else
             p["_" + side + "wrist"] + p["_" + side + "dir"] * .062 + p["_" + side + "palm"] * .019)


def _rotation(axis):
    y = hd.nz(V(axis, float))
    z, _ = hd.frame_for(y, NORMAL)
    return np.column_stack((np.cross(y, z), y, z))


def matchbox(center, rotation=I, *, scale=1.0, matches=3, slide=0.0):
    """Red sleeve with three printed matches. Return a visible open tray with slide > 0."""
    c, r = V(center, float), V(rotation)
    w, h, d = BOX_SIZE * scale * .5
    local = lambda p: c + r @ V(p, float)
    q = hd.bx(c, r, (w, h, d), (163, 59, 52))
    q += hd.bx(local((0, 0, d + .001 * scale)), r, (.86 * w, .79 * h, .0025 * scale), (217, 81, 54))
    q += hd.bx(local((0, -.66 * h, d + .004 * scale)), r, (.82 * w, .055 * h, .002 * scale), (240, 179, 81))
    q += hd.bx(local((w + .001, 0, 0)), r, (.002, .69 * h, .66 * d), (109, 74, 80))
    for i in range(3):
        x = (i - 1) * w * .42
        q += hd.bx(local((x, -.02 * h, d + .005 * scale)), r @ hd.Rz(-.22),
                   (.036 * w, .36 * h, .0015 * scale), (255, 225, 154))
        q += hd.bx(local((x + .075 * w, .35 * h, d + .006 * scale)), r,
                   (.072 * w, .10 * h, .002 * scale), (255, 198, 107))
    slide = float(np.clip(slide, 0, 1))
    if slide > 0:
        inner, outer = -w + .032 * scale, -w - .146 * scale * slide
        tray_width = inner - outer
        q += hd.bx(local(((inner + outer) * .5, 0, 0)), r, (tray_width * .5, .77 * h, .66 * d),
                   (169, 124, 87))
        for i in range(int(np.clip(matches, 0, 3))):
            x = outer + (.20 + .19 * i) * tray_width
            q += hd.bx(local((x, 0, .67 * d)), r, (.035 * w, .63 * h, .055 * d), (230, 186, 129))
            q += hd.bx(local((x, .56 * h, .70 * d)), r, (.059 * w, .11 * h, .085 * d), (173, 67, 50))
    return q


def flame_tongues(t, center, *, width, height, power=1., count=5, seed=0):
    """Tapered PS1 fire with a warm shell and a bright narrow core."""
    if power <= .015:
        return []
    c = V(center, float)
    q = []
    for i in range(count):
        spin = i * 2.39996 + .13 * seed
        phase = t * (8.1 + .53 * i) + 1.37 * i + .31 * seed
        scale = (.70 + .19 * math.sin(phase) + .16 * math.cos(2.1 * phase)) * power
        radial = width * .45 * math.sqrt(i / max(1, count - 1))
        foot = c + (radial * math.cos(spin), .02 * height * (i % 3), radial * math.sin(spin))
        bend = width * (.13 * math.cos(phase + spin))
        radius = width * (.18 + .011 * (i % 5)) * (min(1.26, .80 + .32 * power))
        for j, (r, high, base, colors) in enumerate((
                (radius, height * scale, foot, ((221, 97, 56), (255, 146, 64), (255, 168, 72))),
                (radius * .39, height * scale * .61, foot + (bend * .39, .010, radius * .25),
                 ((255, 181, 86), (255, 223, 139), (255, 234, 178))))):
            mesh = hd.lathe(base, hd.Rz(bend * 2.2 + .15 * math.sin(phase)) @ hd.Rx(.14 * math.cos(spin)),
                            ((r * .75, 0), (r, .23 * high), (.67 * r, .52 * high),
                             (.27 * r, .78 * high), (.0015, high)),
                            6, colors[0], colfn=lambda k, u: colors[(k + u + j) % 3])
            for f in mesh:
                f["emit"] = f["nobias"] = True
            q += mesh
    return q


def lighter_pole(grip, rotation, *, flame=1.0, t=0.0):
    """Wooden 1.60 m pole. Local +Y points to the lighting wick."""
    g, r = V(grip, float), V(rotation)
    p = lambda v: g + r @ V(v)
    q = hd.limb(p(POLE_BUTT), p((0, 1.26, 0)), .017, .014, (141, 86, 53), n=8, m=1)
    q += hd.limb(p((0, -.075, 0)), p((0, .092, 0)), POLE_RADIUS, POLE_RADIUS,
                 (102, 65, 60), n=8, m=1)
    for i in range(5):
        y = -.082 + .040 * i
        q += hd.limb(p((0, y, 0)), p((0, y + .009, 0)), .019, .019, (173, 132, 90), n=7, m=1)
    q += hd.lathe(p((0, 1.235, 0)), r, ((.019, 0), (.033, .035), (.045, .058),
                                      (.027, .092), (.021, .104)), 8, IRON)
    q += hd.bx(p((0, 1.356, 0)), r, (.029, .023, .024), (65, 50, 47))
    if flame > .015:
        tip = p(POLE_TIP)
        q += flame_tongues(t, tip + (0, .019, 0), width=.079, height=.20, power=flame, count=4, seed=271)
    return _valid(q)


def pole_anchors(grip, rotation):
    grip, r = V(grip, float), V(rotation)
    return {"grip": grip, "axis": r[:, 1], "tip": grip + r @ POLE_TIP,
            "butt": grip + r @ POLE_BUTT}


def strike_match(contact, direction, *, flame=0.0, t=0.0):
    """Single oversize match, direction along the stick from fingers toward head."""
    c, d = V(contact, float), hd.nz(V(direction, float))
    q = hd.limb(c - d * .068, c + d * .082, .007, .007, (219, 168, 111), n=5, m=1)
    tip = c + d * .088
    q += hd.ellip(tip, _rotation(d), (.012, .019, .011), 7, 4, (183, 75, 53))
    q += flame_tongues(t, tip + (0, .009, 0), width=.046, height=.102, power=flame, count=3, seed=272)
    return _valid(q)


def _helmet(p, badge=True):
    head, r = p["_head"], p["_RH"]
    o = head + r @ V((0, .056, -.008))
    q = hd.ellip(o, r, (.082, .078, .076), 12, 6, IRON, v1=math.pi * .54,
                 colfn=lambda i, j, _: EDGE if j % 6 == 0 else IRON)
    q += hd.lathe(o, r, ((.080, -.014), (.091, -.005), (.086, .006)), 12, EDGE)
    if badge:
        q += hd.bx(head + r @ V((0, .073, .073)), r, (.018, .022, .010), BRASS)
    for side in (-1, 1):
        points = (o + r @ V((side * .051, .049, -.011)), o + r @ V((side * .091, .091, -.026)),
                  o + r @ V((side * .113, .148, -.035)), o + r @ V((side * .102, .183, -.037)))
        for i, (a, b) in enumerate(zip(points, points[1:])):
            q += hd.limb(a, b, (.026, .019, .011)[i], (.019, .011, .001)[i],
                         HORN if i else BRASS, n=7, m=1)
    return q


def tibs(pose, *, belt_box=True, sweat=0.0, t=0.0):
    """Solve and dress Tibs. Belt and helmet are attached to the actual body matrices."""
    p = pose
    p.setdefault("head_scale", 1.38)
    p.setdefault("rfingers", hands.pose("grip", r=POLE_RADIUS))
    p.setdefault("lfingers", "relaxed")
    q = hd.human(TIBS, p)
    head, r = p["_head"], p["_RH"]
    for side in (-1, 1):
        root = head + r @ V((side * .049, .025, -.011))
        bottom = head + r @ V((side * .057, -.024, .003))
        tip = head + r @ V((side * .156, .041, -.047))
        mid = .5 * (root + tip) + r @ V((0, 0, .017))
        q += [hd.face((root, bottom, mid), SKIN), hd.face((bottom, tip, mid), hd.shade(SKIN, .80)),
              hd.face((tip, root, mid), hd.shade(SKIN, 1.08))]
    q += hd.limb(head + r @ V((0, -.004, .054)), head + r @ V((0, -.020, .096)),
                 .015, .006, hd.shade(SKIN, .95), n=7, m=1)
    q += _helmet(p)
    chest, cr = p["_chest"], p["_RW"]
    for side in (-1, 1):
        start = chest + cr @ V((side * .084, .028, .084))
        end = chest + cr @ V((side * .049, -.139, .087))
        q += hd.limb(start, end, .013, .011, (168, 113, 69), n=6, m=1)
        q += hd.bx(end, cr, (.020, .015, .013), BRASS)
    anchors = tibs_anchors(p)
    p["_matchbox"] = anchors["matchbox"]
    if belt_box:
        p_box, box_r = anchors["matchbox"]
        belt = p["_pel"] + p["_RP"] @ V((-.075, -.025, .091))
        q += hd.limb(belt, p_box, .018, .018, (95, 55, 45), n=6, m=1)
        q += matchbox(p_box, box_r, scale=.77)
    if sweat > 0:
        for i in range(3):
            u = (t * 2.9 + i * .31) % 1
            p_drop = head + r @ V((.053 + .17 * u, .036 + .12 * u - .21 * u * u, .044 + .038 * u))
            size = .014 * sweat * (1 - .62 * u)
            q += hd.ellip(p_drop, r, (size, size * 1.45, size), 6, 3, (133, 191, 188))
    return _valid(q)


def tibs_anchors(pose, pole_axis=None):
    """Read solved hands; optional world pole axis returns a rotation and wick tip."""
    p = pose
    box_r = p["_RP"] @ hd.Rz(-.17)
    box = p["_pel"] + p["_RP"] @ V((-.085, -.037, .142))
    r, l = _hand(p, "r"), _hand(p, "l")
    result = {"right_grip": r, "left_grip": l, "right_axis": p["_rdir"],
              "left_axis": p["_ldir"], "helmet": (p["_head"], p["_RH"]), "matchbox": (box, box_r)}
    if pole_axis is not None:
        rotation = _rotation(pole_axis)
        result.update(rotation=rotation, **pole_anchors(r, rotation))
    return result


def tibs_pose(base, yaw, action="run", *, t=0.0, progress=0.0):
    """Pose samples for the v2 beats. For a moving shot, supply the moving base."""
    if action not in ACTIONS:
        raise ValueError(action)
    u = _smooth(progress)
    p = dict(base=V(base, float), yaw=yaw, eyes="open", mouth="o", head_scale=1.38,
             rf=(.13, .046, .036), lf=(-.13, .046, -.026),
             rh=(.245, .57, .177), lh=(-.24, .53, .154),
             rpalm=(-.65, .30, .72), lpalm=(.64, .47, .67),
             rpole=(1., -.48, -.21), lpole=(-1., -.48, -.18))
    if action == "run":
        phase = t * 16.3
        step, wave = math.sin(phase), math.cos(phase)
        p.update(lean=.24, pel=(0, .025 + abs(wave) * .014, .0),
                 rh=(.235, .55 + .038 * step, .169),
                 lh=(-.23, .53, .142 + .078 * wave),
                 rf=(.135, .047 + .083 * max(0, step), .19 * wave),
                 lf=(-.135, .047 + .083 * max(0, -step), -.19 * wave), head=(.03, .13, .035 * step))
    elif action in ("reach", "hop"):
        spring = max(0, math.sin(math.pi * float(np.clip(progress, 0, 1))))
        p["base"] = p["base"] + (0, .19 * spring if action == "hop" else 0, 0)
        p.update(rh=(.218, .79 + .031 * spring, .12), lh=(-.25, .53, .133),
                 rf=(.125, .064, .050), lf=(-.124, .063, -.039),
                 lean=.08, head=(-.14, .42, .10))
    elif action in ("collapse", "kneeling_point", "strike"):
        p.update(crouch=.169 * (u if action == "collapse" else 1),
                 rf=(.187, .049, .105), lf=(-.18, .048, -.065),
                 rh=(.228, .40, .158), lh=(-.229, .39, .131),
                 lean=.16, head=(.06, .16, .14))
        if action == "kneeling_point":
            p.update(lh=(-.247, .503 + .012 * math.sin(27 * t), .230), lfingers="point")
        if action == "strike":
            shake = .009 * math.sin(49 * t)
            p.update(rh=(.13, .442 + shake, .207), lh=(-.128, .421, .208),
                     rfingers="pinch", lfingers="open", head=(0, -.40, -.05))
    elif action == "thumbs_up":
        p.update(lh=(-.238, .704, .195), lfingers="thumbs_up", mouth="smile", head=(.17, .13, -.09))
    elif action == "wipe":
        p.update(lh=(-.158 + .023 * u, .855, .070 + .018 * u), lfingers="open",
                 head=(-.31, .21, .14), eyes="squint")
    elif action == "panic":
        p.update(lh=(-.25, .79 + .025 * math.sin(20 * t), .097), lfingers="wave", lean=-.10, brow=-.66)
    elif action == "spin":
        p.update(yaw=yaw + math.tau * u, side=.17 * math.sin(math.pi * u),
                 rf=(.135, .052, .10), lf=(-.135, .093, -.09), lfingers="spread")
    elif action == "catch":
        p.update(lh=(-.223, .66 + .075 * u, .224), lfingers="open", head=(-.12, .31, -.12))
    elif action == "point_pole":
        p.update(rh=(.235, .668, .209), lfingers="point", head=(.03, -.07, -.12))
    p["rgrip"] = .86
    return p


def manager_pose(base, yaw, action="wall_pose", *, progress=0.0):
    """Reusable v2 manager poses; yaw points toward the wall in wall_pose."""
    if action not in MANAGER_ACTIONS:
        raise ValueError(action)
    u = _smooth(progress)
    p = dict(base=base, yaw=yaw, eyes="open", mouth="neutral",
             rh=(.46, 1.36, .25), lh=(-.47, 1.39, .29),
             rpole=(1, -.52, -.34), lpole=(-1, -.54, -.34),
             rfingers="claw", lfingers="claw", head=(0, .12, .08))
    if action == "wall_pose":
        p.update(rh=(.52, 1.82, .25), lh=(-.52, 1.68, .30), lean=-.12)
    elif action == "turn":
        p.update(yaw=yaw + math.pi * u, head=(.24 * (1 - u), .055, -.12))
    elif action == "glare":
        p.update(head=(-.19, -.19, .07), brow=-.62, mouth="frown", lean=.12)
    elif action == "sigh":
        p.update(lean=.18 * u, head=(0, -.28 * u, .11), mouth="o", eyes="squint")
    elif action == "throw":
        p.update(rh=(.56 - .13 * u, 1.49 + .37 * u, -.08 + .56 * u), rfingers="open" if u > .57 else "grip")
    elif action == "point":
        p.update(rh=(.48, 1.58, .53), rfingers="point", head=(.16, -.16, .01))
    return p


def manager(pose, *, eyes=0.0, dark=False, t=0.0):
    """Reuse the horned boss. dark=True swaps the model for two search eyes."""
    mesh = boss_wanted.boss(pose)
    eye_points = manager_anchors(pose)["eyes"]
    pose["_throw_hand"] = _hand(pose, "r")
    q = [] if dark else mesh
    if eyes > 0:
        scan = (.038 if dark else .010) * math.sin(t * 3.4) + .020 * math.sin(t * 7.1)
        r = pose["_RH"]
        tint = hd.mix((105, 41, 57), (255, 92, 77), float(np.clip(eyes, 0, 1)))
        for pos in eye_points:
            x = pos + r @ V((scan, .004 * math.sin(t * 5.8), .002))
            q += hd.bx(x, r, (.037 if dark else .025, .016 if dark else .008, .005), tint, emit=True)
            q += hd.bx(x + r @ V((.008, 0, .006)), r, (.012 if dark else .007, .010 if dark else .006, .003), (255, 163, 103), emit=True)
    return _valid(q)


def manager_anchors(pose):
    head, r, k = pose["_head"], pose["_RH"], pose["_hk"]
    return {"throw_hand": _hand(pose, "r"), "point_hand": _hand(pose, "r"),
            "eyes": tuple(head + r @ V((sd * .059 * k, .014 * k, .108 * k)) for sd in (-1, 1))}


def horn_shadow(pose, light, plane, normal):
    """Hard horn silhouette cast from the actual helmet onto the target wall."""
    source, origin, n = V(light, float), V(plane, float), hd.nz(V(normal, float))
    numer = float((origin - source) @ n)
    raster = []
    # Include a filled head core so the eye holes from the rig don't speckle the wall.
    head, facing = pose["_head"], pose["_RH"]
    silhouette = _helmet(pose, badge=False) + hd.ellip(head, facing, (.077, .087, .068), 10, 5, IRON)
    for face in silhouette:
        rays = V(face["p"], float) - source
        denom = rays @ n
        if np.any(np.abs(denom) < 1e-5):
            continue
        distance = numer / denom
        if np.any(distance <= 1.0) or np.any(distance > 18.0):
            continue
        points = source + rays * distance[:, None] + n * .039
        raster.append(hd.face(points, (30, 31, 49), emit=True, closed=False))
    return _valid(raster)

