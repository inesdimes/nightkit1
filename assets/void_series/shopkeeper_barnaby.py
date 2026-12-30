"""BARNABY - the village shopkeeper of THE UNRENDERED VOID (Insert Disc 2, 30 Dec 2026): short, round, always annoyed; cream shirt, plum
trousers, a long brown leather apron with a coin pouch, a burgundy merchant's cap with a gold coin, moustache, big ROUND glasses.
    from assets.void_series.shopkeeper_barnaby import BARNABY, barnaby, broom
    Q = barnaby(P)                    # hd.human with the spec BARNABY (any body.Performer pose with a face)
    Q += broom(grip, d, up, s)        # held at grip, the bristles at the far end along d; ~1.35 m"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest
PI = math.pi; V = np.array
SHIRT = (238, 226, 196); PLUM = (92, 58, 86); APRON = (138, 84, 44); CAP = (134, 34, 48); GOLD = (246, 204, 84); TASH = (112, 70, 42); RIM = (58, 40, 30)
BARNABY = hd.spec(h=1.62, build=1.28, skin=(236, 188, 156), hair=(122, 78, 48), hair_style='short', eye=(74, 58, 44), brow=(100, 62, 38), tunic=SHIRT, tunic2=(214, 198, 164),
                  sleeves='long', skirt=0.22, pants=PLUM, boots=(64, 44, 34), belt=(78, 50, 30), buckle=(222, 184, 92), apron=APRON, collar=(214, 198, 164))
_REFS = [(SHIRT, 'cloth'), ((214, 198, 164), 'cloth'), (PLUM, 'cloth'), (APRON, 'leather'), ((64, 44, 34), 'leather'), ((78, 50, 30), 'leather')]
WOOD = (196, 146, 86); STRAW = (232, 196, 96); STRAW_D = (196, 154, 66)
def _ring(L, cx, cy, z, r, w, col, n=12):
    Q = []
    for i in range(n):
        a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n; P = [L(cx + q * math.cos(k), cy + q * math.sin(k), z) for q, k in ((r, a), (r, b), (r - w, b), (r - w, a))]; f = hd.face([tuple(p) for p in P], col)
        if f is not None: f['wind'] = None; f['mat'] = None; Q.append(f)
    return Q
def barnaby(P):
    P.setdefault('apron_wrap', 1.0); Q = hd.human(BARNABY, P); tag_nearest(Q, _REFS, max_dist=26); c, R = np.asarray(P['_chest'], float), P['_RW']; k = P.get('_hk', BARNABY['h'] / 1.78)
    Q += tag(hd.bx(c + R @ V((0, -0.115, 0.152)), R @ hd.Rx(0.03), (0.108, 0.180, 0.006), APRON), 'leather')                                              # the bib + two straps
    for s in (-1, 1): Q += tag(hd.bx(c + R @ V((s * 0.095, 0.085, 0.118)), R @ hd.Rx(-0.62), (0.017, 0.062, 0.006), hd.shade(APRON, 0.8)), 'leather')
    pel, RP = np.asarray(P['_pel'], float), P['_RP']; Q += tag(hd.ellip(pel + RP @ V((0.20, -0.05, 0.10)), RP, (0.055, 0.07, 0.045), 8, 5, (176, 118, 60)), 'leather')      # the coin pouch
    hc, RH = np.asarray(P['_head'], float), P['_RH']; L = lambda x, y, z: hc + RH @ (V((x, y, z), float) * k)
    Q += tag(hd.ellip(L(0, 0.066, -0.012), RH @ hd.Rx(-0.10), (0.112 * k, 0.082 * k, 0.122 * k), 14, 6, CAP, v1=0.56 * PI, closed=False), 'cloth')                         # cap: dome, band, coin
    Q += tag(hd.limb(L(0, 0.050, -0.010), L(0, 0.076, -0.012), 0.116 * k, 0.113 * k, hd.shade(CAP, 0.7), n=14, m=1, ref=RH @ V((0, 0, 1.0))), 'cloth')
    for f in hd.ellip(L(0, 0.078, 0.108), RH, (0.022 * k, 0.022 * k, 0.008 * k), 8, 4, GOLD): f['mat'] = None; Q.append(f)
    Z = hd._ZF.get((round(k, 3), 0.0)) or (next(iter(hd._ZF.values())) if hd._ZF else dict(eyeR=0.095 * k)); z = Z['eyeR'] / k + 0.018
    for s in (-1, 1): Q += _ring(L, s * 0.037, 0.010, z - 0.004 * (s != 0), 0.034, 0.0085, RIM); Q += hd.bx(L(s * 0.079, 0.016, 0.045), RH @ hd.Ry(s * 0.16), (0.003 * k, 0.004 * k, 0.046 * k), RIM)
    Q += hd.bx(L(0, 0.014, z), RH, (0.008 * k, 0.0035 * k, 0.003 * k), RIM)
    for s in (-1, 1): Q += hd.limb(L(s * 0.004, -0.036, 0.103), L(s * 0.046, -0.047, 0.087), 0.0125 * k, 0.004 * k, TASH, n=6, m=2)                                           # moustache
    return Q
def broom(grip, d, up=(0, 0, 1), s=1.0):
    g = V(grip, float); d = hd.nz(d); u = V(up, float); u = hd.nz(u - d * float(u @ d)); w = np.cross(d, u); a = g - d * 0.42 * s; b = g + d * 0.62 * s
    Q = tag(hd.limb(tuple(a), tuple(b), 0.017 * s, 0.017 * s, WOOD, n=7, m=2), 'wood') + tag(hd.limb(tuple(b - d * 0.03), tuple(b + d * 0.05), 0.030 * s, 0.052 * s, (150, 60, 44), n=8, m=1), 'cloth')
    for i in range(7):
        x = (i - 3) / 3; e = b + d * (0.36 - 0.03 * (i % 2)) * s + w * 0.155 * x * s; Q += tag(hd.limb(tuple(b + d * 0.03 + w * 0.035 * x), tuple(e), 0.024 * s, 0.031 * s, STRAW if i % 2 else STRAW_D, n=5, m=1, ref=tuple(u)), 'canvas')
    return Q
