"""IRON DAGGER PILE - a mound of ~400 rusty iron daggers nobody picked up (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 3).
    from assets.iron_dagger_pile import dagger_pile, dagger
    dagger_pile(c, r=1.3, h=1.1, n=150, seed=4)   # cached: a rusty heap (textured metal) with n low-poly daggers on its surface
    dagger(c, d, up, s=1.0)                       # one dagger (blade along d)
Only the daggers on the surface are modelled; the mound reads as 'hundreds' at 320x180."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
IRON = (128, 120, 116); IRON_D = (92, 82, 78); RUST = (150, 82, 50); RUST_D = (104, 56, 36); GRIP = (82, 54, 38); GUARD = (110, 100, 92)
def dagger(c, d, up, s=1.0, rust=0.0):
    c = np.asarray(c, float); d = hd.nz(d); up = hd.nz(np.asarray(up, float) - d * float(np.dot(up, d))); sd = np.cross(d, up)
    bc = hd.mix(IRON, RUST, rust); Q = []
    g0 = c + d * 0.02 * s; tip = g0 + d * 0.26 * s; w = 0.028 * s
    for sg in (1, -1):
        q = hd.face([g0 + sd * w * sg, tip, g0 - up * 0.004 * sg], bc if sg > 0 else hd.shade(bc, 0.8), closed=False)
        if q: q['wind'] = None; Q.append(q)
        q = hd.face([g0 - sd * w * sg, tip, g0 + up * 0.004 * sg], hd.shade(bc, 0.9), closed=False)
        if q: q['wind'] = None; Q.append(q)
    Q += hd.bx(g0, np.column_stack([sd, d, up]), (0.055 * s, 0.012 * s, 0.014 * s), GUARD)
    Q += hd.bx(c - d * 0.05 * s, np.column_stack([sd, d, up]), (0.014 * s, 0.05 * s, 0.014 * s), GRIP)
    for q in Q: q['mat'] = 'metal' if q['col'] != GRIP else 'leather'
    return Q
_CACHE = {}
def dagger_pile(c, r=1.3, h=1.1, n=150, seed=4):
    key = (tuple(np.round(c, 3)), r, h, n, seed)
    if key in _CACHE: return _CACHE[key]
    c = np.asarray(c, float); rng = np.random.default_rng(seed)
    Q = hd.lathe(c, np.eye(3), [(r * 1.05, 0.0), (r * 0.85, h * 0.3), (r * 0.5, h * 0.72), (r * 0.15, h * 0.95), (0.0, h)], 12, RUST_D,
                 colfn=lambda i, j: RUST_D if (i * 3 + j) % 5 else IRON_D, cap0=False)
    tag(Q, 'metal')
    for i in range(n):
        a = rng.uniform(0, 2 * PI); rr = r * math.sqrt(rng.uniform(0.0, 1.0)); y = h * max(0.0, 1 - (rr / r) ** 1.4)
        p = c + np.array([rr * math.cos(a), y + 0.02, rr * math.sin(a)])
        nrm = hd.nz(np.array([math.cos(a) * (rr / r) * 1.2, 1.0, math.sin(a) * (rr / r) * 1.2]))
        d = hd.nz(np.cross(nrm, [math.cos(a + 1.3), 0.3 * rng.uniform(-1, 1), math.sin(a + 1.3)]) + rng.normal(0, 0.4, 3) * 0.3)
        if rng.random() < 0.18: d = hd.nz(-nrm * 0.6 + d * 0.4 + np.array([0, 0.0, 0]))       # a few stick out point-first
        Q += dagger(p, d, nrm, 1.5, rust=rng.uniform(0.2, 0.9))
    for i in range(18):                                                        # 11 Dec: big bright silver blades that catch the light (reads as weapons from afar)
        a = i * 2.39996 + 0.3; rr = r * (0.25 + 0.6 * ((i * 0.618) % 1.0)); y = h * max(0.0, 1 - (rr / r) ** 1.4)
        p = c + np.array([rr * math.cos(a), y + 0.05, rr * math.sin(a)])
        d = hd.nz(np.array([math.cos(a) * 0.5, 0.75 + 0.2 * (i % 3), math.sin(a) * 0.5]))           # sticking up out of the heap
        up = hd.nz(np.cross(d, [math.sin(a), 0.0, -math.cos(a)]))
        Q += [dict(q, col=(220, 224, 232) if q['col'] != GRIP else (60, 40, 30)) for q in dagger(p, d, up, 2.3, rust=0.0)]
    _CACHE[key] = Q; return Q
