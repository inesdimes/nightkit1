"""IRON COOKING POT + comic sound rings (Insert Disc 2, 21 Dec 2026; first used by examples/stealth_crouch_18s.py).
A big black-iron cauldron-style cooking pot (two loop handles, a rim, three stubby feet) that can tumble, and the bright yellow
cartoon "sound rings" that burst off it when it clangs (the stealth game's noise made visible).
    from assets.iron_pot import iron_pot, sound_rings
    Q = iron_pot(c, R=np.eye(3), s=1.0)        # c = the pot's base centre, R = its rotation (tumbling)
    Q = sound_rings(t, t0, c, life=0.5)        # yellow concentric rings facing the lens (pass the camera position)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
IRON = (58, 58, 66); IRON_L = (92, 94, 104); IRON_D = (36, 36, 44); RING = (255, 226, 60)

def iron_pot(c, R=None, s=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    prof = [(0.12 * s, 0.04 * s), (0.24 * s, 0.1 * s), (0.27 * s, 0.22 * s), (0.25 * s, 0.34 * s), (0.22 * s, 0.38 * s)]
    Q = hd.lathe(c, R, prof, 12, IRON, colfn=lambda i, j: IRON_L if j == 2 and i % 3 == 0 else IRON, cap0=True, cap1=False)
    Q += hd.lathe(c + R @ np.array([0, 0.37 * s, 0]), R, [(0.235 * s, 0.0), (0.25 * s, 0.03 * s)], 12, IRON_D, cap0=False, cap1=False)       # rim
    Q += hd.lathe(c + R @ np.array([0, 0.33 * s, 0]), R, [(0.0, 0.0), (0.21 * s, 0.0)], 12, (20, 20, 26), cap0=False, cap1=False)            # dark inside
    for sx in (-1, 1):                                                                   # loop handles
        a = c + R @ np.array([sx * 0.25 * s, 0.33 * s, 0]); b = c + R @ np.array([sx * 0.34 * s, 0.4 * s, 0])
        Q += hd.limb(tuple(a), tuple(b), 0.018 * s, 0.018 * s, IRON_D, n=4, m=1) + hd.limb(tuple(b), tuple(c + R @ np.array([sx * 0.26 * s, 0.25 * s, 0])), 0.018 * s, 0.018 * s, IRON_D, n=4, m=1)
    for k in range(3):                                                                   # stubby feet
        a = 2 * PI * k / 3; p = c + R @ np.array([0.15 * s * math.cos(a), 0.05 * s, 0.15 * s * math.sin(a)])
        Q += hd.limb(tuple(p), tuple(p + R @ np.array([0, -0.05 * s, 0])), 0.025 * s, 0.02 * s, IRON_D, n=4, m=1)
    return tag([f for f in Q if f], 'metal')
def sound_rings(t, t0, c, cam, life=0.5, n_rings=3, r0=0.15, r1=0.75, col=RING):
    """flat yellow rings facing the camera, growing + fading (emissive)"""
    if not (t0 <= t < t0 + life + 0.2 * n_rings): return []
    c = np.asarray(c, float); fwd = np.asarray(cam, float) - c; fwd /= np.linalg.norm(fwd) + 1e-9
    up = np.array([0, 1.0, 0]); rt = np.cross(up, fwd); rt /= np.linalg.norm(rt) + 1e-9; up = np.cross(fwd, rt); Q = []
    for k in range(n_rings):
        u = (t - t0 - 0.12 * k) / life
        if not (0 <= u < 1): continue
        r = r0 + (r1 - r0) * u; w = 0.035 * (1 - u) + 0.012; m = 14
        for i in range(m):
            a0, a1 = 2 * PI * i / m, 2 * PI * (i + 1) / m
            if i % 3 == 2: continue                                                     # broken comic rings
            P = [c + (rt * math.cos(a) + up * math.sin(a)) * rr for a, rr in ((a0, r), (a1, r), (a1, r + w), (a0, r + w))]
            f = hd.face([tuple(p) for p in P], col)
            if f: f['emit'] = True; Q.append(f)
    return Q
