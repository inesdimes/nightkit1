"""MOLDY APPLE - a half-eaten, greenish-brown rotten floor apple (Insert Disc 2, 10 Dec 2026; first used by examples/potion_hoarder.py).
    from assets.moldy_apple import moldy_apple
    faces = moldy_apple(centre, R, s=1.0, bite=0.0)   # bite 0 = found half-eaten (one big notch), 1 = after one more bite (mostly core)
Local frame: +y = stem, the bitten side faces local +z. ~60 faces. Skin is tagged 'skin' (fine grain), mould spots untagged."""
import math
import numpy as np
from nightkit.engine import quad

PI = math.pi
SKIN = (104, 150, 54); SKIN_D = (82, 112, 42); ROT = (104, 72, 38); MOLD = (176, 226, 150); FLESH = (206, 184, 122); FLESH_D = (170, 132, 74)
STEM = (70, 48, 30)
R0 = 0.06
def moldy_apple(c, R=None, s=1.0, bite=0.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    W = lambda p: tuple(c + R @ (np.asarray(p, float) * s))
    nu, nv = 10, 7
    cut = 0.018 - 0.05 * bite                                          # the bite plane z = cut (local): everything in front of it is gone
    cut2 = None if bite < 0.5 else 0.0                                 # second bite on the other side (-z) -> a core
    def P(i, j):
        a = 2 * PI * i / nu; v = PI * j / nv
        rr = R0 * math.sin(v) * (1.0 - 0.18 * math.cos(v) ** 8); y = R0 * 0.95 * math.cos(v) - 0.012 * (math.cos(v) > 0.9)
        p = np.array([rr * math.cos(a), y, rr * math.sin(a)])
        if p[2] > cut: p[2] = cut + (p[2] - cut) * 0.0                  # flatten onto the bite plane
        if cut2 is not None and p[2] < -cut2 - 0.02 * bite: p[2] = -cut2 - 0.02 * bite
        return p
    Q = []
    for j in range(nv):
        for i in range(nu):
            a, b, cc, d = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)
            pts = [a, d, cc, b]
            zc = np.mean([p[2] for p in pts])
            flat = abs(zc - cut) < 0.003 or (cut2 is not None and abs(zc + cut2 + 0.02 * bite) < 0.003)
            if flat: col, mat = (FLESH if (i + j) % 3 else FLESH_D), None
            else:
                col = SKIN if (i + j) % 2 else SKIN_D
                if (i * 3 + j) % 7 == 0: col = ROT
                mat = 'skin'
                if (i * 5 + j * 2) % 9 == 0: col, mat = MOLD, None
            pp = [W(p) for p in pts]
            if np.linalg.norm(np.subtract(pp[0], pp[1])) < 1e-9: pp = pp[1:]
            elif np.linalg.norm(np.subtract(pp[2], pp[3])) < 1e-9: pp = pp[:3]
            if len(pp) < 3: continue
            q = quad(pp, col); q['wind'] = None
            if mat: q['mat'] = mat
            Q.append(q)
    # stem
    t0 = np.array([0, R0 * 0.85, 0]); t1 = np.array([0.012, R0 * 1.35, -0.006])
    for k in range(3):
        a = 2 * PI * k / 3; o = np.array([math.cos(a), 0, math.sin(a)]) * 0.005; o2 = np.array([math.cos(a + 2 * PI / 3), 0, math.sin(a + 2 * PI / 3)]) * 0.005
        q = quad([W(t0 + o), W(t1 + o), W(t1 + o2), W(t0 + o2)], STEM); q['wind'] = None; Q.append(q)
    return Q
