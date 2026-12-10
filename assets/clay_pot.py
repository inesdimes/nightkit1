"""CLAY POT - breakable dungeon pot, whole or in shards (Insert Disc 2, 10 Dec 2026; first used by Dungeon Night Shift act 1).
    from assets.clay_pot import clay_pot, pot_shards, HEIGHT
    clay_pot(c, s=1.0, yaw=0.0)                      # the whole pot standing at c (c = floor point under it)
    pot_shards(c, s, u, seed=0, yaw=0.0)             # 18 shards: u = per-shard list (or one float) of 0 = lying scattered round c, 1 = glued in place
The shards are the pot's own faces grouped by 6 sectors x 3 bands, so a glued pot is exactly the whole pot (plus thin glue seams)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
CLAY = (186, 98, 58); CLAY_D = (140, 68, 40); BAND = (226, 196, 120); GLUE = (236, 232, 210)
HEIGHT = 0.5
_PROF = [(0.0, 0.0), (0.14, 0.0), (0.2, 0.07), (0.235, 0.2), (0.22, 0.3), (0.16, 0.39), (0.105, 0.43), (0.125, 0.47), (0.115, 0.5)]
def _col(i, j):
    return BAND if i == 3 else (CLAY_D if (i in (0, 6) or j % 4 == 0) else CLAY)
def clay_pot(c, s=1.0, yaw=0.0):
    c = np.asarray(c, float); prof = [(r * s, y * s) for r, y in _PROF]
    Q = hd.lathe(c, hd.Ry(yaw), prof, 12, CLAY, colfn=lambda i, j: _col(i, j), cap1=False)
    Q += hd.ellip(c + np.array([0, 0.49 * s, 0]), np.eye(3), (0.1 * s, 0.012 * s, 0.1 * s), 10, 2, (40, 22, 16))       # the dark mouth
    return tag(Q, 'dirt')
_SH = {}
def _shards(s):
    if s in _SH: return _SH[s]
    Q = clay_pot((0, 0, 0), s); groups = {}
    for q in Q:
        x, y, z = q['c']; a = (math.atan2(x, z) + PI) / (2 * PI); band = 0 if y < 0.17 * s else (1 if y < 0.33 * s else 2)
        groups.setdefault((band, int(a * 6) % 6), []).append(q)
    out = []
    for k in sorted(groups):
        G = groups[k]; cen = np.mean([q['c'] for q in G], axis=0); out.append((G, cen))
    _SH[s] = out; return out
def _scatter(i, seed, s):
    r = np.random.default_rng(seed * 31 + i); a = r.uniform(0, 2 * PI); d = r.uniform(0.25, 0.75) * s / 0.9
    R = hd.Ry(r.uniform(0, 2 * PI)) @ hd.Rx(r.choice([-1, 1]) * PI / 2 * r.uniform(0.7, 1.0))
    return np.array([math.sin(a) * d, 0.03 * s, math.cos(a) * d]), R
def pot_shards(c, s, u, seed=0, yaw=0.0, glue=True, away=None):
    """away = unit vector (world xz): shards never lie on the opposite side (e.g. under the one who glues them)"""
    c = np.asarray(c, float); sh = _shards(s); us = [u] * len(sh) if np.isscalar(u) else list(u); Ry = hd.Ry(yaw); Q = []
    for i, (G, cen) in enumerate(sh):
        k = min(1.0, max(0.0, us[i])); k = k * k * (3 - 2 * k)
        p0, R0 = _scatter(i, seed, s)
        if away is not None and float(p0 @ away) < 0.1: p0 = p0 - 2 * float(p0 @ away) * np.asarray(away, float) + np.asarray(away, float) * 0.15
        lift = 0.25 * s * math.sin(PI * k)                                  # the shard hops up into place
        pos = p0 * (1 - k) + cen * k + np.array([0, lift, 0]); R = R0 if k <= 0 else (np.eye(3) if k >= 1 else _rlerp(R0, k))
        for q in G:
            pts = [tuple(c + Ry @ (pos + R @ (np.array(p) - cen))) for p in q['p']]
            nq = dict(q); nq['p'] = pts; hd_refresh(nq); Q.append(nq)
        if glue and k >= 1 and i % 2 == 0:                                   # a pale glue seam on the joint
            a = (i % 6 + 0.5) / 6 * 2 * PI - PI; y = cen[1]; r_ = 0.236 * s
            p = c + Ry @ np.array([math.sin(a) * r_ * 1.01, y, math.cos(a) * r_ * 1.01]); n_ = Ry @ np.array([math.sin(a), 0, math.cos(a)])
            Q += hd.decal(tuple(p), tuple(n_), (0, 1, 0), 0.008 * s / 0.9, 0.06 * s / 0.9, GLUE, lift=0.004) if hasattr(hd, 'decal') else []
    return Q
def _rlerp(R0, k):
    """rotation part-way from R0 to identity (axis-angle)"""
    from math import acos
    ang = acos(max(-1.0, min(1.0, (np.trace(R0) - 1) / 2)))
    if ang < 1e-6: return np.eye(3)
    ax = np.array([R0[2, 1] - R0[1, 2], R0[0, 2] - R0[2, 0], R0[1, 0] - R0[0, 1]]) / (2 * math.sin(ang) + 1e-9)
    a = ang * (1 - k); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * (K @ K)
def hd_refresh(q):
    P = np.asarray(q['p'], float); n = np.cross(P[1] - P[0], P[2] - P[0]); q['n'] = n / (np.linalg.norm(n) + 1e-9); q['c'] = P.mean(0)
    if q.get('inside') is not None: q.pop('inside', None)
    return q
