"""DUNGEON NIGHT SHIFT - ACT 1: THE RESET CREW (16:9, ~55 s). Set: scenes/obsidian_lava_bridge + staff wall (door open).
Goblin Bob (yellow hard hat, clipboard) and two workers walk out of the staff door. Bob looks up at the knight frozen mid-jump:
"Left himself mid-jump. Classic. Sweep the pots, boys." Narrator slots: 02_meet_bob (Bob ticks the list; one worker sweeps the bridge,
the other scrubs the slam scorch), 03_pots_and_crates (pots glued shard by shard and lined up, the crate hammered back together),
04_wall_chicken (a steaming roast chicken is bricked into the wall niche; Bob shows the clipboard and shrugs).
The boss rests on the dais step in the background (back pain). The frozen knight + the planted sword stay exactly as act 0 left them.
Run (repo root): TEST=2,6,15,30,45,53 python examples/dns_act1.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.obsidian_lava_bridge as LB
import dns_act0 as A0
from assets.clay_pot import clay_pot, pot_shards
from assets.wall_chicken import roast_chicken, steam, brick, trowel
from assets.night_shift_props import broom, hammer, plank
from assets.goblin_clipboard import HAT_Y, HAT_W

TL = Timeline('act1_reset_crew'); DUR, N = TL.DUR, TL.N
S0, S1 = TL['bob_arrives']; M0, M1 = TL['02_meet_bob']; P0_, P1_ = TL['03_pots_and_crates']; W0, W1 = TL['04_wall_chicken']
DLG = TL.dialogs(); D0 = DLG[0]
def mt(u): return TL.at('02_meet_bob', u)
def pt(u): return TL.at('03_pots_and_crates', u)
def ct(u): return TL.at('04_wall_chicken', u)
A_ = body.arm
DOOR = (LB.SW_X1 - 0.6, 12.4)                      # just inside the doorway
# ======================= the frozen knight + the planted sword (act 0's last state) =======================
KN_Q = None
def knight_frozen():
    global KN_Q
    if KN_Q is None: KN_Q, _ = A0.knight_faces(A0.T_FREEZE + 1.0)
    return KN_Q
SWORD_Q = A0.planted_sword()
SCORCH = np.array([-0.55, 0.0, 8.3])
# ======================= the boss: resting on the dais step =======================
BOSS_B = (0.4, 0.0, 15.75); BOSS_SIT = 1.02
def bstate(t):
    rub = 0.5 + 0.5 * math.sin(t * 2 * PI * 0.25)
    rh = (0.62, 1.9 + 0.06 * math.sin(t * 2 * PI * 1.2), -0.55 + 0.05 * math.cos(t * 2 * PI * 1.2))
    lh = (-0.75, 1.55, 0.85)                                        # the left forearm rests on the knee
    lean = 0.16 + 0.05 * math.sin(t * 0.7); head = 0.45 * math.sin(t * 0.33) + 0.25
    if W0 - 1.0 <= t: head = lerp(head, -0.75, sm(seg01(t, W0 - 1.0, W0 + 0.5)))     # watches the chicken go into the wall
    return dict(base=BOSS_B, yaw=PI + 0.25, rh=rh, lh=lh, lean=lean, head=head)
def boss_faces(t):
    d = bstate(t); return boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], sword=None, sit=BOSS_SIT), d

# ======================= Goblin Bob =======================
CL = LT.CLIP_L
IDLE_B = dict(r=body.REST, l=CL, face=('deadpan', dict(press=0.6)))
LOOKUP = dict(IDLE_B, head=(0.0, -0.5, 0.0), lean=-0.06, face=('deadpan', dict(eyesR=0.7, eyesL=0.7, look=(0.0, 0.7))))
SHAKE = dict(LOOKUP, head=(0.0, -0.3, 0.0), face=('deadpan', dict(eyesR=0.55, eyesL=0.55, smR=-0.3, smL=-0.3)), osc=[('head', 0, 0.3, 1.6)])
TALK_B = dict(r=A_(0.26, 0.0, 0.32, palm=(0, 0.3, 1), pole=(1, -0.8, -0.3), fingers='open'), l=CL, head=(0.0, -0.15, 0.0), face=('deadpan', dict(open=0.3)))
WRITE_B = dict(LT.WRITE, l=CL, face=('determined', dict(press=0.9)))
POINT_B = dict(r=A_(0.3, 0.1, 0.42, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=CL, face='determined')
SHOW_B = dict(r=body.REST, l=dict(hc=(-0.05, 0.02, 0.34), palm_c=(0.2, 0.0, 1.0), pole_c=(-1, -0.6, -0.2), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
              head=(0.15, 0.05, 0.1), face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
SHRUG_B = dict(body.GESTURES['shrug'], l=dict(CL, shrug=(0.05, 0.0)), r=body.arm(0.3, -0.24, 0.24, palm=(0.25, 1, 0.15), pole=(1, -1, -0.5), fingers='open', shrug=(0.055, 0.0)))
BOB_PATH = [(0.0, DOOR), (2.4, (-1.35, 10.1)), (mt(0.35), (-1.35, 10.1)), (mt(0.6), (-0.9, 7.6)), (ct(0.05), (-0.9, 7.6)), (ct(0.45), (-1.85, 9.95))]
BOB = Actor(LT.BOB, [(-5.0, IDLE_B), (2.3, LOOKUP, dict(blend=0.35)), (D0.t0 - 0.2, SHAKE, dict(blend=0.3)), (D0.t0 + 1.4, TALK_B, dict(blend=0.3)),
                     (D0.t0 + 3.2, POINT_B, dict(blend=0.25)), (D0.t1 - 0.3, IDLE_B, dict(blend=0.35)), (mt(0.05), WRITE_B, dict(blend=0.3)),
                     (mt(0.32), IDLE_B, dict(blend=0.3)), (mt(0.62), LOOKUP, dict(blend=0.4)), (mt(0.8), WRITE_B, dict(blend=0.3)), (pt(0.3), IDLE_B, dict(blend=0.3)),
                     (pt(0.55), WRITE_B, dict(blend=0.3)), (ct(0.0), IDLE_B, dict(blend=0.3)), (ct(0.76), SHOW_B, dict(blend=0.35)), (ct(0.88), SHRUG_B, dict(blend=0.3))],
            BOB_PATH, faces=[(2.4, ang_to((-1.35, 0, 10.1), (-0.2, 0, 8.95))), (mt(0.6), ang_to((-0.9, 0, 7.6), (0.6, 0, 6.2))), (ct(0.45), ang_to((-1.85, 0, 9.95), (-3.0, 0, 10.76))), (ct(0.75), ang_to((-1.85, 0, 9.95), (0.2, 0, 12.4)))], seed=3)
def bob_faces(t):
    P = BOB.P(t)
    if T_WRITE(t): P['rfingers'] = body.hands.pose('fist')
    Q = goblin_q(LT.BOB, P, hat=HAT_Y); cq = clip_in_hand(P, 'l')
    if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    if T_WRITE(t):
        g = grip_pt(P, 'r', 0.05, 0.0); Q += LT.hd.limb(tuple(g), tuple(g + P['_RW'] @ np.array([0.02, -0.04, 0.09])), 0.008, 0.004, (240, 200, 60), n=5, m=1)
    return Q, P
def T_WRITE(t): return (mt(0.05) <= t < mt(0.32)) or (mt(0.8) <= t < pt(0.3)) or (pt(0.55) <= t < ct(0.0))

# ======================= worker 1 (white hat): broom, then the pots, then the wall chicken =======================
SWEEP = dict(r=A_(0.16, -0.22, 0.33, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist'), l=body.mirror(A_(-0.02, 0.02, 0.3, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist')),
             lean=0.22, face=('determined', dict(press=0.7)), osc=[('rhc', 0, 0.09, 1.4), ('lhc', 0, 0.05, 1.4), ('twist', None, 0.15, 1.4)])
KNEEL_W = dict(body.GESTURES['kneel'], r=A_(0.12, -0.3, 0.36, palm=(-0.4, -0.6, 0.6), fingers='relaxed'), l=body.mirror(A_(0.12, -0.32, 0.34, palm=(-0.4, -0.6, 0.6), fingers='relaxed')),
               face=('determined', dict(press=0.9, look=(0.0, -0.6))), head=(0.0, 0.45, 0.0))
CARRY = dict(r=A_(0.13, -0.16, 0.34, palm=(-1, 0.3, 0.1), pole=(1, -0.6, -0.4), fingers='relaxed'), l=body.mirror(A_(0.13, -0.16, 0.34, palm=(-1, 0.3, 0.1), pole=(1, -0.6, -0.4), fingers='relaxed')),
             face=('proud', dict(eyesR=0.8, eyesL=0.8)), head=(0.0, 0.15, 0.0))
REACH = dict(CARRY, r=A_(0.12, 0.14, 0.42, palm=(-1, 0.3, 0.1), pole=(1, -0.6, -0.4), fingers='relaxed'), l=body.mirror(A_(0.12, 0.14, 0.42, palm=(-1, 0.3, 0.1), pole=(1, -0.6, -0.4), fingers='relaxed')),
             lean=0.12, face=('determined', dict(press=0.8)))
TROWEL = dict(r=A_(0.12, 0.1, 0.44, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='fist'), l=body.REST, lean=0.1, face=('determined', dict(press=0.9)),
              osc=[('rhc', 0, 0.08, 1.8), ('rhc', 1, 0.05, 3.6)])
POTS = [np.array([1.45, 0.0, 5.0]), np.array([1.45, 0.0, 5.6]), np.array([1.45, 0.0, 6.2])]      # the finished row on the right curb
W1_KNEEL = (0.95, 7.45)
GLUE_AT = np.array([0.68, 0.0, 6.70])                                                           # 11 Dec: 0.8 m in front of his knees (the pot grew inside him)
GLUE_AWAY = nz(np.array([GLUE_AT[0] - W1_KNEEL[0], 0.0, GLUE_AT[2] - W1_KNEEL[1]]))
GLUE = [(pt(0.04), pt(0.36)), (pt(0.42), pt(0.64)), (pt(0.69), pt(0.86))]                     # faster each time
W1_PATH = [(0.0, (DOOR[0] - 0.4, 12.6)), (1.2, (DOOR[0] - 0.4, 12.6)), (3.6, (-0.4, 11.0)), (S1 + 0.6, (-0.4, 11.0)), (mt(0.9), (0.6, 6.6)), (pt(0.0), W1_KNEEL),
           (ct(0.02), W1_KNEEL), (ct(0.2), (DOOR[0] + 0.1, 12.6)), (ct(0.26), (DOOR[0] - 0.5, 12.6)), (ct(0.32), (DOOR[0] + 0.25, 12.2)), (ct(0.42), (-2.45, LB.NICHE_C[2]))]
W1 = Actor(LT.G1, [(-5.0, 'idle', dict(face='neutral')), (S1 + 0.4, SWEEP, dict(blend=0.4)), (mt(0.95), 'idle', dict(blend=0.3)), (pt(0.0), KNEEL_W, dict(blend=0.5)),
                   (ct(0.02), 'idle', dict(blend=0.4)), (ct(0.27), CARRY, dict(blend=0.3)), (ct(0.43), REACH, dict(blend=0.35)), (ct(0.52), 'idle', dict(blend=0.3)),
                   (ct(0.56), REACH, dict(blend=0.25)), (ct(0.74), TROWEL, dict(blend=0.3)), (ct(0.86), 'proud', dict(blend=0.4))],
           W1_PATH, faces=[(3.6, ang_to((-0.4, 0, 11.0), (-0.2, 0, 8.95))), (pt(0.0), ang_to((0.95, 0, 7.45), (0.75, 0, 6.9))), (ct(0.42), -PI / 2)], seed=5, stride=0.2)
CHICK_C = LB.NICHE_C + np.array([-0.2, -0.13, 0.0])
def chicken_pos(t, P):
    """None | ('hands', None) | ('niche', None)"""
    if t < ct(0.26): return None
    if t < ct(0.49): return 'hands'
    return 'niche'
BRICKS = [(LB.NICHE_C + np.array([0.06, -0.13 + 0.1 * (k // 2), -0.135 + 0.27 * (k % 2)])) for k in range(4)]
T_BRICK = [ct(0.56 + 0.045 * k) for k in range(4)]
def worker1_faces(t):
    P = W1.P(t); X = {}
    # sweeping: the broom between the hands, its head on the floor in front
    if S1 + 0.4 <= t < mt(0.95):
        pass
    # gluing: both hands go to the pot being glued
    for a, b in GLUE:
        if a - 0.3 <= t < b + 0.2:
            w = sm(seg01(t, a - 0.3, a)) * (1 - sm(seg01(t, b, b + 0.2))); j = 0.05 * math.sin(t * 9)
            set_hand(LT.G1, P, 'r', GLUE_AT + np.array([0.1, 0.32 + j, 0.05]), w); set_hand(LT.G1, P, 'l', GLUE_AT + np.array([-0.1, 0.25 - j, 0.08]), w)
    # the chicken: carried, then pushed into the niche
    cp = chicken_pos(t, P)
    if cp == 'hands' and t >= ct(0.43):
        u = sm(seg01(t, ct(0.43), ct(0.49))); tgt = lerp3(tuple(hand_w(LT.G1, P, 'r')), tuple(CHICK_C + np.array([0.18, 0.05, 0.0])), u)
        set_hand(LT.G1, P, 'r', np.array(tgt) + np.array([0, 0, -0.1]), 1.0); set_hand(LT.G1, P, 'l', np.array(tgt) + np.array([0, 0, 0.1]), 1.0)
    for k, tb in enumerate(T_BRICK):                                                   # lays the 4 bricks (right hand)
        if tb - 0.35 <= t < tb + 0.15:
            w = sm(seg01(t, tb - 0.35, tb - 0.1)) * (1 - sm(seg01(t, tb, tb + 0.15))); set_hand(LT.G1, P, 'r', BRICKS[k] + np.array([0.16, 0.0, 0.0]), w)
    Q = goblin_q(LT.G1, P, hat=HAT_W)
    if S1 + 0.4 <= t < mt(0.95):
        ga = grip_pt(P, 'l', 0.04, 0.0); gb = grip_pt(P, 'r', 0.04, 0.0); d = nz(gb - ga)
        Q += broom(ga, d, (0, 1.0, 0), L=max(0.6, (ga[1] - 0.12) / max(0.2, -d[1])))
    if cp == 'hands':
        c = (grip_pt(P, 'r', 0.04, 0.0) + grip_pt(P, 'l', 0.04, 0.0)) / 2 + np.array([0, 0.06, 0])
        Q += roast_chicken(c, hd.Ry(P['yaw']) @ hd.Ry(PI / 2), 0.75); X['steam'] = c
    if ct(0.74) <= t < ct(0.86):
        g = grip_pt(P, 'r', 0.04, 0.0); Q += trowel(g, P['_RW'] @ np.array([0, 0.2, 1.0]), P['_RW'] @ np.array([0, 1.0, 0]))
    return Q, P, X

# ======================= worker 2 (white hat): scrubs the scorch, then hammers the crate back together =======================
SCRUB = dict(KNEEL_W, r=A_(0.1, -0.38, 0.38, palm=(0, -1, 0.2), fingers='open'), osc=[('rhc', 0, 0.07, 2.4), ('rhc', 2, 0.05, 2.4)])
HAMMER_G = dict(r=A_(0.2, 0.05, 0.36, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist'), l=body.mirror(A_(0.14, -0.25, 0.32, fingers='relaxed')), lean=0.28, crouch=0.12,
                face=('determined', dict(press=1.0)), head=(0.0, 0.3, 0.0))
CRATE_C = np.array([-1.0, 0.0, 5.2]); W2_AT = (-1.0, 6.05)
W2_PATH = [(0.0, (DOOR[0] - 0.9, 12.2)), (2.0, (DOOR[0] - 0.9, 12.2)), (4.6, (-1.9 + 0.75, 10.6)), (mt(0.2), (-1.15, 10.6)), (mt(0.38), (-0.5, 7.7)), (mt(0.96), (-0.5, 7.7)),
           (pt(0.03), W2_AT)]
W2 = Actor(LT.G2, [(-5.0, 'idle', dict(face='neutral')), (4.7, 'shrug', dict(blend=0.4)), (S1 - 1.0, 'idle', dict(blend=0.4)), (mt(0.38), SCRUB, dict(blend=0.5)),
                   (mt(0.96), 'idle', dict(blend=0.4)), (pt(0.05), HAMMER_G, dict(blend=0.35)), (ct(0.5), 'idle', dict(blend=0.4)), (ct(0.6), 'proud', dict(blend=0.4))],
           W2_PATH, faces=[(4.6, ang_to((-1.15, 0, 10.6), (-0.2, 0, 8.95))), (mt(0.38), ang_to((-0.5, 0, 7.7), tuple(SCORCH))), (pt(0.03), PI)], seed=8, stride=0.2)
PLANKS = []                                                                                     # the crate: base + posts fixed, 8 side planks hammered on
for i in range(2):
    for sd in (-1, 1): PLANKS.append((np.array([0.0, 0.12 + 0.2 * i, sd * 0.3]), np.eye(3), 0.95))
    for sd in (-1, 1): PLANKS.append((np.array([sd * 0.47, 0.12 + 0.2 * i, 0.0]), hd.Ry(PI / 2), 0.62))
for i in range(2):
    PLANKS.append((np.array([0.0, 0.36 + 0.0 * i, -0.15 + 0.3 * i]), hd.Rx(PI / 2) @ np.eye(3), 0.95))
T_HIT = [pt(0.08 + 0.085 * k) for k in range(len(PLANKS))]
def plank_scatter(i):
    r = np.random.default_rng(40 + i); a = r.uniform(0, 2 * PI); d = r.uniform(0.6, 1.3)
    return np.array([math.sin(a) * d, 0.03, math.cos(a) * d * 0.6 + 0.2]), hd.Ry(r.uniform(0, 2 * PI)) @ hd.Rz(PI / 2) @ hd.Rx(PI / 2)
def crate_faces(t):
    Q = tag(hd.bx(CRATE_C + np.array([0, 0.03, 0]), np.eye(3), (0.48, 0.03, 0.31), (150, 102, 60)), 'wood')
    for x in (-0.45, 0.45):
        for z in (-0.28, 0.28): Q += tag(hd.bx(CRATE_C + np.array([x, 0.22, z]), np.eye(3), (0.03, 0.22, 0.03), (128, 86, 50)), 'wood')
    for i, (p, R, L) in enumerate(PLANKS):
        th = T_HIT[i]; u = sm(seg01(t, th - 0.45, th)); p0, R0 = plank_scatter(i)
        pos = CRATE_C + p0 * (1 - u) + p * u + np.array([0, 0.35 * math.sin(PI * u), 0]); RR = R0 if u < 0.5 else R
        Q += plank(pos, RR, L, ((150, 102, 60), (128, 86, 50), (168, 118, 72))[i % 3])
    return Q
def worker2_faces(t):
    P = W2.P(t)
    if pt(0.05) <= t < ct(0.5):                                                        # each hammer hit: up and down onto the plank
        k = min(len(T_HIT) - 1, max(0, int((t - pt(0.05)) / (T_HIT[1] - T_HIT[0])))); th = T_HIT[k]; ph = (t - th) / (T_HIT[1] - T_HIT[0])
        up = 0.5 + 0.5 * math.cos(2 * PI * ph); tgt = CRATE_C + PLANKS[k][0] + np.array([0.15, 0.1 + 0.32 * up, 0.25])
        set_hand(LT.G2, P, 'r', tgt, sm(seg01(t, pt(0.05), pt(0.08))) * (1 - sm(seg01(t, ct(0.45), ct(0.5)))))
    Q = goblin_q(LT.G2, P, hat=HAT_W)
    if pt(0.05) <= t < ct(0.5):
        g = grip_pt(P, 'r', 0.04, 0.0); hq, _ = hammer(g, P['_rdir'] * 0.3 + np.array([0, 0.9, 0]) if False else nz(P['_rdir'] + np.array([0, 0.6, 0])), (0, 0, -1.0)); Q += hq
    if mt(0.4) <= t < mt(0.96):                                                          # the rag
        g = grip_pt(P, 'r', 0.05, 0.0); Q += tag(hd.bx(g + np.array([0, -0.03, 0]), hd.Ry(P['yaw']), (0.08, 0.015, 0.06), (210, 200, 170)), 'canvas')
    return Q, P

# ======================= the mess: pots, scorch, crate =======================
POT_SEED = [3, 7, 11]
def pots_faces(t):
    Q = []
    for i in range(3):
        a, b = GLUE[i]
        if t < b:                                                                       # shards lying round the glue spot, hopping in
            u = seg01(t, a, b); n = 18; us = [sm(min(1.0, max(0.0, u * n - k * 0.85))) for k in range(n)]
            c = GLUE_AT if t >= a - 0.4 else GLUE_AT + np.array([0.25 * (i - 1), 0, 0.3 * i - 0.2])
            Q += pot_shards(c, 0.9, us, seed=POT_SEED[i], away=GLUE_AWAY)
        else:
            u = sm(seg01(t, b, b + 0.5)); c = GLUE_AT * (1 - u) + POTS[i] * u + np.array([0, 0.3 * math.sin(PI * u), 0])
            Q += clay_pot(c, 0.9)
    return Q
def scorch_faces(t):
    k = 1.0 - sm(seg01(t, mt(0.42), mt(0.92)))
    if k <= 0.02: return []
    col = tuple(int(lerp(c, d, k)) for c, d in zip((66, 50, 76), (30, 20, 30)))
    pts = [(0.55 * math.cos(a) * (0.8 + 0.3 * hsh(i, 2)), 0.42 * math.sin(a) * (0.8 + 0.3 * hsh(i, 3))) for i, a in enumerate(np.linspace(0, 2 * PI, 11)[:-1])]
    return hd.poly_decal(tuple(SCORCH), (0, 1, 0), (0, 0, 1), [(x * (0.5 + 0.5 * k), y * (0.5 + 0.5 * k)) for x, y in pts], col, lift=0.006)
def niche_faces(t):
    Q = []
    if t >= ct(0.49): Q += roast_chicken(CHICK_C, hd.Ry(-PI / 2), 0.75)
    for k, tb in enumerate(T_BRICK):
        if t >= tb: Q += brick(BRICKS[k], hd.Ry(PI / 2) @ np.eye(3), 1.0, ((150, 66, 48), (132, 58, 42))[k % 2])
    if t >= ct(0.74):                                                                    # plaster over the bricks (grey, grows with the trowel)
        u = sm(seg01(t, ct(0.74), ct(0.86)))
        if u > 0.02: Q += [dict(q, mat='stone') for q in hd.decal(tuple(LB.NICHE_C + np.array([0.13, -0.03, 0.0])), (1, 0, 0), (0, 1, 0), 0.62 * u, 0.42, (104, 80, 112), lift=0.0)]
    return Q

# ======================= camera =======================
SH_DOOR = shot((1.8, 1.3, 13.6), (-2.2, 1.25, 11.2), 74, rate=0.01, drift=0.05)              # the crew comes out; the knight hangs top left
SH_BOB = shot((2.7, 1.6, 12.3), (-0.9, 1.05, 9.8), 72, rate=0.01, drift=0.04)              # Bob under the knight (low, looking up past him)
SH_SWEEP = shot((2.0, 1.5, 4.3), (-0.2, 0.7, 8.0), 70, rate=0.01, drift=0.05)
SH_POTS = shot((-0.6, 1.1, 4.6), (1.0, 0.55, 6.4), 64, rate=0.012, drift=0.04)
SH_CRATE = shot((0.8, 1.15, 3.6), (-1.0, 0.5, 5.6), 64, rate=0.012, drift=0.04)
SH_ROW = shot((-0.4, 1.0, 3.4), (0.6, 0.6, 5.9), 66, rate=0.01, drift=0.04)
SH_CHICK = shot((1.2, 1.6, 11.9), (-2.3, 1.0, 11.6), 70, rate=0.01, drift=0.04)
SH_NICHE = shot((-1.0, 1.3, 12.6), (-3.0, 1.15, 10.8), 62, rate=0.01, drift=0.03)
SH_SHRUG = shot((0.2, 1.2, 12.4), (-1.9, 0.95, 10.2), 66, rate=0.008, drift=0.03)
CAM = CamPath([(0, 0, SH_DOOR), (D0.t0 - 0.6, D0.t0 + 0.6, SH_BOB), (M0 + 0.3, mt(0.12), SH_SWEEP), (mt(0.45), mt(0.6), shot((1.4, 1.2, 5.6), (-0.4, 0.5, 8.0), 66, 0.01, 0.04)),
               (P0_ - 0.2, pt(0.06), SH_POTS), (pt(0.38), pt(0.48), SH_CRATE), (pt(0.62), pt(0.72), SH_ROW),
               (W0 - 0.2, ct(0.12), SH_CHICK, dict(arc=1.3)), (ct(0.38), ct(0.48), SH_NICHE), (ct(0.84), ct(0.92), SH_SHRUG)])

# ======================= render =======================
RND = Renderer(W, H, fog=LB.FOG)
STATIC = LB.static() + LB.staff_wall()
def wt(t): return t + 30.0
def lights(t, sh):
    L = LB.lights(wt(t)); L.append(((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (150, 172, 255), 1.0)); L += LB.door_light(1.0)
    return L
def render3d(t):
    sh = CAM(t); BQ, bd = boss_faces(t); BobQ, BP = bob_faces(t); W1Q, P1, X1 = worker1_faces(t); W2Q, P2 = worker2_faces(t)
    layers = [STATIC, LB.lava(wt(t)), LB.embers(wt(t)), LB.braziers(wt(t)), LB.secret_door(1.0), LB.door_glow(1.0), scorch_faces(t),
              knight_frozen(), SWORD_Q, BQ, BobQ, W1Q, W2Q, pots_faces(t), crate_faces(t), niche_faces(t)]
    if 'steam' in X1: layers.append(steam(t, X1['steam'], 0.8))
    if ct(0.49) <= t < ct(0.62): layers.append(steam(t, CHICK_C + np.array([0.1, 0, 0]), 0.7))
    if S1 + 0.4 <= t < mt(0.95) and int(t * 2.8) % 2 == 0:                                   # dust puffs from the broom
        import nightkit.fx as fx
        g = grip_pt(P1, 'r', 0.04, 0.0); layers.append(fx.puff(t, math.floor(t * 1.4) / 1.4, (g[0], 0.05, g[2] + 0.3), life=0.6, n=6, r=0.25, col=(150, 120, 140), seed=int(t * 1.4)))
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=(14, 44), ambient=0.24)
    fr.P = dict(bob=BP, w1=P1, w2=P2); fr.bd = bd
    return fr
def ui(t, fr):
    cv = Canvas()
    for d in DLG: d.draw(cv, t)
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img); arr = ui(t, fr).apply(arr)
    arr = fade(arr, max(1 - seg01(t, 0.0, 0.3), seg01(t, DUR - 0.3, DUR)))
    return arr
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); d = fr.bd
    heads = [(k, np.asarray(P['_head'], float), 0.14) for k, P in fr.P.items()] + [('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head'], sit=BOSS_SIT), 0.42)]
    near = [(k, goblin_q(S_, dict(fr.P[k]))) for k, S_ in (('bob', LT.BOB), ('w1', LT.G1), ('w2', LT.G2))]
    return fr, dict(heads=heads, boxes=cv.boxes, near=near, near_min=0.6)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, TL.narr(), seed=4); rng = np.random.default_rng(6); tt = m.t
    m.bed += m.lowpass_long(rng.normal(0, 1, m.n), 25, 160) * 0.12
    for i in range(int(DUR * 2.0)):
        t0 = rng.uniform(0, DUR - 0.3); f0 = rng.uniform(70, 140); d = rng.uniform(0.12, 0.22); x = m.T(d)
        m.put('bed', np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.2 * x / d)) / SR) * np.sin(np.pi * x / d) ** 2, t0, rng.uniform(0.02, 0.04))
    m.put('bed', np.sin(2 * np.pi * 110 * tt) * 0.3, 0.0, 0.025)                     # the warm hum from the open door
    # music: a light 'work' tune (pizzicato triangle + soft bass), quiet; pauses for the dialog
    BPM = 104; st_ = 60 / BPM / 2; mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 83, 79, 76, 74]
    k = int(S1 / st_)
    while k * st_ < DUR - 0.5:
        t0 = k * st_
        if k % 2 == 0: m.tone(t0, mel[(k // 2) % 16], st_ * 1.6, 0.026, 'tri', dec=7, buf='mus')
        if k % 4 == 0: m.tone(t0, [48, 45, 41, 43][(k // 16) % 4], st_ * 3.5, 0.035, 'tri', dec=2.5, buf='mus')
        if k % 4 == 2: m.nb(t0, 0.04, 3000, 9000, 0.012, 3000 + k, buf='mus')
        k += 1
    # footsteps (goblin pitter-patter) while walking
    for act, seed in ((BOB, 1), (W1, 2), (W2, 3)):
        last = None
        for f in range(int(DUR * 48)):
            t0 = f / 48; _, _, ph, ww = act.walk.state(t0)
            if ph is None or ww < 0.3: last = None; continue
            st = int(ph / PI)
            if last is not None and st != last: m.nb(t0, 0.05, 300, 2500, 0.035, seed * 1000 + f, shape=1)
            last = st
    for dl in DLG: m.dialog(dl, m=79, v=0.045)
    # clipboard ticks (pencil scratch)
    for a, b in ((mt(0.05), mt(0.32)), (mt(0.8), pt(0.3)), (pt(0.55), ct(0.0))):
        t0 = a + 0.4
        while t0 < b - 0.2: m.nb(t0, 0.12, 2500, 8000, 0.018, int(t0 * 100), shape=1); t0 += 0.9
    # sweeping: bristle swishes; scrubbing: rag squeaks
    t0 = S1 + 0.6
    while t0 < mt(0.95): m.nb(t0, 0.3, 1500, 7000, 0.03, int(t0 * 77), shape=2); t0 += 1 / 1.4
    t0 = mt(0.42)
    while t0 < mt(0.95): m.nb(t0, 0.18, 1200, 5000, 0.02, int(t0 * 55), shape=2); t0 += 1 / 2.4
    # pots: one ceramic tick per shard, a clink when each finished pot is set down
    for i, (a, b) in enumerate(GLUE):
        for k in range(18):
            t0 = a + (b - a) * (k * 0.85 + 0.85) / (18 * 0.85 + 0.15) if False else a + (b - a) * min(1.0, (k + 1) / 18.0)
            m.clink(t0, 0.03, 500 + i * 30 + k, f=1700 + 500 * hsh(k, i))
        m.clink(b + 0.5, 0.05, 600 + i, f=1300); m.thud(b + 0.5, 140, 0.04, 0.15)
    for th in T_HIT: m.clank(th, 0.07, int(th * 10), 1.6); m.thud(th, 120, 0.12, 0.2)
    # the chicken: sizzle while carried, brick taps, trowel scrapes
    a, b = ct(0.26), ct(0.6); x = m.T(b - a); m.put('fx', m.bp(m.noise(b - a, 77), 2500, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * x)) * np.minimum(1, x / 0.3) * np.minimum(1, (b - a - x) / 0.3), a, 0.02)
    for tb in T_BRICK: m.thud(tb, 220, 0.08, 0.12); m.clink(tb + 0.02, 0.02, int(tb * 9), f=900)
    t0 = ct(0.75)
    while t0 < ct(0.86): m.nb(t0, 0.22, 800, 5000, 0.03, int(t0 * 31), shape=1); t0 += 1 / 1.8
    m.whoosh(ct(0.88), 0.25, 0.03, 99, 300, 2000)                                    # the shrug
    return m.save(path)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dns1')
