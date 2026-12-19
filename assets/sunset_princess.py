"""THE SORROWFUL PRINCESS (Insert Disc 2, 18 Dec 2026; character_helmet's tragic cutscene): long golden hair, rose-and-lilac gown,
a small gold crown with ruby points, holding out a glowing turquoise amulet on a gold chain; pixel tears roll down her cheeks.
    from assets.sunset_princess import PRINCESS, princess, amulet, tears
    P = body.Performer(PRINCESS, ...).at(t); Q = princess(P, t)          # hd.human + crown + gown hem
    amulet(c, t, glow=1.0)                                               # the glowing amulet at world point c (+ a dangling chain)
    tears(P, t, k=1.0)                                                   # two drops sliding down the cheeks (emissive pale blue)"""
import math
import numpy as np
from nightkit import hd
from nightkit.engine import quad
from nightkit.textures import tag_nearest

PI = math.pi
PRINCESS = hd.spec(h=1.66, build=0.9, fem=1.0, skin=(240, 204, 178), hair=(236, 196, 96), hair_style='long', eye=(70, 110, 160), brow=(190, 150, 80),
                   tunic=(214, 120, 160), tunic2=(176, 96, 150), sleeves='long', skirt=0.96, pants=(176, 96, 150), boots=(150, 80, 120),
                   belt=(236, 200, 110), buckle=(240, 210, 120), cloak=(140, 100, 190), cloak_len=0.9, lip=(196, 100, 110))
REFS = [((214, 120, 160), 'cloth'), ((176, 96, 150), 'cloth'), ((140, 100, 190), 'cloth'), ((236, 200, 110), 'metal')]
def _q(pts, col, emit=False, mat=None):
    f = quad([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit); f['wind'] = None; f['mat'] = None if emit else mat; return f
def princess(P, t):
    Q = hd.human(PRINCESS, P); tag_nearest(Q, REFS, max_dist=30)
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); k = PRINCESS['h'] / 1.78
    gold = (236, 196, 80); ruby = (220, 40, 70)
    def L(x, y, z): return hc + RH @ np.array([x, y, z])
    n = 10; r = 0.082 * k; y0 = 0.1 * k                                               # the crown: a gold band with 5 points + rubies
    for i in range(n):
        a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        p0 = L(r * math.sin(a0), y0, r * math.cos(a0)); p1 = L(r * math.sin(a1), y0, r * math.cos(a1))
        Q.append(_q([p0, p1, p1 + RH @ np.array([0, 0.03, 0]), p0 + RH @ np.array([0, 0.03, 0])], gold, mat='metal'))
        Q.append(_q([p1, p0, p0 + RH @ np.array([0, 0.03, 0]), p1 + RH @ np.array([0, 0.03, 0])], hd.shade(gold, 0.7), mat='metal'))
        if i % 2 == 0:
            am = (a0 + a1) / 2; c = L(r * math.sin(am), y0 + 0.03, r * math.cos(am))
            Q.append(_q([c + RH @ np.array([-0.012 * math.cos(am), 0, 0.012 * math.sin(am)]), c + RH @ np.array([0.012 * math.cos(am), 0, -0.012 * math.sin(am)]),
                         c + RH @ np.array([0, 0.035, 0])], gold, mat='metal'))
            cc = L(r * 1.02 * math.sin(am), y0 + 0.015, r * 1.02 * math.cos(am)); s = 0.008
            Q.append(_q([cc + RH @ np.array([0, s, 0]), cc + RH @ np.array([s * math.cos(am), 0, -s * math.sin(am)]), cc + RH @ np.array([0, -s, 0]),
                         cc + RH @ np.array([-s * math.cos(am), 0, s * math.sin(am)])], ruby, emit=True))
    return Q
def amulet(c, t, glow=1.0, chain_to=None):
    c = np.asarray(c, float); Q = []; s = 0.055
    col = tuple(int(min(255, v * (0.6 + 0.4 * glow * (0.85 + 0.15 * math.sin(t * 6))))) for v in (120, 255, 236))
    P = [c + (0, s * 1.3, 0), c + (s, 0, 0), c + (0, -s * 1.3, 0), c + (-s, 0, 0)]
    for f in ((0, 1, 2, 3),): Q.append(_q([P[i] for i in f], col, emit=True)); Q.append(_q([P[i] for i in f[::-1]], col, emit=True))
    r = s * 1.25; n = 10
    for i in range(n):
        a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        Q.append(_q([c + (r * math.cos(a0), r * 1.2 * math.sin(a0), 0.003), c + (r * math.cos(a1), r * 1.2 * math.sin(a1), 0.003),
                     c + (r * 0.82 * math.cos(a1), r * 0.98 * math.sin(a1), 0.003), c + (r * 0.82 * math.cos(a0), r * 0.98 * math.sin(a0), 0.003)], (236, 196, 80), mat='metal'))
    if chain_to is not None:
        a = c + (0, s * 1.3, 0); b = np.asarray(chain_to, float)
        for k in range(6):
            u0, u1 = k / 6, (k + 1) / 6; p0 = a + (b - a) * u0 - np.array([0, 0.03 * math.sin(PI * u0), 0]); p1 = a + (b - a) * u1 - np.array([0, 0.03 * math.sin(PI * u1), 0])
            Q.append(_q([p0 + (0.004, 0, 0), p1 + (0.004, 0, 0), p1 - (0.004, 0, 0), p0 - (0.004, 0, 0)], (236, 196, 80), emit=True))
    return Q
def tears(P, t, k=1.0):
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); kk = PRINCESS['h'] / 1.78; Q = []
    if k <= 0: return Q
    for sd, ph in ((1, 0.0), (-1, 0.45)):
        u = ((t * 0.8 + ph) % 1.0); y = 0.0 - 0.07 * u; x = sd * (0.036 + 0.008 * u) * kk
        c = hc + RH @ np.array([x, y * kk, 0.096 * kk]); s = 0.012 * kk
        Q.append(_q([c + RH @ np.array([0, s * 1.6, 0]), c + RH @ np.array([s, 0, 0]), c + RH @ np.array([0, -s, 0]), c + RH @ np.array([-s, 0, 0])][::-1], (170, 230, 255), emit=True))
        c2 = hc + RH @ np.array([sd * 0.036 * kk, -0.002 * kk, 0.094 * kk])                                     # a wet line below the eye
        Q.append(_q([c2 + RH @ np.array([-0.005, 0, 0.002]), c2 + RH @ np.array([0.005, 0, 0.002]), c2 + RH @ np.array([0.005, -0.06 * kk, 0.002]), c2 + RH @ np.array([-0.005, -0.06 * kk, 0.002])][::-1],
                    (190, 236, 255), emit=True))
    return Q
