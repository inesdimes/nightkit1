"""Procedural Waterfall chest creatures, nests, and fishing kit.

Metres, +Y up, chests face local +Z. Base is the bottom of the wooden body,
rotation is a 3x3 local-to-world matrix. All chest anchor points use the
same pose and scale as the mesh. fin is a flap phase in radians. A fishing
rod points along local +Y and curves toward +Z. Its bob phase is in seconds.
"""

from functools import lru_cache
import math

import numpy as np

from nightkit import hd

I = np.eye(3)
WOOD = ((141, 78, 42), (174, 105, 51), (193, 126, 59), (113, 62, 39))
BRASS = (218, 149, 52)
BRIGHT = (250, 192, 78)
IRON = (92, 76, 66)
GAP = (62, 33, 31)
HINGE = (0.0, 0.204, -0.254)
NEST_RADIUS = 0.35
NEST_EGG_SPOTS = ((0.0, 0.106, 0.0), (-0.125, 0.103, 0.030),
                  (0.125, 0.103, 0.030), (-0.063, 0.105, -0.122),
                  (0.067, 0.106, -0.122))
ROD_GRIP = (0.0, 0.0, 0.0)
ROD_TIP = (0.0, 1.98, 0.82)
ROD_CURVE = ((0, -0.16, -0.02), (0, 0.0, 0.0), (0, .62, .065),
             (0, 1.20, .23), (0, 1.67, .50), ROD_TIP)

FISHER = hd.spec(h=1.69, build=1.17, skin=(208, 155, 111), hair=(129, 127, 119),
                 hair_style="short", beard=(146, 142, 126), eye=(77, 99, 95),
                 tunic=(127, 105, 63), tunic2=(95, 78, 51), sleeves="short",
                 pants=(81, 97, 108), boots=(68, 60, 48), belt=(106, 69, 41))


def _v(p):
    return np.asarray(p, dtype=float)


def _clip(v, lo=0.0, hi=1.0):
    return min(hi, max(lo, float(v)))


def _face(points, color, inside=None, *, emit=False):
    return hd.face(points, color, inside, emit=emit)


def _from_points(faces, transform, color=lambda c: c):
    moved = []
    for face in faces:
        vertices = [transform(p) for p in face["p"]]
        out = hd.face(vertices, color(face["col"]), emit=face["emit"])
        if out is not None:
            for key in ("wind", "nobias"):
                if key in face:
                    out[key] = face[key]
            moved.append(out)
    return moved


def _chest_point(p, flex, dent):
    x, y, z = p
    bend = (z / .34) ** 2
    damage = dent * _clip((z - .11) / .17) * _clip((x - .065) / .105)
    return _v((x - .022 * damage + .038 * flex * bend,
               y - .039 * damage + .068 * flex * bend, z - .027 * damage))


def _closed_lid_point(p, lid, mimic):
    pivot = _v(HINGE)
    angle = _clip(lid) * (1.49 + .15 * _clip(mimic))
    return pivot + hd.Rx(-angle) @ (_v(p) - pivot)


def _tail_point(p, fin, flex):
    root = _v((0, .089, -.266))
    return root + hd.Ry(.58 * math.sin(fin)) @ hd.Rx(.23 * flex) @ (_v(p) - root)


def chest_anchors(base=(0, 0, 0), rotation=I, *, lid=0.0, flex=0.0, fin=0.0,
                  dent=0.0, mimic=0.0, scale=1.0):
    """World hinge/axis, face and palm points, helmet socket, belly and tail.

    The nominal hollow inner width is .312 m at scale 1. Approach the
    helmet socket from +Z with the lid open. Use the lid value for staging
    the clamp around a head and IK grips; anchors do not auto-scale a host.
    """
    origin = _v(base)
    flex, dent = _clip(flex, -1, 1), _clip(dent)
    shaft = lambda p: origin + rotation @ (_chest_point(p, flex, dent) * scale)
    hinge = shaft(HINGE)
    hinge_end = shaft((HINGE[0] + .10, HINGE[1], HINGE[2]))
    right = shaft((.182, .115, .078))
    left = shaft((-.182, .115, .078))
    return {
        "hinge": tuple(hinge),
        "hinge_axis": tuple(hd.nz(hinge_end - hinge)),
        "lid_edge": tuple(shaft(_closed_lid_point((0, .214, .273), lid, mimic))),
        "mouth_center": tuple(shaft((0, .225, .270))),
        "eyes": tuple(tuple(shaft((x, .222, .288))) for x in (-.073, .073)),
        "right_grip": tuple(right), "left_grip": tuple(left), "grips": (tuple(left), tuple(right)),
        "head_socket": tuple(shaft((0, .285, .035))),
        "belly": tuple(shaft((0, 0, 0))),
        "tail_tip": tuple(shaft(_tail_point((0, .097, -.494), fin, flex))),
    }


@lru_cache(maxsize=1)
def _hull():
    faces = hd.bx((0, .024, 0), I, (.18, .024, .264), WOOD[3])
    # Three short sections flex with the spine. The front and back are
    # shallow lips around a hollow tray; there is no solid mesh in the mouth.
    for side in (-1, 1):
        for index in range(3):
            z = (index - 1) * .174
            for row in range(2):
                faces += hd.bx((side * .168, .076 + .061 * row, z), I,
                               (.012, .030, .086), WOOD[(index + row) % 3])
        faces += hd.bx((side * .166, .177, 0), I, (.015, .016, .265), BRASS)
        for z in (-.217, .203):
            faces += hd.bx((side * .182, .076, z), I, (.008, .062, .024), BRIGHT)
            faces += hd.bx((side * .174, .024, z), I, (.015, .020, .037), BRASS)
    for side in (-1, 1):
        for row in range(3):
            faces += hd.bx((0, .055 + row * .051, side * .261), I,
                           (.156, .024, .013), WOOD[(row + 1) % 3])
        faces += hd.bx((0, .174, side * .268), I, (.175, .014, .018), BRASS)
    for z in (-.213, .219):
        for x in (-.135, .135):
            faces += hd.bx((x, .071, z + math.copysign(.048, z)), I,
                           (.020, .057, .013), BRIGHT)
    for x in (-.115, .115):
        faces += hd.bx((x, .204, -.256), I, (.035, .015, .017), IRON)
    return faces


@lru_cache(maxsize=1)
def _lid_roof():
    profile = ((-.267, .211), (-.235, .287), (-.121, .362), (0, .393),
               (.121, .362), (.232, .282), (.277, .213))
    faces = []
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(profile, profile[1:])):
        faces += [
            _face(((-.184, y0, z0), (.184, y0, z0), (.184, y1, z1), (-.184, y1, z1)),
                  WOOD[(i + 1) % 3], (0, .168, 0)),
            _face(((-.163, y0 - .019, z0), (-.163, y1 - .019, z1), (.163, y1 - .019, z1),
                   (.163, y0 - .019, z0)), GAP, (0, .410, 0)),
        ]
        for x in (-.120, .120):
            faces.append(_face(((x - .020, y0 + .003, z0), (x + .020, y0 + .003, z0),
                                (x + .020, y1 + .003, z1), (x - .020, y1 + .003, z1)),
                               BRASS if i % 3 == 0 else BRIGHT, (0, .165, 0)))
        for side in (-1, 1):
            faces.append(_face(((side * .184, y0, z0), (side * .184, y1, z1),
                                (side * .184, .211, z1), (side * .184, .211, z0)),
                               WOOD[(i + 2) % 3], (0, .280, 0)))
    faces += hd.bx((0, .216, .005), I, (.174, .009, .260), (98, 59, 42))
    for x in (-.164, .164):
        faces += hd.bx((x, .212, .005), I, (.014, .015, .261), WOOD[1])
    faces += hd.bx((0, .213, .269), I, (.183, .012, .018), BRASS)
    faces += hd.bx((0, .226, .290), I, (.044, .037, .016), BRIGHT)
    faces += hd.bx((0, .221, .308), I, (.011, .014, .005), GAP)
    return [f for f in faces if f is not None]


@lru_cache(maxsize=1)
def _repair_plank():
    # The repair wraps the positive-X front edge. The same geometry is used
    # on the struggling salmon chest and the dungeon mimic.
    faces = hd.bx((.137, .274, .239), hd.Rx(-.46) @ hd.Ry(-.14),
                  (.045, .015, .086), (190, 143, 90))
    faces += hd.bx((.184, .241, .201), hd.Rx(.24), (.013, .044, .057), (178, 127, 79))
    for x, y, z in ((.123, .292, .204), (.143, .260, .287),
                     (.199, .251, .173), (.198, .227, .227)):
        faces += hd.bx((x, y, z), hd.Rz(.45), (.010, .008, .008), (58, 48, 44))
    return faces


@lru_cache(maxsize=1)
def _tail_mesh():
    faces = hd.limb((0, .092, -.247), (0, .091, -.365), .030, .024, WOOD[1], n=5, m=1)
    for side in (-1, 1):
        outline = ((.094, -.341), (.092 + side * .041, -.432),
                   (.092 + side * .118, -.504), (.092 + side * .083, -.400))
        rings = [[(x, y, z) for y, z in outline] for x in (-.020, .020)]
        faces += hd.rings_mesh(rings, (186, 115, 58) if side > 0 else (152, 90, 51))
        faces += hd.bx((0, .092 + side * .071, -.456), hd.Rx(side * .58),
                       (.022, .018, .025), BRASS)
    return faces


def _side_fins(fin):
    faces = []
    for side in (-1, 1):
        pivot = _v((side * .170, .092, .004))
        r = hd.Rz(side * (.23 + .26 * math.sin(fin + side * .58))) @ hd.Ry(-side * .38)
        faces += hd.bx(pivot + r @ _v((side * .063, 0, -.022)), r,
                       (.070, .015, .044), (169, 103, 54))
        faces += hd.bx(pivot + r @ _v((side * .117, 0, -.021)), r,
                       (.020, .017, .046), BRASS)
    return faces


@lru_cache(maxsize=1)
def _mimic_teeth():
    top, bottom = [], []
    for i in range(7):
        x = (i - 3) * .041
        top += hd.limb((x, .222, .261), (x + .005 * (-1)**i, .170 - .009 * (i % 2), .278),
                       .016, .001, (251, 228, 177), n=4, m=1)
        bottom += hd.limb((x + .009, .180, .260), (x + .010, .218 + .010 * (i % 2), .275),
                          .012, .001, (239, 219, 169), n=4, m=1)
    return top, bottom


def treasure_chest(base=(0, 0, 0), rotation=I, *, lid=0.0, flex=0.0, fin=0.0,
                   eyes=(0, 0), blink=0.0, wet=0.0, dent=0.0, mimic=0.0, scale=1.0):
    """Hollow low-poly salmon chest; .55 m long without the tail, .36 m wide."""
    if scale <= 0:
        raise ValueError("Chest scale must be positive.")
    flex = _clip(flex, -1, 1)
    lid, wet, dent, mimic = map(_clip, (lid, wet, dent, mimic))
    origin = _v(base)

    def move(p):
        return origin + rotation @ (_chest_point(p, flex, dent) * scale)

    def color(c):
        wet_tone = hd.mix(c, (56, 93, 106), wet * .23)
        return hd.mix(wet_tone, (64, 43, 43), mimic * .49)

    def move_lid(p):
        return move(_closed_lid_point(p, lid, mimic))

    faces = _from_points(_hull(), move, color)
    faces += _from_points(_lid_roof(), move_lid, color)
    faces += _from_points(_side_fins(fin), move, color)
    faces += _from_points(_tail_mesh(), lambda p: move(_tail_point(p, fin, flex)), color)
    if dent > .03:
        faces += _from_points(_repair_plank(), move_lid)
    light = hd.mix((253, 249, 220), (255, 68, 49), mimic)
    pupil = hd.mix((32, 29, 31), (103, 16, 24), mimic)
    blink_height = max(.0025, .023 * (1 - _clip(blink)))
    gaze_x, gaze_y = (_clip(v, -1, 1) for v in eyes)
    for x in (-.073, .073):
        c = (x, .222, .288)
        shell = hd.ellip(c, I, (.025, blink_height, .012), 7, 4, light, v1=math.pi / 2)
        if mimic > .66:
            for q in shell:
                q["emit"] = True
        faces += _from_points(shell, move)
        if blink_height > .0045:
            center = (x + .010 * gaze_x, c[1] + gaze_y * blink_height * .38, .3008)
            decal = hd.ellip(center, I, (.010, .60 * blink_height, .004), 7, 4, pupil, v1=math.pi / 2)
            faces += _from_points(decal, move)
    if mimic > .09:
        top, bottom = _mimic_teeth()
        faces += _from_points(top, move_lid)
        faces += _from_points(bottom, move)
        extension = .052 + .187 * lid * mimic
        tongue = hd.ellip((0, .192, .199 + .56 * extension), hd.Rx(.15 * lid),
                          (.055 * mimic, .022, extension), 8, 4, (213, 62, 66))
        faces += _from_points(tongue, move)
    if wet > .02:
        for x in (-.052, .071):
            glint = hd.bx((x, .397, .003), I, (.022 * wet, .0018, .010), (150, 220, 220))
            faces += _from_points(glint, move_lid)
    return faces


@lru_cache(maxsize=1)
def _egg():
    faces = hd.lathe((0, 0, 0), I, ((.020, -.061), (.049, -.036), (.055, -.004),
                                    (.043, .035), (.020, .058), (.007, .065)),
                     12, BRIGHT, colfn=lambda i, j: (247, 187, 63) if (i + j) % 4 == 0 else (224, 151, 49))
    for side in (-1, 1):
        mark_center = (0, -.006, .0556 * side)
        circle = [(math.cos(i * math.tau / 10) * .024, math.sin(i * math.tau / 10) * .025)
                  for i in range(10)]
        faces += hd.poly_decal(mark_center, (0, 0, side), (0, 1, 0), circle, (177, 102, 29), lift=0)
        faces += hd.decal((0, -.006, .057 * side), (0, 0, side), (0, 1, 0),
                          .010, .037, (255, 216, 91), lift=0)
    return faces


def gold_egg(center, scale=1.0):
    if scale <= 0:
        raise ValueError("Egg scale must be positive.")
    origin = _v(center)
    return _from_points(_egg(), lambda p: origin + scale * _v(p))


@lru_cache(maxsize=1)
def _nest():
    base = hd.lathe((0, 0, 0), I, ((.157, .010), (.295, .025), (.345, .061),
                                   (.321, .102), (.250, .100), (.159, .046)),
                    12, (94, 111, 58), colfn=lambda i, j: ((94, 111, 58), (117, 125, 63),
                                                          (117, 90, 53))[(i + j) % 3])
    base += hd.ellip((0, .036, 0), I, (.282, .043, .282), 12, 4,
                     (106, 122, 61), v1=math.pi / 2, closed=False)
    for i in range(12):
        a = math.tau * i / 12
        pa = _v((.287 * math.cos(a), .082 + .009 * (i % 3), .288 * math.sin(a)))
        pb = _v((.345 * math.cos(a + .42), .099, .336 * math.sin(a + .42)))
        base += hd.limb(pa, pb, .012, .008, (119, 87, 51), n=4, m=1)
        if i % 3 == 0:
            c = _v((.242 * math.cos(a), .085, .242 * math.sin(a)))
            w = _v((.086 * math.cos(a), .052, .086 * math.sin(a)))
            side = _v((-.038 * math.sin(a), 0, .038 * math.cos(a)))
            base.append(_face((c, c + w * .50 + side, c + w, c + w * .55 - side),
                              (107, 144, 63)))
    return [f for f in base if f is not None]


def nest(center, n_eggs=3):
    """Seventy-centimetre nest. NEST_EGG_SPOTS gives local egg centres."""
    origin = _v(center)
    faces = _from_points(_nest(), lambda p: origin + p)
    for spot in NEST_EGG_SPOTS[:min(5, max(0, int(n_eggs)))]:
        faces += gold_egg(origin + spot)
    return faces


def fisherman(pose):
    """Old villager and straw hat. Pose and solved hand joints follow hd.human."""
    q = hd.human(FISHER, pose)
    head, rotation = pose["_head"], pose["_RH"]
    c = head + rotation @ _v((0, .085, -.001))
    q += hd.lathe(c, rotation, ((.188, 0), (.183, .020), (.104, .025),
                             (.101, .074), (.083, .096)), 12, (203, 166, 91),
                  colfn=lambda i, j: ((203, 166, 91), (227, 188, 109), (174, 130, 70))[(i + j) % 3])
    q += hd.lathe(c + rotation @ _v((0, .029, 0)), rotation, ((.107, 0), (.106, .014)),
                  12, (75, 105, 86), cap0=False, cap1=False)
    return q


def rod_anchors(grip=(0, 0, 0), rotation=I):
    origin = _v(grip)
    return {"grip": tuple(origin), "tip": tuple(origin + rotation @ _v(ROD_TIP))}


@lru_cache(maxsize=1)
def _rod():
    q = []
    radii = (.033, .034, .024, .016, .009, .004)
    for i, (a, b) in enumerate(zip(ROD_CURVE, ROD_CURVE[1:])):
        q += hd.limb(a, b, radii[i], radii[i + 1],
                     (109, 66, 42) if i < 2 else (158, 110, 67), n=6, m=1)
    for p in ((0, .69, .075), (0, 1.25, .257), (0, 1.70, .524)):
        q += hd.ellip(p, I, (.021, .030, .018), 6, 4, (183, 187, 154))
    q += hd.ellip((0, .165, -.052), hd.Rz(math.pi / 2), (.057, .037, .052),
                   8, 5, (117, 104, 76))
    return q


def fishing_rod(grip, rotation, *, line_to=None, bob=0.0):
    origin = _v(grip)
    q = _from_points(_rod(), lambda p: origin + rotation @ p)
    tip = _v(rod_anchors(grip, rotation)["tip"])
    if line_to is None:
        end = tip + _v((.34 + .050 * math.sin(bob * 2.1), -.96, .24))
    else:
        end = _v(line_to)
    midpoint = .53 * tip + .47 * end + _v((.035 * math.sin(3 * bob), -.108, .025))
    q += hd.limb(tip, midpoint, .0035, .0035, (217, 207, 171), n=4, m=1, cap0=False, cap1=False)
    q += hd.limb(midpoint, end, .0035, .0035, (217, 207, 171), n=4, m=1, cap0=False, cap1=False)
    q += hd.lathe(end + _v((0, -.033, 0)), I, ((.012, 0), (.031, .023),
                                                (.032, .041), (.020, .062), (.007, .075)),
                  8, (226, 222, 192),
                  colfn=lambda i, j: (219, 74, 57) if i >= 2 else (244, 239, 214))
    return q
