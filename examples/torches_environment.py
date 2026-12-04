"""Tibs' continuous dungeon. Metres, Y up, horizontal FOV.

Entry corridor is +Z, then right toward +X, into the round boss room.
Walls, floor, fixtures and lighting use this same coordinate space.
"""
from functools import lru_cache
import math

import numpy as np

from examples import monsters_level
from examples.torches_assets import flame_tongues
from nightkit import font, fx, hd

V = np.asarray
I = np.eye(3)
FLOOR_Y = 0.0
CORRIDOR_WIDTH = 3.0
FIRST_LENGTH = 14.0
SECOND_LENGTH = 12.0
CEILING_Y = 3.42
TURN = (0.0, 0.0, 14.0)
DOOR = (13.25, 0.0, 14.0)
DOOR_HINGE = (13.25, 0.0, 13.06)
ROOM_CENTER = (17.21, 0.0, 14.0)
ROOM_RADIUS = 4.24
BOSS_MARK = (19.75, 0.0, 14.73)
KNIGHT_MARK = (18.51, 0.0, 15.28)
BRAZIER_CENTER = (17.02, 0.0, 12.89)
BRAZIER_DIAMETER = 2.50
BRAZIER_WICK = (17.02, .94, 12.89)
TIBS_ROOM_MARK = (14.57, 0.0, 14.58)
SHADOW_WALL = ((1.5, 0.0, 10.9), (-1., 0., 0.))
FOG = (13, 20, 39)
AMBIENT = .29
NAVY_LIGHTS = (((.1, 2.72, 5.18), (104, 144, 220), 1.66),
               ((.10, 2.62, 11.90), (103, 144, 216), 1.47),
               ((5.75, 2.69, 14.15), (107, 146, 221), 1.45),
               ((10.5, 2.65, 14.10), (106, 146, 215), 1.50))
ROOM_LIGHTS = (((13.30, 1.76, 14), (127, 155, 218), 1.10),
               ((18.0, 4.5, 15.8), (102, 137, 199), .60))
STONE = ((49, 57, 79), (57, 66, 84), (61, 72, 91), (72, 76, 95), (54, 63, 83))
TRIM = ((76, 84, 103), (92, 94, 107), (64, 76, 96))
IRON = (62, 65, 81)
BRASS = (154, 112, 71)
TORCHES = (
    ("start", (-1.5, 1.48, 2.6), (1, 0, 0)),
    ("entry_right", (1.5, 1.48, 5.05), (-1, 0, 0)),
    ("entry_left", (-1.5, 1.48, 7.36), (1, 0, 0)),
    ("shadow", (-1.5, 1.48, 10.9), (1, 0, 0)),
    ("corner", (1.5, 1.48, 12.05), (-1, 0, 0)),
    ("high", (-1.5, 2.08, 13.04), (1, 0, 0)),
    ("lane_one", (3.68, 1.48, 15.5), (0, 0, -1)),
    ("lane_two", (6.60, 1.48, 12.5), (0, 0, 1)),
    ("lane_three", (9.22, 1.48, 15.5), (0, 0, -1)),
    ("doorway", (11.84, 1.48, 12.5), (0, 0, 1)),
)
FIXTURES = {name: (pos, normal) for name, pos, normal in TORCHES}
HIGH_TORCH = "high"
CORRIDOR_PATH = ((0, 0, 0), (0, 0, 12.80), (.32, 0, 13.64), (1.22, 0, 14), DOOR)
RAT_PATH = ((-.89, .0, 11.7), (-.47, .0, 12.95), (.31, .0, 13.66),
            (1.77, .0, 14.76), (3.49, .0, 15.10), (4.36, .0, 14.98))
_GEOM = (("left", (-1.5, 0.0, -.50), (-1.5, 0.0, 15.50), (1, 0, 0)),
         ("right", (1.5, 0.0, 0.0), (1.5, 0.0, 12.50), (-1, 0, 0)),
         ("far", (-1.5, 0.0, 15.5), (13.25, 0.0, 15.5), (0, 0, -1)),
         ("near", (1.5, 0.0, 12.5), (13.25, 0.0, 12.5), (0, 0, 1)))


def _valid(q):
    return [f for f in q if f is not None]


def _face(vertices, color, *, emit=False):
    q = hd.face(vertices, color, emit=emit)
    if q is not None and emit:
        q["nobias"] = True
    return q


def _wall_frame(normal):
    z = hd.nz(V(normal, float))
    return np.column_stack((np.cross((0, 1, 0), z), (0, 1, 0), z))


def torch_wick(pos, facing):
    return V(pos, float) + _wall_frame(facing) @ V((0, .23, .30))


@lru_cache(maxsize=24)
def _sconce(pos, facing):
    p, r = V(pos), _wall_frame(facing)
    q = hd.bx(p + r @ V((0, -.05, .030)), r, (.123, .210, .042), IRON)
    q += hd.bx(p + r @ V((0, -.04, .073)), r, (.073, .14, .014), (89, 96, 111))
    for dx in (-.079, .079):
        for dy in (-.157, .131):
            q += hd.bx(p + r @ V((dx, dy, .084)), r, (.016, .015, .011), BRASS)
    a, b, c = (p + r @ V(v) for v in ((0, -.18, .06), (0, -.12, .25), (0, .028, .32)))
    q += hd.limb(a, b, .048, .029, IRON, n=7, m=1)
    q += hd.limb(b, c, .030, .038, IRON, n=7, m=1)
    q += hd.lathe(p + r @ V((0, -.04, .30)), r, ((.032, 0), (.048, .15), (.07, .228),
                                                 (.070, .255), (.049, .264)), 9, (130, 82, 59))
    q += hd.lathe(p + r @ V((0, .151, .30)), r, ((.054, 0), (.068, .041), (.066, .063)),
                  10, (73, 72, 81))
    q += hd.bx(p + r @ V((0, .223, .30)), r, (.053, .017, .050), (62, 46, 49))
    return q


def _strength(state, t, since, *, burst):
    if state == "unlit":
        return 0.0
    if state == "lit":
        return .87 + .082 * math.sin(t * 11.4) + .038 * math.sin(t * 23.5 + .77)
    if state != burst:
        raise ValueError(f"Unknown fire state {state!r}")
    u = max(0, float(since))
    return .87 + 1.02 * math.exp(-u * 14) if u < .25 else .87


def wall_torch(pos, facing, state="unlit", t=0.0, *, since=0.0):
    """Faces. POOF is supplied as 'poof'; since is seconds since ignition."""
    state = state.lower()
    k = _strength(state, t, since, burst="poof")
    q = list(_sconce(tuple(pos), tuple(facing)))
    wick = torch_wick(pos, facing)
    if k:
        q += flame_tongues(t, wick, width=.19, height=.39, power=k, count=5, seed=447)
        q += fx.embers(t, wick + (0, .09, 0), box=(.29, .52, .27), n=5, seed=771)
        q += _smoke(t, wick + (0, .28, 0), width=.065, rise=.44, seed=27)
        if state == "poof":
            q += fx.sparks(float(since), 0, wick, life=.25, n=14, r=.41, seed=813,
                           hot=(255, 223, 144), cool=(203, 93, 45), gravity=.62)
    return _valid(q)


def torch_light(pos, facing, state="unlit", t=0.0, *, since=0.0):
    strength = _strength(state.lower(), t, since, burst="poof")
    if strength == 0:
        return None
    p = torch_wick(pos, facing) + V(facing, float) * .14 + (0, .19, 0)
    return (tuple(p), (255, 157, 91), strength * 2.79)


def _smoke(t, p, *, width, rise, seed):
    q = []
    for i in range(6):
        u = (.61 * t + .297 * i + .027 * seed) % 1
        h = u * rise
        x = width * (.40 * math.sin(3.6 * t + i) + 1.17 * u)
        z = width * .58 * math.sin(t * 2.6 + u * 4.93 + i)
        r = width * (.33 + .57 * u)
        color = hd.mix((130, 112, 116), (60, 70, 91), .49 + .42 * u)
        q += hd.ellip(V(p) + (x, h, z), hd.Ry(i * 1.42 + t), (r, r * .56, r),
                      6, 3, color, closed=False)
    return q


def _flag(origin, facing, t, index):
    r = _wall_frame(facing)
    origin = V(origin, float)
    q = hd.limb(origin + r @ V((-.31, 0, .116)), origin + r @ V((.31, 0, .116)),
                .026, .026, (106, 89, 82), n=7, m=1)
    stripe = (113, 62, 81) if index % 2 else (70, 103, 108)
    for i in range(12):
        u, v = i / 12, (i + 1) / 12
        edges = []
        for x in (u, v):
            wx = -.25 + x * .5
            tip_y = -.49 - .23 * (1 - abs(2 * x - 1))
            move = .125 + (.037 + .028 * math.sin(t * 4.9 + 7 * x + index)) * (1 - abs(2 * x - 1))
            edges.extend((origin + r @ V((wx, 0, .129)), origin + r @ V((wx, tip_y, move))))
        q.append(_face((edges[0], edges[2], edges[3], edges[1]), hd.shade(stripe, .92 + .14 * (i % 3) / 2)))
    return _valid(q)


def _blocks(a, b, inward, seed):
    a, b, n = V(a, float), V(b, float), V(inward, float)
    direction = hd.nz(b - a)
    size = float(np.linalg.norm(b - a))
    r = np.column_stack((direction, (0, 1, 0), np.cross(direction, (0, 1, 0))))
    rng = np.random.default_rng(seed)
    wall = hd.bx(.5 * (a + b) + V((0, CEILING_Y / 2, 0)) - .132 * n,
                 r, (size * .5, CEILING_Y / 2, .09), (44, 51, 70))
    y = 0.
    row = 0
    while y < CEILING_Y - .002:
        height = min(CEILING_Y - y, .29 + .12 * float(rng.random()))
        along = 0.
        while along < size - .014:
            length = min(size - along, .32 + .62 * float(rng.random()))
            center = a + direction * (along + length * .5) + (0, y + height * .5, 0) - .086 * n
            col = hd.shade(STONE[(row + int(rng.integers(0, 5))) % 5], float(rng.uniform(.91, 1.08)))
            wall += hd.bx(center, r, (max(.003, length * .5 - .010),
                                     max(.003, height * .5 - .009), .08 + .02 * float(rng.random())), col)
            along += length
        y += height
        row += 1
    return wall


def _paving(x0, x1, z0, z1, seed):
    rng = np.random.default_rng(seed)
    q = [_face(((x0, -.018, z0), (x1, -.018, z0), (x1, -.018, z1), (x0, -.018, z1)), (43, 48, 66))]
    for j, (a, b) in enumerate(zip(np.linspace(z0, z1, math.ceil((z1 - z0) / .45) + 1),
                                   np.linspace(z0, z1, math.ceil((z1 - z0) / .45) + 1)[1:])):
        x = x0
        while x < x1 - .025:
            step = min(x1 - x, .27 + .48 * float(rng.random()))
            y = -.011 + .011 * float(rng.random())
            p = ((x + .011, y, a + .016), (x + step - .013, y, a + .010),
                 (x + step - .019, y, b - .015), (x + .018, y, b - .012))
            tint = ((60, 64, 84), (71, 72, 88), (77, 76, 90), (65, 70, 91))[(j + int(rng.integers(1, 30))) % 4]
            q.append(_face(p, tint))
            x += step
    return _valid(q)


def _arch(center, angle=0.0):
    center, r = V(center, float), hd.Ry(angle)
    q = []
    for i in range(13):
        a, b = math.pi * i / 13, math.pi * (i + 1) / 13
        ring = [center + r @ V((radius * math.cos(u), 1.995 + radius * math.sin(u), d))
                for d in (-.122, .122)
                for radius, u in ((1.43, a), (1.61, a), (1.61, b), (1.43, b))]
        q += hd.rings_mesh((ring[:4], ring[4:]), TRIM[i % 3])
    for sign in (-1, 1):
        for k in range(6):
            q += hd.bx(center + r @ V((1.49 * sign, .165 + k * .329, 0)), r,
                       (.088, .160, .13), TRIM[k % 3])
    return _valid(q)


def _ink(origin, u, v, label, pix):
    q = []
    c = V(origin, float)
    w = font.width(label, pix)
    for j, ch in enumerate(label):
        for iy, row in enumerate(font.FONT[ch]):
            for ix, bit in enumerate(row):
                if bit == "1":
                    p = c + ((6 * j + ix) * pix - .5 * w) * u - iy * pix * v
                    q.append(_face((p, p + pix * u, p + pix * (u - v), p - pix * v),
                                   (231, 196, 138), emit=True))
    return _valid(q)


@lru_cache(maxsize=1)
def boss_sign():
    x, _, z = DOOR
    normal = V((-1, 0, 0))
    r = _wall_frame(normal)
    center = V((x - .126, 2.93, z))
    q = hd.bx(center, r, (.992, .231, .077), (89, 65, 69))
    q += hd.bx(center + normal * .08, r, (.949, .191, .012), (116, 78, 67))
    q += _ink(center + normal * .097 + r @ V((.015, .099, 0)), -r[:, 0], r[:, 1], "BOSS ROOM", .0225)
    c = center + normal * .101
    skull = ((.638, .028), (.642, .088), (.674, .120), (.771, .120),
             (.804, .083), (.808, .026), (.772, -.001), (.669, -.001))
    q.append(_face((c + r @ V((x, y, 0)) for x, y in skull), (229, 194, 135), emit=True))
    q += hd.bx(c + r @ V((.723, -.021, 0)), r, (.044, .029, .003), (229, 194, 135), emit=True)
    for sign in (-1, 1):
        q += hd.bx(c + r @ V((.723 + .038 * sign, .050, .008)), r @ hd.Rz(sign * .16),
                   (.019, .014, .003), (79, 55, 61), emit=True)
    # Down-arrow painted on the plaque points at the door threshold.
    q += [_face((c + r @ V(p) for p in ((-.72, -.063, 0), (-.90, -.063, 0), (-.81, -.153, 0))),
                (231, 196, 138), emit=True)]
    q += hd.bx(c + r @ V((-.81, -.034, 0)), r, (.031, .053, .003), (231, 196, 138), emit=True)
    return _valid(q)


def boss_door(open_amount=0.0):
    """Single inward-swinging leaf; 0 shut, 1 ninety degrees open."""
    p = V(DOOR_HINGE)
    r = hd.Ry(math.pi * .5 * float(np.clip(open_amount, 0, 1)))
    point = lambda v: p + r @ V(v, float)
    q = []
    for i in range(8):
        z = .109 + i * .244
        q += hd.bx(point((0, 1.32, z)), r, (.098, 1.30, .121), ((105, 72, 60), (118, 78, 61),
                                                              (98, 67, 62))[i % 3])
        q += hd.bx(point((-.104, 1.31, z + .069)), r, (.005, 1.19, .008), (127, 90, 69))
    for y in (.27, 1.30, 2.32):
        q += hd.bx(point((-.113, y, .963)), r, (.033, .086, .995), IRON)
        for i in range(8):
            q += hd.bx(point((-.155, y, .12 + i * .244)), r, (.025, .026, .026), BRASS)
    q += hd.lathe(point((-.154, 1.35, 1.57)), r @ hd.Rz(math.pi / 2),
                  ((.062, 0), (.084, 0), (.078, .029), (.058, .029)), 10, BRASS)
    return q


@lru_cache(maxsize=1)
def _corridor_static():
    floor = _paving(-1.5, 1.5, -.60, 15.5, 536) + _paving(1.50, 13.27, 12.5, 15.5, 814)
    walls, props = [], []
    for i, (_name, a, b, n) in enumerate(_GEOM):
        walls += _blocks(a, b, n, 146 + 7 * i)
    for z in (1.08, 3.66, 6.37, 9.36, 12.35):
        props += _arch((0, 0, z))
    for x in (2.12, 5.94, 9.08, 12.84):
        props += _arch((x, 0, 14), math.pi / 2)
    roof = [_face(((-1.63, CEILING_Y, -.57), (1.63, CEILING_Y, -.57),
                   (1.63, CEILING_Y, 15.57), (-1.63, CEILING_Y, 15.57)), (43, 50, 70)),
            _face(((1.63, CEILING_Y, 12.43), (13.3, CEILING_Y, 12.43),
                   (13.3, CEILING_Y, 15.57), (1.63, CEILING_Y, 15.57)), (43, 50, 70))]
    for lo, hi in ((12.48, 13.055), (15.045, 15.53)):
        walls += hd.bx((13.235, 1.68, .5 * (lo + hi)), I, (.16, 1.68, .50 * (hi - lo)), TRIM[1])
    walls += hd.bx((13.23, 3.11, 14.0), I, (.20, .30, 1.10), TRIM[0])
    props += boss_sign()
    # Wall-side barrels, drains, moss, cracked trim and chipped rubble leave
    # the 1.9 m centre lane free for the moving dolly and the actors.
    rng = np.random.default_rng(371)
    for i, (x, z) in enumerate(((-1.23, 1.0), (1.27, 8.15), (-1.25, 11.13), (3.12, 15.28),
                                (8.7, 12.84), (10.5, 15.12))):
        if i % 3 == 0:
            props += hd.lathe((x, 0, z), I, ((.162, 0), (.229, .22), (.172, .44)),
                              9, (119, 83, 66),
                              colfn=lambda row, j: (111 + 8 * (j % 4), 72 + 6 * (j % 3), 62))
            for y, radius in ((.12, .206), (.32, .212)):
                props += hd.lathe((x, y, z), I, ((radius, 0), (radius, .031)), 9, IRON, cap0=False, cap1=False)
        else:
            props += hd.bx((x, .020, z), I, (.145, .027, .21), (48, 58, 74))
            for a in range(5):
                props += hd.bx((x - .11 + .056 * a, .049, z), I, (.010, .009, .18), TRIM[0])
        for j in range(9):
            p = (x + float(rng.uniform(-.21, .22)), .017, z + float(rng.uniform(-.38, .38)))
            size = float(rng.uniform(.023, .068))
            props += hd.ellip(p, hd.Ry(j), (size, size * .52, size * .73), 6, 3,
                              STONE[(i + j) % 5])
    for i in range(64):
        z = 1.38 + (i * .722) % 13.64
        side = -1 if i % 3 in (0, 1) else 1
        x = side * (1.05 + .29 * ((i * .441) % 1))
        if side > 0 and z > 12.4:
            continue
        y = .001 + .00002 * i
        size = .025 + .056 * ((i * .347) % 1)
        color = ((58, 65, 80), (79, 78, 85), (70, 79, 80), (95, 91, 93))[i % 4]
        props.append(_face(((x - size, y, z), (x, y, z + size * .76), (x + size, y, z - .024)), color))
    return floor, _valid(walls), _valid(roof) + _valid(props)


@lru_cache(maxsize=1)
def _room_static():
    c = V(ROOM_CENTER)
    q, floor = [], []
    n = 34
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        p, s = c + ROOM_RADIUS * V((math.cos(a), 0, math.sin(a))), c + ROOM_RADIUS * V((math.cos(b), 0, math.sin(b)))
        # The clear entry spans the three west-most panels.
        if min(p[0], s[0]) < 13.31 and abs(.5 * (p[2] + s[2]) - 14) < 1.14:
            q += hd.bx(.5 * (p + s) + (0, 3.27, 0), I, (.14, .18, .5 * abs(p[2] - s[2]) + .03), TRIM[0])
        else:
            q += _blocks(p, s, hd.nz(c - .5 * (p + s)), 815 + i)
            if i % 4 == 0:
                post = c + (p - c) * .94 + (0, 1.70, 0)
                r = hd.Ry(-a)
                q += hd.bx(post, r, (.15, 1.70, .19), TRIM[(i // 4) % 3])
                q += hd.bx(post + (0, -1.52, 0), r, (.23, .18, .25), TRIM[1])
        for j, (inner, outer) in enumerate(zip((0, .71, 1.40, 2.08, 2.75, 3.42),
                                               (.71, 1.40, 2.08, 2.75, 3.42, ROOM_RADIUS))):
            coords = [c + V((r * math.cos(u), -.004, r * math.sin(u)))
                      for r, u in ((inner, a), (outer, a), (outer, b), (inner, b))]
            tone = hd.mix((58, 62, 83), STONE[(j * 11 + i * 7) % len(STONE)], .44)
            if j == 4:
                tone = hd.mix(tone, (88, 86, 96), .34)
            floor.append(_face(coords, tone))
    floor += _paving(12.97, 13.45, 13.02, 15.04, 27)
    roof = [_face((c + (0, 3.60, 0), c + (ROOM_RADIUS * math.cos(i * math.tau / n), 3.42,
                                             ROOM_RADIUS * math.sin(i * math.tau / n)),
                    c + (ROOM_RADIUS * math.cos((i + 1) * math.tau / n), 3.42,
                         ROOM_RADIUS * math.sin((i + 1) * math.tau / n))), (38, 48, 71))
            for i in range(n)]
    for i, a in enumerate((-.43, .35, 1.09, 1.88, 2.67, 4.57, 5.41)):
        wall = c + (ROOM_RADIUS - .18) * V((math.cos(a), 0, math.sin(a)))
        direction = hd.nz(c - wall)
        base = wall + (0, 2.84, 0)
        q += _flag(base, direction, 0, 2 * i + 1)
        q += hd.limb(base + (0, .02, 0), base + (0, .33, 0), .020, .017,
                     (102, 94, 100), n=6, m=1)
    for i in range(30):
        a, b = math.tau * i / 30, math.tau * (i + 1) / 30
        ring = ((2.70, a), (2.75, a), (2.75, b), (2.70, b))
        floor.append(_face((c + (r * math.cos(u), .004, r * math.sin(u)) for r, u in ring),
                           (108, 92, 91) if i % 3 == 1 else (91, 90, 103)))
    for x, z in ((15.24, 16.0), (18.83, 16.65), (20.02, 13.22), (15.23, 11.83), (18.74, 11.83)):
        q += hd.lathe((x, .0, z), I, ((.15, 0), (.18, .24), (.129, .34), (.116, .35)), 9, (112, 81, 85))
    return _valid(floor), _valid(q), _valid(roof)


@lru_cache(maxsize=5)
def _brazier_static(base):
    p = V(base)
    q = hd.lathe(p, I, ((.61, 0), (.64, .12), (.49, .29), (.41, .42)), 12, TRIM[0])
    q += hd.lathe(p, I, ((.43, .34), (.67, .53), (1.07, .78), (1.245, .91), (1.25, .965),
                         (1.14, .97), (.98, .80), (.57, .61), (.14, .588)), 20, IRON,
                  colfn=lambda i, j: BRASS if i in (3, 4) else hd.shade(IRON, .87 + .14 * ((j % 4) / 3)))
    for i in range(20):
        a = math.tau * i / 20
        q += hd.bx(p + (1.222 * math.cos(a), .887, 1.222 * math.sin(a)), hd.Ry(-a),
                   (.046, .047, .046), (204, 145, 79) if i % 4 == 0 else (110, 101, 105))
    for i in range(13):
        angle = i * 2.399
        x, z = .70 * math.cos(angle), .63 * math.sin(angle)
        r = hd.Ry(angle) @ hd.Rz(.20 * (i % 3 - 1))
        q += hd.bx(p + (x, .711 + .045 * (i % 4), z), r, (.173, .061, .104), (85, 54, 52))
        q += hd.bx(p + (x, .774 + .045 * (i % 4), z), r, (.155, .015, .073), (112, 73, 59))
    return q


def brazier(base=BRAZIER_CENTER, state="unlit", t=0.0, *, since=0.0):
    q = list(_brazier_static(tuple(base)))
    k = _strength(state.lower(), t, since, burst="whoomp")
    if not k:
        return q
    wick = V(base) + (0, .82, 0)
    q += flame_tongues(t, wick, width=1.61, height=1.31, power=k, count=12, seed=801)
    q += fx.embers(t, wick + (0, .16, 0), box=(1.93, 1.77, 1.67), n=20, seed=422)
    q += _smoke(t, wick + (0, .95, 0), width=.16, rise=.55, seed=716)
    if state.lower() == "whoomp":
        q += fx.sparks(float(since), 0, wick, life=.25, n=25, r=1.20, seed=721)
    return _valid(q)


def brazier_light(base=BRAZIER_CENTER, state="unlit", t=0.0, *, since=0.0):
    power = _strength(state.lower(), t, since, burst="whoomp")
    return (tuple(V(base) + (0, 1.24, 0)), (255, 156, 89), 5.62 * power) if power else None


def _web(top, normal, t, seed):
    o, r = V(top), _wall_frame(normal)
    q = []
    endpoints = [o + r @ V((.40 * math.cos(u), -.36 * math.sin(u), .027))
                 for u in np.linspace(.12, math.pi - .12, 7)]
    knots = [[o + (p - o) * v + r @ V((0, 0, math.sin(2.2 * t + i + seed) * .033 * v))
              for i, p in enumerate(endpoints)] for v in (.33, .57, .80, 1.0)]
    for a, b in zip([o] * 7, knots[-1]):
        q += hd.limb(a, b, .003, .0025, (132, 142, 161), n=4, m=1)
    for ring in knots:
        for a, b in zip(ring, ring[1:]):
            q += hd.limb(a, b, .0024, .0024, (139, 146, 161), n=4, m=1)
    return q


def _ambient(t, *, room=False, rat=True):
    q = []
    points = ((15.0, 13.1), (19.68, 15.14)) if room else ((-1.22, 4.2), (1.14, 8.48), (.90, 13.78), (9.19, 15.17))
    for i, (x, z) in enumerate(points):
        phase = (.79 * t + .341 * i) % 1
        center = V((x, .026 + 3.02 * (1 - phase * phase), z))
        q += hd.ellip(center, I, (.012, .026, .013), 6, 3, (107, 154, 187), closed=False)
        if phase <= .21:
            r = .025 + .48 * phase
            for j in range(12):
                a, b = math.tau * j / 12, math.tau * (j + 1) / 12
                q.append(_face(((x + v * math.cos(u), .021, z + v * math.sin(u))
                                for v, u in ((r, a), (r + .008, a), (r + .008, b), (r, b))),
                               (91, 122, 148), emit=True))
    for i in range(19):
        x = (17.31 + 3 * math.sin(i * 2.39)) if room else (.95 * math.sin(i * 2.39) if i < 11 else 2.7 + 1.32 * (i - 11))
        z = 13.99 + math.cos(i * 2.4) * .88 if room or i >= 11 else 1.7 + 1.1 * i
        y = .36 + 2.43 * ((.073 * t + i * .778) % 1)
        q += hd.ellip((x + .16 * math.sin(t * 1.31 + i), y, z), I,
                      (.015, .019, .015), 5, 3, (111, 114, 142), closed=False)
    for i in range(4):
        if room:
            x, z = 17.3 + 2.2 * math.cos(.8 * t + i), 14.2 + 2.3 * math.sin(.8 * t + i)
        else:
            x, z = .62 * math.cos(1.7 * t + i), 9.8 + (1.65 * t + 1.21 * i) % 4.7
        y = 2.65 + .20 * math.sin(3.4 * t + i)
        o = V((x, y, z))
        flap = .095 + .19 * math.sin(t * 18.6 + i * 1.7)
        for s in (-1, 1):
            q.append(_face((o, o + (s * .15, flap * .45, .037), o + (s * .26, flap, -.055),
                            o + (s * .099, .051, -.167)), (69, 78, 100)))
        q += hd.bx(o + (0, .012, .02), I, (.028, .027, .063), (69, 74, 92))
    for i, (p, n) in enumerate((((-1.42, 3.21, 5.57), (1, 0, 0)),
                                  ((1.41, 3.13, 10.31), (-1, 0, 0)),
                                  ((9.77, 3.18, 15.36), (0, 0, -1)))):
        if not room:
            q += _web(p, n, t, i)
    if rat and not room:
        distance = (t * 1.65) % 7.9
        path = V(RAT_PATH, float)
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        if distance < d[-1]:
            base = tuple(np.interp(distance, d, path[:, axis]) for axis in range(3))
            seg = min(np.searchsorted(d, distance, side="right") - 1, len(d) - 2)
            dx, _, dz = path[seg + 1] - path[seg]
            q += monsters_level.rat(dict(base=base, yaw=math.atan2(dx, dz),
                                         bounce=.12 * abs(math.sin(t * 18.8))), s=.22)
    return _valid(q)


def _params(value):
    return (value, 0.0) if isinstance(value, str) else value


def corridor_environment(t=0.0, *, states=None, door_open=0.0, rat=True):
    """Layer tuple; states maps a torch id to state or (state, seconds since ignition)."""
    states = states or {}
    q = _corridor_static()
    flames, life = [], _ambient(t, rat=rat)
    for name, pos, normal in TORCHES:
        state, since = _params(states.get(name, "unlit"))
        flames.extend(wall_torch(pos, normal, state, t, since=since))
    for i, (p, n) in enumerate((((-1.38, 2.64, 6.68), (1, 0, 0)),
                                  ((1.38, 2.70, 11.28), (-1, 0, 0)),
                                  ((8.11, 2.72, 15.36), (0, 0, -1)),
                                  ((11.01, 2.71, 12.64), (0, 0, 1)))):
        life.extend(_flag(p, n, t, i))
    return (*q, flames, boss_door(door_open), life)


def corridor_lights(t=0., *, states=None, extra=()):
    states = states or {}
    lights = list(NAVY_LIGHTS)
    for name, pos, normal in TORCHES:
        state, since = _params(states.get(name, "unlit"))
        light = torch_light(pos, normal, state, t, since=since)
        if light:
            lights.append(light)
    return (*lights, *extra)


def boss_room_environment(t=0.0, *, fire="unlit", since=0.0, door_open=1.0):
    door_spill = [_face(((13.24, .013, 13.63), (13.24, .013, 14.39),
                          (16.25, .013, 14.61), (15.91, .013, 14.29)),
                         hd.mix((29, 41, 65), (48, 60, 84), .24 + .067 * math.sin(t * 4.2)), emit=True)]
    return (*_room_static(), brazier(BRAZIER_CENTER, fire, t, since=since),
            _ambient(t, room=True, rat=False) + (door_spill if fire == "unlit" and door_open > .42 else []))


def boss_room_lights(t=0.0, *, fire="unlit", since=0.0, door_open=1.0):
    lamps = ((ROOM_LIGHTS[0][0], ROOM_LIGHTS[0][1], .22 + .97 * door_open), ROOM_LIGHTS[1])
    light = brazier_light(BRAZIER_CENTER, fire, t, since=since)
    return (*lamps, light) if light is not None else lamps

