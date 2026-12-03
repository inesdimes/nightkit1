"""Living sets for Lost and Found. Local +Y is up, units are metres.

In the upper river, +Z is upstream and the lip is at Z=0. The basin and
loot cave use the original Waterfall coordinate spaces, unmodified.
Layer builders take continuous build seconds t and return zrender layers.
The fixed layers are cached and should be treated as read-only.
"""

from bisect import bisect_right
from functools import lru_cache
import math

import numpy as np

from examples import dragon_taxes as landscape
from examples import lostfound_assets as props
from examples import waterfall_environment as wf
from nightkit import hd
from nightkit.engine import transform

I = np.eye(3)
SKY, SUN = wf.SKY, wf.SUN
UPPER_LIGHTS = (SUN, ((2.2, 6.8, 10.2), (205, 225, 228), 2.6))
BASIN_LIGHTS = wf.BASIN_LIGHTS
CAVE_ENTRY = wf.CAVE_ENTRY
POOL_Y = wf.POOL_Y
CURTAIN_PATH = wf.CURTAIN_PATH
LOG_BRIDGE = ((-3.00, .68, 21.25), (3.00, .68, 21.25))
BOSS_SPOT = (4.78, .24, 22.40)
KNIGHT_FIGHT_SPOT = (3.53, .24, 20.94)
RIVER_SPEED = 2.58
DIVE_SPOT = (1.02, .03, 7.32)
LIP_EDGE = (1.63, .37, .26)
JUMP_FROM = (1.71, .35, .91)
RIVER_PATH = ((.34, .020, 20.63), (.22, .020, 17.55), (-.57, .020, 13.31),
              (-.36, .020, 9.97), (.81, .020, 6.57), (.36, .020, 3.42),
              (.10, .020, .82), (.13, .014, -.25))
BANK_PATH = ((3.11, .28, 19.18), (3.00, .34, 16.63), (2.98, .39, 13.95),
             (2.75, .36, 11.46), (2.72, .49, 8.92), (2.97, .31, 6.13),
             (2.32, .44, 3.56), JUMP_FROM)
BASIN_FROM_UPPER = tuple(-np.asarray(wf.FALLS_LIP))
POOL_IMPACT = (.69, POOL_Y, 3.38)
VORTEX_PATH = ((.58, POOL_Y + .042, 3.16), (1.35, POOL_Y + .042, 2.20),
               (1.48, POOL_Y + .042, 1.14), (.82, POOL_Y + .039, .09),
               (.41, POOL_Y + .035, -.55), (.55, POOL_Y + .020, -1.37),
               (.75, POOL_Y + .025, -1.85))
MAIN_PILE_CENTER = (0.0, 0.0, -2.55)
MAIN_PILE_SCALE = 1.08
MAIN_PILE_SEED = 73
PILE_TOP = props.pile_anchors(MAIN_PILE_CENTER, MAIN_PILE_SCALE)["top"]
PILE_PICKS = {k: v for k, v in props.pile_anchors(MAIN_PILE_CENTER, MAIN_PILE_SCALE).items()
              if k != "top"}
LOOT_PILES = ((MAIN_PILE_CENTER, MAIN_PILE_SEED, MAIN_PILE_SCALE),
              ((-2.31, 0, -3.03), 19, .66), ((2.49, 0, -3.78), 37, .77),
              ((-.81, 0, -5.19), 61, .71), ((2.08, 0, -6.21), 11, .64))
CAVE_FOG = (38, 47, 43)
CAVE_LIGHTS = (((0, 2.45, 4.53), (151, 230, 226), 2.32),
               ((-.39, 1.87, -.95), (255, 211, 155), 2.16),
               ((-.60, 1.53, -3.12), (243, 172, 88), 1.43),
               ((2.82, 2.21, -4.12), (139, 186, 211), 1.16),
               ((-2.85, 1.95, -5.81), (232, 173, 115), 1.18))

ROCK = ((103, 125, 124), (127, 143, 125), (148, 151, 124), (122, 137, 118))
MOSS = ((100, 145, 76), (120, 155, 81), (90, 130, 75), (132, 163, 89))
WATER = ((66, 143, 163), (71, 153, 169), (78, 163, 170), (59, 135, 157))
BARK = ((99, 69, 48), (137, 94, 58), (151, 105, 62), (116, 81, 56))
FLOWERS = ((248, 189, 83), (227, 141, 164), (165, 140, 215), (244, 219, 151))


def _v(p):
    return np.asarray(p, dtype=float)


def _face(points, col, *, emit=False):
    q = hd.face(points, col, emit=emit)
    if q is not None and emit:
        q["nobias"] = True
    return q


def _valid(faces):
    return [q for q in faces if q is not None]


def _banks_at(z):
    center = .15 + .34 * math.sin(.34 * z) + .033 * max(0, z - 25.) ** 2
    breadth = 1.82 + .48 * (1 - math.exp(-.27 * max(0, z))) + .24 * math.sin(.45 * z)
    return center, breadth


_UPPER_STEP = .94
_UPPER_REACH = (-.075, .48, 1.46, 3.48, 6.55, 15.0)


def _upper_shore(z, side):
    center, breadth = _banks_at(z)
    edge = center + side * breadth
    slope = .35 + .25 * math.sin(.29 * z)
    terrace = .45 * math.sin(.38 * z) ** 2
    heights = (-.02, .215, .235, .265, slope + terrace,
               1.35 + .52 * math.sin(z * .17) + terrace)
    return tuple((edge + side * reach, y, z) for reach, y in zip(_UPPER_REACH, heights))


def _upper_ground(z, side, reach):
    row_start = int(z / _UPPER_STEP) * _UPPER_STEP
    row_end = row_start + _UPPER_STEP
    v = (z - row_start) / _UPPER_STEP
    i = min(len(_UPPER_REACH) - 2, bisect_right(_UPPER_REACH, reach) - 1)
    u = (reach - _UPPER_REACH[i]) / (_UPPER_REACH[i + 1] - _UPPER_REACH[i])
    a, b = map(_v, _upper_shore(row_start, side)[i:i + 2])
    d, c = map(_v, _upper_shore(row_end, side)[i:i + 2])
    return (a * (1 - u - v) + b * u + d * v if u + v <= 1
            else b * (1 - v) + c * (u + v - 1) + d * (1 - u))


def _upper_floor():
    rng = np.random.default_rng(634)
    ground, water = [], []
    rows = [i * _UPPER_STEP for i in range(40)]

    for i, (z, z2) in enumerate(zip(rows, rows[1:])):
        c0, b0 = _banks_at(z)
        c1, b1 = _banks_at(z2)
        for j in range(5):
            u0, u1 = j / 5 * 2 - 1, (j + 1) / 5 * 2 - 1
            a, b = (c0 + u0 * b0, 0, z), (c0 + u1 * b0, 0, z)
            c, d = (c1 + u1 * b1, 0, z2), (c1 + u0 * b1, 0, z2)
            water += [_face((a, b, d), WATER[(i * 3 + j * 2) % 4]),
                      _face((b, c, d), WATER[(i * 3 + j * 2 + 1) % 4])]
        for side in (-1, 1):
            left, right = _upper_shore(z, side), _upper_shore(z2, side)
            for j in range(5):
                col = ROCK if j == 0 else MOSS
                color = hd.shade(hd.mix(col[(i + j * 2) % 4], col[1], .58), float(rng.uniform(.94, 1.06)))
                a, b, c, d = left[j], left[j + 1], right[j + 1], right[j]
                ground += [_face((a, b, d), color), _face((b, c, d), hd.shade(color, .965))]
    return _valid(ground), _valid(water)


def _fallen_log():
    q = []
    z = LOG_BRIDGE[0][2]
    cross = ((-.119, -.48), (.224, -.47), (.494, -.396), (.655, -.236), (.676, .012),
             (.652, .251), (.460, .454), (.183, .514), (-.104, .472), (-.258, .183), (-.26, -.17))
    rings = []
    for i, x in enumerate((-3.08, -2.57, -1.59, -.63, .32, 1.38, 2.28, 3.11)):
        rings.append([(x, y + .013 * math.sin(i * 1.62), z + ofs + .018 * math.sin(i))
                      for y, ofs in cross])
    q += hd.rings_mesh(rings, BARK[1], cap0=False, cap1=False,
                       colfn=lambda i, j: BARK[(i + 3 * j) % len(BARK)])
    # Broken longitudinal bark seams follow the cylinder faces, with a few
    # flecks of exposed wood where characters walk.
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(len(cross)):
            k = (j + 1) % len(cross)
            p0, p1, p2, p3 = (_v(v) for v in (a[j], a[k], b[j], b[k]))
            outward = hd.nz(np.cross(p1 - p0, p2 - p0))
            mid = (p0 + p1 + p2 + p3) * .25 - _v((0, .20, z))
            if outward[1:] @ mid[1:] < 0:
                outward *= -1
            for n in range(3):
                u = (.14 + .27 * n + .039 * math.sin(i * 3.39 + j)) % 1
                b0, b1 = p0 + u * (p1 - p0), p2 + u * (p3 - p2)
                along = .10 + .37 * ((i + j * .39 + n * .43) % 1)
                start = b0 + along * (b1 - b0) + outward * .010
                end = b0 + min(.96, along + .44 + .08 * (n % 2)) * (b1 - b0) + outward * .010
                width = (p1 - p0) * (.023 + .020 * (n % 2))
                q.append(_face((start, start + width, end + width * .30, end),
                               (99, 69, 48) if (i + j + n) % 4 else (165, 121, 77)))
    for sign, x in ((-1, -3.08), (1, 3.11)):
        center = _v((x + sign * .004, .204, z))
        for j in range(6, 0, -1):
            radius = .429 * j / 6
            ring = [(center[0] + sign * .0006 * (7 - j), center[1] + radius * .96 * math.cos(k * math.tau / 12),
                     center[2] + radius * math.sin(k * math.tau / 12)) for k in range(12)]
            q.append(_face(ring, ((177, 120, 71), (199, 143, 88), (160, 107, 69))[j % 3]))
    for x, length in ((-1.60, .43), (-.55, .38), (1.77, .56)):
        q += hd.limb((x, .24, z + .37), (x + length, .32, z + .60), .092, .048,
                     BARK[0], n=6, m=1)
    for x in (-2.40, .77, 2.41):
        q += wf._fern((x, .602, z - .28), .19, x)
    return _valid(q)


def _upper_rocks():
    q = []
    for i, (x, y, z) in enumerate(BANK_PATH):
        q += wf._shelf((x, y, z), rx=.44 + .035 * (i % 2), rz=.45 + .03 * (i % 4), seed=i + 25)
        q += wf._fern((x + .37, y - .03, z + .15), .29 + .030 * (i % 3), 1.11 * i)
    q += wf._shelf(LIP_EDGE, rx=.45, rz=.40, seed=62)
    for i, (x, y, z, sx, sy, sz) in enumerate((
            (-2.21, .02, .72, .53, .51, .81), (2.16, .10, -.08, .61, .52, .73),
            (-1.70, -.27, .19, .43, .36, .55), (1.64, -.16, .36, .34, .43, .57),
            (-2.5, .03, 11.54, .58, .49, .72), (-2.38, .02, 16.80, .49, .37, .59),
            (5.16, .06, 19.71, .61, .50, .51), (-3.14, .09, 21.25, .45, .32, .53),
            (3.25, .14, 21.25, .44, .31, .52), (-2.22, -.02, 3.87, .49, .37, .69),
            (2.07, -.08, 9.25, .34, .29, .51), (-2.27, -.1, 22.1, .42, .41, .52),
    )):
        q += wf._rock((x, y, z), (sx, sy, sz), i + 40)
    return q


_LOWER_Y = -6.50
_LOWER_Z = (0, -1.8, -3.2, -4.8, -6.9, -9.5, -12.4, -15.6, -19.2, -23.9,
            -29.7, -36.3, -44.3, -54.7)
_BANK_REACH = (-.03, .44, 1.05, 2.02, 3.60, 5.46, 8.12, 11.88, 18., 28.)
_VALLEY_STONE = ((93, 114, 119), (112, 126, 121), (134, 135, 113), (104, 121, 117))
_VALLEY_GREEN = ((90, 129, 83), (114, 148, 87), (78, 122, 86), (104, 139, 95))


def _lower_river(z):
    distance = max(0, -z)
    center = .4 + 3.2 * math.sin(distance * .148) - 1.6 * math.sin(distance * .26)
    width = 1.58 + 1.91 * math.exp(-((z + 4.1) / 3.65) ** 2) + .21 * math.sin(distance * .46)
    return center, width


def _valley_bank(z, side, reach):
    center, width = _lower_river(z)
    rise = .45 + 1.04 * max(0, reach - .4) ** .70
    rise += min(4.1, reach * .34) * (.41 + .42 * math.sin(.39 * z + side * 2))
    y = _LOWER_Y + rise - .40
    if reach < .45:
        y = _LOWER_Y - .05
    return center + side * (width + reach), y, z


def _valley_ground(z, side, reach):
    """Sample the same triangle as the visible bank, for seated foliage roots."""
    distances = tuple(-p for p in _LOWER_Z)
    row = min(len(distances) - 2, bisect_right(distances, -z) - 1)
    col = min(len(_BANK_REACH) - 2, bisect_right(_BANK_REACH, reach) - 1)
    low_z, high_z = _LOWER_Z[row:row + 2]
    inner, outer = _BANK_REACH[col:col + 2]
    u = (reach - inner) / (outer - inner)
    v = (z - low_z) / (high_z - low_z)
    a = _v(_valley_bank(low_z, side, inner))
    b = _v(_valley_bank(low_z, side, outer))
    c = _v(_valley_bank(high_z, side, outer))
    d = _v(_valley_bank(high_z, side, inner))
    return (a * (1 - u) + b * (u - v) + c * v if v <= u
            else a * (1 - v) + c * u + d * (v - u))


@lru_cache(maxsize=1)
def _valley_glimpse():
    stone, water, forest = [], [], []
    rng = np.random.default_rng(807)
    for row, (z, z2) in enumerate(zip(_LOWER_Z, _LOWER_Z[1:])):
        a, ra = _lower_river(z)
        b, rb = _lower_river(z2)
        for col, (u, v) in enumerate(zip((-1., -.69, -.27, .30, .73), (-.69, -.27, .30, .73, 1.))):
            points = ((a + ra * u, _LOWER_Y, z), (a + ra * v, _LOWER_Y, z),
                      (b + rb * v, _LOWER_Y, z2), (b + rb * u, _LOWER_Y, z2))
            tone = ((60, 127, 145), (62, 142, 151), (69, 155, 163),
                    (74, 151, 153), (76, 128, 133))[col]
            water.append(_face(points, hd.shade(tone, float(rng.uniform(.94, 1.08)))))
        for side in (-1, 1):
            for k, (u, v) in enumerate(zip(_BANK_REACH, _BANK_REACH[1:])):
                a, b = _valley_bank(z, side, u), _valley_bank(z, side, v)
                c, d = _valley_bank(z2, side, v), _valley_bank(z2, side, u)
                palette = _VALLEY_STONE if k < 2 else _VALLEY_GREEN
                tone = hd.shade(palette[(row + 3 * k) % 4], float(rng.uniform(.86, 1.09)))
                stone.extend((_face((a, b, c), tone), _face((a, c, d), hd.shade(tone, .95))))
            for j in range(5):
                zz = float(rng.uniform(z2 + .13, z - .13))
                reach = float(rng.uniform(1.8, 5.1) if j < 3 else rng.uniform(6.5, 15.0))
                x, y, _ = _valley_ground(zz, side, reach)
                h = float(rng.uniform(1.03, 2.92))
                col = ((57, 110, 85), (70, 122, 79), (91, 133, 76),
                       (78, 132, 98), (116, 147, 83))[(j + row) % 5]
                tree = landscape.tree(x, zz, h, col=col, trunk=(108, 83, 61), seed=47 + row * 11 + j)
                forest += transform(tree, lambda p: (p[0], p[1] + y - .11, p[2]))
            for j in range(7):
                zz = float(rng.uniform(z2 + .12, z - .12))
                reach = float(rng.uniform(.86, 5.8))
                x, y, _ = _valley_ground(zz, side, reach)
                size = float(rng.uniform(.16, .48))
                green = ((84, 136, 93), (111, 151, 90), (74, 118, 87), (135, 151, 92))[j % 4]
                forest += hd.ellip((x, y + size * .23 - .09, zz), hd.Ry(2.3 * j),
                                   (size * 1.14, size * .77, size), 6, 4, green,
                                   colfn=lambda ring, facet, _: hd.shade(green, .88 + .055 * (facet % 4)))
                if j in (0, 4) and row < 7:
                    forest += wf._fern((x - .18 * side, y - .025, zz + .13), .4 + .3 * size, j * 1.9)
            for j in range(3):
                zz = float(rng.uniform(z2 + .12, z - .12))
                x, y, _ = _valley_ground(zz, side, float(rng.uniform(.02, 1.07)))
                size = float(rng.uniform(.22, .81))
                stone += wf._rock((x, y - .06, zz), (size, size * .67, size * .92), 80 + row * 3 + j)
                if j != 1:
                    forest += wf._fern((x + side * size * .46, y + .015, zz - .09),
                                       size * .52, row * 1.72 + j)
    for i, (x, z, size) in enumerate(((.96, -5.72, .43), (1.31, -5.96, .31),
                                       (3.46, -10.20, .51), (3.60, -10.61, .32))):
        stone += wf._rock((x, _LOWER_Y - .075, z), (size, size * .78, size), 179 + i)
    for i in range(9):
        a = 1.05 + .11 * i
        stone += hd.ellip((28 * math.cos(a), -8.69, -56 + 12 * math.sin(a * 5)), I,
                          (8.2, 9.0 + 3.8 * math.sin(i * 1.51), 11.8), 10, 6,
                          (111, 157, 160) if i % 2 else (132, 170, 166), v1=math.pi / 2, closed=False)

    # Join the forest shelf to the lower banks. Follow the upper ground
    # vertices at Z=0 so oblique cameras cannot see sky under the plateau.
    river_center, river_edge = _banks_at(0)
    for side in (-1, 1):
        ledge = [(_v((river_center + side * (river_edge + dx), y - .012, .016)))
                 for dx, y in ((.02, .021), (.48, .215), (1.46, .235), (3.48, .265),
                               (6.55, .35), (15.0, 1.35))]
        tiers = [ledge]
        for row, drop in enumerate((.33, 1.28, 2.74, 4.24, 5.80, 7.30)):
            tiers.append([v + _v((side * (.22 + .14 * math.sin(i)), -drop,
                                  -.11 - .18 * row - .22 * math.sin(i * 2.18 + row)))
                          for i, v in enumerate(ledge)])
        for row, (upper, lower) in enumerate(zip(tiers, tiers[1:])):
            for i in range(len(ledge) - 1):
                palette = _VALLEY_GREEN if row == 0 else _VALLEY_STONE
                color = palette[(i + row * 3) % len(palette)]
                stone.extend((_face((upper[i], lower[i], lower[i + 1]), color),
                              _face((upper[i], lower[i + 1], upper[i + 1]), hd.shade(color, .94))))
    # Wet cliff faces sit beside the fall. The loose rock shelves hide the
    # flat seam where the upper grass meets the drop.
    for side in (-1, 1):
        for i in range(5):
            x = side * (2.24 + i * .87)
            stone += wf._rock((x, -3.42 - .20 * (i % 3), -.31 + .31 * math.sin(i)),
                              (.66 + .22 * i, 3.58, .73 + .22 * i), 44 + i + 8 * side)
            for level in range(3):
                y = -.48 - level * 1.95
                z = -.98 + .12 * math.cos(level + 2 * i)
                stone += wf._rock((x, y, z), (.59 + .09 * i, .42 + .16 * level, .67), 88 + i * 3 + level)
                if level != 2:
                    forest += wf._fern((x + .14 * side, y + .25 + .09 * level, z - .17),
                                       .34 + .07 * (i % 3), i + level * 2.8)
    # The foot of the fall makes the rainbow. Use contiguous bands to keep
    # individual pixels from punching gaps in the arc at phone resolution.
    tones = ((220, 157, 146), (228, 185, 144), (228, 210, 153),
             (172, 206, 150), (143, 193, 194), (171, 172, 208))
    for band, tone in enumerate(tones):
        radius = 2.76 - .064 * band
        for i in range(28):
            a, b = .12 + .104 * i, .12 + .104 * (i + 1)
            col = hd.mix((137, 185, 187), tone, .47 + .29 * math.sin(math.pi * i / 28))
            water.append(_face(((r * math.cos(u) + .32, -6.37 + r * math.sin(u) * .74, -3.14)
                                for r, u in ((radius - .064, a), (radius, a),
                                             (radius, b), (radius - .064, b))), col, emit=True))
    return _valid(stone) + _valid(water) + _valid(forest)


def _lower_life(t):
    q = []
    for i in range(53):
        distance = 1.23 + (i * 3.29 + t * (1.54 + .18 * (i % 4))) % 35.7
        z = -distance
        center, width = _lower_river(z)
        x = center + width * (.91 * math.sin(i * 2.306))
        length, stretch = .20 + .133 * (i % 7), .018 + .013 * (i % 5)
        y = _LOWER_Y + .016
        q.append(_face(((x - stretch, y, z + length), (x + stretch, y, z + length * .78),
                        (x + .02, y, z - length), (x - stretch, y, z - length * .39)),
                       (144, 193, 193) if i % 5 else (185, 219, 208), emit=True))
    for i in range(38):
        u = (t * (.74 + .037 * (i % 6)) + i * .221) % 1
        angle = i * 2.841 + .14 * math.sin(t + i)
        x = (.12 + u * 1.76) * math.cos(angle)
        z = -1.41 - (u * 1.28 + .19) * (1 + .38 * math.sin(angle))
        y = _LOWER_Y + .055 + (.47 + .69 * (i % 5) / 4) * math.sin(math.pi * u) * (1 - u)
        size = .030 + .071 * (i % 7) / 6
        q += hd.ellip((x, y, z), I, (size * (1 + u), size * (1 - .2 * u), size),
                      6, 3, hd.mix((198, 228, 219), (145, 196, 193), u), closed=False)
    for j in range(4):
        u = (t * .68 + j / 4) % 1
        radius = .43 + 2.13 * u
        color = hd.mix((182, 218, 209), (98, 166, 169), u)
        for k in range(10):
            angle = k * .65 + j * 1.28 + .13 * math.sin(t * 1.64 + k)
            length = .18 + .20 * ((k * .31 + j * .19) % 1)
            width = .020 + .035 * (1 - u)
            x = .12 + .14 * u * math.cos(k * 2)
            z = -1.68 - .43 * u
            points = [(x + r * math.cos(angle + phase), _LOWER_Y + .024 + j * .0018,
                       z + r * .84 * math.sin(angle + phase))
                      for r, phase in ((radius, 0), (radius + width, length * .19),
                                       (radius + width * .51, length), (radius - width, length * .80))]
            q.append(_face(points, color, emit=True))
    for i in range(7):
        u = (t * .092 + i * .091 + .24) % 1
        x = -5.5 + 10.6 * u + .46 * math.sin(i * 1.88)
        y = -2.41 + .18 * i + .51 * math.sin(u * 5.1 + i * .63)
        z = -8.7 - .76 * i - 1.09 * math.cos(u * 5.2)
        scale = .17 + .034 * (i % 4)
        beat = .80 * math.sin(t * 8.6 + i * 1.27)
        body = _v((x, y, z))
        for side in (-1, 1):
            elbow = body + _v((.06, scale * .44 * beat, side * scale * .69))
            tip = body + _v((-.115, scale * beat, side * scale * 1.55))
            q.append(_face((body + (.14, 0, 0), elbow, tip, body - (.041, .025, 0)),
                           (59, 79, 81) if i % 2 else (76, 94, 98), emit=True))
    for i in range(36):
        side = -1 if i % 2 else 1
        z = -1.29 - (i * .932) % 13.65
        reach = .49 + .81 * ((i * .31) % 1)
        x, y, z = _valley_ground(z, side, reach)
        q += wf._plant((x, y - .035, z), .28 + .103 * (i % 6), i * 1.43, t,
                       flower=FLOWERS[i % 4] if i % 3 == 0 else None, cattail=i % 3 == 1)
    return _valid(q)


@lru_cache(maxsize=1)
def _cloud_shape():
    clouds = []
    for i, (x, y, z, r) in enumerate(((-21, 10.8, 44, 4.8), (-8.2, 13.4, 62, 5.3),
                                      (7.4, 11.2, 48, 5.9), (20., 14.3, 57, 6.7),
                                      (-17.9, 17.3, 72, 6.6), (.8, 15.4, 81, 4.7))):
        for j, (dx, dy, dz, scale) in enumerate(((-.62, -.12, .15, .48), (-.20, .22, .07, .69),
                                                 (.27, .06, -.07, .59), (.70, -.13, .17, .40))):
            center = (x + dx * r, y + dy * r, z + dz * r)
            col = ((200, 223, 230), (215, 233, 233), (203, 225, 232), (188, 217, 228))[j]
            clouds += hd.ellip(center, hd.Ry(.60 * i), (r * scale, r * scale * .40, r * scale * .61),
                               9, 4, col, closed=False)
    for face in clouds:
        face["emit"] = face["nobias"] = True
    return clouds


def _clouds(t, *, basin=False):
    drift = .21 * t
    if basin:
        return transform([f.copy() for f in _cloud_shape()],
                         lambda p: (-p[0] + drift, p[1] + 1.1, -p[2] + 17.0))
    return transform([f.copy() for f in _cloud_shape()], lambda p: (p[0] + drift, p[1] + .10, p[2]))


def _grove():
    q = []
    rng = np.random.default_rng(893)
    for side in (-1, 1):
        for i in range(18):
            z = 1.8 + i * 1.95 + float(rng.uniform(-.50, .50))
            reach = float(rng.uniform(2.60, 8.65))
            if side > 0 and 18.8 <= z <= 25.4:
                reach += 2.2
            x, y, z = _upper_ground(z, side, reach)
            tint = ((63, 119, 86), (91, 138, 79), (74, 133, 88), (122, 156, 86))[i % 4]
            size = float(rng.uniform(2.4, 5.0))
            if i % 4 == 2:
                trunk = _v((x, y, z))
                crown = trunk + (.18, size * .73, -.12)
                q += hd.limb(trunk, crown, size * .037, size * .024, (115, 83, 61), n=6, m=1)
                for branch, offset in enumerate(((-.67, -.15, -.08), (.53, .16, .0), (.04, .54, .33))):
                    head = crown + size * .22 * _v(offset)
                    q += hd.ellip(head, hd.Ry(i + branch * 1.9),
                                  (size * .29, size * .23, size * .27), 7, 4,
                                  hd.shade(tint, .88 + .13 * branch))
            else:
                tree = landscape.tree(x, z, size, col=tint, trunk=(116, 81, 58), seed=i + 83)
                q += transform(tree, lambda p: (p[0], p[1] + y - .04, p[2]))
        for i in range(42):
            z = float(rng.uniform(1.0, 32.2))
            reach = float(rng.uniform(.61, 4.20))
            if side > 0 and 18.7 < z < 24.9 and reach < 3.45:
                continue
            x, y, z = _upper_ground(z, side, reach)
            size = float(rng.uniform(.24, .73))
            q += wf._fern((x, y, z), size, i * 1.729)
            if i % 3 != 1:
                q += wf._rock((x + .17 * side, y - .025, z + .077),
                              (.47 * size, .31 * size, .61 * size), 923 + i)
            if i % 4 == 0:
                for j in range(3):
                    q += wf._plant((x + .12 * j, y, z + .104 * j), size * (.39 + .09 * j),
                                   j + i * .56, 0, flower=FLOWERS[(i + j) % 4])
    for i, (side, reach, z, height) in enumerate(((-1, 3.51, 22.1, 4.31),
                                                   (1, 4.18, 23.9, 4.50),
                                                   (-1, 2.99, 18.8, 4.08),
                                                   (1, 3.17, 29.3, 4.81))):
        x, y, z = _upper_ground(z, side, reach)
        base = _v((x, y, z))
        fork = base + (.21 * side, height * .74, .11)
        q += hd.limb(base, fork, height * .037, height * .025, (122, 86, 65), n=7, m=2)
        for j, off in enumerate(((-.67, -.11, -.49), (.71, .31, .30), (.25, .68, -.26), (.53, .01, -.71))):
            branch = fork + height * .30 * _v(off)
            q += hd.limb(fork - (0, .27, 0), branch, .076, .034, (118, 82, 59), n=5, m=1)
            color = ((79, 133, 73), (105, 151, 78), (90, 148, 88), (71, 122, 78))[(j + i) % 4]
            q += hd.ellip(branch, hd.Ry(i * .4 + j * .76), (1.17 + .15 * (j % 3), .82, 1.17),
                          9, 4, color, colfn=lambda ring, facet, _: hd.shade(color, .88 + .06 * (facet % 4)))
    for i in range(14):
        x, y, z = _upper_ground(23.21 + .22 * i, -1, .23 + .13 * (i % 4))
        q += wf._fern((x, y, z), .27 + .044 * (i % 6), i * .72)
    # Worn stone chips mark the beaten path around the log's landings.
    for side in (-1, 1):
        for i in range(18):
            reach = float(rng.uniform(.67, 2.49))
            x, y, z = _upper_ground(float(rng.uniform(20.47, 22.86)), side, reach)
            size = float(rng.uniform(.029, .109))
            q += wf._rock((x, y - size * .35, z), (size, size * .67, size * .84), 202 + i)
    return q


@lru_cache(maxsize=1)
def _upper_static():
    q, water = _upper_floor()
    forest = _grove()
    for i, (x, z, h) in enumerate(((-4.30, 1.19, 4.45), (4.92, 2.22, 5.7), (-5.49, 5.7, 6.1),
                                   (5.21, 6.32, 4.8), (-4.11, 9.9, 4.66), (-7.32, 11.4, 5.7),
                                   (5.67, 10.1, 5.6), (6.18, 15.4, 5.2), (-4.25, 13.5, 4.4),
                                   (-4.91, 17.2, 5.6), (-6.2, 21.9, 5.9), (7.52, 20.4, 5.8),
                                   (7.44, 25.20, 5.3), (-4.93, 25.3, 5.6), (4.43, 26.9, 4.7),
                                   (-9, 26.3, 6.4), (9.4, 17.2, 6.2), (-9.5, 3.9, 6.4),
                                   (9.4, 5.9, 6.5), (-9.3, 19.2, 5.9))):
        forest += landscape.tree(x, z, h, col=((69, 122, 75), (85, 134, 73),
                                               (60, 110, 74), (105, 144, 77))[i % 4],
                                 trunk=(118, 82, 53), seed=i + 81)
    rocks = _upper_rocks()
    for i in range(32):
        side = -1 if i % 2 else 1
        z = 1.1 + (i * 2.311) % 28.2
        x0, width = _banks_at(z)
        x = x0 + side * (width + .47 + .25 * (i % 4))
        if 19.2 < z < 23.8 and side > 0:
            x = max(x, 5.5)
        forest += wf._fern((x, .217, z), .19 + .051 * (i % 6), i * 1.4)
        if i % 4 == 0:
            rocks += wf._rock((x, .19, z), (.27, .28, .30), i + 12)
    for i, (x, z, y) in enumerate(((-2.46, 22.34, .17), (-3.19, 23.73, .19),
                                    (-2.73, 24.39, .18), (4.58, 23.88, .23),
                                    (5.22, 20.37, .22), (5.70, 22.46, .24),
                                    (3.05, 1.48, .21), (-2.70, 2.61, .22),
                                    (-2.43, 4.48, .21), (-3.63, 4.05, .23))):
        forest += wf._fern((x, y, z), .30 + .09 * (i % 4), i * 1.28)
        rocks += wf._rock((x + .22, y - .03, z - .25), (.31, .29, .33), 192 + i)
        for j in range(4):
            forest += wf._plant((x + .14 * j, y, z - .17 + .11 * j), .19 + .09 * (j % 3),
                                4.13 * i + .51 * j, 0, flower=FLOWERS[(i + j) % 4])
    for z in (-.07, .26, .60):
        for x in (-1.83, 1.70):
            rocks += wf._rock((x, .02, z), (.44, .37, .33), round((x + z + 4) * 8))
    return (q, water, forest, rocks, _fallen_log())


def _water_flow(t):
    q = []
    for i in range(66):
        z = (i * 2.117 - t * (1.57 + .078 * (i % 5))) % 29.1
        cx, width = _banks_at(z)
        x = cx + width * ((i * .64761) % 1.86 - .93)
        length = .18 + .14 * (i % 7)
        y = .011 + .0002 * (i % 13)
        q.append(_face(((x + .027, y, z - length), (x + .047, y, z + length * .81),
                        (x + .006, y, z + length), (x - .021, y, z - length * .64)),
                       (158, 211, 207) if i % 6 == 0 else (109, 180, 192), emit=True))
    for i in range(28):
        u = (i * .117 + t * (.42 + .05 * (i % 3))) % 1
        z = 23.22 - 4.61 * u
        c, w = _banks_at(z)
        x = c + w * .80 * math.sin(i * 2.399)
        half = .025 + .028 * (i % 4)
        y = .017 + .002 * math.sin(t * 2.93 + i)
        shade = (170, 195, 148) if i % 7 == 0 else (144, 192, 186)
        q.append(_face(((x - half, y, z + .23), (x + .014, y, z + .12),
                        (x + half, y, z - .089), (x - half * .62, y, z - .21)), shade, emit=True))
    center, width = _banks_at(0)
    bands = 16
    def fall_x(u, lane):
        return center + (lane * (width + .28 * u) + .08 * u * math.sin(lane * 9.3))
    def fall_z(u, lane):
        return -1.62 * u ** .68 + .083 * u * math.sin(8.6 * lane + 2.2 * u)
    def sheet_point(u, lane, lift=0):
        return fall_x(u, lane), .004 - 6.51 * u ** 1.2 + lift, fall_z(u, lane) - .007 * bool(lift)

    for i in range(bands):
        a, b = i / bands * 2 - 1, (i + 1) / bands * 2 - 1
        for j, (u, v) in enumerate(zip((0., .07, .21, .46, .72), (.07, .21, .46, .72, 1.0))):
            base = WATER[(i + (j // 2) * 3) % 4]
            col = hd.mix(base, (137, 204, 205), .32 + .21 * math.sin(i * 2.03) + .085 * j)
            p0, p1, p2, p3 = (sheet_point(y, x) for y, x in ((u, a), (u, b), (v, b), (v, a)))
            q.extend((_face((p0, p1, p2), col), _face((p0, p2, p3), hd.shade(col, .97))))
    for i in range(60):
        u = (i * .2137 + t * (.78 + .046 * (i % 4))) % 1
        lane = -.975 + 1.90 * ((i * .38083) % 1)
        v = min(1., u + .045 + .024 * (i % 5))
        span = .009 + .008 * (i % 5)
        points = [sheet_point(depth, x, .022) for depth, x in
                  ((u, lane), (u, lane + span), (v, lane + span * .55), (v, lane))]
        q.append(_face(points, (155, 212, 213) if i % 3 else (190, 225, 220), emit=True))
    for i in range(33):
        u = (t * 1.42 + i * .1391) % 1
        x = center + width * .91 * math.sin(i * 2.347) + .09 * math.sin(t * 1.42 + i)
        y = .018 + .106 * math.sin(math.pi * u) * (1 - u)
        z = .68 - .83 * u
        spread = .026 + .031 * (i % 5)
        length = .057 + .036 * (i % 4)
        q.append(_face(((x - spread, y, z), (x, y, z + length), (x + spread, y, z + length * .27),
                        (x + .014, y - .024 * u, z - .064)),
                       (184, 221, 214) if i % 4 else (202, 229, 218), emit=True))
    return _valid(q)


def _upper_life(t):
    q = landscape.birds(t + .61)
    for i in range(39):
        side = -1 if i % 2 else 1
        z = .7 + (i * 1.623) % 29.4
        cx, width = _banks_at(z)
        x = cx + side * (width + .64 + (i % 6) * .158)
        if 18.9 < z < 24.1 and side > 0:
            x = max(5.51, x)
        q += wf._plant((x, .218, z), .24 + .087 * (i % 5), i * 1.13, t,
                       flower=FLOWERS[i % 4] if i % 3 == 0 else None, cattail=i % 5 == 1)
    for i in range(20):
        side = -1 if i % 2 else 1
        x = side * (2.17 + .19 * (i % 6))
        z = .19 + (i % 9) * .236
        q += wf._plant((x, .11 + .023 * (i % 6), z), .28 + .088 * (i % 4), i * 1.91, t,
                       flower=FLOWERS[i % 4] if i % 3 else None, cattail=i % 4 == 0)
    for i in range(38):
        side = -1 if i % 2 else 1
        z = 16.25 + (i * .689) % 11.72
        reach = .30 + (i * .151) % 1.53
        if side > 0 and 19.1 < z < 23.8:
            reach += 3.09
        x, y, z = _upper_ground(z, side, reach)
        q += wf._plant((x, y, z), .25 + .084 * (i % 5), i * 1.95, t,
                       flower=FLOWERS[i % 4] if i % 3 != 2 else None, cattail=i % 6 == 1)
    for i in range(12):
        u = (i * .371 + t * .048) % 1
        x = -.60 + 1.42 * math.sin(i * 2.26)
        z = 32.20 - 5.13 * u
        y = .9 + 1.07 * math.sin(i * 1.391) + .13 * math.sin(5.2 * t + i)
        spread = .045 + .047 * abs(math.sin(9.3 * t + i))
        for side in (-1, 1):
            q.append(_face(((x, y, z), (x + side * spread, y + .028, z + .042),
                            (x + side * spread * .62, y -.018, z + .077)),
                           FLOWERS[i % 4], emit=True))
    for i in range(8):
        side = -1 if i % 2 else 1
        x = side * (2.95 + .11 * i) + .33 * math.cos(t * 1.91 + i)
        y, z = .67 + .24 * i + .16 * math.sin(t * 3.5 + i), .91 + i * 2.68 + .51 * math.sin(t * 1.3 + i)
        w = .064 + .052 * abs(math.sin(t * 15 + i))
        for s in (-1, 1):
            q.append(_face(((x, y, z - .042), (x + s * w, y + .047, z + .016), (x, y, z + .059)),
                           FLOWERS[i % 4], emit=True))
    return _valid(q)


def _lily_banks(t):
    q = []
    for i in range(26):
        side = -1 if i % 2 else 1
        z = 9.2 + (i * 1.823) % 16.2
        center, width = _banks_at(z)
        wobble = .021 * math.sin(t * 2.7 + i)
        x = center + side * (width - .26 - .40 * ((i * .731) % 1))
        r = .095 + .088 * ((i * .674) % 1)
        y = .020 + .003 * math.sin(t * 3.2 - i)
        spin = i * 2.921 + wobble
        points = [(x + r * math.cos(spin + j * .78), y, z + r * .84 * math.sin(spin + j * .78))
                  for j in range(8)]
        for j, (b, c) in enumerate(zip(points, points[1:])):
            q.append(_face(((x, y + .006, z), b, c), ((77, 126, 82), (111, 150, 81),
                                                     (93, 141, 82))[(i + j) % 3]))
        if i % 5 in (0, 3):
            flower = _v((x, y + .030, z))
            for j in range(6):
                angle = .6 * i + j * math.tau / 6
                axis = _v((math.cos(angle), 0, math.sin(angle)))
                cross = _v((-axis[2], 0, axis[0]))
                q.append(_face((flower, flower + .040 * axis + .023 * cross + (0, .018, 0),
                                flower + .093 * axis + (0, .039, 0),
                                flower + .043 * axis - .025 * cross + (0, .018, 0)),
                               (225, 173, 207) if i % 2 else (234, 212, 173)))
            q += hd.ellip(flower, I, (.027, .023, .027), 6, 3, (230, 176, 103), closed=False)
    return _valid(q)


def upper_river_environment(t=0.0, *, valley=True):
    """Upper fight shore, trunk crossing, chase banks and the river's lip."""
    base = _upper_static()
    lower = (_valley_glimpse(), _lower_life(t)) if valley else ()
    return (*lower, *base, _water_flow(t), _upper_life(t) + _lily_banks(t) + _clouds(t))


_POOL_INTAKE = (.41, POOL_Y + .017, -.53)
_POOL_MIST = (174, 210, 199)


def vortex_motion(t):
    """Broken spiral foam on the water plane around the curtain intake."""
    faces = []
    cx, y, cz = _POOL_INTAKE
    for turn in range(3):
        for i in range(19):
            phase = (i / 19 + t * .33) % 1
            radius = .19 + (1.58 + .14 * turn) * phase ** 1.15
            angle = turn * math.tau / 3 + phase * 5.2 - 1.9 * t
            span = .10 + .15 * (i % 4) / 3
            width = (.018 + .012 * (i % 3)) * (.54 + phase * .70)
            fade = math.sin(math.pi * phase)
            color = hd.mix((105, 165, 175), (191, 226, 218), .24 + .58 * fade)
            points = [(cx + r * math.cos(a), y + turn * .0006, cz + r * 1.33 * math.sin(a))
                      for r, a in ((radius + width, angle - span),
                                   (radius + width * .57, angle + span),
                                   (radius - width, angle + span * .86), (radius, angle - span * .72))]
            faces.append(_face(points, color, emit=True))
    return _valid(faces)


def _bank_height(faces, x, z):
    """Project dressing onto the dry shore triangles used by the base set."""
    hit = []
    for f in faces:
        a, b, c = map(_v, f["p"])
        sx, sz = x - a[0], z - a[2]
        bx, bz = b[0] - a[0], b[2] - a[2]
        cx, cz = c[0] - a[0], c[2] - a[2]
        det = bx * cz - bz * cx
        if abs(det) < 1e-8:
            continue
        u, v = (sx * cz - sz * cx) / det, (bx * sz - bz * sx) / det
        if u >= -1e-6 and v >= -1e-6 and u + v <= 1.000001:
            hit.append(a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
    return max(hit, default=POOL_Y - .075)


@lru_cache(maxsize=1)
def _pool_dressing():
    shore = wf._basin_static()[0]
    q, plants, water, rainbow = [], [], [], []
    rng = np.random.default_rng(615)
    for i in range(18):
        for side in (-1, 1):
            z = -3.82 + i * .71 + float(rng.uniform(-.14, .14))
            x = side * (4.98 - .141 * max(0, z) + float(rng.uniform(-.27, 1.79)))
            if x < 0 and .09 < z < 2.36:
                continue
            y = _bank_height(shore, x, z)
            if y <= POOL_Y + .075:
                continue
            size = float(rng.uniform(.25, .65))
            q += wf._rock((x, y - size * .19, z), (.67 * size, .67 * size, size), 637 + i)
            q += wf._fern((x + .15 * side, y, z - .17), size, i * .98)
            for j in range(3):
                xx, zz = x + side * (.23 + .19 * j), z + .18 * j
                yy = _bank_height(shore, xx, zz)
                plants.append(((xx, yy, zz), .31 + .084 * (i % 4), j + i * .76,
                               FLOWERS[(i + j) % 4] if j != 1 else None, j == 1))
    for side in (-1, 1):
        for i in range(8):
            x = side * (1.98 + .31 * i)
            y = 6.71 - .29 * (i % 4) + .10 * math.sin(i)
            z = -2.29 - .26 * i
            q += wf._rock((x, y - .33, z), (.97, .64, .89), 31 + i)
            q += wf._fern((x + side * .14, y + .07, z + .16), .36 + .038 * i, i * .99)
            if i % 2:
                tree = landscape.tree(x, z, 1.67 + .29 * i, col=_VALLEY_GREEN[(i // 2) % 4],
                                      trunk=(113, 84, 59), seed=i + 224)
                q += transform(tree, lambda p: (p[0], p[1] + y + .18, p[2]))
            for j in range(4):
                sy = 1.18 + 1.25 * j
                sx = side * (2.66 + .24 * math.cos(i + j) + .077 * i)
                sz = -1.83 - .10 * i + .31 * math.sin(j)
                size = .24 + .045 * (i % 5)
                q += wf._rock((sx, sy, sz), (size * 1.5, size * .55, size * 1.05), 275 + j + 4 * i)
                if i % 2:
                    q += wf._fern((sx, sy + .10, sz + .055), size * .70, j + .3 * i)

    # Use softly graded shallow/deep facets below the foam. The sheet and
    # existing path/ledge geometry still come from the base basin.
    xs = np.linspace(-6.8, 6.8, 15)
    zs = (-5.9, -3.9, -2.5, -1.58, -.7, .22, 1.2, 2.1, 3.18, 4.33, 5.8, 7.62,
          9.70, 12.09, 15.25, 19.0, 23.7, 28.0)
    for j, (z, zz) in enumerate(zip(zs, zs[1:])):
        for i, (x, xx) in enumerate(zip(xs, xs[1:])):
            shallow = np.clip((abs(.5 * (x + xx)) - .62) / (3.72 - .12 * max(0, min(10, z))), 0, 1)
            foam = .15 * np.exp(-((z + 1.13) ** 2 + .20 * x * x) * 1.20)
            col = hd.mix((55, 118, 143), (85, 157, 157), float(shallow + foam * (1 - shallow)))
            color = hd.shade(col, float(rng.uniform(.953, 1.052)))
            water.append(_face(((x, POOL_Y, z), (xx, POOL_Y, z),
                                (xx, POOL_Y, zz), (x, POOL_Y, zz)), color))
    for band, color in enumerate(((224, 153, 149), (233, 177, 139), (224, 205, 142),
                                  (177, 212, 151), (134, 191, 184), (164, 166, 207))):
        r = 2.33 - .066 * band
        for i in range(29):
            a, b = .16 + .098 * i, .16 + .098 * (i + 1)
            points = [(u * math.cos(theta), .56 + .78 * u * math.sin(theta), .105)
                      for u, theta in ((r - .066, a), (r, a), (r, b), (r - .066, b))]
            rainbow.append(_face(points, hd.mix((138, 186, 194), color,
                                                .39 + .30 * math.sin(math.pi * i / 29)), emit=True))
    return _valid(q), plants, _valid(water), _valid(rainbow)


def _pool_air(t, plants):
    q = []
    for position, height, phase, color, reed in plants:
        q += wf._plant(position, height, phase, t, flower=color, cattail=reed)
    for i in range(48):
        phase = (t * (.67 + .086 * (i % 3)) + i * .237) % 1
        x = (1.39 + .64 * phase) * math.sin(i * 2.299)
        y = POOL_Y + .042 + (.3 + .41 * (i % 6) / 5) * math.sin(phase * math.pi)
        z = -.94 + .88 * phase + .18 * math.sin(i * 1.8)
        size = .027 + .075 * math.sin(math.pi * phase)
        q += hd.ellip((x, y, z), I, (size * 1.23, size * .56, size), 6, 3,
                      hd.mix((192, 224, 211), _POOL_MIST, phase), closed=False)
    for i in range(57):
        phase = (t * .21 + i * .2819) % 1
        z = -.76 + phase * 13.75
        r = (3.21 - min(10, z) * .116) * (.13 + .79 * ((i * .389) % 1.0))
        x = r * (-1 if i % 2 else 1) + .16 * math.sin(phase * 7.1 + i)
        y = POOL_Y + .009
        length = .20 + .29 * (i % 5) / 4
        width = .017 + .027 * (i % 3) / 2
        shade = hd.mix((105, 166, 176), (166, 204, 206), .18 + .41 * math.sin(phase * math.pi))
        q.append(_face(((x - length, y, z + .031), (x + width, y, z + width),
                        (x + length, y, z -.027), (x - width, y, z - width)), shade, emit=True))
    for i in range(9):
        u = (t * .096 + .223 * i + .17) % 1
        side = -1 if i % 2 else 1
        x = side * (3.12 + .56 * math.sin(u * math.tau + i))
        y, z = .90 + .32 * (i % 4) + .17 * math.sin(t * 5.5 + i), 4.3 - 3.78 * u
        width = .026 + .060 * abs(math.sin(t * 15 + i))
        for s in (-1, 1):
            q.append(_face(((x, y, z), (x + s * width, y + .019, z + .032), (x, y, z + .052)),
                           FLOWERS[i % 4], emit=True))
    return _valid(q)


def _pool_curtain(t):
    # Shared strip edges stay stitched as the sheet breathes. The brighter
    # streaks accelerate toward the splash and sit on the face of the sheet.
    q = []
    columns = 18
    heights = (0., .075, .17, .29, .43, .60, .78, .91, 1.)
    palette = ((79, 154, 173), (94, 170, 184), (108, 184, 194), (83, 159, 178))

    def point(lane, v, lift=0):
        width = wf.FALLS_WIDTH * (.92 + .10 * (1 - v) ** 1.3)
        x = lane * width
        y = POOL_Y + (wf.FALLS_TOP_Y - POOL_Y) * v
        z = wf._falls_z(y) + .038 * math.sin(lane * 22.4 + 1.81 * t + v * 2.3)
        return x, y, z + lift

    for i in range(columns):
        a, b = i / columns - .5, (i + 1) / columns - .5
        for h, (v, u) in enumerate(zip(heights, heights[1:])):
            p0, p1, p2, p3 = (point(l, y) for l, y in ((a, v), (b, v), (b, u), (a, u)))
            color = hd.mix(palette[(i * 7) % 4], palette[(i + 1) % 4],
                           .13 + .40 * (1 - u) + .11 * math.sin(i + h * .52 + 2.3 * t))
            q.extend((_face((p0, p1, p2), color), _face((p0, p2, p3), hd.shade(color, .983))))
    for i in range(87):
        u = (i * .2873 + t * (.64 + .047 * (i % 4))) % 1
        high = 1 - u ** 1.43
        low = max(.005, high - .055 - .060 * (i % 6) / 5)
        lane = -.484 + .946 * ((i * .8131) % 1)
        span = .003 + .007 * (i % 3) / 2
        bright = .23 + .72 * math.sin(math.pi * u)
        col = hd.mix((122, 192, 201), (184, 224, 217), bright)
        points = [point(l, v, .024) for l, v in ((lane, high), (lane + span, high),
                        (lane + span * .64, low), (lane, low))]
        q.append(_face(points, col, emit=True))
    return _valid(q)


def basin_environment(t=0.0, *, fisherman=False):
    """Base Waterfall geometry with wooded cliffs, surface detail and an active intake."""
    ground, _water, cliff, banks, _curtain, spray, _rainbow, wildlife, *dock = (
        wf.waterfall_environment(t, fisherman=fisherman)
    )
    dressing, plants, water, rainbow = _pool_dressing()
    airborne = [face for face in spray if abs(face["c"][1] - (POOL_Y + .012)) > .0003]
    return (ground, water, cliff, banks, _pool_curtain(t), airborne, rainbow, wildlife, vortex_motion(t),
            *dock, dressing, _pool_air(t, plants) + _clouds(t, basin=True))


def cave_lights(t):
    """Light reflected by the entrance curtain and the stream."""
    lights = list(CAVE_LIGHTS)
    center, color, strength = lights[0]
    lights[0] = ((center[0] + .21 * math.sin(t * 1.81), center[1], center[2]),
                 color, strength * (.97 + .083 * math.sin(t * 2.7)))
    return tuple(lights)


@lru_cache(maxsize=1)
def _cave_rockwork():
    floor, original, *_ = wf._cave_static()
    walls = []
    for face in original:
        x, y, z = face["c"]
        steel = (34, 50, 53) if y > 2.7 else (49, 69, 69)
        weight = (.49 if y > 2.7 else .37) + .10 * math.sin(.77 * x + .64 * z)
        color = hd.mix(face["col"], steel, weight)
        walls.append({**face, "col": color})
    stone = []
    rng = np.random.default_rng(372)
    tones = ((61, 84, 78), (72, 94, 81), (86, 99, 84), (61, 74, 73))
    for j in range(8):
        z0 = 3.70 - 1.34 * j
        for i, x in enumerate((-2.64, -.91, 1.25, 2.80)):
            x += float(rng.uniform(-.38, .33))
            z = z0 + float(rng.uniform(-.39, .40))
            start = _v((x, 4.35 + .10 * (j % 4), z))
            length = float(rng.uniform(.68, 1.30)) + (.37 if i in (0, 3) else 0.)
            angle = float(rng.uniform(-.21, .19))
            r = hd.Rz(angle) @ hd.Rx(-.15 + .08 * (j % 3))
            col = tones[(i + j) % len(tones)]
            wide = .145 + .070 * ((i + 2 * j) % 4)
            stone += hd.lathe(start, r, ((.009, -length), (wide * .53, -length * .52),
                                        (wide * .69, -length * .24), (wide, 0)),
                              7, col, colfn=lambda ring, face: hd.shade(col, .89 + .055 * (face % 4)))
    # Wall buttresses meet the old shell and frame the loot lane.
    for side in (-1, 1):
        for i, z in enumerate((3.14, 1.57, -.42, -2.71, -4.52, -6.0)):
            x = side * (3.88 + .17 * math.sin(i))
            stone += wf._rock((x, .43, z), (.74, .62, .61), 858 + i, cave=True)
            stone += wf._rock((x + .46 * side, 1.21 + .16 * (i % 3), z - .15),
                              (.91, 1.30, .93), 155 + i, cave=True)
            pos = (x - .43 * side, .043, z + .22)
            stone += wf._fern(pos, .45 + .051 * (i % 5), i + side)
            for j in range(3):
                xx, zz = x - side * (.51 - .13 * j), z + .41 + .09 * j
                height = .077 + .053 * (j % 3)
                stone += hd.limb((xx, .021, zz), (xx - .021 * side, height, zz),
                                 .013, .010, (144, 130, 92), n=5, m=1)
                hue = ((159, 111, 152), (169, 120, 80), (101, 170, 155))[(i + j) % 3]
                stone += hd.ellip((xx - .021 * side, height + .007, zz), I,
                                  (.052 + .016 * j, .034, .048 + .011 * j), 7, 4, hue,
                                  v1=math.pi * .57)
    for i, (x, z) in enumerate(((-1.85, 1.35), (1.92, 1.67), (-1.72, .11),
                                 (1.83, .20), (2.60, -4.57), (-2.83, -4.86), (.28, -6.17))):
        stone += wf._rock((x, -.027, z), (.47, .20, .37), 80 + i, cave=True)
        stone += wf._fern((x + .17, .05, z + .047), .46, 4.2 + i)
        for k in range(3):
            color = ((117, 142, 170), (105, 159, 156), (146, 113, 164))[i % 3]
            point = (x - .14 + k * .15, .045, z - k * .083)
            stone += wf._crystal(point, .47 + .19 * (k % 3), color, 1.7 * k + i)
    return floor, walls, _valid(stone)


def _damp_cave(t):
    q = []
    for i in range(7):
        x = 1.41 + (i * .51) % 2.27
        if i % 3 == 0:
            x *= -1
        z = 1.87 - (i * 1.37) % 7.02
        u = (t * .62 + i * .311) % 1
        y = .048 + (3.24 + .47 * (i % 3)) * (1 - u * u)
        size = .007 + .007 * u
        q += hd.ellip((x, y, z), I, (size, size * 1.85, size * .86), 6, 3,
                      (127, 182, 180), closed=False)
        if u >= .87:
            radius = .036 + .82 * (u - .87)
            q += wf._ring((x, .025, z), radius, .008, (103, 155, 151), sides=12, emit=True)
    for i in range(17):
        # Broken water reflections cross the foreground, in the direction of
        # the entry light. Keep them faint beside the central gold silhouette.
        drift = t * .66 + i * 1.77
        z = 4.68 - (i * .492 + .48 * t) % 5.22
        x = -.24 + 2.12 * math.sin(drift * .43)
        y = .016 + .0001 * i
        width, length = .041 + .03 * (i % 3), .19 + .13 * (i % 4)
        col = hd.mix((75, 110, 96), (111, 148, 135), .55 + .31 * math.sin(drift))
        q.append(_face(((x - width, y, z), (x + width, y, z - .052),
                        (x + .19 + width, y, z + length), (x + .14 - width, y, z + length)),
                       col, emit=True))
    for i in range(9):
        side = -1 if i % 2 else 1
        x = side * (2.72 + .35 * math.cos(i * 2.19))
        z = 2.17 - (i * 1.633) % 7.20
        q += wf._plant((x, .01, z), .29 + .064 * (i % 4), i * 1.61, t * .62,
                       flower=(152, 161, 108) if i % 3 == 0 else None)
    return _valid(q)


@lru_cache(maxsize=1)
def _cave_dressing():
    piles, accents, spill = [], [], []
    for i, (center, seed, scale) in enumerate(LOOT_PILES):
        piles.append(props.loot_pile(center, seed=seed, scale=scale, dense=(i == 0)))
    for i in range(15):
        side = -1 if i % 2 else 1
        x, z = side * (2.79 + .19 * (i % 5)), 2.3 - (i * 1.382) % 8.93
        accents += wf._fern((x, .012, z), .22 + .076 * (i % 4), i * 1.89)
        accents += wf._crystal((x + side * .26, .002, z + .09), .45 + .26 * (i % 3),
                              ((89, 163, 158), (147, 120, 169))[i % 2], i * .71)
        if i % 3 == 0:
            accents += wf._rock((x, .19, z), (.54, .40, .49), i + 6, cave=True)
    rng = np.random.default_rng(537)
    for i in range(49):
        phase = 2.26 * i
        x = float(rng.uniform(.52, 1.66)) * (-1 if i % 3 == 0 else 1)
        z = float(rng.uniform(-3.78, -.53))
        spill += landscape.coin((x, .031 + .010 * (i % 4), z),
                                hd.Ry(phase) @ hd.Rx(.05 + .36 * (i % 3)), s=.66 + .114 * (i % 4))
    for i in range(35):
        phase = i * 2.1
        z = -.98 + (i * .117) % 3.07
        x = .33 * math.sin(z * 1.9) + float(rng.uniform(-.34, .34)) + .63 * math.sin(phase)
        if abs(z - wf._stream_z(x)) < .29:
            continue
        size = .59 + .54 * ((i * .615) % 1)
        spill += landscape.coin((x, .011 + .004 * (i % 3), z), hd.Ry(phase) @ hd.Rx(.16),
                                s=size, col=(204, 151 + 10 * (i % 3), 71))
    return tuple(piles), accents, spill


def loot_cave_environment(t=0.0, *, taken=()):
    """Warm reused cave shell with five heaps. taken removes named main-pile props."""
    floor, walls, rockwork = _cave_rockwork()
    piles, accents, spill = _cave_dressing()
    if taken:
        main = props.loot_pile(MAIN_PILE_CENTER, seed=MAIN_PILE_SEED, scale=MAIN_PILE_SCALE, taken=taken)
        piles = (main, *piles[1:])
    glints = []
    for i in range(21):
        phase = i * 2.189
        brightness = .56 + .44 * math.sin(3.2 * t + phase)
        x = .07 + 2.55 * math.sin(phase) + .20 * math.sin(t * .83 + phase)
        y = .33 + 1.58 * ((i * .713) % 1) + .15 * math.cos(t * 1.21 + phase)
        z = -.85 - (i * .693) % 4.1
        size = .008 + .013 * brightness
        glints += hd.bx((x, y, z), hd.Rz(phase + t), (size, size * 1.4, size * .48),
                        hd.mix((126, 108, 55), (248, 202, 116), brightness), emit=True)
    return (floor, walls, rockwork + accents, spill, *piles,
            wf._waterfall_sheet(t, cave=True), wf._cave_stream(t), _damp_cave(t), glints)
