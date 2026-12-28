"""UNPICKED LOOT STORY - ACT 1: THE LOOT SNOB (16:9, ~39 s). Set: scenes/boss_loot_hall.
Frame 0: the final boss is already falling and bursts into loot next to the knight. LOOT FILTER visor on -> 23 of 25 items turn grey [TRASH]. He runs over
Gary (rusty dagger), steps on a gleaming blue sword, takes three coins and is gone; the door slams. Silence. The boss sits up, hurt; Gary stands up;
the STAFF ONLY wall opens and Goblin Bob arrives with the wheelbarrow crew.
Run (repo root): TEST=0,3,6 python examples/uls_act1.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uls_common import *
import scenes.boss_loot_hall as BL

LN = Lines(dict(L01=0.08, L02=13.5, L03=20.6, L04=27.6, L05=33.1, L06=35.75)); DUR = 38.6; N = int(round(DUR * FPS))
T_F = LN.word('L01', 'see') + 0.08                       # the LOOT FILTER clicks on
T_G1, T_G2 = LN.word('L01', 'garbage', 0), LN.word('L01', 'garbage', 1); T_EW = LN.word('L01', 'ew'); T_RUN = T_EW + 0.35; T_GRAB = LN.word('L01', '12') + 0.05; T_BYE = LN.word('L01', 'bye')
T_OPEN, T_SLAM = 9.0, 11.5; T_UP = 12.35; T_PAN = 24.6
KN0 = (-0.6, 5.0); GARY = V((0.35, 0.0, 4.86)); BSW = V((1.05, 0.0, 4.62)); COINS = V((1.95, 0.0, 4.45)); B0 = (1.0, 6.6)
# ======================= loot =======================
SPOTS = [('swordB', (0.72, 4.52), 1.75, 'blue'), ('sword', (-2.0, 5.3), 0.6, 'white'), ('boot', (-1.35, 6.0), 2.2, 'white'), ('shield', (-2.75, 6.6), 0.4, 'blue'), ('helm', (2.9, 5.1), 3.6, 'white'),
         ('potion', (-0.2, 5.95), 0.0, 'white'), ('sword', (3.1, 6.1), 2.4, 'white'), ('boot', (2.5, 5.9), 5.0, 'white'), ('swordR', (-3.4, 7.9), 1.1, 'white'), ('shield', (0.2, 8.6), 2.0, 'white'),
         ('potionB', (-1.4, 8.0), 0.0, 'blue'), ('boot', (-2.1, 8.9), 1.0, 'white'), ('helm', (-0.6, 9.6), 2.8, 'blue'), ('sword', (3.7, 7.2), 0.2, 'blue'), ('potionG', (2.75, 7.0), 0.0, 'white'),
         ('boot', (3.7, 4.2), 0.6, 'white'), ('swordR', (-3.9, 5.5), 2.6, 'white'), ('shield', (4.6, 5.5), 1.0, 'white'), ('helm', (-3.3, 9.7), 0.5, 'white'), ('boot', (-1.0, 7.3), 4.0, 'white'),
         ('sword', (1.0, 10.3), 1.4, 'white'), ('shield', (-4.6, 7.0), 0.2, 'white'), ('swordR', (2.2, 10.9), 0.4, 'white')]
LOOT = LP.Loot((1.1, 2.2, 6.7), SPOTS, -0.62, seed=11)
def grey(t): return sm(seg01(t, T_F, T_F + 0.18)) * (1 - sm(seg01(t, T_SLAM + 0.3, T_SLAM + 0.7)))
AUR_C = V((-2.15, 0.12, 6.95)); AUR_R = hd.Ry(-PI / 2 + 0.12) @ hd.Rx(-PI / 2)
def loot_faces(t):
    Q = LOOT.faces(t, grey(t), near=np.asarray(CAM(t)['cam']))
    if t > 0.45:
        au = LF.aurelius(AUR_C, AUR_R, 1.0, Face(lid=1.0, smile=-0.6), t, spark=1 - grey(t)); g = grey(t)
        if g > 0: au = LP.place(au, np.eye(3), (0, 0, 0), LP.GREY, 0.92 * g, noemit=g > 0.5)
        Q += au + LP.beam_q(AUR_C + V((1.4, -0.1, 0.0)), LP.RAR['gold'], (1 - g) * sm(seg01(t, 0.5, 0.8)), t, 3.4)
    if t < T_GRAB + 0.1:                                                              # the only thing he wants: three small coins
        for i, (x, z) in enumerate(((0.0, 0.0), (0.17, 0.08), (-0.1, 0.16))):
            u = seg01(t, -0.2, 0.75 + 0.1 * i); p = V((1.1, 2.0, 6.7)) * (1 - u) + (COINS + V((x, 0.06, z))) * u + V((0, 5.0 * u * (1 - u), 0)); Q += LP.coin_q(p, hd.Rx((1 - u) * 14 + (-0.75 if u >= 1 else 0)), 0.085)
    return Q
def gary_state(t):
    """(point, R, Face): flat on the floor, squashed twice, then he wobbles upright and talks to the camera"""
    a = LN.talk('GARY', t); u = sm(seg01(t, 19.0, 19.75)); wob = 0.5 * math.exp(-max(0, t - 19.6) * 2.6) * math.sin((t - 19.6) * 13) if t > 19.6 else 0.0; k = 1 - back(u, 1.2) if u < 1 else 0.0
    yaw = lerp(1.1, PI + 0.12, u); R = hd.Ry(yaw) @ hd.Rz(wob * 0.5 + 0.05 * math.sin(t * 4.3) * u) @ hd.Rx(-PI / 2 * k); c = GARY + V((0, 0.055 * k + hop(t, a, 0.04) + 0.12 * math.sin(PI * u), 0))
    f = Face(open=a, brow=-0.9 if t > 19 else -0.4, lid=0.0 if t > 19 else 0.35, look=(0.35 * math.sin(t * 1.4), 0.2), smile=-1, tear=min(1.0, max(0.0, (t - 21.2) * 0.7)) % 1.01); return c, R, f
def gary_faces(t):
    if t < 0.35: u = t / 0.35; return LF.gary(V((1.1, 2.0, 6.7)) * (1 - u) + GARY * u + V((0, 2.0 * u * (1 - u), 0)), hd.Rx(9 * u), 1.0, Face())
    Q = LF.gary(*gary_state(t)[:2], 1.0, gary_state(t)[2]); g = grey(t); return LP.place(Q, np.eye(3), (0, 0, 0), LP.GREY, 0.9 * g) if g > 0 else Q
# ======================= the knight =======================
WOW = dict(**body.both(A_(0.3, 0.1, 0.3, palm=(0, 0.3, 1), pole=(1, -0.8, -0.3), fingers='spread')), lean=-0.08, head=(0.0, -0.1, 0.0), face=('laughing', dict(eyesR=0.95, eyesL=0.95)), osc=[('rhc', 1, 0.05, 3.4), ('lhc', 1, -0.05, 3.4)])
PUTON = dict(r=A_(0.09, 0.2, 0.2, palm=(-1, 0, 0.1), pole=(1, -0.6, 0), fingers='relaxed'), l=body.mirror(body.REST), head=(0.0, 0.06, 0.0), face=('determined', dict(eyesR=0.9, eyesL=0.9)))
SCAN_L = dict(r=A_(0.12, 0.05, 0.42, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=body.mirror(body.REST), twist=0.3, head=(0.3, 0.25, 0.0), face=('smug', dict(eyesR=0.8, eyesL=0.8)))
SCAN_R = dict(r=A_(0.34, 0.02, 0.36, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=body.mirror(body.REST), twist=-0.3, head=(-0.35, 0.25, 0.0), face=('smug', dict(eyesR=0.8, eyesL=0.8)))
EW = dict(**body.both(A_(0.28, 0.12, 0.24, palm=(0, 0, 1), pole=(1, -1, -0.2), fingers='spread')), lean=-0.16, head=(0.0, 0.1, 0.2), face=('deadpan', dict(eyesR=0.6, eyesL=0.6, smR=-0.7, smL=-0.7, open=0.3)))
RUN = dict(r=A_(0.24, -0.2, 0.26, fingers='fist'), l=body.mirror(A_(0.24, -0.2, 0.26, fingers='fist')), lean=0.26, face=('laughing', dict(eyesR=1.0, eyesL=1.0)))
GRAB = dict(r=A_(0.16, -0.5, 0.42, palm=(0, -1, 0.2), fingers='claw'), l=body.mirror(A_(0.3, -0.2, -0.1, fingers='open')), lean=0.8, crouch=0.36, head=(0.0, -0.1, 0.0), face=('laughing', dict(eyesR=1.0, eyesL=1.0)))
KPATH = [(0.0, KN0), (T_RUN, KN0), (T_RUN + 0.75, (1.62, 4.56)), (T_BYE - 0.15, (1.62, 4.56)), (T_BYE + 0.35, (0.7, 3.95)), (T_BYE + 0.36, (0.7, 3.95)), (10.35, (-8.3, 5.0)), (20.0, (-8.3, 5.0))]
def klift(t):
    x = KN.walk.state(t)[0][0]; return max(0.09 * math.exp(-((x - 0.42) / 0.3) ** 2), 0.075 * math.exp(-((x - 1.15) / 0.34) ** 2)) if T_RUN < t < T_BYE else 0.0
KN = Act(KS, [(-5.0, WOW), (T_F - 0.42, PUTON, dict(blend=0.22)), (T_G1 - 0.05, SCAN_L, dict(blend=0.18)), (T_G2 - 0.02, SCAN_R, dict(blend=0.2)), (T_EW - 0.12, EW, dict(blend=0.2)), (T_RUN, RUN, dict(blend=0.18)), (T_GRAB - 0.28, GRAB, dict(blend=0.2)),
              (T_BYE - 0.3, RUN, dict(blend=0.25))], KPATH, talk=lambda t: LN.talk('KNIGHT', t), lift=klift, faces=[(0.0, 1.95), (T_RUN + 0.75, 1.5)], yaw0=1.95, stride=0.42, seed=2)
def knight_faces(t):
    if t > 10.4: return [], None
    P = KN.P(t); Q = knight_q(P)
    if t > T_F - 0.4: Q += UP.visor(P, on=1.0 if t >= T_F else 0.25, up=0.12 * (1 - sm(seg01(t, T_F - 0.38, T_F - 0.04))))
    if T_GRAB < t:
        for i in range(3): Q += LP.coin_q(grip_pt(P, 'r', 0.07 + 0.02 * i, 0.03), P['_RW'] @ hd.Rx(0.5 * i), 0.05)
    return Q, P
# ======================= the boss =======================
BYAW = ang_to((B0[0], 0, B0[1]), (KN0[0], 0, KN0[1])); RUB = dict(rh=(0.62, 1.75, -0.6), lh=(-0.7, 1.1, 0.9))
BOSS = Boss([(0.0, B0), (90.0, B0)], [(-5.0, dict(rh=(1.35, 3.2, 0.3), lh=(-1.35, 3.1, 0.5), lean=-0.1, fall=1.0), 0.1), (T_UP, dict(fall=0.55, sit=0.75, rh=(1.2, 1.4, -0.5), lh=(-1.2, 1.4, -0.3), lean=0.3), 0.55),
             (T_UP + 0.5, dict(fall=0.0, sit=1.2, lean=0.16, **RUB), 0.6), (LN.word('L02', 'hover') - 0.2, dict(rh=(1.25, 1.75, 1.3), lh=(-0.75, 1.5, 0.95), lean=0.2, head=0.35), 0.4), (LN.word('L02', 'farmed') - 0.1, dict(rh=(0.7, 2.1, 0.95), lh=(-0.7, 2.1, 0.95), lean=0.1, head=0.0), 0.35),
             (LN.end('L02') + 0.2, dict(rh=(0.8, 1.5, 0.9), lh=(-0.8, 1.5, 0.9), lean=0.3, head=0.2), 0.6), (23.6, dict(BREST, **{'rh': (0.98, 1.5, 0.3)}), 0.9), (LN.at['L05'] - 0.1, dict(rh=(0.95, 2.1, 0.95), lh=(-0.95, 1.5, 0.35), lean=0.12), 0.35), (LN.end('L05') + 0.15, dict(BREST), 0.5)],
            faces=[(23.9, 0.62)], talk=lambda t: LN.talk('BOSS', t), yaw0=BYAW)
def _fall(t):
    if t >= T_UP: return None
    u = seg01(t, -0.55, 0.62); return min(1.0, u ** 1.7) if u < 1 else 1.0 - 0.05 * abs(math.sin((t - 0.62) * 9)) * math.exp(-(t - 0.62) * 5)
_bk = BOSS.state
def _bstate(t):
    d = _bk(t); f = _fall(t)
    if f is not None: d['fall'] = f; d['eyes'] = 0.9 if t < 0.5 else 0.2; d['rh'] = tuple(lerp3(d['rh'], (1.45, 2.5, 0.1), sm(seg01(t, 0.2, 0.7)))); d['lh'] = tuple(lerp3(d['lh'], (-1.45, 2.4, 0.1), sm(seg01(t, 0.2, 0.7))))
    return d
BOSS.state = _bstate
# ======================= the clean-up crew =======================
DOORW = (BL.PANEL_X, 14.3)
BOBA = Act(LT.BOB, [(-5.0, B_IDLE), (27.3, B_SIGH, dict(blend=0.3)), (LN.word('L04', 'everybody'), B_TALK, dict(blend=0.3)), (LN.word('L04', 'player'), B_POINT, dict(blend=0.25)), (LN.word('L04', '5') - 0.1, B_READ, dict(blend=0.3)), (LN.end('L04') + 0.1, B_IDLE, dict(blend=0.3)),
                    (LN.at['L05'] + 0.6, B_UP, dict(blend=0.35)), (LN.word('L06', 'follow') - 0.1, dict(B_POINT, r=A_(0.34, 0.2, -0.1, palm=(0, 0, -1), pole=(1, -0.8, -0.2), fingers='point')), dict(blend=0.3))],
           [(0.0, DOORW), (25.6, DOORW), (27.35, (2.95, 10.0)), (37.4, (2.95, 10.0)), (38.7, (3.5, 12.4))], talk=lambda t: LN.talk('BOB', t), faces=[(27.35, PI + 0.25), (LN.at['L05'] - 0.05, ang_to((2.95, 0, 10.0), (B0[0], 0, B0[1])))], yaw0=PI, seed=4)
PUSH = dict(r=A_(0.2, -0.36, 0.3, palm=(-1, 0, 0), pole=(1, -0.5, -0.8), fingers='fist'), l=body.mirror(A_(0.2, -0.36, 0.3, palm=(-1, 0, 0), pole=(1, -0.5, -0.8), fingers='fist')), lean=0.2, face=('determined', dict(press=0.8)))
G1A = Act(LT.G1, [(-5.0, PUSH)], [(0.0, (DOORW[0] + 0.3, 15.3)), (26.3, (DOORW[0] + 0.3, 15.3)), (28.6, (4.35, 9.9)), (60, (4.35, 9.9))], faces=[(28.6, PI + 0.1)], yaw0=PI, seed=7, stride=0.2)
def crew(t):
    P = BOBA.P(t); Q = bob_q(P); P1 = G1A.P(t); c = V(P1['base']) + hd.Ry(P1['yaw']) @ V((0, 0, 1.02)); d = G1A.walk.state(t); wq, tub = UP.wheelbarrow(c, P1['yaw'], t, roll=(d[2] or 0) * 0.9)
    for k, g in zip('rl', UP.GRIPS(c, P1['yaw'])[::1]): set_hand(LT.G1, P1, k, g, 1.0)
    return Q, P, goblin_q(LT.G1, P1, hat=LT.HAT_W) + wq, P1
# ======================= camera =======================
SH1 = shot((-0.75, 1.42, 1.95), (0.42, 1.32, 5.6), 62, rate=0.02, drift=0.05); SH2 = shot((3.7, 0.95, 2.3), (1.0, 0.72, 4.75), 60, rate=0.02, drift=0.04); SH3 = shot((1.6, 1.75, 1.7), (-5.2, 1.35, 5.0), 66, rate=0.015, drift=0.05)
SH4 = shot((-2.2, 1.7, 2.2), (1.3, 0.9, 8.0), 68, rate=0.016, drift=0.05); SH5 = shot((-1.45, 1.55, 3.1), (0.75, 1.5, 6.6), 56, rate=0.016, drift=0.04); SH6 = shot((0.1, 0.36, 3.55), (0.36, 0.42, 4.9), 50, rate=0.03, drift=0.02)
SH7 = shot((2.95, 1.9, 5.0), (3.75, 2.9, 13.0), 70, rate=0.02, drift=0.04); SH8 = shot((2.35, 0.95, 7.7), (3.4, 0.85, 10.0), 58, rate=0.012, drift=0.03); SH9 = shot((3.75, 1.12, 12.3), (1.25, 1.95, 6.8), 60, rate=0.012, drift=0.04); SH10 = shot((1.9, 1.05, 8.0), (3.0, 0.82, 10.1), 52, rate=0.012, drift=0.03)
CAM = CamPath([(0, 0, SH1), (T_RUN - 0.02, T_RUN - 0.02, SH2), (T_BYE + 0.1, T_BYE + 0.1, SH3), (T_SLAM + 0.45, T_SLAM + 0.45, SH4), (LN.at['L02'] - 0.3, LN.at['L02'] - 0.3, SH5), (18.8, 18.8, SH6), (23.75, 23.75, SH7), (27.45, 27.45, SH8), (LN.at['L05'] - 0.12, LN.at['L05'] - 0.12, SH9), (LN.at['L06'] - 0.08, LN.at['L06'] - 0.08, SH10)])
def shake(t):
    a = 3.0 * math.exp(-max(0, t - 0.62) * 7) * (t >= 0.6) + 2.4 * math.exp(-max(0, t - T_SLAM) * 9) * (t >= T_SLAM); return (a * math.sin(t * 71), a * math.cos(t * 83))
# ======================= render =======================
RND = Renderer(W, H, fog=BL.FOG); STATIC = BL.static()
def pan_u(t): return sm(seg01(t, 24.75, 26.0))
def alarm(t): return 1.0 if 23.9 < t < 27.4 else 0.0
def door_u(t): return sm(seg01(t, T_OPEN, T_OPEN + 0.45)) * (1 - seg01(t, T_SLAM - 0.32, T_SLAM) ** 2)
def burst(t):
    Q = fx.shock_ring(t, 0.0, (1.1, 0, 6.7), life=0.5, r1=4.0, col=(255, 236, 170)); c = (1.1, 1.8, 6.7)
    for k, tb in enumerate((-0.05, 0.12, 0.32)): Q += fx.sparks(t, tb, c, life=0.75, n=34, r=3.2, seed=k * 9, hot=(255, 250, 210), cool=((255, 206, 90), (130, 210, 255), (255, 160, 220))[k], gravity=1.2)
    Q += fx.coins(t, -0.1, c, n=12, life=2.2, up=6.0, spread=2.4, size=0.09, seed=3) + fx.dust(t, 0.6, (2.6, 0, 8.0), life=1.0, n=30, r1=2.6, size=0.07, col0=(110, 112, 124), col1=(150, 152, 164))
    return Q
def render3d(t):
    sh = CAM(t); kq, KP = knight_faces(t); bq, bd = BOSS.faces(t); layers = [STATIC, BL.dynamic(t, door_u(t), pan_u(t), alarm(t)), loot_faces(t), gary_faces(t), kq, bq]
    L = BL.lights(t, door_u(t), pan_u(t), alarm(t)); L.append(((sh['cam'][0], sh['cam'][1] + 0.9, sh['cam'][2] + 0.2), (220, 224, 255), 0.75)); BP = P1 = None
    if t < 0.9: layers.append(burst(t)); L.append(((1.1, 2.4, 5.4), (255, 220, 140), 6.0 * (1 - t / 0.9)))
    elif t < 2.2: layers.append(burst(t))
    if 24.7 < t < 27: layers.append(fx.dust(t, 24.8, (BL.PANEL_X, 0.05, 12.6), life=1.5, n=30, r1=1.8, size=0.07, col0=(130, 134, 146), col1=(170, 172, 180)))
    if t > 24.5: bobq, BP, g1q, P1 = crew(t); layers += [bobq, g1q]
    if T_F <= t < T_SLAM + 0.6: L.append(((KN.walk.state(t)[0][0], 1.7, KN.walk.state(t)[0][2] - 0.5), (110, 255, 130), 0.5))
    fr = Frame3D(RND, sh, layers, L, fog=BL.FOG_RANGE, ambient=BL.AMBIENT, shake=shake(t)); fr.KP, fr.BP, fr.P1, fr.bd = KP, BP, P1, bd; return fr
def heads(t, fr):
    H_ = [('boss', fr.bd['headc'], 0.5)]
    if fr.KP: H_.append(('knight', np.asarray(fr.KP['_head'], float), 0.17))
    if fr.BP: H_ += [('bob', np.asarray(fr.BP['_head'], float), 0.17), ('g1', np.asarray(fr.P1['_head'], float), 0.17)]
    if t > 19: c, R, _ = gary_state(t); H_.append(('gary',) + LF.head('gary', c, R))
    return H_
def ui(t, fr):
    cv = Canvas(); boxes = [b for b in (face_box(fr, c, r) for _, c, r in heads(t, fr)) if b]
    if T_F <= t < T_BYE + 1.5:                                                           # the filter HUD + the tiny [TRASH] tags
        if t < T_RUN + 0.3: panel(cv, 18, 16, [('LOOT FILTER', (150, 255, 160), 2), ('[STRICT: ON]', WHT, 2)], border=(90, 255, 110), bg=((14, 50, 26), (6, 22, 14)))
        placed = []
        for i in range(len(SPOTS)):
            t1 = T_F + 0.03 * i; q = fr.proj(LOOT.tag_point(i))
            if t < t1 or q is None: continue
            x, y = q[0] / W * CW, q[1] / H * C.CH; w = font.width('[TRASH]', 1); b = ((x - w / 2 - 3) / CW, (y - 6) / C.CH, (x + w / 2 + 3) / CW, (y + 6) / C.CH)
            if b[0] < 0.01 or b[2] > 0.99 or b[1] < 0.02 or b[3] > 0.98 or any(C._hit(b, f, 0.006) for f in boxes + placed + [k[1] for k in cv.boxes if k[0] == 'card']) or not fr.depth_ok(LOOT.tag_point(i), 1.12): continue
            placed.append(b); cv.ot('[TRASH]', int(x - w / 2), int(y - 4 + 2 * math.sin(t * 5 + i)), (206, 206, 212), 1, o=1); cv.boxes.append(('tag', b))
    if T_GRAB + 0.2 <= t < T_BYE + 0.1: panel(cv, 18, 16, [('+12 GOLD', YEL, 3)], border=(255, 206, 84), bg=((70, 48, 14), (34, 22, 8)))
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img); arr = draw_decals(arr, fr, BL.DECALS); arr = ui(t, fr).apply(arr)
    if t < 0.12: arr = fx.flash(arr, t, -0.08, 0.17, (255, 244, 214), 0.12)
    if T_F <= t < T_F + 0.1: arr = arr * 0.8 + V((60, 160, 70), np.float32) * 0.2
    if t > DUR - 0.3: arr = fade(arr, sm(seg01(t, DUR - 0.3, DUR - 0.04)))
    return arr
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); near = []
    if fr.KP: near.append(('knight', knight_faces(t)[0]))
    if fr.BP: near.append(('bob', bob_q(BOBA.P(t))))
    near.append(('boss', BOSS.faces(t)[0])); return fr, dict(heads=heads(t, fr), boxes=cv.boxes, near=near, near_min=0.5)
# ======================= audio =======================
def build_audio(path):
    m = Aud(DUR, 4); m.room(0.010, seed=5)
    m.slam(0.0, 0.32); m.thud(0.62, 42, 0.5, 0.9, 1); m.clank(0.66, 0.10, 3, 0.5); m.sparkle(0.02, 30, 1.7, 0.045, 5); m.boom(0.0, 0.25)
    for i in range(10): m.clink(0.5 + 0.09 * i + 0.03 * hsh(i), 0.022, i, 1700 + 900 * hsh(i, 3))
    m.clank(T_F, 0.22, 9, 2.0); m.tick(T_F, 0.2, 900); m.tone(T_F + 0.03, 55, 0.16, 0.05, 'sq', dec=9); m.tone(T_F + 0.12, 50, 0.3, 0.05, 'sq', dec=7)       # the harsh mechanical CLICK
    m.steps(KN, T_RUN, 10.4, 0.11, 3, 160, 1900); m.squeak(T_RUN + 0.26, 1250, 0.12, 0.05); m.clank(T_RUN + 0.5, 0.05, 4, 1.8); m.coin(T_GRAB + 0.12, 0.07); m.coin(T_GRAB + 0.24, 0.05); m.whoosh(T_BYE, 0.4, 0.05, 3)
    m.creak(T_OPEN, 0.45, 0.07, 240, 2); m.whoosh(T_SLAM - 0.35, 0.35, 0.06, 5, 100, 1200); m.slam(T_SLAM, 0.75)
    m.song(-0.02, T_SLAM - 0.4, 150, [[50, 62, 65, 69], [46, 58, 62, 65], [48, 60, 64, 67], [45, 57, 61, 64]], [74, None, 77, None, 81, 79, 77, None, 74, None, 77, 74, 82, None, 81, None, 79, None, 76, None, 84, 82, 79, None, 81, None, 79, 76, 73, None, 76, None], 0.045, 'pluck')
    for i in range(6): m.clink(12.0 + i * 1.7, 0.008, 40 + i, 2300)                                         # the ignored loot still glitters
    m.groan(T_UP + 0.1, 0.95, 0.16, 84); m.crack(T_UP + 0.85, 0.12, 6); m.clank(T_UP + 0.5, 0.05, 11, 0.5)
    for t0, n_, d in ((13.2, 57, 1.6), (15.0, 60, 1.4), (16.6, 64, 1.6), (18.4, 62, 1.8), (20.4, 57, 1.5), (22.0, 53, 2.0)): m.note(t0, n_, d, 0.026, 'reed'); m.note(t0, n_ - 12, d, 0.02, 'bass')
    m.clink(19.05, 0.05, 71, 1500); [m.clink(19.65 + 0.16 * i, 0.03 / (1 + i), 80 + i, 1300) for i in range(4)]
    for i in range(4): m.tone(23.95 + i * 0.62, 76, 0.26, 0.022, 'tri', dec=3); m.tone(24.22 + i * 0.62, 71, 0.26, 0.022, 'tri', dec=3)
    m.hydraulic(24.75, 1.5, 0.09); m.thud(26.0, 50, 0.22, 0.4); m.steps(BOBA, 25.4, 38.5, 0.05, 5); m.steps(G1A, 26.2, 29, 0.04, 8)
    for i in range(6): m.squeak(26.5 + i * 0.36, 1500 + 160 * (i % 2), 0.17, 0.022)
    m.song(27.2, DUR + 0.1, 104, [[48, 60, 64, 67], [45, 57, 60, 64], [41, 57, 60, 65], [43, 55, 59, 62]], [None, 67, None, 64, None, 62, 60, None, None, 64, None, 60, None, 59, 57, None, None, 65, None, 60, None, 57, 60, None, None, 62, None, 59, None, 55, 59, 62], 0.024, 'reed')
    return m.save_raw(path)
if __name__ == '__main__': run(sys.modules[__name__], 'uls1')
