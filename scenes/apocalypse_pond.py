"""APOCALYPSE POND - modular set (Insert Disc 2, 13 Dec 2026; first used by side_quest_addict).
Palette: a blood-red / orange APOCALYPSE SKY (dark crimson zenith -> burning orange horizon) over a calm TURQUOISE pond with reeds and
lily pads - the comic contrast is the set. Far behind the shore: a castle on fire (flames + black smoke), embers in the air.
A rocky hill with a flat top on the far side of the pond (BOSS_HILL) - room for a giant to stand on.

World: floor y = 0 (grass), pond water at y = WATER_Y, the hero's shore at z ~ 2.5 looking +z over the water; the castle is at -z
(behind the hero), the boss hill at +z (across the pond).
    import scenes.apocalypse_pond as AP
    AP.static()  AP.dynamic(t, fire=1.0)  AP.lights(t)  AP.DECALS  AP.CAMS[...]
    AP.POND_C  AP.POND_R  AP.WATER_Y  AP.SHORE  AP.CASTLE_C  AP.BOSS_TOP (where a giant stands)
Stills: python tools/scene_catalog.py apocalypse_pond"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'apocalypse_pond'
PALETTE = 'blood-red / orange apocalypse sky + calm turquoise pond + dark olive grass'
GRASS_A = (72, 84, 40); GRASS_B = (62, 74, 34); GRASS_C = (84, 94, 46)
WATER = (40, 196, 196); WATER_L = (120, 236, 226); WATER_D = (30, 150, 160); LILY = (60, 150, 70); REED = (90, 120, 50); REED_T = (110, 70, 40)
ROCK = (92, 70, 66); ROCK_D = (64, 48, 46); ROCK_L = (120, 94, 86)
CAST = (58, 44, 50); CAST_D = (40, 30, 36); CAST_L = (80, 62, 66)
SKY_TOP = (70, 6, 18); SKY_MID = (170, 30, 24); SKY_LOW = (250, 110, 40)
FOG = (220, 84, 40); FOG_RANGE = (22.0, 110.0); AMBIENT = 0.42
POND_C = np.array([0.0, 0.0, 9.0]); POND_R = 5.6; WATER_Y = -0.06
SHORE = np.array([0.0, 0.0, 2.6])
CASTLE_C = np.array([7.0, 0.0, -48.0])
BOSS_HILL = np.array([-3.5, 0.0, 19.5]); HILL_H = 3.2; BOSS_TOP = BOSS_HILL + np.array([0, HILL_H, 0])

def _pond_r(a): return POND_R * (1.0 + 0.12 * math.sin(3 * a) + 0.06 * math.sin(5 * a + 1.0))
def pond():
    Q = []; n = 28
    for k in range(n):
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        p0 = POND_C + np.array([_pond_r(a0) * math.sin(a0), WATER_Y, _pond_r(a0) * math.cos(a0)])
        p1 = POND_C + np.array([_pond_r(a1) * math.sin(a1), WATER_Y, _pond_r(a1) * math.cos(a1)])
        c = POND_C + np.array([0, WATER_Y, 0])
        Q.append(q([c, p1, p0, c], WATER, emit=False))
        Q.append(q([p0, p1, p1 + np.array([0, 0.07, 0]) + (p1 - c) * 0.04, p0 + np.array([0, 0.07, 0]) + (p0 - c) * 0.04], (110, 90, 60), mat='dirt'))   # muddy bank
    return Q
def reeds(c, n=7, seed=0):
    r = np.random.default_rng(seed); Q = []; c = np.asarray(c, float)
    for k in range(n):
        b = c + np.array([r.uniform(-0.35, 0.35), 0, r.uniform(-0.35, 0.35)]); h = r.uniform(0.7, 1.3); lean = r.uniform(-0.15, 0.15)
        top = b + np.array([lean, h, lean * 0.5])
        Q += hd.limb(tuple(b), tuple(top), 0.02, 0.012, REED, n=3, m=1)
        if k % 2 == 0: Q += hd.limb(tuple(top - np.array([0, 0.22, 0])), tuple(top - np.array([0, 0.02, 0])), 0.035, 0.035, REED_T, n=5, m=1)   # cattail
    for f in Q: f['mat'] = 'grass'
    return Q
def rock(c, s, seed=0, col=ROCK):
    r = np.random.default_rng(seed)
    Q = hd.ellip(np.asarray(c, float), hd.Ry(r.uniform(0, PI)), (s * r.uniform(0.8, 1.2), s * 0.6, s * r.uniform(0.8, 1.1)), 7, 4, col,
                 colfn=lambda i, j, cl: ROCK_L if i < 2 else (ROCK_D if i > 2 else col))
    for f in Q: f['mat'] = 'rock'
    return Q
def castle():
    c = CASTLE_C; Q = []
    Q += box(c[0] - 9, c[0] + 9, 0, 7, c[2] - 2, c[2] + 2, CAST, top=CAST_L, mat='stone')
    for x in np.arange(c[0] - 8.6, c[0] + 8.6, 1.4): Q += box(x, x + 0.7, 7, 8.0, c[2] + 1.2, c[2] + 2, CAST, mat='stone')
    for dx, h, r in ((-9, 13, 2.2), (9, 12, 2.2), (-2.5, 19, 2.6), (3.5, 16, 2.0)):
        Q += kit.cyl(c + np.array([dx, 0, 0]), r, 0, h, 8, CAST_D, top=CAST, mat='stone')
        Q += hd.lathe(c + np.array([dx, h, 0]), np.eye(3), [(r * 1.15, 0.0), (0.0, r * 1.8)], 8, (90, 30, 30))      # cone roof
        Q += box(c[0] + dx - 0.3, c[0] + dx + 0.3, h * 0.6, h * 0.6 + 1.2, c[2] + r - 0.1, c[2] + r + 0.05, (255, 160, 60), emit=True)   # burning window
    for k in range(5): Q += box(c[0] - 7 + k * 3.4, c[0] - 6.4 + k * 3.4, 3.5, 4.6, c[2] + 2.0, c[2] + 2.05, (255, 140, 50), emit=True)
    return Q
def sky():
    """gradient dome (emissive bands) + black smoke columns are dynamic"""
    Q = []; R = 95.0; rings = [(0.0, SKY_LOW), (0.08, (240, 90, 36)), (0.2, SKY_MID), (0.45, (120, 16, 22)), (0.8, SKY_TOP), (1.0, (50, 4, 14))]
    n = 18
    for (e0, c0), (e1, c1) in zip(rings, rings[1:]):
        for k in range(n):
            a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
            def P(a, e): el = e * PI / 2 * 0.98; return np.array([R * math.cos(el) * math.sin(a), R * math.sin(el) - 4, R * math.cos(el) * math.cos(a)]) + np.array([0, 0, 9.0])
            Q.append(q([P(a0, e0), P(a1, e0), P(a1, e1), P(a0, e1)], hd.mix(c0, c1, 0.5), emit=True))
    # a dull red sun disc low behind the castle
    Q += kit.disc(np.array([-20.0, 16.0, -88.0]), 7.0, 14, (255, 70, 40), 'z') + kit.disc(np.array([-20.0, 16.0, -88.5]), 10.0, 16, (230, 70, 40), 'z')
    return Q
def static():
    Q = []
    def ground(i, j): return (GRASS_A, GRASS_B, GRASS_C)[(i * 5 + j * 3) % 3]
    G = kit.tiles_floor(-30, 30, -60, 40, 0.0, 2.0, ground, 'grass')
    Q += [f for f in G if np.linalg.norm((np.asarray(f['c']) - POND_C)[[0, 2]]) > POND_R * 1.18 - 0.6]      # no grass over the water
    Q += pond()
    for k, (a, s) in enumerate([(0.3, 1), (1.4, 1), (2.2, 0), (3.6, 1), (4.4, 0), (5.3, 1)]):
        rr = _pond_r(a) * 1.02; Q += reeds(POND_C + np.array([rr * math.sin(a), 0, rr * math.cos(a)]), 6 + s * 3, seed=k)
    for k in range(7):                                                        # lily pads
        a = k * 0.9 + 0.4; rr = POND_R * (0.35 + 0.08 * k % 0.5); c = POND_C + np.array([rr * math.sin(a), WATER_Y + 0.02, rr * math.cos(a)])
        Q += kit.disc(c, 0.3, 7, LILY, 'y', emit=False)
    for k, (x, z, s) in enumerate([(3.6, 0.8, 0.5), (-3.2, 0.6, 0.4), (4.8, 6.0, 0.6), (-5.4, 10.5, 0.7), (5.6, 12.0, 0.8), (-1.8, 15.3, 0.6)]):
        Q += rock((x, 0.1, z), s, seed=k)
    # the boss hill across the pond: a flat-topped rock mesa
    h = BOSS_HILL
    Q += kit.cyl(h, 3.2, 0.0, HILL_H, 9, ROCK, top=ROCK_L, mat='rock')
    Q += kit.cyl(h + np.array([0, 0, 0]), 3.6, 0.0, 1.2, 9, ROCK_D, mat='rock')
    for k in range(5): Q += rock(h + np.array([3.4 * math.sin(k * 1.3), 0.4, 3.4 * math.cos(k * 1.3)]), 0.9, seed=20 + k, col=ROCK_D)
    Q += castle()
    for k, (x, z) in enumerate([(-14, -12), (-18, 2), (15, -6), (19, 10), (-12, 24), (12, 26)]):            # dead trees
        Q += hd.limb((x, 0, z), (x + 0.3, 3.4, z), 0.22, 0.12, (50, 36, 30), n=5, m=1)
        Q += hd.limb((x + 0.2, 2.2, z), (x + 1.4, 3.4, z + 0.3), 0.1, 0.05, (50, 36, 30), n=4, m=1)
        Q += hd.limb((x + 0.25, 2.6, z), (x - 1.0, 3.9, z - 0.2), 0.09, 0.04, (50, 36, 30), n=4, m=1)
    for f in Q:
        if f.get('mat') is None and not f['emit'] and tuple(f['col']) == (50, 36, 30): f['mat'] = 'bark'
    return Q
_SKY = None
def dynamic(t, fire=1.0):
    global _SKY
    if _SKY is None: _SKY = sky()
    Q = list(_SKY)
    c = CASTLE_C
    for k, (dx, y) in enumerate([(-9, 13.5), (-2.5, 20.5), (3.5, 17), (0.5, 8.5), (-6, 8.0), (6.5, 8.2), (9, 12.5)]):
        Q += fx.flames(t + k * 0.37, c + np.array([dx, y, 1.5]), w=2.2, k=1.6 * fire, n=5, h=3.2, seed=k)
    for k in range(16):                                                        # black smoke puffs rising from the towers, drifting right
        u = ((t * 0.07 + k / 16) % 1.0); src = (-9, -2.5, 3.5, 9)[k % 4]; p = c + np.array([src + 10 * u * u, 12 + 22 * u, 0.5]); s = 1.2 + 3.2 * u
        col = hd.mix((30, 14, 16), (80, 40, 40), u)
        pts = [p + np.array([s * math.cos(a), s * 0.8 * math.sin(a), 0]) for a in np.linspace(0, 2 * PI, 8)[:-1]]
        for i in range(7): Q.append(q([p, pts[i], pts[(i + 1) % 7], p], col, emit=True))
    for k in range(10):                                                        # embers drifting over the pond
        u = ((t * 0.12 + k * 0.137) % 1.0); p = np.array([-8 + 1.7 * k + 3 * math.sin(t * 0.6 + k), 1.0 + 7 * u, -6 + 22 * ((k * 0.31) % 1)]); s = 0.05
        Q.append(q([p + (-s, 0, 0), p + (0, s, 0), p + (s, 0, 0), p + (0, -s, 0)], (255, 190, 80), emit=True))
    for k in range(8):                                                         # ripples on the calm water
        a = k * 2.1 + 0.3; rr = POND_R * 0.75 * ((k * 0.43) % 1); cc = POND_C + np.array([rr * math.sin(a), WATER_Y + 0.01, rr * math.cos(a)])
        u = ((t * 0.5 + k * 0.29) % 1.0); R_ = 0.15 + 0.5 * u
        if u < 0.8:
            for j in range(6):
                a0, a1 = 2 * PI * j / 6, 2 * PI * (j + 1) / 6
                p0 = cc + np.array([R_ * math.sin(a0), 0, R_ * math.cos(a0)]); p1 = cc + np.array([R_ * math.sin(a1), 0, R_ * math.cos(a1)])
                Q.append(q([p0, p1, p1 + (p1 - cc) * 0.12, p0 + (p0 - cc) * 0.12], WATER_L, emit=True))
    return Q
def lights(t, fire=1.0):
    L = [((-20.0, 18.0, -60.0), (255, 120, 70), 30.0), ((10.0, 22.0, 20.0), (255, 150, 110), 14.0), ((0.0, 6.0, 4.0), (255, 210, 190), 4.0)]
    L.append((tuple(CASTLE_C + np.array([0, 10, 8])), (255, 120, 40), 6.0 * fire * (0.85 + 0.15 * math.sin(t * 7))))
    L.append((tuple(POND_C + np.array([0, 1.5, 0])), (120, 240, 230), 1.6))     # the calm turquoise glow off the water
    return L
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((0.3, 1.2, 4.9), (-0.2, 2.6, -2.0), 62),
                 shore=shot((3.4, 1.4, 3.6), (-0.6, 1.0, 4.4), 60),
                 hill=shot((1.0, 1.4, 4.0), tuple(BOSS_TOP + np.array([0, 2.5, 0])), 60)),
    '16x9': dict(wide=shot((4.0, 2.5, 16.0), (0.0, 3.0, -20.0), 76),
                 pond=shot((-6.0, 3.0, 2.0), tuple(POND_C), 70),
                 hill=shot((2.0, 2.0, 3.0), tuple(BOSS_TOP + np.array([0, 2.0, 0])), 66)),
}
