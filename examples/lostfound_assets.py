"""Procedural Lost and Found props in metres, +Y up.

A carried blade's origin is the grip centre, its local +Y points to the tip,
local +Z is its display face. Rotations are 3x3 local-to-world matrices.
Pile constants are local offsets; pile_anchors converts them to world points.
"""

from functools import lru_cache
import math

import numpy as np

from examples import dragon_taxes as series
from examples import quest_egg_assets as quest
from nightkit import fx, hd
from nightkit.engine import transform

I = np.eye(3)
GOLD = (225, 155, 60)
BRIGHT = (250, 197, 93)
BRONZE = (145, 82, 39)
LEATHER = (96, 54, 57)
BLUE = (53, 93, 154)
LEGEND_TIP = (0.0, 1.135, 0.0)
OLD_TIP = (0.0, .86, 0.0)
STICK_TIP = (.008, .455, 0.0)
PILE_TOP = (-.13, 1.58, .04)
PILE_PICKS = {"shield": (-.46, .99, .71), "shield_second": (.51, .85, .70),
              "helmet": (.47, 1.00, .55), "stick": (-.30, .53, .99)}
_PICK_ANGLES = {
    "shield": (-.13, -.22, .17), "shield_second": (.25, -.12, -.37),
    "helmet": (.10, .31, -.29), "stick": (-.16, .36, .60),
}


def _v(point):
    return np.asarray(point, dtype=float)


def _place(faces, center, rotation=I, scale=1.0):
    origin = _v(center)
    return transform([q.copy() for q in faces],
                     lambda p: tuple(origin + rotation @ (_v(p) * scale)))


def _face(pts, col, *, emit=False):
    q = hd.face(pts, col, emit=emit)
    if q is not None and emit:
        q["nobias"] = True
    return q


def _diamond_core(profile, colors):
    rings = [[(-width, y, 0), (0, y, depth), (width, y, 0), (0, y, -depth)]
             for y, width, depth in profile]
    return hd.rings_mesh(rings, colors[0], colfn=lambda i, j: colors[(i + j) % len(colors)])


def _guard(segments, colors):
    faces = []
    for side in (-1, 1):
        for i, (x, y, width, height) in enumerate(segments):
            faces += hd.bx((x * side, y, 0), hd.Rz(-side * (.38 + .12 * i)),
                           (width, height, .043 - .006 * i), colors[i % len(colors)])
    return faces


def sword_anchors(grip, rotation, *, kind="legend"):
    tips = {"legend": LEGEND_TIP, "old": OLD_TIP, "stick": STICK_TIP}
    tip = _v(tips[kind])
    origin = _v(grip)
    return {"grip": tuple(origin), "axis": tuple(rotation[:, 1]), "tip": tuple(origin + rotation @ tip),
            "blade_center": tuple(origin + rotation @ (tip * .60)),
            "face_normal": tuple(rotation[:, 2])}


@lru_cache(maxsize=1)
def _legend_mesh():
    colors = ((92, 59, 165), (142, 96, 216), (189, 139, 242), (110, 74, 187))
    blade = _diamond_core(((.15, .064, .034), (.33, .086, .045), (.91, .057, .035),
                           (1.057, .037, .027), (1.135, .001, .001)), colors)
    blade += _guard(((.063, .127, .053, .032), (.129, .156, .039, .025),
                     (.171, .199, .024, .038)), (BRONZE, GOLD, BRIGHT))
    blade += hd.bx((0, .135, 0), hd.Rz(math.pi / 4), (.059, .059, .054), GOLD)
    for sign in (-1, 1):
        blade += hd.bx((0, .139, sign * .057), hd.Rz(math.pi / 4),
                       (.028, .032, .016), (126, 79, 202), emit=True)
        for i in range(4):
            y = .34 + .151 * i
            blade.append(_face(((-.061 + .005 * i, y, sign * .010),
                                (0, y + .057, sign * .045),
                                (.043 - .004 * i, y + .029, sign * .014),
                                (0, y + .061, sign * .044)),
                               (246, 200, 127) if i % 2 == 0 else (205, 164, 255), emit=True))
    blade += hd.limb((0, -.106, 0), (0, .118, 0), .024, .025, LEATHER, n=8, m=1)
    for i in range(6):
        c = (0, -.092 + .036 * i, 0)
        blade += hd.limb(c, (0, c[1] + .009, 0), .028, .028,
                         GOLD if i in (0, 5) else (148, 83, 77), n=7, m=1)
    blade += hd.ellip((0, -.136, 0), I, (.048, .033, .038), 8, 4, GOLD)
    blade += hd.bx((0, -.139, .037), hd.Rz(math.pi / 4), (.020, .023, .009), (176, 113, 240), emit=True)
    return [q for q in blade if q is not None]


def legend_sword(grip, rotation, *, glow=0.0, t=0.0):
    """Crystal sword with separate, controllable emissive rays for reveal poses."""
    q = _place(_legend_mesh(), grip, rotation)
    g = min(1., max(0., float(glow)))
    if g > .018:
        origin = _v(grip)
        for i in range(8):
            phase = (t * .77 + i * .317) % 1.0
            side = -1 if i % 2 else 1
            cy = .24 + (i * .191) % .80
            x = side * (.086 + (.02 + .21 * phase) * g)
            span = (.072 + .14 * phase) * g
            c = hd.mix((126, 111, 175), (255, 225, 157), g * (1 - .56 * phase))
            pts = ((x, cy, .048), (x + side * span, cy + .048, .048),
                   (x, cy + .015, .048), (x - side * .018 * g, cy + .006, .048))
            face = _face([origin + rotation @ _v(p) for p in pts], c, emit=True)
            if face is not None:
                q.append(face)
    return q


@lru_cache(maxsize=1)
def _old_mesh():
    faces = _diamond_core(((.09, .049, .013), (.29, .058, .019),
                           (.70, .028, .014), (.86, .001, .001)),
                          ((135, 153, 169), (184, 193, 199), (154, 168, 180)))
    faces += hd.bx((0, .102, 0), I, (.113, .019, .040), (161, 123, 68))
    faces += hd.limb((0, -.096, 0), (0, .082, 0), .023, .024, (92, 60, 51), n=7, m=1)
    for y in (-.075, -.035, .005, .047):
        faces += hd.limb((0, y, 0), (0, y + .009, 0), .026, .026, (139, 93, 65), n=6, m=1)
    faces += hd.ellip((0, -.117, 0), I, (.035, .027, .030), 7, 4, (137, 118, 88))
    return faces


def old_sword(grip, rotation):
    return _place(_old_mesh(), grip, rotation)


@lru_cache(maxsize=1)
def _stick_mesh():
    faces = _diamond_core(((.061, .052, .017), (.22, .044, .014),
                           (.393, .029, .016), (.455, .002, .002)),
                          ((175, 118, 67), (201, 147, 85), (147, 97, 60)))
    faces += hd.bx((0, .070, 0), hd.Rz(-.10), (.069, .016, .024), (139, 89, 54))
    faces += hd.bx((0, -.014, 0), hd.Rz(.04), (.027, .077, .021), (190, 135, 77))
    for sx in (-1, 1):
        star = []
        for i in range(10):
            angle = math.pi / 2 + i * math.tau / 10
            rad = .020 if i % 2 == 0 else .0085
            star.append((rad * math.cos(angle), .021 + rad * math.sin(angle), sx * .023))
        center = (0, .021, sx * .023)
        for i in range(10):
            faces.append(_face((center, star[i], star[(i + 1) % 10]), (113, 75, 52)))
    return [q for q in faces if q is not None]


def tutorial_stick(grip, rotation):
    return _place(_stick_mesh(), grip, rotation)


@lru_cache(maxsize=1)
def _helmet_mesh():
    return series.knight_helmet({"_head": np.zeros(3), "_RH": I})


def loose_helmet(center, rotation):
    """Same steel helmet and blue crest used by the series knight; centre is the rig head."""
    return _place(_helmet_mesh(), center, rotation)


@lru_cache(maxsize=1)
def _shield_mesh():
    border = ((-.35, .34), (-.24, .43), (.24, .43), (.35, .34),
              (.32, -.19), (0, -.49), (-.32, -.19))
    boards = [[(x * scale, y * scale, depth) for x, y in border]
              for scale, depth in ((.983, -.021), (.984, -.003))]
    return hd.rings_mesh(boards, (102, 70, 49)) + quest.shield((0, 0, 0), I)


def pile_shield(center, rotation):
    """Series star crest, with a wooden back so the shield can flip in hand."""
    return _place(_shield_mesh(), center, rotation)


def pile_pick_pose(center, name, scale=1.0):
    yaw, tilt, roll = _PICK_ANGLES[name]
    return tuple(_v(center) + scale * _v(PILE_PICKS[name])), hd.Ry(yaw) @ hd.Rx(tilt) @ hd.Rz(roll)


def pile_anchors(center, scale=1.0):
    origin = _v(center)
    return {"top": tuple(origin + scale * _v(PILE_TOP)),
            **{name: tuple(origin + scale * _v(p)) for name, p in PILE_PICKS.items()}}


# Radial bands define the metal rubble surface and the visible coin positions.
_HEAP_RADII = (0, .12, .28, .46, .59, .72, .86, 1.00, 1.13, 1.25, 1.39)
_HEAP_HEIGHTS = (1.54, 1.51, 1.39, 1.14, .94, .76, .61, .43, .24, .13, .013)


def _heap_width(angle):
    return 1.0 + .10 * math.cos(3 * angle + .6) + .038 * math.sin(7 * angle)


def _heap_y(r, angle):
    y = float(np.interp(r, _HEAP_RADII, _HEAP_HEIGHTS))
    ripple = .062 * math.sin(13 * angle + 16 * r) + .037 * math.cos(7 * angle - 39 * r)
    return max(.012, y + ripple * math.sin(math.pi * min(1.0, r / 1.39)))


@lru_cache(maxsize=1)
def _pile_base():
    rings = []
    for r in reversed(_HEAP_RADII[1:]):
        points = []
        for i in range(32):
            angle = math.tau * i / 32
            x, z = (r * _heap_width(angle) * v for v in (math.cos(angle), math.sin(angle)))
            points.append((x, _heap_y(r, angle), z))
        rings.append(points)
    tones = ((120, 81, 41), (163, 110, 48), (134, 97, 55), (173, 127, 59),
             (115, 83, 53), (184, 132, 47), (148, 105, 65))
    q = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            q += [_face((a[j], b[j], b[k]), tones[(i * 19 + j * 11) % len(tones)]),
                  _face((a[j], b[k], a[k]), tones[(i * 13 + j * 7 + 2) % len(tones)])]
    q += [_face((rings[-1][j], (0, 1.54, 0), rings[-1][(j + 1) % 32]), tones[j % len(tones)])
          for j in range(32)]
    return [f for f in q if f is not None]


def _oddments(center):
    q = []
    teapot = _v((-.58, .35, .81))
    q += hd.lathe(teapot, I, ((.09, 0), (.13, .06), (.147, .16), (.105, .22), (.061, .243)),
                  9, (143, 161, 151))
    q += hd.limb(teapot + (.094, .123, 0), teapot + (.249, .241, .019), .040, .024,
                 (151, 163, 151), n=6, m=1)
    q += hd.limb(teapot + (-.117, .111, 0), teapot + (-.181, .203, 0), .025, .021,
                 (135, 150, 148), n=5, m=1)
    crown_base = _v((.24, 1.17, .24))
    q += hd.lathe(crown_base, I, ((.116, 0), (.145, .034), (.147, .082), (.123, .091)),
                  9, GOLD, cap1=False)
    for i in range(5):
        angle = math.tau * i / 5
        p = crown_base + (.135 * math.cos(angle), .113, .135 * math.sin(angle))
        q += hd.bx(p, hd.Ry(-angle), (.031, .065, .021), BRIGHT)
        q += hd.ellip(p + (0, .060, 0), I, (.020, .026, .020), 6, 4, (195, 90, 90))
    r = hd.Ry(.42) @ hd.Rz(-.59)
    boot = _v((.83, .27, .48))
    q += hd.bx(boot + r @ _v((0, .026, .057)), r, (.083, .044, .135), (83, 63, 48))
    q += hd.ellip(boot + r @ _v((0, .067, .109)), r, (.086, .071, .091), 7, 4, (124, 83, 57))
    q += hd.lathe(boot, r, ((.067, .039), (.077, .14), (.077, .193), (.060, .218)), 8,
                 (113, 76, 55), cap1=False)
    lute = _v((-.24, .38, 1.06))
    r = hd.Rx(-.68) @ hd.Rz(-.50)
    q += hd.ellip(lute, r, (.11, .17, .071), 9, 5, (169, 110, 55))
    q += hd.bx(lute + r @ _v((0, .242, 0)), r, (.026, .143, .019), (153, 88, 49))
    q += hd.bx(lute + r @ _v((0, .051, .073)), r, (.030, .028, .011), (79, 48, 36))
    for x in (-.015, 0, .015):
        q += hd.limb(lute + r @ _v((x, -.09, .063)), lute + r @ _v((x, .36, .028)),
                     .003, .002, (219, 184, 123), n=4, m=1)
    mug = _v((.57, .08, 1.16))
    q += hd.lathe(mug, I, ((.062, 0), (.082, .035), (.086, .114), (.073, .118), (.068, .039)),
                  8, (177, 120, 80), cap1=False)
    q += hd.limb(mug + (.070, .098, 0), mug + (.130, .078, 0), .014, .014, BRONZE, n=5, m=1)
    q += hd.limb(mug + (.130, .078, 0), mug + (.110, .036, 0), .014, .014, BRONZE, n=5, m=1)
    return _place(q, center)


@lru_cache(maxsize=18)
def _pile_detail(seed, dense):
    rng = np.random.default_rng(seed)
    q = []
    for i in range(155 if dense else 62):
        ang = float(rng.uniform(0, math.tau))
        r = float(rng.uniform(.18, 1.39))
        rr = r * _heap_width(ang)
        y = _heap_y(r, ang)
        size = float(rng.uniform(.82, 1.92))
        # Point the coin normals up and out along the slope. Their back edges
        # sit in the rubble instead of tracing a separate floating cone.
        rotation = hd.Ry(-ang) @ hd.Rz(-float(rng.uniform(.42, 1.04)))
        q += series.coin((rr * math.cos(ang), y + .014, rr * math.sin(ang)), rotation,
                         s=size, col=(200 + 7 * (i % 4), 122 + 12 * (i % 4), 45 + 9 * (i % 4)))
    if dense:
        for i, (x, y, z) in enumerate(((-.48, .10, 1.18), (.61, .19, 1.06), (.15, .48, .96),
                                       (.77, .56, .60), (.39, .82, .55), (-.31, .72, .65))):
            for j in range(17):
                angle = j * 2.399 + i
                radius = (.08 + .115 * (j % 5) / 4) * (1.0 + .14 * (i % 3))
                cx, cz = x + radius * math.cos(angle), z + radius * math.sin(angle)
                th = math.atan2(cz, cx)
                floor = _heap_y(math.hypot(cx, cz) / _heap_width(th), th)
                for layer in range(j % 3 + 1):
                    q += series.coin((cx, max(y - .08, floor) + .014 + .015 * layer, cz),
                                     hd.Rz(-.25 + .32 * math.sin(j + i)) @ hd.Rx(-.41),
                                     s=1.49 + .18 * (j % 4), col=(218, 153 + 9 * (j % 4), 63))
    for i, (x, y, z, yaw, roll) in enumerate((
        (-.91, .56, .33, -.37, -.26), (.97, .50, .14, .68, -.42), (-.72, .72, -.42, -1.93, .43),
        (.52, .88, -.47, 2.55, -.28), (-.16, 1.21, .43, -.39, .49), (.18, .61, -.88, 2.90, -.31),
    )):
        if not dense and i in (2, 5):
            continue
        q += _place(_shield_mesh(), (x, y, z), hd.Ry(yaw) @ hd.Rx(-.42) @ hd.Rz(roll), .84 + .05 * (i % 3))
    for i, (x, y, z) in enumerate(((-.99, .29, .58), (.77, .43, .55), (.02, 1.32, .42),
                                   (-.33, 1.16, -.36), (.62, .83, -.39), (.90, .41, -.32),
                                   (-.70, .68, .50), (-.02, .38, -.87))):
        if not dense and i in (3, 5, 7):
            continue
        q += loose_helmet((x, y, z), hd.Ry(i * 1.19) @ hd.Rz((i % 3 - 1) * .54))
    for i, p in enumerate(((-.67, .35, -.41), (.56, .72, -.09), (-.23, .21, .99), (.45, .48, -.64))):
        q += old_sword(p, hd.Ry(i * 1.45) @ hd.Rz((i - 1.5) * .62) @ hd.Rx(.28 * i))
    if dense:
        q += _oddments((0, 0, 0))
    return q


def loot_pile(center, *, seed, scale=1.0, taken=(), dense=True):
    """Heap with removable near-side pickups. taken contains names from PILE_PICKS."""
    if scale <= 0:
        raise ValueError("Loot pile scale must be positive.")
    q = _place(_pile_base(), center, scale=scale)
    q += _place(_pile_detail(int(seed), dense), center, scale=scale)
    models = {"shield": _shield_mesh, "shield_second": _shield_mesh,
              "helmet": _helmet_mesh, "stick": _stick_mesh}
    names = PILE_PICKS if dense else ("shield", "helmet")
    for name in names:
        if name not in taken:
            anchor, rotation = pile_pick_pose(center, name, scale)
            q += _place(models[name](), anchor, rotation, scale)
    return q


def river_weed(attach, rotation, *, t=0.0):
    """Short forked waterweed on a helmet rim. Local -Y hangs and +Z clears the rim."""
    origin = _v(attach)
    q = []
    for j, (reach, hang, width) in enumerate(((-.042, .155, .019), (.031, .110, .014),
                                             (-.050, .083, .010))):
        centers, rims = [], []
        for i in range(7):
            u = i / 6
            flutter = math.sin(t * 6.1 + j * 1.7 - 2.1 * u)
            x = reach * u + .017 * u * u * flutter
            y = -hang * u + .025 * math.sin(math.pi * u)
            z = .043 * (1 - math.exp(-6 * u)) + .024 * u + .009 * u * flutter
            spread = width * (.19 + .81 * math.sin(math.pi * u)) * (1 - .8 * u ** 7)
            centers.append(origin + rotation @ _v((x, y, z + .005 * math.sin(math.pi * u))))
            rims.append(tuple(origin + rotation @ _v((x + side * spread, y, z - side * .003 * u))
                              for side in (-1, 1)))
        for i, (a, b) in enumerate(zip(centers, centers[1:])):
            for side, col in enumerate(((61, 108, 59), (108, 157, 76))):
                ca, cb = rims[i][side], rims[i + 1][side]
                shade = hd.shade(col, 1.07 - .044 * i + .048 * j)
                q.extend((_face((a, ca, cb), shade), _face((a, cb, b), shade)))
        if j == 0:
            phase = (t * 1.72) % 1
            size = .002 + .004 * math.sin(math.pi * phase)
            pos = centers[-1] + (0, -.075 * phase ** 2, 0)
            q += hd.ellip(pos, I, (size, 1.42 * size, size), 5, 3,
                          (157, 209, 198), closed=False)
    return [f for f in q if f is not None]


def helmet_weed(pose, *, t=0.0):
    """Attach trimmed waterweed to the outer cheek rim of the solved series knight."""
    head, orientation = pose["_head"], pose["_RH"]
    anchor = head + orientation @ _v((-.111, .045, .068))
    # Twist with the helmet at its root, with the tip pitched away from the
    # visor and an outward swing beyond the cheek guard.
    rotation = orientation @ hd.Ry(-.68) @ hd.Rz(-.41 + .095 * math.sin(4.8 * t))
    return river_weed(anchor, rotation, t=t)


def boss_shatter(faces, t, t0, center, *, life=.65):
    """Overlay a boss dissolving into golden game particles on its last hit."""
    if t < t0:
        return faces
    if t >= t0 + life:
        return []
    return (fx.dissolve(faces, t, t0, life=life, axis=(0, 1, 0), glow=(245, 184, 103),
                        drift=(0, 1.2, 0), seed=19, max_vox=180)
            + fx.sparks(t, t0, center, life=life, n=24, r=1.05, seed=23,
                        hot=(255, 235, 153), cool=(195, 121, 205)))
