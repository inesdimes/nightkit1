"""COZY CAMPFIRE (Insert Disc 2, 21 Dec 2026; first used by examples/fall_damage_crisis.py).
A tiny, warm, harmless-looking campfire: a ring of 7 stones, three crossed logs, a small flickering flame and a few soft embers; can be
stamped out into a puff of black ash (POOF) and re-lit.
    from assets.cozy_campfire import campfire, campfire_light, ash_puff
    Q = campfire(c, t, k=1.0)            # k = flame size (0 = out)
    L = campfire_light(c, t, k)          # [(pos, colour, intensity)]
    Q = ash_puff(t, t0, c)               # the comic black ash cloud"""
import math
import numpy as np
from nightkit import hd, fx
from nightkit.textures import tag

PI = math.pi
STONE = (126, 116, 112); STONE_D = (100, 92, 90); LOG = (100, 64, 38); LOG_E = (70, 42, 26); COAL = (255, 110, 30)

def campfire(c, t=0.0, k=1.0, s=1.0):
    c = np.asarray(c, float); Q = []
    for i in range(7):                                                                    # stone ring
        a = 2 * PI * i / 7 + 0.2; p = c + np.array([0.24 * s * math.cos(a), 0.04 * s, 0.24 * s * math.sin(a)])
        Q += hd.ellip(p, hd.Ry(a), (0.07 * s, 0.05 * s, 0.06 * s), 6, 3, STONE if i % 2 else STONE_D)
    for i in range(3):                                                                    # crossed logs
        a = 2 * PI * i / 3; d = np.array([math.cos(a), 0, math.sin(a)])
        Q += hd.limb(tuple(c + d * 0.17 * s + np.array([0, 0.03 * s, 0])), tuple(c - d * 0.05 * s + np.array([0, 0.12 * s, 0])), 0.035 * s, 0.03 * s, LOG, n=5, m=1)
    Q = tag([f for f in Q if f], 'wood')
    Q += hd.ellip(c + np.array([0, 0.02 * s, 0]), np.eye(3), (0.12 * s, 0.02 * s, 0.12 * s), 7, 2, COAL)
    for f in Q[-14:]: f['emit'] = True
    if k > 0.02:
        Q += fx.flames(t, c + np.array([0, 0.08 * s, 0]), w=0.16 * s, k=k, n=4, h=0.3 * s * k, seed=33)
        Q += fx.embers(t, c + np.array([0, 0.1 * s, 0]), box=(0.25, 0.7, 0.25), n=5, period=1.6, seed=8)
    return Q
def campfire_light(c, t, k=1.0):
    if k <= 0.02: return []
    c = np.asarray(c, float); f = 0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 6.1 + 1)
    return [(tuple(c + np.array([0, 0.4, 0])), (255, 150, 70), 1.1 * k * f)]
def ash_puff(t, t0, c, life=0.7, n=16, r=0.6, seed=3):
    """a black / dark grey cartoon smoke ball that pops out and drifts up"""
    if not (t0 <= t < t0 + life): return []
    u = (t - t0) / life; rng = np.random.default_rng(seed); Q = []; c = np.asarray(c, float)
    for k in range(n):
        v = rng.normal(0, 1, 3); v[1] = abs(v[1]) * 0.6 + 0.4; v /= np.linalg.norm(v) + 1e-9
        p = c + v * r * (1 - (1 - u) ** 2) + np.array([0, 0.4 * u, 0]); s = (0.12 + 0.1 * rng.random()) * (1 - 0.5 * u)
        col = (30, 28, 30) if k % 3 else (70, 66, 66)
        Q += hd.ellip(p, np.eye(3), (s, s, s), 6, 3, col)
    return Q
