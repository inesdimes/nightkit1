"""UNPICKED LOOT PROPS (Insert Disc 2, 28 Dec 2026; unpicked_loot_story): the LOOT FILTER visor, the squeaky metal wheelbarrow, the giant
stamps, the salesman (spec + waxed moustache + paint-splashed apron), the hand mirror pose helpers.
    visor(P, on)            chunky neon pixel shades on the series knight (the eyes stay visible inside)
    wheelbarrow(c, yaw, t)  -> (faces, tub centre);  c = wheel contact point side centre, local +z = driving direction
    stamp(g, R, col)        big rubber stamp held at g (face down along -y of R)
    SALESMAN, salesman(P)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest
from assets.nerd_props import _q
PI = math.pi; V = np.array
def visor(P, on=1.0, k=1.84 / 1.78, up=0.0):
    """neon green pixel shades; on = glow; up = metres above the eyes (they drop onto the nose)"""
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); Z = hd._ZF.get((round(k, 3), 0.0)) or next(iter(hd._ZF.values())); ze = Z['eyeR'] + 0.02
    c = tuple(int(30 + (v - 30) * (0.45 + 0.55 * on)) for v in (90, 255, 110)); d = (16, 40, 24); Q = []
    def L(x, y, z): return hc + RH @ V([x * k, (y + up) * k, z])
    def bar(x0, x1, y0, y1, z, col, e=True): Q.append(_q([L(x0, y1, z), L(x1, y1, z), L(x1, y0, z), L(x0, y0, z)][::-1], col, emit=e))
    w, h, th = 0.031, 0.026, 0.0085
    for sd in (1, -1):
        cx = sd * 0.036
        for a in ((cx - w, cx + w, h - th, h), (cx - w, cx + w, -h, -h + th), (cx - w, cx - w + th, -h, h), (cx + w - th, cx + w, -h, h)): bar(a[0], a[1], a[2] + 0.011, a[3] + 0.011, ze, c)
        ex = sd * 0.094
        for y0, y1 in ((0.018, 0.034),): Q.append(_q([L(sd * (0.036 + w), y1, ze), L(ex, y1, 0.0), L(ex, y0, 0.0), L(sd * (0.036 + w), y0, ze)][::(1 if sd < 0 else -1)], c, emit=True))
    bar(-0.012, 0.012, 0.012, 0.022, ze + 0.001, c); bar(0.052, 0.062, 0.026, 0.034, ze + 0.003, (240, 255, 240)); return Q
TIN = (150, 156, 162); TIN_D = (108, 114, 120); RUSTY = (164, 98, 58)
def wheelbarrow(c, yaw, t=0.0, roll=0.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda x, y, z: c + R @ V((x, y, z)); Q = []
    B = [(-0.2, 0.26, 0.1), (0.2, 0.26, 0.1), (0.2, 0.26, -0.42), (-0.2, 0.26, -0.42)]; T = [(-0.33, 0.56, 0.3), (0.33, 0.56, 0.3), (0.33, 0.56, -0.55), (-0.33, 0.56, -0.55)]
    Q.append(_q([L(*p) for p in B], TIN_D, mat='metal'))
    for i in range(4):
        j = (i + 1) % 4; Q.append(_q([L(*B[i]), L(*B[j]), L(*T[j]), L(*T[i])], (TIN, RUSTY)[i % 2 if i == 1 else 0], mat='metal')); Q += tag(hd.limb(L(*T[i]), L(*T[j]), 0.02, 0.02, TIN_D, n=5, m=1), 'metal')
    for s in (-1, 1): Q += tag(hd.limb(L(s * 0.05, 0.13, 0.32), L(s * 0.24, 0.42, -0.95), 0.02, 0.022, (120, 78, 48), n=6, m=1), 'wood') + tag(hd.limb(L(s * 0.17, 0.26, -0.42), L(s * 0.2, 0.0, -0.5), 0.016, 0.016, TIN_D, n=5, m=1), 'metal')
    w = L(0, 0.13, 0.32); n = 10
    for s in (-0.03, 0.03): Q.append(_q([w + R @ V((s, 0.13 * math.cos(2 * PI * i / n + roll), 0.13 * math.sin(2 * PI * i / n + roll))) for i in range(n)], (52, 50, 54)))
    for i in range(n):
        a, b = 2 * PI * i / n + roll, 2 * PI * (i + 1) / n + roll; Q.append(_q([w + R @ V((-0.03, 0.13 * math.cos(a), 0.13 * math.sin(a))), w + R @ V((0.03, 0.13 * math.cos(a), 0.13 * math.sin(a))), w + R @ V((0.03, 0.13 * math.cos(b), 0.13 * math.sin(b))), w + R @ V((-0.03, 0.13 * math.cos(b), 0.13 * math.sin(b)))], (40, 38, 42) if i % 2 else (70, 68, 72)))
    return Q, L(0, 0.34, -0.14)
GRIPS = lambda c, yaw: [np.asarray(c, float) + hd.Ry(yaw) @ V((s * 0.24, 0.42, -0.93)) for s in (1, -1)]
def stamp(g, R, col=(214, 40, 40), s=1.0):
    g = np.asarray(g, float); up = R @ V((0, 1.0, 0)); Q = tag(hd.limb(g + up * 0.09 * s, g - up * 0.08 * s, 0.03 * s, 0.026 * s, (150, 96, 56), n=8, m=1), 'wood') + tag(hd.ellip(g + up * 0.1 * s, R, (0.045 * s, 0.035 * s, 0.045 * s), 8, 4, (170, 112, 66)), 'wood')
    return Q + tag(hd.bx(g - up * 0.11 * s, R, (0.13 * s, 0.035 * s, 0.08 * s), (110, 74, 48)), 'wood') + tag(hd.bx(g - up * 0.155 * s, R, (0.135 * s, 0.014 * s, 0.085 * s), col), None)
APRON = (238, 232, 218)
SALESMAN = hd.spec(h=1.8, build=1.06, skin=(232, 184, 146), hair=(38, 28, 30), hair_style='short', eye=(70, 110, 70), brow=(38, 28, 30), tunic=(250, 196, 70), tunic2=(226, 168, 48), sleeves='short', skirt=0.16,
                   pants=(70, 78, 120), boots=(66, 44, 34), belt=(70, 48, 30), buckle=(230, 190, 90), apron=APRON)
def salesman(P, paint=1.0):
    P.setdefault('apron_wrap', 1.0); Q = hd.human(SALESMAN, P); tag_nearest(Q, [((250, 196, 70), 'cloth'), ((226, 168, 48), 'cloth'), ((70, 78, 120), 'cloth'), (APRON, 'canvas'), ((66, 44, 34), 'leather')], max_dist=26)
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); k = P.get('_hk', 1.0)
    for s in (-1, 1):                                                                 # waxed moustache, tips up
        a = hc + RH @ V((s * 0.006, -0.043, 0.103)) * k; b = hc + RH @ V((s * 0.036, -0.049, 0.094)) * k; c = hc + RH @ V((s * 0.062, -0.028, 0.082)) * k
        Q += hd.limb(a, b, 0.0085 * k, 0.0085 * k, (38, 28, 30), n=6, m=1) + hd.limb(b, c, 0.0085 * k, 0.002 * k, (38, 28, 30), n=6, m=1)
    return Q
