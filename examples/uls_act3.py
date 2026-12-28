"""UNPICKED LOOT STORY - ACT 3: SUPPORT GROUP (16:9, ~59 s). Set: scenes/loot_therapy_room; the view up the grate = scenes/boss_loot_hall.
Goblin Bob moderates with a coffee mug. Gary tells about the swamp and the cabbage ("Hi, Gary."), Greg the potion melts down, the staff pats him.
Siren: the player is back! Everybody hops under the grate; he picks up ONE silver coin, says "Nice." and teleports away."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uls_common import *
import scenes.loot_therapy_room as TR, scenes.boss_loot_hall as BL
HI = 19.0
LN = Lines(dict(L16=6.7, L17=11.75, L18s=HI, L18g=HI + 0.07, L18h=HI + 0.02, L18a=HI + 0.1, L18b=HI + 0.04, L19=22.1, L20a=26.75, L20b=31.35, L21=37.1, L22=44.0, L23=51.1, L24=55.7)); DUR = 59.3; N = int(round(DUR * FPS))
T_GCU, T_PAT, T_SIR, T_HOP, T_LOOK, T_TP, T_DOWN = 20.75, 35.55, 41.0, 41.9, 47.2, 52.75, 54.1
KIND = dict(arrows='arrows', shield='shield', gary='gary', greg='greg', staff='aurelius', boots='boots'); SCALE = dict(arrows=1.0, shield=1.15, gary=1.1, greg=1.3, staff=0.98, boots=1.05)
NAMES = dict(arrows='3 ARROWS', shield='CRACKED SHIELD', gary='GARY', greg='GREG', staff='AURELIUS', boots='+1 LEATHER BOOTS'); FN = dict(arrows=LF.arrows, shield=LF.shield_guy, gary=LF.gary, greg=LF.greg, staff=LF.aurelius, boots=LF.boots_pair)
UNDER = dict(gary=(-0.12, 2.3), greg=(0.46, 2.45), staff=(0.9, 3.05), shield=(-0.76, 2.6), arrows=(-1.16, 3.15), boots=(0.12, 3.35)); DLY = dict(gary=0.0, greg=0.35, staff=0.2, shield=0.45, arrows=0.15, boots=0.55)
SPK = dict(gary='GARY', greg='GREG', staff='STAFF', shield='SHIELD', arrows='ARROWS')
def item(k, t):
    """(point, R, Face) of a living item at t"""
    p0, yaw = TR.SEATS[k]; a = LN.talk(SPK[k], t) if k in SPK else (0.8 * LN.amp('L18h', t)); s = SCALE[k]; i = list(KIND).index(k); f = Face(open=a, look=(0.0, 0.0)); y = hop(t, a, 0.05); tilt = 0.025 * math.sin(t * 1.6 + i * 2); rx = 0.0
    p = V(p0) - V((0, 0, 0)) + hd.Ry(yaw) @ V((0, 0.004, 0.02 if k != 'staff' else 0.0))
    # who they look at: the speaker
    who = 'gary' if LN.on('GARY', t, 0.3) or HI - 0.4 < t < HI + 1.4 else ('greg' if LN.on('GREG', t, 0.5) or T_GCU < t < 26 else ('staff' if LN.on('STAFF', t, 0.3) and t > 30 else 'bob'))
    if who != k: d = hd.Ry(yaw).T @ (V(TR.SEATS[who][0]) - V(p0)); f.look = (max(-0.5, min(0.5, d[0] * 0.4)), 0.0)
    if k == 'gary': f.brow = -1.0; f.smile = -1; f.tear = ((t * 0.55) % 1.0) if 12.5 < t < 20 else 0.0; tilt += 0.10 * math.sin(t * 5.2) * a
    elif k == 'greg':
        f.brow = -0.8; f.wide = 1.2; ner = 1.0 if t < T_PAT else 0.35; p = p + V((0.006 * math.sin(t * 57), 0, 0.006 * math.sin(t * 49))) * ner; tilt += 0.03 * math.sin(t * 23) * ner
        if LN.on('GREG', t) and t > 25: f.brow = 1.0 if t > LN.word('L20b', 'just') else -0.6; y = hop(t, max(a, 0.3), 0.09); f.wide = 1.35
        if t >= T_PAT: f.brow = -1.0; f.lid = 0.3; f.smile = -1
    elif k == 'staff':
        f.brow = 0.5; f.lid = 0.25; f.smile = -0.5
        if T_PAT < t < T_SIR: u = sm(seg01(t, T_PAT, T_PAT + 0.7)) * (1 - sm(seg01(t, 40.0, 40.7))); pat = 0.045 * abs(math.sin((t - T_PAT) * 4.4)) * u; tilt += 0.0; rx = 0.0
    elif k == 'shield': f.lid = 0.35; f.smile = -0.3
    elif k == 'arrows': f.brow = -0.3
    else: f.lid = 0.42
    if LN.word('L17', 'cabbage') < t < HI and k != 'gary': f.wide = 1.3; f.open = max(f.open, 0.55); f.lid = 0.0; f.brow = -0.6; y += 0.05 * abs(math.sin((t - LN.word('L17', 'cabbage')) * 7))
    R = hd.Ry(yaw) @ hd.Rz(tilt) @ hd.Rx(rx)
    if k == 'staff' and T_PAT < t < T_SIR:                                             # leans over the gap and taps Greg's cork with his head-end
        u = sm(seg01(t, T_PAT, T_PAT + 0.7)) * (1 - sm(seg01(t, 40.0, 40.7))); d = nz(V(TR.SEATS['greg'][0]) - V(p0)); ax = nz(np.cross([0, 1.0, 0], d)); an = u * (0.80 + 0.10 * abs(math.sin((t - T_PAT) * 4.4))); K = V([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); R = (np.eye(3) + math.sin(an) * K + (1 - math.cos(an)) * K @ K) @ R
    if t >= T_SIR:
        f.wide = max(f.wide, 1.25); f.lid = 0.0; f.brow = -0.3; f.open = max(a, 0.7 * (1 - seg01(t, T_SIR + 0.5, T_SIR + 1.1))); f.smile = 1.0; t0 = T_HOP + DLY[k]; q = V((UNDER[k][0], 0.0, UNDER[k][1]))
        if t < t0: y += 0.10 * abs(math.sin((t - T_SIR) * 6))
        else:
            n = 4; u = seg01(t, t0, t0 + 1.7); g = (V((p[0], 0, p[2])) * (1 - u) + q * u); j = min(n - 1, int(u * n)); ph = u * n - j; floor = lerp(TR.SEAT_Y, 0.0, min(1, u * n)) if j == 0 else 0.0; y = 0.24 * 4 * ph * (1 - ph) if u < 1 else 0.035 * abs(math.sin(t * 5 + i)) * (1 if t < T_LOOK else 0) + hop(t, a, 0.06); p = g + V((0, floor, 0))
            yy = angl(yaw, PI + 0.25 * (-q[0]), sm(min(1.0, u * 2))); up = sm(seg01(t, t0 + 1.5, t0 + 2.0)); R = hd.Ry(yy) @ hd.Rz(tilt) @ hd.Rx(-0.32 * up); f.look = (0.0, 0.5 * up)
        if t >= T_DOWN: f.smile = -1.0; f.brow = -1.0; f.wide = 1.0; f.lid = 0.3 * sm(seg01(t, T_DOWN + 0.4, T_DOWN + 1.2)); f.open = a; dr = sm(seg01(t, T_DOWN + 0.35, T_DOWN + 1.2)); R = R @ hd.Rx(0.32 * dr); R = R @ hd.Rz(0.10 * dr * (1 if i % 2 else -1)); f.look = (0.0, 0.5 - 0.9 * dr); y = hop(t, a, 0.03); f.tear = ((t * 0.5 + i * 0.3) % 1.0) if t > 55 and k in ('gary', 'greg') else 0.0
    return p + V((0, y, 0)), R, f
def items(t):
    Q = []; D = []; H_ = []
    for k in KIND:
        p, R, f = item(k, t); s = SCALE[k]; Q += FN[k](p, R, s, f, t=t) if k in ('gary', 'staff', 'greg') else FN[k](p, R, s, f); q, cr = LF.name_tag(KIND[k], p, R, s); D.append((cr, k)); H_.append((k,) + LF.head(KIND[k], p, R, s))
        n_ = R @ V((0, 0, 1.0)); Q += q
    return Q, D, H_
# ======================= Bob, seated with his mug =======================
SITF = dict(crouch=0.12, rf=(0.12, 0.075, 0.42), lf=(-0.12, 0.075, 0.42), rkpole=(0.15, 0.5, 1.0), lkpole=(-0.15, 0.5, 1.0))
MUG = A_(0.17, -0.16, 0.34, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.3), fingers='fist'); LAP = body.mirror(A_(0.13, -0.4, 0.26, palm=(0, -1, 0.2), pole=(1, -0.4, -0.5), fingers='relaxed')); OPENL = body.mirror(A_(0.3, -0.08, 0.32, palm=(0, 0.7, 0.8), pole=(1, -0.8, -0.3), fingers='open'))
def S_(**k): return dict(SITF, **k)
BOBA = Act(LT.BOB, [(-5.0, S_(r=MUG, l=LAP, face=('deadpan', dict(eyesR=0.62, eyesL=0.62)))), (LN.at['L16'] - 0.1, S_(r=MUG, l=OPENL, head=(0.0, -0.08, 0.08), face=('neutral', dict(eyesR=0.72, eyesL=0.72, smR=0.35, smL=0.35))), dict(blend=0.4)), (LN.word('L16', 'gary') - 0.1, S_(r=MUG, l=OPENL, twist=-0.3, head=(-0.35, 0.0, 0.1), face=('neutral', dict(eyesR=0.72, eyesL=0.72, smR=0.4, smL=0.4))), dict(blend=0.35)),
                    (LN.end('L16') + 0.3, S_(r=MUG, l=LAP, twist=-0.25, head=(-0.4, 0.1, 0.0), face=('neutral', dict(eyesR=0.7, eyesL=0.7, press=0.4)))), (LN.at['L19'] - 0.1, S_(r=MUG, l=LAP, twist=0.25, lean=0.12, head=(0.35, 0.0, 0.0), face=('neutral', dict(browR=0.8, browL=0.3))), dict(blend=0.3)),
                    (LN.word('L19', 'why') - 0.1, S_(r=MUG, l=OPENL, twist=0.25, lean=0.1, head=(0.35, -0.05, 0.12), face=('deadpan', dict(browR=0.8, browL=0.2, eyesR=0.7, eyesL=0.7))), dict(blend=0.3)), (LN.end('L19') + 0.3, S_(r=MUG, l=LAP, twist=0.2, lean=-0.08, head=(0.35, -0.05, 0.0), face=('shocked', dict(open=0.1)))), (LN.end('L20b') + 0.2, S_(r=MUG, l=LAP, face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))),
                    (T_SIR + 0.05, S_(r=MUG, l=LAP, lean=-0.05, head=(-0.2, -0.45, 0.0), face=('deadpan', dict(eyesR=0.8, eyesL=0.8))), dict(blend=0.3)), (T_DOWN, S_(r=MUG, l=LAP, lean=0.12, head=(0.0, 0.2, 0.0), face=('sad', dict(eyesR=0.5, eyesL=0.5))))],
           [(0.0, (0, 0)), (90, (0, 0))], talk=lambda t: max(LN.talk('BOB', t), 0.0), seed=4)
def bob_faces(t):
    P = BOBA.P(t); p, yaw = TR.SEATS['bob']; P['base'] = (p[0], 0.0, p[2] - 0.02); P['yaw'] = yaw
    if 38.2 < t < 40.2: w = sm(seg01(t, 38.2, 38.8)) * (1 - sm(seg01(t, 39.6, 40.2))); ch, RW = chest_frame(LT.BOB, P); set_hand(LT.BOB, P, 'r', ch + RW @ V((0.03, 0.155, 0.215)), w)       # a sip
    Q = bob_q(P, clip=False) + smug_mug(P, 'r', t, 0.95); return Q, P
BOSS = Boss([(0.0, (-3.5, 6.35)), (90, (-3.5, 6.35))], [(-5.0, dict(BREST, rh=(0.35, 1.75, 0.8), lh=(-0.35, 1.75, 0.8), lean=0.08, head=0.2), 0.1), (15.5, dict(rh=(0.32, 3.0, 0.62), head=-0.1), 0.7), (18.2, dict(rh=(0.35, 1.75, 0.8), head=0.2), 0.7), (T_SIR, dict(head=0.5, lean=-0.05), 0.4)], yaw0=PI - 0.5)
# ======================= what they see through the grate =======================
RND2 = Renderer(W, H, fog=BL.FOG); HALL = BL.static() + BL.shaft(3.4); import uls_act1 as A1
CO = V((1.44, 0.05, 3.3)); ROCK = CO + V((0.2, 0.02, 0.08)); T_PICK = LN.at['L23'] - 0.15
BEND = dict(r=A_(0.12, -0.42, 0.44, palm=(0, -1, 0.2), fingers='claw'), l=body.mirror(A_(0.26, -0.3, 0.1, fingers='open')), lean=0.78, crouch=0.3, head=(0.0, 0.25, 0.0), face=('neutral', dict(browR=0.7, browL=0.7, eyesR=1.1, eyesL=1.1)))
KNG = Act(KS, [(-5.0, A1.RUN), (48.75, dict(body.GESTURES['think'], lean=0.3, head=(0.0, 0.5, 0.0))), (49.7, BEND, dict(blend=0.45)), (T_PICK + 0.35, dict(r=A_(0.44, 0.06, 0.34, palm=(0, 0.6, -1), pole=(1, -1, -0.2), fingers='pinch' if 'pinch' in body.hands.POSES else 'fist'), l=body.mirror(body.REST), lean=0.42, head=(0.0, 0.42, 0.0), face=('smug', dict(eyesR=0.9, eyesL=0.9))), dict(blend=0.35))] if hasattr(body.hands, 'POSES') else
          [(-5.0, A1.RUN), (48.75, dict(body.GESTURES['think'], lean=0.3, head=(0.0, 0.5, 0.0))), (49.7, BEND, dict(blend=0.45)), (T_PICK + 0.35, dict(r=A_(0.44, 0.06, 0.34, palm=(0, 0.6, -1), pole=(1, -1, -0.2), fingers='fist'), l=body.mirror(body.REST), lean=0.42, head=(0.0, 0.42, 0.0), face=('smug', dict(eyesR=0.9, eyesL=0.9))), dict(blend=0.35))],
          [(0.0, (-3.6, 5.2)), (47.0, (-3.6, 5.2)), (48.7, (1.73, 4.12)), (90, (1.73, 4.12))], faces=[(48.7, PI + 0.05)], talk=lambda t: LN.talk('KNIGHT', t), stride=0.42, seed=12)
def grate_view(t):
    sh = dict(cam=(1.62 + 0.03 * math.sin(t * 0.9), -0.62 + 0.05 * (t - T_LOOK) / 7, 2.72), tgt=(1.70, 1.0, 3.85), fov=70); P = KNG.P(t); layers = [HALL, BL.dynamic(t), LP.place([], np.eye(3), (0, 0, 0))]; L = BL.lights(t) + [((1.6, -0.9, 2.9), (170, 190, 240), 0.9), ((1.3, 1.6, 2.6), (255, 236, 200), 0.55)]
    if T_PICK - 0.35 < t < T_PICK + 0.35: set_hand(KS, P, 'r', CO + V((0.0, 0.10, 0.06)), sm(seg01(t, T_PICK - 0.35, T_PICK)) * (1 - sm(seg01(t, T_PICK + 0.05, T_PICK + 0.35))))
    if t < T_TP + 0.9:
        Q = knight_q(P)
        if t >= T_TP: Q = fx.dissolve(Q, t, T_TP, life=0.7, axis=(0, 1, 0), glow=(120, 200, 255)); L.append(((1.8, 1.0, 3.9), (110, 180, 255), 6.0 * (1 - seg01(t, T_TP, T_TP + 0.8))))
        layers.append(Q)
    if t >= T_TP: layers.append(fx.pillar(t, T_TP, (1.78, 0.02, 4.1), life=0.9, r=0.55, h=6.0, col=(120, 200, 255)))
    coin = CO if t < T_PICK else (grip_pt(P, 'r', 0.09, 0.03) + V((0, 0.07, -0.07)) if t < T_TP + 0.05 else None)
    if coin is not None: layers.append(LP.coin_q(coin, hd.Ry(PI + 0.5 * math.sin(t * 2)) @ hd.Rx(-0.45) if t >= T_PICK else hd.Rx(0.5), 0.085 if t >= T_PICK else 0.06, (118, 128, 152), (84, 92, 114)))
    from assets.nerd_props import pebble
    layers.append(pebble(tuple(ROCK), 0.1)); fr = Frame3D(RND2, sh, layers, L, fog=BL.FOG_RANGE, ambient=0.42); fr.KP = P; return fr
# ======================= camera =======================
SW = shot((0.35, 1.75, 0.12), (0.0, 1.75, 6.2), 82, rate=0.022, drift=0.08); SB = shot((0.35, 1.28, 3.15), (-0.05, 1.05, 5.6), 52, rate=0.014, drift=0.04); gp, gy = TR.SEATS['gary']; pp, py = TR.SEATS['greg']; sp, sy = TR.SEATS['staff']
def front(p, yaw, d, h, ty, fov, side=0.0, **k): f = hd.Ry(yaw + side) @ V((0, 0, d)); return shot((p[0] + f[0], h, p[2] + f[2]), (p[0], ty, p[2]), fov, **k)
SG = front(gp, gy, 1.55, 0.92, 0.84, 50, 0.15, rate=0.03, drift=0.03); SGR = front(pp, py, 1.6, 0.92, 0.76, 48, -0.2, rate=0.02, drift=0.03); mid = (V(pp) + V(sp)) / 2; SPAT = front(mid, py + 0.25, 2.5, 1.2, 0.98, 58, -0.2, rate=0.014, drift=0.03)
SWI = shot((0.1, 1.5, 0.9), (0.0, 0.95, 5.0), 78, rate=0.014, drift=0.05); SSI = shot((-0.6, 1.0, 0.35), (0.35, 1.75, 4.4), 84, rate=0.012, drift=0.05); SUN = shot((0.12, 0.95, 0.15), (0.02, 0.82, 2.9), 66, rate=0.005, drift=0.03)
def greg_zoom(t): s = _res(SGR, t, 26.4); k = sm(seg01(t, 27, LN.end('L20b'))); j = 0.012 * LN.talk('GREG', t) * (t > LN.word('L20b', 'just')); return dict(cam=tuple(lerp3(s['cam'], s['tgt'], 0.26 * k) + V((j * math.sin(t * 70), j * math.cos(t * 81), 0))), tgt=s['tgt'], fov=s['fov'])
_res = C._resolve
CAM = CamPath([(0, 0, SW), (LN.at['L16'] - 0.35, LN.at['L16'] - 0.35, SB), (LN.at['L17'] - 0.3, LN.at['L17'] - 0.3, SG), (LN.word('L17', 'cabbage') + 0.35, LN.word('L17', 'cabbage') + 0.35, SWI), (T_GCU, T_GCU, SGR), (LN.at['L19'] - 0.1, LN.at['L19'] - 0.1, SB), (26.4, 26.4, greg_zoom), (T_PAT, T_PAT, SPAT), (T_SIR, T_SIR, SSI), (LN.at['L22'] - 0.25, LN.at['L22'] - 0.25, SUN), (T_DOWN, T_DOWN, SUN)])
# ======================= render =======================
RND = Renderer(W, H, fog=TR.FOG); STATIC = TR.static(); siren = lambda t: 1.0 if T_SIR <= t < T_LOOK else 0.0
def door_leaf(t):
    """the old wooden door swings open right in front of the lens (0 - 1.1 s)"""
    if t > 1.3: return []
    a = 1.75 * sm(seg01(t, 0.25, 1.15)); h = V((-0.75, 0, 0.62)); R = hd.Ry(-a); Q = []
    for i in range(5): Q += tag(hd.bx(h + R @ V((0.17 + 0.34 * i, 1.7, 0)), R, (0.165, 1.75, 0.04), (112, 72, 46) if i % 2 else (98, 62, 40)), 'wood')
    for y in (0.9, 2.5): Q += tag(hd.bx(h + R @ V((0.85, y, -0.05)), R, (0.85, 0.08, 0.02), (70, 66, 70)), 'metal')
    return Q
def render3d(t):
    if T_LOOK <= t < T_DOWN: fr = grate_view(t); fr.D = []; fr.H = [('knight', np.asarray(fr.KP['_head'], float), 0.17)] if '_head' in fr.KP else []; fr.BP = None; return fr
    sh = CAM(t); iq, D, H_ = items(t); bq, BP = bob_faces(t); oq, bd = BOSS.faces(t); layers = [STATIC, TR.dynamic(t, siren(t)), iq, bq, oq, door_leaf(t)]
    L = TR.lights(t, siren(t)) + [((sh['cam'][0], sh['cam'][1] + 0.9, sh['cam'][2] + 0.2), (255, 226, 200), 0.6)]; fr = Frame3D(RND, sh, layers, L, fog=TR.FOG_RANGE, ambient=TR.AMBIENT); fr.D = D; fr.BP = BP; fr.H = H_ + [('bob', np.asarray(BP['_head'], float), 0.17), ('boss', bd['headc'], 0.5)]; return fr
def ui(t, fr):
    cv = Canvas()
    if T_SIR + 0.25 <= t < LN.at['L22'] - 0.35 and (t * 2.6) % 1.0 < 0.78: panel(cv, 143, 14, [('ALERT: PLAYER RE-ENTERED CHUNK!', (255, 236, 220), 2)], w=font.width('ALERT: PLAYER RE-ENTERED CHUNK!', 2) + 24, border=(255, 90, 70), bg=((130, 20, 20), (60, 8, 12)))
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    if fr.D:
        arr = draw_decals(arr, fr, TR.DECALS)
        for cr, k in fr.D: n_ = np.cross(cr[2] - cr[1], cr[0] - cr[1]); arr = decal(arr, fr, cr, name_tag_tex(NAMES[k]), light=True, kmin=0.7)
    arr = ui(t, fr).apply(arr)
    if T_TP <= t < T_TP + 0.25: arr = fx.flash(arr, t, T_TP, 0.25, (150, 210, 255), 0.6)
    if t < 0.3: arr = fade(arr, 1 - seg01(t, 0, 0.3))
    if t > DUR - 0.3: arr = fade(arr, sm(seg01(t, DUR - 0.3, DUR - 0.04)))
    return arr
def qa_frame(t):
    fr = render3d(t); near = [('knight', knight_q(KNG.P(t)))] if fr.BP is None else [('items', items(t)[0]), ('bob', bob_faces(t)[0])]; return fr, dict(heads=fr.H, boxes=ui(t, fr).boxes, near=near, near_min=0.4)
# ======================= audio =======================
def build_audio(path):
    m = Aud(DUR, 9); m.room(0.009, seed=12, hum=0.0008); m.creak(0.25, 0.95, 0.075, 260, 3); m.thud(1.15, 80, 0.12, 0.3)
    Bb = [[53, 60, 65, 69], [50, 57, 62, 65], [46, 58, 62, 65], [48, 58, 64, 67]]
    m.song(0.9, T_SIR - 0.3, 78, Bb, [69, None, None, 72, 74, None, 72, None, 69, None, 65, None, None, None, 67, 65, 62, None, None, 65, 70, None, 69, None, 67, None, None, None, 64, None, None, None], 0.026, 'bell')
    m.nb(LN.word('L17', 'cabbage') + 0.42, 0.32, 300, 1500, 0.05, 31, shape=1); [m.creak(HI + 1.2 + 0.2 * i, 0.12, 0.02, 500 + 60 * i, i) for i in range(3)]
    for i in range(26): m.clink(T_GCU + 0.2 + i * 0.075, 0.012, i, 2500)                      # Greg's glass rattles on the metal chair
    for i in range(18): m.clink(27.0 + i * 0.46, 0.022, 40 + i, 2100)
    for i in range(9): m.thud(T_PAT + 0.75 + i * 0.714, 260, 0.05, 0.1, i); m.clink(T_PAT + 0.75 + i * 0.714, 0.02, 70 + i, 1900)      # pat, pat
    m.nb(39.15, 0.4, 250, 900, 0.03, 77, shape=1)
    for i in range(6):
        t0 = T_SIR + i * 1.05
        if t0 < T_LOOK - 0.3: m.note(t0, 74, 0.45, 0.075, 'horn', 'fx'); m.note(t0 + 0.5, 69, 0.45, 0.075, 'horn', 'fx')
    for k, d in DLY.items():
        for j in range(4): m.thud(T_HOP + d + 0.425 * (j + 1), 180 + 40 * hsh(j, len(k)), 0.07, 0.12, j); m.clink(T_HOP + d + 0.425 * (j + 1), 0.02, j * 7, 1500 + 700 * hsh(j, len(k) + 3))
    for j, n_ in enumerate((60, 64, 67, 72, 76, 79)): m.note(44.0 + j * 0.42, n_, 1.6, 0.035, 'bell')
    m.steps(KNG, T_LOOK - 0.2, 49, 0.09, 3, 160, 1900); m.coin(T_PICK, 0.09); m.pad(T_LOOK, T_TP, [60, 67, 72, 76], 0.05)
    m.sparkle(T_TP, 18, 0.6, 0.05, 8, 90); m.whoosh(T_TP, 0.8, 0.12, 5, 200, 2600); m.boom(T_TP + 0.05, 0.16)
    m.note(57.9, 57, 1.2, 0.04, 'reed'); m.note(57.9, 45, 1.2, 0.04, 'bass'); m.note(58.3, 53, 1.0, 0.04, 'reed')
    m.mus[int((T_TP + 0.9) * SR):int(55.6 * SR)] = 0.0; return m.save_raw(path)
if __name__ == '__main__': run(sys.modules[__name__], 'uls3')
