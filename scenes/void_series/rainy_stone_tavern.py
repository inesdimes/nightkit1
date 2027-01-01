"""RAINY STONE TAVERN - the second set of THE UNRENDERED VOID (Insert Disc 2, 1 Jan 2027; void_ep02_alliance).
Palette: dark wet slate blue stone, near-black timber, two orange wall torches, a stormy navy leaded window with rain streaking outside.
(Nothing of part 1's sunlit golden-green square in it.)
World: floor y = 0, x in [-XW, XW], back wall z = ZB, ceiling HT, the camera side is z < 0 (looking +z: right = +x). Round table at the origin (T_R, T_TOP).
The door (back wall, left) opens into the rainy night.
    import scenes.void_series.rainy_stone_tavern as RT
    RT.static() / RT.dynamic(t, door=0..1, bolt=0..1) / RT.lights(t, door, bolt) / RT.glow(fr, t) (2D halos round the flames, depth-tested)
    RT.T_R, RT.T_TOP, RT.DOOR, RT.WIN, RT.TORCH, RT.AMBIENT, RT.FOG, RT.FOG_RANGE"""
import math
import numpy as np
from PIL import Image
from nightkit import hd, fx
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot
PI = math.pi; V = np.array
NAME = 'rainy_stone_tavern'
PALETTE = 'dark wet slate + black timber, two orange torches, stormy navy leaded window with rain'
ST = ((74, 84, 104), (66, 75, 95), (82, 92, 112), (60, 69, 88)); FL = ((64, 72, 90), (56, 64, 82), (72, 80, 98)); BEAM = (62, 46, 44); BEAM_L = (84, 62, 54); CEIL = ((48, 40, 46), (42, 35, 42)); WOOD = (150, 98, 58); WOOD_B = (134, 86, 50); WOOD_D = (98, 62, 40); IRON = (58, 60, 70); LEAD = (30, 33, 44)
FOG = (16, 20, 34); FOG_RANGE = (8.0, 24.0); AMBIENT = 0.30
XW, ZF, ZB, HT = 3.5, -4.2, 3.0, 3.9
T_R, T_TOP = 0.56, 0.80
DOOR = (-2.75, -1.65, 2.30); WIN = (-0.62, 0.62, 1.30, 2.78); TORCH = (V((-1.12, 2.02, ZB - 0.20)), V((1.16, 2.02, ZB - 0.20)))
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _room():
    c_ = lambda i, j: ST[int(4 * hsh(i * 3 + j * 17, 2))]; f_ = lambda i, j: FL[int(3 * hsh(i * 5 + j * 11, 3))]
    Q = kit.tiles_floor(-XW, XW, ZF, ZB, 0.0, 0.5, f_, 'stone') + kit.tiles_ceiling(-XW, XW, ZF, ZB, HT, 0.7, lambda i, j: CEIL[i % 2], 'wood')
    xs = sorted({-XW, DOOR[0], DOOR[1], WIN[0], WIN[1], XW}); hole = lambda x, y: (DOOR[0] < x < DOOR[1] and y < DOOR[2]) or (WIN[0] < x < WIN[1] and WIN[2] < y < WIN[3]); ys = sorted({round(0.325 * k, 3) for k in range(12)} | {DOOR[2], WIN[2], WIN[3], HT})
    for j, (c, d) in enumerate(zip(ys[:-1], ys[1:])):
        row = int((c + d) / 2 / 0.325); off = 0.325 * (row % 2); cut = sorted(set(xs) | {round(-XW + off + 0.65 * k, 3) for k in range(1, 12) if -XW + off + 0.65 * k < XW})
        for a, b in zip(cut[:-1], cut[1:]):
            if b - a > 1e-3 and not hole((a + b) / 2, (c + d) / 2): Q.append(q([(a, c, ZB), (b, c, ZB), (b, d, ZB), (a, d, ZB)], c_(int((a + 9) / 0.65), row), mat='stone'))
    for x in (-XW, XW): Q += kit.wall_x(x, ZF, ZB, 0, HT, 0.65, 0.325, c_, 'stone')
    Q += kit.wall_z(ZF, -XW, XW, 0, HT, 0.65, 0.325, c_, 'stone', stagger=0.5)
    for z in (-1.9, 0.3, 2.1): Q += box(-XW, XW, HT - 0.26, HT, z - 0.13, z + 0.13, BEAM, mat='wood')
    for x in (-3.15, 2.02): Q += box(x - 0.11, x + 0.11, 0, HT, ZB - 0.16, ZB, BEAM, mat='wood')
    Q += box(DOOR[1] + 0.10, XW, 0, 0.16, ZB - 0.05, ZB, ST[3], mat='stone'); return Q
def _frames():
    x0, x1, h = DOOR; Q = []
    for a, b, c, d in ((x0 - 0.13, x0, 0, h + 0.14), (x1, x1 + 0.13, 0, h + 0.14), (x0, x1, h, h + 0.14)): Q += box(a, b, c, d, ZB - 0.12, ZB + 0.06, BEAM_L, mat='wood')
    Q += kit.tiles_floor(x0 - 0.9, x1 + 0.9, ZB, ZB + 2.2, -0.02, 0.45, lambda i, j: ((44, 54, 76), (52, 62, 86))[(i + j) % 2], 'stone')                    # the wet step outside + a far roof line
    Q += box(x0 - 1.2, x1 + 1.4, -0.5, 1.15, ZB + 2.5, ZB + 2.6, (22, 28, 46)) + box(x0 + 0.1, x0 + 0.55, 0.9, 1.75, ZB + 2.42, ZB + 2.5, (16, 21, 36)) + box(x0 + 0.24, x0 + 0.40, 1.12, 1.34, ZB + 2.40, ZB + 2.42, (255, 190, 90), emit=True)
    x0, x1, y0, y1 = WIN
    for a, b, c, d in ((x0 - 0.11, x0, y0 - 0.11, y1 + 0.11), (x1, x1 + 0.11, y0 - 0.11, y1 + 0.11), (x0, x1, y1, y1 + 0.11)): Q += box(a, b, c, d, ZB - 0.10, ZB + 0.10, BEAM_L, mat='wood')
    Q += box(x0 - 0.18, x1 + 0.18, y0 - 0.12, y0, ZB - 0.22, ZB + 0.10, BEAM_L, mat='wood') + box(-0.025, 0.025, y0, y1, ZB - 0.03, ZB + 0.03, BEAM, mat='wood')
    def bar(a, b): return [dict(f, mat=None) for f in hd.limb(a, b, 0.010, 0.010, LEAD, n=4, m=1)]
    s = 0.31                                                                                                                                                   # the leaded diamonds: both diagonals, clipped at the frame
    for sg in (1, -1):
        for k in range(-8, 14):
            c0 = y0 + k * s * 1.25; P = []
            for x in (x0, x1): y = c0 + sg * 1.25 * (x - x0) + (0 if sg > 0 else 0); P.append((x, y))
            (xa, ya), (xb, yb) = P; t0, t1 = 0.0, 1.0; dy = yb - ya
            for lim, sgn in ((y0, 1), (y1, -1)):
                g0, g1 = sgn * (ya - lim), sgn * (yb - lim)
                if g0 < 0 and g1 < 0: t0, t1 = 1.0, 0.0
                elif g0 < 0: t0 = max(t0, g0 / (g0 - g1))
                elif g1 < 0: t1 = min(t1, g0 / (g0 - g1))
            if t1 - t0 > 0.04: Q += bar((xa + (xb - xa) * t0, ya + dy * t0, ZB + 0.01), (xa + (xb - xa) * t1, ya + dy * t1, ZB + 0.01))
    return Q
def _table():
    Q = tag(hd.limb((0, T_TOP - 0.075, 0), (0, T_TOP, 0), T_R, T_R, WOOD_D, n=20, m=1), 'wood'); n = 9; w = 2 * T_R / n                                      # a thick round top: planks clipped to the circle
    for i in range(n):
        a, b = -T_R + i * w + 0.004, -T_R + (i + 1) * w - 0.004; zs = lambda x: math.sqrt(max(0.0, (T_R - 0.012) ** 2 - x * x)); m = 4; X = [a + (b - a) * k / m for k in range(m + 1)]
        P = [(x, T_TOP + 0.004, -zs(x)) for x in X] + [(x, T_TOP + 0.004, zs(x)) for x in reversed(X)]; Q.append(q(P, (WOOD, WOOD_B, (160, 106, 64))[(i * 2) % 3], mat='wood'))
    Q += tag(hd.limb((0, T_TOP - 0.062, 0), (0, T_TOP - 0.028, 0), T_R + 0.008, T_R + 0.008, IRON, n=20, m=1, cap0=False, cap1=False), 'metal')
    Q += kit.cyl((0, 0, 0), 0.13, 0.10, T_TOP - 0.07, 8, WOOD_D, mat='wood') + box(-0.34, 0.34, 0, 0.10, -0.08, 0.08, WOOD_D, mat='wood') + box(-0.08, 0.08, 0, 0.101, -0.34, 0.34, WOOD_D, mat='wood'); return Q
def _bits():
    Q = []
    for c in TORCH: Q += tag(hd.bx((c[0], c[1] - 0.20, ZB - 0.03), np.eye(3), (0.055, 0.15, 0.03), IRON), 'metal') + tag(hd.limb((c[0], c[1] - 0.24, ZB - 0.05), (c[0], c[1] - 0.16, c[2]), 0.018, 0.018, IRON, n=5, m=1), 'metal') + tag(hd.limb((c[0], c[1] - 0.34, c[2] + 0.03), (c[0], c[1] - 0.02, c[2]), 0.030, 0.045, WOOD_D, n=7, m=1), 'wood') + tag(hd.limb((c[0], c[1] - 0.09, c[2]), (c[0], c[1] - 0.03, c[2]), 0.062, 0.072, IRON, n=8, m=1, cap1=False), 'metal')
    for k, x in enumerate((2.45, 3.02)): Q += tag(hd.lathe((x, 0, 2.45), np.eye(3), [(0.24, 0.0), (0.30, 0.22), (0.31, 0.42), (0.30, 0.62), (0.24, 0.84)], 12, WOOD_B if k else WOOD_D), 'wood') + tag(hd.limb((x, 0.17, 2.45), (x, 0.23, 2.45), 0.300, 0.304, IRON, n=12, m=1, cap0=False, cap1=False), 'metal') + tag(hd.limb((x, 0.60, 2.45), (x, 0.66, 2.45), 0.302, 0.296, IRON, n=12, m=1, cap0=False, cap1=False), 'metal')
    for y in (1.35, 1.85): Q += box(2.20, XW, y, y + 0.05, ZB - 0.30, ZB, BEAM_L, mat='wood')                                                                # shelves: tankards + bottles
    for k in range(5): Q += kit.cyl((2.34 + 0.24 * k, 0, ZB - 0.15), 0.065, 1.40, 1.56, 8, ((164, 116, 70), (120, 124, 138))[k % 2], top=(40, 30, 30), mat='wood' if k % 2 == 0 else 'metal')
    for k in range(6): x = 2.30 + 0.20 * k; c = ((70, 130, 90), (140, 60, 60), (84, 92, 150))[k % 3]; Q += kit.cyl((x, 0, ZB - 0.15), 0.048, 1.90, 2.12, 7, c) + kit.cyl((x, 0, ZB - 0.15), 0.018, 2.12, 2.21, 6, c)
    for x, z, a in ((-2.55, 0.9, 0.3), (2.35, 1.05, 1.1)): Q += kit.cyl((x, 0, z), 0.20, 0.42, 0.47, 10, WOOD_B, top=WOOD, mat='wood') + [f for s in range(3) for f in tag(hd.limb((x + 0.15 * math.cos(a + 2.1 * s), 0.43, z + 0.15 * math.sin(a + 2.1 * s)), (x + 0.19 * math.cos(a + 2.1 * s), 0, z + 0.19 * math.sin(a + 2.1 * s)), 0.02, 0.02, WOOD_D, n=5, m=1), 'wood')]
    for x, z, r in ((-2.15, 2.35, 0.42), (-1.75, 1.70, 0.24)):                                                                                              # rain water blown in through the door
        P = [(x + r * (1 + 0.2 * math.sin(3 * a)) * math.cos(a), 0.006, z + 0.6 * r * (1 + 0.2 * math.cos(2 * a)) * math.sin(a)) for a in (2 * PI * k / 12 for k in range(12))]; Q.append(q(P, (92, 112, 150)))
    return Q
_S = None
def static():
    global _S
    if _S is None: _S = _room() + _frames() + _table() + _bits()
    return _S
def door_leaf(k):
    """planks + iron straps, hinged on the left; 0 shut .. 1 slammed open into the room"""
    x0, x1, h = DOOR; w = x1 - x0 - 0.02; a = 1.62 * k; R = hd.Ry(a); o = V((x0 + 0.01, 0, ZB - 0.03)); Q = []
    def b(xa, xb, ya, yb, za, zb, c, m='wood'): return tag(hd.bx(o + R @ V(((xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2)), R, ((xb - xa) / 2, (yb - ya) / 2, (zb - za) / 2), c), m)
    for i in range(5): Q += b(w * i / 5 + 0.005, w * (i + 1) / 5 - 0.005, 0.02, h - 0.01, -0.035, 0.035, (116, 74, 46) if i % 2 else (102, 64, 40))
    for y in (0.40, 1.85): Q += b(0.0, w * 0.88, y - 0.05, y + 0.05, -0.05, 0.05, IRON, 'metal')
    return Q + b(w - 0.15, w - 0.08, 1.02, 1.14, -0.09, 0.09, (150, 150, 160), 'metal')
def _streaks(t, x0, x1, y0, y1, z0, z1, n, seed, v=7.5, ln=0.30, col=(150, 176, 222), w=0.007, wind=-0.16):
    Q = []; H_ = y1 - y0 + ln
    for i in range(n):
        ph = (t * v / H_ * (0.85 + 0.3 * hsh(i, seed + 5)) + hsh(i, seed)) % 1.0; y = y1 + ln - ph * (H_ + ln); x = x0 + (x1 - x0) * hsh(i + 7 * math.floor(t * v / H_ + hsh(i, seed)), seed + 1) - wind * (y - y0) * 0.5; z = z0 + (z1 - z0) * hsh(i, seed + 2); k = 0.55 + 0.45 * hsh(i, seed + 3); a, b = max(y0, y), min(y1, y + ln)
        if b - a > 0.03 and x0 < x < x1: dx = wind * (b - a); Q.append(q([(x - w, a, z), (x + w, a, z), (x + w - dx, b, z), (x - w - dx, b, z)], tuple(int(c * k) for c in col), emit=True))
    return Q
def dynamic(t, door=0.0, bolt=0.0, near=True):
    x0, x1, y0, y1 = WIN; Q = []; n = 6
    for j in range(n): u = (j + 0.5) / n; c = hd.mix(hd.mix((66, 84, 124), (28, 38, 68), u), (206, 220, 255), 0.75 * bolt); Q.append(q([(x0, y0 + (y1 - y0) * j / n, ZB + 0.60), (x1, y0 + (y1 - y0) * j / n, ZB + 0.60), (x1, y0 + (y1 - y0) * (j + 1) / n, ZB + 0.60), (x0, y0 + (y1 - y0) * (j + 1) / n, ZB + 0.60)], c, emit=True))
    for a, b, h in ((-0.62, -0.22, 0.34), (-0.22, 0.12, 0.20), (0.12, 0.62, 0.44)): Q.append(q([(a, y0, ZB + 0.55), (b, y0, ZB + 0.55), (b, y0 + h * 0.8, ZB + 0.55), ((a + b) / 2, y0 + h, ZB + 0.55), (a, y0 + h * 0.8, ZB + 0.55)], (18, 24, 42), emit=True))       # roofs in the storm
    Q += box(0.34, 0.42, y0 + 0.14, y0 + 0.24, ZB + 0.53, ZB + 0.545, (255, 184, 84), emit=True) + _streaks(t, x0, x1, y0, y1, ZB + 0.08, ZB + 0.45, 46, 3)
    for i in range(9):                                                                                                                                         # drops that run down the glass in little stops
        per = 1.8 + 1.5 * hsh(i, 31); c = math.floor(t / per + hsh(i, 32)); u = (t / per + hsh(i, 32)) % 1; u = (math.floor(u * 7) + min(1, (u * 7 % 1) * 2)) / 7; x = x0 + 0.06 + (x1 - x0 - 0.12) * hsh(i + 13 * c, 33); y = y1 - 0.05 - (y1 - y0 - 0.1) * u; Q += box(x - 0.008, x + 0.008, y, min(y1 - 0.02, y + 0.10), ZB + 0.030, ZB + 0.036, (178, 202, 240), emit=True)
    Q += door_leaf(door)
    if door > 0.02:
        x0, x1, h = DOOR; zc = ZB + 2.7
        for j in range(4): u = (j + 0.5) / 4; c = hd.mix(hd.mix((58, 76, 116), (24, 34, 62), u), (210, 224, 255), 0.75 * bolt); Q.append(q([(x0 - 1.4, 3.4 * j / 4, zc), (x1 + 1.8, 3.4 * j / 4, zc), (x1 + 1.8, 3.4 * (j + 1) / 4, zc), (x0 - 1.4, 3.4 * (j + 1) / 4, zc)], c, emit=True))
        Q += _streaks(t, x0 - 0.5, x1 + 0.7, 0.0, 2.9, ZB + 0.15, ZB + 2.1, 80, 11, ln=0.42, w=0.009)
        for i in range(12): k = (t * 5 + hsh(i, 41)) % 1; c = math.floor(t * 5 + hsh(i, 41)); x = x0 + (x1 - x0) * hsh(i + 5 * c, 42); z = ZB + 0.1 + 1.0 * hsh(i + 5 * c, 43); r = 0.02 + 0.05 * k; Q += box(x - r, x + r, 0.0, 0.012 + 0.05 * (1 - k), z - 0.006, z + 0.006, (128, 152, 200), emit=True)
    for s, c in enumerate(TORCH):
        Q += fx.flames(t + 3.1 * s, c, w=0.10, k=1.0 + 0.10 * math.sin(9 * t + s), n=4, h=0.40, seed=5 + s) + fx.embers(t, c + V((0, 0.2, -0.05)), box=(0.25, 0.8, 0.2), n=5, period=1.7, seed=7 + s)
    return Q
def flick(t, s=0): return 0.90 + 0.07 * math.sin(11.3 * t + 2 * s) * math.sin(6.1 * t + s) + 0.05 * math.sin(23 * t + 4 * s)
def lights(t, door=0.0, bolt=0.0):
    L = [((c[0] * 0.95, c[1] + 0.22, ZB - 0.75), (255, 146, 62), 1.45 * flick(t, s)) for s, c in enumerate(TORCH)]
    L += [((-1.7, 2.5, -1.5), (255, 176, 104), 0.62 * flick(t, 3)), ((1.8, 2.5, -1.3), (255, 168, 96), 0.55 * flick(t, 4)), ((0.0, 2.1, ZB - 0.45), (110, 146, 226), 0.42 + 1.6 * bolt)]
    if door > 0.02: L.append((((DOOR[0] + DOOR[1]) / 2, 1.8, ZB + 0.5), (128, 160, 236), 0.9 * door + 2.2 * bolt))
    return L
def glow(fr, t):
    """a soft warm halo round each flame (added on the native picture, only where the flame itself is visible)"""
    im = np.asarray(fr.img).astype(np.float32).copy(); H_, W_ = im.shape[:2]; yy, xx = np.mgrid[0:H_, 0:W_]; hit = False
    for s, c in enumerate(TORCH):
        p = fr.proj(tuple(c + V((0, 0.16, 0))))
        if p is None or not (-20 < p[0] < W_ + 20 and -20 < p[1] < H_ + 20): continue
        x, y = int(min(W_ - 1, max(0, p[0]))), int(min(H_ - 1, max(0, p[1]))); k = 1.0 if fr.zb[y, x] <= (1 / p[2]) * 1.15 else 0.35
        r = 0.62 * fr.vi[7] / p[2]; g = np.exp(-((xx - p[0]) ** 2 + (yy - p[1]) ** 2) / (2 * (0.42 * r) ** 2)); im += g[..., None] * V((120, 62, 20)) * flick(t, s) * k; hit = True
    if hit: fr.img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); fr.low = fr.img.copy()
    return fr
DECALS = []
CAMS = {'9x16': dict(wide=shot((0.0, 1.7, -3.2), (0.0, 1.5, 1.0), 58), door=shot((-0.3, 1.5, -0.2), (-2.1, 1.4, 3.0), 56), table=shot((0.0, 2.2, -1.5), (0.0, 0.8, 0.0), 54)), '16x9': dict(wide=shot((0.0, 1.7, -3.6), (0.0, 1.5, 1.0), 78))}
