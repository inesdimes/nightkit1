"""AUTUMN HILL - Act 3 of punch_true_ending (Insert Disc 2, 16 Dec 2026).
Palette: deep amber sunset -> rose -> violet -> indigo twilight sky; olive-gold autumn grass; one big tree at the top in orange / red /
gold leaves; a soft green moss bed under it; layered purple hills on the horizon; falling leaves; stars that appear with `dusk`.
The sun sits low on the +x horizon. Punch walks up from the -x side (towards the sun) to the tree at the top.

    import scenes.autumn_hill as AH
    AH.static()  AH.dynamic(t, dusk=0.0)  AH.lights(t, dusk=0.0)  AH.FOG_AT(dusk)  AH.FOG_RANGE  AH.AMBIENT_AT(dusk)
    AH.hill_y(x, z)  AH.TREE (trunk base)  AH.MOSS (where Punch curls up)  AH.PATH(u) -> point on the walk up (u 0..1)"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot

PI = math.pi
NAME = 'autumn_hill'
PALETTE = 'amber sunset -> violet twilight + olive-gold grass + orange / red tree'
GR = ((150, 136, 70), (138, 126, 64), (160, 144, 76), (128, 118, 60)); BARK = (84, 60, 46)
LEAVES = ((232, 120, 40), (214, 76, 40), (240, 170, 60), (196, 92, 36), (248, 196, 80))
MOSS_C = (110, 140, 70)
SKY = [(0.0, (255, 176, 84)), (0.05, (250, 150, 90)), (0.14, (226, 116, 112)), (0.3, (160, 90, 140)), (0.55, (84, 62, 128)), (0.8, (42, 36, 92)), (1.0, (24, 22, 64))]
FOG0 = (236, 150, 96); FOG1 = (40, 36, 80); FOG_RANGE = (6.0, 40.0)
def FOG_AT(dusk): return hd.mix(FOG0, FOG1, dusk)
def AMBIENT_AT(dusk): return 0.36 - 0.14 * dusk
HILL_H = 1.6; HILL_R = 7.5
def hill_y(x, z):
    r2 = (x * x + z * z) / (HILL_R * HILL_R)
    return HILL_H * math.exp(-2.2 * r2) - 0.02 * math.sin(x * 1.7) * math.cos(z * 1.3)
TREE = np.array([0.0, hill_y(0.0, 0.0), 0.0]); MOSS = np.array([1.05, hill_y(1.05, 0.75), 0.75])
SUN = np.array([90.0, 5.0, 8.0])
def PATH(u):
    """the walk up: from (-5.2, z 1.4) to just in front of the moss (u 0..1)"""
    x = -5.2 + (0.62 - -5.2) * u; z = 1.6 - 0.75 * u + 0.25 * math.sin(u * PI)
    return np.array([x, hill_y(x, z), z])
def tree():
    Q = []; b = TREE
    Q += hd.limb(tuple(b - np.array([0, 0.1, 0])), tuple(b + np.array([0.05, 1.5, 0.0])), 0.26, 0.15, BARK, n=8, m=3)
    for k, (d, l, r0) in enumerate((((0.9, 0.9, 0.2), 1.3, 0.11), ((-0.8, 1.0, 0.3), 1.2, 0.1), ((0.2, 1.0, -0.9), 1.1, 0.09), ((-0.2, 0.8, 0.9), 1.0, 0.09), ((0.0, 1.0, 0.0), 0.9, 0.1))):
        a = b + np.array([0.04, 1.35, 0.0]); e = a + hd.nz(np.array(d)) * l
        Q += hd.limb(tuple(a), tuple(e), r0, r0 * 0.45, BARK, n=6, m=2)
    for k in range(6):
        a = k * PI / 3 + 0.3; Q += hd.limb(tuple(b + np.array([0, 0.25, 0])), tuple(np.array([0.7 * math.cos(a), hill_y(0.7 * math.cos(a), 0.7 * math.sin(a)) - 0.03, 0.7 * math.sin(a)])), 0.11, 0.035, BARK, n=5, m=1)
    for f in Q: f['mat'] = 'bark'
    rng = np.random.default_rng(7)
    for k in range(16):
        a = rng.uniform(0, 2 * PI); rr = rng.uniform(0.2, 1.5); y = rng.uniform(2.0, 3.1) - 0.25 * rr
        c = b + np.array([rr * math.cos(a), y, rr * math.sin(a)]); r = rng.uniform(0.45, 0.75); base = LEAVES[k % 5]
        L = hd.ellip(c, hd.Ry(k * 0.7), (r, r * 0.78, r), 8, 5, base,
                     colfn=lambda i, j, cl, base=base, r=r: hd.mix(hd.shade(base, 0.72), hd.mix(base, (255, 220, 120), 0.35), max(0.0, min(1.0, 0.5 + cl[1] / r))))
        for f in L: f['mat'] = 'grass'
        Q += L
    return Q
def static():
    Q = []
    def gcol(i, j, x, z, y):
        nn = 0.5 + 0.25 * math.sin(x * 0.9 + z * 0.4) + 0.25 * math.sin(z * 1.3 - x * 0.5 + 1.7)
        base = hd.shade(hd.mix(GR[3], GR[2], nn), 0.97 + 0.06 * (((i * 7 + j * 13) % 5) / 4.0))
        if (x - MOSS[0]) ** 2 + (z - MOSS[2]) ** 2 < 0.5: base = hd.mix(MOSS_C, base, 0.25)
        return base
    Q += kit.terrain(hill_y, -14, 14, -12, 12, 0.7, gcol, 'grass')
    Q += kit.terrain(lambda x, z: 0.0, -60, 60, -60, -12, 6.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: 0.0, -60, 60, 12, 60, 6.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: 0.0, -60, -14, -12, 12, 6.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    Q += kit.terrain(lambda x, z: 0.0, 14, 60, -12, 12, 6.0, lambda i, j, x, z, y: GR[(i + j) % 4], 'grass')
    # the moss bed: a soft green mound under the tree + small tufts
    m = MOSS; Q += [dict(f, mat='grass') for f in hd.ellip(m + np.array([0, -0.03, 0]), hd.Ry(0.5), (0.42, 0.07, 0.3), 9, 3, MOSS_C, v1=PI / 2)]
    Q += tree()
    # layered horizon hills (purple, flat colour, far) - silhouettes against the sunset
    for k, (dist, h, col) in enumerate(((34, 4.5, (150, 92, 120)), (46, 6.5, (118, 76, 116)), (58, 8.0, (92, 62, 108)))):
        n = 24
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            h0 = h * (0.55 + 0.45 * math.sin(a0 * 3 + k * 1.7) ** 2); h1 = h * (0.55 + 0.45 * math.sin(a1 * 3 + k * 1.7) ** 2)
            p0 = np.array([dist * math.cos(a0), 0, dist * math.sin(a0)]); p1 = np.array([dist * math.cos(a1), 0, dist * math.sin(a1)])
            Q.append(q([p0 - np.array([0, 1, 0]), p1 - np.array([0, 1, 0]), p1 + np.array([0, h1, 0]), p0 + np.array([0, h0, 0])], col, emit=True))
    return Q
_SKY = None; _STARS = None
def dynamic(t, dusk=0.0):
    global _SKY, _STARS
    if _SKY is None:
        _SKY = kit.sky_dome((0, 0, 0), 80.0, SKY, 20, drop=4.0)
        rng = np.random.default_rng(3); _STARS = []
        for k in range(90):
            a = rng.uniform(0, 2 * PI); el = rng.uniform(0.18, 1.35); d = np.array([math.cos(el) * math.cos(a), math.sin(el), math.cos(el) * math.sin(a)])
            _STARS.append((d * 74.0 - np.array([0, 4.0, 0]), rng.uniform(0.25, 0.7), rng.uniform(0, 6)))
    k = 1.0 - 0.72 * dusk
    Q = [dict(f, col=tuple(int(c * k) for c in f['col'])) for f in _SKY]
    sun_k = max(0.0, 1.0 - 1.4 * dusk); sy = SUN[1] - 9.0 * dusk
    if sun_k > 0:
        Q += kit.disc(np.array([SUN[0], sy, SUN[2]]), 4.0, 14, hd.mix((255, 120, 60), (255, 236, 170), sun_k), 'x')
    if dusk > 0.25:
        a = min(1.0, (dusk - 0.25) / 0.5)
        for p, s, ph in _STARS:
            tw = 0.6 + 0.4 * math.sin(t * 2.2 + ph); b = int(255 * a * tw)
            if b < 30: continue
            Q.append(q([p + (-s, 0, 0), p + (0, s, 0), p + (s, 0, 0), p + (0, -s, 0)], (b, b, int(min(255, b * 1.05))), emit=True))
    # falling leaves: tumble down from the crown and drift with the breeze (+x)
    for i in range(26):
        u = (t * 0.09 + i * 0.173) % 1.0; n_ = math.floor(t * 0.09 + i * 0.173)
        a = (i * 2.399 + n_ * 1.3) % (2 * PI); rr = 0.3 + 1.4 * ((i * 0.37 + n_ * 0.21) % 1)
        x = TREE[0] + rr * math.cos(a) + 1.6 * u + 0.15 * math.sin(t * 1.3 + i); z = TREE[2] + rr * math.sin(a) + 0.12 * math.cos(t * 1.1 + i)
        y = TREE[1] + 2.6 - 2.8 * u
        gy = hill_y(x, z)
        if y < gy + 0.01: y = gy + 0.01
        sp = t * 3.0 + i; s = 0.04; col = LEAVES[i % 5]
        d1 = np.array([math.cos(sp), 0.4 * math.sin(sp * 1.3), math.sin(sp)]) * s; d2 = np.array([-math.sin(sp) * 0.6, math.cos(sp * 0.7), math.cos(sp) * 0.6]) * s * 0.6
        p = np.array([x, y, z]); Q.append(q([p - d1, p + d2, p + d1, p - d2], col))
    return Q
def lights(t, dusk=0.0):
    sk = max(0.0, 1.0 - 1.3 * dusk)
    return [(tuple(SUN), (255, 150, 80), 260.0 * sk + 1e-3), ((-20.0, 30.0, -10.0), hd.mix((170, 120, 170), (80, 90, 170), dusk), 30.0 + 10 * dusk),
            ((0.0, 2.5, 3.0), (255, 190, 140), 0.4 * sk)]
DECALS = []
FOG = FOG0; AMBIENT = AMBIENT_AT(0.0)
CAMS = {'16x9': dict(wide=shot((-1.5, 1.6, 7.0), (-1.0, 1.1, 0.0), 70), tree=shot((2.4, 2.0, 2.6), (0.4, 1.9, 0.3), 60),
                     moss=shot((1.6, 1.85, 1.4), (0.6, 1.62, 0.42), 46)),
        '9x16': dict(hook=shot((2.0, 2.0, 2.2), (0.5, 1.8, 0.4), 52))}
