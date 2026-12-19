"""BRIGHT TURQUOISE WATERFALL & SUNLIT EMERALD FOREST CLIFFS - modular set (Insert Disc 2, 18 Dec 2026; first used by waterfall_check).
Palette: saturated EMERALD grass + forest canopies, warm grey-green mossy cliffs, sparkling TURQUOISE water (pond + falls), white spray,
noon sun, clear sky. Two falls on one river:
  WF1 (the low falls at the end of the pond): a narrow rock LEDGE runs along the cliff foot behind the curtain - behind it is SOLID ROCK;
  WF2 (the tall gleaming falls further up the river, x ~ X2): a dark CAVE MOUTH behind its curtain (-> scenes/waterfall_cave).

World: grass y = 0; the pond surface y = WY; WF1 cliff face along z = Z1 (falls x in [-FW1/2, FW1/2], from y = H1); the ledge top
y = LY at z in [Z1 - LD, Z1]; WF2 at x = X2, cliff face z = Z2, height H2, its cave mouth behind the curtain.
    import scenes.emerald_waterfall as EW
    EW.static() / EW.dynamic(t) / EW.lights(t) / EW.FOG / EW.FOG_RANGE / EW.AMBIENT / EW.DECALS / EW.CAMS['9x16'][...]
    EW.curtain(t, x0, x1, y_top, y_bot, z, n=..)   (a falling-water sheet, reusable)
Stills: python tools/scene_catalog.py emerald_waterfall"""
import math
import numpy as np
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'emerald_waterfall'
PALETTE = 'saturated emerald grass + canopies, mossy grey-green cliffs, sparkling turquoise water, white spray, noon sun'
GRASS_A = (70, 170, 80); GRASS_B = (58, 150, 70); GRASS_C = (92, 188, 92); ROCK = (116, 124, 108); ROCK_D = (100, 108, 94); MOSS = (70, 132, 66)
WATER = (40, 196, 208); WATER_D = (34, 184, 200); FOAM = (226, 250, 250); TRUNK = (110, 76, 50); LEAF = (50, 150, 70); LEAF_D = (36, 120, 56)
FOG = (190, 228, 236); FOG_RANGE = (24.0, 70.0); AMBIENT = 0.5
WY = -0.32                                                   # pond surface
Z1 = 6.0; FW1 = 2.4; H1 = 4.2; LY = 0.05; LD = 0.75          # WF1 + its ledge (x from -3.4 to 1.3 along the cliff foot)
CURTAIN1_Z = Z1 - 0.45                                       # the water sheet hangs 45 cm in front of the SOLID rock
CAUSE = (-0.42, 0.42, 1.0, Z1 - LD)                           # a rock causeway across the pond to the falls (x0, x1, z0, z1)
LX0, LX1 = -3.6, 1.35
X2 = 14.0; Z2 = 5.0; FW2 = 2.2; H2 = 7.5                     # WF2 (tall) with the cave behind
POND = (-2.6, 3.0, 1.2, Z1)                                  # x0, x1, z0, z1 of the pond under WF1

def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def ground():
    def y(x, z):
        if POND[0] - 0.3 < x < POND[1] + 0.3 and POND[2] - 0.3 < z < POND[3]: return WY - 0.25
        return 0.0
    def col(i, j, x, z, yy):
        if yy < -0.1: return (60, 90, 70)
        k = (i * 7 + j * 11) % 5; return GRASS_C if k == 0 else (GRASS_A if (i + j) % 2 else GRASS_B)
    return kit.terrain(y, -10.0, 22.0, -6.0, 14.0, 0.8, col, mat='grass')
def pond():
    x0, x1, z0, z1 = POND; Q = []
    for i, x in enumerate(np.arange(x0, x1, 0.8)):
        for j, z in enumerate(np.arange(z0, z1, 0.8)):
            Q.append(q([(x, WY, z), (x, WY, min(z1, z + 0.8)), (min(x1, x + 0.8), WY, min(z1, z + 0.8)), (min(x1, x + 0.8), WY, z)], WATER if (i + j) % 2 else WATER_D, emit=True))
    for x in (x0, x1):                                                       # mossy stone rim (low)
        Q += box(x - 0.15, x + 0.15, WY - 0.3, 0.06, z0, z1, ROCK_D, top=MOSS, mat='rock')
    Q += box(x0 - 0.15, x1 + 0.15, WY - 0.3, 0.06, z0 - 0.15, z0 + 0.15, ROCK_D, top=MOSS, mat='rock')
    return Q
def hd_shade(c, k): return tuple(int(min(255, v * k)) for v in c)
def cliff(x0, x1, z, h, seed=0, hole=None):
    """a stepped mossy cliff wall facing -z (blocks with jitter); hole = (x0, x1, y0, y1) left open (cave mouth)"""
    Q = []; step = 0.6
    xs = np.arange(x0, x1, step); ys = np.arange(-0.6, h, step)
    def D(i, j): return 0.22 * (_h(i * 13 + j * 7, seed) - 0.5) + 0.08 * math.sin(i * 0.7 + seed) + 0.1 * math.sin(j * 0.9 + i * 0.3)   # bulging rock face
    for i, xa in enumerate(xs):
        for j, ya in enumerate(ys):
            xb = min(x1, xa + step); yb = min(h, ya + step)
            if hole and hole[0] < (xa + xb) / 2 < hole[1] and hole[2] < (ya + yb) / 2 < hole[3]: continue
            m = _h(i * 7 + j * 3, seed + 1); col = MOSS if (m > 0.78 or (j > len(ys) - 3 and m > 0.4)) else hd_shade(ROCK, 0.9 + 0.2 * _h(i + j * 5, seed + 2))
            Q.append(q([(xa, ya, z + D(i, j)), (xb, ya, z + D(i + 1, j)), (xb, yb, z + D(i + 1, j + 1)), (xa, yb, z + D(i, j + 1))][::-1], col, mat='rock'))
    Q += box(x0, x1, h, h + 0.35, z - 0.3, z + 3.0, MOSS, top=GRASS_A, mat='grass')                  # grassy cliff top
    return Q
def ledge():
    """WF1's narrow rock ledge along the cliff foot (behind the curtain) + a few stepping stones up from the bank"""
    Q = box(LX0, LX1, WY - 0.3, LY, Z1 - LD, Z1, ROCK, top=(140, 146, 128), mat='rock')
    for k, (x, z) in enumerate(((LX0 - 0.6, Z1 - 0.6), (LX0 - 1.2, Z1 - 1.0))):
        Q += box(x - 0.35, x + 0.35, -0.2, LY - 0.06 * (k + 1), z - 0.35, z + 0.35, ROCK_D, top=(130, 136, 120), mat='rock')
    return Q
def causeway():
    x0, x1, z0, z1 = CAUSE; Q = []
    for k, z in enumerate(np.arange(z0, z1, 0.55)):
        Q += box(x0 + 0.03 * math.sin(k), x1 + 0.03 * math.cos(k), WY - 0.3, LY, z + 0.03, min(z1, z + 0.52), ROCK if k % 2 else ROCK_D, top=(140, 146, 128), mat='rock')
    return Q
def tree(x, z, s=1.0, seed=0):
    Q = kit.cyl((x, 0, z), 0.18 * s, 0, 2.2 * s, 6, TRUNK, mat='bark')
    for k, (dy, r) in enumerate(((2.2, 1.3), (3.0, 1.05), (3.7, 0.7))):
        Q += kit.cyl((x + 0.1 * math.sin(seed + k), 0, z), r * s, dy * s, (dy + 0.9) * s, 7, LEAF if k % 2 else LEAF_D, top=(80, 176, 90), mat='grass')
    return Q
def curtain(t, x0, x1, y_top, y_bot, z, n=9, seed=0, k=1.0):
    """a falling sheet: n vertical strips, scrolling light / dark bands (emissive turquoise + white), a lip at the top"""
    Q = []; w = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * w, x0 + (i + 1) * w; zz = z + 0.03 * math.sin(i * 1.7 + seed)
        for j in range(8):
            u0, u1 = j / 8, (j + 1) / 8; ya = y_top + (y_bot - y_top) * u0; yb = y_top + (y_bot - y_top) * u1
            ph = (t * 1.8 - u0 * 2.0 + _h(i, seed) * 3) % 1.0
            col = FOAM if ph < 0.14 else ((150, 236, 240) if ph < 0.4 else ((96, 220, 230) if ph < 0.75 else (74, 208, 222)))
            col = tuple(int(c * k) for c in col)
            Q.append(q([(xa, ya, zz - 0.02 * u0), (xb, ya, zz - 0.02 * u0), (xb, yb, zz - 0.02 * u1 - 0.1 * u1), (xa, yb, zz - 0.02 * u1 - 0.1 * u1)][::-1], col, emit=True))
    Q.append(q([(x0 - 0.05, y_top + 0.06, z - 0.12), (x1 + 0.05, y_top + 0.06, z - 0.12), (x1 + 0.05, y_top - 0.08, z - 0.05), (x0 - 0.05, y_top - 0.08, z - 0.05)][::-1], FOAM, emit=True))
    return Q
def spray(t, cx, z, w, y=WY, n=16, seed=0):
    Q = []
    for k in range(n):
        u = (t * 1.3 + _h(k, seed)) % 1.0; x = cx + (w * 0.6) * (_h(k, seed + 1) - 0.5) * 2; yy = y + 0.1 + 0.9 * u; zz = z - 0.35 - 0.6 * u * _h(k, seed + 2); s = 0.08 + 0.12 * u
        Q.append(q([(x - s, yy, zz), (x, yy + s, zz), (x + s, yy, zz), (x, yy - s, zz)], (236, 252, 252), emit=True))
    return Q
def sparkles(t, box_, n=14, seed=0):
    Q = []; x0, x1, z0, z1, y = box_
    for k in range(n):
        ph = (t * 1.1 + _h(k, seed)) % 1.0; s = 0.05 * math.sin(PI * ph)
        if s < 0.008: continue
        x = x0 + (x1 - x0) * _h(k, seed + 3); z = z0 + (z1 - z0) * _h(k, seed + 4); c = np.array([x, y + 0.01, z])
        Q.append(q([c + (0, 0, s * 2), c + (s * 0.4, 0, 0), c + (0, 0, -s * 2), c + (-s * 0.4, 0, 0)][::-1], (255, 255, 255), emit=True))
    return Q
def wf2_static():
    Q = cliff(X2 - 5.0, X2 + 5.0, Z2, H2, seed=5, hole=(X2 - 0.9, X2 + 0.9, -0.6, 2.4))
    Q += box(X2 - 0.95, X2 + 0.95, -0.3, 0.0, Z2 - 1.6, Z2 + 0.1, ROCK, top=(140, 146, 128), mat='rock')                     # the platform to the curtain
    Q.append(q([(X2 - 0.9, -0.6, Z2 + 1.2), (X2 + 0.9, -0.6, Z2 + 1.2), (X2 + 0.9, 2.4, Z2 + 1.2), (X2 - 0.9, 2.4, Z2 + 1.2)][::-1], (14, 22, 20)))   # the dark cave mouth
    for sx in (-1, 1): Q.append(q([(X2 + sx * 0.9, -0.6, Z2), (X2 + sx * 0.9, 2.4, Z2), (X2 + sx * 0.9, 2.4, Z2 + 1.2), (X2 + sx * 0.9, -0.6, Z2 + 1.2)][::(1 if sx < 0 else -1)], ROCK_D, mat='rock'))
    Q.append(q([(X2 - 0.9, 2.4, Z2), (X2 + 0.9, 2.4, Z2), (X2 + 0.9, 2.4, Z2 + 1.2), (X2 - 0.9, 2.4, Z2 + 1.2)], ROCK_D, mat='rock'))
    # its pool (in front)
    for i, x in enumerate(np.arange(X2 - 2.6, X2 + 2.6, 0.8)):
        for j, z in enumerate(np.arange(Z2 - 4.4, Z2 - 1.6, 0.8)):
            Q.append(q([(x, WY, z), (x, WY, z + 0.8), (x + 0.8, WY, z + 0.8), (x + 0.8, WY, z)], WATER if (i + j) % 2 else WATER_D, emit=True))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None:
        Q = ground() + pond() + cliff(-9.0, 9.0, Z1, H1, seed=1) + ledge() + causeway() + wf2_static()
        Q += kit.sky_dome((4, 0, 4), 95, [(0.0, (190, 230, 240)), (0.2, (120, 196, 240)), (0.6, (70, 150, 232)), (1.0, (50, 120, 220))], n=18, drop=6.0)
        for k, (x, z, s) in enumerate(((-6.5, 3.0, 1.2), (-8.0, 0.5, 1.0), (4.6, 3.4, 1.1), (6.2, 1.2, 0.9), (-5.0, -2.5, 1.3), (8.5, 4.0, 1.2),
                                      (10.5, 1.0, 1.0), (18.5, 2.0, 1.2), (17.0, -1.0, 1.0), (-2.0, 9.0, 1.4), (2.5, 9.5, 1.5))):
            Q += tree(x, z, s, k)
        for k in range(26):                                                         # ferns / bushes
            x = -8 + 26 * _h(k, 9); z = -4 + 9 * _h(k, 10)
            if POND[0] - 0.6 < x < POND[1] + 0.6 and z > POND[2] - 0.6: continue
            if X2 - 2.8 < x < X2 + 2.8 and z > Z2 - 4.6: continue
            Q += kit.cyl((x, 0, z), 0.35, 0, 0.45, 6, (60, 160, 70), top=(84, 186, 88), mat='grass')
        _ST = Q
    return list(_ST)
def dynamic(t, wf1=True, wf2=True):
    Q = []
    if wf1:
        Q += curtain(t, -FW1 / 2, FW1 / 2, H1, WY, CURTAIN1_Z, n=14, seed=1) + spray(t, 0.0, CURTAIN1_Z, FW1, seed=2)
        Q += sparkles(t, (POND[0], POND[1], POND[2], Z1 - 1.2, WY), n=16, seed=3)
        for k in range(5):                                                           # ripple rings on the pond
            ph = (t * 0.6 + k * 0.2) % 1.0; r = 0.15 + 0.6 * ph; c = np.array([0.4 * math.sin(k * 2), WY + 0.012, Z1 - 1.6 - 0.4 * k % 1.2])
            col = tuple(int(255 - 80 * ph) for _ in range(3))
            for i in range(8):
                a0, a1 = 2 * PI * i / 8, 2 * PI * (i + 1) / 8
                Q.append(q([c + (r * math.cos(a0), 0, r * math.sin(a0)), c + (r * math.cos(a1), 0, r * math.sin(a1)), c + (r * 0.9 * math.cos(a1), 0, r * 0.9 * math.sin(a1)),
                            c + (r * 0.93 * math.cos(a0), 0, r * 0.93 * math.sin(a0))][::-1], (96, 222, 232), emit=True))
    if wf2:
        Q += curtain(t, X2 - FW2 / 2, X2 + FW2 / 2, H2, WY, Z2 - 0.08, n=14, seed=4) + spray(t, X2, Z2 - 0.1, FW2, seed=5)
        Q += sparkles(t, (X2 - 2.6, X2 + 2.6, Z2 - 4.4, Z2 - 1.6, WY), n=14, seed=6)
    for k in range(10):                                                              # butterflies / pollen
        u = (t * 0.1 + k * 0.17) % 1.0; x = -6 + 24 * _h(k, 20) + math.sin(t + k); y = 0.6 + 1.6 * _h(k, 21) + 0.2 * math.sin(t * 3 + k); z = -2 + 6 * _h(k, 22); s = 0.03
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 250, 200), emit=True))
    return Q
def lights(t):
    return [((-6.0, 14.0, -5.0), (255, 246, 222), 12.0), ((0.0, 1.0, Z1 - 1.5), (120, 230, 240), 2.2), ((X2, 1.5, Z2 - 2.0), (120, 230, 240), 2.2)]
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((2.2, 1.3, 2.4), (-0.6, 0.9, 5.6), 60), wf2=shot((X2 + 1.4, 1.6, Z2 - 5.8), (X2, 3.0, Z2), 62), wide=shot((0.0, 2.2, -3.0), (0.0, 1.8, 6.0), 64)),
    '16x9': dict(wide=shot((0.0, 2.6, -5.0), (0.0, 2.0, 6.0), 80)),
}
