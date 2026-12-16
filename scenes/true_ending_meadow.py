"""TRUE ENDING MEADOW - Act 5 of punch_true_ending (Insert Disc 2, 16 Dec 2026). The "Disc 2" world: endless summer.
Palette: bright emerald rolling hills, colourful low-poly wildflowers, a sparkling blue stream, warm blue sky with drifting blocky clouds.
Punch wakes at WAKE (z = 0) facing +z up a gentle green slope; the crest (RIDGE_Z) is where his three friends come over and where he
later stops, turns, waves and leaps over. The sun stands high on the left (-x), so faces looking at -z (the camera) are lit.

    import scenes.true_ending_meadow as TM
    TM.static()  TM.dynamic(t)  TM.lights(t)  TM.FOG  TM.FOG_RANGE  TM.AMBIENT  TM.ground_y(x, z)  TM.WAKE  TM.RIDGE_Z  TM.ridge_pt(x)"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot

PI = math.pi
NAME = 'true_ending_meadow'
PALETTE = 'emerald rolling hills + rainbow wildflowers + sparkling blue stream + warm blue sky, blocky clouds'
GR = ((70, 172, 76), (82, 184, 84), (62, 160, 70), (92, 192, 90)); WATER = (80, 170, 236); WATER_L = (200, 240, 255)
SKY = [(0.0, (236, 244, 230)), (0.06, (200, 228, 244)), (0.2, (140, 200, 246)), (0.5, (92, 164, 240)), (1.0, (64, 132, 228))]
FOG = (214, 236, 240); FOG_RANGE = (8.0, 60.0); AMBIENT = 0.5
WAKE = np.array([0.0, 0.0, 0.0]); RIDGE_Z = 8.5
def ground_y(x, z):
    ridge = 1.5 / (1.0 + math.exp(-(z - 5.5) * 0.9)) - 1.2 / (1.0 + math.exp(-(z - 11.0) * 0.8))   # up to the crest at ~8.5, down behind it
    return ridge + 0.12 * math.sin(x * 0.45 + 0.6) * math.cos(z * 0.3) + 0.08 * math.sin(x * 0.9 + z * 0.4)
def ridge_pt(x): z = RIDGE_Z; return np.array([x, ground_y(x, z), z])
STREAM_X = lambda z: 3.4 + 0.9 * math.sin(z * 0.35 + 0.8)
FLOWER_COLS = ((255, 255, 250), (255, 214, 60), (250, 120, 160), (180, 130, 250), (255, 120, 80), (120, 190, 255))
def flower(c, col, h, s):
    c = np.asarray(c, float); Q = [q([c, c + np.array([0.004, h, 0]), c + np.array([0.008, h, 0]), c + np.array([0.004, 0, 0])], (60, 130, 50))]
    top = c + np.array([0.004, h, 0])
    for k in range(5):
        a = k * 2 * PI / 5; d = np.array([math.cos(a), 0.25, math.sin(a)]) * s; n = np.array([-d[2], 0, d[0]]) * 0.55
        Q.append(q([top, top + d + n, top + d * 1.5, top + d - n], col))
    Q.append(q([top + np.array([-s * 0.3, 0.004, 0]), top + np.array([0, 0.004, s * 0.3]), top + np.array([s * 0.3, 0.004, 0]), top + np.array([0, 0.004, -s * 0.3])], (255, 220, 70)))
    return Q
def static():
    Q = []
    def gcol(i, j, x, z, y):
        nn = 0.5 + 0.25 * math.sin(x * 0.8 + z * 0.35) + 0.25 * math.sin(z * 1.1 - x * 0.6 + 1.3)
        c = hd.shade(hd.mix(GR[2], GR[3], nn), 0.97 + 0.06 * (((i * 7 + j * 13) % 5) / 4.0))
        return hd.mix(c, (150, 210, 110), max(0.0, min(0.35, (y - 1.0) * 0.4)))
    Q += kit.terrain(ground_y, -16, 16, -8, 20, 0.8, gcol, 'grass')
    Q += kit.terrain(lambda x, z: ground_y(max(-16, min(16, x)), max(-8, min(20, z))) * 0.5, -70, -16, -40, 70, 7.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: ground_y(max(-16, min(16, x)), max(-8, min(20, z))) * 0.5, 16, 70, -40, 70, 7.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: 0.3, -16, 16, 20, 70, 7.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: 0.0, -16, 16, -40, -8, 7.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    # the stream: a ribbon just above the grass
    zs = np.arange(-8, 20.01, 0.7)
    for z0, z1 in zip(zs[:-1], zs[1:]):
        for sx, (w0, w1) in ((0, (-0.35, 0.35)),):
            a0, a1 = STREAM_X(z0), STREAM_X(z1)
            Q.append(q([(a0 + w0, ground_y(a0, z0) + 0.02, z0), (a1 + w0, ground_y(a1, z1) + 0.02, z1), (a1 + w1, ground_y(a1, z1) + 0.02, z1), (a0 + w1, ground_y(a0, z0) + 0.02, z0)], WATER))
            for w in (-0.42, 0.42):
                Q.append(q([(a0 + w * 0.85, ground_y(a0, z0) + 0.03, z0), (a1 + w * 0.85, ground_y(a1, z1) + 0.03, z1), (a1 + w, ground_y(a1, z1) + 0.035, z1), (a0 + w, ground_y(a0, z0) + 0.035, z0)], (120, 150, 110), mat='rock'))
    # wildflowers everywhere (denser near the wake spot and along the ridge)
    rng = np.random.default_rng(11)
    for k in range(420):
        if k < 120: x, z = rng.normal(0, 1.6), rng.normal(0.5, 1.4)
        elif k < 200: x, z = rng.uniform(-5, 5), rng.normal(RIDGE_Z - 0.6, 0.6)
        else: x, z = rng.uniform(-9, 9), rng.uniform(-3, 14)
        if abs(x - STREAM_X(z)) < 0.55: continue
        if abs(x) < 0.32 and abs(z) < 0.35: continue
        Q += flower((x, ground_y(x, z), z), FLOWER_COLS[k % 6], rng.uniform(0.05, 0.12), rng.uniform(0.018, 0.03))
    # round trees far off (depth) + a few on the far hills
    for k in range(14):
        x = rng.choice([-1, 1]) * rng.uniform(7, 15); z = rng.uniform(-6, 18); y = ground_y(x, z); r = rng.uniform(0.8, 1.5)
        Q += [dict(f, mat='bark') for f in hd.limb((x, y, z), (x, y + r * 1.1, z), 0.12, 0.08, (110, 80, 56), n=5, m=1)]
        Q += [dict(f, mat='grass') for f in hd.ellip(np.array([x, y + r * 1.6, z]), np.eye(3), (r, r * 0.9, r), 8, 5, (60, 150, 64),
                                                     colfn=lambda i, j, cl, r=r: hd.mix((44, 120, 54), (140, 210, 100), max(0.0, min(1.0, 0.5 + cl[1] / r))))]
    return Q
_SKY = None; _CLOUDS = None
def clouds():
    rng = np.random.default_rng(5); C = []
    for k in range(11):
        C.append((np.array([rng.uniform(-60, 60), rng.uniform(16, 30), rng.uniform(25, 80)]), rng.uniform(4, 9), rng.integers(3, 6), k))
    return C
def dynamic(t):
    global _SKY, _CLOUDS
    if _SKY is None: _SKY = kit.sky_dome((0, 0, 6), 110.0, SKY, 20, drop=6.0); _CLOUDS = clouds()
    Q = list(_SKY)
    for c, s, n, k in _CLOUDS:                                                      # blocky drifting clouds (stacked boxes)
        c = c + np.array([((t * 0.5 + k * 13) % 130) - 65 - c[0] * 0.0, 0, 0]); x0 = c[0]
        for i in range(int(n)):
            w = s * (0.5 + 0.25 * ((i * 7 + k) % 3)); h = s * (0.35 + 0.15 * ((i + k) % 2)); dx = (i - n / 2) * s * 0.55
            Q += box(x0 + dx - w / 2, x0 + dx + w / 2, c[1], c[1] + h, c[2] - w / 3, c[2] + w / 3, (255, 255, 255), top=(255, 255, 255), emit=True)
            Q += box(x0 + dx - w / 2, x0 + dx + w / 2, c[1] - h * 0.18, c[1], c[2] - w / 3, c[2] + w / 3, (214, 226, 244), emit=True)
    for k in range(24):                                                             # sparkles on the stream
        z = -6 + 24 * ((k * 0.377 + t * 0.06) % 1.0); x = STREAM_X(z) + 0.25 * math.sin(k * 3.1); u = (t * 1.7 + k * 0.53) % 1.0
        if u < 0.35:
            s = 0.05 * math.sin(PI * u / 0.35); p = np.array([x, ground_y(x, z) + 0.04, z])
            Q.append(q([p + (-s, 0, 0), p + (0, s * 1.4, 0), p + (s, 0, 0), p + (0, -s * 0.4, 0)], WATER_L, emit=True))
    return Q
def lights(t):
    return [((-40.0, 46.0, -10.0), (255, 244, 214), 260.0), ((30.0, 20.0, 30.0), (170, 210, 255), 50.0), ((0.0, 2.0, -3.0), (255, 240, 210), 0.5)]
DECALS = []
CAMS = {'16x9': dict(wake=shot((0.9, 0.5, -1.4), (0.0, 0.2, 0.3), 52), wide=shot((-2.0, 1.4, -4.0), (0.5, 1.0, 6.0), 70),
                     ridge=shot((0.6, 1.2, 3.8), (0.0, 1.6, 8.5), 60)),
        '9x16': dict(hook=shot((0.6, 0.6, -1.2), (0.0, 0.25, 0.3), 52))}
