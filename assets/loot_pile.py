"""LOOT PILE - the boss drop nobody wants (Insert Disc 2, 28 Dec 2026; unpicked_loot_story).
25 chunky low-poly items (swords, boots, shields, helms, potions) that burst out of a dead boss, land in fixed spots and glow with a rarity beam
(white / blue / gold). `grey` turns them into filtered [TRASH]: colours drain, beams go out.
    from assets.loot_pile import Loot, coin_q, beam_q
    L = Loot(origin, spots, t0)             # spots = [(kind, (x, z), yaw, rarity)]; every item flies from `origin` and lands ~0.7-1.2 s later
    Q = L.faces(t, grey=0..1, skip=())      # lying items + beams;  L.pos(i, t) -> world point;  L.tag_point(i) -> where its label hangs
    item_q(kind)                            # one item lying flat at the origin (cached; colour = its own)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi; V = np.array
RAR = dict(white=(236, 240, 246), blue=(86, 160, 255), gold=(255, 200, 70)); GREY = (104, 106, 112)
def _mix(a, b, u): return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
_C = {}
def item_q(kind):
    if kind in _C: return _C[kind]
    from assets.loot_folk import boot, LEATH
    Q = []; I = np.eye(3)
    if kind.startswith('sword'):
        col = dict(sword=(200, 208, 220), swordB=(96, 170, 255), swordR=(168, 116, 84))[kind]; L = 0.95
        prof = [(-0.062, 0.0), (0.062, 0.0), (0.056, L * 0.86), (0.0, L), (-0.056, L * 0.86)]; R = hd.Rx(PI / 2)       # lies flat, blade along +z
        from assets.loot_folk import _prism
        Q += _prism(V((0, 0.045, 0.0)), R, prof, 0.02, col, hd.shade(col, 0.82), 'metal')
        Q += tag(hd.bx((0, 0.045, -0.02), I, (0.16, 0.035, 0.03), (206, 164, 80)), 'metal') + tag(hd.limb((0, 0.045, -0.04), (0, 0.045, -0.22), 0.026, 0.026, (92, 56, 38), n=6, m=1), 'leather') + tag(hd.ellip((0, 0.045, -0.24), I, (0.038, 0.038, 0.038), 6, 4, (206, 164, 80)), 'metal')
        if kind == 'swordB':
            f = hd.face([(-0.012, 0.0675, 0.08), (0.012, 0.0675, 0.08), (0.01, 0.0675, L * 0.84), (-0.01, 0.0675, L * 0.84)], (206, 236, 255), emit=True); f['wind'] = None; f['mat'] = None; Q.append(f)
    elif kind == 'boot': Q += boot(V((0, 0.0, 0)), I, 1.05)
    elif kind == 'shield':
        for y0, y1, r0, r1, col, m in ((0.0, 0.05, 0.34, 0.32, (128, 126, 130), 'metal'), (0.05, 0.085, 0.29, 0.1, (170, 60, 50), 'wood')): Q += tag(hd.lathe((0, y0, 0), I, [(r0, 0.0), (r1, y1 - y0)], 12, col), m)
        Q += tag(hd.ellip((0, 0.09, 0), I, (0.075, 0.05, 0.075), 8, 4, (214, 176, 90)), 'metal')
    elif kind == 'helm':
        Q += tag(hd.ellip((0, 0.0, 0), I, (0.17, 0.27, 0.19), 12, 6, (150, 156, 168), v1=PI * 0.5), 'metal') + tag(hd.bx((0, 0.07, 0.175), I, (0.12, 0.022, 0.02), (24, 22, 28)), None) + tag(hd.bx((0, 0.2, 0), I, (0.016, 0.09, 0.17), (190, 60, 50)), 'cloth')
    elif kind.startswith('potion'):
        Q += hd.potion((0, 0, 0), None, liquid=dict(potion=(230, 50, 60), potionB=(70, 130, 250), potionG=(80, 220, 110))[kind], fill=0.85, glow=0.9, scale=2.6)
    _C[kind] = Q; return Q
def place(Q, R, t, tint=None, k=0.0, noemit=False):
    """copy of a face list, rotated + moved (fast: numpy over all points); tint = colour to blend to"""
    out = []; R = np.asarray(R, float); t = np.asarray(t, float); s2 = float(np.linalg.norm(R[:, 0]))
    for q in Q:
        d = dict(q); P = np.asarray(q['p'], float) @ R.T + t; d['p'] = [tuple(p) for p in P]; d['n'] = (R @ np.asarray(q['n'], float)) / s2; d['c'] = P.mean(0)
        if tint is not None and k > 0:
            lum = sum(q['col']) / 3 / 255; d['col'] = _mix(q['col'], tuple(int(c * (0.45 + 0.75 * lum)) for c in tint), k)
        if noemit: d['emit'] = False
        out.append(d)
    return out
def coin_q(p, R=None, r=0.075, col=(252, 206, 70), rim=(206, 150, 40)):
    R = np.eye(3) if R is None else R; return tag(hd.lathe(np.asarray(p, float), R, [(r, -0.012), (r, 0.012)], 9, col, colfn=lambda i, j: rim if j % 2 else col), None)
def beam_q(c, col, k, t, h=1.5, seed=0):
    """thin crossed light blades + a floor glow (rarity beam of a dropped item)"""
    if k <= 0.02: return []
    c = np.asarray(c, float); Q = []; hh = h * k; w = 0.02
    for j in range(2):
        a = seed + t * 0.7 + j * PI / 2; d = V((math.cos(a), 0, math.sin(a)))
        for w0, y1, cc in ((w * 1.8, hh, _mix(col, (20, 20, 30), 0.35)), (w * 0.8, hh * 0.86, _mix(col, (255, 255, 255), 0.45))):
            q = hd.face([c - d * w0, c + d * w0, c + d * w0 * 0.25 + V((0, y1, 0)), c - d * w0 * 0.25 + V((0, y1, 0))], cc, emit=True)
            if q: q['wind'] = None; q['mat'] = None; Q.append(q)
    q = hd.face([c + V((0.27 * k * math.cos(2 * PI * i / 9), 0.008, 0.27 * k * math.sin(2 * PI * i / 9))) for i in range(9)], _mix(col, (30, 30, 40), 0.5), emit=True)
    if q: q['wind'] = None; q['mat'] = None; Q.append(q)
    return Q
class Loot:
    def __init__(self, origin, spots, t0, seed=3):
        self.o = np.asarray(origin, float); self.s = spots; self.t0 = t0; r = np.random.default_rng(seed)
        self.d = [r.uniform(0.0, 0.32) for _ in spots]; self.L = [r.uniform(0.85, 1.25) for _ in spots]; self.h = [r.uniform(1.6, 3.2) for _ in spots]; self.sp = [r.uniform(5, 11) * (1 if r.random() < 0.5 else -1) for _ in spots]
    def land(self, i): return self.t0 + self.d[i] + self.L[i]
    def pos(self, i, t):
        kind, (x, z), yaw, rar = self.s[i]; u = (t - self.t0 - self.d[i]) / self.L[i]; g = V((x, 0.0, z))
        if u <= 0: return self.o.copy(), 0.0
        if u >= 1: b = t - self.land(i); return g + V((0, 0.12 * abs(math.sin(b * 11)) * math.exp(-b * 6), 0)), 1.0
        return self.o + (g - self.o) * u + V((0, 4 * self.h[i] * u * (1 - u), 0)), u
    def tag_point(self, i): x, z = self.s[i][1]; return V((x, 0.42, z))
    def faces(self, t, grey=0.0, skip=(), beams=1.0, near=None):
        Q = []
        for i, (kind, (x, z), yaw, rar) in enumerate(self.s):
            if i in skip or t < self.t0 + self.d[i]: continue
            p, u = self.pos(i, t); R = hd.Ry(yaw)
            if u < 1: a = self.sp[i] * (1 - u) * self.L[i]; R = R @ hd.Rx(a) @ hd.Rz(a * 0.6)
            Q += place(item_q(kind), R, p, GREY, 0.92 * grey, noemit=grey > 0.5)
            if u >= 1 and (near is None or math.hypot(near[0] - x, near[2] - z) > 2.6): Q += beam_q((x, 0.01, z), RAR[rar], beams * (1 - grey) * min(1.0, (t - self.land(i)) / 0.2), t, dict(white=1.0, blue=1.5, gold=2.4)[rar], seed=i)
        return Q
