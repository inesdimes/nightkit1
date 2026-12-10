"""DUNGEON NIGHT SHIFT - ACT 2: THE BREAKROOM (16:9, ~65 s). Set: scenes/backstage_breakroom.
Bob and the Final Boss walk straight through the STAFF ONLY - NO COLLISION stone wall (whoosh, shimmer); DAYS SINCE A POT SURVIVED: 0.
05_breakroom_intro: the boss sits on the comically small plastic chair (it bows), ice pack on the lower back, a sip from PHASE 3 SURVIVOR.
Dialog: "He paused mid-fight and ate fourteen wheels of cheese. Fourteen." 06_cheese_wheels: the breakroom TV replays it (the knight
eats 14 wheels off a tower of cheese, HP 1 -> 100). 07_steve_skeleton: Skeleton Steve tapes his ribs back on; one falls; he calmly picks it up.
Run (repo root): TEST=3,9,15,24,33,50,60 python examples/dns_act2.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.backstage_breakroom as BR
import scenes.obsidian_lava_bridge as LB
from assets.ice_pack import ice_pack
from assets.coffee_mug_boss import mug, label_corners as mug_label
from assets.skeleton_steve import steve, steve_rig, loose_rib, tape_roll, tape_strip, rib_points, RIBS
from assets.night_shift_props import cheese_wheel
from assets.goblin_clipboard import HAT_Y

TL = Timeline('act2_breakroom'); DUR, N = TL.DUR, TL.N
E0, E1 = TL['through_the_wall']; I0, I1 = TL['05_breakroom_intro']; L0, L1 = TL['boss_cheese_line']; C0_, C1_ = TL['06_cheese_wheels']; S0_, S1_ = TL['07_steve_skeleton']
DLG = TL.dialogs()
def it(u): return TL.at('05_breakroom_intro', u)
def ch(u): return TL.at('06_cheese_wheels', u)
def st(u): return TL.at('07_steve_skeleton', u)
A_ = body.arm

# ======================= the boss: through the wall, to the tiny chair, ice pack, mug =======================
BX_IN = -0.7; CHR = BR.CHAIR_C; SIT = 0.98
B_PATH = [(2.2, (BX_IN, -1.8)), (5.2, (BX_IN, 1.6)), (it(0.0) + 0.2, (BX_IN, 1.6)), (it(0.2), (CHR[0], CHR[2]))]
T_TURN = (it(0.17), it(0.25)); T_SIT = (it(0.24), it(0.33))
MUG_AT = np.array([0.42, BR.TABLE_H, 3.72]); PACK_AT = np.array([0.5, BR.TABLE_H + 0.05, 4.32])
T_PACK = (it(0.4), it(0.48), it(0.56)); T_MUG = (it(0.6), it(0.68), it(0.76), it(0.86), it(0.95))      # grab, to the mouth, sip, down
STRIDE_B = 0.94
def boss_path(t):
    p = B_PATH; dist = 0.0
    if t <= p[0][0]: return p[0][1], 0.0, False
    for (ta, a), (tb, b) in zip(p, p[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if t < tb:
            u = seg01(t, ta, tb); return (lerp(a[0], b[0], u), lerp(a[1], b[1], u)), dist + L * u, L > 1e-3
        dist += L
    return p[-1][1], dist, False
def bstate(t):
    (x, z), dist, mv = boss_path(t)
    yaw = 0.0 if t < B_PATH[2][0] else ang_to((BX_IN, 0, 1.6), (CHR[0], 0, CHR[2]))
    yaw = angl(yaw, PI / 2, sm(seg01(t, *T_TURN)))
    sit = SIT * sm(seg01(t, *T_SIT)); walk = dist * PI / STRIDE_B if mv else (dist * PI / STRIDE_B if t < T_SIT[0] else 0.0)
    walk = walk * (1 - sm(seg01(t, T_TURN[0], T_SIT[0])))
    d = dict(base=(x, 0.0, z), yaw=yaw, rh=None, lh=None, lean=0.0, head=0.0, walk=walk, sit=sit, sword='back')
    if t < T_SIT[0]:
        lw = 0.12 * math.sin(walk); d['lean'] = 0.06 + 0.02 * math.sin(2 * walk)
        d['lh'] = (-0.62, 1.95 + 0.04 * math.sin(walk), -0.6); d['rh'] = (0.92, 1.55, 0.2 + lw)           # walks with a hand on his back
        if t < 5.6: d['lean'] = 0.25 * (1 - sm(seg01(t, 4.4, 5.6))) + 0.06                                   # ducks through the wall
        return d
    k = sm(seg01(t, *T_SIT)); knee_r, knee_l = (0.52, 1.78, 0.62), (-0.52, 1.78, 0.62)
    d['rh'] = lerp3((0.92, 1.55, 0.2), knee_r, k); d['lh'] = lerp3((-0.62, 1.95, -0.6), knee_l, k); d['lean'] = 0.1 * k
    base = d['base']
    # the ice pack: left hand to the table, then to the lower back (stays)
    g, up, back_ = T_PACK; a = sm(seg01(t, g - 0.6, g)); b = sm(seg01(t, up, back_))
    pk = boss_local(base, d['yaw'], PACK_AT + np.array([0, 0.08, 0]), sit)
    d['lh'] = lerp3(lerp3(d['lh'], pk, a), (-0.55, 1.95, -0.58), b)
    if t >= back_: d['lean'] = 0.1 - 0.12 * sm(seg01(t, back_, back_ + 0.5)) + 0.08 * sm(seg01(t, back_ + 0.6, back_ + 1.6))   # 'ahh' arch, then slumps
    # the mug: right hand to the table, up to the visor, sip, down to the knee
    g1, g2, g3, g4, g5 = T_MUG; mk = boss_local(base, d['yaw'], MUG_AT + np.array([0, 0.18, 0]), sit)
    r = lerp3(d['rh'], mk, sm(seg01(t, g1 - 0.6, g1))); r = lerp3(r, (0.12, 2.95, 0.62), sm(seg01(t, g2, g3))); r = lerp3(r, (0.55, 1.98, 0.7), sm(seg01(t, g4, g5)))
    d['rh'] = r
    if g3 <= t < g4: d['lean'] = d['lean'] - 0.08 * sm(seg01(t, g3, g3 + 0.3))
    # looks at Bob / the lens during his line, at the TV during the replay
    hb = -0.55 * sm(seg01(t, L0 - 0.4, L0 + 0.3)) * (1 - sm(seg01(t, C0_ + 0.2, C0_ + 1.0)))
    ht = 0.55 * sm(seg01(t, C0_ + 0.2, C0_ + 1.2)) * (1 - sm(seg01(t, C1_ - 2.0, C1_ - 0.8)))
    d['head'] = hb + ht + 0.05 * math.sin(t * 0.6)
    if t >= C1_ - 1.5: d['head'] += -0.3 * sm(seg01(t, C1_ - 1.5, C1_ - 0.5)) + 0.85 * sm(seg01(t, S0_ + 1.0, S0_ + 2.5))   # then towards Steve's corner
    d['lean'] += 0.015 * math.sin(t * 1.1)
    return d
def boss_faces(t):
    d = bstate(t)
    Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], walk=d['walk'], sword=d['sword'], sit=d['sit'])
    X = {}
    hw_r = boss_world(d['base'], d['yaw'], d['rh'], d['lean'], d['sit']); hw_l = boss_world(d['base'], d['yaw'], d['lh'], d['lean'], d['sit'])
    g, up, back_ = T_PACK
    if t < g: X['pack'] = (PACK_AT, hd.Ry(0.3))
    elif t < back_: X['pack'] = (hw_l + np.array([0, -0.02, 0]), hd.Ry(d['yaw']) @ hd.Rz(0.4))
    else: X['pack'] = (boss_world(d['base'], d['yaw'], (-0.0, 1.98, -0.55), d['lean'], d['sit']), hd.Ry(d['yaw']) @ hd.Rx(PI / 2 - 0.1))
    g1 = T_MUG[0]
    R_mug = hd.Ry(d['yaw'] + PI / 2 + 0.6) if t >= g1 else hd.Ry(-PI / 2 + 0.6)
    if t >= T_MUG[1] and t < T_MUG[3]: R_mug = R_mug @ hd.Rz(0.0) @ hd.Rx(-0.5 * sm(seg01(t, T_MUG[1], T_MUG[2])))
    X['mug'] = (MUG_AT if t < g1 else hw_r + np.array([0, -0.16, 0]), R_mug)
    return Q, d, X
# ======================= Bob =======================
CL = LT.CLIP_L
IDLE_B = dict(r=body.REST, l=CL, face=('deadpan', dict(press=0.6)))
POINT_TV = dict(r=A_(0.3, 0.22, 0.42, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=CL, face=('deadpan', dict(eyesR=0.6, eyesL=0.6)))
WRITE_B = dict(LT.WRITE, l=CL, face=('determined', dict(press=0.9)))
BOB_PATH = [(0.4, (0.7, -1.2)), (2.6, (0.7, 1.6)), (it(0.12), (0.7, 1.6)), (it(0.45), (2.1, 4.6)), (C0_ + 0.2, (2.1, 4.6)), (ch(0.12), (2.6, 5.8)), (S0_ + 1.0, (2.6, 5.8)), (st(0.25), (1.6, 5.4))]
BOB = Actor(LT.BOB, [(-5.0, IDLE_B), (3.0, dict(IDLE_B, head=(0.35, 0.0, 0.0)), dict(blend=0.4)), (it(0.1), IDLE_B, dict(blend=0.3)), (L0 + 0.5, dict(IDLE_B, face=('deadpan', dict(eyesR=0.55, eyesL=0.55, smR=-0.2, smL=-0.2))), dict(blend=0.3)),
                     (ch(0.13), POINT_TV, dict(blend=0.3)), (ch(0.3), IDLE_B, dict(blend=0.3)), (st(0.3), WRITE_B, dict(blend=0.3))],
            BOB_PATH, faces=[(it(0.46), ang_to((2.1, 0, 4.6), tuple(CHR))), (ch(0.12), ang_to((2.6, 0, 5.8), tuple(BR.TV_C))), (st(0.26), ang_to((1.6, 0, 5.4), (-3.45, 0, 7.0)))], seed=3, yaw0=0.0)
def bob_faces(t):
    P = BOB.P(t); Q = goblin_q(LT.BOB, P, hat=HAT_Y); cq = clip_in_hand(P, 'l')
    if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    return Q, P
# ======================= the wall shimmer =======================
def shimmer(Q, t, col=(170, 220, 255)):
    out = []; k = 0
    for q in Q:
        for p in q['p']:
            if abs(p[2]) < 0.09:
                k += 1
                if k % 3: continue
                s = 0.03 + 0.03 * hsh(k, int(t * 24)); c = np.array([p[0], p[1], 0.03])
                out.append(dict(quad([tuple(c + np.array([-s, 0, 0])), tuple(c + np.array([0, s, 0])), tuple(c + np.array([s, 0, 0])), tuple(c + np.array([0, -s, 0]))], col, True), wind=None))
    return out

# ======================= Skeleton Steve =======================
ST_BASE = BR.STEVE_CHAIR; ST_YAW = PI; TABLE_TOP = BR.TABLE_H - 0.02
RIB_TABLE = {'rib_r_mid': (np.array([-3.25, TABLE_TOP + 0.03, 6.3]), hd.Ry(0.4) @ hd.Rx(PI / 2)), 'rib_l_low': (np.array([-3.65, TABLE_TOP + 0.03, 6.25]), hd.Ry(-0.7) @ hd.Rx(PI / 2))}
T_R1 = (st(0.03), st(0.12), st(0.3)); T_R2 = (st(0.34), st(0.42), st(0.6)); T_FALL = (st(0.66), st(0.72)); T_BEND = (st(0.77), st(0.86), st(0.95))
FALL_RIB = 'rib_r_high'; FLOOR_AT = np.array([-3.05, 0.03, 6.75])
def srig(t, rh=None, lh=None, lean=0.08, head_pitch=-0.15, head_yaw=0.0):
    return steve_rig(ST_BASE, ST_YAW, sit=0.43, lean=lean, right_hand=rh, left_hand=lh, head_yaw=head_yaw, head_pitch=head_pitch)
def steve_state(t):
    rig0 = srig(t); off = []; taped = ['rib_l_mid', 'rib_l_high']; held = None
    chest = lambda name: np.mean(rib_points(rig0, name), axis=0)
    rest_r = rig0['hip'] + rig0['chest'] @ np.array([0.27, 0.15, 0.3]); rest_l = rig0['hip'] + rig0['chest'] @ np.array([-0.27, 0.15, 0.3])
    rh, lh = rest_r, rest_l; lean = 0.08 + 0.02 * math.sin(t * 1.3); hp = -0.25; hy = 0.05 * math.sin(t * 0.7)
    # rib 1 (right mid): from the table to the chest, taped
    for name, (a, b, c) in (('rib_r_mid', T_R1), ('rib_l_low', T_R2)):
        p_tab, R_tab = RIB_TABLE[name]
        if t < a: off.append(name); continue
        if t < b:                                                                       # picks it up and holds it in place
            u = sm(seg01(t, a, b)); off.append(name); pos = lerp3(tuple(p_tab), tuple(chest(name)), u); held = (name, np.array(pos), R_tab if u < 0.6 else np.eye(3))
            hand = np.array(pos) + np.array([0, 0.04, 0.03]); rh = lerp3(tuple(rest_r), tuple(hand), sm(seg01(t, a - 0.5, a + 0.2)))
        elif t < c:                                                                     # tapes it: left hand holds the roll, right hand pulls the strip
            u = seg01(t, b, c); cp = chest(name); side = 1 if '_r_' in name else -1
            rh = tuple(cp + rig0['chest'] @ np.array([side * (0.05 + 0.18 * u), 0.02, 0.12])); lh = tuple(cp + rig0['chest'] @ np.array([-side * 0.06, 0.0, 0.14]))
            if u > 0.55: taped.append(name)
        else: taped.append(name)
    # the third rib falls off; he looks down, bends, picks it up, puts it back
    a, b = T_FALL; fall_u = seg01(t, a, b); fall_rib = None
    if t >= a:
        off.append(FALL_RIB); P0 = np.mean(rib_points(rig0, FALL_RIB), axis=0)
        if t < T_BEND[1]:
            if t < b: pos = P0 + (FLOOR_AT - P0) * fall_u ** 2; R = hd.Rz(fall_u * 2.5) @ hd.Rx(fall_u * 1.2)
            else: bnc = 0.04 * abs(math.sin((t - b) * 18)) * math.exp(-(t - b) * 6); pos = FLOOR_AT + np.array([0, bnc, 0]); R = hd.Rz(2.5) @ hd.Rx(1.2 + PI / 2 * sm(seg01(t, b, b + 0.2)))
            fall_rib = (pos, R)
        bend = sm(seg01(t, b + 0.6, T_BEND[0])) * (1 - sm(seg01(t, T_BEND[1], T_BEND[1] + 0.6)))
        lean += 0.7 * bend; hp += -0.5 * sm(seg01(t, a + 0.1, a + 0.5)) * (1 - bend) - 0.2 * bend
        if bend > 0.01: rh = lerp3(tuple(rh), tuple(FLOOR_AT + np.array([0.05, 0.08, 0])), sm(seg01(t, T_BEND[0] - 0.4, T_BEND[0])))
        if t >= T_BEND[1]:
            u = sm(seg01(t, T_BEND[1], T_BEND[2])); rig1 = srig(t, lean=lean); tgt = np.mean(rib_points(rig1, FALL_RIB), axis=0)
            pos = lerp3(tuple(FLOOR_AT + np.array([0, 0.06, 0])), tuple(tgt), u); fall_rib = (np.array(pos), np.eye(3) if u > 0.7 else hd.Rx(PI / 2))
            rh = tuple(np.array(pos) + np.array([0, 0.04, 0.04]))
            if u >= 1.0: fall_rib = None; off.remove(FALL_RIB)
    rig = srig(t, rh=np.asarray(rh, float), lh=np.asarray(lh, float), lean=lean, head_pitch=hp, head_yaw=hy)
    return rig, off, taped, held, fall_rib, (rh, lh)
def steve_faces(t):
    rig, off, taped, held, fall_rib, (rh, lh) = steve_state(t)
    Q = steve(rig, off=off, taped=taped)
    for name, (p, R) in RIB_TABLE.items():
        if name in off and (held is None or held[0] != name) and t < (T_R1[0] if name == 'rib_r_mid' else T_R2[0]): Q += loose_rib(rib_points(rig, name), p, R)
    if held is not None: Q += loose_rib(rib_points(rig, held[0]), held[1], held[2])
    if fall_rib is not None: Q += loose_rib(rib_points(rig, FALL_RIB), fall_rib[0], fall_rib[1])
    tape_held = any(T[1] <= t < T[2] for T in (T_R1, T_R2))
    Q += tape_roll(np.asarray(lh, float) + np.array([0, -0.02, 0.03]), hd.Rx(PI / 2)) if tape_held else tape_roll(np.array([-3.75, TABLE_TOP + 0.05, 6.55]))
    for T, name in ((T_R1, 'rib_r_mid'), (T_R2, 'rib_l_low')):
        if T[1] <= t < T[2]:
            cp = np.mean(rib_points(rig, name), axis=0); Q += tape_strip(np.asarray(lh, float), np.asarray(rh, float), 0.05, out=rig['chest'] @ np.array([0, 0, 1.0]))
    return Q, rig
# ======================= the TV replay: the knight eats 14 cheese wheels =======================
TVW, TVH = 140, 106
RND_TV = Renderer(TVW, TVH, fog=LB.FOG)
TV_STATIC = None
T_EAT0 = ch(0.12); EAT_DT = (ch(0.82) - ch(0.12)) / 14
def wheels_left(t): return max(0, 14 - int(max(0.0, t - T_EAT0) / EAT_DT)) if t >= T_EAT0 else 14
def tv_knight(t):
    P = dict(base=(0.0, 0.0, 6.0), yaw=0.0)
    perf = TV_PERF.at(t); P.update(perf); P['base'] = (0.0, 0.0, 6.0); P['yaw'] = 0.0
    if t >= T_EAT0 and wheels_left(t) > 0:
        ph = ((t - T_EAT0) % EAT_DT) / EAT_DT; top = STACK_C + np.array([0, 0.12 * wheels_left(t) + 0.02, 0])
        mouth = np.array([0.05, 1.62, 6.2])
        tgt = lerp3(tuple(top), tuple(mouth), sm(seg01(ph, 0.15, 0.45)))
        set_hand(KS, P, 'r', tgt, 1.0)
        from nightkit import face as facemod
        P['face'] = facemod.expr('laughing', open=0.6 + 0.4 * abs(math.sin(ph * 12)), jaw=0.6 * abs(math.sin(ph * 12))) if ph > 0.45 else facemod.expr('determined', press=0.6)
    return P
TV_PERF = body.Performer(KS, [(-5.0, dict(r=body.REST, l=body.mirror(body.REST), face='determined'))], seed=2)
STACK_C = np.array([0.55, 0.0, 6.25])
def tv_frame(t):
    global TV_STATIC
    if TV_STATIC is None: TV_STATIC = LB.static()
    P = tv_knight(t); Q = QEA.knight(P); n = wheels_left(t)
    for k in range(n): Q += cheese_wheel(STACK_C + np.array([0.02 * math.sin(k * 1.7), 0.06 + 0.12 * k, 0.02 * math.cos(k * 2.1)]), hd.Ry(k * 0.4), 1.0)
    if t >= T_EAT0 and n > 0:
        ph = ((t - T_EAT0) % EAT_DT) / EAT_DT
        if 0.4 <= ph:
            g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); Q += cheese_wheel(g + np.array([0, 0.03, 0.05]), hd.Rx(1.2), 0.8, bite=min(1.0, (ph - 0.45) * 2))
    sh = shot((0.9, 1.55, 8.4), (0.2, 1.15, 6.0), 62)
    fr = Frame3D(RND_TV, sh, [TV_STATIC, LB.lava(t), LB.braziers(t), Q], LB.lights(t) + [((1.0, 2.5, 8.5), (200, 210, 255), 1.4)], fog=(14, 40), ambient=0.3)
    im = fr.img.copy(); d = ImageDraw.Draw(im)
    hp = 1 + int(99 * (14 - n) / 14); col = (240, 50, 40) if hp < 30 else ((255, 210, 60) if hp < 90 else (80, 230, 90))
    font.text(d, f'HP {hp}/100', 4, 4, col, 1, (0, 0, 0)); font.text(d, f'CHEESE X{n}', TVW - font.width(f'CHEESE X{n}') - 4, 4, (255, 220, 90), 1, (0, 0, 0))
    if int(t * 2) % 2 == 0: d.ellipse([4, TVH - 12, 10, TVH - 6], fill=(230, 30, 30)); font.text(d, 'REPLAY', 13, TVH - 12, (255, 255, 255), 1, (0, 0, 0))
    font.text(d, 'PAUSED', TVW - font.width('PAUSED') - 4, TVH - 12, (255, 255, 255), 1, (0, 0, 0))
    a = np.asarray(im).astype(np.float32); a[::2] *= 0.82; a = a * 1.05 + 10                                   # scanlines + CRT lift
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
TV_ON = (C0_ - 0.4, S0_ + 3.0)

# ======================= camera =======================
SH_WALL = shot((2.3, 2.0, 6.7), (-0.9, 1.95, 0.6), 80, rate=0.008, drift=0.05)
SH_WALL2 = shot((1.2, 2.0, 6.4), (-2.6, 1.85, 1.8), 78, rate=0.008, drift=0.04)
SH_SIT = shot((3.8, 2.2, 1.8), (-1.0, 1.7, 3.9), 74, rate=0.01, drift=0.05)
SH_SIP = shot((2.7, 2.3, 2.3), (-1.3, 2.0, 3.7), 62, rate=0.01, drift=0.03)
SH_TALK = shot((2.9, 1.7, 5.9), (-1.2, 2.0, 3.7), 64, rate=0.008, drift=0.03)
SH_TV = shot((1.35, 3.05, 5.75), (1.35, 3.3, 7.8), 58, rate=0.015, drift=0.015)
SH_BACK = shot((3.0, 2.1, 1.9), (-1.3, 1.9, 3.8), 66, rate=0.008, drift=0.04)
SH_STEVE = shot((-2.1, 1.45, 5.45), (-3.45, 1.0, 7.1), 58, rate=0.012, drift=0.04)
SH_STEVE2 = shot((-1.5, 1.3, 5.4), (-3.3, 0.65, 6.9), 60, rate=0.01, drift=0.03)
CAM = CamPath([(0, 0, SH_WALL), (5.0, 6.8, SH_WALL2), (it(0.05), it(0.22), SH_SIT, dict(arc=0.3)), (it(0.55), it(0.65), SH_SIP), (L0 - 0.3, L0 + 0.5, SH_TALK),
               (C0_ + 0.3, ch(0.1), SH_TV, dict(arc=0.4)), (ch(0.86), C1_ - 0.2, SH_BACK), (S0_ + 0.2, st(0.12), SH_STEVE), (st(0.62), st(0.72), SH_STEVE2), (st(0.9), st(0.99), SH_STEVE)])

# ======================= render =======================
RND = Renderer(W, H, fog=BR.FOG)
STATIC = BR.static()
def lights(t, sh):
    L = BR.lights(t); L.append(((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (220, 225, 240), 0.6))
    if TV_ON[0] <= t < TV_ON[1]: L.append(((BR.TV_C[0], BR.TV_C[1], BR.TV_C[2] - 1.0), (150, 170, 255), 1.0))
    return L
def render3d(t):
    sh = CAM(t); BQ, bd, BX = boss_faces(t); BobQ, BP = bob_faces(t); SQ, srg = steve_faces(t)
    sq = sm(seg01(t, *T_SIT))
    layers = [STATIC, BR.tubes(t), BR.vending(t), BR.back_door(0.0), BR.tiny_chair(squash=0.6 * sq + 0.05 * sq * math.sin(t * 9)),
              ice_pack(BX['pack'][0], BX['pack'][1], 1.0), mug(BX['mug'][0], BX['mug'][1], 1.0, steam_t=t), BQ, BobQ, SQ]
    if t < 6.0: layers.append(shimmer(BQ, t) + shimmer(BobQ, t))
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=(16, 40), ambient=0.22)
    fr.BP, fr.bd, fr.BX, fr.srig = BP, bd, BX, srg
    return fr
SIGN_TEX = text_tex([('STAFF ONLY - NO COLLISION', (20, 16, 10), 2, 9)], (330, 34), bg=(236, 196, 40))
BOARD_TEX = None
def board_tex():
    global BOARD_TEX
    if BOARD_TEX is None:
        im = Image.new('RGBA', (260, 160), (34, 58, 44, 255)); d = ImageDraw.Draw(im)
        for s, y, sc in (('DAYS SINCE A', 18, 2), ('POT SURVIVED:', 42, 2)): font.text(d, s, (260 - font.width(s, sc)) // 2, y, (236, 236, 226), sc, None)
        font.text(d, '0', (260 - font.width('0', 7)) // 2, 76, (255, 255, 250), 7, None)
        for k in range(5): d.line([(20 + k * 6, 135), (24 + k * 6, 125)], fill=(200, 200, 190, 255), width=1)
        BOARD_TEX = im
    return BOARD_TEX
VEND_TEX = text_tex([('MANA COLA', (255, 255, 255), 2, 6)], (130, 26), bg=(20, 30, 110))
EXIT_TEX = text_tex([('EXIT', (230, 255, 230), 2, 6)], (70, 26), bg=(40, 200, 90))
MUG_TEX = text_tex([('PHASE 3', (196, 52, 40), 1, 4), ('SURVIVOR', (196, 52, 40), 1, 14)], (60, 24), bg=(236, 232, 222))
def decals(arr, fr, t):
    arr = decal(arr, fr, BR.SIGN, SIGN_TEX, kmin=0.75); arr = decal(arr, fr, BR.BOARD, board_tex(), kmin=0.7)
    arr = decal(arr, fr, BR.VEND_LOGO, VEND_TEX, light=False); arr = decal(arr, fr, BR.EXIT_SIGN, EXIT_TEX, light=False)
    c, R = fr.BX['mug']; arr = decal(arr, fr, mug_label(c, R, 1.0), MUG_TEX, front=R @ np.array([0, 0, 1.0]), kmin=0.8)
    if TV_ON[0] <= t < TV_ON[1]:
        k = sm(seg01(t, TV_ON[0], TV_ON[0] + 0.3)); arr = decal(arr, fr, BR.TV_SCREEN, tv_frame(t), light=False, alpha=k)
    return arr
def ui(t, fr):
    cv = Canvas()
    for d in DLG: d.draw(cv, t)
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img); arr = decals(arr, fr, t); arr = ui(t, fr).apply(arr)
    arr = fade(arr, max(1 - seg01(t, 0.0, 0.3), seg01(t, DUR - 0.3, DUR)))
    return arr
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); d = fr.bd
    heads = [('bob', np.asarray(fr.BP['_head'], float), 0.14), ('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head'], sit=d['sit']), 0.42), ('steve', fr.srig['head'], 0.14)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('bob', goblin_q(LT.BOB, dict(fr.BP)))], near_min=0.6)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, TL.narr(), seed=5); tt = m.t; rng = np.random.default_rng(8)
    # bed: fluorescent hum (100 Hz buzz + a flicker tick now and then), the vending machine's compressor, room tone
    m.bed += np.sign(np.sin(2 * np.pi * 100 * tt)) * 0.006 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.35 * tt))
    m.bed += m.lowpass_long(rng.normal(0, 1, m.n), 40, 300) * 0.04 + np.sin(2 * np.pi * 50 * tt) * 0.01
    for k in range(int(DUR / 7.3) + 1): m.tick(k * 7.3 + 0.02, 0.03, 2400)
    # music: breakroom muzak (soft electric piano chords), low
    chords = [(60, 64, 67, 71), (57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65)]
    for i, a in enumerate(np.arange(E1, DUR - 1, 2.4)):
        for j, n_ in enumerate(chords[i % 4]): m.tone(a + j * 0.02, n_, 2.3, 0.012, 'sin', dec=1.2, buf='mus')
        m.tone(a, chords[i % 4][0] - 12, 2.2, 0.02, 'tri', dec=1.0, buf='mus')
    # through the wall: two whooshes + a stone shimmer
    for t0, sd in ((1.1, 1), (3.1, 2)): m.whoosh(t0, 0.7, 0.09, sd, 200, 2600); m.nb(t0 + 0.1, 0.6, 3000, 9000, 0.03, 10 + sd)
    # footsteps: boss (heavy thuds) and Bob (patter)
    last = None
    for f in range(int(T_SIT[0] * 48)):
        t0 = f / 48; _, dist, mv = boss_path(t0)
        s_ = int(dist / STRIDE_B)
        if last is not None and s_ != last: m.thud(t0, 55, 0.18, 0.4); m.clank(t0 + 0.01, 0.02, f, 0.7)
        last = s_
    last = None
    for f in range(int(DUR * 48)):
        t0 = f / 48; _, _, ph, ww = BOB.walk.state(t0)
        if ph is None or ww < 0.3: last = None; continue
        s_ = int(ph / PI)
        if last is not None and s_ != last: m.nb(t0, 0.05, 300, 2500, 0.03, 4000 + f, shape=1)
        last = s_
    # the tiny chair: a long plastic creak as he sits + small creaks while he shifts
    m.creak(T_SIT[0] + 0.1, 1.1, 0.07, 520, 41); m.thud(T_SIT[1] - 0.05, 90, 0.12, 0.3)
    for k in range(6): m.creak(T_SIT[1] + 2.5 + k * 6.3, 0.35, 0.02, 600 + 40 * k, 50 + k)
    # ice pack: crinkle + the 'ahh' (a soft breath), the mug: ceramic clink + slurp
    m.nb(T_PACK[0], 0.3, 1500, 8000, 0.04, 61); m.nb(T_PACK[2] - 0.05, 0.25, 800, 5000, 0.04, 62); m.nb(T_PACK[2] + 0.1, 0.9, 300, 1800, 0.035, 63)
    m.clink(T_MUG[0], 0.05, 64, f=1400); m.nb(T_MUG[2], 0.6, 500, 4000, 0.03, 65, shape=1); m.clink(T_MUG[4], 0.04, 66, f=1300)
    for dl in DLG: m.dialog(dl, m=69, v=0.05)
    # the TV: power-on pop + CRT whine, the replay's tinny munching (one per wheel) and an 8-bit HP-up blip
    m.tone(TV_ON[0], 40, 0.15, 0.06, 'sq', dec=20); m.put('fx', np.sin(2 * np.pi * 15600 * m.T(TV_ON[1] - TV_ON[0])) * 0.004, TV_ON[0], 1.0)
    for k in range(14):
        t0 = T_EAT0 + k * EAT_DT + 0.5 * EAT_DT; m.crunch(t0, 0.09, 70 + k, k=6); m.crunch(t0 + 0.15, 0.06, 90 + k, k=4); m.tone(t0 + 0.2, 84 + (k % 3) * 2, 0.06, 0.02, 'sq', dec=30, buf='ui')
    m.menu_ok(T_EAT0 + 14 * EAT_DT, 0.05)
    # Steve: tape rips (zzzrt), the rib clatter, the calm pick-up
    for T in (T_R1, T_R2):
        d = T[2] - T[1]; x = m.T(d); m.put('fx', m.bp(m.noise(d, int(T[1] * 10)), 1500, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * x))) * np.sin(np.pi * x / d) ** 0.5, T[1], 0.05)
        m.clink(T[0] + 0.05, 0.03, int(T[0] * 7), f=900)
    a, b = T_FALL
    for k in range(4): m.clink(b + k * 0.11, 0.06 * (0.7 ** k), 200 + k, f=700 + 150 * k)
    m.nb(b, 0.08, 300, 3000, 0.05, 210)
    m.clink(T_BEND[1] - 0.05, 0.03, 220, f=800)
    return m.save(path)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dns2')
