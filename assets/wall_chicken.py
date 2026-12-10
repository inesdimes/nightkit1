"""WALL CHICKEN - the whole roast chicken RPG heroes find inside walls (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 1).
    from assets.wall_chicken import roast_chicken, steam, brick, trowel
    roast_chicken(c, R=None, s=1.0)        # golden roast chicken lying breast up, legs to local +z; c = its centre
    steam(t, c, k=1.0)                     # 3 rising wisps (emissive, cheap)
    brick(c, R, s=1.0, col=None)           # one brick (0.24 x 0.09 x 0.12 m at s=1)
    trowel(grip, d, up)                    # mason's trowel held at grip, blade along d"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
SKIN = (196, 116, 52); SKIN_D = (150, 80, 36); SKIN_L = (226, 156, 76); BONE = (238, 228, 200)
BRICK = (150, 66, 48); BRICK_D = (118, 52, 38); MORTAR = (170, 160, 146)
def roast_chicken(c, R=None, s=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float); L = lambda p: c + R @ (np.asarray(p, float) * s)
    Q = hd.ellip(L((0, 0, 0)), R, (0.16 * s, 0.11 * s, 0.2 * s), 12, 6, SKIN, colfn=lambda i, j, cl: SKIN_L if i < 2 else (SKIN_D if i > 4 else SKIN))
    for sd in (1, -1):
        Q += hd.limb(L((sd * 0.09, 0.0, 0.1)), L((sd * 0.13, 0.06, 0.27)), 0.07 * s, 0.045 * s, SKIN, n=8, m=2)          # drumstick
        Q += hd.limb(L((sd * 0.13, 0.06, 0.27)), L((sd * 0.14, 0.08, 0.33)), 0.018 * s, 0.018 * s, BONE, n=6, m=1)       # the bone end
        Q += hd.ellip(L((sd * 0.14, 0.085, 0.345)), R, (0.026 * s, 0.022 * s, 0.022 * s), 6, 3, BONE)
        Q += hd.ellip(L((sd * 0.15, 0.02, -0.06)), R @ hd.Rz(sd * 0.5), (0.05 * s, 0.03 * s, 0.08 * s), 8, 4, SKIN_D)   # wing
    tag(Q, 'skin'); return Q
def steam(t, c, k=1.0):
    Q = []; c = np.asarray(c, float)
    for i in range(3):
        u = ((t * 0.55 + i / 3) % 1.0); p = c + np.array([0.06 * math.sin(t * 2 + i * 2.1) + (i - 1) * 0.05, 0.08 + u * 0.45, 0.03 * math.cos(t * 1.7 + i)])
        w = 0.035 * (0.6 + u) * k; col = tuple(int(255 - 60 * u) for _ in range(3))
        if u > 0.85: continue
        for a in (0, PI / 2):
            d = np.array([math.cos(a), 0, math.sin(a)]) * w
            q = hd.face([p - d, p + np.array([0, w * 1.3, 0]), p + d, p - np.array([0, w * 1.3, 0])], col, emit=True)
            if q: q['wind'] = None; Q.append(q)
    return Q
def brick(c, R, s=1.0, col=None):
    Q = hd.bx(c, R, (0.12 * s, 0.045 * s, 0.06 * s), col or BRICK); tag(Q, 'stone'); return Q
def trowel(grip, d, up):
    g = np.asarray(grip, float); d = hd.nz(d); up = hd.nz(np.asarray(up, float) - d * float(np.dot(up, d))); sd = np.cross(d, up)
    Q = hd.limb(tuple(g - d * 0.05), tuple(g + d * 0.07), 0.016, 0.014, (120, 80, 50), n=6, m=1)
    b0 = g + d * 0.1
    q = hd.face([b0 - sd * 0.05, b0 + sd * 0.05, b0 + d * 0.16], (186, 190, 198), closed=False)
    Q += [x for x in (q, hd.face([b0 + d * 0.16, b0 + sd * 0.05, b0 - sd * 0.05], (160, 164, 172), closed=False)) if x]
    for x in Q: x['mat'] = 'metal' if x['col'][0] > 150 else 'wood'
    return Q
