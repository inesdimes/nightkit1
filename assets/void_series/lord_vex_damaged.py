"""LORD VEX, DAMAGED - the exhausted final boss of THE UNRENDERED VOID (Insert Disc 2, 30 Dec 2026). 2.25 m, an articulated hd.human in battered black
plate: closed horned helm with two crimson eyes, spiked pauldrons, a cracked glowing chest rune, a crimson cape. The Void got him: his LEFT pauldron +
upper arm and the left / lower part of the cape are flat grey, untextured, with their wireframe showing. The greatsword is cracked down the middle.
    from assets.void_series.lord_vex_damaged import VEX, vex, greatsword, SWORD_L
    Q, wires = vex(P, eyes=1.0, eaten=0.55)     # P = body.Performer(VEX, ...) pose; eyes 0..1.4 flare with his voice; eaten 0..1 = how much of the cape is gone
    Q, wires = greatsword(grip, d, up)          # blade along d
wires go to void_effect.draw_wires. P['_horn'] = the highest horn tip (keep 2D boxes above it)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest
from assets.void_series import void_effect as VE
PI = math.pi; V = np.array
PLATE = (74, 68, 88); PLATE_D = (52, 47, 64); PLATE_L = (112, 104, 130); GOLD = (178, 134, 62); CAPE = (176, 26, 36); HORN = (206, 190, 156); HORN_D = (140, 122, 96); STEEL = (132, 134, 152); STEEL_D = (96, 98, 116); RUNE = (255, 66, 40)
VEX = hd.spec(h=2.25, build=1.62, skin=(60, 52, 62), hair=(30, 26, 32), hair_style='bald', eye=(255, 60, 40), tunic=PLATE, tunic2=PLATE_D, sleeves='long', skirt=0.34, pants=(58, 53, 70), boots=(46, 42, 56),
              belt=(70, 44, 36), buckle=GOLD, gloves=PLATE_D, collar=PLATE_L, cloak=CAPE, cloak_len=1.12, cloak_hd=True)
_REFS = [(PLATE, 'metal'), (PLATE_D, 'metal'), ((58, 53, 70), 'metal'), ((46, 42, 56), 'metal'), (PLATE_L, 'metal'), ((70, 44, 36), 'leather'), (CAPE, 'cloth')]
K = 2.25 / 1.78; SWORD_L = 1.62
def _box(c, R, h, col, mat='metal'): return tag(hd.bx(c, R, h, col), mat)
def _emit(Q):
    for f in Q: f['emit'] = True; f['mat'] = None
    return Q
def vex(P, eyes=1.0, eaten=0.55):
    n0 = 0; Q = hd.human(VEX, P); isc = [f['col'][0] > 1.9 * max(f['col'][1], f['col'][2]) and f['col'][0] > 70 for f in Q]; tag_nearest(Q, _REFS, max_dist=60); W = []
    ch, RW, hc, RH = np.asarray(P['_chest'], float), P['_RW'], np.asarray(P['_head'], float), P['_RH']; C = lambda x, y, z: ch + RW @ (V((x, y, z), float) * K); L = lambda x, y, z: hc + RH @ (V((x, y, z), float) * K)
    # ---- the cape: grey where the void bit it (his left side + the hem, a jagged border)
    base = np.asarray(P['base'], float); pel = np.asarray(P['_pel'], float); cape = [f for f, c in zip(Q, isc) if c]; rest = [f for f, c in zip(Q, isc) if not c]
    if eaten > 0:
        top = ch[1] + 0.1 * K
        def gone(c): l = (c - ch) @ RW; h = (top - c[:, 1]) / (top - base[1]); j = 0.11 * (VE.hsh(np.floor(l[:, 0] * 9), np.floor(c[:, 1] * 7)) - 0.5); return (-l[:, 0] / 0.42 * 0.55 + h * 0.75 + j) > 1.05 - 0.95 * eaten
        cape = VE.kill_where(cape, gone); W.append(VE.wires(VE.edges(cape, 9), (104, 156, 130)))
    Q = rest + cape
    # ---- cuirass, cracked rune, fauld
    Q += tag(hd.ellip(C(0, -0.015, 0.040), RW, (0.262 * K * 0.95, 0.165 * K, 0.145 * K), 14, 7, PLATE_L, colfn=lambda i, j, cl: PLATE_L if j % 3 else PLATE), 'metal') + _box(C(0, 0.0, 0.176), RW, (0.010, 0.125 * K, 0.012), PLATE_D)
    g = tuple(int(c * (0.55 + 0.45 * min(1.2, eyes) / 1.2)) for c in RUNE)
    for a, b in (((-0.075, 0.075), (-0.030, 0.020)), ((-0.030, 0.020), (-0.062, -0.020)), ((-0.062, -0.020), (0.012, -0.085)), ((-0.030, 0.020), (0.050, 0.045)), ((0.050, 0.045), (0.082, 0.0))): Q += _emit(hd.limb(tuple(C(a[0], a[1], 0.190)), tuple(C(b[0], b[1], 0.190)), 0.011, 0.007, g, n=4, m=1))
    RP = P['_RP']
    for s in (-1, 0, 1): Q += _box(pel + RP @ V((s * 0.155, -0.10 * K, 0.215 - 0.045 * abs(s))), RP @ hd.Ry(s * 0.45) @ hd.Rx(-0.16), (0.082, 0.125 * K, 0.014), PLATE_L if s else PLATE) + _box(pel + RP @ V((s * 0.155, -0.215 * K, 0.238 - 0.045 * abs(s))), RP @ hd.Ry(s * 0.45) @ hd.Rx(-0.16), (0.084, 0.012, 0.017), GOLD)
    # ---- pauldrons: his right one battered (a dent, chipped trim), the LEFT one eaten
    for s, key in ((1, 'r'), (-1, 'l')):
        sh = np.asarray(P['_' + key + 'sh'], float); el = np.asarray(P['_' + key + 'el'], float); up = RW @ hd.Rz(-s * 0.28); o = sh + up @ V((s * 0.055, 0.050, 0.0)) * K; X = []
        X += tag(hd.ellip(o, up, (0.150 * K, 0.112 * K, 0.140 * K), 12, 5, PLATE_L, v1=0.60 * PI, closed=False), 'metal') + tag(hd.ellip(o + up @ V((s * 0.040, -0.052, 0)) * K, up, (0.138 * K, 0.085 * K, 0.128 * K), 12, 4, PLATE, v1=0.62 * PI, closed=False), 'metal')
        X += tag(hd.limb(tuple(o + up @ V((0, -0.040, 0)) * K), tuple(o + up @ V((0, -0.020, 0)) * K), 0.150 * K, 0.152 * K, GOLD, n=12, m=1, ref=tuple(up @ V((0, 0, 1.0)))), 'metal')
        for a, ln in ((0.0, 0.17), (0.85, 0.12), (-0.85, 0.12)): d = up @ hd.nz(V((s * 0.55, 1.0, 0.55 * math.sin(a)))); q0 = o + d * 0.085 * K + up @ V((0, 0, 0.075 * math.sin(a))) * K; X += tag(hd.limb(tuple(q0), tuple(q0 + d * ln * K), 0.030 * K, 0.004, HORN_D, n=6, m=1), 'bone')
        if key == 'l' and eaten > 0: X = VE.kill(X); W.append(VE.wires(VE.edges(X, 2), VE.LINE_B)); m = lambda c, a=sh, b=el: (np.linalg.norm(c - (a + (b - a) * np.clip(((c - a) @ (b - a)) / float((b - a) @ (b - a)), 0, 1)[:, None]), axis=1) < 0.115) & (((c - a) @ (b - a)) > 0.02); Q = VE.kill_where(Q, m)
        Q += X; wr = np.asarray(P['_' + key + 'wrist'], float); d = hd.nz(el - wr); Q += tag(hd.limb(tuple(wr + d * 0.02), tuple(wr + d * 0.20), 0.062, 0.082, PLATE_L if key == 'r' else PLATE, n=9, m=1), 'metal') + tag(hd.limb(tuple(wr + d * 0.185), tuple(wr + d * 0.21), 0.088, 0.088, GOLD, n=9, m=1), 'metal')
        kn = np.asarray(P['_' + key + 'knee'], float); Q += tag(hd.ellip(kn + hd.Ry(P['yaw']) @ V((0, 0, 0.035)), RP, (0.085, 0.10, 0.075), 8, 5, PLATE_L), 'metal')
    # ---- the helm: closed, a T of darkness with two eyes, a gold brow, curved horns (the left tip is broken off)
    Q += tag(hd.ellip(L(0, 0.012, -0.002), RH, (0.122 * K, 0.150 * K, 0.132 * K), 14, 8, PLATE, colfn=lambda i, j, cl: PLATE_L if j % 7 == 3 else PLATE), 'metal') + tag(hd.limb(tuple(L(0, -0.155, 0.004)), tuple(L(0, -0.045, 0.004)), 0.104 * K, 0.128 * K, PLATE_D, n=12, m=1, ref=tuple(RH @ V((0, 0, 1.0)))), 'metal')
    Q += _box(L(0, 0.052, 0.122), RH @ hd.Rx(-0.12), (0.098 * K, 0.014 * K, 0.020 * K), GOLD) + _box(L(0, 0.128, 0.050), RH @ hd.Rx(-0.85), (0.013 * K, 0.075 * K, 0.014 * K), GOLD)
    for x, y, a, b in ((0, 0.014, 0.090, 0.026), (0, -0.062, 0.017, 0.066)):
        for f in hd.bx(L(x, y, 0.128), RH, (a * K, b * K, 0.008 * K), (8, 5, 9)): f['mat'] = None; f['emit'] = True; Q.append(f)
    for s in (-1, 1): e = tuple(int(min(255, c * (0.35 + 0.65 * eyes))) for c in (255, 52, 34)); Q += _emit(hd.bx(L(s * 0.044, 0.013, 0.139), RH @ hd.Rz(s * 0.24), (0.027 * K, 0.0115 * K, 0.004 * K), e)) + (_emit(hd.bx(L(s * 0.044, 0.013, 0.1405), RH @ hd.Rz(s * 0.24), (0.012 * K, 0.006 * K, 0.004 * K), (255, 206, 160))) if eyes > 0.6 else [])
    tips = []
    for s in (-1, 1):
        pts = [(0.100, 0.070, 0.0), (0.175, 0.090, 0.012), (0.228, 0.155, 0.022), (0.232, 0.245, 0.012), (0.196, 0.318, -0.012)]; pts = pts if s > 0 else pts[:4]; rr = (0.036, 0.033, 0.026, 0.017, 0.003)
        for (a, b), r0, r1 in zip(zip(pts, pts[1:]), rr, rr[1:]): Q += tag(hd.limb(tuple(L(s * a[0], *a[1:])), tuple(L(s * b[0], *b[1:])), r0 * K, r1 * K, HORN if r0 > 0.03 else HORN_D, n=7, m=1), 'bone')
        tips.append(L(s * pts[-1][0], *pts[-1][1:]))
    P['_horn'] = max(tips, key=lambda p: p[1]); return Q, W
def greatsword(grip, d, up=(0, 0, 1), length=SWORD_L):
    """broad dark blade, a notch in the edge, one long crack that still glows; crimson leather grip, gold guard"""
    g = V(grip, float); d = hd.nz(d); u = V(up, float); u = hd.nz(u - d * float(u @ d)); w = np.cross(d, u); R = np.column_stack([w, d, u]); Q = tag(hd.limb(tuple(g - d * 0.24), tuple(g + d * 0.13), 0.026, 0.026, (112, 30, 34), n=7, m=2), 'leather')
    Q += tag(hd.ellip(g - d * 0.27, R, (0.045, 0.045, 0.045), 7, 5, GOLD), 'metal') + _box(g + d * 0.155, R, (0.20, 0.028, 0.042), GOLD) + tag(hd.limb(tuple(g + d * 0.155 + w * 0.19), tuple(g + d * 0.24 + w * 0.26), 0.030, 0.008, GOLD, n=5, m=1), 'metal') + tag(hd.limb(tuple(g + d * 0.155 - w * 0.19), tuple(g + d * 0.24 - w * 0.26), 0.030, 0.008, GOLD, n=5, m=1), 'metal')
    a = 0.18; L_ = length; half = 0.105; right = [(a, half), (0.62, half * 0.98), (0.70, half * 0.52), (0.80, half * 0.95), (L_ - 0.22, half * 0.86), (L_, 0.0)]; left = [(a, half), (1.02, half * 0.92), (1.08, half * 0.62), (1.15, half * 0.90), (L_ - 0.22, half * 0.86), (L_, 0.0)]
    for side, sg in ((right, 1), (left, -1)):
        for (y0, x0), (y1, x1) in zip(side, side[1:]):
            for f_, col in ((1, STEEL if sg > 0 else STEEL_D), (-1, STEEL_D if sg > 0 else STEEL)):
                t0, t1 = 0.022 * f_, 0.022 * f_ if y1 < L_ else 0.0; f = hd.face([tuple(g + d * y0 + u * t0), tuple(g + d * y0 + w * sg * x0), tuple(g + d * y1 + w * sg * x1), tuple(g + d * y1 + u * t1)], col)
                if f is not None: f['wind'] = None; f['mat'] = 'metal'; Q.append(f)
    cr = [(0.24, 0.02), (0.42, -0.035), (0.55, 0.030), (0.70, 0.048), (0.86, -0.020), (1.04, 0.022), (1.22, -0.030), (1.40, 0.012)]
    for (y0, x0), (y1, x1) in zip(cr, cr[1:]):
        for f_ in (1, -1): Q += _emit(hd.limb(tuple(g + d * y0 + w * x0 + u * 0.024 * f_), tuple(g + d * y1 + w * x1 + u * 0.024 * f_), 0.0075, 0.0055, (255, 92, 44), n=4, m=1))
    return Q, []
