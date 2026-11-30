"""WHY DO MONSTERS LEVEL UP WITH YOU? (Insert Disc 2, 30 Nov 2026) ~68 s final (x1.2 after), nightkit HD, 9:16. Brief: briefs/monsters_level.md (v2).
Second "Roblox like" format story: a monster is exactly as strong (= level = SIZE) as whoever it is looking at. Pip (LV 1, ladle + pot) makes the
Demon King look at him (KLANG) -> LV 1, chicken size; the knight's charge makes him regrow, the second KLANG + the pot trap him (LV 0 in the dark);
the third KLANG ends the knight's 3-day rat fight; everyone looks at Pip; at night the lid lifts and the eyes look at the VIEWER -> frame 0.
Visual grammar: red dashed LOOK LINE eyes -> target, the LV number flies along it, the monster scales FROM THE FEET to the copied level.
Flash-forward (S2) + memory flash (S9) share one tape look: sepia, scanlines, wobble in/out, blinking >> LATER / << LAST SPRING label.
Voices: tools/tts/ml.py (Enes clone). Reuses dragon_taxes square / houses / knight / kid / villagers / small dragon, boss_wanted boss (recoloured).
New: HD rat (rearing, any scale), Demon King scale + crown slip, ladle, pot, crib + baby, barrels, roof fire, inn kitchen, look lines, tape FX.
Render in sequences:  python tools/render_seq.py examples/monsters_level.py --prefix ml --seqs s1,s2,s3,s4,s5 / --master <out>
Stills: TEST=seq python examples/monsters_level.py -> test_ml.png  (TEST=1.0,2.0 for build seconds)   ASSET=1 -> asset sheet"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font
import dragon_taxes as dtx

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3, mixc = dtx.hsh, dtx.lerp, dtx.lerp3, dtx.mixc
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def angl(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
def F(x): return round(x * 1.2, 4)
def wl(P, loc): return tuple(V(P['base'], float) + hd.Ry(P.get('yaw', 0.0)) @ V(loc, float))
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'

def scale_faces(Q, o, s):
    """uniform scale of a face list about the point o (the feet): normals stay, points + centres move"""
    if abs(s - 1.0) < 1e-6: return Q
    o = V(o, float); out = []
    for q in Q:
        if not q: continue
        q = dict(q); q['p'] = [tuple(o + (V(p) - o) * s) for p in q['p']]; q['c'] = o + (V(q['c']) - o) * s; out.append(q)
    return out
def emit(Q):
    for q in Q:
        if q: q['emit'] = True
    return Q

# =====================================================================================================================
#                                                      CAST
# =====================================================================================================================
PIP = hd.spec(h=1.42, build=0.84, skin=(232, 188, 152), hair=(176, 110, 56), hair_style='messy', eye=(80, 110, 150),
              tunic=(150, 132, 100), tunic2=(124, 108, 82), skirt=0.18, pants=(96, 80, 60), boots=(80, 56, 40), belt=(80, 58, 40), apron=(232, 224, 206))
BULLY = hd.spec(h=1.7, build=1.16, skin=(214, 166, 128), hair=(60, 40, 28), hair_style='short', eye=(70, 60, 50), brow=(50, 34, 26),
                tunic=(150, 60, 48), tunic2=(124, 48, 38), sleeves='short', skirt=0.2, pants=(70, 60, 50), boots=(56, 42, 32))
BABY = hd.spec(h=0.74, build=1.2, skin=(240, 200, 170), hair=(220, 180, 120), hair_style='short', eye=(80, 120, 170),
               tunic=(236, 230, 214), tunic2=(220, 214, 196), sleeves='long', skirt=0.1, pants=(236, 230, 214), boots=(236, 230, 214))
VILS = [dtx.VIL1, dtx.VIL2, dtx.VIL3]
DEMON_H = 2.9
DEMON = hd.spec(h=DEMON_H, build=1.24, skin=(168, 58, 50), hair=(60, 20, 20), hair_style='bald', eye=(255, 210, 80), brow=(40, 14, 14),
                lip=(90, 30, 30), tunic=(40, 20, 22), tunic2=(30, 14, 16), skirt=0.5, pants=(34, 18, 20), boots=(24, 12, 14),
                belt=(110, 24, 28), buckle=(230, 196, 110), gloves=(46, 22, 24), cloak=(34, 14, 16), cloak_len=1.1, collar=(150, 30, 34))
DBLK = (34, 22, 26); DRED = (150, 34, 36); DRED_D = (112, 24, 28); DGOLD = (236, 198, 96); HORN = (226, 214, 190); HORN_D = (176, 164, 140)
def knight(P): return dtx.knight(P)

def demon(P, s=1.0, crown_slip=0.0):
    """the Demon King: HD human (dark red skin, near-black armour) + spiked red pauldrons + a chest gem + a horned gold crown.
    s = level scale (from the feet); crown_slip 0..1 slides the crown down over the eyes (the LV 1 joke)"""
    Q = hd.human(DEMON, P); RW = P['_RW']; ch = P['_chest']; RH = P['_RH']; hc = P['_head']; k = DEMON_H / 1.78; bw = DEMON['build']
    for sd in (1, -1):
        c = ch + RW @ V((sd * 0.2 * bw, 0.07 * k, -0.01))
        Q += hd.ellip(c, RW @ hd.Rz(-sd * 0.3), (0.12 * bw, 0.085, 0.12), 10, 5, DRED, v1=PI * 0.6, colfn=lambda i, j, cl: DRED_D if i == 2 else DRED)
        Q += hd.ellip(c + RW @ V((sd * 0.02, -0.02, 0)), RW @ hd.Rz(-sd * 0.3), (0.125 * bw, 0.03, 0.125), 10, 2, DGOLD, v0=PI * 0.5, v1=PI * 0.62)
        for j in range(2): Q += hd.limb(c + RW @ V((sd * (0.02 + 0.05 * j), 0.05, 0)), c + RW @ V((sd * (0.1 + 0.06 * j), 0.22 - 0.04 * j, -0.02)), 0.032, 0.004, HORN_D, n=6, m=1)
    Q += hd.ellip(ch + RW @ V((0, -0.03, 0.04)), RW, (0.19 * bw, 0.19, 0.11 * bw), 12, 6, DBLK, keep=lambda c: c[2] > 0.0, colfn=lambda i, j, cl: (64, 30, 34) if (j % 6 == 0) else DBLK)
    Q += emit(hd.decal(ch + RW @ V((0, 0.0, 0.11 * bw + 0.045)), RW @ V((0, 0, 1.0)), RW @ V((0, 1.0, 0)), 0.04, 0.055, (255, 80, 40), lift=0.004))
    rx, ry, rz = 0.09 * k, 0.116 * k, 0.103 * k
    dy = -0.1 * k * crown_slip                                                                       # the crown slides down over the eyes
    def L(x, y, z): return hc + RH @ V((x, y + dy, z))
    sc_ = 1.0 + 0.25 * crown_slip                                                                    # (and looks too big for the tiny head)
    Q += hd.limb(L(0, 0.062 * k, -0.006 * k), L(0, 0.088 * k, -0.01 * k), rz * 1.0 * sc_, rz * 0.96 * sc_, DGOLD, n=16, m=1, ref=RH @ V((0, 0, 1.0)), flat=0.9)
    for a in (-0.9, -0.45, 0.0, 0.45, 0.9):
        p = L(rx * sc_ * math.sin(a), 0.088 * k, rz * sc_ * 0.98 * math.cos(a)); Q += hd.limb(p, p + RH @ V((0, 0.045 * k, 0)), 0.013 * k, 0.002, DGOLD, n=4, m=1)
    Q += emit(hd.bx(L(0, 0.076 * k, rz * sc_), RH, (0.013 * k, 0.013 * k, 0.006), (255, 60, 50)))
    for sd in (1, -1):                                                                               # horns from the temples, up and out
        pts = [L(sd * rx * 0.85, 0.04 * k, -0.01 * k), L(sd * rx * 1.4, 0.1 * k, -0.03 * k), L(sd * rx * 1.7, 0.2 * k, -0.06 * k), L(sd * rx * 1.6, 0.3 * k, -0.09 * k)]
        rr = [0.032 * k, 0.025 * k, 0.016 * k, 0.004]
        for i in range(3): Q += hd.limb(pts[i], pts[i + 1], rr[i], rr[i + 1], HORN if i % 2 == 0 else HORN_D, n=7, m=1)
    Q = [q for q in Q if q]
    if s != 1.0:
        o = V(P['base'], float); Q = scale_faces(Q, o, s)
        for key in ('_head', '_chest', '_rwrist', '_lwrist', '_neck'): P[key] = o + (V(P[key]) - o) * s
    return Q
def flame_sword(hilt, d, up, s=1.0, lit=1.0):
    Q = hd.sword(tuple(hilt), tuple(d), tuple(up), col=(70, 60, 64), grip=(40, 20, 24), guard=DGOLD, length=1.15 * s)
    if lit > 0.05:                                                                                   # a flickering flame along the blade
        d = nz(d); u, v = hd.frame_for(d, up)
        for i in range(7):
            c = V(hilt, float) + d * (0.2 + 0.14 * i) * s; ph = hsh(i, 3) * 6
            Q += emit(hd.ellip(tuple(c), np.column_stack([u, d, v]), (0.05 * s * lit, 0.11 * s, 0.03 * s * lit), 6, 3, (255, 150 + int(60 * hsh(i, 4)), 50)))
    return Q

# ---------------- the rat (one model, any size; rear 0 on all fours .. 1 standing up) ----------------
FUR = (128, 112, 102); FUR2 = (104, 90, 82); BELLY = (182, 168, 150); PINK = (230, 156, 156); PINK_D = (196, 120, 124)
def rat(P, s=1.0):
    """P: base (between the hind feet), yaw, rear 0..1, hpitch (head nod), jaw 0..1, rpaw / lpaw (rat-local hand targets, metres at s=1),
    tail (sway), eye (red glow 0..1), grime 0..1. Returns faces; P['_mouth'] (world bite point), P['_head'], P['_eyes'] are set."""
    g = lambda k, d=None: P.get(k, d)
    base = V(g('base', (0, 0, 0)), float); Ry_ = hd.Ry(g('yaw', 0.0)); rear = g('rear', 1.0)
    th = lerp(0.12, 1.2, rear)                                                                      # body axis pitch (0 = level)
    ax = V((0, math.sin(th), math.cos(th))); upn = V((0, math.cos(th), -math.sin(th)))
    hip = V((0, lerp(0.62, 0.55, rear), lerp(-0.6, -0.05, rear)))
    def Wp(p): return base + Ry_ @ V(p, float)
    Rbody = Ry_ @ np.column_stack([V((1.0, 0, 0)), upn, ax])                                        # local x, y=upn, z=axis
    Q = []; gr = g('grime', 0.0); fur = mixc(FUR, (96, 84, 72), gr); fur2 = mixc(FUR2, (78, 66, 58), gr)
    bc = hip + ax * 0.62
    Q += hd.ellip(Wp(bc), Rbody, (0.5, 0.48, 0.78), 16, 10, fur, colfn=lambda i, j, cl: (BELLY if cl[1] < -0.25 else (fur if (i + j) % 3 else fur2)))
    sh = hip + ax * 1.18
    Q += hd.ellip(Wp(sh), Rbody, (0.42, 0.4, 0.36), 12, 8, fur, colfn=lambda i, j, cl: BELLY if cl[1] < -0.2 else fur)
    # head: forward + a little down from the shoulders, snout along the head direction
    hp = g('hpitch', 0.0); hdir = nz(V((0, math.sin(-0.25 + hp - 0.6 * rear * 0.0), math.cos(-0.25 + hp))))
    hc = sh + ax * 0.32 + V((0, 0.12, 0.18)); RHl = np.column_stack([V((1.0, 0, 0)), nz(np.cross(hdir, V((1.0, 0, 0)))), hdir]); RH = Ry_ @ RHl
    Q += hd.ellip(Wp(hc), RH, (0.27, 0.25, 0.3), 14, 8, fur, colfn=lambda i, j, cl: BELLY if cl[1] < -0.12 else fur)
    def HP(x, y, z): return Wp(hc + RHl @ V((x, y, z)))
    Q += hd.ellip(HP(0, -0.04, 0.3), RH, (0.15, 0.13, 0.24), 12, 6, fur, colfn=lambda i, j, cl: BELLY if cl[1] < -0.05 else fur)     # snout
    Q += hd.ellip(HP(0, 0.0, 0.53), RH, (0.06, 0.05, 0.04), 8, 4, PINK_D)                                                   # nose
    ja = 0.35 * g('jaw', 0.0)
    Q += hd.ellip(HP(0, -0.13 - 0.06 * ja, 0.32), RH @ hd.Rx(ja), (0.1, 0.05, 0.16), 10, 4, BELLY)                          # lower jaw
    for sd in (1, -1):                                                                                                     # buck teeth
        Q += hd.bx(HP(sd * 0.028, -0.115, 0.47), RH, (0.024, 0.055, 0.012), (246, 238, 214))
        ec = HP(sd * 0.15, 0.1, 0.2); n = nz(Ry_ @ RHl @ V((sd * 0.7, 0.3, 0.6)))
        ey = g('eye', 0.0)
        Q += emit(hd.ellip(ec, RH, (0.045, 0.05, 0.035), 8, 4, mixc((20, 14, 14), (255, 40, 40), ey))) if ey > 0.2 else hd.ellip(ec, RH, (0.045, 0.05, 0.035), 8, 4, (20, 14, 14))
        Q += hd.decal(ec + n * 0.04, n, RH @ V((0, 1.0, 0)), 0.02, 0.02, (250, 250, 250), lift=0.004)
        ear = HP(sd * 0.17, 0.25, -0.02)                                                                                    # big round ears
        Q += hd.ellip(ear, RH @ hd.Rz(-sd * 0.35) @ hd.Rx(-0.2), (0.16, 0.16, 0.035), 12, 4, fur)
        Q += hd.ellip(ear + RH @ V((0, 0, 0.022)), RH @ hd.Rz(-sd * 0.35) @ hd.Rx(-0.2), (0.12, 0.12, 0.02), 10, 3, PINK)
        for j in range(3):                                                                                                  # whiskers
            a = HP(sd * 0.1, -0.02 + 0.03 * j, 0.44); b = a + Ry_ @ RHl @ V((sd * 0.34, 0.05 - 0.05 * j, -0.05))
            Q += hd.limb(a, b, 0.006, 0.003, (60, 52, 48), n=3, m=1)
    P['_mouth'] = HP(0, -0.11, 0.5); P['_head'] = HP(0, 0.2, 0.0); P['_eyes'] = HP(0, 0.1, 0.25)
    # front legs (arms when rearing): shoulder -> paw target
    for sd, key in ((1, 'r'), (-1, 'l')):
        s0 = sh + V((sd * 0.3, -0.12, 0.08))
        tgt = V(g(key + 'paw', (sd * 0.28, 0.06, sh[2] + 0.3) if rear < 0.5 else (sd * 0.3, sh[1] - 0.55, sh[2] + 0.35)), float)
        el, wr = hd.ik2(Wp(s0), Wp(tgt), 0.38, 0.36, Ry_ @ V((sd * 0.4, -0.6, -0.4)))
        Q += hd.limb(Wp(s0), el, 0.13, 0.09, fur, n=8, m=2) + hd.limb(el, wr, 0.09, 0.06, fur, n=8, m=2)
        Q += hd.ellip(wr, Ry_, (0.07, 0.045, 0.08), 8, 4, PINK)
        for j in range(3): Q += hd.limb(wr, wr + Ry_ @ V((sd * 0.02 * (j - 1), -0.03, 0.07)), 0.018, 0.008, PINK_D, n=4, m=1)
        P['_' + key + 'paw'] = wr
    # hind legs: big thighs, long feet flat on the ground
    for sd in (1, -1):
        th_c = hip + V((sd * 0.34, 0.02, 0.05))
        Q += hd.ellip(Wp(th_c), Ry_ @ hd.Rx(-0.4 * rear), (0.2, 0.3, 0.3), 10, 6, fur)
        kn = th_c + V((0, -0.22, 0.12)); an = V((sd * 0.36, 0.08, hip[2] - 0.12))
        Q += hd.limb(Wp(kn), Wp(an), 0.1, 0.06, fur, n=8, m=2)
        Q += hd.ellip(Wp(an + V((0, -0.03, 0.16))), Ry_, (0.08, 0.04, 0.22), 8, 4, PINK)
    # tail: from the rump along the ground, curling to one side
    sw = g('tail', 0.0); r0 = hip + V((0, -0.05, -0.32))
    tp = [r0, V((0.1 + sw * 0.3, 0.12, r0[2] - 0.7)), V((0.6 + sw, 0.05, r0[2] - 1.3)), V((1.1 + sw * 1.2, 0.05, r0[2] - 1.0))]
    pts = [Wp(dtx.bez(*tp, u)) for u in np.linspace(0, 1, 12)]
    Q += dtx.tube(pts, [0.075 * (1 - u) + 0.012 for u in np.linspace(0, 1, 12)], PINK, PINK_D, n=8)
    P['_tailtip'] = pts[-1]; P['_tail'] = pts
    Q = [q for q in Q if q]
    if s != 1.0:
        Q = scale_faces(Q, base, s)
        for key in ('_mouth', '_head', '_eyes', '_rpaw', '_lpaw', '_tailtip'): P[key] = base + (V(P[key]) - base) * s
    return Q

# ---------------- props ----------------
IRON = (96, 94, 104); IRON_D = (62, 60, 68); IRON_L = (150, 148, 158); WOOD = (130, 92, 58); WOOD_D = (98, 68, 42)
POT_R = 0.25; POT_H = 0.34
POT_PROF = [(0.13, 0.0), (0.2, 0.035), (0.243, 0.1), (0.252, 0.17), (0.243, 0.245), (0.222, 0.3), (0.226, 0.322), (0.238, POT_H)]
def pot(c, R=None, lid=None, chain=False, stew=True):
    """the iron cauldron: c = centre of the bottom, R = orientation (upside down = Rx(pi) about its middle).
    v3 (Enes: 'the pot still looks bad'): round belly + neck + thick light rolled rim, 24 sides, lighter iron with a dark band, real loop handles"""
    R = np.eye(3) if R is None else R; c = V(c, float)
    def cf(i, j): return IRON_D if j in (0, 5) else (hd.shade(IRON, 1.12) if j in (2, 3) else IRON)
    Q = hd.lathe(tuple(c), R, POT_PROF, 24, IRON, colfn=cf, cap0=True, cap1=False)
    for k_ in range(24):                                                                                                   # rolled rim (a light ring)
        a0 = 2 * PI * k_ / 24; a1 = 2 * PI * (k_ + 1) / 24
        p0 = c + R @ V((0.236 * math.cos(a0), POT_H + 0.004, 0.236 * math.sin(a0))); p1 = c + R @ V((0.236 * math.cos(a1), POT_H + 0.004, 0.236 * math.sin(a1)))
        Q += hd.limb(tuple(p0), tuple(p1), 0.017, 0.017, IRON_L, n=5, m=1)
    Q += hd.lathe(tuple(c), R, [(0.222, POT_H - 0.004), (0.215, 0.2), (0.17, 0.05)], 24, (30, 28, 32), cap0=False, cap1=True)   # the inside (dark)
    if stew: Q += hd.poly_decal(tuple(c + R @ V((0, POT_H - 0.1, 0))), tuple(R @ V((0, 1.0, 0))), tuple(R @ V((0, 0, 1.0))),
                                [(0.214 * math.cos(a), 0.214 * math.sin(a)) for a in np.linspace(0, 2 * PI, 19)[:-1]], (168, 104, 52), lift=0.0)
    for sd in (1, -1):                                                                                                     # loop handles (lug + half ring)
        Q += hd.bx(tuple(c + R @ V((sd * 0.24, POT_H - 0.045, 0))), R, (0.025, 0.028, 0.035), IRON_D)
        pts = [c + R @ V((sd * (0.255 + 0.06 * math.sin(PI * u)), POT_H - 0.045, 0.05 * math.cos(PI * u))) for u in np.linspace(0, 1, 6)]
        for p0, p1 in zip(pts[:-1], pts[1:]): Q += hd.limb(tuple(p0), tuple(p1), 0.014, 0.014, IRON_L, n=5, m=1)
    if lid is not None:                                                                                                    # lid lift (m) + tilt
        lc = c + R @ V((0, POT_H + 0.01 + lid[0], 0)); RL = R @ hd.Rz(lid[1])
        Q += hd.lathe(tuple(lc), RL, [(0.25, 0.0), (0.2, 0.05), (0.04, 0.07)], 24, IRON, cap0=True, cap1=False)
        Q += hd.ellip(tuple(lc + RL @ V((0, 0.085, 0))), RL, (0.04, 0.03, 0.04), 8, 4, IRON_L)
    if chain:
        for sd in (1, -1):
            for j in range(6):
                p = c + R @ V((sd * (0.27 - 0.045 * j), POT_H + 0.05 + 0.02 * (j % 2), 0.0 + 0.02 * (j % 2)))
                Q += hd.ellip(tuple(p), hd.Rx(j * 1.2), (0.03, 0.018, 0.008), 6, 3, (120, 118, 124))
    return [q for q in Q if q]
def pot_handle(c, R=None, sd=-1):
    R = np.eye(3) if R is None else R; return V(c, float) + R @ V((sd * 0.32, POT_H - 0.055, 0))
def ladle(hand, d, up=(0, 1.0, 0)):
    """hand = grip point, d = handle direction (towards the bowl)"""
    d = nz(d); h = V(hand, float); a = h - d * 0.08; b = h + d * 0.42
    Q = hd.limb(tuple(a), tuple(b), 0.016, 0.014, WOOD, n=6, m=1)
    u, v = hd.frame_for(d, up); R = np.column_stack([u, d, v])
    bowl = b + d * 0.07
    Q += hd.ellip(tuple(bowl), R, (0.085, 0.06, 0.085), 10, 5, (170, 172, 180))
    return Q, bowl
def barrel(c, s=1.0, open_top=False):
    c = V(c, float)
    prof = [(0.3 * s, 0.0), (0.35 * s, 0.25 * s), (0.36 * s, 0.45 * s), (0.35 * s, 0.65 * s), (0.3 * s, 0.9 * s)]
    Q = hd.lathe(tuple(c), np.eye(3), prof, 14, (140, 98, 60), colfn=lambda i, j: (90, 80, 76) if j in (0, 3) else ((140, 98, 60) if i % 2 else (124, 86, 52)), cap1=not open_top)
    if open_top: Q += hd.poly_decal(tuple(c + V((0, 0.89 * s, 0))), (0, 1.0, 0), (0, 0, 1.0), [(0.29 * s * math.cos(a), 0.29 * s * math.sin(a)) for a in np.linspace(0, 2 * PI, 15)[:-1]], (20, 16, 14), lift=0.0)
    return Q
CRIB = V((2.5, 0.0, 0.1))
def crib():
    c = CRIB; Q = []; WD = (210, 186, 150)
    Q += hd.bx(tuple(c + V((0, 0.42, 0))), np.eye(3), (0.42, 0.04, 0.3), WD)
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.bx(tuple(c + V((sx * 0.42, 0.42, sz * 0.3))), np.eye(3), (0.03, 0.42, 0.03), hd.shade(WD, 0.9))
        Q += hd.bx(tuple(c + V((sx * 0.42, 0.82, 0))), np.eye(3), (0.025, 0.025, 0.3), WD)
    for sz in (-1, 1): Q += hd.bx(tuple(c + V((0, 0.82, sz * 0.3))), np.eye(3), (0.42, 0.025, 0.025), WD)
    for i in range(7):                                                                                                     # bars on the long sides
        x = -0.36 + 0.12 * i
        for sz in (-1, 1): Q += hd.limb((c[0] + x, 0.44, c[2] + sz * 0.3), (c[0] + x, 0.8, c[2] + sz * 0.3), 0.012, 0.012, WD, n=4, m=1)
    Q += hd.bx(tuple(c + V((0, 0.48, 0))), np.eye(3), (0.39, 0.03, 0.27), (230, 222, 236))                                 # mattress
    return Q
def rattle(hand, d):
    d = nz(d); h = V(hand, float); b = h + d * 0.12
    Q = hd.limb(tuple(h - d * 0.03), tuple(b), 0.012, 0.012, (240, 200, 90), n=5, m=1)
    Q += hd.ellip(tuple(b + d * 0.05), np.eye(3), (0.055, 0.055, 0.055), 8, 5, (240, 100, 120))
    return Q, b + d * 0.05

# =====================================================================================================================
#                                                      SETS
# =====================================================================================================================
GATE_Z = dtx.GATE_Z
INN_HOUSE = (-5.4, 2.0); DOOR = V((-3.79, 0.0, 2.88))
HOUSES = ((INN_HOUSE[0], INN_HOUSE[1], -PI / 2, 4.0, 3.2, 2.8, (206, 192, 160), (150, 70, 52)),
          (-5.2, 6.2, -PI / 2 - 0.1, 3.4, 3.0, 2.6, (196, 184, 156), (120, 64, 50)),
          (5.6, 3.0, PI / 2, 4.4, 3.2, 3.0, (210, 196, 166), (136, 76, 56)), (5.3, 7.0, PI / 2 + 0.1, 3.2, 3.0, 2.6, (200, 188, 160), (110, 70, 56)),
          (-5.6, -2.6, -PI / 2, 3.6, 3.2, 2.7, (200, 186, 158), (126, 72, 54)), (5.7, -1.8, PI / 2, 3.6, 3.2, 2.8, (204, 190, 162), (140, 66, 50)),
          (-1.2, -7.0, 0.0, 5.0, 3.4, 3.2, (204, 190, 162), (140, 66, 50)))
BARRELS = [V((-3.0, 0.0, 4.25)), V((-2.45, 0.0, 4.6)), V((2.4, 0.0, 4.4))]                     # [0] the bully hides behind, [2] the rat's barrel (open)
STOVE = V((-3.05, 0.0, 2.45)); STOVE_H = 0.42                                                       # the pot on a stone hearth by the inn door
def square_set():
    Q = dtx.ground(-12, 12, -8, GATE_Z + 0.4, 0.55, [(150, 138, 120), (136, 126, 110), (160, 146, 126), (128, 118, 104)], seed=11)
    Q += dtx.ground(-30, 30, GATE_Z + 0.4, 70, 2.0, [(96, 124, 70), (104, 132, 74), (88, 116, 66)], seed=12)
    for j in range(30):
        z0 = GATE_Z + 0.4 + j * 2.0; z1 = z0 + 2.0; xo = 2.0 * math.sin(z0 / 14)
        Q.append(hd.face([(xo - 1.3, 0.01, z0), (xo - 1.3, 0.01, z1), (2.0 * math.sin(z1 / 14) + 1.3, 0.01, z1), (xo + 1.3, 0.01, z0)], hd.shade((166, 146, 112), 0.92 + 0.1 * hsh(j, 2))))
    for hs in HOUSES: Q += dtx.house(*hs)
    Q += hd.decal(tuple(DOOR + V((-0.005, 0.97, 0))), (1.0, 0, 0), (0, 1, 0), 0.74, 1.86, (34, 24, 20), lift=0.004)
    Q += hd.bx(tuple(DOOR + V((0.36, 0.97, 0.37 + 0.36))), hd.Ry(-1.2), (0.36, 0.95, 0.025), (96, 64, 40))
    Q += hd.bx(tuple(DOOR + V((0.25, 2.35, -0.2))), np.eye(3), (0.02, 0.22, 0.42), (110, 78, 48))                      # INN sign board (text = overlay-free decal)
    Q += hd.decal(tuple(DOOR + V((0.275, 2.35, -0.2))), (1.0, 0, 0), (0, 1, 0), 0.7, 0.3, (226, 196, 120), lift=0.004)
    SG = (140, 134, 126)
    for sx in (-1, 1):
        Q += hd.bx((sx * 1.7, 1.3, GATE_Z), np.eye(3), (0.3, 1.3, 0.3), SG) + hd.bx((sx * 1.7, 2.66, GATE_Z), np.eye(3), (0.36, 0.08, 0.36), hd.shade(SG, 0.9))
        Q += hd.bx((sx * 2.9, 0.55, GATE_Z), np.eye(3), (0.9, 0.55, 0.22), hd.shade(SG, 0.95))
    Q += hd.bx((0, 2.85, GATE_Z), np.eye(3), (2.1, 0.12, 0.15), (90, 64, 44))
    Q += hd.lathe((2.0, 0, -2.4), np.eye(3), [(0.62, 0), (0.62, 0.5), (0.5, 0.52)], 14, (150, 142, 130), cap1=True)
    for i, b in enumerate(BARRELS): Q += barrel(b, 1.0, open_top=(i == 2))
    Q += crib()
    Q += hd.bx(tuple(STOVE + V((0, STOVE_H / 2, 0))), np.eye(3), (0.27, STOVE_H / 2, 0.27), (118, 112, 104))            # stone hearth (the pot stands on it)
    Q += hd.bx(tuple(STOVE + V((0, STOVE_H - 0.015, 0))), np.eye(3), (0.29, 0.02, 0.29), (92, 88, 84))
    Q += emit(hd.decal(tuple(STOVE + V((0.0, 0.17, -0.272))), (0, 0, -1.0), (0, 1, 0), 0.26, 0.17, (236, 112, 40)))          # the fire hole (glows)
    for i in range(14):
        x = -26 + 52 * hsh(i, 3); z = 22 + 40 * hsh(i, 4)
        if abs(x) < 4: continue
        Q += dtx.tree(x, z, 4 + 3 * hsh(i, 5), col=(60, 92, 56), trunk=(80, 60, 40), seed=i + 30)
    return [q for q in Q if q]
def chair(c, yaw, top):
    """a kitchen chair: seat top at `top`, the backrest behind (local -z)"""
    R = hd.Ry(yaw); c = V(c, float); WL = (176, 128, 84); WLD = (138, 98, 62); Q = []
    def P(x, y, z): return tuple(c + R @ V((x, y, z)))
    Q += hd.bx(P(0, top - 0.02, -0.04), R, (0.22, 0.02, 0.21), WL)
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.bx(P(sx * 0.19, (top - 0.04) / 2, -0.04 + sz * 0.18), R, (0.022, (top - 0.04) / 2, 0.022), WLD)
        Q += hd.bx(P(sx * 0.19, top + 0.24, -0.23), R, (0.022, 0.26, 0.022), WLD)                      # back posts
    Q += hd.bx(P(0, top + 0.4, -0.23), R, (0.21, 0.07, 0.018), WL) + hd.bx(P(0, top + 0.18, -0.23), R, (0.21, 0.03, 0.018), WL)
    return Q
KIT = V((0.0, 0.0, 30.0))                                                                          # the inn kitchen (far away, own lights)
def kitchen_set():
    c = KIT; Q = []
    for i in range(10):                                                                                # plank floor
        x0 = -2.5 + 0.5 * i; Q.append(hd.face([(c[0] + x0, 0.0, c[2] - 2.5), (c[0] + x0, 0.0, c[2] + 2.0), (c[0] + x0 + 0.5, 0.0, c[2] + 2.0), (c[0] + x0 + 0.5, 0.0, c[2] - 2.5)], hd.shade((110, 76, 48), 0.85 + 0.2 * hsh(i, 61))))
    for i in range(6):                                                                                 # stone back wall + side walls
        for j in range(5):
            Q += hd.bx(tuple(c + V((-2.5 + 0.84 * i + 0.42 * (j % 2), 0.3 + 0.6 * j, 2.05))), np.eye(3), (0.41, 0.29, 0.05), hd.shade((120, 110, 100), 0.8 + 0.25 * hsh(i * 7 + j, 62)))
    for sx in (-1, 1): Q += hd.bx(tuple(c + V((sx * 2.55, 1.5, 0.0))), np.eye(3), (0.05, 1.5, 2.5), (100, 90, 82))
    Q += hd.bx(tuple(c + V((0.0, 0.42, 1.55))), np.eye(3), (0.75, 0.42, 0.42), (96, 88, 84))           # the stove
    Q += hd.bx(tuple(c + V((0.0, 0.86, 1.55))), np.eye(3), (0.78, 0.03, 0.45), (60, 56, 56))
    Q += emit(hd.decal(tuple(c + V((0.0, 0.25, 1.125))), (0, 0, -1.0), (0, 1, 0), 0.3, 0.14, (220, 96, 36)))        # fire hole
    Q += chair(c + V((-1.3, 0.0, 0.9)), PI * 0.82, 0.36)                                               # Pip's chair (he sits on it at the end)
    Q += hd.bx(tuple(c + V((1.35, 0.8, 1.2))), np.eye(3), (0.5, 0.04, 0.4), WOOD)                     # table + candle
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.bx(tuple(c + V((1.35 + sx * 0.44, 0.4, 1.2 + sz * 0.34))), np.eye(3), (0.035, 0.4, 0.035), WOOD_D)
    Q += hd.limb(tuple(c + V((1.2, 0.84, 1.0))), tuple(c + V((1.2, 1.02, 1.0))), 0.03, 0.03, (236, 226, 200), n=6, m=1)
    Q += emit(hd.ellip(tuple(c + V((1.2, 1.07, 1.0))), np.eye(3), (0.018, 0.04, 0.018), 6, 4, (255, 210, 120)))
    for i in range(6): Q += hd.ellip(tuple(c + V((-1.8 + 0.18 * i, 0.12, 1.7))), np.eye(3), (0.09, 0.09, 0.09), 8, 5, (170, 140, 80))   # potatoes in a heap
    return [q for q in Q if q]
_SET = {}
def get_set(n):
    if n not in _SET: _SET[n] = square_set() if n == 'sq' else (kitchen_set() if n == 'kit' else dtx.sky_set())
    return _SET[n]

# =====================================================================================================================
#                                                      TIMELINE (build seconds; final = build / 1.2)
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'ml', 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(25)]
LEAD = {'00': 0.15, '01': 0.45, '02': 0.5, '04': 0.35, '06': 0.6, '07': 0.45, '08': 0.4, '09': 1.3, '10': 0.1, '11': 0.25, '13': 1.1, '14': 3.75,
        '15': 0.75, '16': 2.5, '17': 0.7, '18': 0.25, '19': 0.55, '20': 1.5, '21': 3.3, '22': 0.5, '23': 0.9, '24': 1.6}
GAP = {k: 0.2 for k in KEYS}; GAP.update({'02': 0.35, '21': 0.45, '03': 0.35, '05': 0.15, '07': 0.2, '09': 0.1, '12': 0.25, '24': 0.5})
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def we(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][1]
def wt(k, word):
    """start time of the first word in line k that starts with `word` (case-free)"""
    for a, b, w in SCR['words'][k]:
        if w.lower().strip(",.!?'").startswith(word.lower()): return T0[k] + a
    return T0[k]
DUR = round(tend('24') + GAP['24'], 3); N = int(round(DUR * FPS))
def fr(x): return int(round(x * FPS))
# ---- beats
T_SHOVE = (T0['00'] + 2.0, T0['00'] + 2.6)                       # the rat shoves the knight back a step (frame 0 action)
T_FF = (tend('00') + 0.1, tend('01') + 0.25)                    # flash-forward (tape in / freeze / tape out)
T_FREEZE = we('01', 0) - 0.9
T_SHOVE2 = (tend('03') + 0.0, tend('03') + 0.55)                 # day 3: another shove
T_BLOOK = wt('04', 'looked') - 0.1                               # the dragon looks at the baby: LV 40 -> 1
T_BSHR = (T_BLOOK + 0.2, T_BLOOK + 0.85)
T_BONK = T0['05'] + 0.12; T_POOF = T_BONK + 0.22
T_BULLY = (T0['07'] - 1.3, tend('07') + 0.6)                     # the bully walks past Pip (shoulders him on the way)
BULLY_A = (-2.3, 0.0, 1.25); BULLY_B = (-2.55, 0.0, 4.7)
def _bump_t():
    for i in range(400):
        tt = T_BULLY[0] + (T_BULLY[1] - T_BULLY[0]) * i / 399; u = sm(seg01(tt, *T_BULLY))
        if BULLY_A[2] + (BULLY_B[2] - BULLY_A[2]) * u >= 2.85: return tt
    return T_BULLY[0] + 1.0
T_BUMP = _bump_t()
T_FALL = (T0['08'] + 0.25, tend('08') + 0.45)                    # the fireball comes down
T_LAND = T_FALL[1]
T_STEP = (T0['10'] - 0.7, T0['10'] + 0.1)                        # the knight steps up
T_LOOK1 = T0['11'] + 0.1                                         # the look line locks on the knight
T_COPY1 = (wt('11', 'now') - 0.1, wt('11', 'now') + 0.6)          # 99 flies along the line, ??? -> 99
T_RUN = (T0['13'] - 1.0, tend('13') + 0.05)                      # Pip grabs pot + ladle and runs
T_BEAT = tend('13') + 0.2                                        # wordless beat (incl. the memory flash)
T_MEM = (T_BEAT + 0.85, T_BEAT + 2.6)
T_KL1 = tend('14') + 0.12                                        # KLANG 1
T_TURN = (T_KL1 + 0.25, T_KL1 + 1.35)                            # the Demon King's head turns down to Pip
T_SHR = (tend('15') + 0.25, tend('15') + 1.75)                   # 99 -> 1, he shrinks
T_SWDROP = T_SHR[0] + 0.5
T_CHARGE = (T0['17'] - 0.45, T0['18'] + 1.0)                     # the knight charges (and stops when the demon grows)
T_RG = (T0['17'] + 0.35, tend('18') + 0.0)                       # the demon looks at the knight and regrows 1 -> 70
T_KL2 = tend('18') + 0.12
T_SNAP = (T_KL2 + 0.15, T_KL2 + 0.75)                            # back to Pip, 70 -> 1
T_SLAM = (tend('19') + 0.15, tend('19') + 0.6)                   # the pot comes down over him
T_SIT = (T_SLAM[1] + 0.1, T_SLAM[1] + 0.7)
T_QUEST = T_SLAM[1] + 0.25
T_RAT = (T0['21'] - 3.2, T0['21'] - 2.7)                          # the rat hops out of its barrel ...
T_RLOOK = T0['21'] - 2.55; T_RGROW = (T_RLOOK + 0.2, T_RLOOK + 1.1)
T_KL3 = T0['21'] - 1.2; T_RSHR = (T_KL3 + 0.15, T_KL3 + 0.6)
T_TAP = T0['21'] - 0.45
T_ALL = T0['22'] - 0.5
T_KIT = T0['23'] - 0.6
T_LID = (tend('23') + 0.35, tend('23') + 0.9)
T_EYES = T_LID[1] - 0.1
T_INTO = T_EYES + 0.35                                            # the look line comes at the viewer
CUTS = [('open', 0.0), ('ff', T_FF[0]), ('day3', T_FF[1]), ('baby', T0['04'] - 0.25), ('pip', T0['06'] - 0.35), ('land', T0['08'] - 0.1),
        ('demon', T0['09'] - 0.35), ('duel', T0['11'] - 0.15), ('run', T_RUN[0]), ('beat', T_BEAT), ('klang', T0['14'] - 0.1),
        ('shrink', T_TURN[1] + 0.05), ('trap', T0['17'] - 0.55), ('rat2', T_RAT[0] - 0.1), ('all', T_ALL), ('kitchen', T_KIT)]
T_FF_SRC = T_TURN[1] - 0.1                                        # the flash-forward shows THIS moment (the giant looks down at Pip)
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_t(nm): return dict(CUTS)[nm]
_CN = [n for n, _ in CUTS]
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
SEQS = [('s1', 0, fr(cut_t('land'))), ('s2', fr(cut_t('land')), fr(cut_t('klang'))), ('s3', fr(cut_t('klang')), fr(cut_t('trap'))),
        ('s4', fr(cut_t('trap')), fr(cut_t('all'))), ('s5', fr(cut_t('all')), N)]
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
def mouth(t, keys, rest='neutral'):
    for k in keys:
        v = talking(t, k)
        if v > 0: return 'open' if v > 0.5 else 'o'
    return rest
def roll(a, b, t, t0, t1):
    """a level number rolling one by one from a to b between t0 and t1"""
    u = sm(seg01(t, t0, t1)); return int(round(a + (b - a) * u))

# ---- levels + sizes (SIZE = LEVEL)
def lv_scale(lv, lo=0.1): return lo + (1 - lo) * (max(0, lv) / 99.0) ** 0.75
def rat_lv(t):
    sc = scene(t)
    if sc in ('rat2', 'all'):
        if t < T_RGROW[0]: return 0
        if t < T_KL3 + 0.15: return roll(0, 30, t, *T_RGROW)
        return roll(30, 1, t, *T_RSHR)
    return 99
def demon_lv(t):
    """None = '???' (big, not copying anyone yet)"""
    if t < T_COPY1[0]: return None
    if t < T_SHR[0]: return 99
    if t < T_RG[0]: return roll(99, 1, t, *T_SHR)
    if t < T_KL2 + 0.15: return roll(1, 70, t, T_RG[0] + 0.3, T_RG[1])
    if t < T_SLAM[1]: return roll(70, 1, t, *T_SNAP)
    return 0
def demon_scale(t):
    v = demon_lv(t); return 1.0 if v is None else (lv_scale(v, 0.12) if v > 0 else 0.12)

# =====================================================================================================================
#                                                      POSES
# =====================================================================================================================
KN_TUG = (-0.6, 0.0, 1.3); RAT_TUG = (1.6, 0.0, 1.3)              # tug-of-war over the sword (the rat bites the blade)
DEM_P = (0.9, 0.0, 3.2); DEM_YAW = PI                             # the Demon King lands in the square, faces the camera side (-z)
KN_DUEL = (0.75, 0.0, 1.85)                                       # the knight in the duel (faces the demon, +z)
KN_TAP = (1.5, 0.0, 3.55)
RAT_LAST = [(1.85, 0.0, 3.9)]
PIP_STIR = (-3.05, 0.0, 2.93)                                      # Pip at his pot by the inn door
PIP_STOP = (-0.6, 0.0, 2.9)                                        # where he stops (wordless beat) and KLANGs
PIP_TRAP = (0.45, 0.0, 2.35)                                       # beside the tiny demon (he slams the pot down)
SIT_BASE = (DEM_P[0], 0.0, DEM_P[2])                               # right over the pot's axis (he can turn on it without his shins in the pot)
BULLY_P = (-2.9, 0.0, 4.75)                                        # behind the barrel
VIL_P = [(-2.2, 0.0, 5.6), (2.9, 0.0, 4.9), (-0.6, 0.0, 5.8)]
SW_REST = (DEM_P[0] - 0.55, 0.05, DEM_P[2] - 0.5)
def idle(P, t, ph=0.0, amp=1.0):
    P['lean'] = P.get('lean', 0.0) + 0.012 * amp * math.sin(t * 1.7 + ph); return P
def walk(P, p0, p1, t, a, b, rate=7.0, stride=0.3):
    u = seg01(t, a, b); us = sm(u); P['base'] = lerp3(p0, p1, us)
    if 0 < u < 1:
        ph = rate * math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / 1.5; ph = max(PI, round(ph / PI) * PI); f = 1 - sm(seg01(u, 0.7, 1.0))
        P['walk'] = us * ph; P['stride'] = stride * f; P['lift'] = 0.1 * f; P['yaw'] = ang_to(p0, p1)
    return u
def sit(P, u, seat=None):
    seat = POT_H + 0.1 if seat is None else seat                                                       # (the seat param = pelvis joint; the backside hangs ~0.14 below it)
    k = PIP['h'] / 1.78; drop = (0.93 * k - 0.04) - seat
    P['apron_sit'] = u; P['crouch'] = drop * u; P['rf'] = lerp3((0.11, 0.075, 0.02), (0.13, 0.075, 0.42), u); P['lf'] = lerp3((-0.11, 0.075, 0.02), (-0.13, 0.075, 0.42), u)
    P['rkpole'] = (0.1, 0.4, 1.0); P['lkpole'] = (-0.1, 0.4, 1.0); P['lean'] = P.get('lean', 0.0) * (1 - u) + 0.05 * u
    return P

def rat_pose(t):
    """(P, scale) or (None, 0)"""
    sc = scene(t)
    if sc in ('open', 'ff', 'day3'):
        sh_ = win(t, *T_SHOVE, 0.2) if sc == 'open' else (win(t, *T_SHOVE2, 0.2) if sc == 'day3' else 0.0)
        P = dict(base=lerp3(RAT_TUG, (RAT_TUG[0] - 0.12, 0, RAT_TUG[2]), sh_), yaw=-PI / 2, rear=1.0, hpitch=-0.45 - 0.08 * math.sin(t * 2.3), jaw=0.15,
                 tail=0.3 * math.sin(t * 1.3), eye=0.8, grime=1.0 if sc == 'day3' else 0.0)
        P['rpaw'] = (0.3, 1.38, 0.95); P['lpaw'] = (-0.3, 1.42, 0.9)
        return P, 1.0
    if sc in ('rat2', 'all'):
        if t < T_RAT[0] or t >= T_TAP + 0.12: return None, 0
        b = BARRELS[2]; out_ = sm(seg01(t, *T_RAT))
        p = lerp3((b[0], 0.55, b[2]), (b[0] - 0.55, 0.0, b[2] - 0.5), out_)
        if 0 < out_ < 1: p = (p[0], p[1] + 0.35 * math.sin(PI * out_), p[2])
        lv = rat_lv(t); s_ = lv_scale(lv, 0.08) if lv > 0 else 0.08
        y0 = ang_to(p, KN_TAP); y1 = ang_to(p, SIT_BASE)
        P = dict(base=p, yaw=angl(y0, y1, sm(seg01(t, T_KL3 + 0.1, T_KL3 + 0.35))), rear=0.8, hpitch=0.1, jaw=0.2, tail=0.4 * math.sin(t * 3), eye=0.6)
        return P, s_
    return None, 0

def clash_ph(t):
    """0..1 push phase of the blade lock (a clash every 0.75 s from the copy)"""
    if t < T_COPY1[1]: return 0.0
    return 0.5 - 0.5 * math.cos((t - T_COPY1[1]) * 2 * PI / 0.75)
def lock_pt(t):
    """where the two blades cross in the duel"""
    m = (V(KN_DUEL) + V(DEM_P)) * 0.5; return tuple(m + V((0.0, 1.85 + 0.1 * clash_ph(t), 0.0)))

def knight_pose(t):
    sc = scene(t)
    P = dict(base=KN_TUG, yaw=PI / 2, eyes='open', mouth='grit', brow=0.7, cape_sway=0.15 * math.sin(t * 1.6), head=(0.0, 0.08, 0.0))
    if sc in ('open', 'ff', 'day3'):
        sh_ = win(t, *T_SHOVE, 0.2) if sc == 'open' else (win(t, *T_SHOVE2, 0.2) if sc == 'day3' else 0.0)
        P['base'] = lerp3(KN_TUG, (KN_TUG[0] - 0.22, 0, KN_TUG[2]), sh_); P['lean'] = 0.22 - 0.12 * sh_
        P['rf'] = (0.13, 0.075, 0.28); P['lf'] = (-0.13, 0.075, -0.32)                                       # braced stance
        P['rpole'] = (0.9, -0.5, -0.3); P['lpole'] = (-0.9, -0.5, -0.3)
        P['rh'] = (0.06, 1.2, 0.4); P['lh'] = (-0.06, 1.12, 0.38); P['rgrip'] = 0.95; P['lgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0); P['lpalm'] = (1.0, 0, 0)
        if sc == 'day3': P['eyes'] = 'half'; P['mouth'] = mouth(t, ['03'], 'grit'); P['brow'] = 0.4
        return P
    if sc in ('land', 'demon'):
        p0 = (-0.6, 0.0, 0.9); P.update(base=p0, yaw=ang_to(p0, DEM_P), eyes='wide', mouth='o', brow=-0.3)
        if t >= T_STEP[0]: walk(P, p0, KN_DUEL, t, *T_STEP, rate=6.0, stride=0.36); P['eyes'] = 'open'; P['brow'] = 0.8; P['mouth'] = mouth(t, ['10'], 'grit')
        if t >= T_STEP[1] - 0.15: P['yaw'] = angl(ang_to(p0, KN_DUEL), ang_to(KN_DUEL, DEM_P), sm(seg01(t, T_STEP[1] - 0.15, T_STEP[1] + 0.3)))
        P['rh'] = (0.22, 1.05, 0.3); P['rgrip'] = 0.9; P['rpalm'] = (-1.0, 0, 0)
        return P
    if sc in ('duel', 'run', 'beat', 'klang', 'shrink'):
        P.update(base=KN_DUEL, yaw=ang_to(KN_DUEL, DEM_P)); ph = clash_ph(t); up_ = sm(seg01(t, cut_t('duel'), cut_t('duel') + 0.4))
        P['rh'] = lerp3((0.22, 1.05, 0.3), lerp3((0.12, 1.45, 0.42), (0.1, 1.62, 0.5), ph), up_); P['lh'] = lerp3((-0.2, 0.9, 0.2), lerp3((-0.02, 1.4, 0.4), (-0.02, 1.56, 0.48), ph), up_)
        P['rgrip'] = 0.95; P['lgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0); P['lpalm'] = (1.0, 0, 0); P['lean'] = 0.14 + 0.06 * ph
        P['rpole'] = (0.9, -0.5, -0.3); P['lpole'] = (-0.9, -0.5, -0.3)
        P['rf'] = (0.13, 0.075, 0.26); P['lf'] = (-0.13, 0.075, -0.3)
        if sc == 'shrink' or (sc == 'klang' and t >= T_TURN[0]):
            dn = sm(seg01(t, T_TURN[0], T_TURN[0] + 0.5)) if sc == 'klang' else 1.0; P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.2; P['lean'] = lerp(P['lean'], 0.0, dn)
            P['rh'] = lerp3(P['rh'], (0.2, 1.1, 0.35), dn); P['lh'] = lerp3(P['lh'], (-0.22, 0.8, 0.1), dn); P['lgrip'] = lerp(0.95, 0.3, dn)
        return P
    if sc == 'trap':
        p1 = (DEM_P[0] + 0.95, 0.0, DEM_P[2] - 0.75)
        walk(P, KN_DUEL, p1, t, T_CHARGE[0], T_CHARGE[0] + 0.9, rate=9.0, stride=0.42); P['mouth'] = mouth(t, ['17'], 'grit')
        P['rh'] = (0.2, 1.7, 0.25); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
        if t >= T_CHARGE[0] + 0.9: P['yaw'] = angl(ang_to(KN_DUEL, p1), ang_to(p1, DEM_P), sm(seg01(t, T_CHARGE[0] + 0.9, T_CHARGE[0] + 1.3)))
        if t >= T_RG[0] + 0.6:                                                                                    # the demon grows: he backs off
            b_ = sm(seg01(t, T_RG[0] + 0.6, T_RG[0] + 1.4)); P['base'] = lerp3(p1, (p1[0] + 0.45, 0, p1[2] - 0.55), b_); P['yaw'] = ang_to(P['base'], DEM_P)
            P['eyes'] = 'wide'; P['mouth'] = mouth(t, ['17'], 'o'); P['brow'] = -0.5; P['rh'] = lerp3((0.2, 1.7, 0.25), (0.2, 1.1, 0.35), b_)
        return P
    if sc in ('rat2', 'all'):
        P.update(base=KN_TAP, yaw=ang_to(KN_TAP, SIT_BASE), eyes='half', mouth='neutral', brow=0.1)
        P['rh'] = (0.22, 1.0, 0.3); P['rgrip'] = 0.9; P['rpalm'] = (-1.0, 0, 0)
        if T_RLOOK <= t < T_TAP + 0.6:
            rp = rat_pose(t)[0]; P['yaw'] = angl(ang_to(KN_TAP, SIT_BASE), ang_to(KN_TAP, rp['base'] if rp else RAT_LAST[0]), sm(seg01(t, T_RLOOK, T_RLOOK + 0.35))); P['eyes'] = 'wide'; P['brow'] = -0.3
            if rp: RAT_LAST[0] = rp['base']
            tp = win(t, T_TAP - 0.35, T_TAP + 0.4, 0.2); P['rh'] = lerp3((0.22, 1.0, 0.3), (0.25, 0.75, 0.62), tp)
        if t >= T_TAP + 0.4: P['yaw'] = angl(ang_to(KN_TAP, RAT_LAST[0]), ang_to(KN_TAP, SIT_BASE), sm(seg01(t, T_TAP + 0.4, T_TAP + 0.9)))
        if talking(t, '21'): P['mouth'] = mouth(t, ['21'], 'smile'); P['eyes'] = 'half'
        if sc == 'all': P['yaw'] = ang_to(KN_TAP, SIT_BASE); P['mouth'] = 'smile'; P['eyes'] = 'open'
        return P
    return None
def knight_sword(P, t):
    sc = scene(t)
    if P is None: return []
    g = grip_pt(P, 'r', 0.06, 0.0)
    if sc in ('open', 'ff', 'day3'):
        R = rat_pose(t)[0]; rat(R, 1.0); d = nz(V(R['_mouth']) - g)                                   # the blade runs INTO the rat's bite
    elif sc in ('duel', 'run', 'beat') or (sc == 'klang' and t < T_TURN[0]): d = nz(V(lock_pt(t)) - g)
    elif sc == 'trap': d = nz(hd.Ry(P['yaw']) @ V((0.05, 0.75, 0.6)))
    elif sc in ('rat2', 'all') and T_TAP - 0.35 <= t < T_TAP + 0.4: d = nz(hd.Ry(P['yaw']) @ V((0.0, -0.55, 0.85)))
    else: d = nz(hd.Ry(P['yaw']) @ V((0.1, -0.55, 0.85)))
    return hd.sword(tuple(g), tuple(d), tuple(P['_rpalm']), length=0.85)

def demon_pose(t):
    """(P, scale, crown_slip) or (None, 0, 0)"""
    sc = scene(t)
    if sc in ('open', 'day3', 'baby', 'pip', 'rat2', 'all', 'kitchen'): return None, 0, 0
    if sc == 'land' and t < T_FALL[0]: return None, 0, 0
    s_ = demon_scale(t)
    P = dict(base=DEM_P, yaw=DEM_YAW, eyes='open', mouth='grit', brow=-0.8, cape_sway=0.25 * math.sin(t * 1.4), head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
    P['rh'] = (0.25, 1.15, 0.35); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
    crown = 0.0
    if sc == 'land':
        u = seg01(t, *T_FALL); P['base'] = lerp3((DEM_P[0], 9.0, DEM_P[2] + 3.0), DEM_P, 1 - (1 - u) ** 2)
        P['crouch'] = 0.35 * sm(seg01(t, T_LAND - 0.05, T_LAND + 0.15)) * (1 - sm(seg01(t, T_LAND + 0.4, T_LAND + 0.9)))
        return P, s_, crown
    if sc == 'demon':
        P['head'] = (0.5 * math.sin((t - T0['09']) * 1.6), 0.12, 0.0); P['mouth'] = mouth(t, ['09'], 'grit')
        if t >= T_STEP[0]: P['head'] = (angl(0.0, ang_to(DEM_P, KN_DUEL) - DEM_YAW, sm(seg01(t, T_STEP[0], T_STEP[1]))), 0.15, 0.0)
        return P, s_, crown
    if sc in ('duel', 'run', 'beat', 'klang') or (sc == 'ff'):
        tt = T_FF_SRC if sc == 'ff' else t
        ph = clash_ph(tt); P['yaw'] = ang_to(DEM_P, KN_DUEL)
        P['rh'] = lerp3((0.1, 1.45, 0.5), (0.08, 1.55, 0.42), ph); P['lh'] = lerp3((-0.06, 1.4, 0.5), (-0.06, 1.5, 0.44), ph); P['lgrip'] = 0.95; P['lpalm'] = (1.0, 0, 0)
        P['rpole'] = (0.9, -0.5, -0.3); P['lpole'] = (-0.9, -0.5, -0.3)
        P['head'] = (0.0, 0.2, 0.0)
        if (sc == 'klang' and tt >= T_TURN[0]) or sc == 'ff':                                           # turns (body + head) down to Pip
            u = sm(seg01(tt, *T_TURN)); P['yaw'] = angl(ang_to(DEM_P, KN_DUEL), ang_to(DEM_P, PIP_STOP), u)
            P['head'] = (0.0, 0.2 + 0.35 * u, 0.0); P['brow'] = -0.9; P['mouth'] = 'grit'
            P['rh'] = lerp3(P['rh'], (0.3, 1.2, 0.3), u); P['lh'] = lerp3(P['lh'], (-0.25, 1.0, 0.15), u); P['lgrip'] = 0.4
        return P, (1.0 if sc == 'ff' else s_), crown
    if sc == 'shrink':
        P['yaw'] = ang_to(DEM_P, PIP_STOP); P['rh'] = (0.3, 1.2, 0.3); P['lh'] = (-0.25, 1.0, 0.15)
        u = sm(seg01(t, *T_SHR)); crown = u
        P['eyes'] = 'wide' if u > 0.3 else 'open'; P['mouth'] = mouth(t, ['16'], 'o' if u > 0.3 else 'grit'); P['brow'] = lerp(-0.9, 0.3, u)
        P['head'] = (0.0, lerp(0.55, -0.25, u), 0.0)                                                    # tiny now: looks UP at Pip
        return P, s_, crown
    if sc == 'trap':
        if t >= T_SLAM[1]: return None, 0, 0
        crown = min(1.0, 1.0 - sm(seg01(t, T_RG[0] + 0.3, T_RG[1])) + sm(seg01(t, *T_SNAP)))
        look_k = sm(seg01(t, T_RG[0], T_RG[0] + 0.35)) * (1 - sm(seg01(t, T_KL2 + 0.1, T_KL2 + 0.3)))
        P['yaw'] = angl(ang_to(DEM_P, PIP_TRAP), ang_to(DEM_P, kn_now(t)), look_k)
        P['head'] = (0.0, -0.15, 0.0); P['eyes'] = 'open'; P['mouth'] = 'grit'; P['brow'] = -0.8; P['rh'] = (0.3, 1.0, 0.3)
        return P, s_, crown
    return None, 0, 0
def kn_now(t):
    P = knight_pose(t); return P['base'] if P else KN_DUEL
def demon_sword(P, t):
    """faces: the flaming sword in his hands while big; after the shrink it is too big for him: it drops and lies on the stones"""
    sc = scene(t)
    if sc in ('land', 'demon', 'duel', 'run', 'beat', 'klang', 'ff') or (sc == 'shrink' and t < T_SWDROP):
        if P is None: return []
        g = grip_pt(P, 'r', 0.07, 0.02)
        if sc in ('duel', 'run', 'beat') or (sc == 'klang' and t < T_TURN[0]): d = nz(V(lock_pt(t)) - g)
        else: d = nz(hd.Ry(P['yaw']) @ V((0.05, -0.6, 0.8)))
        return flame_sword(g, d, P['_rpalm'], s=1.0, lit=1.0)
    if sc not in ('shrink', 'trap', 'rat2', 'all'): return []
    u = seg01(t, T_SWDROP, T_SWDROP + 0.4); a = sm(u) * (PI / 2 - 0.04)
    d = nz(V((math.sin(a) * 0.7, -math.cos(a), math.sin(a) * 0.7))); hilt = V(SW_REST) + V((0, 0.9 * (1 - u) ** 2, 0))
    return flame_sword(hilt, d, (0, 0, 1.0), s=1.0, lit=1.0 - sm(seg01(t, T_SWDROP + 0.4, T_SWDROP + 1.4)))

HOLD_L = (-0.3, 0.84, 0.1); HOLD_LOW = (-0.3, 0.76, 0.08); HOLD_UP = (-0.05, 1.12, 0.4)                   # pot by its handle: at his side / lifted in front
LAD_R = (0.2, 0.95, 0.25); LAD_UP = (0.36, 1.5, 0.08); LAD_HIT = (0.3, 1.12, 0.12); REST_R = (0.2, 0.74, 0.04); REST_L = (-0.2, 0.74, 0.04)
T_GRAB = 0.95                                                                                        # seconds to pull the ladle out + lift the pot
def stir_hand(t): a = t * 3.2; return V(STOVE) + V((-0.09 + 0.045 * math.sin(a), STOVE_H + POT_H + 0.27, 0.1 + 0.045 * math.cos(a)))      # on his right side of the pot
def wpt(P, loc): return V(P['base'], float) + hd.Ry(P['yaw']) @ V(loc, float)
def pip_pose(t):
    """Pip + what he holds: (P, pot, ladle). pot: ('stove'|'held'|('slam',u)|('down',1)|None); ladle: 'stir'|'held'|None"""
    sc = scene(t)
    P = dict(base=PIP_STIR, yaw=ang_to(PIP_STIR, (-1.0, 0, 1.0)), eyes='open', mouth='neutral', brow=0.1, head=(0.0, 0.05, 0.0), look=(0.0, 0.0), apron_wrap=1.0)
    if sc == 'pip':                                                                                         # stirs the pot on the fire
        P['yaw'] = ang_to(PIP_STIR, (STOVE[0], 0, STOVE[2])); P['lean'] = 0.06
        hp = stir_hand(t); P['rh_w'] = tuple(hp); P['rpole'] = (1.0, -0.3, -0.4); P['rgrip'] = 0.9; P['rpalm'] = (0, 0, 1.0); P['rpalm_local'] = False
        P['lh'] = (-0.2, 0.86, 0.16); P['lgrip'] = 0.5
        if T_BUMP - 0.05 <= t < T_BUMP + 0.6:                                                             # shouldered by the bully: stumbles sideways
            w_ = math.sin(PI * seg01(t, T_BUMP - 0.05, T_BUMP + 0.6)); P['side'] = 0.16 * w_; P['lean'] = 0.06 - 0.06 * w_; P['eyes'] = 'closed'; P['brow'] = -0.4
        if talking(t, '06'): P['head'] = (0.0, 0.1, 0.0); P['eyes'] = 'half'
        return P, 'stove', ('stir', None)
    if sc in ('ff', 'klang', 'beat', 'run', 'shrink'):
        P['potk'] = 1.0
        if sc == 'run':
            gr = seg01(t, T_RUN[0], T_RUN[0] + T_GRAB)
            if gr < 1:                                                                                   # pulls the ladle out, grabs the pot's handle, lifts it to his side
                y0 = ang_to(PIP_STIR, (STOVE[0], 0, STOVE[2])); P['yaw'] = angl(y0, ang_to(PIP_STIR, PIP_STOP), sm(seg01(gr, 0.6, 1.0)))
                P['eyes'] = 'wide'; P['brow'] = 0.5; P['mouth'] = 'grit'
                bend = math.sin(PI * min(1.0, gr / 0.8)); P['lean'] = 0.06 + 0.16 * bend; P['crouch'] = 0.15 * bend
                hp0 = stir_hand(T_RUN[0]); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
                u1 = sm(seg01(gr, 0.0, 0.35)); u2 = sm(seg01(gr, 0.35, 0.8))
                P['rh_w'] = tuple(lerp3(lerp3(hp0, hp0 + V((0, 0.3, 0)), u1), wpt(P, LAD_R), u2)); P['rpole'] = (1.0, -0.3, -0.4)
                hnd = V(STOVE) + V((0.32, STOVE_H + POT_H - 0.055, 0.0)); P['lgrip'] = 0.9; P['lpalm'] = (1.0, 0, 0); P['lpole'] = (-1.0, -0.3, -0.4)
                if gr < 0.4:
                    P['lh_w'] = tuple(lerp3(wpt(P, REST_L), hnd, sm(gr / 0.4))); return P, 'stove', ('pull', u1, u2)
                v = sm(seg01(gr, 0.4, 1.0)); P['potk'] = v
                P['lh_w'] = tuple(lerp3(hnd, wpt(P, HOLD_L), v) + V((0, 0.14 * math.sin(PI * v), 0)))
                return P, 'held', ('pull', u1, u2)
            else:
                P['yaw'] = ang_to(PIP_STIR, PIP_STOP); walk(P, PIP_STIR, PIP_STOP, t, T_RUN[0] + T_GRAB, T_RUN[1], rate=8.0, stride=0.4); P['eyes'] = 'wide'; P['brow'] = 0.6; P['mouth'] = 'grit'; P['lean'] = 0.12
        else:
            P.update(base=PIP_STOP, yaw=ang_to(PIP_STOP, DEM_P))
        hold = HOLD_L; lad_h = LAD_R
        if sc == 'beat':
            hold = lerp3(HOLD_L, HOLD_LOW, sm(seg01(t, T_BEAT, T_BEAT + 0.4)))
            P['eyes'] = 'open'; P['brow'] = -0.2; P['mouth'] = 'neutral'; P['lean'] = 0.12 * (1 - sm(seg01(t, T_BEAT, T_BEAT + 0.45)))
            lk = win(t, T_BEAT + 0.1, T_MEM[0] + 0.1, 0.25)                                                 # looks down at the ladle
            lad_h = lerp3(lad_h, (0.15, 1.1, 0.33), lk); P['head'] = (0.15 * lk, 0.35 * lk, 0.0); P['look'] = (0.2 * lk, -0.4 * lk)
            up = sm(seg01(t, T_MEM[1] + 0.05, T_MEM[1] + 0.6))                                              # eyes up to his own tag
            if up > 0: P['head'] = (0.0, -0.3 * up, 0.0); P['look'] = (0.0, 0.85 * up); P['eyes'] = 'wide'; P['brow'] = 0.4 * up
        if sc in ('klang', 'ff'):
            tt = t if sc == 'klang' else T_FF_SRC
            up = sm(seg01(tt, T0['14'] + 0.5, T_KL1 - 0.3))                                                # lifts the pot in front of him, swings the ladle
            hold = lerp3(hold, HOLD_UP, up); P['potk'] = 1.0 - 0.5 * up
            sw = seg01(tt, T_KL1 - 0.25, T_KL1); bk = sm(seg01(tt, T_KL1 + 0.12, T_KL1 + 0.45))
            lad_h = lerp3(lerp3(LAD_R, LAD_UP, up * (1 - sw)), LAD_HIT, sm(sw) * (1 - 0.6 * bk)); P['strike'] = win(tt, T_KL1 - 0.1, T_KL1 + 0.22, 0.08)
            P['eyes'] = 'wide' if tt >= T_KL1 else 'open'; P['brow'] = 0.7; P['mouth'] = mouth(tt, ['15'], 'grit')
            P['head'] = (0.0, -0.3 * sm(seg01(tt, T_TURN[0], T_TURN[1])), 0.0)                              # looks up as the giant turns
        if sc == 'shrink':
            hold = HOLD_UP; P['potk'] = 0.5; lad_h = lerp3(lerp3(LAD_HIT, LAD_R, 0.6), (0.25, 1.15, 0.3), sm(seg01(t, cut_t('shrink'), cut_t('shrink') + 0.5))); P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = 0.2
            P['head'] = (0.0, lerp(-0.3, 0.35, sm(seg01(t, *T_SHR))), 0.0)                                   # follows him DOWN as he shrinks
        P['lh'] = hold; P['lgrip'] = 0.9; P['lpalm'] = (1.0, 0, 0); P['rh'] = lad_h; P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
        return P, 'held', 'held'
    if sc == 'trap':
        P['base'] = PIP_STOP; walk(P, PIP_STOP, PIP_TRAP, t, cut_t('trap'), T0['17'] + 0.6, rate=7.0, stride=0.34)
        if t >= T0['17'] + 0.6: P['yaw'] = angl(ang_to(PIP_STOP, PIP_TRAP), ang_to(PIP_TRAP, DEM_P), sm(seg01(t, T0['17'] + 0.6, T0['17'] + 1.0)))
        TR_R = (0.25, 1.15, 0.3); P['potk'] = 0.5
        P['lh'] = HOLD_UP; P['lgrip'] = 0.9; P['lpalm'] = (1.0, 0, 0); P['rh'] = TR_R; P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
        pot_ = 'held'; lad = 'held'
        if t >= T_KL2 - 0.45:                                                                            # KLANG 2
            sw = seg01(t, T_KL2 - 0.25, T_KL2); up = sm(seg01(t, T_KL2 - 0.45, T_KL2 - 0.25))
            P['rh'] = lerp3(lerp3(TR_R, LAD_UP, up * (1 - sw)), LAD_HIT, sm(sw)); P['strike'] = win(t, T_KL2 - 0.1, T_KL2 + 0.22, 0.08)
            P['eyes'] = 'wide'; P['brow'] = 0.8; P['mouth'] = mouth(t, ['19'], 'grit')
        if t >= T_SLAM[0] - 0.2:                                                                         # flips the pot over him
            u = sm(seg01(t, T_SLAM[0] - 0.2, T_SLAM[1])); P['crouch'] = 0.3 * u; P['lean'] = 0.35 * u
            pot_ = ('slam', u); lad = 'belt'; P['strike'] = 0.0
            P['lh'] = lerp3(HOLD_UP, (-0.3, 0.55, 0.5), u); P['rh'] = lerp3(LAD_HIT, (0.3, 0.55, 0.5), u)
            P['lgrip'] = 0.6; P['rgrip'] = 0.6; P['lpalm'] = (1.0, 0, 0); P['rpalm'] = (-1.0, 0, 0)
        if t >= T_SIT[0]:                                                                                # sits down on it
            u = sm(seg01(t, *T_SIT)); P['base'] = lerp3(PIP_TRAP, SIT_BASE, u); P['base'] = (P['base'][0], 0.16 * math.sin(PI * u), P['base'][2]); P['yaw'] = angl(ang_to(PIP_TRAP, DEM_P), PI, u)
            sit(P, u); k_ = PIP['h'] / 1.78; P['crouch'] = lerp(0.3, (0.93 * k_ - 0.04) - (POT_H + 0.1), u); P['lean'] = lerp(0.35, 0.05, u)
            P['mouth'] = 'smile' if u > 0.8 else 'grit'; P['eyes'] = 'open'; P['brow'] = 0.2
            P['lh'] = lerp3((-0.3, 0.55, 0.5), (-0.24, 0.55, 0.25), u); P['rh'] = lerp3((0.3, 0.55, 0.5), (0.24, 0.62, 0.28), u); pot_ = ('down', 1.0); lad = 'held' if u > 0.5 else 'belt'
        return P, pot_, lad
    if sc in ('rat2', 'all'):
        P['base'] = SIT_BASE; P['yaw'] = PI; sit(P, 1.0)
        P['lh'] = (-0.24, 0.55, 0.25); P['lgrip'] = 0.5; P['rh'] = (0.24, 0.62, 0.28); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
        if T_RLOOK <= t < T_KL3 + 1.2:
            P['yaw'] = angl(PI, ang_to(SIT_BASE, BARRELS[2]), sm(seg01(t, T_RLOOK, T_RLOOK + 0.7)) * (1 - sm(seg01(t, T_KL3 + 0.6, T_KL3 + 1.2))))
            sw = win(t, T_KL3 - 0.35, T_KL3 + 0.3, 0.15)                                                 # bangs the ladle on the pot he sits on
            P['rh'] = lerp3((0.24, 0.62, 0.28), (0.34, 0.42, 0.06), sw); P['eyes'] = 'wide'; P['brow'] = 0.6; P['strike'] = win(t, T_KL3 - 0.1, T_KL3 + 0.22, 0.08)
        if sc == 'all': P['eyes'] = 'wide'; P['mouth'] = 'smile'; P['brow'] = 0.4; P['head'] = (0.3 * math.sin(t * 1.3), 0.0, 0.0)
        return P, ('down', 1.0), 'held'
    if sc == 'kitchen':
        P['base'] = (KIT[0] - 1.3, 0.0, KIT[2] + 0.9); P['yaw'] = PI * 0.82; sit(P, 1.0, seat=0.46)
        P['lh'] = (-0.12, 0.72, 0.32); P['rh'] = (0.12, 0.74, 0.34); P['lgrip'] = 0.8; P['rgrip'] = 0.8; P['head'] = (0.25, 0.15, 0.0); P['eyes'] = 'half'; P['mouth'] = 'smile'
        if t >= tend('23') + 0.1: P['head'] = (lerp(0.25, -0.9, sm(seg01(t, tend('23') + 0.1, tend('23') + 0.6))), 0.1, 0.0)       # turns away to the candle
        return P, None, None
    return None, None, None

def bully_pose(t):
    sc = scene(t)
    if sc == 'pip':
        a, b = T_BULLY; p0 = BULLY_A; p1 = BULLY_B
        P = dict(base=p0, yaw=ang_to(p0, p1), eyes='half', mouth=mouth(t, ['07'], 'smile'), brow=-0.5, head=(-0.4, 0.0, 0.0))
        walk(P, p0, p1, t, a, b, rate=7.0, stride=0.32)
        bw_ = win(t, T_BUMP - 0.35, T_BUMP + 0.3, 0.2)                                                   # leans his shoulder into Pip
        if bw_ > 0: P['side'] = -0.12 * bw_; P['lh'] = lerp3((-0.24, 0.72, 0.04), (-0.36, 0.95, 0.06), bw_)
        if talking(t, '07'): P['head'] = (-0.6, -0.05, 0.0)
        return P
    if sc in ('run', 'beat', 'klang', 'shrink', 'trap', 'rat2'):
        P = dict(base=BULLY_P, yaw=ang_to(BULLY_P, PIP_STOP), eyes='open', mouth='smile', brow=-0.3, head=(0.0, 0.0, 0.0), crouch=0.4, lean=0.25)
        P['rh'] = (0.25, 0.9, 0.42); P['lh'] = (-0.25, 0.9, 0.42)
        if talking(t, '13'): P['mouth'] = mouth(t, ['13'], 'smile'); P['head'] = (0.0, 0.08 * math.sin(t * 20), 0.0)
        if sc in ('shrink', 'trap', 'rat2'): P['mouth'] = 'o'; P['eyes'] = 'wide'
        return P
    if sc == 'all':
        P = dict(base=(BULLY_P[0] + 0.6, 0.0, BULLY_P[2] - 0.7), eyes='wide', mouth='o', brow=0.2, head=(0.0, 0.0, 0.0)); P['yaw'] = ang_to(P['base'], SIT_BASE)
        return P
    return None
def villager_pose(i, t):
    if scene(t) != 'all': return None
    p = VIL_P[i]; y = angl(ang_to(p, (p[0], 0, p[2] + 1)), ang_to(p, SIT_BASE), sm(seg01(t, T_ALL + 0.2 + 0.25 * i, T_ALL + 0.7 + 0.25 * i)))
    return dict(base=p, yaw=y, eyes='wide', mouth='o' if i % 2 else 'smile', brow=0.3, head=(0.0, 0.0, 0.0))
LIZ_HEAD = V((CRIB[0] + 0.3, 0.95, CRIB[2] - 0.02))                                                   # where the tiny lizard's head is on the mattress
def baby_pose(t):
    P = dict(base=(CRIB[0] - 0.14, 0.47, CRIB[2]), yaw=PI / 2 + 0.5, face='neutral', head_scale=1.65, head=(0.0, 0.0, 0.0), lean=0.05)
    P['lh'] = (-0.24, 0.42, 0.14); P['lgrip'] = 0.9; P['lpole'] = (-1.0, -0.3, -0.2); P['rpole'] = (1.0, -0.3, -0.2)
    P['rh'] = (0.25, 0.55, 0.16); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0)
    if t >= T_BLOOK: P['face'] = 'determined'
    bk = win(t, T_BONK - 0.25, T_BONK + 0.25, 0.15)
    P['_rd'] = nz(hd.Ry(P['yaw']) @ nz(lerp3((0.0, 0.8, 0.6), (0.0, -0.55, 0.8), bk)))                    # rattle direction (swings down for the bonk)
    if bk > 0: P['rh_w'] = tuple(lerp3(wl(P, (0.25, 0.55, 0.16)), LIZ_HEAD + V((0, 0.07, 0)) - V(P['_rd']) * 0.19, bk))
    if t >= T_POOF: P['face'] = 'laughing'
    return P
def dragon_mini(t):
    """the dragon (dtx model) that looked at a baby: LV 40 size, leans over the crib, shrinks to a lizard, bonk, poof"""
    if t >= T_POOF: return None, 0
    c = V(CRIB); p0 = (c[0] + 1.9, 0.0, c[2] + 0.45); u_ = sm(seg01(t, *T_BSHR)); s_ = lerp(0.55, 0.045, u_)
    p1 = (c[0] + 0.42, 0.85, c[2] - 0.02)                                                          # ... and ends up balancing on the crib's near end rail, facing the baby
    v_ = sm(seg01(t, T_BSHR[1] - 0.25, T_BSHR[1] + 0.3)); p = lerp3(p0, p1, v_); p = (p[0], p[1] + 0.75 * math.sin(PI * v_), p[2])     # shrinks first, then hops over the rail
    hk = sm(seg01(t, T_BSHR[0] - 0.1, T_BSHR[1]))                                                 # LV 40: towers ABOVE + behind the baby, looks down
    P = dict(base=p, yaw=angl(ang_to(p0, c), ang_to(p1, (c[0], 0, c[2])), u_), head=lerp3((0.0, 3.4, 1.55), (0.0, 2.1, 2.7), hk), hpitch=lerp(-0.7, -0.35, hk), jaw=0.15 + 0.2 * abs(math.sin(t * 3)), eye=1.0, tail=0.3 * math.sin(t), wing=0.15, lie=0.3)
    if t >= T_BSHR[1]: P['jaw'] = 0.6; P['eye'] = 0.4
    return P, s_
def slime_pose(t):
    if scene(t) != 'pip': return None
    u = seg01(t, T0['06'] - 0.2, T0['06'] + 3.0); x = lerp(-1.1, -1.6, u); z = lerp(1.7, 2.05, u); hop = abs(math.sin(u * PI * 5))
    return (x, 0.0, z), hop

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
O_POS = V((0.3, 1.4, -1.75)); O_TGT = V((0.3, 1.5, 1.3)); O_FOV = 50.0
def cam_shot(t):
    sc = scene(t)
    a = cut_t(sc); b = cut_end(sc); u = sm(seg01(t, a, b))
    if sc == 'open': return O_POS + V((0.0, 0.0, 0.3)) * u, O_TGT, O_FOV
    if sc == 'ff': return FF_CAM
    if sc == 'day3': return lerp3((-1.15, 1.55, -1.75), (-0.95, 1.5, -1.45), u), (0.5, 1.2, 1.3), 62.0
    if sc == 'baby': return lerp3((CRIB[0] - 1.0, 1.1, CRIB[2] - 1.95), (CRIB[0] - 0.9, 1.07, CRIB[2] - 1.7), u), (CRIB[0] + 0.5, 0.9, CRIB[2] + 0.45), 58.0
    if sc == 'pip': return lerp3((-3.55, 1.05, 0.75), (-3.45, 1.02, 1.0), u), (-2.85, 0.88, 2.85), 56.0
    if sc == 'land':
        if t < T_LAND + 0.3: return lerp3((-1.4, 4.6, -4.2), (-1.3, 4.3, -3.9), u), (0.8, 1.6, 3.2), 60.0
        return lerp3((-0.6, 0.45, 0.4), (-0.5, 0.45, 0.6), u), (0.9, 2.2, 3.2), 56.0
    if sc == 'demon':
        if t < T_STEP[0]: return lerp3((0.4, 0.6, 0.6), (0.45, 0.6, 0.9), seg01(t, a, T_STEP[0])), (0.9, 2.3, 3.2), 54.0
        return lerp3((-0.6, 1.5, -0.4), (-0.5, 1.5, -0.2), seg01(t, T_STEP[0], b)), (0.85, 1.8, 2.6), 52.0
    if sc == 'duel':
        if t < T_COPY1[1] + 0.4: return lerp3((2.6, 1.7, 1.1), (2.4, 1.7, 1.3), seg01(t, a, T_COPY1[1] + 0.4)), (0.85, 1.9, 2.55), 54.0
        return lerp3((-0.4, 1.4, 0.3), (-0.2, 1.4, 0.5), seg01(t, T_COPY1[1] + 0.4, b)), (0.85, 1.75, 2.6), 54.0
    if sc == 'run': return lerp3((-1.6, 1.3, 0.6), (-1.3, 1.3, 0.9), u), lerp3((-2.8, 1.0, 2.6), (-0.8, 1.0, 2.8), u), 56.0
    if sc == 'beat':
        hc = V(PIP_STOP) + V((0, 1.25, 0)); f = nz(V((DEM_P[0] - PIP_STOP[0], 0, DEM_P[2] - PIP_STOP[2]))) * 0.92 + nz(V((1.0, 0, -0.9))) * 0.35
        return tuple(hc + f * lerp(1.05, 0.85, u)), tuple(hc + V((0, -0.12, 0))), 44.0
    if sc == 'klang':
        k = sm(seg01(t, T_KL1 + 0.3, T_TURN[1])); d_ = 0.12 * sm(seg01(t, a, T_KL1))            # side-on at Pip's ladle hand (the hit reads), then down to the flash-forward framing
        return lerp3((-0.35 + d_, 1.0, 1.35 + d_), FF_CAM[0], k), lerp3((0.05, 1.2, 3.1), FF_CAM[1], k), lerp(62.0, 56.0, k)
    if sc == 'shrink':
        k = sm(seg01(t, T_SHR[0], T_SHR[1] + 0.2))
        return lerp3((-0.45, 1.0, 1.95), (-0.15, 0.45, 2.2), k), lerp3((0.9, 2.45, 3.25), (0.9, 0.3, 3.2), k), 50.0
    if sc == 'trap':
        if t < T_SLAM[0] - 0.2: return lerp3((1.75, 1.05, 1.35), (1.6, 1.02, 1.55), seg01(t, a, T_SLAM[0])), (0.7, 1.0, 2.85), 64.0
        return lerp3((0.2, 0.95, 4.55), (0.3, 0.9, 4.35), seg01(t, T_SLAM[0] - 0.2, b)), (0.75, 0.55, 2.9), 56.0
    if sc == 'rat2': return lerp3((2.3, 1.0, 1.9), (2.2, 0.95, 2.1), u), (1.15, 0.48, 4.62), 64.0
    if sc == 'all': return lerp3((0.9, 2.0, -0.6), (0.9, 2.6, -1.4), u), (0.6, 0.8, 3.4), 60.0
    # kitchen: medium on Pip + the pot, slow push-in onto the pot; ends on the eyes looking into the lens
    pc = V(KIT) + V((0.0, 1.05, 1.5)); k = sm(seg01(t, T_LID[0] - 0.3, T_INTO + 0.4))
    return tuple(lerp3(V(KIT) + V((-0.55, 1.35, -1.2)), pc + V((0.0, 0.08, -0.85)), 0.4 * u + 0.6 * k)), tuple(lerp3(V(KIT) + V((-0.6, 0.9, 1.0)), pc, max(u * 0.6, k))), 50.0
FF_CAM = ((-2.58, 0.15, 1.58), (-0.15, 1.27, 2.93), 56.0)                   # the flash-forward framing (= the KLANG shot after the turn)

# =====================================================================================================================
#                                                      WORLD
# =====================================================================================================================
def visible(cam, fov, p, m=0.35):
    x, y = look._screen(cam, fov, W, H, V([p], float)); cx, cy, cz, yaw, pitch = cam
    d = V(p, float) - V((cx, cy, cz)); f = Camera.direction(yaw, pitch)
    return float(d @ f) > -0.5 and -m * W < x[0] < (1 + m) * W and -m * H < y[0] < (1 + m) * H + H
_PC = {}
def cast(t):
    """every pose at time t, built once (faces + the derived points the overlays need)"""
    if t in _PC: return _PC[t]
    if len(_PC) > 4: _PC.clear()
    C = {}; sc = scene(t)
    K = knight_pose(t); C['knight'] = K; C['knight_q'] = knight(K) if K else []
    R, rs = rat_pose(t); C['rat'] = R; C['rat_s'] = rs; C['rat_q'] = rat(R, rs) if R else []
    C['knight_sw'] = knight_sword(K, t) if K else []
    D, ds, cr = demon_pose(t); C['demon'] = D; C['demon_s'] = ds; C['demon_q'] = demon(D, ds, cr) if D else []
    C['demon_sw'] = demon_sword(D, t)
    Pp, pot_, lad = pip_pose(t); C['pip'] = Pp; C['pip_q'] = hd.human(PIP, Pp) if Pp else []; C['pot'] = pot_; C['lad'] = lad
    B = bully_pose(t); C['bully'] = B; C['bully_q'] = hd.human(BULLY, B) if B else []
    C['vil'] = [villager_pose(i, t) for i in range(3)]; C['vil_q'] = [hd.human(VILS[i], P) if P else [] for i, P in enumerate(C['vil'])]
    if sc == 'baby':
        Bb = baby_pose(t); C['baby'] = Bb; C['baby_q'] = hd.human(BABY, Bb)
        Dm, dms = dragon_mini(t); C['dmini'] = Dm; C['dmini_s'] = dms
        if Dm is not None:
            q = dtx.dragon(Dm); C['dmini_q'] = scale_faces(q, Dm['base'], dms)
            R_ = hd.Ry(Dm['yaw']); hc = V(Dm['base']) + R_ @ V(Dm['head']); C['dmini_eyes'] = V(Dm['base']) + (hc + V((0, 0.1, 0)) - V(Dm['base'])) * dms
            C['dmini_nose'] = V(Dm['base']) + (hc + R_ @ V((0, -0.05, 0.95)) - V(Dm['base'])) * dms
        else: C['dmini_q'] = []
    _PC[t] = C; return C

def pot_place(C, t):
    """(c, R, stew) of the pot, or None"""
    st = C['pot']; Pp = C['pip']
    if st is None: return None
    if st == 'stove': return V(STOVE) + V((0, STOVE_H, 0)), np.eye(3), True
    if st == 'held':
        g = grip_pt(Pp, 'l', 0.05, 0.0); a = PI * Pp.get('potk', 1.0); R = hd.Ry(Pp['yaw']) @ hd.Ry(-a)
        return g - R @ V((-0.32, POT_H - 0.055, 0)), R, True
    kind, u = st
    R0 = hd.Ry(Pp['yaw']) @ hd.Ry(-PI / 2); g = grip_pt(Pp, 'l', 0.05, 0.0) if kind == 'slam' else None
    if kind == 'slam':
        m0 = V(_HELD_MID[0]) if _HELD_MID[0] is not None else g + R0 @ V((0.32, -0.12, 0))
        m1 = V((DEM_P[0], POT_H / 2, DEM_P[2]))
        m = lerp3(m0, m1, u); m = V(m) + V((0, 0.35 * math.sin(PI * u), 0)); R = R0 @ hd.Rx(PI * u)
        return V(m) - R @ V((0, POT_H / 2, 0)), R, u < 0.5
    R = hd.Rx(PI); m = V((DEM_P[0], POT_H / 2, DEM_P[2])); return m - R @ V((0, POT_H / 2, 0)), R, False
_HELD_MID = [None]
def _fib(n):
    i = np.arange(n) + 0.5; ph = np.arccos(1 - 2 * i / n); th = PI * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1)
_SPH = _fib(1500); LAD_B = 0.49
def _pot_in(c, R, X, m):
    L = (X - c) @ R; r = np.hypot(L[..., 0], L[..., 2]); y = L[..., 1]
    return (r < POT_R + m) & (y > -m) & (y < POT_H + m)
def _lad_bad(g, D, c, R):
    bad = _pot_in(c, R, g + D * LAD_B, 0.092) | ((g + D * LAD_B)[..., 1] < 0.09)                       # (and never into the ground)
    for s_ in (0.06, 0.15, 0.24, 0.33, 0.42): bad |= _pot_in(c, R, g + D * s_, 0.028)
    return bad
def ladle_solve(g, d0, potp, strike=0.0):
    """handle direction near d0 whose shaft + bowl stay OUT of the pot; with strike > 0 the bowl is pulled onto the pot's wall"""
    c, R, _ = potp; g = V(g, float); d0 = nz(d0)
    if strike <= 0 and not _lad_bad(g, d0[None], c, R)[0]: return d0
    Lg = R.T @ (g - c); h = nz(V((Lg[0], 0.0, Lg[2]))); W = c + R @ (h * (POT_R + 0.094) + V((0, POT_H * 0.62, 0)))
    def cost(D):
        k = np.arccos(np.clip(D @ d0, -1, 1))
        if strike > 0: k = (1 - strike) * k + strike * 6.0 * np.linalg.norm(g + D * LAD_B - W, axis=1)
        return k + 100.0 * _lad_bad(g, D, c, R)
    D = _SPH; b = D[np.argmin(cost(D))]
    for st in (0.06, 0.02, 0.007):                                                                   # local refine (smooth from frame to frame)
        u, v = hd.frame_for(b, (0, 1.0, 0)); gg = np.array([(i, j) for i in range(-4, 5) for j in range(-4, 5)], float) * st
        Dn = b[None] + gg[:, :1] * V(u)[None] + gg[:, 1:] * V(v)[None]; Dn /= np.linalg.norm(Dn, axis=1, keepdims=True); b = Dn[np.argmin(cost(Dn))]
    return b
def ladle_faces(C, t, potp):
    lad = C['lad']; Pp = C['pip']
    if lad is None or Pp is None: return [], None
    if isinstance(lad, tuple) and lad[0] == 'stir':
        g = grip_pt(Pp, 'r', 0.05, 0.0); c = V(STOVE) + V((0, STOVE_H + 0.05, 0)); return ladle(g, nz(c - g))
    if isinstance(lad, tuple) and lad[0] == 'pull':                                                   # straight up out of the stew, then turned up
        g = grip_pt(Pp, 'r', 0.05, 0.0); c = V(STOVE) + V((0, STOVE_H + 0.05, 0)); ds = nz(c - stir_hand(T_RUN[0]))
        d = nz(lerp3(ds, hd.Ry(Pp['yaw']) @ V((0.15, 0.85, 0.5)), lad[2]))
        return ladle(g, ladle_solve(g, d, potp) if (potp is not None and lad[2] > 0) else d)
    if lad == 'belt':
        p = V(Pp['_pel']) + hd.Ry(Pp['yaw']) @ V((0.2, -0.05, 0.05)); return ladle(p, (0, -1.0, 0.1))
    g = grip_pt(Pp, 'r', 0.05, 0.0); yaw = Pp['yaw']
    d0 = nz(hd.Ry(yaw) @ V((0.25, -0.75, 0.6))) if scene(t) in ('rat2', 'all') else nz(hd.Ry(yaw) @ V((0.15, 0.85, 0.5)))
    st = C['pot']
    if potp is not None and (st == 'held' or (isinstance(st, tuple) and st[0] == 'down')): d0 = ladle_solve(g, d0, potp, Pp.get('strike', 0.0))
    return ladle(g, d0)

def flames(c, w, t, k=1.0, seed=0, n=5, h=0.7):
    Q = []
    for i in range(n):
        x = (i / max(1, n - 1) - 0.5) * w; ph = t * (7 + 3 * hsh(i, seed)) + 6 * hsh(i, seed + 1)
        hh = h * k * (0.6 + 0.4 * abs(math.sin(ph))); b = V(c) + V((x, 0, 0.1 * math.sin(ph * 0.7)))
        for j, (col, sc_) in enumerate((((255, 120, 40), 1.0), ((255, 200, 80), 0.55))):
            q = hd.face([tuple(b + V((-0.16 * sc_ * k, 0, 0))), tuple(b + V((0.04 * math.sin(ph), hh * sc_, 0))), tuple(b + V((0.16 * sc_ * k, 0, 0)))], col, emit=True)
            q2 = hd.face([tuple(b + V((0, 0, -0.16 * sc_ * k))), tuple(b + V((0.04 * math.sin(ph), hh * sc_, 0))), tuple(b + V((0, 0, 0.16 * sc_ * k)))], col, emit=True)
            Q += [x_ for x_ in (q, q2) if x_]
    return Q
def town_dmg(t):
    """0..1: the town only takes damage once the duel starts, one chunk per clash"""
    if t < T_COPY1[1]: return 0.0
    n_ = int((t - T_COPY1[1]) / 0.75); fr_ = (t - T_COPY1[1]) / 0.75 - n_; span = (T_KL1 - T_COPY1[1]) / 0.75
    return min(1.0, (n_ + sm(seg01(fr_, 0.25, 0.45))) / span)
def roof_fire(t):
    k = sm(seg01(t, T_COPY1[1] + 0.2, T_COPY1[1] + 1.4)) * (1 - sm(seg01(t, T_QUEST, T_QUEST + 0.8)))
    if k <= 0.01: return [], 0.0
    Q = []
    for i, hs in enumerate(HOUSES[:6]):
        x, z, yaw, w, d, h = hs[:6]; R = hd.Ry(yaw); ridge = h + w * 0.45
        Q += flames(V((x, 0, z)) + R @ V((0, ridge - 0.05, d * (0.25 - 0.5 * hsh(i, 9)))), 1.4, t, k, seed=i * 3, n=4, h=1.0)
    return Q, k
def sparks(t, c, t0, life=0.3, n=10, seed=0):
    if not (t0 <= t < t0 + life): return []
    u = seg01(t, t0, t0 + life); Q = []
    for i in range(n):
        a = 2 * PI * hsh(i, seed); b = (hsh(i, seed + 1) - 0.3) * 1.2; r = 0.5 * u * (0.6 + 0.6 * hsh(i, seed + 2))
        p = V(c) + V((r * math.cos(a) * math.cos(b), r * math.sin(b) + 0.1 * u, r * math.sin(a) * math.cos(b))) - V((0, 0.4 * u * u, 0)); s_ = 0.025 * (1 - u) + 0.006
        Q += emit(hd.bx(tuple(p), hd.Ry(a), (s_, s_, s_ * 2.5), mixc((255, 250, 200), (255, 150, 50), u)))
    return Q
def puff(t, c, t0, life=0.6, n=12, r1=0.4, seed=0, col=(246, 244, 236)):
    if not (t0 <= t < t0 + life): return []
    u = seg01(t, t0, t0 + life); Q = []
    for i in range(n):
        a = 2 * PI * (i + hsh(i, seed)) / n; b = hsh(i, seed + 3) - 0.3; r = r1 * (1 - (1 - u) ** 2)
        p = V(c) + V((r * math.cos(a), r * b + 0.15 * u, r * math.sin(a))); s_ = r1 * 0.35 * (1 - u) + 0.02
        Q += hd.ellip(tuple(p), np.eye(3), (s_, s_, s_), 6, 4, col)
    return Q
def dust(t, t0, c, life=1.0, n=22, r0=0.8, r1=3.6, sz=0.32):
    if not (t0 <= t < t0 + life): return []
    u = seg01(t, t0, t0 + life); Q = []; c = V(c, float)
    for i in range(n):
        a = 2 * PI * (i + 0.5 * hsh(i, 7)) / n; r = lerp(r0, r1, 1 - (1 - u) ** 2) * (0.85 + 0.3 * hsh(i, 8)); s_ = sz * (1 - u) + 0.04
        p = c + V((r * math.sin(a), 0.15 + 0.5 * u * hsh(i, 9), r * math.cos(a)))
        Q += hd.bx(tuple(p), hd.Ry(a), (s_, s_ * 0.7, s_), mixc((200, 170, 130), (230, 210, 180), u))
    return Q
def fireball(t):
    if not (T_FALL[0] <= t < T_LAND + 0.05): return []
    u = seg01(t, *T_FALL); c = V(lerp3((DEM_P[0], 9.0, DEM_P[2] + 3.0), DEM_P, 1 - (1 - u) ** 2)) + V((0, 1.2, 0)); Q = []
    for i in range(10):
        p = c + V((0.4 * math.sin(i * 2.1 + t * 9), 1.0 * i / 10 * 1.6, 0.3 * i / 10 * 1.6 + 0.3 * math.cos(i * 1.3 + t * 8))); s_ = 0.9 - 0.07 * i
        Q += emit(hd.ellip(tuple(p), np.eye(3), (s_, s_, s_), 8, 5, mixc((255, 240, 160), (255, 90, 30), i / 9)))
    return Q
def fire_ring(t):
    if not (T_LAND <= t < T_LAND + 1.4): return []
    u = seg01(t, T_LAND, T_LAND + 1.4); r = lerp(0.6, 3.2, 1 - (1 - u) ** 2); Q = []
    for i in range(14):
        a = 2 * PI * i / 14; Q += flames(V(DEM_P) + V((r * math.sin(a), 0, r * math.cos(a))), 0.5, t, 1.0 - u, seed=40 + i, n=2, h=0.9)
    return Q
def slime_q(t):
    s = slime_pose(t)
    if s is None: return []
    p, hop = s; c = V(p) + V((0, 0.2 + 0.25 * hop, 0)); sq = 1 + 0.25 * (1 - hop)
    Q = hd.ellip(tuple(c), np.eye(3), (0.24 * sq, 0.2 / sq, 0.24 * sq), 12, 7, (110, 210, 110), colfn=lambda i, j, cl: (90, 186, 96) if cl[1] < -0.1 else (120, 222, 124))
    for sd in (1, -1): Q += hd.ellip(tuple(c + V((sd * 0.08, 0.06, -0.2))), np.eye(3), (0.035, 0.05, 0.02), 6, 4, (20, 30, 20))
    return Q
def kitchen_pot(t):
    c = V(KIT) + V((0.0, 0.89, 1.5)); lift = 0.11 * sm(seg01(t, *T_LID)); tilt = -0.25 * sm(seg01(t, *T_LID))
    Q = pot(c, None, lid=(lift, tilt), chain=lift < 0.02, stew=False)
    if t >= T_LID[0]:
        if lift < 0.03: Q += pot(c, None, lid=None, chain=True, stew=False)[:0]
        rattle_ = 0.0
    if t >= T_EYES:
        k = sm(seg01(t, T_EYES, T_EYES + 0.25))
        for sd in (1, -1):
            Q += emit(hd.ellip(tuple(c + V((sd * 0.055, POT_H + 0.035, -0.2))), np.eye(3), (0.03 * k, 0.018 * k, 0.01), 8, 4, (255, 40, 30)))
            Q += emit(hd.ellip(tuple(c + V((sd * 0.055, POT_H + 0.035, -0.212))), np.eye(3), (0.008 * k, 0.012 * k, 0.004), 6, 3, (255, 230, 120)))
    return Q

def world(t, cam, fov):
    C = cast(t); sc = scene(t)
    if sc == 'kitchen':
        layers = [get_set('kit'), C['pip_q'], kitchen_pot(t)]
        L = [(tuple(V(KIT) + V((1.2, 1.2, 0.95))), (255, 200, 120), 1.6), (tuple(V(KIT) + V((0.0, 0.4, 0.9))), (255, 130, 60), 1.4 * (0.85 + 0.15 * math.sin(t * 9))),
             ((-20, 18, -10), (90, 100, 160), 0.25)]
        if t >= T_EYES: L.append((tuple(V(KIT) + V((0.0, 1.3, 1.2))), (255, 40, 30), 0.8 * sm(seg01(t, T_EYES, T_EYES + 0.4))))
        return layers, L
    layers = [get_set('sq'), get_set('sky'), dtx.birds(t)]
    def add(Q, P):
        if P is None or not Q: return
        layers.append(Q)
    add(C['knight_q'], C['knight']); layers.append(C['knight_sw'])
    add(C['rat_q'], C['rat']); add(C['demon_q'], C['demon']); layers.append(C['demon_sw'])
    add(C['pip_q'], C['pip']); add(C['bully_q'], C['bully'])
    for P, Q in zip(C['vil'], C['vil_q']): add(Q, P)
    potp = pot_place(C, t)
    if potp is not None:
        c, R, stew = potp; layers.append(pot(c, R, stew=stew))
        if C['pot'] == 'held': _HELD_MID[0] = tuple(c + R @ V((0, POT_H / 2, 0)))
    lq, bowl = ladle_faces(C, t, potp); layers.append(lq)
    if sc == 'baby':
        layers.append(C['baby_q']); layers.append(C['dmini_q'])
        Bb = C['baby']; g = grip_pt(Bb, 'r', 0.03, 0.0); rq, _ = rattle(g, Bb['_rd']); layers.append(rq)
        if T_POOF <= t: layers.append(puff(t, C['dmini_nose_last'] if 'dmini_nose_last' in C else (CRIB[0] - 0.1, 0.75, CRIB[2] - 0.45), T_POOF, 0.7, r1=0.35))
    layers.append(slime_q(t))
    layers.append(fireball(t)); layers.append(fire_ring(t)); layers.append(dust(t, T_LAND - 0.02, DEM_P))
    rf, rk = roof_fire(t); layers.append(rf)
    if sc in ('duel', 'run', 'klang') and t >= T_COPY1[1]:                                              # sparks on every clash
        n_ = int((t - T_COPY1[1]) / 0.75); t0 = T_COPY1[1] + n_ * 0.75 + 0.1875
        layers.append(sparks(t, lock_pt(t), t0, 0.35, 12, seed=n_ * 5))
    for tk in (T_KL1, T_KL2, T_KL3):
        if tk <= t < tk + 0.3 and bowl is not None: layers.append(sparks(t, bowl, tk, 0.3, 10, seed=int(tk * 10)))
    if sc == 'shrink': layers.append(puff(t, V(DEM_P) + V((0, 0.4, 0)), T_SHR[1] - 0.1, 0.5, r1=0.5, seed=7))
    if sc == 'trap': layers.append(dust(t, T_SLAM[1], DEM_P, life=0.6, n=14, r0=0.3, r1=0.8, sz=0.08))
    if sc == 'rat2': layers.append(puff(t, (RAT_LAST[0][0], 0.12, RAT_LAST[0][2]), T_TAP + 0.05, 0.6, r1=0.3, seed=21))
    L = [((40, 14, 50), (255, 222, 180), 2.5), ((-20, 18, -10), (176, 186, 226), 1.0), ((-2.0, 3.0, -3.0), (255, 236, 210), 0.5)]
    if rk > 0: L.append(((0.0, 4.0, 4.0), (255, 120, 50), 1.4 * rk))
    if C['demon'] is not None and sc in ('land', 'demon', 'duel', 'run', 'klang'): L.append((tuple(V(DEM_P) + V((0, 1.6, -1.2))), (255, 110, 50), 0.9))
    return layers, L

def frame_low(t, cam_over=None):
    pos, tgt, fov = cam_shot(t) if cam_over is None else cam_over; cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t, cam, fov)
    kit = scene(t) == 'kitchen'
    R = Renderer(W, H, fog=(40, 30, 30) if kit else (226, 196, 170))
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=40, fog_end=420, ambient=0.22 if kit else 0.5, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.04, 1.0, 0.95]) - 128) * 1.28 + 124, 0, 255)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), (cam, fov)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else int(x)
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(cov=('CANAVARLAR NEDEN', 'SENINLE SEVIYE', 'ATLAR?') if TRL else ('WHY DO MONSTERS', 'LEVEL UP', 'WITH YOU?'),
          later='SONRA' if TRL else 'LATER', spring='GECEN BAHAR' if TRL else 'LAST SPRING', day3='3. GUN' if TRL else 'DAY 3',
          town='KASABA' if TRL else 'TOWN HP', quest='GOREV TAMAM' if TRL else 'QUEST COMPLETE', klang='KLANG!', lv='SV' if TRL else 'LV',
          pause='DURAKLAT' if TRL else 'PAUSE')
for _v in TX.values():
    for _s in (_v if isinstance(_v, tuple) else (_v,)): font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230); GRY = (150, 150, 150); RED = (232, 60, 52); GRN = (96, 236, 110)
def scr_pt(cf, p):
    cam, fov = cf; cx, cy, cz, yaw, pitch = cam; d = V(p, float) - V((cx, cy, cz))
    if float(d @ Camera.direction(yaw, pitch)) < 0.25: return None
    x, y = look._screen(cam, fov, W, H, V([p], float)); return x[0] * S, y[0] * S
def tag(d, cf, head, text, bg, fg=(20, 20, 24), sc=4, lift=0.32, maxd=9.0, pop=1.0):
    if head is None or np.linalg.norm(V(head) - V(cf[0][:3])) > maxd: return None
    p = scr_pt(cf, V(head) + V((0, lift, 0)))
    if p is None or not (-200 < p[0] < 1280 and 40 < p[1] < 1900): return None
    sc = max(2, int(round(sc * pop))); x, y = p; w = tw(text, sc) + 24; h = 7 * sc + 18
    d.rectangle([x - w / 2 - 4, y - h - 4, x + w / 2 + 4, y + 4], fill=(0, 0, 0)); d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=bg)
    look.draw_cells(d, look.text_cells(text, int(x - tw(text, sc) / 2), int(y - h + 9), sc, fg), 0)
    return x, y - h / 2
def dashed(d, a, b, col, w=7, dash=26, gap=16, ph=0.0, frac=1.0):
    """a dashed line from a to b (screen px), drawn up to `frac` of its length, dashes crawl with ph"""
    a = V(a, float); b = V(b, float); L_ = np.linalg.norm(b - a)
    if L_ < 1: return
    u = (b - a) / L_; s = -((ph * (dash + gap)) % (dash + gap)); Lf = L_ * frac
    while s < Lf:
        s0 = max(0.0, s); s1 = min(Lf, s + dash)
        if s1 > s0:
            p0 = a + u * s0; p1 = a + u * s1
            d.line([tuple(p0), tuple(p1)], fill=(0, 0, 0), width=w + 6); d.line([tuple(p0), tuple(p1)], fill=col, width=w)
        s += dash + gap
    if frac >= 1.0:                                                                              # arrow head at the target
        n_ = V((-u[1], u[0])); tip = b; bk = b - u * 34
        d.polygon([tuple(tip), tuple(bk + n_ * 18), tuple(bk - n_ * 18)], fill=col, outline=(0, 0, 0))
def look_line(d, cf, src, dst, t, col=RED, t0=None, w=7):
    a = scr_pt(cf, src); b = scr_pt(cf, dst)
    if a is None or b is None: return None
    fr_ = 1.0 if t0 is None else sm(seg01(t, t0, t0 + 0.3))
    dashed(d, a, b, col, w=w, ph=t * 2.2, frac=fr_); return a, b
def fly_num(d, a, b, text, t, t0, t1, col=GLD):
    """the copied LV number flies along the look line from the target (b) to the monster (a)"""
    if not (t0 <= t < t1) or a is None or b is None: return
    u = sm(seg01(t, t0, t1)); p = V(b) + (V(a) - V(b)) * u; sc = 7
    ctext(d, text, int(p[1] - 30), sc, col, o=5, x=int(p[0] - tw(text, sc) / 2))
def lvs(v): return TX['lv'] + ' ' + ('???' if v is None else str(v))
def head_of(P): return None if P is None or '_head' not in P else P['_head']
def overlays(d, t, cf, real_t=None):
    C = cast(t); sc = scene(t); rt = t if real_t is None else real_t
    K = C['knight']; R = C['rat']; Dm = C['demon']; Pp = C['pip']
    kh = head_of(K); ph_ = head_of(Pp)
    # --- look lines (drawn first, tags on top)
    if R is not None and sc in ('open', 'day3'):
        look_line(d, cf, R['_eyes'], V(kh) + V((0, 0.05, 0)), t)
    if sc == 'baby' and C.get('dmini') is not None and t >= T_BLOOK:
        Bb = C['baby']; ab = look_line(d, cf, C['dmini_eyes'], V(Bb['_head']), t, t0=T_BLOOK)
        if ab: fly_num(d, ab[0], ab[1], '1', t, T_BLOOK + 0.25, T_BSHR[0] + 0.45, col=(220, 220, 220))
    if Dm is not None and '_head' in Dm:
        de = V(Dm['_head']) + (V((0, 0.02, 0)) * C['demon_s'])
        tgt = None; t0 = None; col = RED
        if sc in ('duel', 'run', 'beat') or (sc == 'klang' and t < T_TURN[0]): tgt = V(kh); t0 = T_LOOK1
        elif sc == 'klang': u = sm(seg01(t, *T_TURN)); tgt = lerp3(V(kh), V(ph_), u)
        elif sc == 'shrink': tgt = V(ph_)
        elif sc == 'trap':
            lk = sm(seg01(t, T_RG[0], T_RG[0] + 0.35)) * (1 - sm(seg01(t, T_KL2 + 0.1, T_KL2 + 0.3)))
            tgt = lerp3(V(ph_), V(kh), lk) if ph_ is not None and kh is not None else None
        if tgt is not None:
            ab = look_line(d, cf, de, tgt, t, t0=t0)
            if ab and sc == 'duel': fly_num(d, ab[0], ab[1], '99', t, *T_COPY1)
            if ab and sc == 'trap': fly_num(d, ab[0], ab[1], '70', t, T_RG[0] + 0.2, T_RG[0] + 1.0); fly_num(d, ab[0], ab[1], '1', t, T_KL2 + 0.15, T_KL2 + 0.6, col=(220, 220, 220))
            if ab and sc == 'shrink': fly_num(d, ab[0], ab[1], '1', t, T_SHR[0] - 0.4, T_SHR[0] + 0.3, col=(220, 220, 220))
    if R is not None and sc in ('rat2',) and t >= T_RLOOK:
        tgt = V(kh) if t < T_KL3 + 0.15 else V(ph_)
        ab = look_line(d, cf, R['_eyes'], tgt, t, t0=T_RLOOK if t < T_KL3 + 0.15 else T_KL3 + 0.15)
        if ab and t < T_KL3: fly_num(d, ab[0], ab[1], '99', t, T_RLOOK + 0.1, T_RGROW[1])
    if sc == 'all' and ph_ is not None:                                                             # everyone looks at Pip (white)
        srcs = [head_of(K), head_of(C['bully'])] + [head_of(P) for P in C['vil']]
        for i, s_ in enumerate(srcs):
            if s_ is not None and t >= T_ALL + 0.3 + 0.2 * i: look_line(d, cf, s_, ph_, t, col=(250, 250, 250), t0=T_ALL + 0.3 + 0.2 * i, w=6)
    # --- tags
    if R is not None and sc in ('open', 'day3', 'rat2'):
        v = rat_lv(t); tag(d, cf, R['_head'], lvs(v), (255, 140, 130), lift=0.12 * max(0.3, C['rat_s']) + 0.1, sc=5 if sc != 'rat2' else 4)
    if K is not None and (sc != 'open' or t >= 2.4) and sc not in ('baby', 'pip', 'kitchen'):
        tag(d, cf, kh, lvs(99), GLD, sc=4)
    if Dm is not None and '_head' in Dm:
        v = demon_lv(t); s_ = C['demon_s']; pop = 1.35 if sc == 'shrink' else 1.0
        tag(d, cf, Dm['_head'], lvs(v), (255, 120, 110), sc=5 if sc in ('shrink', 'duel') else 4, lift=0.3 * s_ + 0.08, pop=pop, maxd=14)
    if Pp is not None and sc not in ('kitchen',):
        r = tag(d, cf, ph_, lvs(1), (200, 200, 200), sc=5 if sc in ('beat', 'pip') else 4, lift=0.26)
    if C['bully'] is not None and sc in ('pip', 'all'): tag(d, cf, head_of(C['bully']), lvs(30), (240, 180, 120), sc=4)
    if sc == 'all':
        for i, P in enumerate(C['vil']):
            if P is not None: tag(d, cf, head_of(P), lvs((7, 12, 4)[i]), WHT, sc=3)
    if sc == 'baby':
        tag(d, cf, C['baby']['_head'], lvs(1), (220, 220, 220), sc=4, lift=0.2)
        if C.get('dmini') is not None:
            v = 40 if t < T_BSHR[0] else roll(40, 1, t, *T_BSHR); tag(d, cf, C['dmini_eyes'], lvs(v), (255, 140, 130), sc=4, lift=0.25)
    if sc in ('trap', 'rat2', 'all') and t >= T_SLAM[1]:                                            # LV 0 on the pot
        tag(d, cf, (DEM_P[0], POT_H + 0.95 if sc != 'trap' else POT_H + 0.95, DEM_P[2]), lvs(0), (255, 120, 110), sc=4, lift=0.0)
    if sc == 'kitchen':
        c = V(KIT) + V((0.0, 0.89 + POT_H + 0.3, 1.5))
        v = 0 if t < T_INTO else roll(0, 99, t, T_INTO, T_INTO + 1.6)
        tag(d, cf, c, lvs(v) if t < T_INTO + 1.6 else lvs(None), (255, 120, 110), sc=5, lift=0.0)
        if t >= T_INTO:                                                                              # the look line comes AT the viewer
            a = scr_pt(cf, V(KIT) + V((0.0, 0.89 + POT_H + 0.035, 1.3)))
            if a is not None:
                u = sm(seg01(t, T_INTO, T_INTO + 0.5)); b = (lerp(a[0], 540, u), lerp(a[1], 1960, u))
                dashed(d, a, b, RED, w=int(lerp(7, 26, u)), ph=t * 2.5, frac=1.0 if u >= 1 else 0.999)
    # --- HUD
    if T_LAND + 0.4 <= t < T_QUEST + 0.6 and sc not in ('kitchen',):
        f = 1.0 - 0.62 * town_dmg(t); f = f + (1 - f) * sm(seg01(t, T_QUEST, T_QUEST + 0.5))
        ctext(d, TX['town'], 92, 5, (255, 220, 200), x=64); x0, x1, y0, y1 = 64, 560, 140, 168
        d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(0, 0, 0)); d.rectangle([x0, y0, x1, y1], fill=(50, 20, 24))
        d.rectangle([x0, y0, x0 + (x1 - x0) * f, y1], fill=(214, 40, 44) if f < 0.5 else (230, 150, 40))
    if sc == 'day3': ctext(d, TX['day3'], 300, 10, WHT, o=6)
    for tk in (T_KL1, T_KL2, T_KL3):
        if tk <= t < tk + 0.55:
            u = seg01(t, tk, tk + 0.55); s2 = 17 if u < 0.15 else 15
            ctext(d, TX['klang'], int(760 - 40 * u), s2, (255, 236, 120), o=10)
    if T_QUEST <= t < T_QUEST + 2.2 and sc == 'trap':
        pp = 1 - sm(seg01(t, T_QUEST, T_QUEST + 0.2)); s2 = 10 + int(round(3 * pp)); w = tw(TX['quest'], s2)
        d.rectangle([540 - w / 2 - 40, 330, 540 + w / 2 + 40, 330 + 8 * s2 + 50], fill=(20, 16, 40)); d.rectangle([540 - w / 2 - 40, 330, 540 + w / 2 + 40, 330 + 8 * s2 + 50], outline=GLD, width=8)
        ctext(d, TX['quest'], 355, s2, GLD, o=6)
    if real_t is None or real_t == t: cover(d, rt)
def cover(d, t):
    if not (0 <= t < F(1.9)): return
    sc = (8, 11, 11); y = 170; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[1] - 14, 540 + w / 2 + 30, ys[1] + 8 * sc[1] + 18], fill=(110, 16, 24))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, (255, 222, 40), WHT)): ctext(d, s, yy, c, col, o=6)

# ---- the tape look (flash-forward + memory): sepia, scanlines, jitter, chroma, wobble in/out, blinking label
_yy, _xx = np.mgrid[0:H * S, 0:W * S]; _VIG = (1 - 0.75 * np.clip(((_xx / (W * S) - 0.5) / 0.6) ** 2 + ((_yy / (H * S) - 0.5) / 0.6) ** 2, 0, 1)).astype(np.float32)
_SCAN = (1 - 0.28 * ((np.arange(H * S) // 3) % 2)).astype(np.float32)[:, None]
def tape(arr, t, a, b, label, fwd=True, paused=False):
    g = arr @ np.array([0.3, 0.59, 0.11], np.float32)
    out = np.stack([g * 1.08 + 18, g * 0.9 + 6, g * 0.66 - 4], -1)
    out = out * _SCAN[..., None] * _VIG[..., None]
    out[..., 0] = np.roll(out[..., 0], 5, axis=1)                                                  # chroma edge
    if not paused: out = np.roll(out, int(3 * math.sin(t * 61)), axis=1)                           # jitter
    w_in = 1 - seg01(t, a, a + 0.3); w_out = seg01(t, b - 0.25, b); w = max(w_in, w_out)
    if w > 0:                                                                                      # tracking wobble + a rolling noise band
        rows = np.arange(H * S); off = (w * 60 * np.sin(rows / 37.0 + t * 40)).astype(int)
        out = np.stack([out[i_, :, :] if o_ == 0 else np.roll(out[i_, :, :], o_, axis=0) for i_, o_ in enumerate(off)], 0)
        by = int(((t - a) * 2400) % (H * S)); out[max(0, by - 60):by + 60] = out[max(0, by - 60):by + 60] * 0.4 + 150 * w
    out = np.clip(out, 0, 255)
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im)
    if int(t * 2.5) % 2 == 0 or paused:                                                            # >> LATER / << LAST SPRING (drawn triangles)
        x0, y0 = 60, 70; c_ = WHT
        for k_ in range(2):
            xo = x0 + k_ * 40
            tri = [(xo, y0), (xo + 38, y0 + 30), (xo, y0 + 60)] if fwd else [(xo + 38, y0), (xo, y0 + 30), (xo + 38, y0 + 60)]
            d.polygon(tri, fill=c_, outline=(0, 0, 0))
        ctext(d, label, y0 + 6, 7, c_, o=5, x=x0 + 100)
    if paused:                                                                                     # PAUSE ||
        d.rectangle([930, 70, 950, 130], fill=WHT, outline=(0, 0, 0)); d.rectangle([970, 70, 990, 130], fill=WHT, outline=(0, 0, 0))
    return np.asarray(im).astype(np.float32)

COL = {'N': (242, 238, 226)}
_WHT = (250, 248, 240)
SUBS = look.WordPop(SCR, LINES, W, H, S, {'K': _WHT, 'Y': _WHT, 'D': (255, 150, 110), 'S': (255, 150, 110), 'W': (255, 120, 100)}, sub_y=0.64,
                    hil={'MONSTER', 'LOOKING', 'LADLE', 'BABY', 'NOTHING', 'NINETY-NINE', 'LOOK', 'GROWING', 'DARK', 'EVERYONE', 'POT', 'SEE'})
from nightkit import cta
CTA = cta.Achievement(t0=T_QUEST + 1.3, lang=SUB_LANG, dur=F(0.5), y=560)

def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); src = t; cam_over = None; flash = None
    if sc == 'ff':
        src = T_FF_SRC - 0.7 + min(1.0, seg01(t, T_FF[0], T_FREEZE)) * 0.7; cam_over = FF_CAM
        flash = (T_FF[0], T_FF[1], TX['later'], True, t >= T_FREEZE)
    elif sc == 'beat' and T_MEM[0] <= t < T_MEM[1]:
        src = lerp(T_BLOOK - 0.15, T_BSHR[1] + 0.1, seg01(t, *T_MEM)); flash = (T_MEM[0], T_MEM[1], TX['spring'], False, False)
    img, cf = frame_low(src, cam_over); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    overlays(d, src, cf, real_t=t)
    arr = np.asarray(im).astype(np.float32)
    if flash: arr = tape(arr, t, flash[0], flash[1], flash[2], fwd=flash[3], paused=flash[4])
    arr = SUBS.apply(arr, t); arr = CTA.apply(arr, t)
    for tk in (T_KL1, T_KL2, T_KL3):                                                               # KLANG: white flash + shake
        if tk <= t < tk + 0.08: arr = arr + (255 - arr) * 0.45
        if tk <= t < tk + 0.35:
            a_ = 20 * (1 - seg01(t, tk, tk + 0.35)); arr = np.roll(arr, (int(a_ * math.sin(t * 97)), int(a_ * math.cos(t * 71))), axis=(0, 1))
    if T_LAND <= t < T_LAND + 0.35:
        a_ = 26 * (1 - seg01(t, T_LAND, T_LAND + 0.35)); arr = np.roll(arr, (int(a_ * math.sin(t * 97)), int(a_ * math.cos(t * 71))), axis=(0, 1))
        if t < T_LAND + 0.1: arr = arr + (V((255, 200, 140)) - arr) * 0.5
    if T_SLAM[1] <= t < T_SLAM[1] + 0.25:
        a_ = 14 * (1 - seg01(t, T_SLAM[1], T_SLAM[1] + 0.25)); arr = np.roll(arr, (int(a_ * math.sin(t * 97)), 0), axis=(0, 1))
    if sc == 'kitchen' and t >= T_INTO:                                                            # last beat: red creep at the edges
        k = sm(seg01(t, T_INTO, DUR)); arr = arr * (1 - (1 - _VIG) * 0.6 * k)[..., None] + (V((120, 0, 0)) * (1 - _VIG)[..., None] * 0.5 * k)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (b - a) * f, 2) for i, (n_, a) in enumerate(CUTS) for b in [cut_end(n_)] for f in (0.2, 0.7)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_ml_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_ml.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 9) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=71); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, glide=0.0, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); fr_ = f * (1 + glide * tt / d); ph = np.cumsum(fr_) / sr
        x = sum(a * np.sin(2 * np.pi * ph * (k + 1)) for k, a in enumerate(harm)); put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def nb(t0, d, lo, hi, v, seed, shape=2, buf=None): put(FX if buf is None else buf, s.filt_short(s.noise(d, seed), lo=lo, hi=hi) * np.sin(np.pi * s.T(d) / d) ** shape, t0, v)
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def klang(t0, v=0.12):
        """a big iron pot hit: inharmonic partials, long ring, plus a click"""
        tt = s.T(1.6); x = np.zeros_like(tt)
        for f, a, dec in ((310, 1.0, 2.2), (523, 0.7, 2.8), (847, 0.55, 3.5), (1240, 0.4, 4.5), (1763, 0.3, 6.0), (2490, 0.2, 8.0)):
            x += a * np.sin(2 * np.pi * f * tt * (1 + 0.002 * np.sin(2 * np.pi * 5 * tt))) * np.exp(-tt * dec)
        put(FX, x * np.minimum(1, tt / 0.002), t0, v); nb(t0, 0.06, 2000, 9000, v * 0.8, int(t0 * 7), 0.5); thud(t0, 90, v * 0.8, 0.25)
    def tape_sfx(t0, fwd=True, d=0.35):
        tt = s.T(d); f = (300 + 2400 * tt / d) if fwd else (2600 - 2300 * tt / d)
        put(FX, np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt / d), t0, 0.025); nb(t0, d, 1500, 7000, 0.03, int(t0 * 13), 1.0)
    def clunk(t0, v=0.06): thud(t0, 140, v, 0.12); nb(t0, 0.04, 800, 4000, v * 0.6, int(t0 * 17), 0.5)
    # ---- village bed (birds + murmur) until the landing; fire crackle after; inn night ambience in the kitchen
    live = np.clip((T_LAND - t) / 0.4, 0, 1) + np.clip((t - T_QUEST - 0.5) / 1.0, 0, 1) * (t < T_KIT)
    BED += s.filt(s.rng.normal(0, 1, n), lo=250, hi=1400) * 0.011 * (0.7 + 0.3 * np.sin(t * 2.1) * np.sin(t * 0.7)) * live
    k = 0; x = 0.3
    while x < T_KIT:
        if x < T_LAND or x > T_QUEST + 0.5:
            m0 = 88 + 6 * hsh(k, 3)
            for j in range(2 + int(3 * hsh(k, 4))): tone(x + 0.09 * j, m0 + 3 * hsh(j, k), 0.07, 0.005, dec=30, glide=0.25 * (1 if j % 2 else -1), buf=BED)
        x += 0.5 + 1.3 * hsh(k, 5); k += 1
    fire = np.clip((t - T_LAND) / 0.6, 0, 1) * np.clip((T_QUEST + 0.6 - t) / 0.6, 0, 1)
    # v3 (Enes: 'the sound crackles' from the landing to QUEST COMPLETE + in the kitchen): the old crackle gated SINGLE SAMPLES of noise
    # (~170 digital clicks a second). Now: sparse wood-fire pops (~6 a second), each a soft 3-12 ms filtered burst with a short decay.
    cr = np.zeros(n); rg = np.random.default_rng(73); x_ = 0.0
    while x_ < DUR:
        x_ += rg.exponential(1 / 4.0); L_ = int(sr * rg.uniform(0.003, 0.012)); i_ = int(x_ * sr)
        if i_ + L_ >= n: break
        b_ = rg.normal(0, 1, L_) * np.exp(-np.arange(L_) / (L_ * 0.3)) * rg.uniform(0.25, 1.0); cr[i_:i_ + L_] += b_
    cr = s.filt(cr, lo=500, hi=2500) * 0.15
    BED += (s.filt(s.rng.normal(0, 1, n), lo=60, hi=500) * 0.02 + cr * 0.25) * fire
    kit = (t >= T_KIT).astype(float)
    BED += (s.filt(s.rng.normal(0, 1, n), lo=80, hi=700) * 0.008 + cr * 0.12) * kit
    x = T_KIT + 0.3
    while x < DUR - 0.5:
        tone(x, 98, 0.05, 0.004, dec=40, buf=BED); tone(x + 0.07, 98, 0.05, 0.003, dec=40, buf=BED); x += 0.9 + 0.4 * hsh(int(x * 10), 2)   # crickets
    # ---- music: bright village tune -> battle drums -> (beat: nothing) -> rising beat -> tuba wah -> fanfare -> quiet
    def tune(a, b, mel, step=0.24, v=0.015, base=0):
        x = a; k = 0
        while x < b:
            if not (T_FF[0] <= x < T_FF[1]):
                tone(x, mel[k % len(mel)] + base, step * 0.9, v, dec=6, harm=(1.0, 0.0, 0.3), buf=MUS)
                if k % 2 == 0: tone(x, mel[k % len(mel)] - 24 + base, step * 1.8, v * 0.7, dec=3, harm=(1.0, 0.5), buf=MUS)
            x += step; k += 1
    VILL = [72, 76, 79, 76, 77, 74, 71, 74, 72, 76, 79, 84, 83, 79, 77, 74]
    tune(0.0, T0['08'], VILL)
    def drone(a, b, v=0.03):
        d_ = b - a
        if d_ <= 0: return
        tt = s.T(d_); env = np.minimum(1, tt / 0.4) * np.minimum(1, (d_ - tt) / 0.3)
        put(MUS, (np.sin(2 * np.pi * 49 * tt) + 0.5 * np.sin(2 * np.pi * 73.4 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 2.0 * tt)) * env, a, v)
    drone(T_LAND, T_BEAT); drone(T0['14'], T_SHR[0], 0.025); drone(T_RG[0], T_KL2, 0.03)
    x = T_LAND + 0.4
    while x < T_BEAT - 0.2: thud(x, 50, 0.08, 0.3, buf=MUS); thud(x + 0.25, 70, 0.04, 0.15, buf=MUS); x += 0.5
    x = T0['14']                                                                                     # the rising beat towards KLANG 1
    while x < T_KL1 - 0.05: thud(x, 55, 0.05 + 0.05 * seg01(x, T0['14'], T_KL1), 0.25, buf=MUS); x += 0.5 - 0.25 * seg01(x, T0['14'], T_KL1)
    for j, m in enumerate((45, 44, 43, 38)): tone(T_SHR[0] + 0.32 * j, m, 0.4 if j < 3 else 0.9, 0.045, dec=2.5, harm=(1.0, 0.6, 0.4, 0.2), buf=MUS)   # tuba wah-wah
    for j, m in enumerate((72, 76, 79, 84)): tone(T_QUEST + 0.12 * j, m, 0.35 if j < 3 else 0.8, 0.03, dec=4, harm=(1.0, 0.0, 0.3))
    d_ = T0['22'] + 0.6 - T_RSHR[1]; tt = s.T(d_)                                                     # soft relief pad under the knight's long breath ('Three days... Thanks, kid.')
    put(MUS, (np.sin(2 * np.pi * 130.8 * tt) + 0.6 * np.sin(2 * np.pi * 196 * tt) + 0.35 * np.sin(2 * np.pi * 261.6 * tt)) * np.minimum(1, tt / 0.6) * np.minimum(1, (d_ - tt) / 0.6), T_RSHR[1], 0.016)
    tune(T_QUEST + 1.0, T_KIT, [72, 76, 79, 84, 79, 76], step=0.26, v=0.011)
    tt = s.T(T_INTO - T0['22'] + 0.3); put(MUS, (np.sin(2 * np.pi * 110 * tt) + 0.6 * np.sin(2 * np.pi * 164.8 * tt) + 0.4 * np.sin(2 * np.pi * 220 * tt)) * np.minimum(1, tt / 0.8) * np.minimum(1, (T_INTO - T0['22'] + 0.3 - tt) / 0.6), T0['22'], 0.014)   # warm night pad over the cut to the kitchen
    tt = s.T(DUR - T_INTO); put(MUS, (np.sin(2 * np.pi * 41 * tt) + 0.4 * np.sin(2 * np.pi * 43.5 * tt)) * np.minimum(1, tt / 0.5), T_INTO, 0.05)   # low drone under "I see you"
    # ---- events
    for j in range(3): nb(T_SHOVE[0] + 0.1 * j, 0.15, 200, 1500, 0.04, 1 + j); thud(T_SHOVE[0] + 0.1, 70, 0.06, 0.2)
    for j in range(2): tone(T_SHOVE[0] + 0.15 * j, 96 + 2 * j, 0.12, 0.02, dec=18, glide=0.3)                                   # rat squeaks
    tone(T_SHOVE2[0] + 0.1, 97, 0.14, 0.02, dec=16, glide=0.3); thud(T_SHOVE2[0] + 0.1, 70, 0.06, 0.2)
    tape_sfx(T_FF[0], True); clunk(T_FREEZE); tape_sfx(T_FF[1] - 0.3, False, 0.3); clunk(T_FF[1] - 0.02, 0.05)
    tone(T_BSHR[0], 70, 0.9, 0.03, dec=2, glide=-0.6, harm=(1.0, 0.4))                                                        # dragon shrinks: falling whistle
    tone(T_BONK, 84, 0.12, 0.03, dec=20); nb(T_BONK, 0.08, 1500, 6000, 0.03, 5); nb(T_POOF, 0.4, 300, 3000, 0.05, 6)
    for j in range(6): thud(T_BULLY[0] + 0.25 + 0.27 * j, 90, 0.025, 0.08)
    sl = slime_pose
    x = T0['06'] - 0.2
    while x < T0['06'] + 3.0: tone(x, 60, 0.12, 0.015, dec=14, glide=0.5); x += 0.6                                         # slime boings
    nb(T_FALL[0], T_FALL[1] - T_FALL[0], 80, 1200, 0.07, 30, 0.6); tone(T_FALL[0], 50, T_FALL[1] - T_FALL[0], 0.02, dec=0.5, glide=-0.4)
    thud(T_LAND, 34, 0.38, 1.2); thud(T_LAND + 0.02, 60, 0.2, 0.5); nb(T_LAND, 1.2, 150, 4000, 0.1, 31, 0.5)
    nb(T0['09'] - 0.1, SCR['dur']['09'] + 0.4, 60, 400, 0.04, 32, 1.0)
    for j in range(3): thud(T_STEP[0] + 0.25 * j, 100, 0.04, 0.1)
    tone(T_LOOK1, 88, 0.25, 0.015, dec=6, glide=0.4)                                                                          # look line "zip"
    tone(T_COPY1[0], 76, T_COPY1[1] - T_COPY1[0], 0.02, dec=1, glide=0.8, harm=(1.0, 0.3))
    if True:
        x = T_COPY1[1] + 0.1875
        while x < T_TURN[0]:                                                                                                  # blade-lock clashes
            nb(x, 0.06, 2500, 9000, 0.05, int(x * 31), 0.5); tone(x, 93, 0.3, 0.012, dec=9, harm=(1.0, 0.7, 0.4)); x += 0.75
    for j in range(8): thud(T_RUN[0] + 0.45 + 0.22 * j, 110, 0.03, 0.08)
    # wordless beat: only fire crackle + a heartbeat + TOWN HP warning beeps; the memory gets its tape sounds
    x = T_BEAT + 0.1
    while x < T0['14'] - 0.1: thud(x, 48, 0.14, 0.25); thud(x + 0.22, 44, 0.1, 0.25); x += 0.85
    x = T_BEAT
    while x < T0['14']: tone(x, 86, 0.08, 0.01, dec=14); x += 0.6
    tape_sfx(T_MEM[0], False); tape_sfx(T_MEM[1] - 0.3, True, 0.3); clunk(T_MEM[1] - 0.02, 0.04)
    for tk, v in ((T_KL1, 0.13), (T_KL2, 0.15), (T_KL3, 0.17)): klang(tk, v)
    nb(T_TURN[0], T_TURN[1] - T_TURN[0], 60, 400, 0.04, 40, 1.0)                                                              # slow heavy turn
    tone(T_SHR[0], 79, T_SHR[1] - T_SHR[0], 0.03, dec=0.6, glide=-0.75, harm=(1.0, 0.3))                                       # deflating whistle
    nb(T_SHR[1] - 0.1, 0.3, 500, 4000, 0.04, 41)
    thud(T_SWDROP + 0.4, 200, 0.06, 0.15); nb(T_SWDROP + 0.4, 0.15, 2000, 8000, 0.04, 42, 0.5)                                 # the sword clangs down
    for j in range(5): thud(T_CHARGE[0] + 0.18 * j, 110, 0.04, 0.08)
    tone(T_RG[0] + 0.3, 40, T_RG[1] - T_RG[0] - 0.3, 0.04, dec=0.3, glide=0.9, harm=(1.0, 0.5))                                 # regrow: rising stretch
    tone(T_SNAP[0], 76, T_SNAP[1] - T_SNAP[0], 0.03, dec=1.0, glide=-0.7)
    nb(T_SLAM[0], T_SLAM[1] - T_SLAM[0], 200, 2000, 0.04, 50); thud(T_SLAM[1], 80, 0.2, 0.4); klang(T_SLAM[1], 0.06)
    for j in range(4): nb(T_SLAM[1] + 0.4 + 0.18 * j, 0.06, 1500, 5000, 0.02, 51 + j, 0.5)                                    # muffled rattling inside
    nb(T_RAT[0], 0.4, 400, 3000, 0.03, 60); tone(T_RAT[0] + 0.2, 98, 0.1, 0.02, dec=18, glide=0.3)
    tone(T_RGROW[0], 50, T_RGROW[1] - T_RGROW[0], 0.03, dec=0.5, glide=0.8); tone(T_RSHR[0], 80, 0.4, 0.025, dec=2, glide=-0.7)
    tone(T_TAP, 101, 0.1, 0.02, dec=20); nb(T_TAP + 0.05, 0.35, 300, 3000, 0.04, 61)
    for j in range(5): tone(T_ALL + 0.3 + 0.2 * j, 88 + 2 * j, 0.15, 0.012, dec=8, glide=0.3)                                  # white look lines, one zip each
    nb(T_LID[0], T_LID[1] - T_LID[0], 1500, 6000, 0.02, 70, 1.0); thud(T_LID[0] + 0.1, 220, 0.03, 0.1)
    tone(T_INTO, 47, DUR - T_INTO, 0.035, dec=0.2, glide=0.1, harm=(1.0, 0.5, 0.3))
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # ---- voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'ml', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fx = FX * (0.6 + 0.4 * gd)
    L = bed + fx; R_ = np.roll(bed, 700) + np.roll(fx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.14, length=1.4, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'monsters_level.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'ml')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
