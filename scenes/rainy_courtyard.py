"""RAINY COURTYARD - Act 1 of punch_true_ending (Insert Disc 2, 16 Dec 2026).
Palette: cool dusk blues (wet slate tiles, blue-grey stone) + ONE warm orange lantern. A small wooden shelter (deck + 4 posts + sloped
shingle roof) against a stone back wall; in front an open courtyard of wet reflective tiles with puddles, low stone walls round it,
dark tree silhouettes and a deep-blue dusk sky. Rain itself is drawn by the act (3D streak particles with z-test, outside the roof).

World: y up, the shelter deck top at DECK_Y, Punch sits at SEAT facing +z (out into the rain); the lantern hangs at LANTERN.
    import scenes.rainy_courtyard as RC
    RC.static()  RC.dynamic(t, lamp=1.0)  RC.lights(t)  RC.FOG  RC.FOG_RANGE  RC.AMBIENT  RC.CAMS['16x9'][...]
    RC.PUDDLES (centres, radii)  RC.under_roof(p) -> True when a point is sheltered (no rain there)"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot

PI = math.pi
NAME = 'rainy_courtyard'
PALETTE = 'cool dusk blue wet slate + one warm orange lantern'
TILE = ((44, 52, 72), (52, 60, 82), (38, 46, 64), (48, 56, 78)); WOOD = (82, 60, 46); WOOD_D = (60, 42, 32); WOOD_L = (96, 70, 52)
STONE = (62, 68, 88); STONE_D = (50, 54, 72); STONE_L = (74, 80, 100); ROOF = (70, 52, 44); ROOF_D = (54, 40, 34)
SKY = [(0.0, (70, 86, 128)), (0.12, (52, 66, 112)), (0.35, (32, 42, 86)), (0.7, (18, 24, 58)), (1.0, (10, 14, 38))]
FOG = (34, 44, 74); FOG_RANGE = (5.0, 26.0); AMBIENT = 0.26
DECK_Y = 0.12; SEAT = np.array([0.05, DECK_Y, 0.15]); LANTERN = np.array([0.66, 1.06, 0.66])
ROOF_X = (-1.05, 1.05); ROOF_Z = (-0.95, 0.98)
PUDDLES = [((0.3, 1.55), 0.34), ((-1.25, 2.35), 0.45), ((1.55, 3.1), 0.4), ((-0.35, 4.3), 0.55), ((2.2, 1.6), 0.25)]

def under_roof(p): return ROOF_X[0] - 0.05 < p[0] < ROOF_X[1] + 0.05 and ROOF_Z[0] - 0.05 < p[2] < ROOF_Z[1] + 0.12
def static():
    Q = []
    Q += kit.tiles_floor(-7, 7, 0.8, 11, 0.0, 0.5, lambda i, j: TILE[(i * 3 + j * 5 + i * j) % 4], 'stone')
    Q += kit.tiles_floor(-7, -0.85, -1.2, 0.8, 0.0, 0.5, lambda i, j: TILE[(i + j) % 4], 'stone')
    Q += kit.tiles_floor(0.85, 7, -1.2, 0.8, 0.0, 0.5, lambda i, j: TILE[(i + 2 * j) % 4], 'stone')
    # wooden deck: frame + planks
    Q += box(-0.85, 0.85, 0.0, DECK_Y - 0.01, -0.8, 0.78, WOOD_D, mat='wood')
    Q += kit.tiles_floor(-0.85, 0.85, -0.8, 0.78, DECK_Y, 0.2, lambda i, j: (WOOD, WOOD_L, WOOD)[i % 3], 'wood')
    for x, z, h in ((-0.95, 0.88, 1.43), (0.95, 0.88, 1.43), (-0.95, -0.85, 1.6), (0.95, -0.85, 1.6)):
        Q += box(x - 0.04, x + 0.04, 0.0, h, z - 0.04, z + 0.04, WOOD_D, mat='wood')
    Q += box(-1.0, 1.0, 1.36, 1.43, 0.84, 0.92, WOOD_D, mat='wood')                        # front beam
    # sloped shingle roof (rows of slightly overlapping boards)
    rows = 7
    for k in range(rows):
        z0 = ROOF_Z[0] + (ROOF_Z[1] - ROOF_Z[0]) * k / rows; z1 = ROOF_Z[0] + (ROOF_Z[1] - ROOF_Z[0]) * (k + 1.15) / rows
        y = lambda z: 1.64 - 0.22 * (z - ROOF_Z[0]) / (ROOF_Z[1] - ROOF_Z[0])
        col = ROOF if k % 2 else ROOF_D
        Q.append(q([(ROOF_X[0], y(z0) + 0.02, z0), (ROOF_X[1], y(z0) + 0.02, z0), (ROOF_X[1], y(z1), z1), (ROOF_X[0], y(z1), z1)], col, mat='wood'))
    # back wall (stone, staggered) with a cap
    Q += kit.wall_z(-0.9, -3.2, 3.2, 0.0, 1.5, 0.5, 0.25, lambda i, j: (STONE, STONE_D, STONE_L)[(i + 2 * j) % 3], 'stone', stagger=0.5)
    Q += box(-3.25, 3.25, 1.5, 1.6, -1.0, -0.82, STONE_L, mat='stone')
    # low courtyard walls
    for x in (-3.3, 3.3):
        Q += box(x - 0.15, x + 0.15, 0.0, 0.62, -0.9, 7.6, STONE_D, top=STONE_L, mat='stone')
    Q += box(-3.45, 3.45, 0.0, 0.62, 7.45, 7.75, STONE_D, top=STONE_L, mat='stone')
    # puddle beds (dark glassy) - the ripples are dynamic
    for (x, z), r in PUDDLES:
        Q += [dict(f, mat=None) for f in kit.disc(np.array([x, 0.004, z]), r, 10, (26, 34, 56), 'y', emit=False)]
    # dark trees beyond the far wall + a roofline
    for k, (x, z, h) in enumerate(((-5.5, 10.0, 4.0), (-3.0, 12.0, 5.2), (0.5, 13.0, 4.6), (3.6, 11.0, 5.0), (6.0, 9.5, 3.8), (-7.5, 6.0, 4.4), (7.8, 5.0, 4.2))):
        Q += hd.lathe(np.array([x, 0.0, z]), np.eye(3), [(1.3, 0.0), (1.1, h * 0.45), (0.0, h)], 7, (24, 34, 46))
    Q += box(-12, -6.5, 0, 3.2, 14, 16, (30, 36, 56)); Q += box(6.5, 12, 0, 2.6, 13, 15, (30, 36, 56))
    return Q
_SKY = None
def dynamic(t, lamp=1.0):
    global _SKY
    if _SKY is None: _SKY = kit.sky_dome((0, 0, 0), 60.0, SKY, 16, drop=3.0)
    Q = list(_SKY)
    # the lantern: chain, a dark wooden frame, warm glowing panes that flicker
    fl = lamp * (0.86 + 0.08 * math.sin(t * 9.1) + 0.06 * math.sin(t * 23.7 + 1.0))
    L = LANTERN; sway = 0.012 * math.sin(t * 1.1)
    c = L + np.array([sway, 0, 0])
    Q += box(L[0] - 0.006, L[0] + 0.006, c[1] + 0.12, 1.42, L[2] - 0.006, L[2] + 0.006, (40, 36, 34))
    Q += box(c[0] - 0.075, c[0] + 0.075, c[1] + 0.09, c[1] + 0.12, c[2] - 0.075, c[2] + 0.075, WOOD_D, mat='wood')
    Q += box(c[0] - 0.075, c[0] + 0.075, c[1] - 0.12, c[1] - 0.1, c[2] - 0.075, c[2] + 0.075, WOOD_D, mat='wood')
    glow = tuple(int(min(255, v * fl)) for v in (255, 178, 96))
    Q += box(c[0] - 0.06, c[0] + 0.06, c[1] - 0.1, c[1] + 0.09, c[2] - 0.06, c[2] + 0.06, glow, emit=True)
    for sx in (-1, 1):
        for sz in (-1, 1): Q += box(c[0] + sx * 0.066 - 0.008, c[0] + sx * 0.066 + 0.008, c[1] - 0.1, c[1] + 0.09, c[2] + sz * 0.066 - 0.008, c[2] + sz * 0.066 + 0.008, WOOD_D)
    # the warm reflection of the lantern smeared on the wet tiles in front of the shelter
    for k in range(7):
        z = 1.0 + 0.17 * k; w = 0.018 + 0.006 * k; a = (1 - k / 7) * fl; dx = 0.02 * math.sin(t * 3.0 + k * 1.9)
        col = tuple(int(x * (0.3 + 0.5 * a)) for x in (190, 116, 64))
        Q.append(q([(L[0] - w + dx, 0.006, z), (L[0] + w + dx, 0.006, z), (L[0] + w + dx, 0.006, z + 0.07), (L[0] - w + dx, 0.006, z + 0.07)], col, emit=True))
    # ripples in the puddles + little splash crowns on the tiles
    for i, ((x, z), r) in enumerate(PUDDLES):
        for k in range(3):
            u = ((t * 0.9 + k * 0.37 + i * 0.21) % 1.0); R_ = r * 0.15 + r * 0.75 * u
            px = x + r * 0.4 * math.sin(i * 3.1 + k * 2.0 + math.floor(t * 0.9 + k * 0.37 + i * 0.21) * 1.7)
            pz = z + r * 0.4 * math.cos(i * 1.7 + k * 2.6 + math.floor(t * 0.9 + k * 0.37 + i * 0.21) * 2.3)
            if u < 0.85:
                col = hd.mix((150, 170, 210), (40, 50, 80), u)
                for j in range(8):
                    a0, a1 = 2 * PI * j / 8, 2 * PI * (j + 1) / 8
                    p0 = np.array([px + R_ * math.sin(a0), 0.008, pz + R_ * math.cos(a0)]); p1 = np.array([px + R_ * math.sin(a1), 0.008, pz + R_ * math.cos(a1)])
                    cc = np.array([px, 0.008, pz]); Q.append(q([p0, p1, p1 + (p1 - cc) * 0.12, p0 + (p0 - cc) * 0.12], col, emit=True))
    for k in range(26):
        ph = (t * 2.3 + k * 0.618) % 1.0; n = math.floor(t * 2.3 + k * 0.618)
        x = -3.0 + 6.0 * ((math.sin(k * 12.9 + n * 7.3) * 0.5 + 0.5)); z = 1.0 + 6.0 * ((math.sin(k * 4.1 + n * 3.7) * 0.5 + 0.5))
        if ph < 0.25:
            s = 0.04 * (1 - ph / 0.25); y = 0.01 + 0.06 * ph
            Q.append(q([(x - s, y, z), (x, y + s * 1.6, z), (x + s, y, z)], (170, 186, 220), emit=True))
    return Q
def lights(t, lamp=1.0):
    fl = lamp * (0.86 + 0.08 * math.sin(t * 9.1) + 0.06 * math.sin(t * 23.7 + 1.0))
    return [(tuple(LANTERN), (255, 156, 78), 0.95 * fl), (tuple(LANTERN + np.array([-0.3, -0.75, 0.2])), (255, 150, 80), 0.35 * fl),
            ((-6.0, 9.0, 12.0), (100, 124, 210), 14.0), ((4.0, 6.0, -6.0), (80, 100, 180), 5.0), ((0.0, 3.0, 6.0), (90, 110, 190), 1.2)]
DECALS = []
CAMS = {'16x9': dict(wide=shot((0.9, 1.0, 4.2), (0.0, 0.35, 0.0), 62), close=shot((0.32, 0.5, 0.62), (0.05, 0.36, 0.15), 40),
                     side=shot((1.4, 0.7, 1.4), (0.0, 0.35, 0.2), 50)),
        '9x16': dict(hook=shot((0.4, 0.6, 1.6), (0.0, 0.35, 0.0), 52))}
