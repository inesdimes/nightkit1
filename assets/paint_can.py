"""PAINT CAN + SPRAY CAN + GLITTER JAR (Insert Disc 2, 28 Dec 2026; unpicked_loot_story: how a rusty dagger becomes 'legendary').
    paint_can(c, col, s=1.0, open_=True)   c = floor point, drips down the side     glitter_jar(c, col, s=1.0)
    spray_can(grip, up, col)               in a fist, nozzle at the top -> (faces, nozzle point)     spray(t, a, d, col, k)  cone of paint mist"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi; V = np.array; TIN = (176, 178, 184); TIN_D = (130, 132, 140)
def paint_can(c, col, s=1.0, open_=True):
    c = np.asarray(c, float); I = np.eye(3); r = 0.1 * s; h = 0.2 * s; Q = tag(hd.lathe(c, I, [(r, 0.0), (r, h * 0.28)], 10, TIN) + hd.lathe(c + V((0, h * 0.75, 0)), I, [(r, 0.0), (r * 1.06, h * 0.25)], 10, TIN_D, cap1=False), 'metal') + tag(hd.lathe(c + V((0, h * 0.28, 0)), I, [(r * 1.01, 0.0), (r * 1.01, h * 0.47)], 10, col, cap0=False, cap1=False), None)
    Q += tag(hd.lathe(c + V((0, h * (0.93 if open_ else 1.0), 0)), I, [(0.0, 0.0), (r * 0.98, 0.0)], 10, hd.shade(col, 1.12) if open_ else TIN, cap0=False, cap1=False), None)
    for k, L in ((0, 0.6), (1, 0.4), (4, 0.75)):
        a = -PI / 2 + 0.5 * k - 0.5; n = V((math.cos(a), 0, math.sin(a))); u = V((-n[2], 0, n[0])); p = c + n * r * 1.05; Q += [q for q in [hd.face([p + u * 0.014 * s + V((0, h, 0)), p - u * 0.014 * s + V((0, h, 0)), p - u * 0.01 * s + V((0, h * (1 - L), 0)), p + u * 0.01 * s + V((0, h * (1 - L), 0))], col)] if q and not q.update(wind=None, mat=None)]
    return Q
def glitter_jar(c, col, s=1.0):
    c = np.asarray(c, float); I = np.eye(3); Q = hd.lathe(c, I, [(0.065 * s, 0), (0.07 * s, 0.02 * s), (0.07 * s, 0.13 * s), (0.05 * s, 0.16 * s)], 9, col, colfn=lambda i, j: (255, 255, 255) if (i * 5 + j * 3) % 4 == 0 else col)
    for q in Q: q['emit'] = True
    return tag(Q, None) + tag(hd.lathe(c + V((0, 0.16 * s, 0)), I, [(0.056 * s, 0), (0.056 * s, 0.04 * s)], 9, (150, 100, 60)), 'wood')
def spray_can(g, up, col, s=1.0):
    g = np.asarray(g, float); up = hd.nz(up); a = g - up * 0.075 * s; b = g + up * 0.095 * s; Q = tag(hd.limb(a, b, 0.036 * s, 0.036 * s, col, n=8, m=2), None) + tag(hd.limb(a, a + up * 0.02 * s, 0.038 * s, 0.038 * s, TIN, n=8, m=1) + hd.limb(b, b + up * 0.025 * s, 0.03 * s, 0.014 * s, TIN, n=8, m=1), 'metal')
    n = b + up * 0.045 * s; Q += tag(hd.limb(b + up * 0.02 * s, n, 0.012 * s, 0.012 * s, (240, 240, 244), n=6, m=1), None); return Q, n
def spray(t, a, d, col, k=1.0, n=22, L=0.42):
    a = np.asarray(a, float); d = hd.nz(d); u, v = hd.frame_for(d, (0, 1, 0)); Q = []
    if k <= 0.02: return Q
    for i in range(n):
        w = (t * 3.4 + i * 0.618) % 1.0; an = i * 2.4; r = 0.11 * w * ((i * 0.37) % 1.0) ** 0.5; p = a + d * L * w + (u * math.cos(an) + v * math.sin(an)) * r; z = (0.008 + 0.02 * w) * k
        for e in (u, v):
            q = hd.face([p - e * z, p + V((0, z, 0)), p + e * z, p - V((0, z, 0))], hd.mix(col, (255, 255, 255), 0.35 * (i % 3) / 2), emit=True)
            if q: q['wind'] = None; q['mat'] = None; Q.append(q)
    return Q
