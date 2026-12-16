"""SUNLIT SANCTUARY - Act 2 of punch_true_ending (Insert Disc 2, 16 Dec 2026).
Palette: honey-gold golden hour + warm greens + soft sky blue. A grassy enclosure garden: a small wooden night hut (door facing +z),
a wooden perch (plank on two posts) with a red apple, a climbing tree with one low walkable branch, a low wooden fence (z = FENCE_Z)
with a sunny visitor path beyond it, flower patches, butterflies and dandelion seeds. Low sun far behind the fence (+z) to the right.

    import scenes.sunlit_sanctuary as SS
    SS.static()  SS.dynamic(t)  SS.lights(t)  SS.FOG  SS.FOG_RANGE  SS.AMBIENT  SS.CAMS['16x9'][...]
    SS.PERCH_TOP (y of the plank top), SS.PERCH_C, SS.APPLE (resting point), SS.TRUNK, SS.BRANCH_A -> SS.BRANCH_B (walkable branch line),
    SS.FENCE_Z, SS.HUT_DOOR, SS.butterfly(t, k) -> (position, wing angle), SS.apple(p, bitten)"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot

PI = math.pi
NAME = 'sunlit_sanctuary'
PALETTE = 'honey-gold golden hour + warm greens + soft sky blue'
GR = ((128, 146, 58), (138, 154, 62), (118, 138, 54), (146, 160, 68)); WOOD = (150, 104, 64); WOOD_D = (112, 76, 46); WOOD_L = (176, 128, 80)
BARK = (104, 76, 54); LEAF = ((104, 146, 52), (118, 156, 58), (92, 134, 48), (132, 164, 62)); PATH = (196, 168, 118)
SKY = [(0.0, (255, 214, 150)), (0.08, (250, 220, 170)), (0.25, (200, 216, 226)), (0.55, (140, 184, 226)), (1.0, (100, 150, 214))]
FOG = (240, 210, 160); FOG_RANGE = (5.0, 30.0); AMBIENT = 0.36
PERCH_C = np.array([1.05, 0.0, 0.55]); PERCH_TOP = 0.34; APPLE = np.array([1.28, PERCH_TOP + 0.045, 0.55])
TRUNK = np.array([-1.75, 0.0, 0.2]); BRANCH_A = np.array([-1.66, 0.62, 0.22]); BRANCH_B = np.array([-0.72, 0.86, 0.36])
FENCE_Z = 3.0; HUT_DOOR = np.array([-0.35, 0.0, -1.62]); SUN = np.array([14.0, 4.2, 34.0])

def apple(p, bitten=0.0, R=None):
    R = np.eye(3) if R is None else R; p = np.asarray(p, float); Q = []
    keep = (lambda cl: not (cl[2] > 0.012 and cl[1] > -0.01 and cl[0] > -0.02)) if bitten > 0.5 else None
    Q += hd.ellip(p, R, (0.042, 0.04, 0.042), 9, 6, (210, 36, 40), colfn=lambda i, j, cl: (236, 70, 60) if cl[1] > 0.02 and cl[0] < 0 else (210, 36, 40), keep=keep)
    if bitten > 0.5: Q += hd.ellip(p + R @ np.array([0.004, 0.004, 0.02]), R, (0.026, 0.026, 0.012), 7, 4, (246, 232, 190))
    Q += hd.limb(tuple(p + R @ np.array([0, 0.035, 0])), tuple(p + R @ np.array([0.006, 0.06, 0])), 0.004, 0.003, (90, 60, 30), n=4, m=1)
    Q += hd.poly_decal(p + R @ np.array([0.012, 0.052, 0]), R @ np.array([0, 0.3, 1.0]), R @ np.array([1.0, 0, 0]), [(0, 0), (0.025, 0.008), (0.03, -0.004), (0.01, -0.006)], (90, 160, 60))
    for f in Q: f['mat'] = None if f.get('emit') else 'skin'
    return Q
def flower(c, col, h=0.12, s=0.03):
    c = np.asarray(c, float); Q = hd.limb(tuple(c), tuple(c + np.array([0, h, 0])), 0.004, 0.003, (70, 120, 40), n=3, m=1)
    top = c + np.array([0, h, 0])
    for k in range(4):
        a = k * PI / 2 + 0.4; d = np.array([math.cos(a), 0.15, math.sin(a)]) * s
        Q.append(q([top, top + d + np.array([-d[2], 0, d[0]]) * 0.5, top + d * 1.6, top + d - np.array([-d[2], 0, d[0]]) * 0.5], col))
    Q += [dict(f) for f in kit.disc(top + np.array([0, 0.004, 0]), s * 0.35, 5, (250, 210, 60), 'y', emit=False)]
    return Q
def tree():
    Q = []; t0 = TRUNK
    Q += hd.limb(tuple(t0), tuple(t0 + np.array([0.02, 1.7, -0.05])), 0.17, 0.1, BARK, n=8, m=3)
    Q += hd.limb(tuple(BRANCH_A - np.array([0.05, 0.02, 0])), tuple(BRANCH_B), 0.07, 0.04, BARK, n=6, m=3)
    Q += hd.limb(tuple(t0 + np.array([0.0, 1.2, 0.0])), tuple(t0 + np.array([-0.7, 1.9, 0.3])), 0.07, 0.04, BARK, n=6, m=2)
    Q += hd.limb(tuple(t0 + np.array([0.0, 1.4, 0.0])), tuple(t0 + np.array([0.6, 2.1, -0.4])), 0.07, 0.04, BARK, n=6, m=2)
    for k in range(4):                                                               # roots
        a = k * PI / 2 + 0.4; Q += hd.limb(tuple(t0 + np.array([0, 0.18, 0])), tuple(t0 + np.array([0.45 * math.cos(a), 0.0, 0.45 * math.sin(a)])), 0.08, 0.03, BARK, n=5, m=1)
    for f in Q: f['mat'] = 'bark'
    for k, (dx, dy, dz, r) in enumerate(((0, 2.2, 0, 0.85), (-0.7, 2.0, 0.35, 0.6), (0.65, 2.25, -0.35, 0.65), (0.2, 2.6, 0.1, 0.55), (-0.3, 1.75, -0.4, 0.5), (0.5, 1.8, 0.45, 0.45))):
        L = hd.ellip(t0 + np.array([dx, dy, dz]), hd.Ry(k), (r, r * 0.8, r), 9, 6, LEAF[k % 4],
                     colfn=lambda i, j, cl, k=k, r=r: hd.mix(hd.shade(LEAF[k % 4], 0.8), (196, 196, 96), max(0.0, min(1.0, 0.5 + cl[1] / r))))
        for f in L: f['mat'] = 'grass'
        Q += L
    return Q
def hut():
    Q = []; x0, x1, z0, z1 = -1.1, 0.4, -2.9, -1.62; door = (-0.62, -0.1, 0.0, 0.62)
    Q += kit.wall_z(z1, x0, x1, 0.0, 1.0, 0.25, 0.2, lambda i, j: (WOOD, WOOD_L)[j % 2], 'wood', skip=lambda x, y: door[0] < x < door[1] and y < door[3])
    Q += kit.wall_z(z0, x0, x1, 0.0, 1.0, 0.25, 0.2, lambda i, j: (WOOD, WOOD_L)[j % 2], 'wood')
    Q += kit.wall_x(x0, z0, z1, 0.0, 1.0, 0.25, 0.2, lambda i, j: (WOOD_D, WOOD)[j % 2], 'wood'); Q += kit.wall_x(x1, z0, z1, 0.0, 1.0, 0.25, 0.2, lambda i, j: (WOOD_D, WOOD)[j % 2], 'wood')
    Q += box(door[0] - 0.05, door[1] + 0.05, door[3], door[3] + 0.06, z1 - 0.02, z1 + 0.04, WOOD_D, mat='wood')
    Q.append(q([(door[0], 0.002, z1 - 0.5), (door[1], 0.002, z1 - 0.5), (door[1], door[3], z1 - 0.5), (door[0], door[3], z1 - 0.5)], (40, 30, 24)))   # dark inside
    for sx, xa, xb in ((-1, x0 - 0.15, (x0 + x1) / 2), (1, (x0 + x1) / 2, x1 + 0.15)):
        Q.append(q([(xa if sx < 0 else xb, 0.95, z0 - 0.15), ((x0 + x1) / 2, 1.45, z0 - 0.15), ((x0 + x1) / 2, 1.45, z1 + 0.18), (xa if sx < 0 else xb, 0.95, z1 + 0.18)], (150, 70, 50), mat='wood'))
    Q.append(q([(x0 - 0.15, 0.95, z1 + 0.18), ((x0 + x1) / 2, 1.45, z1 + 0.18), (x1 + 0.15, 0.95, z1 + 0.18)], WOOD_D, mat='wood'))
    Q.append(q([(x0, 1.0, z1), ((x0 + x1) / 2, 1.45, z1), (x1, 1.0, z1)], WOOD, mat='wood'))
    return Q
def static():
    Q = []
    def gcol(i, j):
        x, z = -9 + 0.6 * i, -6 + 0.6 * j; nn = 0.5 + 0.25 * math.sin(x * 0.9 + z * 0.4) + 0.25 * math.sin(z * 1.3 - x * 0.5 + 1.7)
        return hd.shade(hd.mix(GR[2], GR[3], nn), 0.97 + 0.06 * (((i * 7 + j * 13) % 5) / 4.0))
    Q += kit.tiles_floor(-9, 9, -6, FENCE_Z + 0.1, 0.0, 0.6, gcol, 'grass')
    Q += kit.tiles_floor(-12, 12, FENCE_Z + 0.1, FENCE_Z + 1.3, 0.0, 0.6, lambda i, j: (PATH, hd.shade(PATH, 0.94))[(i + j) % 2], 'dirt')   # visitor path
    Q += kit.tiles_floor(-14, 14, FENCE_Z + 1.3, 30, 0.0, 1.2, lambda i, j: GR[(i + 2 * j) % 4], 'grass')
    # perch: plank on two posts
    c = PERCH_C
    Q += box(c[0] - 0.5, c[0] + 0.5, PERCH_TOP - 0.05, PERCH_TOP, c[2] - 0.2, c[2] + 0.2, WOOD_L, mat='wood')
    for dx in (-0.38, 0.38): Q += box(c[0] + dx - 0.05, c[0] + dx + 0.05, 0.0, PERCH_TOP - 0.05, c[2] - 0.05, c[2] + 0.05, WOOD_D, mat='wood')
    Q += tree() + hut()
    # low fence: posts + two rails
    for x in np.arange(-8.0, 8.01, 0.8):
        Q += box(x - 0.05, x + 0.05, 0.0, 0.66, FENCE_Z - 0.05, FENCE_Z + 0.05, WOOD_D, top=WOOD_L, mat='wood')
    for y in (0.26, 0.52): Q += box(-8.0, 8.0, y, y + 0.07, FENCE_Z - 0.02, FENCE_Z + 0.03, WOOD, mat='wood')
    # flower patches
    rng = np.random.default_rng(4); cols = ((250, 250, 240), (250, 200, 60), (240, 140, 170), (190, 150, 240))
    for k in range(130):
        x = rng.uniform(-6, 6); z = rng.uniform(-1.2, 2.7)
        if abs(x - c[0]) < 0.7 and abs(z - c[2]) < 0.4: continue
        if abs(x - TRUNK[0]) < 0.5 and abs(z - TRUNK[2]) < 0.5: continue
        if -1.2 < x < 0.5 and z < -1.4: continue
        Q += flower((x, 0, z), cols[k % 4], h=rng.uniform(0.06, 0.14), s=rng.uniform(0.02, 0.035))
    # distant trees + hedge behind the visitor path
    for k in range(12):
        x = -14 + k * 2.6 + rng.uniform(-0.6, 0.6); z = rng.uniform(9, 16); r = rng.uniform(1.2, 2.0)
        Q += hd.limb((x, 0, z), (x, r * 1.2, z), 0.15, 0.1, BARK, n=5, m=1)
        Q += hd.ellip(np.array([x, r * 1.5, z]), np.eye(3), (r, r * 0.85, r), 8, 5, LEAF[k % 4])
    Q += box(-14, 14, 0.0, 0.9, 6.2, 7.0, (90, 140, 56), top=(130, 170, 70), mat='grass')
    return Q
def butterfly(t, k):
    """two butterflies looping round the tree branch (k = 0, 1): position + wing flap angle"""
    a = t * (0.7 + 0.15 * k) + k * 2.4
    p = np.array([-1.05 + 0.55 * math.sin(a) + 0.2 * math.sin(a * 2.3), 1.15 + 0.22 * math.sin(a * 1.7 + k) + 0.1 * k, 0.4 + 0.45 * math.cos(a)])
    return p, 0.9 * math.sin(t * 18 + k)
_SKY = None; _SUN = None
def dynamic(t, bflies=True, seeds=True):
    global _SKY, _SUN
    if _SKY is None:
        _SKY = kit.sky_dome((0, 0, 4), 70.0, SKY, 18, drop=3.0)
        _SUN = kit.disc(SUN * 1.6, 3.2, 14, (255, 246, 210), 'z') + kit.disc(SUN * 1.6 + np.array([0, 0, 0.5]), 5.0, 16, (255, 226, 160), 'z')
    Q = list(_SKY) + list(_SUN)
    if bflies:
        for k in range(2):
            p, ang = butterfly(t, k); col = ((250, 210, 70), (130, 180, 255))[k]; s = 0.045
            for sx in (-1, 1):
                d = np.array([sx * math.cos(ang), math.sin(abs(ang)) * 0.8, 0.0]) * s
                Q.append(q([p, p + d + np.array([0, 0, 0.03]), p + d * 1.1 + np.array([0, 0, -0.02]), p + np.array([0, 0, -0.02])], col, emit=True))
    if seeds:
        for k in range(22):                                                      # dandelion seeds drifting on the warm air
            u = (t * 0.045 + k * 0.137) % 1.0; x = -5 + 10 * ((k * 0.381) % 1) + 3.0 * u; y = 0.2 + 1.8 * u + 0.15 * math.sin(t * 0.8 + k)
            z = -1.0 + 4.0 * ((k * 0.613) % 1) + 0.3 * math.sin(t * 0.5 + k * 2); s = 0.012
            Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 252, 240), emit=True))
    return Q
def lights(t):
    return [(tuple(SUN), (255, 200, 128), 110.0), ((-6.0, 8.0, -4.0), (160, 190, 240), 8.0), ((0.0, 3.0, 2.0), (255, 220, 170), 0.5)]
DECALS = []
CAMS = {'16x9': dict(wide=shot((3.4, 1.4, 4.0), (-0.3, 0.5, 0.0), 70), perch=shot((2.2, 0.7, 1.6), (1.15, 0.45, 0.5), 50),
                     tree=shot((0.4, 1.0, 2.2), (-1.2, 0.9, 0.3), 56), fence=shot((1.4, 0.8, 1.2), (0.0, 0.5, 3.2), 66)),
        '9x16': dict(hook=shot((1.9, 0.6, 1.4), (1.1, 0.45, 0.5), 52))}
