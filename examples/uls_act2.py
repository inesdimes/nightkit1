"""UNPICKED LOOT STORY - ACT 2: THE DESPAWN DEPARTMENT (16:9, ~52.6 s). Set: scenes/despawn_warehouse.
The sign (inventory full of cheese) over two endless belts; Bob walks the boss through; the WHITE LOOT bin; the inspection desk with the giant stamps
(SHRED / RE-ROLL / THERAPY); Aurelius the golden staff learns he was one percent short; ROOM 4B."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uls_common import *
import scenes.despawn_warehouse as DW
LN = Lines(dict(L07=1.1, L08=12.9, L09=15.2, L10=24.9, L11=30.75, L12=36.75, L13=40.9, L14=46.4, L15=49.55)); DUR = 52.6; N = int(round(DUR * FPS))
T_WALK, T_BIN, T_BOB, T_DESK, T_ROLL = 6.3, 12.35, 15.05, 20.85, 23.5; T_STAMP = LN.word('L13', 'take') - 0.12
DZ = DW.DESK_C[2]; DY = DW.DESK_H
# ======================= cast =======================
BT = lambda t: LN.talk('BOB', t)
BOBA = Act(LT.BOB, [(-5.0, B_IDLE), (1.0, B_TALK, dict(blend=0.4)), (LN.word('L07', 'nope') - 0.05, B_SHRUG, dict(blend=0.3)), (LN.word('L07', 'every'), B_TALK, dict(blend=0.4)), (LN.word('L07', 'all') - 0.1, dict(B_POINT, r=A_(0.34, 0.42, 0.24, palm=(0, 0, 1), pole=(1, -0.6, -0.2), fingers='point')), dict(blend=0.3)),
                    (LN.word('L07', 'straight'), dict(B_POINT, r=A_(0.3, -0.16, 0.36, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point')), dict(blend=0.25)), (LN.end('L07') + 0.2, B_IDLE, dict(blend=0.3)), (LN.at['L09'], dict(B_TALK, head=(0.0, -0.3, 0.0)), dict(blend=0.3)), (LN.word('L09', 'players'), B_SHRUG, dict(blend=0.3)),
                    (LN.word('L09', 'shoot') - 0.1, dict(B_UP, r=A_(0.3, 0.6, 0.1, palm=(0, 0, 1), pole=(1, -0.3, -0.4), fingers='point')), dict(blend=0.3)), (20.8, B_IDLE, dict(blend=0.2)), (LN.at['L11'] - 0.2, B_READ, dict(blend=0.35)), (LN.word('L11', 'instead') - 0.1, dict(B_READ, head=(0.05, 0.0, 0.0), face=('deadpan', dict(eyesR=0.6, eyesL=0.6)))), (LN.end('L11') + 0.15, B_IDLE, dict(blend=0.3)),
                    (LN.at['L13'], B_SHRUG, dict(blend=0.3)), (T_STAMP - 0.5, dict(r=A_(0.02, 0.12, 0.34, palm=(0, -1, 0), pole=(1, -0.6, -0.2), fingers='fist'), l=CL, head=(0.0, 0.25, 0.0), face=('deadpan', dict(eyesR=0.55, eyesL=0.55))), dict(blend=0.25)),
                    (T_STAMP - 0.09, dict(r=A_(0.0, -0.13, 0.36, palm=(0, -1, 0), pole=(1, -0.6, -0.2), fingers='fist'), l=CL, head=(0.0, 0.3, 0.0), face=('deadpan', dict(eyesR=0.55, eyesL=0.55))), dict(blend=0.09)), (T_STAMP + 0.5, B_POINT, dict(blend=0.35)), (LN.at['L14'] - 0.6, B_IDLE, dict(blend=0.3)),
                    (LN.at['L15'] - 0.5, dict(B_SIGH, head=(0.0, 0.05, 0.0), face=('deadpan', dict(eyesR=0.45, eyesL=0.45, look=(0.0, 0.0)))), dict(blend=0.4))],
           [(0.0, (-4.9, 3.9)), (0.5, (-4.9, 3.9)), (11.4, (5.5, 3.3)), (20.7, (5.5, 3.3)), (20.71, (15.35, 4.75)), (60, (15.35, 4.75))], talk=BT, faces=[(11.4, ang_to((5.5, 0, 3.3), (4.3, 0, 5.4))), (15.1, PI - 0.5), (20.71, ang_to((15.35, 0, 4.75), (13.0, 0, 6.0))), (LN.at['L14'] - 0.1, 1.2), (LN.at['L15'] - 0.75, PI + 0.55)], yaw0=PI / 2, seed=4, stride=0.24)
BOSS = Boss([(0.0, (-6.9, 5.35)), (0.6, (-6.9, 5.35)), (11.9, (4.15, 5.35)), (20.7, (4.15, 5.35)), (20.71, (17.35, 5.55)), (60, (17.35, 5.55))],
            [(-5.0, dict(BREST), 0.1), (3.2, dict(head=0.5, lean=0.06), 0.8), (5.4, dict(head=-0.35), 0.8), (7.6, dict(head=0.3), 0.8), (12.2, dict(lean=0.42, rh=(0.95, 2.05, 1.45), lh=(-0.95, 2.05, 1.45), head=0.0), 0.6), (LN.end('L08') + 0.3, dict(lean=0.3, head=0.4), 0.5), (20.71, dict(BREST, lean=0.05), 0.01),
             (24.0, dict(rh=(0.7, 1.9, 0.9), lh=(-0.5, 1.7, 0.85), lean=0.1), 0.5), (33.0, dict(rh=(0.5, 2.55, 0.75), lh=(-0.5, 1.7, 0.85), lean=0.12), 0.5), (LN.at['L14'] - 0.75, dict(rh=(0.42, 3.42, 0.72), lh=(-0.95, 1.5, 0.3), lean=0.2), 0.45), (LN.at['L15'] - 0.2, dict(BREST, lean=0.1), 0.5)],
            faces=[(20.71, -PI / 2 - 0.1), (LN.at['L14'] - 0.95, PI / 2 + 0.12)], talk=lambda t: LN.talk('BOSS', t), yaw0=PI / 2)
PUSH = dict(r=A_(0.2, -0.36, 0.3, palm=(-1, 0, 0), pole=(1, -0.5, -0.8), fingers='fist'), l=body.mirror(A_(0.2, -0.36, 0.3, palm=(-1, 0, 0), pole=(1, -0.5, -0.8), fingers='fist')), lean=0.2, face=('determined', dict(press=0.8)))
G1A = Act(LT.G1, [(-5.0, PUSH)], [(0.0, (6.6, 1.7)), (0.01, (6.6, 1.7)), (11.0, (-6.5, 1.7))], yaw0=-PI / 2, seed=7, stride=0.22)
# the stamp goblin on a crate behind the desk
ITEMS = [('boot', 'SHRED', 21.55), ('shield', 'RE-ROLL', 22.35), ('helm', 'THERAPY', 23.15)]; SX = 13.85
TIRED = dict(r=A_(0.18, 0.1, 0.36, palm=(0, -1, 0), pole=(1, -0.6, -0.2), fingers='fist'), l=body.mirror(A_(0.16, -0.18, 0.34, palm=(0, -1, 0.1), fingers='open')), lean=0.1, head=(0.0, 0.2, 0.0), face=('deadpan', dict(eyesR=0.35, eyesL=0.35, smR=-0.4, smL=-0.4)))
G2A = Act(LT.G2, [(-5.0, TIRED), (T_ROLL + 0.3, dict(TIRED, head=(-0.4, -0.35, 0.0), face=('shocked', dict(open=0.25)))), (LN.at['L11'], TIRED)], [(0.0, (SX + 0.05, 6.95)), (90, (SX + 0.05, 6.95))], yaw0=PI, seed=9, y=0.42)
def stamp_h(t):
    """height of the stamp over the desk: one hit per item"""
    h = 0.62
    for _, _, ts in ITEMS: h = min(h, 0.62 * (sm(seg01(t, ts, ts + 0.3)) if t >= ts else 1 - seg01(t, ts - 0.13, ts) ** 2 if t > ts - 0.13 else 1.0) + 0.0)
    return h
def desk_faces(t):
    P = G2A.P(t); tgt = V((SX, DY + 0.40 + stamp_h(t) * 0.75, DZ + 0.16)); set_hand(LT.G2, P, 'r', tgt, 1.0); Q = goblin_q(LT.G2, P, hat=LT.HAT_W); g = grip_pt(P, 'r', 0.05, 0.0); Q += UP.stamp(g, hd.Ry(PI), (220, 40, 40), 1.15)
    Q += tag(hd.bx((SX + 0.05, 0.21, 6.98), np.eye(3), (0.42, 0.21, 0.32), (150, 106, 62)), 'wood')
    for i, (k, _, ts) in enumerate(ITEMS):
        x = item_x(i, t)
        if x is None: continue
        y = DY - 0.0 - (max(0, x - 15.05) * 6) ** 2 * 0.2
        if y > -0.3: Q += LP.place(LP.item_q(k), hd.Ry(PI if k != 'boot' else 2.3) * (1.05 if k != 'shield' else 0.8), (x, y, DZ - 0.1))
    return Q, P
def item_x(i, t):
    ts = ITEMS[i][2]; x = SX - 0.0 - 1.9 * (1 - sm(seg01(t, ts - 0.85, ts - 0.15))) if t < ts else SX + 2.0 * seg01(t, ts + 0.3, ts + 0.85) ** 1.4
    return x if x > 10.8 and t > ts - 0.95 and x < 15.8 else None
AUR_X = lambda t: lerp(10.8, 13.0, sm(seg01(t, T_ROLL, T_ROLL + 1.25)))
def aur(t):
    a = LN.talk('STAFF', t); rage = LN.on('STAFF', t); jit = 0.012 * math.sin(t * 60) * (1 if rage or t < 25 else 0.35); drop = sm(seg01(t, LN.at['L13'], LN.at['L13'] + 0.8))
    c = V((AUR_X(t) + jit, DY - 0.02 + hop(t, a, 0.07), DZ - 0.1)); R = hd.Ry(PI - 0.5 + 0.12 * math.sin(t * 1.7)) @ hd.Rz(0.07 * math.sin(t * 5.2) * (0.3 + a) - 0.12 * drop) @ hd.Rx(0.1 * a)
    return c, R, Face(open=a, brow=1.0 if t < LN.at['L13'] else -0.8, look=(0.55, -0.1) if t > 26.5 else (0.0, 0.0), wide=1.12 if rage else 1.0, lid=0.0 if t < LN.at['L13'] + 0.5 else 0.25, smile=-1)
# ======================= camera =======================
def follow(t):
    x = BOBA.walk.state(t)[0][0]; e = t - T_WALK; return dict(cam=(x + 1.7 - 0.08 * e, 1.55 + 0.02 * e, -0.15), tgt=(x - 0.75, 1.72, 5.0), fov=72)
SHW = shot((-0.9, 4.3, -6.3), (-0.8, 3.15, 9.0), 60, rate=0.012, drift=0.1); SHB = shot((8.9, 2.45, 0.7), (5.5, 1.85, 5.6), 70, rate=0.016, drift=0.05); SHB2 = shot((7.0, 1.15, 0.95), (5.75, 1.2, 3.6), 60, rate=0.014, drift=0.03)
SHS = shot((13.7, 2.25, 3.4), (13.75, 1.12, 6.2), 56, rate=0.02, drift=0.04); SHA = shot((14.1, 1.95, 3.2), (13.1, 2.02, 6.0), 56, rate=0.014, drift=0.04); SHC = shot((13.5, 1.2, 3.0), (15.45, 1.05, 4.85), 56, rate=0.012, drift=0.04)
SHA2 = shot((13.7, 2.2, 3.9), (13.02, 2.22, 5.95), 50, rate=0.02, drift=0.02); SHT = shot((14.25, 1.4, 2.35), (14.5, 1.32, 5.6), 72, rate=0.012, drift=0.04); SHD = shot((20.6, 2.1, 2.6), (17.4, 2.55, 5.5), 62, rate=0.014, drift=0.04); SHR = shot((16.4, 2.1, 2.7), (21.0, 3.75, 4.4), 70, rate=0.05, drift=0.02); SHE = shot((13.7, 1.1, 2.6), (15.4, 1.0, 4.8), 48, rate=0.035, drift=0.02)
CAM = CamPath([(0, 0, SHW), (T_WALK, T_WALK, follow), (T_BIN, T_BIN, SHB), (T_BOB, T_BOB, SHB2), (T_DESK, T_DESK, SHS), (LN.at['L10'] - 0.35, LN.at['L10'] - 0.35, SHA), (LN.at['L11'] - 0.15, LN.at['L11'] - 0.15, SHC), (LN.at['L12'] - 0.1, LN.at['L12'] - 0.1, SHA2), (LN.at['L13'] - 0.12, LN.at['L13'] - 0.12, SHT), (LN.at['L14'] - 0.5, LN.at['L14'] - 0.5, SHD), (LN.end('L14') + 0.05, LN.end('L14') + 0.05, SHR), (LN.at['L15'] - 0.1, LN.at['L15'] - 0.1, SHE)])
# ======================= render =======================
RND = Renderer(W, H, fog=DW.FOG); STATIC = DW.static(); SC = V([np.mean(q['p'], axis=0) for q in STATIC])
def clip_static(sh, r=15.0):
    if r is None: return STATIC
    c = np.asarray(sh['cam']); return [q for q, k in zip(STATIC, np.abs(SC[:, 0] - c[0]) < r) if k]
def render3d(t):
    sh = CAM(t); cx = sh['cam'][0]; bobP = BOBA.P(t); Q = bob_q(bobP); bq, bd = BOSS.faces(t); layers = [clip_static(sh), DW.dynamic(t), DW.belt(t, cx - 13, cx + 13), Q, bq]
    if LN.at['L13'] - 0.5 < t < T_STAMP + 0.5 and t > T_STAMP - 0.55: layers.append(UP.stamp(grip_pt(bobP, 'r', 0.05, 0.0), hd.Ry(bobP['yaw']), (220, 40, 40), 0.6))
    L = DW.lights(t, sh['tgt'][0]); L.append(((cx, sh['cam'][1] + 1.0, sh['cam'][2] + 0.3), (240, 246, 214), 1.3)); P1 = P2 = None
    if t < T_BIN:
        P1 = G1A.P(t); c = V(P1['base']) + hd.Ry(P1['yaw']) @ V((0, 0, 1.02)); d = G1A.walk.state(t); wq, tub = UP.wheelbarrow(c, P1['yaw'], t, roll=(d[2] or 0) * 0.9)
        for k, g in zip('rl', UP.GRIPS(c, P1['yaw'])): set_hand(LT.G1, P1, k, g, 1.0)
        layers += [goblin_q(LT.G1, P1, hat=LT.HAT_W) + wq + LP.place(LP.item_q('boot'), hd.Ry(1.0) @ hd.Rz(0.6), tub + V((0, 0.05, 0))) + LP.place(LP.item_q('helm'), hd.Ry(2.0), tub + V((0.12, 0.08, 0.05)))]
    if T_BOB - 1 < t < T_DESK and t > LN.word('L09', 'laser') - 0.15: k = sm(seg01(t, LN.word('L09', 'laser') - 0.15, LN.word('L09', 'laser') + 0.15)); layers.append(LP.beam_q((7.0, 2.1, 5.2), LP.RAR['blue'], k, t, 6.0) + LP.place(LP.item_q('swordB'), hd.Rx(-1.2), (7.0, 2.1, 5.2)))
    if t > 20.6:
        dq, P2 = desk_faces(t); layers.append(dq)
        if t > T_ROLL - 0.05: c, R, f = aur(t); layers.append(LF.aurelius(c, R, 1.0, f, t)); L.append(((c[0], 2.4, c[2] - 0.8), (255, 214, 110), 1.2))
    fr = Frame3D(RND, sh, layers, L, fog=DW.FOG_RANGE, ambient=DW.AMBIENT); fr.BP, fr.P1, fr.P2, fr.bd = bobP, P1, P2, bd; return fr
def heads(t, fr):
    H_ = [('boss', fr.bd['headc'], 0.5), ('bob', np.asarray(fr.BP['_head'], float), 0.17)]
    for n, P in (('g1', fr.P1), ('g2', fr.P2)):
        if P: H_.append((n, np.asarray(P['_head'], float), 0.17))
    if t > T_ROLL: c, R, _ = aur(t); H_.append(('staff',) + LF.head('aurelius', c, R))
    return H_
STX = {k: text_tex([(k, (214, 30, 30), 3, 6)], (font.width(k, 3) + 14, 34), None, (214, 30, 30), 3) for _, k, _ in ITEMS}
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img); arr = draw_decals(arr, fr, DW.DECALS)
    if t > 20.6:
        for i, (k, s, ts) in enumerate(ITEMS):                                          # the stamped verdict lies on a paper slip in front of each item
            x = item_x(i, t)
            if x is not None and t >= ts and x < 14.9:
                w = 0.62; c = V((x, DY + 0.012, DZ - 0.36)); cr = [c + V((-w / 2, 0.0, 0.0)) + V((0, 0.1, 0.12)), c + V((w / 2, 0.1, 0.12)), c + V((w / 2, 0, -0.12)), c + V((-w / 2, 0, -0.12))]; arr = decal(arr, fr, cr, text_tex([(s, (214, 30, 30), 3, 7)], (138, 36), (250, 244, 226), (214, 30, 30), 3), light=False, occl=False)
        if t >= T_STAMP + 0.02: c, R, _ = aur(t); arr = decal(arr, fr, quad_corners(c + R @ V((0, 0.98, 0.07)), R @ V((0, 0, 1.0)), R @ V((0, 1.0, 0)), 0.5, 0.2), text_tex([('THERAPY', (214, 30, 30), 2, 13)], (100, 40), (250, 244, 226), (214, 30, 30), 3), light=False, occl=False)
    if t < 0.35: arr = fade(arr, 1 - seg01(t, 0, 0.35))
    if t > DUR - 0.3: arr = fade(arr, sm(seg01(t, DUR - 0.3, DUR - 0.04)))
    return arr
def qa_frame(t):
    fr = render3d(t); return fr, dict(heads=heads(t, fr), boxes=[], near=[('bob', bob_q(BOBA.P(t))), ('boss', BOSS.faces(t)[0])], near_min=0.5)
# ======================= audio =======================
def build_audio(path):
    m = Aud(DUR, 7); m.room(0.012, seed=8, hum=0.0016); tt = m.t
    k = 0
    while k * 0.75 < DUR: m.thud(k * 0.75, 88, 0.045 if k * 0.75 < 21 else 0.025, 0.16, k); m.clank(k * 0.75 + 0.37, 0.010, k % 7, 1.3); k += 1            # the belt's slow clack
    for i in range(16):
        if i * 1.25 + 0.7 < 12: m.thud(i * 1.25 + 0.7, 150, 0.05, 0.14, 90 + i); m.clink(i * 1.25 + 0.74, 0.012, i, 1300)
    m.steps(BOBA, 0, 11.6, 0.05, 5); m.steps(BOSS, 0, 12, 0.14, 6, heavy=True)
    for i in range(16): m.squeak(0.4 + i * 0.72, 1450 + 150 * (i % 2), 0.16, 0.012)
    m.crunch(LN.at['L08'] - 0.5, 0.06, 4); m.thud(LN.at['L08'] - 0.45, 90, 0.12, 0.25)
    m.sparkle(LN.word('L09', 'laser') - 0.1, 12, 0.7, 0.035, 9); m.whoosh(LN.word('L09', 'laser') - 0.15, 0.5, 0.05, 8, 400, 3000)
    for _, _, ts in ITEMS: m.thud(ts, 70, 0.55, 0.3, int(ts * 3)); m.clank(ts, 0.07, 3, 0.7); m.whoosh(ts + 0.3, 0.3, 0.03, int(ts), 300, 1500)
    m.sparkle(T_ROLL, 26, 1.4, 0.05, 6, 86); m.thud(T_STAMP, 74, 0.5, 0.3, 4); m.clank(T_STAMP, 0.06, 3, 0.7)
    CH_ = [[48, 60, 63, 67], [44, 56, 60, 63], [41, 56, 60, 65], [43, 55, 59, 62]]
    m.song(0.0, 23.2, 112, CH_, [60, None, 63, None, 67, None, 66, 67, 68, None, 67, None, 63, None, 60, None, 65, None, 68, None, 72, None, 71, 68, 67, None, 62, None, 59, None, 55, None], 0.030, 'reed')
    for j, (t0, n_) in enumerate(((23.6, 67), (23.85, 71), (24.1, 74), (24.35, 79))): m.note(t0, n_, 0.7 if j == 3 else 0.22, 0.05, 'horn')              # a pompous little fanfare
    m.song(25.0, 45.6, 96, [[48, 60, 64, 67], [43, 59, 62, 67], [45, 60, 64, 69], [43, 59, 62, 65]], [72, None, None, 71, 72, None, 67, None, 71, None, None, 69, 67, None, 62, None, 69, None, None, 71, 72, None, 76, None, 74, 72, 71, 69, 67, None, None, None], 0.022, 'pluck')
    for t0, n_ in ((LN.at['L14'] - 0.3, 45), (LN.end('L14') + 0.1, 44), (LN.at['L15'] - 0.1, 43)): m.note(t0, n_, 2.0, 0.05, 'reed'); m.note(t0, n_ - 12, 2.0, 0.05, 'bass'); m.note(t0, n_ + 6, 2.0, 0.018, 'reed')
    m.creak(LN.end('L14') + 0.35, 0.8, 0.05, 210, 4); m.boom(LN.end('L15') + 0.15, 0.22)
    return m.save_raw(path)
if __name__ == '__main__': run(sys.modules[__name__], 'uls2')
