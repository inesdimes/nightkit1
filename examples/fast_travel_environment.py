"""Fast Travel's procedural bridge valley and arrival village.

World units are metres, +Y up, each scene's portal threshold is at the
origin and its front faces +Z. The bridge approaches from +Z. The village
arrival walks toward +Z. Both use deck/ground Y=0 and the same daylight.
bridge_environment(t) and village_environment(t) return zrender layers.
Treat cached static layers as read-only. t is scene time in seconds.
Run from the repository with python -m examples.fast_travel_environment.
"""

from functools import lru_cache
import math

import numpy as np

from examples import dragon_taxes as world
from examples import fast_travel_assets as assets
from nightkit import hd
from nightkit.engine import tiled_plane

I = np.eye(3)
SKY = (175, 208, 229)
SUN = ((-16, 23, 13), (255, 241, 210), 14.0)
GRASS = ((110, 145, 78), (125, 153, 84), (96, 132, 80), (141, 161, 89))
ROCK = ((111, 119, 113), (130, 132, 120), (99, 108, 107), (151, 145, 124))
ROAD = ((159, 144, 110), (174, 156, 119), (151, 136, 106))
PAVING = ((153, 144, 125), (169, 156, 135), (146, 142, 128), (179, 164, 137))
WATER = ((62, 132, 154), (65, 138, 158), (70, 143, 161), (72, 146, 165))
CLOTH = (46, 110, 133)
TRIM = (232, 177, 90)
WOOD = (103, 72, 46)
RIVER_Y = -2.60
FOUNTAIN = (3.55, 0.0, 3.75)
ARRIVAL_WALK_HALF_WIDTH = 1.78
ARRIVAL_RUNOUT_Z = 5.20


def _face(points, color, *, emit=False):
    face = hd.face(points, color, emit=emit)
    if face is not None and emit:
        face["nobias"] = True
    return face


def _bank_edge(x, side):
    if side > 0 and abs(x) <= 2.25:
        return assets.BRIDGE_JOIN_Z
    base = assets.BRIDGE_JOIN_Z if side > 0 else -3.95
    return base + side * (0.42 * math.sin(x * 0.26) + 0.58 * math.sin(x * 0.101))


def _banks():
    faces = []
    xs = (-48, -40, -32, -24, -17, -11, -6, -2.25, 0, 2.25, 6, 11, 17, 24, 32, 40, 48)
    shore_rows = (0.0, 1.45, 4.5, 9.0, 16.0, 28.0)

    def point(x, row, side):
        z = _bank_edge(x, side) + side * shore_rows[row]
        h = max(0.0, 0.25 * math.sin(x * 0.29 + row) + 0.11 * row)
        if (side > 0 and abs(x) <= 2.25) or row == 0:
            h = 0
        return (x, h - 0.025, z)

    for side in (-1, 1):
        for i, (lo, hi) in enumerate(zip(xs, xs[1:])):
            a, b = point(lo, 0, side), point(hi, 0, side)
            mid_a = (a[0], -0.92, a[2] - side * 0.18)
            mid_b = (b[0], -0.92, b[2] - side * 0.18)
            foot_a = (a[0], RIVER_Y - 0.07, a[2] - side * 0.79)
            foot_b = (b[0], RIVER_Y - 0.07, b[2] - side * 0.79)
            for j, quad in enumerate(((a, b, mid_b, mid_a), (mid_a, mid_b, foot_b, foot_a))):
                faces.append(_face(quad[:3], ROCK[(i + j) % 4]))
                faces.append(_face((quad[0], quad[2], quad[3]), ROCK[(i + j + 1) % 4]))
            for row in range(len(shore_rows) - 1):
                corners = (point(lo, row, side), point(hi, row, side),
                           point(hi, row + 1, side), point(lo, row + 1, side))
                faces.append(_face(corners[:3], GRASS[(i + row * 2) % 4]))
                faces.append(_face((corners[0], corners[2], corners[3]), GRASS[(i + row * 2 + 1) % 4]))
    return faces


def _hills(z_shift):
    faces = []
    for i, (x, z, size) in enumerate(((-39, -37, 15), (-17, -42, 19), (7, -47, 17), (31, -40, 20),
                                      (-38, 30, 17), (37, 42, 22), (-43, 2, 12), (50, -8, 19))):
        faces += hd.ellip((x, -1.2, z + z_shift), hd.Ry(i * 0.44), (size, size * 0.43, size * 0.62),
                          8, 5, ((84, 132, 116), (100, 146, 125), (115, 151, 132))[i % 3],
                          v1=math.pi / 2, closed=False)
    return faces


@lru_cache(maxsize=1)
def _clouds():
    faces = []
    for i, (x, y, z) in enumerate(((-29, 12, -35), (-5, 13, -43), (24, 11, -37),
                                    (-40, 14, -5), (36, 13, -14), (-12, 17, 44))):
        for j in range(3):
            center = (x + (j - 1) * 3.0, y + (1.15 if j == 1 else 0.0), z)
            pieces = hd.ellip(center, hd.Ry(i * 0.88), (4.5 - 0.5 * j, 0.96, 1.65),
                              8, 4, (207, 225, 233), closed=False)
            for face in pieces:
                face["emit"] = True
            faces += pieces
    return faces


def _stand_of_trees(points):
    faces = []
    for i, (x, z, height) in enumerate(points):
        faces += world.tree(x, z, height, col=((55, 106, 69), (74, 122, 76), (92, 130, 72))[i % 3],
                            trunk=(112, 83, 54), seed=i + 13)
    return faces


def _flagpole(base, height):
    x, y, z = base
    return (hd.limb(base, (x, y + height, z), 0.046, 0.031, WOOD, n=6, m=1)
            + hd.bx((x, y + height + 0.02, z), hd.Rz(math.pi / 4), (0.054, 0.054, 0.054), TRIM))


def _flag(base, height, t, phase=0.0):
    x, y, z = base
    vertices = []
    for u in (0.0, 0.25, 0.50, 0.75, 1.0):
        sway = 0.22 * u * math.sin(3.9 * t - 5.4 * u + phase)
        drop = 0.070 * u * math.sin(3.9 * t - 4.6 * u + phase)
        top = (x + 0.83 * u, y + height - 0.12 + drop, z + sway)
        trim = (top[0], top[1] - 0.10 * (1 - 0.4 * u), top[2])
        lower = (top[0], top[1] - 0.37 * (1 - 0.70 * u), top[2])
        vertices.append((top, trim, lower))
    faces = []
    for a, b in zip(vertices, vertices[1:]):
        for i, color in enumerate((TRIM, CLOTH)):
            faces.append(_face((a[i], b[i], b[i + 1]), color))
            faces.append(_face((a[i], b[i + 1], a[i + 1]), color))
    return faces


def _split_rail(start, end, *, posts=4, height=0.82):
    a, b = np.array(start, dtype=float), np.array(end, dtype=float)
    faces = []
    for i in range(posts):
        base = a + (b - a) * i / (posts - 1)
        faces += hd.bx(base + (0, height / 2, 0), I, (0.067, height / 2, 0.067), WOOD)
    for y in (height * 0.45, height * 0.82):
        faces += hd.limb(a + (0, y, 0), b + (0, y, 0), 0.043, 0.043, (125, 89, 57), n=4, m=1)
    return faces


def _ridge_tower(x, z, base_y=0.0):
    faces = hd.lathe((x, base_y, z), I, ((0.76, 0), (0.72, 2.95), (0.82, 3.14)), 8, ROCK[1])
    faces += hd.lathe((x, base_y + 3.14, z), hd.Ry(0.38), ((0.95, 0), (0.06, 1.58)), 8, (176, 94, 62))
    for yaw in (0, math.pi / 2, math.pi):
        front = hd.Ry(yaw)[:, 2]
        faces += hd.decal(np.array((x, base_y + 2.48, z)) + 0.74 * front, front, (0, 1, 0),
                          0.19, 0.36, (64, 52, 43))
    return faces


@lru_cache(maxsize=1)
def _bridge_world_static():
    river = tiled_plane(-49, 49, -8, 17, RIVER_Y, 3.0, lambda i, j: WATER[(i * 3 + j * 2) % 4])
    banks = _banks()
    hills = _hills(0)
    props = _stand_of_trees((
        (-6.0, -3.2, 4.9), (-8.9, -4.3, 5.8), (-3.5, -5.2, 3.9), (-10.0, -8.0, 6.2),
        (4.7, -5.1, 4.25), (8.3, -5.4, 5.9), (11.4, -7.3, 6.5), (17, -9, 5.8),
        (-6.2, 12.2, 4.8), (-9.7, 14.2, 5.9), (4.6, 11.8, 4.2), (7.4, 15.2, 6.0),
        (-16, -8, 5.6), (-20, -11, 7.2), (21, -10, 7.0), (26, -6, 5.1),
    ))
    props += _ridge_tower(-12.6, -11.5)
    for x, z, w, d, h, roof in ((-9.6, -12.6, 3.0, 2.4, 2.2, (164, 86, 60)),
                              (-15.4, -14.2, 3.2, 2.9, 2.5, (186, 103, 72)),
                              (-5.6, -13.8, 2.8, 2.6, 2.1, (125, 93, 67))):
        props += world.house(x, z, math.pi, w, d, h, (213, 194, 156), roof)
    for x, z, sx, sy, sz in ((-4.3, -2.75, 1.65, 1.52, 1.05), (3.7, -2.8, 1.38, 1.44, 1.16),
                              (8.2, 9.8, 1.77, 1.18, 1.37), (-7.2, 9.6, 1.27, 1.13, 0.92),
                              (-11.0, -2.55, 1.21, 0.8, 0.88), (1.6, -2.79, 0.54, 0.57, 0.72)):
        props += hd.ellip((x, -1.54, z), hd.Ry(x * 0.34), (sx, sy, sz), 7, 4, ROCK[int(abs(x)) % 4])
    # A worn approach leads from the far shore to the toll shelter and into the trees.
    props += tiled_plane(-1.20, 1.20, assets.BRIDGE_JOIN_Z, 27.0, 0.003, 0.80,
                         lambda i, j: ROAD[(i + 2 * j) % 3])
    props += world.house(-3.25, 14.0, math.pi / 2, 2.60, 2.30, 2.05, (203, 183, 146), (148, 82, 55))
    props += _split_rail((2.35, 0.0, 11.2), (2.35, 0.0, 16.6), posts=5)
    props += _split_rail((-2.20, 0.0, 11.2), (-2.20, 0.0, 13.1), posts=3)
    for side in (-1, 1):
        for row in range(4):
            for course in range(5):
                z = -1.15 + course * 0.85 + 0.095 * (row % 2)
                props += hd.bx((side * 2.057, -0.55 - 0.41 * row, z), I,
                               (0.038, 0.186, 0.407), ROCK[(row + 2 * course) % 4])
    props += _flagpole((-1.87, 0.0, -0.84), 2.80)
    props += _flagpole((2.65, 0.0, 11.55), 3.00)
    return (_clouds(), hills, river, banks, props)


def _river_motion(t):
    faces = []
    for i in range(76):
        x = -45.0 + (i * 9.36 + t * (1.60 + 0.08 * (i % 5))) % 90.0
        z = -2.85 + (i * 1.923) % 12.9
        length = 0.38 + (i % 9) * 0.115
        width = 0.023 + (i % 3) * 0.021
        y = RIVER_Y + 0.009
        color = (158, 211, 207) if i % 6 == 0 else (91, 159, 176)
        faces.append(_face(((x - length, y, z), (x + length * 0.72, y, z + 0.03),
                            (x + length * 0.42, y, z + width + 0.03), (x - length * 0.54, y, z + width)),
                           color, emit=True))
    return faces


def bridge_environment(t=0.0):
    """River, banks and toll approach. Add the bridge, slabs and portal separately."""
    return (*_bridge_world_static(), _river_motion(t), world.birds(t),
            _flag((-1.87, 0.0, -0.84), 2.80, t), _flag((2.65, 0.0, 11.55), 3.00, t, 0.8))


def _fountain_stone():
    x, y, z = FOUNTAIN
    basin = ((0.98, 0.02), (1.08, 0.10), (1.04, 0.48), (1.11, 0.55),
             (1.08, 0.63), (0.91, 0.63), (0.91, 0.29), (0.66, 0.16))
    faces = hd.lathe(FOUNTAIN, I, basin, 12, assets.STONE[1], cap0=False, cap1=False)
    faces += hd.lathe(FOUNTAIN, I, ((0.34, 0.17), (0.28, 0.88), (0.47, 0.95), (0.49, 1.04),
                                     (0.40, 1.16), (0.14, 1.20)), 10, assets.STONE[2])
    faces += hd.lathe((x, y + 0.456, z), I, ((0.91, 0), (0.915, 0.01)), 12,
                     (55, 128, 145), cap0=False, cap1=True)
    return faces


def _fountain_flow(t):
    cx, cy, cz = FOUNTAIN
    faces = []
    for stream in range(5):
        angle = stream * math.tau / 5
        for i in range(7):
            u = (0.143 * i + t * 1.85) % 1.0
            r = 0.25 + 0.56 * u
            x = cx + r * math.cos(angle)
            z = cz + r * math.sin(angle)
            y = cy + 1.13 + 0.54 * u - 1.19 * u * u
            half = 0.027 + 0.012 * u
            faces += hd.bx((x, y, z), hd.Ry(angle), (half, half * 1.28, half), (178, 228, 220), emit=True)
    for i in range(10):
        angle = i * math.tau / 10
        a = 0.44 + 0.36 * ((t * 0.80 + 0.11 * i) % 1.0)
        points = [(cx + r * math.cos(u), cy + 0.47, cz + r * math.sin(u))
                  for r, u in ((a, angle), (a + 0.017, angle), (a + 0.017, angle + 0.26), (a, angle + 0.26))]
        faces.append(_face(points, (147, 202, 198), emit=True))
    return faces


def _stall():
    x, z = -4.38, 4.20
    faces = hd.bx((x, 0.86, z), I, (0.47, 0.061, 0.85), WOOD)
    for dx in (-0.45, 0.45):
        for dz in (-0.79, 0.79):
            faces += hd.bx((x + dx, 1.18, z + dz), I, (0.052, 1.18, 0.052), WOOD)
    for i in range(7):
        zz = z + (i - 3) * 0.28
        faces += hd.bx((x + 0.04, 2.30, zz), hd.Rz(-0.23), (0.60, 0.034, 0.141), CLOTH if i % 2 else (227, 200, 147))
    for i in range(9):
        xx = x + (-0.15 if i < 5 else 0.14)
        zz = z + 0.14 * (i % 5 - 2)
        faces += hd.ellip((xx, 0.98, zz), I, (0.081, 0.063, 0.080), 6, 4,
                          ((197, 85, 55), (167, 150, 66), (207, 135, 57))[i % 3])
    return faces


@lru_cache(maxsize=1)
def _village_world_static():
    hills = _hills(4.0)
    ground = tiled_plane(-29, 29, -29, 32, -0.027, 2.25,
                         lambda i, j: GRASS[(i * 3 + j + j // 2) % 4])
    ground += tiled_plane(-6.5, 6.5, -5.6, 8.15, -0.012, 0.72,
                          lambda i, j: PAVING[(i * 7 + j + i // 3) % 4])
    ground += tiled_plane(-1.35, 1.35, 8.17, 26.0, -0.009, 0.80, lambda i, j: ROAD[(i * 3 + j) % 3])
    orchard = _stand_of_trees(((-8, 8.8, 4.3), (-10, 11.2, 5.3), (-6.1, 13.2, 4.7), (-4.2, 17.6, 5.5),
                               (7.6, 10, 4.5), (8.7, 14.9, 5.8), (10.2, 6.5, 5.7),
                               (-8.3, -8.8, 6.2), (7.8, -10.9, 5.2), (11.3, -7.8, 5.9)))
    buildings = []
    houses = (
        (-5.90, -1.20, -math.pi / 2, 4.1, 3.0, 2.60, (236, 217, 178), (165, 89, 64)),
        (6.10, 0.10, math.pi / 2, 4.4, 3.3, 2.48, (229, 212, 174), (152, 81, 57)),
        (-5.84, 6.80, -math.pi / 2, 3.8, 3.1, 2.34, (217, 199, 167), (148, 93, 61)),
        (6.30, 6.58, math.pi / 2, 4.0, 3.0, 2.54, (237, 215, 176), (180, 104, 70)),
        (-3.99, -7.20, math.pi, 3.9, 3.1, 2.53, (221, 207, 174), (152, 74, 54)),
        (3.40, -8.05, math.pi, 4.1, 3.7, 2.75, (240, 221, 186), (179, 99, 66)),
        (-4.70, 11.7, -math.pi / 2, 3.5, 2.7, 2.10, (214, 199, 164), (142, 94, 64)),
    )
    for house in houses:
        buildings += world.house(*house)
    buildings += _ridge_tower(8.70, -11.30)
    props = _fountain_stone() + _stall()
    props += _flagpole((-2.75, 0, -0.48), 3.25)
    props += _flagpole((4.52, 0, 6.45), 3.18)
    props += _split_rail((-6.5, 0.0, 9.1), (-1.95, 0.0, 9.1), posts=5)
    props += _split_rail((1.95, 0.0, 9.1), (5.8, 0.0, 9.1), posts=5)
    for x, z, size in ((-5.18, 3.23, 0.26), (-5.29, 2.58, 0.32), (4.72, 6.92, 0.25),
                       (4.51, -0.75, 0.31), (-4.35, -1.86, 0.24)):
        props += hd.lathe((x, 0, z), I, ((size * 0.83, 0.0), (size, 0.22), (size * .87, 0.44)),
                          8, (147, 102, 66))
        for y in (0.09, 0.37):
            props += hd.limb((x, y - .022, z), (x, y + .022, z), size * .96, size * .96,
                            (84, 75, 61), 8, 1)
    # Wet cobbles just outside the arrival ring, where the knight can slip.
    for i in range(7):
        x = 2.05 + (i % 3) * 0.19
        z = 3.22 + (i // 3) * 0.18
        props += hd.ellip((x, -0.004, z), hd.Ry(i * 0.68), (0.16, 0.009, 0.096),
                          7, 4, (103, 134, 137), v1=math.pi / 2, closed=False)
    return (_clouds(), hills, ground, orchard, buildings, props)


def _market_villager(t):
    phase = t * 0.61
    x = -3.25 + 0.27 * math.cos(phase)
    z = 3.84 + 1.43 * math.sin(phase)
    dx, dz = -0.27 * math.sin(phase), 1.43 * math.cos(phase)
    speed = 0.61 * math.hypot(dx, dz)
    pose = dict(base=(x, 0, z), yaw=math.atan2(dx, dz), walk=t * 4.2,
                stride=0.075 + 0.28 * speed, lift=0.055, lean=0.04,
                head=(-0.12, 0.04, 0), rgrip=0.48, eyes="open", mouth="neutral")
    return hd.human(world.VIL2, pose)


def _chimney_smoke(t):
    faces = []
    for x, z, yaw, w, d, h in ((-5.90, -1.20, -math.pi / 2, 4.1, 3.0, 2.60),
                                 (6.10, 0.10, math.pi / 2, 4.4, 3.3, 2.48),
                                 (-5.84, 6.80, -math.pi / 2, 3.8, 3.1, 2.34)):
        top = np.array((x, 0, z)) + hd.Ry(yaw) @ np.array((0.30 * w, h + 0.45 * w + 0.53, 0.20 * d))
        for j in range(3):
            u = (t * 0.38 + j / 3 + 0.08 * x) % 1
            if 0.07 < u < 0.95:
                radius = 0.14 + 0.26 * u
                position = top + (0.77 * u, 0.12 + 1.34 * u, 0.16 * u)
                cloud = hd.ellip(position, hd.Ry(j), (radius, radius * 0.59, radius * 0.72), 7, 3,
                                 hd.mix((191, 201, 205), SKY, u), closed=False)
                for face in cloud:
                    face["emit"] = True
                faces += cloud
    return faces


def village_environment(t=0.0, *, villager=True):
    """Arrival square with a clear central runout; attach the arrival portal separately."""
    layers = (*_village_world_static(), _fountain_flow(t), _chimney_smoke(t), world.birds(t),
              _flag((-2.75, 0, -0.48), 3.25, t), _flag((4.52, 0, 6.45), 3.18, t, 1.2))
    return (*layers, _market_villager(t)) if villager else layers


def _look(t, stage, *, closed=False):
    """Preview layers. Story animation and the full edit are downstream."""
    if stage == "bridge":
        slabs = [assets.bridge_slab("first"), assets.bridge_slab("last")]
        if closed:
            slabs[0] = assets.bridge_slab("first", offset=(0.12, -1.32, 0.12), pitch=0.54, roll=0.12)
        return (*bridge_environment(t), assets.bridge_static(), *slabs, assets.portal_arch(),
                assets.portal_energy(time=t, openness=0 if closed else 1, combat=1 if closed else 0))
    return (*village_environment(t), assets.portal_arch(), assets.portal_energy(time=t))


def _preview_cast(knight_base, troll_base, yaw):
    from examples import bridge_troll, quest_egg_assets, skeleton_archer_assets

    knight_base = np.array(knight_base, dtype=float)
    r = hd.Ry(yaw)
    shield_center = knight_base + r @ np.array((-0.27, 0.84, 0.22))
    shield_rotation = hd.Ry(yaw - 0.67) @ hd.Rx(0.12)
    shield_grip = shield_center + shield_rotation @ np.array((-0.16, 0.0, -0.112))
    knight_pose = dict(base=tuple(knight_base), yaw=yaw, lean=0.09, eyes="open", mouth="grit",
                       lf=(-0.15, 0.038, 0.24), rf=(0.14, 0.075, -0.24), lh_w=tuple(shield_grip),
                       lpalm=tuple(-shield_rotation[:, 2]), lpalm_local=False, lpole_c=(-1, -0.35, 0),
                       lgrip=0.65)
    troll_yaw = yaw + 0.30
    troll_pose = dict(base=troll_base, yaw=troll_yaw, lean=0.08, eyes="open", mouth="neutral",
                      lf=(-0.22, 0.05, -0.20), rf=(0.23, 0.08, 0.25),
                      rh=(0.40, 1.27, 0.35), lh=(-0.45, 1.14, 0.27), rgrip=0.76)
    knight = quest_egg_assets.knight(knight_pose)
    troll = bridge_troll.troll(troll_pose)
    club_grip = troll_pose["_rwrist"] + 0.09 * troll_pose["_rdir"]
    club = assets.troll_club(club_grip, hd.Ry(troll_yaw) @ hd.Rz(-0.36) @ hd.Rx(-0.54))
    medal = assets.medallion(knight_base + r @ np.array((0.25, 0.71, 0.17)), r @ hd.Rz(0.24))
    return (troll, club, knight, skeleton_archer_assets.shield(shield_center, shield_rotation, damage=0), medal)


def _write_preview(output, clip):
    from PIL import Image, ImageDraw
    from nightkit.engine import Camera, Renderer
    from nightkit.zraster import zrender

    renderer = Renderer(270, 480, fog=SKY)
    lighting = [SUN, ((8, 9, -3), (196, 219, 230), 2.5)]

    def frame(position, target, layers, fov):
        picture, _ = zrender(renderer, Camera.look(position, target), layers, lights=lighting,
                             ambient=0.69, fog_start=11, fog_end=54, fov=fov)
        return picture

    open_ = _look(0.85, "bridge")
    closed = _look(1.65, "bridge", closed=True)
    village = _look(0.95, "village")
    bridge_cast = _preview_cast((0.32, 0, 1.35), (-0.79, 0, 2.31), 2.18)
    village_cast = _preview_cast((0.33, 0, 2.42), (-0.74, 0, 1.16), 0.25)
    shots = (
        ("THE RIVER VALLEY", frame((10.6, 6.8, 13.2), (-1.5, 0.10, 2.0), open_, 57)),
        ("PORTAL / APPROACH", frame((1.93, 1.50, 1.02), (0, 1.30, 1.34), (*open_, *bridge_cast), 67)),
        ("PORTAL / LOCKED", frame((5.8, 2.45, 3.8), (0, 1.15, 1.0), (*closed, *bridge_cast), 58)),
        ("THE VILLAGE SQUARE", frame((0.25, 4.91, 11.45), (0, 0.82, 2.85), village, 74)),
        ("ARRIVAL / CHARACTERS", frame((1.85, 1.70, 5.20), (0, 1.20, 1.82), (*village, *village_cast), 65)),
        ("THE FOUNTAIN", frame((0.80, 2.15, 7.45), (2.80, 0.99, 3.05), village, 56)),
    )
    sheet = Image.new("RGB", (3 * 270, 2 * 502), (28, 29, 31))
    labels = ImageDraw.Draw(sheet)
    for i, (label, panel) in enumerate(shots):
        x, y = i % 3 * 270, i // 3 * 502
        sheet.paste(panel, (x, y))
        labels.text((x + 10, y + 484), label, fill="white")
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    if clip:
        _write_motion(clip, frame)


def _write_motion(path, frame):
    import subprocess

    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
           "-video_size", "270x480", "-framerate", "12", "-i", "-", "-an", "-c:v", "libx264",
           "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path))
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for stage in ("bridge", "village"):
            for index in range(24):
                t = index / 12
                if stage == "bridge":
                    position, target = (9.0 - 0.36 * t, 5.08, 11.4 - 0.18 * t), (-1.0, 0.12, 2.1)
                else:
                    position, target = (0.25 + 0.22 * t, 2.55, 9.95 - 0.45 * t), (1.20 + 0.59 * t, 1.00, 3.09)
                encoder.stdin.write(frame(position, target, _look(t, stage), 59).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg could not encode the environment preview")


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/fast_travel_environment.png"))
    parser.add_argument("--clip", type=Path, help="Optional 4-second viewport preview")
    args = parser.parse_args()
    _write_preview(args.out, args.clip)
