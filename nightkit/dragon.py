"""nightkit.dragon - the series dragon, RED (1 Dec 2026, from Enes's sprite references: red scales, gold belly plates, a gold
dorsal ridge, dark crimson bat wings with finger bones, pale horns swept back, a long spiked tail). Built on dragon_taxes' HD
dragon (same rig: P keys base, yaw, pitch, roll, head (local), hyaw, hpitch, jaw, claw, rpaw/lpaw (local front paws),
rfoot/lfoot (local hind feet, new), wing 0 folded .. 1 spread, flap, tail, eye, blink, lie, fly).
run(P, phase, k) = a gallop: paws + feet cycle, the body bobs, head + tail swing (k 0..1 blends it in).
Model sheet: python examples/dragon_sheet.py"""
import math
import numpy as np
from . import hd
PI = math.pi; V = np.array
def mixc(a, b, u): return tuple(int(round(x + (y - x) * max(0.0, min(1.0, u)))) for x, y in zip(a, b))
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def bez(p0, p1, p2, p3, u):
    a = 1 - u; return a ** 3 * p0 + 3 * a * a * u * p1 + 3 * a * u * u * p2 + u ** 3 * p3

# ======================= cast (asset lock) =======================
KNIGHT = hd.spec(h=1.84, build=1.08, skin=(214, 170, 136), hair=(60, 44, 34), hair_style='short', eye=(70, 110, 150), helmet=None,
                 tunic=(150, 158, 172), tunic2=(122, 130, 146), skirt=0.26, pants=(112, 118, 130), boots=(74, 78, 90),
                 belt=(70, 50, 36), buckle=(210, 180, 90), gloves=(150, 156, 168), cloak=(36, 78, 176), cloak_len=1.05, collar=(186, 194, 206))
WOMAN = hd.spec(h=1.6, build=0.94, fem=1.0, skin=(224, 184, 156), hair=(206, 204, 200), hair_style='bun', eye=(90, 76, 60), brow=(170, 166, 160),
                tunic=(104, 66, 58), tunic2=(86, 54, 48), skirt=0.74, pants=(86, 54, 48), boots=(62, 46, 36), belt=(70, 50, 40),
                buckle=(120, 96, 70), cloak=(158, 136, 100), cloak_len=0.5, lip=(176, 120, 110))
CAPTAIN = hd.spec(h=1.82, build=1.12, skin=(206, 156, 124), hair=(40, 30, 26), beard=(46, 34, 28), eye=(60, 50, 40), helmet=(104, 106, 116),
                  tunic=(150, 34, 40), tunic2=(118, 26, 32), skirt=0.3, pants=(60, 50, 46), boots=(40, 30, 26), belt=(40, 30, 24),
                  buckle=(220, 180, 80), gloves=(60, 48, 42), cloak=(104, 22, 30), collar=(210, 172, 80))
SOLDIER = hd.spec(h=1.76, build=1.06, skin=(200, 154, 120), hair=(70, 50, 36), eye=(60, 60, 60), helmet=(124, 128, 138),
                  tunic=(126, 38, 42), tunic2=(100, 30, 34), skirt=0.26, pants=(66, 56, 50), boots=(44, 34, 28), detail=0.5)
VIL1 = hd.spec(h=1.76, build=1.04, skin=(210, 160, 122), hair=(90, 60, 36), hair_style='short', beard=(96, 64, 40), eye=(70, 80, 60),
               tunic=(112, 96, 64), tunic2=(92, 78, 52), skirt=0.24, pants=(80, 66, 50), boots=(60, 44, 32))
VIL2 = hd.spec(h=1.66, build=0.9, fem=1.0, skin=(232, 192, 162), hair=(120, 70, 40), hair_style='long', eye=(80, 110, 70),
               tunic=(70, 104, 76), tunic2=(56, 84, 62), skirt=0.62, pants=(56, 84, 62), boots=(70, 50, 36), belt=(90, 60, 40))
VIL3 = hd.spec(h=1.72, build=1.18, skin=(220, 170, 136), hair=(150, 140, 130), hair_style='bald', beard=(170, 164, 156), eye=(70, 70, 70),
               tunic=(140, 120, 96), tunic2=(116, 98, 78), sleeves='short', skirt=0.16, pants=(86, 70, 54), boots=(60, 44, 32), apron=(196, 186, 166))
KID = hd.spec(h=1.2, build=0.86, skin=(230, 186, 150), hair=(170, 110, 60), hair_style='messy', eye=(70, 100, 140),
              tunic=(70, 110, 170), tunic2=(56, 90, 140), skirt=0.18, pants=(110, 90, 66), boots=(80, 56, 40))

RED = dict(scale=(214, 52, 56), scale2=(186, 40, 48), belly=(246, 198, 84), belly2=(222, 164, 60), horn=(240, 218, 150), claw=(46, 30, 28),
           eye=(255, 230, 80), mem=(150, 30, 44), mem2=(122, 22, 36), spine=(250, 206, 80), mouth=(90, 16, 24), teeth=(240, 232, 214))
def _frame_pts(pts):
    """rotation-minimising frames (u, v) along a polyline (u starts towards local 'up')"""
    us, vs = [], []; up = V((0, 1.0, 0))
    for i in range(len(pts)):
        d = hd.nz(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        u = up - d * float(up @ d)
        if np.linalg.norm(u) < 1e-6: u = V((0, 0, 1.0)) - d * d[2]
        u = hd.nz(u); up = u; us.append(u); vs.append(np.cross(d, u))
    return us, vs
def tube(pts, radii, col, belly, n=14, flat=1.0, cap0=True, cap1=True, band=0):
    """scaled tube along pts; underside (local -u) in belly colour with plate bands"""
    us, vs = _frame_pts(pts)
    def cf(i, j):
        th = 2 * PI * j / n
        if math.cos(th) < -0.45: return belly if (i + band) % 2 == 0 else hd.shade(belly, 0.86)
        return col if (j + 2 * i) % 7 else hd.shade(col, 0.9)
    return hd.loft(pts, us, vs, [(r, r * flat) for r in radii], n, col, colfn=cf, cap0=cap0, cap1=cap1)

def _cr(pts, n_per=4):
    """Catmull-Rom spline through pts (smooth, passes every point)"""
    P = [V(p, float) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n_per):
            t = k / n_per; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2]); return out
def _interp(knots, s):
    """piecewise-linear profile: knots [(s, (a, b))] at s 0..1"""
    for (a, va), (b, vb) in zip(knots, knots[1:]):
        if a <= s <= b:
            u = (s - a) / max(1e-9, b - a); return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return knots[-1][1]

def dragon(P, pal=None):
    """ONE continuous body (v2, 1 Dec 2026, Enes: 'the dragon has no unity'): neck + body + tail are a single lofted surface along a
    smooth spine; shoulder and thigh muscle masses sink into it; digitigrade hind legs; the wing membrane runs into the flank.
    P keys: base, yaw, pitch, roll, head (local skull centre), hyaw, hpitch, jaw, claw, rpaw/lpaw (local front paws), rfoot/lfoot
    (local hind feet), wing 0 folded .. 1 spread, flap, tail (sway), eye, blink, lie (0 crouched .. 1 tall), fly"""
    g = lambda k, d=None: P.get(k, d)
    base = V(g('base', (0, 0, 0)), float); Rb = hd.Ry(g('yaw', 0.0)) @ hd.Rx(-g('pitch', 0.0)) @ hd.Rz(g('roll', 0.0))
    def Wp(p): return base + Rb @ V(p, float)
    Q = []; lie = g('lie', 0.4); C = dict(RED, **(pal or {})); fly = g('fly', False); sw = g('tail', 0.0)
    by = 1.5 + 0.45 * lie                                                       # spine height at the back
    hp = V(g('head', (0.0, by + 1.15, 2.6)), float)
    # ---- the spine: head base -> neck -> shoulders -> back -> hips -> tail tip (local)
    hb = hp + V((0, -0.12, -0.42))
    if not fly:
        tail_pts = [V((0, by - 0.25, -2.4)), V((0.15 + sw * 0.3, by - 0.7, -3.6)), V((0.9 + sw * 0.9, by - 1.0, -4.8)), V((2.0 + sw * 1.4, by - 1.1, -5.6)), V((3.0 + sw * 1.8, by - 1.15, -5.9))]
    else:
        tail_pts = [V((0, by - 0.1, -2.4)), V((sw * 0.3, by - 0.15, -3.7)), V((sw * 0.8, by - 0.1, -5.0)), V((sw * 1.2, by, -6.3)), V((sw * 1.5, by + 0.1, -7.4))]
    ctrl = [hb, hb + V((0, -0.35, -0.45)), V((0, by + 0.45, 1.35)), V((0, by + 0.1, 0.6)), V((0, by, -0.4)), V((0, by - 0.05, -1.4))] + tail_pts
    S = _cr(ctrl, 5); m = len(S)
    L_ = np.cumsum([0.0] + [float(np.linalg.norm(S[i + 1] - S[i])) for i in range(m - 1)]); sN = L_ / L_[-1]
    i_neck = 2 * 5; i_tail = 5 * 5
    s_neck, s_tail = sN[min(i_neck, m - 1)], sN[min(i_tail, m - 1)]
    prof = [(0.0, (0.3, 0.27)), (s_neck * 0.5, (0.4, 0.36)), (s_neck, (0.72, 0.62)), (s_neck + 0.06, (0.95, 0.88)), (s_neck + 0.13, (1.0, 0.95)),
            (s_tail - 0.04, (0.86, 0.82)), (s_tail + 0.02, (0.62, 0.6)), (1.0, (0.035, 0.035))]
    us, vs = [], []; up = V((0, 1.0, 0))
    for i in range(m):
        d = hd.nz(S[min(i + 1, m - 1)] - S[max(i - 1, 0)]); u = up - d * float(up @ d)
        u = hd.nz(u) if np.linalg.norm(u) > 1e-6 else V((0, 0, 1.0)); vs.append(np.cross(d, u)); us.append(u)
    rs = [_interp(prof, s) for s in sN]
    n_ = 18
    def cf(i, j):
        th = 2 * PI * j / n_; c = math.cos(th)
        if c < -0.5: return C['belly'] if i % 2 == 0 else C['belly2']
        if c > 0.97 and i % 2 == 0: return C['spine']
        return C['scale'] if (j + 2 * i) % 9 else C['scale2']
    Q += hd.loft([Wp(c) for c in S], [Rb @ u for u in us], [Rb @ v for v in vs], rs, n_, C['scale'], colfn=cf, cap0=True, cap1=True)
    for i in range(2, m - 2, 2):                                                # dorsal spikes along the whole top line
        r_up = rs[i][0]; c = Wp(S[i] + us[i] * r_up * 0.92); d = Rb @ hd.nz(S[i + 1] - S[i - 1]); u = Rb @ us[i]
        h = 0.08 + 0.22 * r_up
        f = hd.face([c - d * (0.09 + 0.1 * r_up), c + u * h - d * 0.05, c + d * (0.09 + 0.1 * r_up)], C['spine'])
        if f: Q.append(f)
    # ---- head
    RH = Rb @ hd.Ry(g('hyaw', 0.0)) @ hd.Rx(-g('hpitch', 0.0)); hc = Wp(hp)
    def HP(x, y, z): return hc + RH @ V((x, y, z))
    Q += hd.ellip(hc, RH, (0.44, 0.42, 0.5), 16, 10, C['scale'], deform=lambda p: V((p[0] * (1 - 0.2 * max(0, p[1]) / 0.42), p[1] * (0.85 if p[1] > 0 else 1.0), p[2])),
                  colfn=lambda i, j, cl: C['belly'] if cl[1] < -0.22 else (C['scale'] if (i + j) % 3 else C['scale2']))
    # upper jaw / snout: a CLOSED, flattened tube (23 Nov: the open half-tube read as a pipe in close-ups)
    SL = 0.95; n_ = 7; ss = np.linspace(0, 1, n_)
    def sn_w(s): return 0.33 - 0.13 * s
    def sn_h(s): return 0.2 - 0.07 * s
    def sn_y(s): return 0.02 - 0.02 * s
    tipk = ((0.05, 0.82), (0.09, 0.5), (0.105, 0.15))                         # rounded nose tip
    cs = [HP(0, sn_y(s), 0.12 + (SL - 0.12) * s) for s in ss] + [HP(0, sn_y(1) - 0.01 * j, SL + dz) for j, (dz, _) in enumerate(tipk)]
    rr = [(sn_w(s), sn_h(s)) for s in ss] + [(sn_w(1) * f, sn_h(1) * f) for _, f in tipk]; us = [RH @ V((1.0, 0, 0))] * len(cs); vs = [RH @ V((0, 1.0, 0))] * len(cs)
    Q += hd.loft(cs, us, vs, rr, 16, C['scale'], cap0=False, cap1=True,
                 colfn=lambda i, j: (C['belly'] if 9 <= j <= 15 else (C['scale2'] if (i + j) % 3 == 0 else C['scale'])))
    for i in range(3):                                                         # nose ridge
        s = 0.25 + 0.25 * i; Q += hd.ellip(HP(0, sn_y(s) + sn_h(s) * 0.92, 0.12 + (SL - 0.12) * s), RH, (0.06, 0.03, 0.09), 6, 3, C['scale2'])
    # lower jaw: a closed tube on a hinge that sits under the snout when shut
    ja = 0.5 * g('jaw', 0.0); hinge = V((0, -0.1, 0.05)); RJ = RH @ hd.Rx(ja); JL = SL - 0.08
    def JP(x, y, z): return hc + RH @ hinge + RJ @ V((x, y, z))
    def jw(s): return 0.29 - 0.12 * s
    def jh(s): return 0.1 - 0.035 * s
    cs = [JP(0, -0.06, 0.05 + (JL - 0.05) * s) for s in ss] + [JP(0, -0.06, JL + dz) for dz, _ in tipk[:2]]
    rr = [(jw(s), jh(s)) for s in ss] + [(jw(1) * f, jh(1) * f) for _, f in tipk[:2]]; us = [RJ @ V((1.0, 0, 0))] * len(cs); vs = [RJ @ V((0, 1.0, 0))] * len(cs)
    Q += hd.loft(cs, us, vs, rr, 14, C['belly'], cap0=True, cap1=True,
                 colfn=lambda i, j: C['belly2'] if (i % 2 or j < 7) else C['belly'])
    if ja > 0.04:                                                              # the inside of the mouth shows only when it opens
        q = hd.face([HP(-0.26, sn_y(0.1) - sn_h(0.1) * 0.85, 0.2), HP(-0.15, sn_y(0.95) - sn_h(0.95) * 0.85, SL - 0.06), HP(0.15, sn_y(0.95) - sn_h(0.95) * 0.85, SL - 0.06), HP(0.26, sn_y(0.1) - sn_h(0.1) * 0.85, 0.2)], C['mouth'])
        Q += [q] if q else []
        q = hd.face([JP(-0.24, -0.06 + jh(0.1) * 0.9, 0.12), JP(-0.13, -0.06 + jh(0.95) * 0.9, JL - 0.06), JP(0.13, -0.06 + jh(0.95) * 0.9, JL - 0.06), JP(0.24, -0.06 + jh(0.1) * 0.9, 0.12)], C['mouth'])
        Q += [q] if q else []
    # teeth: upper fangs on the snout's lower edge, lower teeth on the jaw's upper edge (short, so the closed mouth shows a neat row)
    for i in range(5):
        s = 0.25 + 0.17 * i
        for sd in (1, -1):
            x = sd * sn_w(s) * 0.82; b = HP(x, sn_y(s) - sn_h(s) * 0.55, 0.12 + (SL - 0.12) * s); ln = 0.075 + (0.05 if i == 1 else 0.0)
            Q.append(hd.face([b + RH @ V((0, 0, -0.03)), b + RH @ V((0, -ln, 0)), b + RH @ V((0, 0, 0.03))], C['teeth']))
            if i < 4:
                sj = 0.2 + 0.18 * i; bj = JP(sd * jw(sj) * 0.8, -0.06 + jh(sj) * 0.55, 0.05 + (JL - 0.05) * sj)
                Q.append(hd.face([bj + RJ @ V((0, 0, -0.025)), bj + RJ @ V((0, 0.06, 0)), bj + RJ @ V((0, 0, 0.025))], C['teeth']))
    # eyes (glowing, slit pupils), brow ridges, nostrils
    eg = g('eye', 1.0); bl = g('blink', 0.0)
    for sd in (1, -1):
        ec = HP(sd * 0.3, 0.1, 0.3); n = hd.nz(RH @ V((sd * 0.85, 0.15, 0.5)))
        if bl < 0.7:
            for q in hd.ellip(ec, RH @ hd.Ry(sd * 0.9), (0.06, 0.046 * (1 - bl), 0.04), 8, 4, mixc((90, 60, 30), C['eye'], eg)):
                q['emit'] = eg > 0.3; Q.append(q)
            Q += hd.decal(ec + n * 0.036, n, RH @ V((0, 1.0, 0)), 0.014, 0.06 * (1 - bl), (20, 12, 8), lift=0.006)
        else:
            Q += hd.ellip(ec, RH @ hd.Ry(sd * 0.9), (0.078, 0.058, 0.052), 8, 4, C['scale2'])
        Q += hd.bx(HP(sd * 0.28, 0.2, 0.3), RH @ hd.Rz(sd * 0.35) @ hd.Rx(-0.15), (0.13, 0.035, 0.12), C['scale2'])
        Q += hd.decal(HP(sd * 0.09, 0.115, SL - 0.1), hd.nz(RH @ V((sd * 0.3, 1.0, 0.4))), RH @ V((0, 0, 1.0)), 0.07, 0.045, (24, 20, 18), lift=0.01)
        # horns: up and back from the top of the skull, curving
        h0 = HP(sd * 0.2, 0.3, -0.12); h1 = h0 + RH @ V((sd * 0.12, 0.34, -0.2)); h2 = h1 + RH @ V((sd * 0.06, 0.18, -0.36)); h3 = h2 + RH @ V((0, -0.02, -0.3))
        hcol = C['horn']
        Q += hd.limb(h0, h1, 0.1, 0.075, hcol, n=8, m=1) + hd.limb(h1, h2, 0.075, 0.04, hd.shade(hcol, 0.9), n=8, m=1) + hd.limb(h2, h3, 0.04, 0.008, hd.shade(hcol, 0.78), n=6, m=1)
        # cheek frills
        for k in range(3):
            c = HP(sd * 0.38, -0.05 - 0.06 * k, -0.05 - 0.08 * k)
            Q.append(hd.face([c, c + RH @ V((sd * 0.2, 0.06 - 0.04 * k, -0.22)), c + RH @ V((0, -0.06, -0.1))], C['spine']))
    # ---- muscle masses that sink into the body (no seams): shoulders + thighs
    for sd in (1, -1):
        Q += hd.ellip(Wp((sd * 0.62, by - 0.05, 1.0)), Rb @ hd.Rz(-sd * 0.25), (0.42, 0.62, 0.55), 12, 7, C['scale'], colfn=lambda i, j, cl: C['scale2'] if (i + j) % 5 == 0 else C['scale'])
        Q += hd.ellip(Wp((sd * 0.66, by - 0.15, -1.35)), Rb @ hd.Rz(-sd * 0.2), (0.48, 0.72, 0.7), 12, 7, C['scale'], colfn=lambda i, j, cl: C['scale2'] if (i + j) % 5 == 0 else C['scale'])
    # ---- front legs: shoulder -> elbow (bends back) -> wrist -> paw with 4 talons
    claw = g('claw', 0.0)
    for sd, key in ((1, 'r'), (-1, 'l')):
        s0 = Wp((sd * 0.78, by - 0.35, 1.05))
        paw = V(g(key + 'paw', (sd * 0.95, 0.1, 1.45) if not fly else (sd * 0.7, by - 1.3, 0.8)), float); pw = Wp(paw)
        if key == 'r': pw = pw + V((0, 0.35 * claw, 0))
        l1 = l2 = (max(0.55, 0.5 * float(np.linalg.norm(pw - s0)) * 1.05) if not fly else 0.62)
        el, wr = hd.ik2(s0, pw + V((0, 0.12, 0)), l1, l2, Rb @ V((sd * 0.15, 0.1, -1.0)))
        Q += hd.limb(s0, el, 0.37, 0.25, C['scale'], n=10, m=2, bulge=0.12) + hd.ellip(el, Rb, (0.24, 0.24, 0.24), 8, 5, C['scale'])
        Q += hd.limb(el, wr, 0.24, 0.17, C['scale'], n=10, m=2)
        Q += hd.ellip(wr + V((0, -0.04, 0)) + Rb @ V((0, 0, 0.08)), Rb, (0.2, 0.11, 0.26), 10, 5, C['scale2'])
        op = claw if key == 'r' else 0.0
        for f in range(4):
            a = (-0.55 + 0.37 * f) * (1 + 0.6 * op); dirf = hd.nz(Rb @ V((math.sin(a), 0.0, math.cos(a))))
            p0 = wr + dirf * 0.2 + V((0, -0.06, 0)); p1 = p0 + dirf * 0.13 + V((0, 0.04 * op - 0.02, 0)); p2 = p1 + dirf * (0.07 + 0.05 * op) + V((0, -0.08 * (1 - op) + 0.05 * op, 0))
            Q += hd.limb(p0, p1, 0.05, 0.04, C['scale2'], n=6, m=1) + hd.limb(p1, p2, 0.035, 0.005, C['claw'], n=6, m=1)
    # ---- hind legs: digitigrade (hip -> knee forward -> hock back -> long foot -> 3 toes)
    for sd, key in ((1, 'r'), (-1, 'l')):
        hip = Wp((sd * 0.85, by - 0.45, -1.3))
        ft = V(g(key + 'foot', (sd * 0.95, 0.1, -1.25) if not fly else (sd * 0.6, by - 1.2, -2.6)), float); fw = Wp(ft)
        hock = fw + Rb @ (V((0, 0.45, -0.35)) if not fly else V((0, 0.3, 0.3)))
        kn, hk = hd.ik2(hip, hock, 0.75, 0.7, Rb @ V((0, 0.0, 1.0)))
        Q += hd.limb(hip, kn, 0.44, 0.26, C['scale'], n=10, m=2, bulge=0.1) + hd.ellip(kn, Rb, (0.26, 0.26, 0.26), 8, 5, C['scale'])
        Q += hd.limb(kn, hk, 0.26, 0.16, C['scale'], n=10, m=2) + hd.ellip(hk, Rb, (0.16, 0.16, 0.16), 8, 4, C['scale2'])
        Q += hd.limb(hk, fw + V((0, 0.06, 0)), 0.16, 0.12, C['scale'], n=8, m=1)
        Q += hd.ellip(fw + V((0, 0.02, 0)) + Rb @ V((0, 0, 0.08)), Rb, (0.17, 0.09, 0.24), 8, 4, C['scale2'])
        for f in range(3):
            a = -0.4 + 0.4 * f; dirf = Rb @ V((math.sin(a), 0, math.cos(a))); p0 = fw + dirf * 0.25 + V((0, 0.02, 0))
            Q += hd.limb(p0, p0 + dirf * 0.14 + V((0, -0.06, 0)), 0.04, 0.005, C['claw'], n=5, m=1)
    # ---- wings: shoulder blade -> elbow -> wrist, 4 finger bones, membrane fans that run into the flank
    wg = g('wing', 0.0); fl = g('flap', 0.0)
    for sd in (1, -1):
        root = V((sd * 0.5, by + 0.7, 0.85)); Rf = hd.Rz(sd * fl)
        wrist_f = root + V((sd * 0.45, 0.75, -1.25)); wrist_s = root + V((sd * 2.8, 1.4, 0.2))
        wrist = root + Rf @ (V(lerp3(wrist_f, wrist_s, wg)) - root)
        elbow = root + Rf @ (V(lerp3(root + V((sd * 0.35, 0.95, -0.35)), root + V((sd * 1.4, 0.9, 0.35)), wg)) - root)
        tips = []
        for f in range(4):
            tf = wrist_f + V((sd * (0.12 + 0.08 * f), -0.65 - 0.18 * f, -1.05 - 0.45 * f))
            a = 0.35 - 0.42 * f; ts = wrist_s + V((sd * 2.6 * math.cos(a), 2.3 * math.sin(a) - 0.2, -0.7 - 0.55 * f))
            tips.append(root + Rf @ (V(lerp3(tf, ts, wg)) - root))
        Wr, El, Rt = Wp(wrist), Wp(elbow), Wp(root)
        Q += hd.ellip(Rt, Rb, (0.22, 0.2, 0.3), 8, 5, C['scale'])                                   # the wing's shoulder blends into the back
        Q += hd.limb(Rt, El, 0.17, 0.12, C['scale'], n=8, m=1) + hd.limb(El, Wr, 0.12, 0.08, C['scale'], n=8, m=1) + hd.ellip(Wr, Rb, (0.1, 0.1, 0.1), 6, 4, C['scale'])
        Q += hd.limb(Wr, Wr + (Wr - El) * 0.2, 0.06, 0.008, C['horn'], n=5, m=1)                   # thumb claw
        T = [Wp(tp_) for tp_ in tips]
        for f in range(4): Q += hd.limb(Wr, T[f], 0.055, 0.015, C['scale'], n=5, m=2)
        flank = Wp((sd * 0.75, by + 0.15, -1.55))                                                  # the membrane meets the body here
        trail = [Wr] + T + [flank]
        for f in range(len(trail) - 2):
            a_, b_ = trail[f + 1], trail[f + 2]; mid = (a_ + b_) / 2 + (Wr - (a_ + b_) / 2) * 0.14
            col = C['mem'] if f % 2 == 0 else C['mem2']
            for q in (hd.face([Wr, a_, mid], col), hd.face([Wr, mid, b_], hd.shade(col, 0.92))): Q += [q] if q else []
        q = hd.face([Wr, El, Rt, flank], C['mem2']); Q += [q] if q else []
    return [q for q in Q if q is not None]


def run(P, phase, k=1.0, stride=1.0):
    """gallop on top of a standing pose: front paws + hind feet swing in pairs, the body bobs, the head + tail counter-swing"""
    s = math.sin(phase); c = math.cos(phase); k = max(0.0, min(1.0, k)); st = 0.9 * stride
    def L(a, b): return lerp3(a, b, k)
    P['rpaw'] = L(P.get('rpaw', (0.95, 0.1, 1.45)), (0.95, 0.1 + 0.35 * max(0.0, s), 1.45 + st * c))
    P['lpaw'] = L(P.get('lpaw', (-0.95, 0.1, 1.45)), (-0.95, 0.1 + 0.35 * max(0.0, math.sin(phase + 0.5)), 1.45 + st * math.cos(phase + 0.5)))
    P['rfoot'] = L(P.get('rfoot', (0.95, 0.1, -1.25)), (0.95, 0.1 + 0.3 * max(0.0, -s), -1.25 - st * c))
    P['lfoot'] = L(P.get('lfoot', (-0.95, 0.1, -1.25)), (-0.95, 0.1 + 0.3 * max(0.0, math.sin(-phase - 0.5)), -1.25 - st * math.cos(phase + 0.5)))
    b = V(P.get('base', (0, 0, 0)), float); P['base'] = tuple(b + V((0, 0.12 * k * abs(math.sin(phase)), 0)))
    P['pitch'] = P.get('pitch', 0.0) + 0.05 * k * math.sin(phase * 2)
    P['tail'] = P.get('tail', 0.0) + 0.5 * k * math.sin(phase)
    h = P.get('head', (0.0, 1.6, 2.4)); P['head'] = (h[0], h[1] + 0.08 * k * math.sin(phase * 2 + 1.0), h[2])
    return P
