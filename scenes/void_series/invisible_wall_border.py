"""INVISIBLE WALL BORDER - the third set of THE UNRENDERED VOID (Insert Disc 2, 2 Jan 2027; void_ep03_gatekeeper).
Palette: misty emerald-green ancient pine forest, cut off by a crimson / magenta hexagon barrier; behind it a cosmic violet abyss.
(Nothing of part 2's dark slate tavern in it.)
World: moss at y = 0 for x < EDGE. The INVISIBLE WALL is the plane x = 0, the living forest is x < 0, out of bounds is x > 0 (no ground, broken bridges, grid sky).
The guard booth stands beside the wall and serves towards -z (a camera at z < 0 looking +z sees it: right = +x). Four pressure plates lie in a row along x.
    import scenes.void_series.invisible_wall_border as IW
    st, dy, wires, deep = IW.world(t, front=None, lit=(0, 0, 0, 0), shut=0.0, abyss=False)   # front = x of the Void behind them (None = not there)
    IW.barrier(fr, t, hits=[(t0, z, y, k)], off=0.0, fill=0.2)     # the wall itself: drawn after the 3D frame, analytic hexagons, z-tested; off 0..1 = power-down
    IW.grid_sky(t, cam)                                            # wire group of the rotating grid sky (void_effect.draw_wires)
    IW.lights(t, abyss, wall)  IW.FOG / FOG_RANGE  IW.FOG_A / FOG_RANGE_A (abyss)  IW.AMBIENT
    IW.PLATES (4 centres), IW.SIGN_Q, IW.sign_tex(n), IW.HEAD_Q, IW.head_tex(), IW.shut_q(u), IW.shut_tex(), IW.ISLES"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, fx, font
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot
from assets.void_series import void_effect as VE
PI = math.pi; V = np.array
NAME = 'invisible_wall_border'
PALETTE = 'misty emerald pine forest + crimson / magenta hexagon wall, cosmic violet abyss behind it'
MOSS = ((66, 148, 84), (56, 134, 76), (80, 164, 92), (50, 122, 74)); EARTH = (104, 78, 56); ROCK = ((104, 112, 122), (88, 96, 108), (120, 128, 136)); BARK = (104, 76, 58); BARK_D = (80, 58, 48)
PINE = ((28, 116, 80), (38, 136, 90), (54, 158, 102)); FERN = ((84, 190, 96), (64, 168, 88)); RED = (212, 44, 48); WHITE = (240, 234, 222); WOOD = (168, 116, 70); WOOD_D = (120, 80, 50); IRON = (76, 82, 92)
FOG = (168, 222, 192); FOG_RANGE = (5.0, 19.0); FOG_A = (64, 34, 116); FOG_RANGE_A = (11.0, 40.0); AMBIENT = 0.36
EDGE = 0.42
PLATES = [V((x, 0.0, 0.0)) for x in (-3.55, -2.72, -1.90, -0.88)]; PLATE_R = 0.34
BX, BW, BZ0, BZ1, FLOOR_B, COUNTER, WIN_T, ROOF = -1.35, 0.72, 1.45, 2.80, 1.05, 1.66, 2.62, 2.98
ISLES = (V((1.50, -0.30, 0.50)), V((2.55, -0.62, -1.55)), V((4.9, 0.1, -3.4)))
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _two(f, mat=None):
    if f is None: return []
    f['wind'] = None; f['mat'] = mat; return [f]
# ======================= the forest =======================
def pine(x, z, h=8.0, r=1.7, seed=0, y0=2.3):
    """an old pine: thick root flare, moss on one side, ragged tiers that start above head height"""
    Q = []; c = V((x, 0, z), float); tr = 0.05 * h * 0.62; lean = V((0.10 * (hsh(seed, 1) - 0.5), 0, 0.10 * (hsh(seed, 2) - 0.5)))
    Q += tag(hd.limb(tuple(c - V((0, 0.05, 0))), tuple(c + V((0, 0.45, 0))), tr * 1.75, tr * 1.10, BARK_D, n=8, m=1, cap0=False, cap1=False), 'bark') + tag(hd.limb(tuple(c + V((0, 0.42, 0))), tuple(c + lean * 4 + V((0, h * 0.62, 0))), tr * 1.10, tr * 0.62, BARK, n=8, m=3, cap0=False, cap1=False), 'bark')
    for k in range(4): a = 2 * PI * (k + hsh(seed, k + 5)) / 4; d = V((math.cos(a), 0, math.sin(a))); Q += tag(hd.limb(tuple(c + d * tr * 0.9 + V((0, 0.24, 0))), tuple(c + d * tr * 3.0 - V((0, 0.03, 0))), tr * 0.50, tr * 0.16, BARK_D, n=5, m=1), 'bark')
    for k in range(2): a = 2.2 * k + 6 * hsh(seed, 9); d = V((math.cos(a), 0, math.sin(a))); Q += tag(hd.ellip(c + d * tr * 0.92 + V((0, 0.75 + 0.6 * k, 0)), hd.Ry(-a), (0.05, 0.24, 0.13), 6, 4, MOSS[2]), 'grass')
    m = 5; n = 9
    for k in range(m):
        u = k / (m - 1); yb = y0 + (h - y0) * 0.78 * u; rr = r * (1.0 - 0.72 * u); top = c + lean * (yb / h) * 6 + V((0, yb + (h - y0) * 0.34, 0)); col = PINE[(k + seed) % 3]; ring = []
        for i in range(n): a = 2 * PI * (i + 0.5 * (k % 2)) / n; w = rr * (0.82 + 0.34 * hsh(seed * 7 + i, k)); ring.append(c + lean * (yb / h) * 6 + V((w * math.cos(a), yb - 0.34 * w * hsh(i, seed + k), w * math.sin(a))))
        for i in range(n): a_, b_ = ring[i], ring[(i + 1) % n]; Q += _two(hd.face([tuple(a_), tuple(b_), tuple(top)], col if i % 2 else hd.shade(col, 0.86)), 'pine'); Q += _two(hd.face([tuple(a_), tuple(b_), tuple(top - V((0, (h - y0) * 0.26, 0)))], hd.shade(col, 0.55)), 'pine')
    return Q
def fern(x, z, s=1.0, seed=0):
    Q = []; c = V((x, 0.0, z), float)
    for k in range(6):
        a = 2 * PI * (k + 0.6 * hsh(seed, k)) / 6; d = V((math.cos(a), 0, math.sin(a))); w = V((-d[2], 0, d[0])) * 0.065 * s; m = c + d * 0.20 * s + V((0, 0.24 * s, 0)); e = c + d * 0.46 * s + V((0, 0.10 * s, 0)); Q += _two(hd.face([tuple(c - w * 0.3), tuple(c + w * 0.3), tuple(m + w), tuple(m - w)], FERN[k % 2]), 'grass') + _two(hd.face([tuple(m - w), tuple(m + w), tuple(e)], FERN[1 - k % 2]), 'grass')
    return Q
def rock(x, z, s=0.4, seed=0): return tag(hd.ellip((x, 0.10 * s, z), hd.Ry(2.1 * seed), (s, 0.62 * s, 0.78 * s), 7, 4, ROCK[seed % 3]), 'rock') + tag(hd.ellip((x, 0.16 * s, z), hd.Ry(2.1 * seed), (s * 0.96, 0.64 * s, 0.74 * s), 7, 3, MOSS[seed % 3], v1=0.32 * PI, closed=False), 'grass')
def shroom(x, z, s=1.0): return [dict(f, mat=None) for f in hd.limb((x, 0, z), (x, 0.11 * s, z), 0.020 * s, 0.016 * s, (236, 226, 204), n=5, m=1) + hd.ellip((x, 0.11 * s, z), np.eye(3), (0.060 * s, 0.045 * s, 0.060 * s), 8, 4, (226, 60, 62), v1=0.5 * PI)]
TREES = [(-5.6, 4.3, 9.5, 1.9), (-3.7, 6.6, 10.5, 2.0), (-7.4, 2.0, 9.0, 1.8), (-6.4, -1.9, 9.8, 1.9), (-8.4, -0.3, 10.5, 2.0), (-7.9, 5.4, 11.0, 2.1), (-9.6, 2.7, 10.0, 1.9), (-5.6, 7.9, 11.0, 2.1), (-1.3, 7.2, 10.0, 1.9), (-9.2, -3.4, 10.4, 2.0), (-6.9, -4.9, 9.4, 1.9), (-10.9, 0.9, 11.5, 2.2),
         (-10.8, 5.0, 11.5, 2.2), (-11.2, -2.3, 11.0, 2.1), (-4.9, -4.0, 9.0, 1.8), (-2.9, 9.6, 11.0, 2.1), (-8.0, 8.9, 11.5, 2.2), (-9.3, -6.6, 11.0, 2.1), (-4.6, -6.7, 10.0, 2.0), (-12.8, 3.1, 12.0, 2.3), (-12.9, -4.6, 12.0, 2.3), (-0.9, 10.6, 10.5, 2.0), (-2.2, -7.2, 9.5, 1.9), (-13.0, 7.8, 12.0, 2.3)]
FERNS = [(-4.35, 1.5, 1.1), (-4.9, -1.2, 1.2), (-3.0, 3.4, 1.0), (-5.1, 2.9, 1.3), (-2.65, 1.85, 0.9), (-3.6, -2.3, 1.0), (-1.55, -2.35, 0.8), (-6.0, 0.6, 1.3), (-6.9, -3.2, 1.3), (-2.5, 5.0, 1.2), (-7.2, 3.6, 1.3), (-0.30, 3.6, 0.9), (-5.2, 5.9, 1.3)]
ROCKS = [(-4.7, 0.55, 0.34), (-5.30, 2.2, 0.30), (-4.70, -2.5, 0.26), (-5.7, -2.9, 0.42), (-1.85, 4.5, 0.36), (-6.3, 1.5, 0.40), (-4.95, -1.9, 0.20)]
def _edge_x(z): return EDGE + 0.16 * math.sin(2.3 * z) + 0.12 * (hsh(math.floor(z * 2 + 0.01), 4) - 0.5)
def _ground():
    Q = []; path = lambda x, z: abs(z - 0.25 * math.sin(0.9 * x)) < 0.62
    for i in range(-26, 0):
        for j in range(-18, 24):
            x, z = i * 0.5, j * 0.5; far = x < -8 or abs(z) > 7
            if far and (i % 2 or j % 2): continue
            w = 1.0 if far else 0.5; c = MOSS[int(4 * hsh(i * 3 + 11 * j, 2))]; c = hd.mix(c, EARTH, 0.45) if path(x + 0.25, z + 0.25) and hsh(i, j) < 0.8 else c; Q.append(q([(x, 0, z), (x, 0, z + w), (x + w, 0, z + w), (x + w, 0, z)], c, mat='grass'))
    for j in range(-18, 24):                                                                    # the last strip + the broken cliff face under it
        a, b = j * 0.5, j * 0.5 + 0.5; xa, xb = _edge_x(a), _edge_x(b); Q.append(q([(0, 0, a), (0, 0, b), (xb, 0, b), (xa, 0, a)], MOSS[j % 4], mat='grass')); y0 = 0.0; xa0, xb0 = xa, xb
        for k, (dy, dx) in enumerate(((0.16, 0.05), (0.55, -0.16), (0.9, -0.10), (1.4, -0.45), (2.4, -0.9))): xa1, xb1 = xa0 + dx * (0.6 + 0.8 * hsh(j, k)), xb0 + dx * (0.6 + 0.8 * hsh(j + 1, k)); Q.append(q([(xa0, y0, a), (xb0, y0, b), (xb1, y0 - dy, b), (xa1, y0 - dy, a)], MOSS[1] if k == 0 else hd.mix(ROCK[(j + k) % 3], EARTH, 0.45 if k == 1 else 0.1), mat='grass' if k == 0 else 'rock')); y0 -= dy; xa0, xb0 = xa1, xb1
    return Q
# ======================= the booth =======================
def _booth():
    x0, x1 = BX - BW, BX + BW; Q = []
    for x in (x0 + 0.05, x1 - 0.05):
        for z in (BZ0 + 0.05, BZ1 - 0.05): Q += box(x - 0.06, x + 0.06, 0, ROOF, z - 0.06, z + 0.06, WOOD_D, mat='wood')
    Q += box(x0, x1, FLOOR_B - 0.08, FLOOR_B, BZ0, BZ1, WOOD, mat='wood'); n = 8; w = 2 * BW / n
    for k in range(n): Q += box(x0 + w * k, x0 + w * (k + 1), FLOOR_B - 0.10, COUNTER - 0.05, BZ0 - 0.03, BZ0 + 0.02, RED if k % 2 else WHITE, mat='wood')                                   # the striped front
    m = 7; w = (BZ1 - BZ0) / m
    for x in (x0, x1):
        for k in range(m): Q += box(x - 0.025, x + 0.025, FLOOR_B - 0.10, COUNTER - 0.05 if k < 5 else WIN_T, BZ0 + w * k, BZ0 + w * (k + 1), WHITE if k % 2 else RED, mat='wood')
    Q += box(x0, x1, FLOOR_B, ROOF, BZ1 - 0.03, BZ1, (150, 110, 78), mat='wood') + box(x0 - 0.10, x1 + 0.10, COUNTER - 0.05, COUNTER, BZ0 - 0.24, BZ0 + 0.14, (206, 156, 98), mat='wood')
    for s in (-1, 1): Q += box(BX + s * 0.50 - 0.02, BX + s * 0.50 + 0.02, COUNTER - 0.26, COUNTER - 0.05, BZ0 - 0.18, BZ0 - 0.02, WOOD_D, mat='wood')
    Q += box(x0 - 0.06, x1 + 0.06, WIN_T, ROOF - 0.02, BZ0 - 0.06, BZ0 + 0.03, (44, 50, 62), mat='metal') + box(x0 - 0.18, x1 + 0.18, ROOF, ROOF + 0.08, BZ0 - 0.26, BZ1 + 0.12, RED, mat='wood')
    for k in range(9): Q += box(x0 - 0.18 + 0.20 * k, x0 - 0.18 + 0.20 * k + 0.10, ROOF - 0.07, ROOF, BZ0 - 0.265, BZ0 - 0.24, WHITE, mat=None)
    sx0, sx1, sy0, sy1 = SIGN
    for x in (sx0 + 0.3, sx1 - 0.3): Q += box(x - 0.05, x + 0.05, ROOF + 0.06, sy1 - 0.05, BZ0 + 0.02, BZ0 + 0.10, WOOD_D, mat='wood')
    Q += box(sx0, sx1, sy0, sy1, BZ0 - 0.07, BZ0 + 0.02, (170, 118, 72), mat='wood')                                                                              # the big wooden board on the roof
    for y in (sy0, sy1): Q += box(sx0 - 0.04, sx1 + 0.04, y - 0.035, y + 0.035, BZ0 - 0.10, BZ0 + 0.03, WOOD_D, mat='wood')
    for x in (sx0, sx1): Q += box(x - 0.035, x + 0.035, sy0, sy1, BZ0 - 0.10, BZ0 + 0.03, WOOD_D, mat='wood')
    for k in range(4): Q += box(x0 - 0.52, x0 - 0.06, 0.18 + 0.27 * k, 0.24 + 0.27 * k, BZ1 - 0.62, BZ1 - 0.44, WOOD, mat='wood')                                  # the ladder on his side
    for s in (-0.60, -0.42): Q += box(x0 + s + 0.06 if s < -0.5 else x0 - 0.10, x0 + s + 0.11 if s < -0.5 else x0 - 0.05, 0, FLOOR_B + 0.30, BZ1 - 0.56, BZ1 - 0.50, WOOD_D, mat='wood')
    Q += box(BX + 0.24, BX + 0.52, 2.02, 2.36, BZ1 - 0.05, BZ1 - 0.035, (236, 226, 200)) + box(BX + 0.24, BX + 0.52, 2.30, 2.36, BZ1 - 0.055, BZ1 - 0.04, RED)                                    # calendar, key hooks
    for k in range(4): Q += box(BX - 0.52 + 0.13 * k, BX - 0.50 + 0.13 * k, 2.10, 2.24, BZ1 - 0.05, BZ1 - 0.04, (236, 200, 90))
    Q += [dict(f, mat=None, emit=True) for f in hd.ellip((BX, WIN_T - 0.09, BZ0 + 0.55), np.eye(3), (0.06, 0.06, 0.06), 8, 5, (255, 226, 150))]; return Q
SIGN = (-2.52, -0.18, 3.16, 4.42)
SIGN_Q = kit.plate_z(SIGN[0] + 0.035, SIGN[1] - 0.035, SIGN[2] + 0.035, SIGN[3] - 0.035, BZ0 - 0.075, -1)
HEAD_Q = kit.plate_z(BX - BW - 0.04, BX + BW + 0.04, WIN_T + 0.02, ROOF - 0.04, BZ0 - 0.066, -1)
_SG = {}
def sign_tex(n=4):
    """the checkpoint board (pause and read): 5 rows; n = plates lit so far"""
    if n in _SG: return _SG[n]
    k = 4; W_, H_ = 146 * k, 79 * k; im = Image.new('RGBA', (W_, H_), (52, 36, 26, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W_, 17 * k], fill=(150, 26, 36, 255)); d.rectangle([2 * k, 2 * k, W_ - 2 * k - 1, H_ - 2 * k - 1], outline=(240, 214, 150, 255), width=k // 2)
    for s, col, y in (('MAP EDGE CHECKPOINT', (255, 240, 210), 6), (f'TRUST PLATES: {n} / 4', (140, 255, 150), 23), ('SURVIVAL RATE: 0.0%', (255, 120, 104), 37), ('SHIFT ENDS IN: 12 MIN', (255, 222, 110), 51), ('NO REFUNDS', (240, 240, 240), 65)):
        x = (W_ - font.width(s, k)) // 2; font.text(d, s, x + 3, y * k + 3, (14, 8, 6, 255), k, None); font.text(d, s, x, y * k, col + (255,), k, None)
    _SG[n] = im; return im
def head_tex(): k = 4; W_, H_ = 112 * k, 24 * k; im = Image.new('RGBA', (W_, H_), (30, 34, 46, 255)); d = ImageDraw.Draw(im); s = 'MAP EDGE SECURITY'; font.text(d, s, (W_ - font.width(s, k)) // 2, 8 * k, (255, 222, 90, 255), k, None); return im
def shut_y(u): return WIN_T - (WIN_T - COUNTER) * u
def _shutter(u):
    if u <= 0.01: return []
    Q = []; y0 = shut_y(u); y = WIN_T; k = 0; x0, x1 = BX - BW + 0.10, BX + BW - 0.10
    while y > y0 + 1e-3: b = max(y0, y - 0.105); Q += box(x0, x1, b + 0.008, y, BZ0 + 0.00, BZ0 + 0.035, (112, 120, 132) if k % 2 else (94, 102, 114), mat='metal'); y = b; k += 1
    return Q + box(x0, x1, y0 - 0.03, y0 + 0.02, BZ0 - 0.02, BZ0 + 0.05, IRON, mat='metal')
def shut_q(u): y0 = shut_y(u); return kit.plate_z(BX - 0.44, BX + 0.44, y0 + 0.28, y0 + 0.62, BZ0 - 0.012, -1)
def shut_tex(): k = 6; W_, H_ = 46 * k, 17 * k; im = Image.new('RGBA', (W_, H_), (176, 28, 38, 255)); d = ImageDraw.Draw(im); d.rectangle([k // 2, k // 2, W_ - k // 2 - 1, H_ - k // 2 - 1], outline=(250, 240, 220, 255), width=k // 2); font.text(d, 'CLOSED', (W_ - font.width('CLOSED', k)) // 2, 5 * k, (250, 240, 220, 255), k, None); return im
# ======================= plates =======================
OFF_C, ON_C = (232, 200, 120), (80, 255, 130)
def _plates(t, lit):
    """square stone slabs with a glowing ring; lit 0..1: sinks 2 cm and turns emerald"""
    Q = []
    for i, (c, k) in enumerate(zip(PLATES, lit)):
        y = 0.075 - 0.03 * min(1, k); R = hd.Ry(0.08 * (hsh(i, 3) - 0.5)); b = tag(hd.bx((c[0], y - 0.06, c[2]), R, (PLATE_R, 0.06, PLATE_R), (134, 142, 148)), 'stone'); Q += b + tag(hd.bx((c[0], 0.012, c[2]), R, (PLATE_R + 0.06, 0.016, PLATE_R + 0.06), (82, 92, 96)), 'stone')
        g = hd.mix(OFF_C, ON_C, min(1, k)); pu = 0.62 + 0.10 * math.sin(3.1 * t + i) + 0.38 * min(1, k); g = tuple(int(min(255, v * pu)) for v in g)
        for a, r0, r1 in ((0, 0.225, 0.275), (1, 0.06, 0.10)):
            n = 12 if a == 0 else 6
            for j in range(n): p = [V((c[0] + r * math.cos(2 * PI * v / n), y + 0.004, c[2] + r * math.sin(2 * PI * v / n))) for r, v in ((r0, j), (r0, j + 1), (r1, j + 1), (r1, j))]; f = q(p, g, emit=True); f['nobias'] = True; Q.append(f)
        if k > 0.02:                                                                                                                                           # a low curtain of light round the slab
            for j in range(16):
                a0, a1 = 2 * PI * j / 16, 2 * PI * (j + 0.45) / 16; h_ = (0.10 + 0.14 * hsh(j, i) + 0.05 * math.sin(6 * t + j)) * min(1, k); r = PLATE_R + 0.02
                f = q([(c[0] + r * math.cos(a0), 0.03, c[2] + r * math.sin(a0)), (c[0] + r * math.cos(a1), 0.03, c[2] + r * math.sin(a1)), (c[0] + r * math.cos(a1), 0.03 + h_, c[2] + r * math.sin(a1)), (c[0] + r * math.cos(a0), 0.03 + h_, c[2] + r * math.sin(a0))], tuple(int(v * 0.8) for v in ON_C), emit=True); f['nobias'] = True; Q.append(f)
    return Q
# ======================= out of bounds =======================
def _sky(rings, R=34.0, c=(-3, 0, 1), drop=0.0): return kit.sky_dome(c, R, rings, n=18, drop=drop)
def _bridge(c, yaw, n=6, gap=(3,), w=0.62, arch=0.35, tilt=0.0, seed=0):
    """a broken stone bridge: slabs, parapets, hanging stubs; gap = missing slabs"""
    R = hd.Ry(yaw) @ hd.Rz(tilt); c = V(c, float); Q = []
    for k in range(n):
        if k in gap: continue
        x = (k - (n - 1) / 2) * 0.80; y = arch * (1 - (2 * k / (n - 1) - 1) ** 2); o = c + R @ V((x, y, 0)); rr = R @ hd.Rz(-0.9 * arch * (2 * k / (n - 1) - 1) + 0.10 * (hsh(k, seed) - 0.5)); col = ((140, 126, 168), (122, 110, 152), (156, 142, 182))[(k + seed) % 3]; Q += tag(hd.bx(o, rr, (0.39, 0.11, w), col), 'stone')
        for s in (-1, 1):
            if hsh(k * 3 + s, seed + 2) > 0.22: Q += tag(hd.bx(o + rr @ V((0, 0.24, s * (w - 0.07))), rr, (0.37, 0.14, 0.07), hd.shade(col, 0.86)), 'stone')
        if hsh(k, seed + 7) > 0.4: Q += tag(hd.limb(tuple(o - rr @ V((0, 0.10, 0))), tuple(o - rr @ V((0.05, 0.55 + 0.5 * hsh(k, seed + 8), 0))), 0.30, 0.04, hd.shade(col, 0.66), n=6, m=1), 'rock')
    return Q
def _isle(c, r, seed):
    c = V(c, float); Q = tag(hd.lathe(c - V((0, 1.5 * r, 0)), hd.Ry(seed), [(0.02, 0.0), (0.30 * r, 0.42 * r), (0.62 * r, 0.95 * r), (0.98 * r, 1.34 * r), (r, 1.47 * r)], 9, ROCK[seed % 3], colfn=lambda i, j: hd.mix(ROCK[(i + j) % 3], (120, 90, 170), 0.35)), 'rock')
    P = [(c[0] + r * 1.01 * math.cos(2 * PI * k / 9 + seed), c[1], c[2] + r * 1.01 * math.sin(2 * PI * k / 9 + seed)) for k in range(9)]; f = hd.face(P, MOSS[2]); Q += _two(f, 'grass'); return Q
def _float(Q, o):
    o = V(o, float); out = []
    for f in Q: g = dict(f); g['p'] = [tuple(V(p, float) + o) for p in f['p']]; g['c'] = np.asarray(f['c'], float) + o; out.append(g)
    return out
BRIDGES = [((4.6, -0.7, 1.5), 0.25, 7, (3,), 0.0, 1), ((8.0, 1.5, -3.3), -0.55, 7, (2, 5), 0.10, 2), ((9.5, 3.5, 3.8), 0.5, 6, (4,), -0.14, 3), ((13.0, 0.2, 0.6), 1.2, 8, (3, 4), 0.05, 4), ((14.5, 6.2, -2.0), 0.2, 6, (1,), 0.18, 5), ((5.8, -2.6, -1.4), -0.3, 6, (0, 4), -0.08, 6)]
_C = {}
def _build():
    if _C: return _C
    T = [pine(x, z, h, r, i) for i, (x, z, h, r) in enumerate(TREES)]; F = [fern(x, z, s, i) for i, (x, z, s) in enumerate(FERNS)] + [rock(x, z, s, i) for i, (x, z, s) in enumerate(ROCKS)] + [shroom(x, z, s) for x, z, s in ((-4.5, 0.25, 1.1), (-4.35, 0.42, 0.8), (-2.42, 3.55, 1.1), (-1.15, -2.55, 1.0), (-5.05, 1.85, 0.9))]
    G = _ground(); _C.update(ground=G, gdead=VE.kill(G), gc=V([np.mean(f['p'], 0) for f in G]), trees=T, tdead=[VE.kill(t_) for t_ in T], props=F, booth=_booth())
    _C['sky'] = _sky([(0.0, (206, 244, 218)), (0.12, (176, 230, 198)), (0.28, (126, 200, 166)), (0.5, (84, 166, 140)), (0.75, (56, 132, 118)), (1.0, (40, 108, 102))])
    vio = [(0.0, (206, 112, 236)), (0.10, (150, 74, 214)), (0.24, (96, 46, 170)), (0.45, (56, 28, 116)), (0.7, (32, 16, 74)), (1.0, (20, 10, 50))]; up = _sky(vio, 38.0, (0, 0.5, 0)); low = []
    for f in _sky([(0.0, (206, 112, 236)), (0.12, (124, 60, 190)), (0.3, (66, 32, 128)), (0.55, (30, 15, 70)), (1.0, (10, 5, 28))], 38.0, (0, 0, 0)): g = dict(f); g['p'] = [(p[0], 0.5 - p[1], p[2]) for p in f['p']]; g['c'] = np.mean(g['p'], 0); low.append(g)
    st = []
    for k in range(110): a = -0.5 * PI + PI * hsh(k, 61) + 0.5 * PI; e = -0.5 + 1.6 * hsh(k, 62); p = V((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))) * 33.0; r = 0.05 + 0.10 * hsh(k, 63); st += box(p[0] - r, p[0] + r, p[1] - r, p[1] + r, p[2] - r, p[2] + r, ((255, 250, 255), (255, 190, 250), (190, 220, 255))[k % 3], emit=True)
    _C.update(abyss=up + low + st, bridges=[_bridge(c, y, n, g, tilt=tl, seed=s) for c, y, n, g, tl, s in BRIDGES], isles=[_isle(c, r, k + 1) for k, (c, r) in enumerate(zip(ISLES, (0.80, 0.72, 0.9)))]); return _C
def front_path(x): return [(x - 1.2, 13.0), (x + 0.25, 7.5), (x - 0.15, 3.0), (x + 0.15, -1.0), (x - 0.10, -5.0), (x - 1.2, -11.0)]
def world(t, front=None, lit=(0, 0, 0, 0), shut=0.0, abyss=False, band=1.1, forest=True, booth=True, motes=True):
    """front = x where the Void stands now (it eats the forest from -x); abyss = the out-of-bounds sky, bridges and islands instead of the mist"""
    C = _build(); W = []; deep = []; dy = list(C['abyss'] if abyss else C['sky']); st = []
    if front is None: st += C['ground'] + ([f for t_ in C['trees'] for f in t_] if forest else []); wall = None
    else:
        wall = VE.Wall(front_path(front), seed=3, cell=0.62); s = wall.side(C['gc']); j = 0.7 * VE.hsh(np.floor(C['gc'][:, 0] * 2), np.floor(C['gc'][:, 2] * 2), 3)
        for f, d, a, b in zip(C['ground'], C['gdead'], s, j):
            if a > -0.5: st.append(d if a < band * (0.5 + b) else f)
        for (x, z, h, r), Q, Dq in zip(TREES, C['trees'], C['tdead']):
            if not forest or x + r < front - 0.3: continue
            if x - r > front + band + 0.4: st += Q; continue
            e = front + band * (0.65 + 0.25 * math.sin(3 * z)); K, cut = VE.corrupt(Q, (-1.0, 0.22, 0.0), -e); st += K; W.append((cut, np.tile(V(VE.LINE_B, float), (len(cut), 1)))); W.append(VE.wires(VE.edges([f for f in K if f.get('dead')], 3), (84, 130, 108)))
        dy += wall.faces(t); W.append(wall.wires(t)); deep = [VE.deep_grid(front - 7, 0, t, 14, -0.3)]
    for Q, p in zip(C['props'], FERNS + ROCKS + [(-4.5,), (-4.35,), (-2.42,), (-1.15,), (-5.05,)]):
        if front is None or p[0] > front + 0.5: st += Q if front is None or p[0] > front + band else VE.kill(Q)
    if booth:
        if front is None or front < BX - BW - band: st += C['booth']
        else: K, cut = VE.corrupt(C['booth'], (-1.0, 0.12, 0.0), -(front + 0.45)); st += K; W.append((cut, np.tile(V(VE.LINE_W, float), (len(cut), 1)))); W.append(VE.wires(VE.edges([f for f in K if f.get('dead')], 4), (84, 130, 108)))
        dy += _shutter(shut)
    dy += _plates(t, lit)
    if abyss:
        for k, Q in enumerate(C['bridges']): dy += _float(Q, (0, 0.10 * math.sin(0.7 * t + 1.7 * k), 0))
        for k, Q in enumerate(C['isles']): dy += _float(Q, (0, isle_dy(t, k), 0))
        for k in range(26 if motes else 0): u = (0.05 * t + hsh(k, 71)) % 1; p = V((1.2 + 7 * hsh(k, 72), -3.0 + 8 * u, -4.5 + 9 * hsh(k, 73))); r = 0.02 + 0.035 * hsh(k, 74); dy += fx.cube(p, r, ((196, 120, 255), (255, 130, 220), (150, 170, 255))[k % 3])
    else:
        for k in range(26):                                                                                                                                     # drifting spores
            u = (0.06 * t + hsh(k, 81)) % 1; p = V((-6.5 + 6.2 * hsh(k, 82) + 0.35 * math.sin(0.8 * t + k), 0.2 + 3.2 * hsh(k, 83) + 0.25 * math.sin(1.1 * t + 2 * k), 1.7 + 5 * ((u + hsh(k, 84)) % 1)))
            if front is None or p[0] > front + 0.8: dy += fx.cube(p, 0.013, ((226, 255, 190), (180, 255, 214))[k % 2])
    return st, dy, W, deep
def isle_dy(t, k): return 0.05 * math.sin(0.9 * t + 2.1 * k)
_G = None
def grid_sky(t, cam, r=30.0):
    """the giant wireframe grid sky: a half sphere of meridians and rings that turns slowly round a tilted axis"""
    global _G
    if _G is None:
        L = []; K = []
        for i in range(24):
            for j in range(18): a = 2 * PI * i / 24; e0, e1 = (-0.5 + j / 18) * PI, (-0.5 + (j + 1) / 18) * PI; f = lambda a_, e: V((math.cos(e) * math.cos(a_), math.sin(e), math.cos(e) * math.sin(a_))); L += [(f(a, e0), f(a, e1)), (f(a, e0), f(a + 2 * PI / 24, e0))]; K += [1.0 if i % 6 == 0 else 0.55, 1.0 if j == 9 else 0.55]
        _G = V(L, float), V(K, float)
    S_, K = _G; R = hd.Rz(0.42) @ hd.Ry(0.16 * t); P = (S_ @ R.T) * r + V(cam, float); h = np.clip((P[..., 1].mean(1) - cam[1]) / r + 0.25, 0, 1); C = (V((120, 200, 255), float)[None] * h[:, None] + V((255, 110, 235), float)[None] * (1 - h[:, None])) * (K * (0.55 + 0.45 * np.minimum(1, 3 * h)))[:, None] * 2.9
    m = P[..., 0].max(1) > -4.0; return P[m], C[m]
# ======================= the invisible wall =======================
HEX = 0.40
def barrier(fr, t, hits=(), off=0.0, fill=0.20, line=1.0, top=9.0):
    """translucent shimmering hexagons on the plane x = 0, computed per native pixel and z-tested against the frame.
    hits = [(t0, z, y, strength)]: red rings that run out from an impact; off 0..1: the cells drop out one after the other, top first"""
    if off >= 1: return fr
    im = np.asarray(fr.img).astype(np.float32).copy(); H, W = im.shape[:2]; cx, cy, cz, ca, sa, cp, sp, f = fr.vi; yy, xx = np.mgrid[0:H, 0:W]; X = (xx + 0.5 - W / 2) / f; Y = (H / 2 - yy - 0.5) / f
    dy = cp * Y + sp; Zr = -sp * Y + cp; dx = ca * X + sa * Zr; dz = -sa * X + ca * Zr; k = np.where(np.abs(dx) > 1e-4, (0 - cx) / np.where(np.abs(dx) > 1e-4, dx, 1), -1); ok = (k > 0.06) & (k < 60); iz = np.where(ok, 1 / np.maximum(k, 1e-3), 0); ok &= iz * 1.004 >= fr.zb
    y = cy + dy * k; z = cz + dz * k; ok &= (y > -0.02) & (y < top + 4)
    if not ok.any(): return fr
    px, py = z / HEX, y / HEX; rx, ry = 1.0, 1.7320508; ax, ay = np.mod(px, rx) - rx / 2, np.mod(py, ry) - ry / 2; bx, by = np.mod(px - rx / 2, rx) - rx / 2, np.mod(py - ry / 2, ry) - ry / 2; n = ax * ax + ay * ay < bx * bx + by * by; gx, gy = np.where(n, ax, bx), np.where(n, ay, by)
    e = 0.5 - np.maximum(np.abs(gx), 0.5 * np.abs(gx) + 0.8660254 * np.abs(gy)); ix, iy = np.round((px - gx) * 2), np.round((py - gy) / ry * 2); h = VE.hsh(ix, iy, 3)
    foot = k / f / HEX / np.maximum(0.12, np.abs(dx) / np.sqrt(dx * dx + dy * dy + dz * dz)); lw = np.maximum(0.030, 0.62 * foot); ln = (e < lw) * np.clip(0.34 / np.maximum(foot, 1e-3), 0.12, 1)
    sh = 0.5 + 0.5 * np.sin(1.3 * y - 2.2 * t + 0.9 * z + 5 * h); band = np.exp(-(((y * 0.8 + 0.35 * z - 2.4 * t) % 5.0) - 0.6) ** 2 / 0.10); col = V((255, 34, 70), float) + (V((255, 60, 214), float) - V((255, 34, 70), float)) * np.clip(0.18 + 0.16 * y + 0.35 * sh, 0, 1)[..., None]
    a = fill * (0.65 + 0.5 * h * sh) + 0.10 * band; L = line * ln * (0.58 + 0.30 * sh + 0.5 * band); hot = np.zeros_like(a)
    for t0, hz, hy, s in hits:
        d = t - t0
        if 0 <= d < 1.3: r = np.hypot(z - hz, y - hy); R_ = 0.16 + 3.6 * d; w = np.exp(-((r - R_) / 0.26) ** 2) + 0.7 * np.exp(-((r - 0.55 * R_) / 0.20) ** 2) + 1.2 * np.exp(-(r / 0.42) ** 2) * max(0, 1 - 3.2 * d); hot += s * w * (1 - d / 1.3) ** 1.4
    a = a + 0.20 * np.minimum(1.3, hot); L = L + 1.1 * ln * np.minimum(1.5, hot); col = col + (V((255, 70, 60), float) - col) * np.clip(hot, 0, 1)[..., None]
    fade = np.clip((top + 4 - y) / 6, 0.25, 1)
    if off > 0:
        th = 0.10 + 0.62 * np.clip(1 - y / 6.5, 0, 1) + 0.24 * h; live = off < th; edge = live & (th - off < 0.10); flick = 0.75 + 0.25 * np.sin(70 * t + 9 * h); a = np.where(live, a * flick, 0); L = np.where(live, L * flick, 0); a = np.where(edge, a + 0.35, a); col = np.where(edge[..., None], V((255, 190, 240), float), col)
    a = np.clip(a * fade, 0, 0.93) * ok; L = np.clip(L * fade, 0, 1.6) * ok; L = np.clip(L, 0, 1); wl = np.clip(0.9 * hot + 0.45 * band, 0, 1)[..., None]; lc = (V((255, 84, 128), float) * (1 - wl) + V((255, 214, 220), float) * wl); im = im * (1 - a[..., None]) + col * 0.80 * a[..., None]; im = im * (1 - L[..., None]) + lc * L[..., None]
    fr.img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); fr.low = fr.img.copy(); return fr
# ======================= light =======================
def lights(t, abyss=False, wall=1.0, lit=(0, 0, 0, 0)):
    L = [((-7.0, 11.0, -7.0), (232, 250, 226), 5.6), ((-1.0, 8.0, -8.0), (240, 250, 238), 3.0), ((-5.0, 6.0, 5.0), (190, 255, 214), 1.8), ((BX, WIN_T - 0.15, BZ0 + 0.30), (255, 214, 140), 0.40)]
    if wall > 0.02: L.append(((0.5, 1.8, 0.0), (255, 50, 104), (0.42 + 0.06 * math.sin(7 * t)) * wall))
    if abyss: L = [((-5.0, 7.0, -5.0), (222, 236, 228), 2.3), ((4.4, 3.6, 0.0), (206, 140, 255), 1.0), ((6.0, 1.0, 3.0), (255, 120, 220), 0.9), ((6.0, 7.0, -3.0), (160, 150, 255), 2.4), ((BX, WIN_T - 0.15, BZ0 + 0.30), (255, 214, 140), 0.35)] + L[4:]
    for c, k in zip(PLATES, lit):
        if k > 0.05: L.append(((c[0], 0.35, c[2] - 0.35), (90, 255, 140), 0.16 * min(1, k)))
    return L
# the catalog renderer (tools/scene_catalog.py) knows only static / dynamic / lights: the picture without the barrier and the wire pass
def static(): return world(0.0)[0]
def dynamic(t): return world(t)[1]
DECALS = [kit.Decal(SIGN_Q, [], (584, 316), image=sign_tex), kit.Decal(HEAD_Q, [], (448, 96), image=head_tex)]
CAMS = {'9x16': dict(booth=shot((-2.3, 1.9, -2.6), (-1.6, 2.1, 1.5), 54), plates=shot((-2.1, 2.3, -3.6), (-2.1, 1.25, 0.0), 52), forest=shot((-1.0, 1.7, -0.6), (-6.0, 1.9, 0.8), 54)), '16x9': dict(wide=shot((-3.2, 2.4, -5.2), (-2.6, 1.9, 1.0), 74))}
