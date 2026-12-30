"""CLAY POT - breakable dungeon pot, whole or in shards (Insert Disc 2, 10 Dec 2026; first used by Dungeon Night Shift act 1).
    from assets.clay_pot import clay_pot, pot_shards, HEIGHT
    clay_pot(c, s=1.0, yaw=0.0)                      # the whole pot standing at c (c = floor point under it)
    pot_burst(c, s, tau, hit, ground, seed, tall)    # 30 Dec 2026 (npc_house_robbery): SMASHED at tau = 0: the shards fly off along `hit`, bounce once and stay
    clay_pot(..., tall=1.45) / rubble(c, s, seed)    # a taller urn / an already smashed pot lying on the floor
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
def clay_pot(c, s=1.0, yaw=0.0, tall=1.0):
    c = np.asarray(c, float); prof = [(r * s, y * s * tall) for r, y in _PROF]
    Q = hd.lathe(c, hd.Ry(yaw), prof, 12, CLAY, colfn=lambda i, j: _col(i, j), cap1=False)
    Q += hd.ellip(c + np.array([0, 0.49 * s * tall, 0]), np.eye(3), (0.1 * s, 0.012 * s, 0.1 * s), 10, 2, (40, 22, 16))       # the dark mouth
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
_BU = {}
def _burst_parts(s, tall):
    """8 sectors x 4 bands of the pot's own faces, each with a dark inner side -> ~30 low-poly shards"""
    key = (round(s, 3), round(tall, 3))
    if key not in _BU:
        G = {}
        for q in [f for f in clay_pot((0, 0, 0), s, tall=tall) if f['col'] != (40, 22, 16)]:
            x, y, z = q['c']; G.setdefault((min(3, int(y / (0.5 * s * tall) * 4)), int((math.atan2(x, z) + PI) / (2 * PI) * 8) % 8), []).append(q)
        _BU[key] = [(G[k], np.mean([q['c'] for q in G[k]], axis=0)) for k in sorted(G)]
    return _BU[key]
def pot_burst(c, s, tau, hit=(1.0, 0.0, 0.0), ground=None, seed=0, tall=1.0, power=1.0, zmax=None):
    """the pot broken by a blow along `hit` (world): every shard is ballistic, bounces once, then lies flat where it fell.
    ground(x, z) -> height of the surface there (default: the floor, 0); zmax = a wall the shards may not enter"""
    c = np.asarray(c, float); h = np.asarray(hit, float); Q = []; ground = ground or (lambda x, z: 0.0); tau = max(0.0, tau); g = 9.8
    for i, (G, cen) in enumerate(_burst_parts(s, tall)):
        r = np.random.default_rng(seed * 101 + i); out = np.array([cen[0], 0, cen[2]]); out = out / (np.linalg.norm(out) + 1e-6)
        v = (h * r.uniform(0.5, 1.7) + out * r.uniform(0.5, 1.5) + np.array([0, r.uniform(0.7, 2.6), 0])) * power; p0 = c + cen; ax = r.normal(0, 1, 3); ax /= np.linalg.norm(ax); w = r.uniform(5, 13)
        def pos(p, vel, u): return p + vel * u - np.array([0, 0.5 * g * u * u, 0])
        def land(p, vel):
            u = 0.0
            while u < 2.0:                                                      # first contact with the surface below (table top or floor)
                u += 0.01; q_ = pos(p, vel, u); y = ground(q_[0], q_[2]) + 0.02
                if q_[1] <= y and vel[1] - g * u < 0 and q_[1] > y - 0.12: return u
                if q_[1] <= 0.02: return u
            return u
        u1 = land(p0, v); p1 = pos(p0, v, u1); v2 = np.array([v[0] * 0.32, 1.0 * power * r.uniform(0.5, 1.0), v[2] * 0.32]); u2 = land(p1 + np.array([0, 0.012, 0]), v2)
        if tau < u1: p = pos(p0, v, tau); a = w * tau
        elif tau < u1 + u2: p = pos(p1 + np.array([0, 0.012, 0]), v2, tau - u1); a = w * u1 + 0.5 * w * (tau - u1)
        else: p = pos(p1 + np.array([0, 0.012, 0]), v2, u2); a = w * u1 + 0.5 * w * u2
        if zmax is not None: p[2] = min(p[2], zmax)
        p[1] = max(p[1], ground(p[0], p[2]) + 0.02 if tau >= u1 + u2 else 0.02)
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * (K @ K)
        flat = min(1.0, max(0.0, (tau - u1) / max(u2, 0.05)))                   # settles flat: its outward normal turns up or down
        if flat > 0:
            n = R @ out; tgt = np.array([0, 1.0 if n[1] >= 0 else -1.0, 0]); cr = np.cross(n, tgt); sn = np.linalg.norm(cr); an = math.atan2(sn, float(n @ tgt)) * flat
            if sn > 1e-6: k_ = cr / sn; K2 = np.array([[0, -k_[2], k_[1]], [k_[2], 0, -k_[0]], [-k_[1], k_[0], 0]]); R = (np.eye(3) + math.sin(an) * K2 + (1 - math.cos(an)) * (K2 @ K2)) @ R
        for q in G:
            nq = dict(q); nq['p'] = [tuple(p + R @ (np.array(v_) - cen)) for v_ in q['p']]; hd_refresh(nq); Q.append(nq)
            iq = dict(q); iq['p'] = [tuple(p + R @ (np.array(v_) - cen - 0.006 * out)) for v_ in q['p']][::-1]; iq['col'] = CLAY_D; hd_refresh(iq); Q.append(iq)
    return Q
def rubble(c, s=1.0, seed=0, tall=1.0, ground=None): return pot_burst(c, s, 9.0, (0.2, 0, 0.1), ground, seed, tall, 0.7)
