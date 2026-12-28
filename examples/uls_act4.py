"""UNPICKED LOOT STORY - ACT 4: THE RECYCLING TWIST (16:9, ~55.8 s). Sets: scenes/shop_backroom, scenes/sunny_item_shop.
The trapdoor opens under the village item shop: the salesman spray-paints rusty iron neon purple. Gary becomes the VOID-TOUCHED SHADOW BLADE, the rejects go
into barrels, the knight kicks the shop door open and pays 4,000 gold for the dagger he threw in a swamp. PROFIT MARGIN: 9,400%."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uls_common import *
import scenes.shop_backroom as BR, scenes.sunny_item_shop as SS4
from assets.paint_can import spray_can, spray
from assets.shop_barrel import shop_barrel, crate
from assets.shop_counter import TOP_Y
LN = Lines(dict(L25=4.5, L26=7.45, L27=17.3, L28=32.2, L29=40.0, L30=43.9, L31=49.5)); DUR = 55.8; N = int(round(DUR * FPS))
T_SLAP, T_BAR, T_UPS, T_KICK, T_CARD, T_HAND, T_G, T_DN = LN.word('L26', 'slap'), 22.6, 27.4, 28.15, 31.1, 36.0, 39.65, 42.0; CARD = (31.5, 35.75)
SCENE = lambda t: 'up' if T_UPS <= t < T_DN else 'down'
PUR = (178, 62, 255); BH = BR.BH; B = BR.BENCH; GB = V((1.0, BH, 4.72)); MIX_NO = 'NEXT: "LEGENDARY" BOOTS'
# ======================= downstairs =======================
BOSS = Boss([(0.0, (-3.2, 4.2)), (3.5, (-3.2, 4.2)), (4.35, (-2.75, 3.0)), (T_UPS, (-2.75, 3.0)), (T_UPS + 0.01, (1.5, 3.3)), (90, (1.5, 3.3))],
            [(-5.0, dict(BREST, rh=(0.75, 1.3, 0.35), lh=(-0.75, 1.3, 0.35)), 0.1), (4.4, dict(rh=(1.25, 2.25, 0.85), lh=(-0.9, 1.6, 0.6), lean=0.02), 0.3), (LN.end('L25') + 0.2, dict(BREST, rh=(0.8, 1.5, 0.6)), 0.5), (T_UPS + 0.01, dict(rh=(0.8, 1.5, 0.5), lh=(-0.8, 1.5, 0.5), lean=-0.2, head=0.2), 0.01),
             (LN.at['L30'] - 0.1, dict(rh=(0.6, 2.2, 0.95), lh=(-0.6, 2.2, 0.95), lean=-0.06, head=-0.1), 0.4), (LN.word('L30', 'exact') - 0.1, dict(rh=(1.15, 2.35, 0.8), lh=(-1.15, 2.35, 0.8), lean=0.05, head=0.35), 0.4), (LN.end('L30') + 0.25, dict(rh=(0.32, 2.95, 0.66), lh=(-0.9, 1.5, 0.35), lean=0.22, head=0.0), 0.5)],
            faces=[(4.35, 1.1), (T_UPS + 0.01, PI + 0.8)], talk=lambda t: LN.talk('BOSS', t), yaw0=0.9, y=lambda t: -6.0 * (1 - sm(seg01(t, 1.2, 3.5))) if t < 3.5 else 0.0)
_bk = BOSS.state
def _bs(t):
    d = _bk(t)
    if 1.2 < t < 3.5: d['walk'] = t * 5.4; d['walk_w'] = 1.0
    if t >= LN.end('L30'): d['head'] += 0.22 * math.sin((t - LN.end('L30')) * 5) * math.exp(-(t - LN.end('L30')) * 0.5)
    return d
BOSS.state = _bs
MG = A_(0.17, -0.14, 0.34, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.3), fingers='fist')
BOBA = Act(LT.BOB, [(-5.0, B_IDLE), (LN.at['L26'] - 0.1, B_TALK, dict(blend=0.35)), (LN.word('L26', 'we') - 0.05, B_SHRUG, dict(blend=0.3)), (LN.word('L26', 'whatever'), B_POINT, dict(blend=0.3)), (LN.word('L26', 'double') - 0.15, dict(B_TALK, r=A_(0.3, 0.2, 0.3, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='open'), face=('smug', dict(eyesR=0.6, eyesL=0.55))), dict(blend=0.3)), (17.0, B_IDLE),
                    (T_UPS + 0.02, dict(r=MG, l=body.mirror(body.REST), face=('deadpan', dict(eyesR=0.55, eyesL=0.55))), dict(blend=0.02)), (LN.at['L31'] - 0.15, dict(r=MG, l=body.mirror(A_(0.27, -0.1, 0.3, palm=(0, 0.6, 0.8), pole=(1, -0.8, -0.3), fingers='open')), head=(0.0, -0.18, 0.05), face=('smug', dict(eyesR=0.62, eyesL=0.55))), dict(blend=0.35)),
                    (LN.word('L31', 'purple') - 0.1, dict(r=A_(0.2, 0.24, 0.38, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.3), fingers='fist'), l=body.mirror(body.REST), head=(0.0, -0.15, 0.1), face=('smug', dict(eyesR=0.7, eyesL=0.1))), dict(blend=0.35))],
           [(0.0, (-3.0, 3.95)), (1.45, (-3.0, 3.95)), (3.2, (-0.95, 3.35)), (T_UPS, (-0.95, 3.35)), (T_UPS + 0.01, (-1.75, 5.55)), (90, (-1.75, 5.55))], talk=lambda t: LN.talk('BOB', t), faces=[(3.2, PI - 0.15), (T_UPS + 0.01, PI - 0.25)], lift=lambda t: -3.2 * (1 - sm(seg01(t, 0.2, 1.4))) if t < 1.45 else 0.0, yaw0=0.6, seed=4)
def bob_faces(t):
    P = BOBA.P(t)
    if t > T_UPS:
        for a in (42.5, 54.1):
            w = sm(seg01(t, a, a + 0.45)) * (1 - sm(seg01(t, a + 1.0, a + 1.4)))
            if w > 0: ch, RW = chest_frame(LT.BOB, P); set_hand(LT.BOB, P, 'r', ch + RW @ V((0.03, 0.155, 0.215)), w)
        return bob_q(P, clip=False) + smug_mug(P, 'r', t, 1.0), P
    return bob_q(P), P
# the salesman: behind the bench (sprays), then at the barrels
SPR = dict(r=A_(0.12, 0.0, 0.42, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.3), fingers='fist'), l=body.mirror(A_(0.24, -0.2, 0.3, palm=(0, -1, 0), pole=(1, -0.6, -0.4), fingers='relaxed')), head=(0.0, 0.2, 0.0), face=('laughing', dict(eyesR=0.8, eyesL=0.8)))
SELL = dict(r=A_(0.3, 0.38, 0.34, palm=(-1, 0, 0.3), pole=(1, -0.8, -0.2), fingers='fist'), l=body.mirror(A_(0.34, 0.12, 0.3, palm=(0, 0.6, 0.8), pole=(1, -0.8, -0.3), fingers='open')), lean=-0.06, head=(0.0, -0.05, 0.08), face=('laughing', dict(eyesR=0.9, eyesL=0.9)))
SEAL = dict(**body.both(A_(0.2, -0.12, 0.42, palm=(0, -1, 0.1), pole=(1, -0.8, -0.3), fingers='open')), lean=0.3, face=('laughing', dict(eyesR=0.7, eyesL=0.7)))
SMN = Act(UP.SALESMAN, [(-5.0, SPR), (16.35, dict(SPR, l=body.mirror(A_(0.02, 0.24, 0.4, palm=(0, -1, 0), pole=(1, -0.6, -0.2), fingers='claw'))), dict(blend=0.3)), (LN.at['L27'] - 0.12, SELL, dict(blend=0.22)), (T_BAR - 0.02, dict(SELL, lean=0.12, r=body.REST, l=body.mirror(body.REST)), dict(blend=0.02)), (25.75, SEAL, dict(blend=0.25)), (26.5, 'proud', dict(blend=0.3))],
          [(0.0, (0.85, 5.85)), (T_BAR - 0.02, (0.85, 5.85)), (T_BAR - 0.01, (1.75, 2.75)), (90, (1.75, 2.75))], faces=[(0.0, PI), (T_BAR - 0.01, PI / 2 + 0.25)], talk=lambda t: LN.talk('SHOP', t), yaw0=PI, seed=6)
THROW = [('boot', 22.85, 0), ('shield', 23.45, 1), ('boot', 24.05, 0), ('helm', 24.65, 1), ('boot', 25.2, 0)]; BAR = [V((2.85, 0, 2.55)), V((3.75, 0, 2.95))]
def gary_down(t):
    """(c, R, Face, paint)"""
    a = LN.talk('GARY', t); pa = sm(seg01(t, T_SLAP + 0.1, T_SLAP + 1.9)); cough = 1.0 if T_SLAP + 0.1 < t < T_SLAP + 2.4 else 0.0
    f = Face(open=0.75 * abs(math.sin(t * 9)) * cough, lid=0.85 * cough, brow=-0.8 if t < T_SLAP + 2.6 else 0.5, smile=1.0 if t > T_SLAP + 2.6 else -0.6, look=(0.0, 0.4) if t > T_SLAP + 2.6 else (0.4 * math.sin(t), 0.2)); R = hd.Ry(PI + 0.1 * math.sin(t * 2)) @ hd.Rz(0.05 * math.sin(t * 21) * cough + 0.04 * math.sin(t * 2.2))
    return GB + V((0, 0.02 * cough * abs(math.sin(t * 16)), 0)), R, f, pa
def glitter(t, a, b, c, n=26):
    Q = []
    for i in range(n):
        t0 = a + (b - a) * i / n; u = (t - t0) / 0.75
        if 0 <= u < 1: p = V(c) + V((0.16 * (hsh(i, 1) - 0.5) * (1 + u), -0.62 * u * u - 0.05 * u, 0.12 * (hsh(i, 2) - 0.5))); r = 0.012; q = hd.face([p + V((-r, 0, 0)), p + V((0, 1.5 * r, 0)), p + V((r, 0, 0)), p - V((0, 1.5 * r, 0))], LF.GLIT[i % 3], emit=True); q['wind'] = None; q['mat'] = None; Q.append(q)
    return Q
def salesman_faces(t):
    P = SMN.P(t); X = []; L = []
    if t < LN.at['L27'] - 0.1:
        side = sm(seg01(t, T_SLAP - 0.35, T_SLAP + 0.05)); wv = 0.13 * math.sin(t * 6.5); ty = 1.33 + 0.10 * math.sin(t * 4.1); tx = lerp(0.42, 0.52, side); tz = lerp(5.18, 5.0, side); set_hand(UP.SALESMAN, P, 'r', V((tx, ty + 0.05 * wv, tz)), 1.0); Q = UP.salesman(P); g = grip_pt(P, 'r', 0.05, 0.0)
        cq, nz_ = spray_can(g, (0.12, 1.0, 0), PUR, 1.15); tgt = (GB + V((0, 0.42, 0))) if side > 0.5 else V((-0.05 + wv, BH + 0.12, 4.75)); on = 1.0 if t < T_SLAP - 0.4 else (1.0 if T_SLAP + 0.05 < t < T_SLAP + 1.95 else 0.0)
        X += cq + spray(t, nz_, tgt - nz_, PUR, on, n=28, L=float(np.linalg.norm(tgt - nz_)) * 1.05)
    else:
        for kd, t0, i in THROW:
            w = sm(seg01(t, t0 - 0.28, t0 - 0.04)) * (1 - sm(seg01(t, t0 + 0.05, t0 + 0.28)))
            if w > 0: set_hand(UP.SALESMAN, P, 'r', V((2.05, 1.15, 2.6)), w, 'open')
        Q = UP.salesman(P)
    return Q + X, P
def rejects(t):
    """an old iron sword on the bench turns purple stroke by stroke; the wheelbarrow of rejects"""
    k = sm(seg01(t, 0.3, 6.5)); Q = LP.place(LP.item_q('swordR'), hd.Ry(-PI / 2 + 0.12), (0.42, BH + 0.0, 4.72), PUR, k) if t < T_BAR else []; wq, tub = UP.wheelbarrow(V((-0.35, 0, 1.95)), 0.7, t); r = np.random.default_rng(4)
    if t < T_BAR: Q += wq + [f for i, kd in enumerate(('boot', 'shield', 'boot', 'helm', 'boot')) for f in LP.place(LP.item_q(kd), hd.Ry(i * 1.3) @ hd.Rz(0.5 * (i % 3 - 1)) * (0.75 if kd == 'shield' else 0.95), tub + V((0.13 * (i % 2 - 0.5), 0.04 + 0.05 * i, 0.12 * (i % 3 - 1))))]
    return Q
def barrels(t):
    Q = []
    for i, c in enumerate(BAR): u = seg01(t, 25.75 + 0.25 * i, 26.1 + 0.25 * i); Q += shop_barrel(c, 0.3 * i, 1.0, lid=None if t < 25.6 else (1 - u) ** 2)
    for kd, t0, i in THROW:
        u = seg01(t, t0, t0 + 0.5)
        if 0 < u < 1: a = V((2.05, 1.15, 2.65)); b = BAR[i] + V((0, 0.55, 0)); Q += LP.place(LP.item_q(kd), hd.Rx(u * 7) @ hd.Rz(u * 4) * (0.75 if kd == 'shield' else 1.0), a * (1 - u) + b * u + V((0, 3.4 * u * (1 - u), 0)))
    Q += LP.place(LP.item_q('boot'), hd.Ry(1.0), (1.0, 0, 2.3)) + crate(V((3.0, 0, 3.75)), 0.3, 0.85); return Q
# ======================= upstairs =======================
CC = SS4.COUNTER_C; GC = V((0.4, TOP_Y + 0.0, 4.88))
STRIDE = dict(r=A_(0.27, -0.34, 0.12, fingers='fist'), l=body.mirror(A_(0.27, -0.34, 0.12, fingers='fist')), lean=-0.04, face=('proud', dict(eyesR=0.9, eyesL=0.9)))
KICK = dict(r=A_(0.34, -0.1, 0.2, fingers='fist'), l=body.mirror(A_(0.34, -0.1, 0.2, fingers='fist')), lean=-0.22, rf=(0.1, 0.72, 0.74), lf=(-0.1, 0.075, 0.0), face=('determined', dict(open=0.4)))
STAR = dict(**body.both(A_(0.15, 0.02, 0.3, palm=(-0.8, 0.3, -0.4), pole=(1, -0.9, -0.2), fingers='fist')), lean=0.22, head=(0.0, 0.06, 0.0), face=('laughing', dict(eyesR=1.3, eyesL=1.3, browR=0.9, browL=0.9)), osc=[('rhc', 1, 0.03, 4.0), ('lhc', 1, 0.03, 4.0)])
PAY = dict(r=A_(0.2, -0.05, 0.46, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='open'), l=body.mirror(A_(0.2, -0.05, 0.46, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='open')), lean=0.18, face=('laughing', dict(eyesR=1.2, eyesL=1.2)))
HOLD = dict(r=A_(0.3, 0.14, 0.34, palm=(-1, 0, 0.2), pole=(1, -0.9, -0.2), fingers='fist'), l=body.mirror(body.GESTURES['hips']['r']), lean=-0.1, head=(0.35, -0.22, 0.0), face=('proud', dict(eyesR=0.12, eyesL=0.12, smR=0.9, smL=0.9)))
KN = Act(KS, [(-5.0, KICK), (T_KICK + 0.35, STRIDE, dict(blend=0.3)), (30.2, STAR, dict(blend=0.3)), (LN.word('L28', 'take') - 0.1, PAY, dict(blend=0.25)), (T_HAND + 1.3, HOLD, dict(blend=0.4))], [(0.0, (-4.55, 2.7)), (T_KICK + 0.45, (-4.55, 2.7)), (30.1, (0.4, 3.62)), (90, (0.4, 3.62))], faces=[(30.1, 0.0), (T_HAND + 1.35, PI + 0.12)], talk=lambda t: LN.talk('KNIGHT', t), yaw0=PI / 2, stride=0.4, seed=2)
BOW = dict(r=A_(0.34, 0.0, 0.32, palm=(0, 0.7, 0.7), pole=(1, -0.8, -0.3), fingers='open'), l=body.mirror(A_(0.34, 0.0, 0.32, palm=(0, 0.7, 0.7), pole=(1, -0.8, -0.3), fingers='open')), head=(0.0, 0.0, 0.1), face=('laughing', dict(eyesR=0.85, eyesL=0.85)))
RUBH = dict(**body.both(A_(0.06, -0.12, 0.34, palm=(-1, 0, 0), pole=(1, -1, -0.3), fingers='open')), lean=0.12, face=('smug', dict(eyesR=0.7, eyesL=0.7)), osc=[('rhc', 2, 0.03, 2.4), ('lhc', 2, -0.03, 2.4)])
SMU = Act(UP.SALESMAN, [(-5.0, BOW), (31.0, RUBH, dict(blend=0.4)), (T_HAND - 0.3, BOW, dict(blend=0.3)), (T_HAND + 1.2, RUBH, dict(blend=0.4))], [(0.0, (0.42, 5.92)), (90, (0.42, 5.92))], yaw0=PI, seed=8, faces=[(0.0, PI)])
def upstairs(t):
    P = KN.P(t); PS = SMU.P(t); a = LN.talk('GARY', t); Q = []; h = sm(seg01(t, T_HAND, T_HAND + 0.75)); G = GC + V((0, 0.012 * abs(math.sin(t * 3)), 0)); R = hd.Ry(PI + 1.1 + 0.3 * math.sin(t * 1.4) * (t < T_HAND)); fl = seg01(t, T_HAND + 1.0, T_HAND + 1.2)
    f = Face(open=a, smile=1.0, brow=0.3, lid=0.35 if t < T_HAND else 0.0, look=(0.0, 0.1), wide=1.1)
    if T_HAND - 0.35 < t < T_HAND + 1.3:                                              # over the counter: the salesman lifts him, the knight takes him
        q = V((0.40, TOP_Y + 0.28, 4.45)); G = lerp3(tuple(GC), tuple(q), h); w = sm(seg01(t, T_HAND - 0.35, T_HAND)) * (1 - sm(seg01(t, T_HAND + 0.8, T_HAND + 1.2))); set_hand(UP.SALESMAN, PS, 'r', V(G) + V((-0.02, 0.10, 0.06)), w, 'fist'); set_hand(KS, P, 'r', V(G) + V((0.02, 0.09, -0.08)), sm(seg01(t, T_HAND + 0.3, T_HAND + 0.8)) * (1 - sm(seg01(t, T_HAND + 1.0, T_HAND + 1.3))), 'fist')
    kq = knight_q(P); sq = UP.salesman(PS)
    if t >= T_HAND + 1.0:
        g = grip_pt(P, 'r', 0.055, 0.0); u = sm(seg01(t, T_HAND + 1.0, T_HAND + 1.3)); up = V((0.0, 1.0, 0.0)); G = V(G) * (1 - u) + (g - up * 0.12) * u; R = hd.Ry(PI + 0.1 * math.sin(t * 2.2)) @ hd.Rz(0.05 * math.sin(t * 3) + 0.07 * a * math.sin(t * 13)); f.look = (0.0, 0.0) if t > T_G else (0.3, 0.3); f.wide = 1.25
    gq = LF.gary(G, R, 1.0, f, paint=1.0, flake=fl, t=t); X = []
    if T_HAND + 1.0 < t < T_HAND + 3.2 or t > T_G + 0.1:                                 # flakes of purple paint drift down
        for i in range(5):
            t0 = (T_HAND + 1.0 if t < T_G else T_G + 0.1) + 0.32 * i; u = (t - t0) / 1.3
            if 0 <= u < 1: p = V(G) + R @ V((0.045, 0.5, 0.03)) + V((0.07 * math.sin(u * 9 + i), -0.75 * u, -0.04)); r = 0.017; q = hd.face([p + V((-r, 0, 0)), p + V((0, r, 0.01)), p + V((r, 0.004, 0)), p - V((0, r, 0))], PUR); q['wind'] = None; q['mat'] = None; X.append(q)
    if LN.word('L28', 'take') < t < LN.word('L28', 'take') + 2.4: X += fx.coins(t, LN.word('L28', 'take'), (0.4, 1.45, 4.25), n=22, life=2.4, up=2.2, spread=0.55, ground=TOP_Y + 0.02, size=0.04, seed=5)
    if t >= T_HAND: X += [f_ for i in range(16) for f_ in LP.coin_q((0.95 + 0.055 * (i % 4) + 0.02 * hsh(i), TOP_Y + 0.012 + 0.022 * (i // 4), 4.82 + 0.05 * hsh(i, 2)), None, 0.045)]
    return kq, sq, gq, X, P, PS, V(G), R
# ======================= camera =======================
S1 = shot((-0.35, 1.95, 0.35), (-0.55, 1.35, 5.6), 82, rate=0.018, drift=0.06); S2 = shot((2.6, 1.5, 0.5), (-2.35, 1.98, 3.1), 70, rate=0.014, drift=0.04); S3 = shot((-0.2, 1.12, 1.2), (-0.98, 0.98, 3.5), 54, rate=0.012, drift=0.03); S4 = shot((0.55, 1.6, 3.0), (0.78, 1.42, 5.3), 58, rate=0.018, drift=0.04); S5 = shot((0.85, 1.55, 2.95), (0.9, 1.74, 5.6), 58, rate=0.02, drift=0.03)
S6 = shot((2.3, 1.75, 0.25), (2.75, 0.95, 2.9), 72, rate=0.012, drift=0.04); U1 = shot((2.5, 1.7, 1.0), (-1.6, 1.3, 3.75), 80, rate=0.02, drift=0.05); U2 = shot((-2.75, 1.72, 4.25), (0.5, 1.78, 4.72), 64, rate=0.012, drift=0.04); U3 = shot((-1.55, 1.6, 2.6), (0.4, 1.35, 4.5), 62, rate=0.012, drift=0.04); U4 = shot((0.2, 1.62, 1.45), (0.2, 1.55, 3.6), 52, rate=0.02, drift=0.03); U5 = shot((0.0, 1.7, 1.75), (0.02, 1.84, 3.4), 54, rate=0.012, drift=0.02)
D1 = shot((-2.6, 1.35, 0.35), (-0.1, 1.95, 4.6), 82, rate=0.014, drift=0.05); D2 = shot((-1.0, 1.15, 2.6), (-1.75, 1.42, 5.7), 56, rate=0.016, drift=0.03)
CAM = CamPath([(0, 0, S1), (LN.at['L25'] - 0.2, LN.at['L25'] - 0.2, S2), (LN.at['L26'] - 0.12, LN.at['L26'] - 0.12, S3), (T_SLAP - 0.3, T_SLAP - 0.3, S4), (LN.word('L26', 'double') + 0.0, LN.word('L26', 'double') + 0.0, S3), (LN.end('L26') - 0.05, LN.end('L26') - 0.05, S5), (T_BAR, T_BAR, S6), (T_UPS, T_UPS, U1), (T_CARD, T_CARD, U2), (T_HAND - 0.15, T_HAND - 0.15, U3), (T_HAND + 1.45, T_HAND + 1.45, U4), (T_G, T_G, U5), (T_DN, T_DN, D1), (LN.at['L31'] - 0.25, LN.at['L31'] - 0.25, D2), (LN.end('L31') + 0.25, LN.end('L31') + 0.25, D1)])
# ======================= render =======================
RND = Renderer(W, H, fog=BR.FOG); RND2 = Renderer(W, H, fog=SS4.FOG); ST_D = BR.static(); ST_U = SS4.static()
hatch = lambda t: sm(seg01(t, 0.15, 0.75)) * (1 - sm(seg01(t, 4.6, 5.3))); door = lambda t: back(seg01(t, T_KICK, T_KICK + 0.22), 1.2) if t >= T_KICK else 0.0
def render3d(t):
    sh = CAM(t); cl = lambda c, k: ((sh['cam'][0], sh['cam'][1] + 0.8, sh['cam'][2] + 0.2), c, k)
    if SCENE(t) == 'up':
        kq, sq, gq, X, P, PS, G, R = upstairs(t); L = SS4.lights(t, door(t)) + [cl((255, 244, 226), 0.7), ((G[0], G[1] + 0.5, G[2] - 0.5), (200, 90, 255), 1.3)]
        layers = [ST_U, SS4.dynamic(t, door(t)), kq if t >= T_KICK + 0.04 else [], sq, gq, X]
        if t < T_HAND: layers.append(LP.beam_q(GC + V((0, 0.0, 0.0)), PUR, 0.55, t, 2.2)[:0])
        if t < T_KICK + 0.9: layers.append(fx.dust(t, T_KICK + 0.03, (-3.9, 0.1, 2.7), life=0.9, n=26, r1=1.3, size=0.05, col0=(170, 140, 100), col1=(200, 176, 136)))
        fr = Frame3D(RND2, sh, layers, L, fog=SS4.FOG_RANGE, ambient=SS4.AMBIENT); fr.H = [('knight', np.asarray(P['_head'], float), 0.17), ('salesman', np.asarray(PS['_head'], float), 0.16), ('gary',) + LF.head('gary', G, R)]; fr.near = [('knight', kq), ('gary', gq)]; fr.D = SS4.DECALS; return fr
    bq, bd = BOSS.faces(t); oq, BP = bob_faces(t); L = BR.lights(t, hatch(t)) + [cl((255, 236, 222), 0.35)]; layers = [ST_D, BR.dynamic(t, hatch(t), shade_x=0.4 if t > T_DN else None), bq, oq]; H_ = [('boss', bd['headc'], 0.5), ('bob', np.asarray(BP['_head'], float), 0.17)]
    if t < T_UPS:
        sq, SP = salesman_faces(t); layers += [sq, rejects(t)]; H_.append(('salesman', np.asarray(SP['_head'], float), 0.16)); c, R, f, pa = gary_down(t)
        if t >= LN.at['L27'] - 0.1: u = sm(seg01(t, LN.at['L27'] - 0.1, LN.at['L27'] + 0.15)); g = grip_pt(SP, 'r', 0.055, 0.0); c = c * (1 - u) + (g - V((0, 0.12, 0))) * u; R = hd.Ry(PI) @ hd.Rz(0.12 * math.sin(t * 5)); f = Face(smile=1, wide=1.25, brow=0.2, look=(0, 0.1), open=0.5 if t < LN.at['L27'] + 0.8 else 0.0)
        if t < T_BAR: layers += [LF.gary(c, R, 1.0, f, paint=pa, t=t), glitter(t, 16.35, 17.15, c + V((-0.02, 1.0, 0)))]; H_.append(('gary',) + LF.head('gary', c, R)); L.append(((c[0], c[1] + 0.5, c[2] - 0.5), (200, 90, 255), 1.0 * pa))
        else: layers.append(barrels(t))
    elif t < T_DN + 3: layers.append(fx.dust(t, T_DN + 0.4, (0.4, 4.5, 3.6), life=1.6, n=16, r1=0.6, size=0.05, col0=(200, 160, 110), col1=(230, 200, 150)))
    fr = Frame3D(RND, sh, layers, L, fog=BR.FOG_RANGE, ambient=BR.AMBIENT); fr.H = H_; fr.near = [('boss', bq), ('bob', oq)]; fr.D = BR.DECALS; return fr
def ui(t, fr):
    cv = Canvas(); a, b = CARD
    if a <= t < b: panel(cv, 20, 14, [('VOID-TOUCHED SHADOW BLADE', (226, 150, 255), 2), ('ATK: +3 (SAME STATS)', WHT, 2), ('GLITTER: +100%', (150, 250, 255), 2), ('PRICE: 4,000 GOLD', YEL, 2)], border=(214, 120, 255), bg=((58, 22, 96), (20, 8, 44)))
    return cv
def frame_final(t):
    fr = render3d(t); arr = draw_decals(final_rgb(fr.img), fr, fr.D); arr = ui(t, fr).apply(arr)
    if t < 0.3: arr = fade(arr, 1 - seg01(t, 0, 0.3))
    if t > DUR - 0.75: arr = fade(arr, sm(seg01(t, DUR - 0.75, DUR)), (8, 10, 40))
    return arr
def qa_frame(t): fr = render3d(t); return fr, dict(heads=fr.H, boxes=ui(t, fr).boxes, near=fr.near, near_min=0.4)
# ======================= audio =======================
def build_audio(path):
    m = Aud(DUR, 11); m.room(0.008, seed=15); m.creak(0.12, 0.6, 0.08, 230, 3); m.thud(0.75, 70, 0.2, 0.4); m.thud(5.25, 70, 0.22, 0.4)
    for i in range(6): m.thud(1.1 + i * 0.4, 64, 0.16, 0.3, i)
    m.steps(BOBA, 1.4, 3.2, 0.05, 5); m.steps(BOSS, 3.4, 4.5, 0.14, 6, heavy=True)
    def spr(a, b, v=0.024): d = b - a; tt = m.T(d); m.put('fx', m.bp(m.noise(d, int(a * 10)), 900, 3200) * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.08) * (0.75 + 0.25 * np.sin(2 * np.pi * 1.05 * tt)), a, v)
    for a, b in ((0.2, 1.3), (1.7, 3.0), (3.4, 4.3), (6.2, 7.2), (T_SLAP + 0.05, T_SLAP + 1.0), (T_SLAP + 1.15, T_SLAP + 1.95)): spr(a, b)
    for i in range(5): m.clink(3.1 + 0.07 * i, 0.03, i, 1100)
    m.sparkle(16.35, 20, 1.0, 0.045, 5, 90); m.sparkle(LN.at['L27'], 24, 1.0, 0.06, 6, 86); [m.note(LN.at['L27'] + 0.02, n_, 0.9, 0.05, 'horn') for n_ in (60, 64, 67, 72)]
    for kd, t0, i in THROW: m.whoosh(t0, 0.35, 0.04, int(t0 * 3), 250, 1800); m.thud(t0 + 0.5, 130, 0.22, 0.25, i); m.clink(t0 + 0.52, 0.02, int(t0), 1200)
    for i in (0, 1): m.thud(26.1 + 0.25 * i, 85, 0.45, 0.35, i); m.clank(26.1 + 0.25 * i, 0.05, i, 0.8)
    down = [[50, 62, 65, 69], [43, 58, 62, 67], [48, 60, 64, 67], [45, 57, 61, 64]]; m.song(0.5, T_UPS - 0.1, 116, down, [62, None, 65, 69, None, 68, 69, None, 74, None, 70, None, 67, None, 62, None, 64, None, 67, 72, None, 71, 72, None, 73, None, 69, None, 64, None, 61, None], 0.026, 'pluck', swing=0.16)
    m.slam(T_KICK, 0.6); m.sparkle(T_KICK + 0.15, 6, 0.35, 0.05, 2, 88); m.steps(KN, T_KICK + 0.4, 30.3, 0.09, 3, 160, 1900); m.sparkle(30.25, 18, 1.0, 0.05, 7, 88)
    up = [[48, 60, 64, 67], [53, 60, 65, 69], [50, 60, 65, 69], [43, 59, 62, 67]]; m.song(T_UPS + 0.05, T_DN - 0.1, 132, up, [72, None, 76, 79, None, 76, 72, None, 77, None, 81, 84, None, 81, 77, None, 74, None, 77, 81, None, 77, 74, None, 79, None, 83, None, 86, 83, 79, None], 0.030, 'bell')
    for i in range(26): m.coin(LN.word('L28', 'take') + 0.25 + 0.075 * i, 0.022) if i % 2 == 0 else m.clink(LN.word('L28', 'take') + 0.25 + 0.075 * i, 0.03, i, 2300 + 500 * hsh(i))
    m.sparkle(T_HAND + 0.8, 14, 0.7, 0.05, 9, 84); m.clink(T_HAND + 1.05, 0.03, 9, 1500)
    m.thud(T_DN + 0.35, 75, 0.25, 0.3, 2); m.thud(T_DN + 0.8, 75, 0.2, 0.3, 3); m.nb(43.0, 0.35, 250, 900, 0.03, 71, shape=1); m.nb(54.6, 0.35, 250, 900, 0.03, 72, shape=1)
    m.song(T_DN + 0.1, DUR + 0.1, 84, [[53, 60, 65, 69], [50, 60, 65, 69], [46, 58, 62, 65], [48, 58, 64, 67]], [None, None, 69, None, 72, None, 74, None, None, None, 72, None, 69, None, 65, None, None, None, 67, None, 70, None, 69, 67, None, None, 64, None, 60, None, None, None], 0.026, 'reed')
    return m.save_raw(path)
if __name__ == '__main__': run(sys.modules[__name__], 'uls4')
