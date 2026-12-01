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

def dragon(P, pal=None):
    """P: base, yaw, head (local point of the skull centre), hyaw, hpitch, jaw 0..1, claw 0..1 (right front paw opens + lifts),
    rpaw (local), wing 0 folded .. 1 spread, flap (rad), tail (sway), eye (glow 0..1), blink, lie (0 lying .. 1 standing tall)"""
    g = lambda k, d=None: P.get(k, d)
    base = V(g('base', (0, 0, 0)), float); Rb = hd.Ry(g('yaw', 0.0)) @ hd.Rx(-g('pitch', 0.0)) @ hd.Rz(g('roll', 0.0))
    def Wp(p): return base + Rb @ V(p, float)
    Q = []; lie = g('lie', 0.0); C = dict(RED, **(pal or {}))
    by = 1.15 + 0.5 * lie
    # ---- body
    bc = Wp((0, by, -1.2))
    Q += hd.ellip(bc, Rb @ hd.Rx(0.08), (1.25, 1.05, 2.1), 18, 11, C['scale'],
                  colfn=lambda i, j, cl: (C['belly'] if i % 2 else C['belly2']) if cl[1] < -0.55 else (C['scale'] if (i + j) % 3 else C['scale2']))
    # ---- tail: a curve back and round to the right, sways
    sw = g('tail', 0.0); fly = g('fly', False)
    tp = [V((0, by - 0.1, -3.0)), V((0.2 + sw * 0.4, 0.6, -5.0)), V((2.4 + sw, 0.35, -5.8)), V((3.6 + sw * 1.4, 0.25, -4.4))]
    if fly: tp = [V((0, by - 0.05, -3.0)), V((0.35 + sw * 0.3, by + 0.05, -4.4)), V((-0.35 + sw * 0.8, by + 0.4, -5.8)), V((sw * 1.2, by + 0.75, -7.2))]
    pts = [Wp(bez(*tp, u)) for u in np.linspace(0, 1, 16)]
    Q += tube(pts, [0.62 * (1 - u) ** 1.15 + 0.03 for u in np.linspace(0, 1, 16)], C['scale'], C['belly'], n=12)
    for i in range(1, 15, 2):                                                  # tail spikes
        u = i / 15; c = Wp(bez(*tp, u)); r = 0.62 * (1 - u) ** 1.15 + 0.03
        Q.append(hd.face([c + V((0, r * 0.9, -0.14)), c + V((0, r * 0.9 + 0.12 + 0.2 * (1 - u), 0.02)), c + V((0, r * 0.9, 0.14))], C['spine']))
    # ---- neck: bezier from the shoulders to the head
    hp = V(g('head', (0.0, 1.6, 2.4)), float)
    sh = V((0, by + 0.55, 0.55)); n1 = sh + V((0, 0.9, 0.55)); n2 = hp + V((0, 0.1, -1.0))
    pts = [Wp(bez(sh, n1, n2, hp + V((0, 0, -0.25)), u)) for u in np.linspace(0, 1, 11)]
    Q += tube(pts, [0.78 - 0.46 * u for u in np.linspace(0, 1, 11)], C['scale'], C['belly'], n=16, flat=0.92, cap1=False)
    for i in range(1, 11):                                                     # neck + back ridge
        a = pts[i - 1]; b = pts[i]; d = hd.nz(b - a); u_ = hd.nz(V((0, 1.0, 0)) - d * d[1]); r = 0.78 - 0.46 * i / 10
        c = (a + b) / 2 + u_ * r * 0.92; Q.append(hd.face([c - d * 0.12, c + u_ * (0.16 + 0.1 * (1 - i / 10)) - d * 0.02, c + d * 0.12], C['spine']))
    for i in range(8):
        c = Wp((0, by + 1.02 - 0.05 * i, 0.2 - 0.42 * i)); Q.append(hd.face([c + Rb @ V((0, 0, 0.16)), c + Rb @ V((0, 0.28, 0)), c + Rb @ V((0, 0, -0.16))], C['spine']))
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
    # ---- legs (front: ik; the right paw is the claw that opens)
    claw = g('claw', 0.0)
    for sd, key in ((1, 'r'), (-1, 'l')):
        s0 = Wp((sd * 0.95, by + 0.05, 0.25))
        paw = V(g(key + 'paw', (sd * 1.05, 0.12, 1.55)), float); pw = Wp(paw)
        if key == 'r': pw = pw + V((0, 0.35 * claw, 0))
        el, wr = hd.ik2(s0, pw, 1.0, 1.0, Rb @ V((sd * 0.3, 0.2, -1.0)))
        Q += hd.ellip(s0, Rb, (0.42, 0.5, 0.5), 10, 6, C['scale'])
        Q += tube([s0 + (el - s0) * u for u in np.linspace(0, 1, 4)], [0.36, 0.33, 0.3, 0.26], C['scale'], C['belly'], n=10, cap0=False)
        Q += hd.ellip(el, Rb, (0.25, 0.25, 0.25), 8, 5, C['scale2'])
        Q += tube([el + (wr - el) * u for u in np.linspace(0, 1, 4)], [0.24, 0.2, 0.18, 0.17], C['scale'], C['belly'], n=10, cap0=False)
        Q += hd.ellip(wr + V((0, -0.02, 0)), Rb, (0.26, 0.14, 0.3), 10, 5, C['scale2'])
        op = claw if key == 'r' else 0.0
        for f in range(4):                                                     # talons: curl down onto the stone; open = lift + spread
            a = (-0.6 + 0.4 * f) * (1 + 0.6 * op)
            dirf = hd.nz(Rb @ V((math.sin(a), 0.0, math.cos(a))))
            p0 = wr + dirf * 0.22 + V((0, -0.02, 0)); p1 = p0 + dirf * 0.18 + V((0, 0.05 * op - 0.02, 0)); p2 = p1 + dirf * (0.08 + 0.06 * op) + V((0, -0.12 * (1 - op) + 0.06 * op, 0))
            Q += hd.limb(p0, p1, 0.065, 0.05, C['scale'], n=6, m=1) + hd.limb(p1, p2, 0.045, 0.006, C['claw'], n=6, m=1)
        # hind leg haunch + foot
        ft = Wp((sd * 0.85, by - 0.75, -3.0)) if fly else Wp(g(key + 'foot', (sd * 1.25, 0.12, -1.6)))
        hc_ = Wp((sd * 1.05, by - 0.2, -2.3)); Q += hd.limb(hc_ + Rb @ V((0, -0.45, 0.25)), ft + V((0, 0.1, 0.05)), 0.2, 0.13, C['scale2'], n=8, m=2) if not fly else []; Q += hd.ellip(hc_, Rb, (0.5, 0.75, 0.85), 10, 6, C['scale'], colfn=lambda i, j, cl: C['scale2'] if j % 3 == 0 else C['scale'])
        Q += hd.ellip(ft, Rb, (0.25, 0.13, 0.35), 8, 4, C['scale2'])
        for f in range(3):
            a = -0.35 + 0.35 * f; dirf = Rb @ V((math.sin(a), 0, math.cos(a))); p0 = ft + dirf * 0.3
            Q += hd.limb(p0, p0 + dirf * 0.14 + V((0, -0.1, 0)), 0.045, 0.006, C['claw'], n=5, m=1)
    # ---- wings: arm + 4 fingers + membranes. fold 0 = folded along the back, 1 = spread; flap = rotation about the body axis
    wg = g('wing', 0.0); fl = g('flap', 0.0)
    for sd in (1, -1):
        root = V((sd * 0.75, by + 0.85, -0.35)); Rf = hd.Rz(sd * fl)
        wrist_f = root + V((sd * 0.55, 0.65, -1.2)); wrist_s = root + V((sd * 2.8, 1.5, 0.2))
        wrist = root + Rf @ (lerp3(wrist_f, wrist_s, wg) - root); wrist = V(wrist)
        elbow = root + Rf @ (V(lerp3(root + V((sd * 0.45, 0.85, -0.3)), root + V((sd * 1.4, 0.9, 0.35)), wg)) - root)
        tips = []
        for f in range(4):
            tf = wrist_f + V((sd * (0.15 + 0.1 * f), -0.55 - 0.2 * f, -1.0 - 0.45 * f))
            a = 0.35 - 0.42 * f; ts = wrist_s + V((sd * 2.6 * math.cos(a), 2.4 * math.sin(a) - 0.2, -0.7 - 0.55 * f))
            tips.append(root + Rf @ (V(lerp3(tf, ts, wg)) - root))
        Wr, El = Wp(wrist), Wp(elbow); Rt = Wp(root)
        Q += hd.limb(Rt, El, 0.16, 0.12, C['scale'], n=8, m=1) + hd.limb(El, Wr, 0.12, 0.08, C['scale'], n=8, m=1) + hd.ellip(Wr, Rb, (0.1, 0.1, 0.1), 6, 4, C['scale2'])
        Q += hd.limb(Wr, Wr + (Wr - El) * 0.18, 0.06, 0.01, C['claw'], n=5, m=1)
        T = [Wp(tp_) for tp_ in tips]
        for f in range(4): Q += hd.limb(Wr, T[f], 0.055, 0.015, C['scale2'], n=5, m=2)
        trail = [Wr] + T + [Wp(root + V((0, -0.35, -1.6 - 0.3 * wg)))]
        for f in range(len(trail) - 2):                                        # membrane fans (two-sided)
            a_, b_ = trail[f + 1], trail[f + 2]; mid = (a_ + b_) / 2 + (Wr - (a_ + b_) / 2) * 0.12
            col = C['mem'] if f % 2 == 0 else C['mem2']
            for q in (hd.face([Wr, a_, mid], col), hd.face([Wr, mid, b_], hd.shade(col, 0.92))): Q += [q] if q else []
        q = hd.face([Wr, El, Rt, trail[-1]], C['mem2']); Q += [q] if q else []
    # gold dorsal scutes: a row of small plates down the neck, the back and the tail (the reference's yellow stripe)
    for i in range(9):
        c = Wp((0, by + 1.08 - 0.05 * i, 0.35 - 0.42 * i)); Q += hd.ellip(c, Rb, (0.1, 0.05, 0.13), 6, 3, C['spine'])
    for i in range(1, 14):
        u = i / 15; c = Wp(bez(*tp, u)); r = 0.62 * (1 - u) ** 1.15 + 0.03
        Q += hd.ellip(c + V((0, r * 0.92, 0)), Rb, (0.08 * (1 - u) + 0.02, 0.04, 0.1 * (1 - u) + 0.03), 6, 3, C['spine'])
    return [q for q in Q if q is not None]


def run(P, phase, k=1.0, stride=1.0):
    """gallop on top of a standing pose: front paws + hind feet swing in pairs, the body bobs, the head + tail counter-swing"""
    s = math.sin(phase); c = math.cos(phase); k = max(0.0, min(1.0, k)); st = 0.9 * stride
    def L(a, b): return lerp3(a, b, k)
    P['rpaw'] = L(P.get('rpaw', (1.05, 0.12, 1.55)), (1.05, 0.12 + 0.35 * max(0.0, s), 1.55 + st * c))
    P['lpaw'] = L(P.get('lpaw', (-1.05, 0.12, 1.55)), (-1.05, 0.12 + 0.35 * max(0.0, math.sin(phase + 0.5)), 1.55 + st * math.cos(phase + 0.5)))
    P['rfoot'] = L(P.get('rfoot', (1.25, 0.12, -1.6)), (1.25, 0.12 + 0.3 * max(0.0, -s), -1.6 - st * c))
    P['lfoot'] = L(P.get('lfoot', (-1.25, 0.12, -1.6)), (-1.25, 0.12 + 0.3 * max(0.0, math.sin(-phase - 0.5)), -1.6 - st * math.cos(phase + 0.5)))
    b = V(P.get('base', (0, 0, 0)), float); P['base'] = tuple(b + V((0, 0.12 * k * abs(math.sin(phase)), 0)))
    P['pitch'] = P.get('pitch', 0.0) + 0.05 * k * math.sin(phase * 2)
    P['tail'] = P.get('tail', 0.0) + 0.5 * k * math.sin(phase)
    h = P.get('head', (0.0, 1.6, 2.4)); P['head'] = (h[0], h[1] + 0.08 * k * math.sin(phase * 2 + 1.0), h[2])
    return P
