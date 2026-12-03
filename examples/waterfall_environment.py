"""Waterfall production sets and viewport previews, in metres with +Y up.

Basin, cave and dungeon are independent coordinate spaces. The lens side of
the basin is +Z; the cave viewer enters from +Z. Layer builders take scene
seconds t. Treat cached static layers as read-only. Creatures and story
animation are staged separately except the ambient fisherman and dungeon rat.
Run from the repository with python -m examples.waterfall_environment.
"""

from functools import lru_cache
import math

import numpy as np

from examples import dragon_taxes as landscape
from examples import waterfall_assets as a
from nightkit import fx, hd
from nightkit.engine import tiled_plane, transform

I = np.eye(3)
SKY = (170, 207, 228)
SUN = ((-11.0, 18.0, 12.0), (255, 231, 194), 16.5)
BASIN_LIGHTS = (SUN, ((4.3, 7.0, 3.6), (176, 221, 235), 2.1))
CAVE_FOG = (30, 43, 40)
CAVE_LIGHTS = (((0, 2.8, 4.4), (148, 221, 214), 2.65),
               ((0, 2.82, -3.15), (255, 221, 159), 3.70),
               ((1.57, 1.19, -2.43), (255, 193, 92), 2.83),
               ((-1.07, .90, -1.76), (250, 181, 81), 1.45),
               ((-.37, 2.13, -5.15), (251, 195, 113), 2.10),
               ((2.64, 1.26, -4.24), (120, 195, 173), .85))
DUNGEON_FOG = (32, 43, 66)
BED_Y = 0.0
POOL_Y = .49
FALLS_TOP_Y = POOL_Y + 6.50
FALLS_WIDTH = 3.52
KNIGHT_SPOT = (.86, BED_Y, 2.79)
DOCK_SEAT = (-4.18, .99, .72)
FALLS_LIP = (.16, FALLS_TOP_Y, -1.72)
LEDGES = ((.86, .94, -.88), (-.62, 2.10, -.96), (.55, 3.34, -1.04),
          (-.59, 4.57, -1.15), (.53, 5.76, -1.28), FALLS_LIP)
CURTAIN_PATH = ((2.17, .65, .62), (2.21, .72, -.37), (1.99, .79, -1.19),
                (1.66, .86, -2.02), (1.37, .89, -2.82))
CAVE_ENTRY = (.40, 0, 4.53)
TOUCH_NEST = (1.62, .93, -2.42)
CHEST_SPOT = (.76, 0, -3.30)
DOLLY_START = (-.37, .91, 3.67)
RAT_PATH = ((-1.74, 0, .94), (-.21, 0, .56), (1.48, 0, -.48), (1.80, 0, -2.0))
TORCH = (-.97, 1.98, -3.96)
CORNER_TORCH = (1.32, 1.76, -3.96)
TORCH_PUDDLE = (.86, .007, -2.52)
ROCK = ((94, 122, 121), (116, 139, 128), (139, 148, 128), (104, 127, 118), (150, 153, 131))
MOSS = ((92, 132, 62), (111, 150, 71), (130, 165, 79), (76, 120, 74))
WATER = ((62, 130, 151), (72, 147, 165), (77, 151, 164), (88, 159, 168))
FLOWERS = ((244, 194, 82), (226, 128, 165), (177, 137, 221), (244, 222, 150))
SHELF_ROCK = ((47, 75, 69), (57, 83, 73), (76, 82, 63), (61, 68, 59))
CAVE_GROUND = ((52, 66, 54), (56, 72, 58), (48, 64, 56), (63, 73, 59), (56, 67, 55))
CAVE_MOSS = ((69, 99, 53), (82, 113, 58), (98, 119, 58), (64, 93, 53))
DUNGEON_STONE = ((75, 89, 112), (94, 106, 127), (105, 115, 133), (67, 81, 105))


def _v(p):
    return np.asarray(p, dtype=float)


def _face(points, color, *, emit=False):
    q = hd.face(points, color, emit=emit)
    if q is not None and emit:
        q["nobias"] = True
    return q


def _filtered(faces):
    return [f for f in faces if f is not None]


def _polar(center, radius, angle, height=0):
    x, y, z = center
    return (x + radius * math.cos(angle), y + height, z + radius * math.sin(angle))


def _ring(center, r, width, color, *, sides=22, emit=False):
    if r <= width:
        return []
    faces = []
    for i in range(sides):
        start, end = math.tau * i / sides, math.tau * (i + 1) / sides
        faces.append(_face([_polar(center, d, u) for d, u in
                            ((r - width, start), (r, start), (r, end), (r - width, end))],
                           color, emit=emit))
    return _filtered(faces)


def _rock(center, radii, k, *, cave=False):
    colors = SHELF_ROCK if cave else ROCK
    return hd.ellip(center, hd.Ry(k * 1.21), radii, 7, 5, colors[k % len(colors)],
                    deform=lambda p: p * (1 + .097 * math.sin(8 * p[0] + k) * math.cos(9 * p[1])),
                    colfn=lambda i, j, p: colors[(k + i // 3 + j // 2) % len(colors)])


def _shelf(point, rx=.48, rz=.39, *, cave=False, seed=0):
    x, y, z = point
    q = _rock((x, y - .16, z), (rx * 1.11, .23, rz * 1.20), seed, cave=cave)
    # The topper reaches the published landing Y exactly.
    palette = SHELF_ROCK if cave else ROCK
    vertices = [(x + rx * math.cos(math.tau * i / 7), y, z + rz * math.sin(math.tau * i / 7))
                for i in range(7)]
    q.append(_face(vertices, palette[(seed + 2) % len(palette)]))
    for i, start in enumerate(vertices):
        end = vertices[(i + 1) % len(vertices)]
        lower = lambda p: (x + (p[0] - x) * .91, y - .24, z + (p[2] - z) * .91)
        q.append(_face((start, end, lower(end), lower(start)), palette[(seed + i) % len(palette)]))
    return _filtered(q)


def _plant(base, height, phase, t, *, flower=None, cattail=False):
    origin = _v(base)
    swing = .13 * height * math.sin(2.8 * t + phase)
    tip = origin + _v((swing, height, .35 * swing))
    mid = origin + .57 * (tip - origin)
    green = (98, 147, 72)
    faces = hd.limb(origin, mid, .012, .009, green, n=4, m=1)
    faces += hd.limb(mid, tip, .009, .006, green, n=4, m=1)
    for side, u in ((1, .35), (-1, .53)):
        root = origin + u * (tip - origin)
        out = root + _v((side * height * .27, height * .18, .03))
        faces.append(_face((root, .51 * (root + out) + (0, 0, .041), out,
                            .51 * (root + out) - (0, 0, .041)), MOSS[(int(phase * 2) + (side > 0)) % 4]))
    if flower is not None:
        for i in range(5):
            u = i * math.tau / 5
            c, s = math.cos(u), math.sin(u)
            faces.append(_face((tip, tip + (.029 * c - .018 * s, .017, .029 * s + .018 * c),
                                tip + (.058 * c, .013, .058 * s),
                                tip + (.029 * c + .018 * s, .019, .029 * s - .018 * c)), flower))
        faces += hd.ellip(tip, I, (.015, .019, .015), 5, 3, (239, 165, 64))
    if cattail:
        faces += hd.limb(tip + (0, -.091, 0), tip + (0, .035, 0), .028, .021,
                         (129, 84, 52), n=6, m=1)
    return _filtered(faces)


def _fern(p, size, turn):
    p, r = _v(p), hd.Ry(turn)
    faces = []
    for f in range(5):
        az = math.tau * f / 5
        v = r @ _v((math.cos(az), .53, math.sin(az))) * size
        side = r @ _v((-math.sin(az), 0, math.cos(az))) * size
        for j in range(1, 5):
            u = j / 5
            root = p + v * u + (0, .36 * size * math.sin(u * math.pi), 0)
            point = p + v * (u + .22) + (0, .29 * size * math.sin((u + .22) * math.pi), 0)
            faces.append(_face((root, .5 * (root + point) + .19 * side * (1 - u), point,
                                .5 * (root + point) - .19 * side * (1 - u)), MOSS[(f + j) % 4]))
    return _filtered(faces)


def _bank_mesh():
    faces = []
    zs = (-6.4, -4.4, -2.55, -.75, 1.35, 3.2, 5.7, 8.7, 12.9, 18.0, 26.0)
    widths = (4.10, 4.35, 4.52, 4.7, 4.55, 4.13, 3.32, 2.58, 2.14, 2.68, 3.34)
    for side in (-1, 1):
        for i, (z, next_z) in enumerate(zip(zs, zs[1:])):
            def points(row, z_value):
                width = widths[row] + .21 * side * math.sin(row * 1.23)
                return ((side * (width - .18), POOL_Y - .075, z_value),
                        (side * (width + .58), .67 + .063 * math.sin(row * 1.15), z_value),
                        (side * (width + 2.65), .92 + .2 * math.cos(row + side), z_value),
                        (side * 21.0, 2.6 + .65 * math.sin(row * .85), z_value))
            arow, brow = points(i, z), points(i + 1, next_z)
            for j in range(3):
                points4 = (arow[j], arow[j + 1], brow[j + 1], brow[j])
                colors = ROCK if j == 0 else MOSS
                faces.append(_face(points4[:3], colors[(i + j) % 4]))
                faces.append(_face((points4[0], points4[2], points4[3]), colors[(i + j + 1) % 4]))
    return _filtered(faces)


@lru_cache(maxsize=1)
def _basin_static():
    ground = _bank_mesh()
    water = tiled_plane(-6.8, 6.8, -5.90, 28, POOL_Y, 2.74,
                        lambda i, j: WATER[(i * 3 + j + j // 4) % 4])
    cliff = []
    rocks = (
        (-3.2, 1.79, -2.10, 1.26, 2.07, 1.11), (-3.4, 4.76, -2.32, 1.27, 2.25, 1.30),
        (-2.05, 6.72, -2.95, 1.66, .67, 1.69), (-.67, 5.52, -2.73, 1.31, 1.99, 1.18),
        (.64, 4.86, -3.02, 1.50, 2.68, 1.58), (1.95, 5.41, -2.67, 1.44, 1.78, 1.52),
        (3.13, 2.82, -2.50, .88, 2.52, 1.11), (3.76, 4.40, -3.38, 1.29, 2.75, 1.49),
        (-2.23, .71, -.94, .63, .79, .58), (2.78, .05, -.99, .57, .61, .65),
        (1.76, 2.71, -2.84, 1.09, .39, .78), (-.12, 6.83, -3.67, 1.81, .32, 1.32),
    )
    for k, (x, y, z, rx, ry, rz) in enumerate(rocks):
        cliff += _rock((x, y, z), (rx, ry, rz), k)
    for i, point in enumerate(LEDGES):
        cliff += _shelf(point, seed=i + 5)
        x, y, z = point
        cliff += _rock((x, y - .25, z - .44), (.36, .27, .53), i + 13)
        cliff += _fern((x + .37, y, z - .11), .24, .7 * i)
    for i, point in enumerate(CURTAIN_PATH):
        cliff += _shelf(point, rx=.54, rz=.62, seed=i + 4)
    cliff += hd.ellip((2.22, 1.68, -2.85), I, (.52, .77, .27), 9, 5,
                      (44, 78, 80), v1=math.pi / 2, closed=False)
    banks = []
    for i, (x, z, h) in enumerate(((-5.15, 1.5, 5.5), (-6.20, -3.0, 5.3), (-7.4, -4.7, 5.8),
                                   (5.42, -1.9, 5.2), (6.53, -4.9, 6.8), (9, -2.2, 6.1),
                                   (6.58, 6.7, 4.6), (-6.24, 7.6, 4.3), (-8.5, 1.9, 5.3),
                                   (3.8, -7.2, 5.8), (-4.1, -7.8, 6.9), (9.5, -8.8, 6.3))):
        banks += landscape.tree(x, z, h, col=((62, 113, 73), (98, 142, 72), (76, 129, 79))[i % 3],
                                trunk=(110, 77, 50), seed=i + 73)
    for i in range(8):
        x = -26 + i * 7.4
        banks += hd.ellip((x, .34, -14 - 2.5 * (i % 3)), I, (9.1, 5.0 + 1.4 * (i % 4), 7.1),
                          8, 5, ((111, 152, 143), (128, 164, 149), (144, 172, 157))[i % 3],
                          v1=math.pi / 2, closed=False)
    for i in range(24):
        side = -1 if i % 2 else 1
        z = -.55 + (i * 1.833) % 12.3
        x = side * (4.05 - .137 * z + (i * .287) % .95)
        p = (x, .52 if abs(x) < 3.7 else .64, z)
        if i % 3 == 0:
            banks += _rock((x, .46, z), (.34 + .12 * (i % 5), .27, .36), i + 13)
        banks += _fern(p, .26 + .043 * (i % 6), i * 1.62)
    banks += hd.limb((3.07, .72, 4.50), (4.61, .96, 6.68), .16, .12, (115, 75, 48), n=7, m=1)
    banks += hd.limb((3.25, .73, 4.74), (2.96, .80, 5.36), .059, .025, (105, 73, 49), n=6, m=1)
    banks += _rock((3.87, .46, 2.75), (.55, .34, .48), 2)
    # Dock, bench, creel and bucket. The dock is east-facing toward the pool.
    for i in range(8):
        banks += hd.bx((-4.45, .745, .25 + .25 * i), I, (.81, .052, .117), ((126, 85, 49), (159, 108, 63))[i % 2])
    for x in (-5.06, -3.80):
        for z in (.29, 1.91):
            banks += hd.bx((x, .60, z), hd.Rz(.028), (.064, .29, .064), (113, 81, 56))
    banks += hd.bx((DOCK_SEAT[0], .945, DOCK_SEAT[2]), I, (.19, .046, .25), (131, 86, 52))
    for z in (.55, .91):
        banks += hd.bx((-4.18, .857, z), I, (.055, .085, .042), (104, 72, 48))
    banks += hd.lathe((-4.78, .799, 1.49), I, ((.11, 0), (.16, .21), (.135, .22), (.122, .06)),
                      8, (139, 95, 49), cap1=False)
    # Dress both dry foreground banks while keeping the channel and dock free.
    rng = np.random.default_rng(712)
    for side in (-1, 1):
        for group in range(8):
            z0 = 3.7 + group * 1.24
            x0 = side * (4.45 - .105 * z0 + .43 * (group % 3))
            for k in range(5):
                x = x0 + float(rng.uniform(-.27, .38))
                z = z0 + float(rng.uniform(-.39, .36))
                y = .59 + .18 * (k % 3) + .065 * math.sin(z)
                banks += _plant((x, y, z), .19 + float(rng.uniform(.04, .21)), group + k,
                                0, flower=FLOWERS[(group + k) % 4] if k in (0, 3) else None)
            banks += _fern((x0 + side * .34, .79, z0 + .13), .29 + .042 * (group % 4), group)
    return (_filtered(ground), _filtered(water), _filtered(cliff), _filtered(banks))


def _falls_z(y):
    return -1.04 - .58 * _clip((y - POOL_Y) / 6.50)


def _clip(x):
    return max(0.0, min(1.0, float(x)))


def _waterfall_sheet(t, *, cave=False):
    faces = []
    palette = ((83, 160, 178), (96, 178, 192), (116, 198, 207), (104, 183, 195))
    for i in range(19):
        x0 = -.5 * FALLS_WIDTH + i * FALLS_WIDTH / 19
        x1 = x0 + FALLS_WIDTH / 19 + .004
        for j in range(8):
            y0 = POOL_Y + 6.50 * j / 8
            y1 = POOL_Y + 6.50 * (j + 1) / 8
            slip = .043 * math.sin(i * .61 + t * 1.9)
            q = ((x0, y0, _falls_z(y0) + slip), (x1, y0, _falls_z(y0) + slip),
                 (x1, y1, _falls_z(y1) + slip), (x0, y1, _falls_z(y1) + slip))
            color = palette[(i * 2 + j * (i % 2 + 1)) % 4]
            faces.append(_face(q, color))
        for j in range(2):
            y = POOL_Y + (6.46 - (t * (4.5 + .18 * (i % 5)) + i * .89 + j * 3.08) % 6.46)
            y1 = max(POOL_Y + .015, y - .45 - .115 * (i % 4))
            x = x0 + .035 + (i % 3) * .027
            w = .013 + (i % 4) * .013
            z0, z1 = _falls_z(y) + .061, _falls_z(y1) + .061
            faces.append(_face(((x, y, z0), (x + w, y, z0),
                                (x + .74 * w, y1, z1), (x + .13 * w, y1, z1)),
                               (155, 216, 218) if i % 3 else (182, 226, 223), emit=True))
    if cave:
        # Same falling motion, moved to the cave-facing side of the entry.
        lifted = []
        for f in _filtered(faces):
            lifted.append(_face(((x * 1.46, y - POOL_Y, 5.24 + .26 * (z + 1.4))
                                 for x, y, z in f["p"]), f["col"], emit=f["emit"]))
        return _filtered(lifted)
    return _filtered(faces)


def _rainbow():
    layers = []
    tones = ((230, 155, 148), (240, 186, 143), (236, 216, 149),
             (182, 219, 159), (151, 207, 200), (170, 183, 218))
    for row, col in enumerate(tones):
        r = 2.32 - .064 * row
        for i in range(18):
            a0, a1 = .20 + .151 * i, .20 + .151 * (i + 1)
            points = [(d * math.cos(u), .55 + d * math.sin(u) * .78, .10)
                      for d, u in ((r - .058, a0), (r, a0), (r, a1), (r - .058, a1))]
            strength = .42 + .25 * math.sin(math.pi * i / 18)
            layers.append(_face(points, hd.mix((143, 193, 204), col, strength), emit=True))
    return _filtered(layers)


@lru_cache(maxsize=1)
def _rainbow_layer():
    return _rainbow()


def _basin_motion(t):
    faces = []
    for i in range(55):
        z = -.75 + (i * 1.917 + t * (1.7 + .067 * (i % 7))) % 15.9
        breadth = 3.93 - .12 * min(11, max(0, z))
        x = breadth * ((i * .73813) % 2.0 - 1.0)
        a = .19 + .18 * (i % 5)
        y = POOL_Y + .012
        faces.append(_face(((x - .05, y, z - a), (x + .061, y, z + a * .82),
                            (x + .023, y, z + a), (x - .074, y, z - a * .52)),
                           (122, 184, 191) if i % 5 else (176, 214, 211), emit=True))
    for i in range(18):
        u = (t * 1.55 + i * .119) % 1
        x = -1.81 + (i * .317) % 3.61
        z = -.87 + .96 * u
        y = POOL_Y + .035 + .48 * math.sin(math.pi * u)
        s = .024 + .020 * (i % 4)
        faces += hd.bx((x, y, z), hd.Ry(i * .33 + t), (s, s, s), (187, 224, 221), emit=True)
    for i in range(8):
        u = (t * .34 + i * .161) % 1.0
        x = 2.15 * math.sin(i * 2.28 + .62 * t)
        y = POOL_Y + .06 + .55 * u
        z = -.84 + .99 * u
        faces += hd.ellip((x, y, z), I, (.19 + .17 * u, .065 + .048 * u, .12 + .05 * u),
                          6, 3, hd.mix((171, 211, 211), (135, 189, 197), u), closed=False)
    faces += _ring((0, POOL_Y + .010, -.65), .86 + .24 * (t * 1.16 % 1.0), .023,
                   (161, 206, 209), sides=18, emit=True)
    return _filtered(faces)


def _insects_and_plants(t):
    q = landscape.birds(t)
    for i in range(27):
        side = -1 if i % 2 else 1
        z = -1.0 + (i * 1.63) % 12.0
        x = side * (4.21 - .145 * z + .18 * (i % 5))
        y = .58 + .018 * (i % 4)
        q += _plant((x, y, z), .24 + .086 * (i % 7), i * .72, t,
                    flower=FLOWERS[i % 4] if i % 3 == 0 else None, cattail=i % 4 == 1)
    for i in range(7):
        x = (-1 if i % 2 else 1) * (2.2 + .25 * i) + .39 * math.cos(t * 1.65 + i)
        y = .87 + .12 * i + .13 * math.sin(t * 2.5 + i)
        z = .12 + i * .80 + .38 * math.sin(t * 1.49 + i)
        c = _v((x, y, z))
        spread = .087 if i % 2 else .058
        flap = .23 + .75 * abs(math.sin(t * (14.0 + i) + i))
        for side in (-1, 1):
            wing = c + (spread * side * flap, spread * (1 - flap), .018)
            q.append(_face((c + (0, 0, -.040), wing, c + (0, 0, .045)),
                           FLOWERS[i % 4] if i % 2 else (126, 214, 212), emit=True))
    for i in range(10):
        z = 1.1 + (i * 1.30 + t * .49) % 10.6
        x = (-1 if i % 2 else 1) * (1.79 + .072 * i)
        c = _v((x, POOL_Y + .016, z))
        d = hd.Ry(t * .55 + i) @ _v((.073, 0, 0))
        e = hd.Ry(t * .55 + i) @ _v((0, 0, .045))
        q.append(_face((c + d, c + e, c - d, c - e), MOSS[(i + 1) % 4]))
    jump = (t * .53) % 1
    phase = _clip((jump - .61) / .29)
    fxy = (3.79 + .24 * math.sin(t * 1.65), .81 + .24 * math.sin(math.pi * phase), 2.70 + .12 * phase)
    q += hd.ellip(fxy, hd.Ry(.78), (.107, .066, .084), 7, 4, (119, 178, 71))
    for x in (-.062, .062):
        q += hd.ellip(_v(fxy) + (x, .055, .036), I, (.027, .031, .026), 6, 3, (183, 207, 101))
        q += hd.bx(_v(fxy) + (x, .064, .059), I, (.009, .010, .004), (46, 70, 49))
    return _filtered(q)


def dock_fisherman(t, *, line_to=None):
    """Ambient dock actor. Set fisherman=False on the set for a custom catch."""
    x, y, z = DOCK_SEAT
    phase = t * 1.27
    pose = dict(base=(x, y - .66, z), yaw=1.05, crouch=.16, lean=.12 + .041 * math.sin(phase),
                rf=(.17, .55, .34), lf=(-.17, .55, .33), rh=(.24, 1.06, .39),
                lh=(-.18, .92 + .32 * max(0, math.sin(phase + .61)) ** 4, .26),
                head=(-.13 * math.sin(phase), .08, 0), eyes="half", mouth="neutral", rgrip=.61)
    model = a.fisherman(pose)
    grip = pose["_rwrist"] + .074 * pose["_rdir"] + .03 * pose["_rpalm"]
    rotation = hd.Ry(1.19 + .19 * math.sin(phase)) @ hd.Rx(.86 + .33 * math.sin(phase + .26))
    end = (line_to if line_to is not None else
           (-2.57 + .18 * math.sin(phase), POOL_Y + .042, 1.12 + .20 * math.sin(phase + .51)))
    return model, a.fishing_rod(grip, rotation, line_to=end, bob=t)


def waterfall_environment(t=0.0, *, fisherman=True):
    """Basin, flowing river, cave approach and living banks. Add story actors as needed."""
    layers = (*_basin_static(), _waterfall_sheet(t), _basin_motion(t), _rainbow_layer(),
              _insects_and_plants(t))
    return (*layers, *dock_fisherman(t)) if fisherman else layers


def _nest_layout():
    spots = []
    for side in (-1, 1):
        # An open aisle through the middle, with the upper tier taking the back
        # wall. The narrow reveal can read more chests by stacking in depth.
        middle = ((2.02, .97, -2.63), (2.16, .98, -3.63), (2.05, 1.01, -4.70))
        if side > 0:
            middle = ((2.21, .97, -3.25), (2.25, .98, -4.32), (2.05, 1.01, -4.70))
        tiers = (
            ((1.27, .39, -1.00), (1.26, .39, -1.89), (1.26, .40, -3.42), (1.32, .41, -4.50)),
            middle,
            ((2.58, 1.55, -5.48), (1.56, 1.60, -6.08), (.51, 1.65, -6.55)),
        )
        for row, tier in enumerate(tiers):
            for i, (x, y, z) in enumerate(tier):
                base = TOUCH_NEST if (side, row, i) == (1, 1, 2) else (side * x, y, z)
                bx, _, bz = base
                aim = math.atan2(-bx, -1.35 - bz)
                spots.append((base, aim))
    return tuple(spots)

NESTS = _nest_layout()


def _crystal(center, size, color, angle):
    r = hd.Ry(angle) @ hd.Rz(.17 * math.sin(angle))
    base = _v(center)
    rings = [[base + r @ _v((rad * math.cos(i * math.tau / 5), y, rad * math.sin(i * math.tau / 5)))
              for i in range(5)] for rad, y in ((.105 * size, 0), (.152 * size, .27 * size),
                                                (.018 * size, .61 * size))]
    return hd.rings_mesh(rings, color, colfn=lambda i, j: hd.shade(color, .72 + .11 * (j % 4)))


def _default_egg_count(index):
    return 3 if NESTS[index][0] == TOUCH_NEST else 2 + index % 2


@lru_cache(maxsize=120)
def _cave_nest(index, count):
    center = _v(NESTS[index][0])
    # Widen the woven rim while keeping the egg prop at its normal size.
    moss = a.nest(tuple(center), 0)
    q = transform(moss, lambda p: tuple(center + (_v(p) - center) * (1.18, 1.04, 1.18)))
    for spot in a.NEST_EGG_SPOTS[:count]:
        q += a.gold_egg(center + _v(spot) * (1.08, 1, 1.08))
    return q


def _cave_floor():
    rng = np.random.default_rng(441)
    xs = np.linspace(-6.3, 6.3, 18)
    zs = np.linspace(-9.1, 5.45, 24)
    grid = [[(x + float(rng.uniform(-.19, .18)), -.023 + float(rng.uniform(-.019, .010)),
              z + float(rng.uniform(-.23, .21))) for z in zs] for x in xs]
    q = []
    for i, (left, right) in enumerate(zip(grid, grid[1:])):
        for j, (a, b) in enumerate(zip(left, left[1:])):
            c, d = right[j], right[j + 1]
            q.append(_face((a, b, c), CAVE_GROUND[(3 * i + j) % len(CAVE_GROUND)]))
            q.append(_face((b, d, c), CAVE_GROUND[(3 * i + j + 2) % len(CAVE_GROUND)]))
    return _filtered(q)


def _moss_and_roots():
    rng = np.random.default_rng(527)
    faces = []
    for i in range(48):
        x = (-1 if i % 2 else 1) * float(rng.uniform(.94, 4.82))
        z = float(rng.uniform(-6.73, 3.62))
        rx, rz = float(rng.uniform(.27, .77)), float(rng.uniform(.30, 1.03))
        center = (x, -.009 + .0002 * i, z)
        edge = [(x + rx * math.cos(k * math.tau / 7) * float(rng.uniform(.77, 1.14)),
                 center[1], z + rz * math.sin(k * math.tau / 7) * float(rng.uniform(.77, 1.14)))
                for k in range(7)]
        for j, (a, b) in enumerate(zip(edge, [*edge[1:], edge[0]])):
            faces.append(_face((center, a, b), CAVE_MOSS[(i + j // 2) % 4]))
        if i % 4 == 0:
            faces += _fern((x, .008, z), .25 + .023 * (i % 7), i)
    for side in (-1, 1):
        for i in range(15):
            x = side * float(rng.uniform(.71, 1.19))
            z = 2.05 - .57 * i + float(rng.uniform(-.26, .30))
            rx, rz = float(rng.uniform(.22, .45)), float(rng.uniform(.28, .53))
            center = (x, .004 + i * .00007, z)
            turn = float(rng.uniform(0, math.tau))
            edge = [(x + rx * math.cos(turn + j * math.tau / 7) * float(rng.uniform(.64, 1.18)),
                     center[1], z + rz * math.sin(turn + j * math.tau / 7) * float(rng.uniform(.64, 1.18)))
                    for j in range(7)]
            for j in range(7):
                m = CAVE_MOSS[(i + j // 2) % 4]
                shade = hd.mix(CAVE_GROUND[i % len(CAVE_GROUND)], m, .58 + .14 * ((i + j) % 2))
                faces.append(_face((center, edge[j], edge[(j + 1) % 7]), shade))
    for side in (-1, 1):
        for j in range(7):
            x = side * (2.84 + .27 * (j % 4))
            z = 2.96 - 1.39 * j
            seed = _v((x + side * .73, 1.05 + .13 * (j % 3), z))
            path = (seed, seed + (-side * .23, -.36, .04),
                    (x - side * .13, .173, z + .28), (x - side * .48, .057, z + .61),
                    (x - side * .73, .011, z + 1.06))
            for k, (p, r) in enumerate(zip(path, path[1:])):
                faces += hd.limb(p, r, .049 - k * .009, .041 - k * .008,
                                 (96, 76, 50) if k % 2 else (113, 88, 56), n=5, m=1)
    return _filtered(faces)


def _canopy_roots():
    q = []
    for side in (-1, 1):
        for i in range(12):
            x = side * (1.57 + .14 * (i % 4) + .31 * math.sin(i * 1.4))
            z = 2.61 - .72 * i
            top = _v((x, 3.93 + .19 * math.sin(i), z))
            segments = (top, top + (.093, -.31, .07), top + (-.075, -.60, .14),
                        top + (.026, -.78 - .10 * (i % 4), .18))
            for j, (start, end) in enumerate(zip(segments, segments[1:])):
                q += hd.limb(start, end, .025 - .005 * j, .019 - .005 * j,
                             (100, 82, 54), n=5, m=1)
                direction = -1 if j % 2 else 1
                q.append(_face((end, end + (.055 * direction, .032, -.034),
                                end + (.148 * direction, -.049, .015),
                                end + (.040 * direction, -.049, .040)),
                               CAVE_MOSS[(i + j) % 4]))
    return _filtered(q)


def _stream_z(x):
    return -1.62 + .21 * math.sin(1.1 * x) + .12 * math.sin(2.12 * x + .37)


def _cave_stream(t):
    faces = []
    for i in range(21):
        x0, x1 = -4.42 + .42 * i, -4.0 + .42 * i
        for width, y, color in ((.247, .011, (47, 78, 71)),
                                (.167 + .035 * math.sin(i * .9), .014, (67, 110, 105))):
            z0, z1 = _stream_z(x0), _stream_z(x1)
            faces.append(_face(((x0, y, z0 - width), (x1, y, z1 - width),
                                (x1, y, z1 + width), (x0, y, z0 + width)), color))
    for i in range(19):
        x = -4.34 + (i * .47 + t * 1.45) % 8.68
        z = _stream_z(x) + .091 * math.sin(i * 2.37)
        y = .019
        faces.append(_face(((x - .12, y, z), (x + .14, y, z + .022),
                            (x + .101, y, z + .035), (x - .09, y, z + .008)),
                           (128, 177, 159) if i % 3 == 0 else (100, 148, 131), emit=True))
    return _filtered(faces)


@lru_cache(maxsize=1)
def _cave_static():
    floor = _cave_floor() + _moss_and_roots()
    stones = []
    for i in range(7):
        for s in (-1, 1):
            z = 2.1 - 1.77 * i
            stones += _rock((s * (5.18 + .39 * math.sin(i)), 1.63, z),
                            (1.35, 2.42 + .31 * (i % 3), 1.52), i + 13 * (s > 0), cave=True)
            stones += _rock((s * (3.2 + .39 * math.sin(i)), 4.13, z),
                            (2.53, 1.12, 1.78), i + 6 * (s > 0), cave=True)
    for i in range(7):
        z = 2.14 - 1.73 * i
        stones += _rock((.24 * math.cos(i), 4.65 + .24 * math.sin(i), z),
                        (3.05, .92, 1.64), i + 40, cave=True)
    stones += _canopy_roots()
    for i in range(5):
        stones += _rock((-4.5 + i * 2.3, 1.81, -7.60), (1.51, 2.52, 1.31), i + 16, cave=True)
    shelves, nests = [], []
    for i, (pos, _yaw) in enumerate(NESTS):
        shelves += _shelf(pos, rx=.55, rz=.48, cave=True, seed=i)
        x, y, z = pos
        sign = -1 if x < 0 else 1
        if pos != TOUCH_NEST:
            shelves += _rock((x + sign * .56, y - .23, z - .07),
                             (.62, .24, .44), i + 12, cave=True)
        else:
            shelves += _rock((x + .16, y - .56, z), (.34, .41, .33), i + 2, cave=True)
        shelves += _fern((x + sign * .36, y + .019, z - .28), .20, i * 1.7)
        if i % 4 == 0:
            for k in range(3):
                q = (x + sign * (.28 + .067 * k), y + .01, z + .27 + .07 * k)
                shelves += hd.limb(q, (q[0], q[1] + .104 + k * .012, q[2]), .014, .010,
                                   (171, 147, 101), n=4, m=1)
                caps = hd.ellip((q[0], q[1] + .111 + k * .012, q[2]), I,
                                (.062, .036, .058), 7, 3,
                                (227, 156, 92) if i % 8 else (134, 215, 161), v1=math.pi / 2)
                for face in caps:
                    face["emit"] = True
                shelves += caps
        nests += _cave_nest(i, _default_egg_count(i))
    for i in range(15):
        x = (3.93 + .91 * (i % 3)) * (-1 if i % 2 else 1)
        z = 2.63 - (i * 1.38) % 8.0
        palette = ((77, 163, 150), (149, 102, 154), (142, 141, 186))
        for j in range(2):
            shelves += _crystal((x + j * .25, .02, z - .11 * j), .69 + .18 * (i % 4) - .14 * j,
                                palette[(i + j) % len(palette)], i * .97)
        if i % 2:
            for j in range(3):
                p = (x + (j - 1) * .11, 0, z + .37)
                shelves += hd.limb(p, (p[0], .18 + j * .026, p[2]), .021, .013, (208, 184, 154), n=5, m=1)
                shelves += hd.ellip((p[0], .19 + .026 * j, p[2]), I, (.103, .061, .099),
                                     7, 4, (187, 137, 223), v1=math.pi / 2)
    return (_filtered(floor), _filtered(stones), _filtered(shelves), _filtered(nests))


def _drip(t, center, high, *, seed=0, color=(110, 176, 199)):
    faces = []
    center = _v(center)
    for i in range(4):
        u = (t * .78 + .22 * i + seed * .31) % 1.0
        y = high * (1 - u * u)
        drop = center + (.019 * i, y, -i * .014)
        faces += hd.bx(drop, I, (.013, .026 + .016 * u, .014), color, emit=True)
        if u < .38:
            faces += _ring(tuple(center + (0, .011, 0)), .026 + .33 * u, .009,
                           hd.shade(color, 1 - u), sides=12, emit=True)
    return faces


def _cave_life(t):
    q = []
    for i in range(12):
        z = -5.29 + ((i * .84 + .62 * t) % 9.8)
        x = -.85 + .35 * math.sin(t * 1.1 + i * .7)
        y = .012 + .0003 * i
        q.append(_face(((x - .45, y, z - .18), (x + .71, y, z + .07), (x + .25, y, z + .15),
                        (x - .53, y, z + .025)), (90, 112, 133) if i % 2 else (89, 105, 128),
                       emit=True))
    for i, point in enumerate(((-1.15, 0, -.49), (.95, 0, -4.83), (3.78, 0, -4.13))):
        q += _drip(t, point, 2.90, seed=i)
    for s in (-1, 1):
        for i in range(10):
            phase = (t * .76 + i * .117) % 1.0
            x, y, z = s * (4.87 + .08 * math.sin(i)), .30 + 1.95 * (1 - phase), -3.75 + .035 * (i % 4)
            q += hd.bx((x, y, z), I, (.027, .12, .033), (94, 170, 183), emit=True)
    # Soft reflections from the lit entrance cross the damp foreground.
    for i in range(12):
        x = -.62 + i * .112 + .064 * math.sin(t * 4.70 + i)
        z = .63 + (i % 4) * .79 + .19 * math.sin(t * 2.1 - i)
        q.append(_face(((x, .030, z), (x + .065, .030, z + .049),
                        (x + .21, .030, z + 1.19), (x + .12, .030, z + 1.22)),
                       (92, 131, 122) if i % 3 else (117, 156, 141), emit=True))
    q += fx.fireflies(t, (0, .35, -2.08), box=(6.82, 2.51, 8.3), n=28,
                      col=(244, 188, 91), seed=274)
    return _filtered(q)


def cave_environment(t=0.0, *, egg_counts=None):
    """Cave with all 20 nests. egg_counts overrides baked egg counts by NESTS index."""
    static_layers = _cave_static()
    if egg_counts:
        nests = [face for i in range(len(NESTS))
                 for face in _cave_nest(i, int(min(5, max(0, egg_counts.get(i, _default_egg_count(i))))))]
        static_layers = (*static_layers[:3], nests)
    return (*static_layers, _waterfall_sheet(t, cave=True), _cave_stream(t), _cave_life(t))


@lru_cache(maxsize=1)
def _dungeon_dressing():
    q = []
    rng = np.random.default_rng(396)
    barrel = (1.55, .005, -2.58)
    q += hd.lathe(barrel, I, ((.199, 0), (.238, .09), (.264, .30), (.244, .52), (.218, .63)),
                  11, (112, 85, 61),
                  colfn=lambda i, j: ((113, 86, 61), (128, 93, 62), (105, 78, 60))[(i + j) % 3])
    for y, radius in ((.103, .245), (.503, .253)):
        q += hd.limb(_v(barrel) + (0, y, 0), _v(barrel) + (0, y + .047, 0),
                     radius, radius, (81, 89, 95), n=11, m=1)
    broken = _v((-1.27, .05, -2.79))
    for i in range(6):
        y = .055 + i * .009
        r = hd.Ry(.25 + i * .93) @ hd.Rz(.030 * (-1) ** i)
        q += hd.bx(broken + (.13 * math.cos(i), y, .20 * math.sin(i)), r, (.24, .026, .062),
                   (116, 86, 63) if i % 2 else (134, 102, 71))
    for x, z in ((-1.26, -1.57), (1.15, -1.58), (-.92, -2.57), (1.48, .21)):
        for j in range(9):
            start = _v((x + rng.uniform(-.25, .25), .025 + .003 * (j % 2),
                        z + rng.uniform(-.22, .23)))
            angle = float(rng.uniform(0, math.tau))
            tip = start + (.16 * math.cos(angle), .022, .17 * math.sin(angle))
            q += hd.limb(start, tip, .009, .005, (154, 133, 83) if j % 2 else (176, 146, 87),
                         n=4, m=1)
    for x, z, angle in ((.48, -2.91, .60), (.86, -2.82, -.64), (.96, -3.01, .26)):
        q += landscape.coin((x, .043, z), hd.Rx(.10) @ hd.Ry(angle), s=.73, col=(234, 175, 75))
    px, py, pz = TORCH_PUDDLE
    for i in range(10):
        start, end = i * math.tau / 10, (i + 1) * math.tau / 10
        edge = [(px + .44 * math.cos(a), py, pz + .35 * math.sin(a)) for a in (start, end)]
        q.append(_face((TORCH_PUDDLE, *edge), (63, 72, 80) if i % 2 else (75, 81, 86)))
    return _filtered(q)


def _torch_reflection(t):
    x, y, z = TORCH_PUDDLE
    faces = []
    for i in range(8):
        u = (t * .76 + .139 * i) % 1.0
        xx = x + .04 * math.sin(7.7 * t + i * 1.54)
        zz = z - .23 + .46 * u
        half = (.023 + .123 * math.sin(math.pi * u)) * (.76 + .18 * math.cos(t * 11.5 + i))
        faces.append(_face(((xx - half, y + .005, zz), (xx + half, y + .005, zz + .015),
                            (xx + half * .66, y + .005, zz + .027), (xx - half * .85, y + .005, zz + .010)),
                           hd.mix((118, 103, 83), (190, 135, 87), .45 + .30 * math.sin(t * 9 + i)),
                           emit=True))
    return _filtered(faces)


@lru_cache(maxsize=1)
def _dungeon_static():
    floor_tones = ((64, 72, 84), (70, 77, 88), (67, 76, 85), (75, 79, 89))
    floor = tiled_plane(-2.75, 2.75, -4.58, 6.80, -.015, .39,
                        lambda i, j: floor_tones[(i * 3 + j + j // 3) % 4])
    walls = []
    for row in range(8):
        y = .21 + row * .42
        for col in range(11):
            x = (col - 5) * .47 + .11 * (-1) ** row
            if -1.23 < x < -.30 and y < 1.43:
                continue
            walls += hd.bx((x, y, -4.49), I, (.229, .202, .155), DUNGEON_STONE[(row * 3 + col) % 4])
        for side in (-1, 1):
            for col in range(18):
                z = -4.44 + .61 * col + .11 * (row % 2)
                walls += hd.bx((side * 2.47, y, z), I, (.146, .202, .299),
                               DUNGEON_STONE[(row + 2 * col + (side > 0)) % 4])
    walls += hd.bx((-.77, .85, -4.59), I, (.49, .87, .16), (32, 46, 68))
    props = []
    for x in (-1.30, -.95, -.62, -.29):
        props += hd.bx((x, .81, -4.29), I, (.025, .80, .024), (109, 121, 132))
    for y in (.35, 1.15):
        props += hd.bx((-.80, y, -4.25), I, (.51, .028, .029), (109, 121, 132))
    for z in (-2.83, .86, 4.20):
        for side in (-1, 1):
            props += hd.bx((side * 2.18, 1.43, z), I, (.19, 1.42, .19), DUNGEON_STONE[1])
            for y in (.15, 2.73):
                props += hd.bx((side * 2.18, y, z), I, (.245, .13, .24), DUNGEON_STONE[2])
        for i in range(12):
            angle = math.pi * (i + .5) / 12
            c = (2.24 * math.cos(angle), 2.73 + .82 * math.sin(angle), z)
            props += hd.bx(c, hd.Rz(angle - math.pi / 2), (.28, .16, .205),
                           DUNGEON_STONE[i % 4])
    for tx, ty, tz in (TORCH, CORNER_TORCH):
        props += hd.limb((tx, ty - .51, -4.28), (tx, ty, tz), .045, .026,
                         (118, 79, 59), n=6, m=1)
        props += hd.bx((tx, ty - .29, -4.25), I, (.085, .055, .04), (135, 116, 90))
    props += _dungeon_dressing()
    for i in range(9):
        c = _v((1.72 + .07 * math.sin(i * .38), 2.69 - .12 * i, -4.27 + .05 * math.sin(i * .77)))
        axis = hd.Ry(i * math.pi / 2)
        for j in range(7):
            u, v = j * math.tau / 7, (j + 1) * math.tau / 7
            pa = c + axis @ _v((.057 * math.cos(u), .080 * math.sin(u), 0))
            pb = c + axis @ _v((.057 * math.cos(v), .080 * math.sin(v), 0))
            props += hd.limb(pa, pb, .009, .009, (96, 112, 128), 4, 1)
    web_center = _v((2.12, 2.58, -4.30))
    web_ends = (_v((2.43, 3.11, -4.33)), _v((2.36, 2.93, -4.29)),
                _v((1.95, 2.99, -4.30)), _v((1.57, 2.88, -4.34)), _v((1.54, 2.45, -4.31)))
    for needle in web_ends:
        props += hd.limb(web_center, needle, .0055, .004, (151, 169, 181), 4, 1)
    for d in (.28, .53, .79):
        for left, right in zip(web_ends, web_ends[1:]):
            props += hd.limb(web_center + d * (left - web_center), web_center + d * (right - web_center),
                             .0045, .0045, (151, 169, 181), 4, 1)
    for i in range(8):
        p = _v((-.62 + .15 * (i % 4), .045, -1.92 + .14 * (i // 4)))
        end = p + hd.Ry(.72 * i) @ _v((.137, 0, .076))
        col = (177, 166, 140) if i < 5 else (140, 125, 88)
        props += hd.limb(p, end, .015, .011, col, 5, 1)
        if i < 5:
            props += hd.ellip(end, I, (.023, .018, .024), 6, 3, col)
    props += hd.ellip((-1.55, .005, -2.68), I, (.52, .014, .45), 12, 4,
                      (75, 115, 139), v1=math.pi / 2, closed=False)
    return (_filtered(floor), _filtered(walls), _filtered(props))


@lru_cache(maxsize=1)
def _rat_model():
    from examples.monsters_level import rat
    return rat


def _scurrying_rat(t):
    u = (t * .47) % 3.72
    index = min(2, int(u))
    blend = min(1.0, u - index)
    p, end = _v(RAT_PATH[index]), _v(RAT_PATH[index + 1])
    direction = end - p
    return _rat_model()(dict(base=tuple(p + blend * direction), yaw=math.atan2(direction[0], direction[2]),
                             rear=.02 + .067 * abs(math.sin(t * 13)), tail=.49 * math.sin(t * 9),
                             hpitch=.10 * math.sin(t * 7), grime=.26), s=.19)


def dungeon_lights(t=0.0):
    flicker = .88 + .13 * math.sin(7.9 * t) + .08 * math.sin(13.6 * t + .41)
    corner = .89 + .10 * math.sin(9.4 * t + 1.32)
    return ((TORCH, (255, 168, 100), 5.30 * flicker),
            (CORNER_TORCH, (255, 187, 112), 4.58 * corner),
            ((1.04, .53, -3.05), (251, 186, 113), .56 * corner),
            ((1.32, 2.28, 1.10), (132, 156, 191), 1.32))


def dungeon_corner(t=0.0, *, rat=True):
    """Warm torch in a cool stone corner. Add the story mimic at CHEST_SPOT."""
    layers = (*_dungeon_static(), fx.flames(t, TORCH, w=.12, h=.40, seed=13),
              fx.flames(t, CORNER_TORCH, w=.11, h=.34, seed=23),
              fx.embers(t, TORCH, box=(.62, .93, .43), n=10, seed=18),
              _torch_reflection(t), _drip(t, (-1.55, .010, -2.68), 2.38, seed=3),
              fx.fireflies(t, (.26, .32, -2.19), box=(3.95, 2.54, 5.15), n=9,
                           col=(163, 155, 139), seed=142))
    return (*layers, _scurrying_rat(t)) if rat else layers


def _showcase_cast(t, stage):
    if stage == "dungeon":
        return (a.treasure_chest(CHEST_SPOT, hd.Ry(.08), lid=.17 + .46 * _clip(t / 1.65),
                                 flex=.08 * math.sin(t * 4), fin=t * 8, mimic=1, dent=1, wet=.77),)
    if stage == "cave":
        chests = []
        for i, (point, yaw) in enumerate(NESTS):
            origin = _v(point)
            if point == TOUCH_NEST:
                origin += (.16, .15, -.20)
            else:
                forward = hd.Ry(yaw)[:, 2]
                origin += (0, .136 + .021 * math.sin(t * 4.8 + i), 0)
                origin -= .072 * forward
            chests.append(a.treasure_chest(origin, hd.Ry(yaw + .20 * math.sin(t * 2.1 + i)),
                                          lid=.11 + .20 * (1 + math.sin(t * 4 + i)) / 2,
                                          fin=t * 5.3 + i * .17, wet=.40))
        return tuple(chests)
    from examples import quest_egg_assets

    x, y, z = KNIGHT_SPOT
    pose = dict(base=(x, y, z), yaw=-.18, crouch=.16, lean=.10, eyes="open", mouth="grit",
                rh=(.39, 1.12 + .05 * math.sin(t * 2.9), .37),
                lh=(-.34, 1.13 - .05 * math.sin(t * 2.9), .41), rgrip=.35, lgrip=.43,
                rpole_c=(1, -.35, 0), lpole_c=(-1, -.35, 0), lf=(-.20, .08, .19), rf=(.17, .08, -.10),
                head=(-.08, -.085 + .035 * math.sin(t * 3.2), 0))
    jump = (.56 + t * .81) % 1
    y = POOL_Y + .04 + .77 * (4 * jump * (1 - jump))
    foreground = a.treasure_chest((-.17 + .10 * math.sin(t * 3.83), y, 3.82 + .23 * jump),
                                 hd.Ry(.28) @ hd.Rx(-.26 + .40 * jump),
                                 lid=.38 + .23 * math.sin(t * 6.2 + .7), flex=.69 * math.sin(t * 8.8),
                                 fin=t * 18, eyes=(.26, .10), wet=1)
    school = []
    for i, point in enumerate(LEDGES[:5]):
        j = (t * .92 + i * .67) % 1.0
        leap = .33 * math.sin(math.pi * j)
        school.append(a.treasure_chest(_v(point) + (0, leap, .12 * j), hd.Ry(.72 * math.sin(i)),
                                        lid=.32 + .22 * j, flex=.76 * math.sin(8 * j),
                                        fin=t * 13 + i, wet=1, dent=(i == 4), scale=.83 if i == 4 else 1))
    return (quest_egg_assets.knight(pose), foreground, *school)


def _viewport(stage, t, *, alternate=False):
    look = {
        "basin": (waterfall_environment, BASIN_LIGHTS, SKY, .67, 9, 44),
        "cave": (cave_environment, CAVE_LIGHTS, CAVE_FOG, .38, 8, 22),
        "dungeon": (dungeon_corner, dungeon_lights(t), DUNGEON_FOG, .22, 5, 13),
    }
    environment, lights, fog, ambient, fs, fe = look[stage]
    if stage == "basin":
        pos = (.18 + .085 * t, 1.52 + .11 * t, 5.08 - .09 * t)
        target, fov = (.14, 1.42, 2.73), 61
        if alternate:
            pos, target, fov = (5.95, 5.28, 8.90), (0, 2.16, -.58), 56
    elif stage == "cave":
        pos, target, fov = (-.05 - .08 * t, 1.44 + .29 * t, 1.70 + .24 * t), (-.01, 1.01, -3.96), 52
        if alternate:
            pos, target, fov = (.54, 1.40, -.82), (1.62, 1.10, -2.42), 48
    else:
        pos, target, fov = (-.24 + .42 * t, 1.02 - .23 * t, 1.44 - 1.88 * t), (.31 + .14 * t, .59 - .094 * t, -3.24), 59 - 5.1 * t
        if alternate:
            pos, target, fov = (.43, .61, -2.03), (.75, .41, -3.28), 47
    return environment(t) + _showcase_cast(t, stage), pos, target, fov, lights, fog, ambient, fs, fe


def _asset_views():
    from examples import waterfall_assets as assets

    def product(label, faces, *, side=False, width="chest"):
        if width == "chest":
            pos = (1.24, .49, .61) if side else (.10, .44, 1.38)
            target, fov = (0, .23, -.055), 37
        elif width == "nest":
            pos = (1.39, .75, .45) if side else (.16, .79, 1.35)
            target, fov = (0, .08, 0), 35
        elif width == "egg":
            pos, target, fov = (.26, .15, .36) if side else (.02, .13, .44), (0, .03, 0), 30
        else:
            pos = (4.90, 2.01, 1.36) if side else (-2.42, 1.92, 4.85)
            target, fov = (.0, 1.07, .22), 43
        return (label, (faces, pos, target, fov, (((-2.2, 3.1, 3.4), (255, 235, 203), 3.9),),
                        (96, 136, 151), .68, 6, 18))

    variants = (
        ("Closed / front", {}, False), ("Closed / side", {}, True),
        ("Half-open / side", {"lid": .5, "wet": .8}, True),
        ("Open / front", {"lid": 1.0}, False),
        ("Flex -1", {"lid": .36, "flex": -1, "fin": 1.2}, True),
        ("Flex 0", {"lid": .36, "flex": 0, "fin": .0}, True),
        ("Flex +1", {"lid": .36, "flex": 1, "fin": 4.6}, True),
        ("Dud / repair", {"lid": .36, "dent": 1}, True),
        ("Mimic / front", {"lid": .65, "dent": 1, "mimic": 1}, False),
        ("Mimic / repair side", {"lid": .80, "dent": 1, "mimic": 1}, True),
        ("Baby / front", {"lid": .32, "scale": .45}, False),
        ("Baby / side", {"lid": .32, "scale": .45, "fin": 1.3}, True),
    )
    bodies = [product(label, [assets.treasure_chest(**pose)], side=side) for label, pose, side in variants]
    models = []
    for side, label in ((False, "front"), (True, "side")):
        models.append(product("Gold egg / " + label, [assets.gold_egg((0, .06, 0))], side=side, width="egg"))
        models.append(product("Moss nest / " + label, [assets.nest((0, 0, 0), 5)], side=side, width="nest"))
        dock = (hd.bx((-.23, -.057, .0), I, (.55, .056, .64), (126, 89, 61))
                + hd.bx((-.24, .160, -.05), I, (.22, .16, .27), (156, 109, 65)))
        pose = dict(base=(-.24, -.51, -.05), yaw=.17, crouch=.18, lean=.13,
                    rf=(.16, .59, .37), lf=(-.18, .59, .32), rh=(.27, 1.03, .41),
                    lh=(-.22, 1.04, .32), rgrip=.65, eyes="half")
        fisher = assets.fisherman(pose)
        grip = pose["_rwrist"] + .073 * pose["_rdir"] + .028 * pose["_rpalm"]
        rod = assets.fishing_rod(grip, hd.Ry(.77) @ hd.Rx(.97), line_to=(1.67, -.12, 1.42), bob=.7)
        models.append(product("Fisherman + rod / " + label, [dock, fisher, rod], side=side, width="fisherman"))
    return bodies, models


def _write_previews(out, *, clips=False, sheets=True):
    from PIL import Image, ImageDraw
    from nightkit.engine import Camera, Renderer
    from nightkit.zraster import zrender

    def frame(view, width=270, height=480):
        layers, pos, aim, fov, lights, fog, ambient, fs, fe = view
        picture, _ = zrender(Renderer(width, height, fog=fog), Camera.look(pos, aim), layers,
                             lights=lights, fov=fov, fog_start=fs, fog_end=fe, ambient=ambient)
        return picture

    def sheet(name, panels, columns):
        image = Image.new("RGB", (columns * 270, math.ceil(len(panels) / columns) * 503), (27, 30, 34))
        draw = ImageDraw.Draw(image)
        for i, (label, view) in enumerate(panels):
            x, y = i % columns * 270, i // columns * 503
            image.paste(frame(view), (x, y))
            draw.text((x + 8, y + 484), label.upper(), fill=(243, 242, 232))
        image.save(out / name)

    out.mkdir(parents=True, exist_ok=True)
    if sheets:
        bodies, support = _asset_views()
        sheet("waterfall_chest_states.png", bodies, 4)
        sheet("waterfall_fishing_and_loot.png", support, 3)
        labels = ("Basin opening / 9:16", "Spawning cave / 9:16", "Dungeon dolly / 9:16",
                  "Falls, banks and ledges", "Gold eggs / touch nest", "Mimic and repair")
        stages = ("basin", "cave", "dungeon") * 2
        sheet("waterfall_three_sets.png",
              [(label, _viewport(stage, .75, alternate=i >= 3)) for i, (label, stage) in
               enumerate(zip(labels, stages))], 3)
        backlit = (cave_environment(.88), (1.13, 1.22, 1.31), (.27, 1.03, 4.95),
                   55, CAVE_LIGHTS, CAVE_FOG, .37, 7, 21)
        sheet("waterfall_cave_details.png", [("Entrance and moving light", backlit),
              ("Touch nest", _viewport("cave", .75, alternate=True))], 2)
    if clips:
        for stage in ("basin", "cave", "dungeon"):
            _write_clip(out / ("waterfall_" + stage + "_motion.mp4"), stage, frame)


def _write_clip(path, stage, frame):
    import subprocess

    width, height, fps = 216, 384, 9
    cmd = ("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
           "-video_size", f"{width}x{height}", "-framerate", str(fps), "-i", "-", "-an",
           "-vf", "scale=432:768:flags=neighbor", "-c:v", "libx264", "-preset", "fast",
           "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path))
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(18):
            encoder.stdin.write(frame(_viewport(stage, i / fps), width, height).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"Unable to encode {path.name}")


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, default=Path("out/waterfall_assets"))
    cli.add_argument("--clips", action="store_true", help="Render a two-second motion study of each set.")
    cli.add_argument("--clips-only", action="store_true", help="Render the motion studies without repeating the sheets.")
    args = cli.parse_args()
    _write_previews(args.out, clips=args.clips or args.clips_only, sheets=not args.clips_only)

