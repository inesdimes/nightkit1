"""STEALTH BUSH - knee-high round hiding bush (Insert Disc 2, 10 Dec 2026; scenes/moonlit_courtyard).
0.6 m tall, ~1.1 m wide: a crouching HD figure fits behind it with the helmet just showing (the stealth-game joke).
    from assets.stealth_bush import stealth_bush
    stealth_bush(c, s=1.0, t=0.0, rustle=0.0, seed=0)   # c = floor centre; rustle 0..1 = it shakes (someone inside moves)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
LEAF = (46, 92, 52); LEAF_D = (32, 66, 40); LEAF_L = (66, 120, 64); TWIG = (70, 52, 36)
def _hs(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def stealth_bush(c, s=1.0, t=0.0, rustle=0.0, seed=0):
    c = np.asarray(c, float); Q = []
    lobes = [(0.0, 0.34, 0.0, 0.42), (-0.36, 0.26, 0.08, 0.3), (0.36, 0.27, -0.05, 0.32), (0.1, 0.3, 0.3, 0.28), (-0.12, 0.28, -0.3, 0.3), (0.02, 0.5, 0.02, 0.26)]
    for k, (x, y, z, r) in enumerate(lobes):
        j = rustle * 0.03 * math.sin(t * 31 + k * 1.7) * s; rr = r * s * (0.95 + 0.1 * _hs(k, seed))
        p = c + np.array([x * s + j, y * s, z * s])
        col = (LEAF, LEAF_D, LEAF_L)[(k + seed) % 3]
        Q += hd.ellip(p, hd.Ry(_hs(k, seed + 3) * PI), (rr, rr * 0.82, rr), 7, 4, col,
                      colfn=lambda i, jj, cl, col=col: hd.shade(col, 1.14) if i == 0 else (col if (i + jj) % 3 else hd.shade(col, 0.86)))
    tag(Q, 'pine')
    for k in range(3):                                                                    # twigs poking out at the base
        a = 2 * PI * (k / 3 + _hs(k, seed + 7) * 0.2)
        Q += tag(hd.limb(tuple(c + np.array([0, 0.05 * s, 0])), tuple(c + np.array([0.5 * s * math.cos(a), 0.12 * s, 0.5 * s * math.sin(a)])), 0.012 * s, 0.006 * s, TWIG, n=4, m=1), 'bark')
    return Q
