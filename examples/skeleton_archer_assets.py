"""Reusable NightKit meshes for the Skeleton Archer short.

The bridge runs along X. World Y is up. Characters and shield faces use local
+Z as forward. Mesh builders return the face dictionaries used by zrender.
"""
from functools import lru_cache
from itertools import chain
import math

import numpy as np

from nightkit import hd


I = np.eye(3)
UP = np.array((0.0, 1.0, 0.0))
BONE = (223, 213, 180)
OLD_BONE = (178, 161, 127)
SOCKET = (38, 31, 33)
BURGUNDY = (122, 46, 56)
WINE = (75, 34, 44)
BRASS = (181, 140, 75)
LEATHER = (83, 54, 43)
WOOD = (135, 89, 57)
RIB_ORDER = ('rib_r_low', 'rib_r_mid', 'rib_r_high', 'rib_l_low', 'rib_l_mid', 'rib_l_high')
BRIDGE_EDGE = 1.13
PARAPET_TOP = 0.48
SHIELD_FACE_Z = 0.045


def v(p):
    return np.asarray(p, dtype=float)


def add_face(faces, points, color, inside=None, *, emit=False):
    face = hd.face(points, color, inside, emit=emit)
    if face is not None:
        faces.append(face)


def axis_frame(forward, up=UP):
    """An orthonormal frame with +Z along forward; up is the preferred +Y."""
    forward = v(forward)
    if np.linalg.norm(forward) < 1e-8:
        raise ValueError('forward must have a nonzero length')
    z = hd.nz(forward)
    x = np.cross(v(up), z)
    if np.linalg.norm(x) < 1e-8:
        x = np.cross(I[int(np.argmin(np.abs(z)))], z)
    x = hd.nz(x)
    return np.column_stack((x, np.cross(z, x), z))


def archer_rig(base=(0, 0, 0), yaw=0.0, *, lean=0.05, crouch=0.0,
               head_yaw=0.0, head_pitch=0.0, right_hand=None, left_hand=None,
               right_foot=None, left_foot=None):
    """Solve the archer's IK. Optional hands and ankles are world-space targets."""
    base = v(base)
    root = hd.Ry(yaw)
    chest = root @ hd.Rx(lean)
    hip = base + v((0, 0.91 - crouch, 0))
    rig = {'base': base, 'root': root, 'chest': chest, 'hip': hip,
           'head_frame': chest @ hd.Ry(head_yaw) @ hd.Rx(head_pitch),
           'head': hip + chest @ v((0, 0.78, 0.01))}
    for side, sign, hand, foot in (('r', 1, right_hand, right_foot), ('l', -1, left_hand, left_foot)):
        shoulder = hip + chest @ v((sign * 0.23, 0.53, 0))
        hand = hip + chest @ v((sign * 0.27, 0.02, 0.17)) if hand is None else v(hand)
        elbow, wrist = hd.ik2(shoulder, hand, 0.315, 0.300, chest @ v((sign, -0.35, -0.25)))
        leg_root = hip + root @ v((sign * 0.106, -0.035, 0))
        ankle = base + root @ v((sign * 0.17, 0.075, -sign * 0.16)) if foot is None else v(foot)
        knee, ankle = hd.ik2(leg_root, ankle, 0.425, 0.427, root @ v((sign * 0.14, 0, 1)))
        rig[side] = {'shoulder': shoulder, 'elbow': elbow, 'wrist': wrist,
                     'leg_root': leg_root, 'knee': knee, 'ankle': ankle}
    return rig


def bone_segment(start, end, radius=0.035):
    """An ivory shaft with faceted joints. Also usable as the loose leg bone."""
    a, b = v(start), v(end)
    r = axis_frame(b - a)
    return (hd.limb(a, b, radius * 0.80, radius * 0.66, BONE, n=6, m=2)
            + hd.ellip(a, r, (radius * 1.42, radius * 1.11, radius * 1.04), 7, 4, BONE)
            + hd.ellip(b, r, (radius * 1.46, radius * 1.09, radius * 1.10), 7, 4, OLD_BONE))


def skull(center, rotation=I, *, jaw=0.06):
    """Beveled skull with graphic sockets and a hinged lower jaw."""
    c, r = v(center), rotation
    q = []

    def point(x, y, z):
        return c + r @ v((x, y, z))

    outline = ((-.074, .137), (.071, .138), (.112, .095), (.119, .022),
               (.100, -.051), (.058, -.073), (-.061, -.073), (-.112, -.035),
               (-.123, .034), (-.109, .101))
    rings = [[point(x * s, y * s, z) for x, y in outline]
             for s, z in ((1.0, .100), (1.13, .008), (.85, -.124))]
    add_face(q, rings[0], BONE, c)
    add_face(q, rings[-1], OLD_BONE, c)
    for layer in range(2):
        for j in range(len(outline)):
            k = (j + 1) % len(outline)
            shade = .97 - layer * .11 + (.03 if j in (0, 8, 9) else 0)
            add_face(q, (rings[layer][j], rings[layer][k], rings[layer + 1][k], rings[layer + 1][j]),
                     hd.shade(BONE, shade), c)

    n, y = r[:, 2], r[:, 1]
    socket = ((-.039, .021), (-.019, .036), (.030, .028), (.041, -.005),
              (.021, -.029), (-.017, -.031), (-.037, -.012))
    for s in (-1, 1):
        q += hd.poly_decal(point(s * .057, .047, .100), n, y, socket, SOCKET, lift=.002)
        q += hd.decal(point(s * .054, .043, .101), n, y, .015, .013, (218, 174, 92),
                      emit=True, lift=.003)
    q += hd.poly_decal(point(0, -.024, .101), n, y, ((0, .019), (-.015, -.013), (.016, -.014)),
                       SOCKET, lift=.003)
    q += hd.poly_decal(point(-.056, .104, .101), n, y,
                      ((-.015, .025), (-.005, .011), (-.013, .003), (.009, -.008),
                       (-.006, .008), (-.001, .015)), OLD_BONE, lift=.003)
    q += hd.bx(point(0, -.075, .063), r, (.067, .016, .047), SOCKET)
    jaw_frame = r @ hd.Rx(-jaw)
    hinge = point(0, -.071, -.013)
    q += hd.bx(hinge + jaw_frame @ v((0, -.051, .053)), jaw_frame, (.081, .020, .060), OLD_BONE)
    for x in (-.052, -.031, -.010, .011, .032, .053):
        q += hd.bx(point(x, -.074, .103), r, (.0086, .015, .012), BONE)
        q += hd.bx(hinge + jaw_frame @ v((x, -.031, .102)), jaw_frame, (.008, .011, .013), BONE)
    return q


def _quiver_anchor(rig):
    c, r = rig['hip'], rig['chest']
    return c + r @ v((.10, .19, -.20)), r @ v((.42, .89, -.12))


def empty_quiver(base, axis=UP):
    """Hollow quiver with an open lip, dark lining and no arrows."""
    c, r = v(base), axis_frame(axis)
    q = []
    sections = ((0.0, .077), (.09, .095), (.50, .108), (.57, .14), (.64, .14))
    angles = [k * math.tau / 10 for k in range(10)]

    def ring(length, radius):
        return [c + r @ v((radius * math.cos(a), radius * math.sin(a) * .87, length)) for a in angles]

    outer = [ring(length, radius) for length, radius in sections]
    inner_bottom, inner_top = ring(.10, .064), ring(.64, .112)
    for i, (lower, upper) in enumerate(zip(outer, outer[1:])):
        mid = c + r[:, 2] * ((sections[i][0] + sections[i + 1][0]) / 2)
        color = BRASS if i == 3 else LEATHER if i == 0 else BURGUNDY
        for j in range(10):
            k = (j + 1) % 10
            add_face(q, (lower[j], lower[k], upper[k], upper[j]), hd.shade(color, .88 + .06 * (j % 3)), mid)
    for j in range(10):
        k = (j + 1) % 10
        add_face(q, (outer[-1][j], outer[-1][k], inner_top[k], inner_top[j]), BRASS,
                 c + r[:, 2] * .61)
        add_face(q, (inner_top[j], inner_top[k], inner_bottom[k], inner_bottom[j]), SOCKET)
    add_face(q, inner_bottom, SOCKET)
    add_face(q, outer[0], LEATHER, c + r[:, 2] * .10)
    return q


def rib_points(rig, name):
    """Four world-space control points from the spine to the tip of a rib."""
    _, side, level = name.split('_')
    sign = {'r': 1, 'l': -1}[side]
    y, width = {'low': (.23, .155), 'mid': (.325, .196), 'high': (.42, .208)}[level]
    c, r = rig['hip'], rig['chest']
    return tuple(c + r @ v(p) for p in ((sign * .025, y + .024, -.106),
                 (sign * width, y + .015, -.048), (sign * width * .93, y - .024, .085),
                 (sign * .057, y - .039, .136)))


def rib_faces(points):
    """Make the same bone while attached or after a world-space transform."""
    q = []
    for a, b in zip(points, points[1:]):
        q += hd.limb(a, b, .024, .024, BONE, n=6, m=1)
    for p in points[1:]:
        q += hd.ellip(p, I, (.026, .023, .025), 6, 4, BONE)
    return q


def archer_parts(rig, *, spent_ribs=0, removed=(), jaw=0.06):
    """Separately poseable face groups for ribs, hips, head and each leg segment."""
    if not 0 <= spent_ribs <= len(RIB_ORDER):
        raise ValueError('spent_ribs must be between 0 and 6')
    hide = set(removed) | set(RIB_ORDER[:spent_ribs])
    c, r, root = rig['hip'], rig['chest'], rig['root']

    def body(p):
        return c + r @ v(p)

    parts = {
        'pelvis': hd.bx(c, root, (.140, .083, .095), OLD_BONE)
                  + hd.bx(c + v((0, .059, 0)), root, (.161, .025, .111), WINE)
                  + hd.bx(c + root @ v((0, .059, .116)), root, (.046, .029, .009), BRASS),
        'torso': bone_segment(body((0, .059, -.090)), body((0, .58, -.071)), .035)
                 + bone_segment(body((0, .205, .120)), body((0, .50, .104)), .026)
                 + bone_segment(body((-.203, .508, .012)), body((.207, .508, .012)), .028)
                 + bone_segment(body((0, .55, -.012)), body((0, .686, .004)), .039),
        'head': skull(rig['head'], rig['head_frame'], jaw=jaw),
    }
    strap_a, strap_b = body((.204, .53, .035)), body((-.110, .077, .115))
    parts['torso'] += hd.limb(strap_a, strap_b, .032, .027, WINE, n=6, m=1, flat=.35)
    for name in RIB_ORDER:
        if name not in hide:
            parts[name] = rib_faces(rib_points(rig, name))
    for k, sign in (('r', 1), ('l', -1)):
        joints = rig[k]
        s, e, h = (joints[key] for key in ('shoulder', 'elbow', 'wrist'))
        hip, knee, ankle = (joints[key] for key in ('leg_root', 'knee', 'ankle'))
        parts[f'arm_{k}'] = bone_segment(s, e, .038) + bone_segment(e, h, .028)
        hand_frame = axis_frame(h - e, UP)
        parts[f'hand_{k}'] = hd.bx(h, hand_frame, (.041, .027, .033), OLD_BONE)
        for i in (-1, 0, 1):
            p = h + hand_frame @ v((i * .021, .012, .018))
            parts[f'hand_{k}'] += hd.bx(p, hand_frame, (.009, .024, .024), BONE)
        parts[f'thigh_{k}'] = bone_segment(hip, knee, .047)
        parts[f'shin_{k}'] = bone_segment(knee, ankle, .032)
        foot = ankle + root @ v((0, -.038, .064))
        parts[f'foot_{k}'] = hd.bx(foot, root, (.057, .032, .100), OLD_BONE)
        parts[f'foot_{k}'] += hd.bx(foot + root @ v((0, .003, .076)), root, (.059, .024, .040), BONE)
    pauldron = rig['r']['shoulder'] + r @ v((.020, .028, .005))
    parts['pauldron'] = hd.ellip(pauldron, r, (.115, .069, .105), 10, 5, BURGUNDY)
    for x in (-.045, .035):
        parts['pauldron'] += hd.ellip(pauldron + r @ v((x, .017, .093)), r,
                                      (.016, .016, .012), 6, 4, BRASS)
    parts['quiver'] = empty_quiver(*_quiver_anchor(rig))
    return {name: faces for name, faces in parts.items() if name not in hide}


def skeleton_archer(rig, *, spent_ribs=0, removed=(), jaw=0.06):
    return list(chain.from_iterable(archer_parts(rig, spent_ribs=spent_ribs, removed=removed, jaw=jaw).values()))


def bow_nock(grip, aim, draw=0.0, *, up=UP):
    """The world point for the pinching hand and the arrow tail."""
    draw = float(np.clip(draw, 0, 1))
    return v(grip) + axis_frame(aim, up) @ v((0, .055, -.16 - .40 * draw))


def bow(grip, aim, draw=0.0, *, up=UP):
    """Recurve bow with the string following the same nock point as the hand."""
    draw = float(np.clip(draw, 0, 1))
    c, r = v(grip), axis_frame(aim, up)
    points = ((.068, 0), (.19, -.020), (.35, -.094), (.48, -.13 - .058 * draw),
              (.555, -.088 - .095 * draw), (.612, -.042 - .118 * draw))
    q = hd.bx(c, r, (.041, .077, .039), LEATHER)
    for offset in (-.063, .063):
        q += hd.bx(c + r[:, 1] * offset, r, (.046, .013, .044), BRASS)
    nock = bow_nock(c, aim, draw, up=up)
    thickness = (.032, .029, .025, .020, .016, .013)
    for sign in (-1, 1):
        side = [c + r @ v((0, sign * y, z)) for y, z in points]
        for i, (a, b) in enumerate(zip(side, side[1:])):
            q += hd.limb(a, b, thickness[i], thickness[i+1],
                         OLD_BONE if i == len(side) - 2 else WOOD, n=5, m=1)
            if i < len(side) - 2:
                q += hd.ellip(b, r, (thickness[i+1], thickness[i+1], thickness[i+1]), 6, 4, WOOD)
        q += hd.limb(side[-1], nock, .006, .006, (190, 167, 126), n=4, m=1)
    return q


def bone_arrow(tip, direction, *, length=.68):
    """The point is fixed at tip; direction is tail-to-tip."""
    tip, r = v(tip), axis_frame(direction)
    z, x, y = r[:, 2], r[:, 0], r[:, 1]
    tail = tip - z * length
    q = hd.limb(tail, tip - z * .077, .012, .011, BONE, n=6, m=1)
    q += hd.limb(tip - z * .133, tip - z * .076, .011, .027, OLD_BONE, n=5, m=1)
    q += hd.limb(tip - z * .076, tip, .027, .002, BONE, n=5, m=1)
    for f in (x, -.5 * x + .866 * y, -.5 * x - .866 * y):
        add_face(q, (tail + z * .022, tail + z * .061 + f * .039,
                     tail + z * .147 + f * .012, tail + z * .155), BURGUNDY)
    return q


# Shield and staging anchors

_SHIELD_EDGE = ((-.39, .16), (-.31, .32), (-.17, .414), (.17, .414),
                (.31, .32), (.39, .16), (.39, -.16), (.31, -.32),
                (.17, -.414), (-.17, -.414), (-.31, -.32), (-.39, -.16))


def _mark(faces, c, r, a, b, width, depth, color):
    a, b = v(a), v(b)
    delta = b - a
    if np.linalg.norm(delta) < 1e-8:
        return
    normal = hd.nz(v((-delta[1], delta[0]))) * width / 2
    add_face(faces, [c + r @ v((*p, depth)) for p in
                     (a - normal, b - normal, b + normal, a + normal)], color)


def shield(center, rotation=I, *, damage=.25):
    """Oak face, steel rim and hand grips. Damage in 0..1 grows one visible crack."""
    c, r = v(center), rotation
    damage = float(np.clip(damage, 0, 1))
    q = []
    for depth, color in ((-.060, LEATHER), (.032, (110, 120, 131))):
        add_face(q, [c + r @ v((*p, depth)) for p in _SHIELD_EDGE], color, c)
    for a, b in zip(_SHIELD_EDGE, _SHIELD_EDGE[1:] + _SHIELD_EDGE[:1]):
        add_face(q, [c + r @ v((*p, z)) for p, z in
                     ((a, -.060), (b, -.060), (b, .032), (a, .032))], (86, 92, 106), c)
    inner = tuple((x * .89, y * .89) for x, y in _SHIELD_EDGE)
    add_face(q, [c + r @ v((*p, SHIELD_FACE_Z)) for p in inner], WOOD, c)
    for i, x in enumerate((-.25, -.125, 0, .125, .25)):
        y = .350 * math.sqrt(1 - (x / .362) ** 2)
        _mark(q, c, r, (x, -y), (x, y), .013, SHIELD_FACE_Z + .002, (105, 67, 45))
        for j in (0, 1):
            _mark(q, c, r, (x + .035, -.13 + .12 * j), (x + .026, -.055 + .12 * j),
                  .006, SHIELD_FACE_Z + .003, (154 - i * 3, 104 - i * 2, 66))
    for x, y in _SHIELD_EDGE[::2]:
        p = c + r @ v((x * .94, y * .94, .040))
        q += hd.ellip(p, r, (.023, .023, .011), 6, 4, BRASS)
    for x in (-.153, .153):
        for y in (-.088, .088):
            q += hd.bx(c + r @ v((x, y, -.079)), r, (.030, .024, .031), LEATHER)
        q += hd.bx(c + r @ v((x, 0, -.105)), r, (.026, .110, .022), (73, 56, 48))
    crack = ((.299, .169), (.209, .115), (.151, .147), (.080, .045),
             (.002, .007), (-.046, -.074), (-.150, -.103), (-.223, -.215))
    reach = damage * (len(crack) - 1)
    for i, (a, b) in enumerate(zip(crack, crack[1:])):
        part = float(np.clip(reach - i, 0, 1))
        _mark(q, c, r, a, v(a) + part * (v(b) - v(a)),
              .015 + .010 * damage, SHIELD_FACE_Z + .005, (50, 37, 34))
    if damage > .67:
        _mark(q, c, r, (.080, .045), (.131, -.058), .015, SHIELD_FACE_Z + .006, (50, 37, 34))
    return q


def shield_socket(center, rotation, x=0.0, y=0.0):
    """A projectile tip just inside the wooden face; keep its forward axis against +Z."""
    return v(center) + rotation @ v((x, y, SHIELD_FACE_Z - .012))


# Bridge. The collision proxy is the y=0 deck and the two parapet bounds.

SLATE = ((121, 133, 133), (132, 140, 137), (143, 147, 139), (109, 121, 127))
MOSS = ((103, 115, 86), (108, 120, 93), (118, 125, 94))


@lru_cache(maxsize=1)
def _bridge_deck():
    q = hd.bx((0, -.14, 0), I, (6.56, .135, 1.38), (88, 98, 101))
    for i in range(-12, 12):
        for j in range(-3, 3):
            x = (i + .5) * .54
            z = (j + .5) * .43
            color = SLATE[(i * 3 + j * 7) % len(SLATE)]
            q += hd.bx((x, -.045, z), I, (.264, .045, .207), color)
    return q


@lru_cache(maxsize=2)
def _parapet(side):
    q = []
    z = side * (BRIDGE_EDGE + .164)
    for i in range(-11, 11):
        x = (i + .5) * .58
        q += hd.bx((x, .101, z), I, (.284, .101, .164), SLATE[(i * 3) % 4])
        q += hd.bx((x + .04, .291, z), I, (.283, .081, .157), SLATE[(i + 1) % 4])
        q += hd.bx((x, .425, z), I, (.286, .055, .183), SLATE[(i + 2) % 4])
    for x in (-6.32, 6.32):
        q += hd.bx((x, .367, z), I, (.247, .372, .23), SLATE[0])
        q += hd.bx((x, .756, z), I, (.277, .060, .251), SLATE[2])
    return q


@lru_cache(maxsize=1)
def _bridge_arch():
    q = []
    radius, foot, depth = 3.13, -3.70, 1.36
    n = 19
    for i in range(n):
        a = (i + .5) * math.pi / n
        r = hd.Rz(a - math.pi / 2)
        c = v(((radius + .14) * math.cos(a), foot + (radius + .14) * math.sin(a), 0))
        q += hd.bx(c, r, (.265, .14, depth), SLATE[(i + 2) % 4])
    for side in (-1, 1):
        q += hd.bx((side * 4.91, -1.90, 0), I, (1.59, 1.75, depth), SLATE[0])
        # Continuous masonry behind the individual facing stones carries the arch to the deck.
        z = side * (depth - .022)
        for i in range(n):
            a, b = i * math.pi / n, (i + 1) * math.pi / n
            outer = radius + .222
            lo = [(outer * math.cos(t), foot + outer * math.sin(t), z) for t in (a, b)]
            hi = [(x, -.165, z) for x, _, _ in reversed(lo)]
            add_face(q, lo + hi, SLATE[3], (0, -1, 0))
        for i in range(-7, 7):
            for j in range(10):
                x, y = (i + .5) * .46, -.36 - .27 * j
                if y - .14 > foot + math.sqrt(max(0, (radius + .22) ** 2 - (abs(x) - .21) ** 2)):
                    q += hd.bx((x, y, side * (depth - .064)), I, (.222, .132, .071), SLATE[(i + 3 * j) % 4])
        for x in (-4.93, 4.93):
            for j in range(8):
                y = -.42 - .4 * j
                for i in range(5):
                    p = x + (i - 2) * .60 + .055 * (j % 2)
                    q += hd.bx((p, y, side * (depth + .009)), I, (.292, .194, .048), SLATE[(i + 3 * j) % 4])
    return q


@lru_cache(maxsize=1)
def _valley():
    from quest_egg_assets import tree

    q = []
    rng = np.random.default_rng(438)
    for side in (-1, 1):
        q += hd.bx((side * 10.86, -1.65, 0), I, (4.40, 1.645, 15.0), MOSS[0])
        for i in range(10):
            x = side * (6.9 + 2.8 * rng.random())
            z = -13 + i * 2.7 + rng.random()
            if abs(z) > 2.1:
                q += tree(x, z, 2.0 + 1.85 * rng.random(), (72, 102, 84))
    q += hd.bx((0, -4.13, 0), I, (6.51, .175, 28.0), (66, 100, 107))
    for i in range(7):
        x = (i - 3) * 7.4
        z = -17.0 - 2 * (i % 3)
        q += hd.ellip((x, -.9, z), I, (6.4, 5.2 + 1.4 * rng.random(), 3.8),
                      8, 6, (106, 125, 132))
    for i in range(8):
        x = (i - 3.5) * 5.0
        q += hd.ellip((x, -3.05, -8 - i % 3), I, (2.4, 1.75, 2.4),
                      8, 5, MOSS[i % len(MOSS)])
    return q


def bridge_layers(*, near_parapet=True, far_parapet=True, landscape=True):
    """Separate layers. +Z is the near side. Treat the source meshes as read-only."""
    layers = [_bridge_arch(), _bridge_deck()]
    if near_parapet:
        layers.append(_parapet(1))
    if far_parapet:
        layers.append(_parapet(-1))
    if landscape:
        layers.append(_valley())
    return layers
