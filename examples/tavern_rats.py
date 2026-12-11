"""WHY DOES EVERY RPG START WITH BASEMENT RATS? (tavern_rats, 11 Dec 2026, Enes's Gemini batch brief, job 2) - no-voice Short.
Set: scenes/tavern_inn (warm amber oak) + its cellar (built here: stone, barrels, steep stairs under the bar hatch, a back door).
Warm amber after yesterday's cold green prison. 31.0 s, 9:16, 24 fps, 180x320 x6.
Cast: the series knight, the innkeeper (assets/tavern_keeper, fake panic + a coffee behind his back), Goblin Bob with a giant
TUTORIAL RATS crate, the Level-1 rats (assets/tutorial_rat: tiny wooden helmets; one waits his turn with a stopwatch).
Visual joke without sound: the basement rats are DELIVERED every week (WEEKLY DELIVERY: 5 RATS); WITHOUT RATS: PLAYERS DIE IN 4 SECONDS.
One take with two hidden cuts: the dive into the dark hatch (tavern -> cellar) and the climb into the bright hatch (cellar -> tavern, the loop).
    python examples/tavern_rats.py timings | TEST=0,2,5 python examples/tavern_rats.py | PART=qa python examples/tavern_rats.py
    python tools/render_short.py examples/tavern_rats.py --slug tavern_rats --prefix tvr"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.tavern_inn as TI
from scenes import kit
from scenes.kit import box, Decal, rows_centered
from assets.tutorial_rat import tutorial_rat, rat_head
from assets.tavern_keeper import KEEPER, keeper, coffee_mug
from assets.shop_counter import trapdoor
from assets.wooden_barrel import wooden_barrel
from nightkit import sfx, fx

SLUG = 'tavern_rats'; TITLE = "Every RPG starts with 5 basement rats... here's the dark reason"   # FINAL (Enes 11 Dec): new 0:00 hook + narrator
BEATS = [('01_hook', 0.1, 3.1, 'from the URGENT: 5 RATS board to the bar: the innkeeper points at the cellar hatch, the knight nods',
          'Why does every RPG start with rats in the basement?'),
         ('02_setup', 3.3, 7.6, 'the knight goes down the hatch; the innkeeper fakes panic - his other hand holds a calm coffee behind his back',
          'The innkeeper is terrified. Allegedly.'),
         ('03_rat_faceoff', 7.9, 11.2, 'down in the cellar: face to face with a giant rat in a tiny wooden helmet - LVL 1 RAT (2 HP)',
          'Down there: your first enemy. Two hit points. Tiny helmet.'),
         ('04_mid_beat', 11.5, 16.8, 'the back door: Goblin Bob brings a crate TUTORIAL RATS - FRESH DELIVERY; five helmeted rats march out and queue',
          'But nobody tells you where the rats come from. They are delivered. Every week.'),
         ('05_twist', 17.2, 22.3, 'the innkeeper signs the delivery; the wall sign: WITHOUT RATS: PLAYERS DIE IN 4 SECONDS',
          'Because without rats, new players die in four seconds. The tavern pays for it.'),
         ('06_payoff', 22.7, 26.6, 'one swing: LEVEL UP! - and the next rat is already waiting with a stopwatch',
          'One swing, level up. Next.'),
         ('07_loop', 27.0, 30.8, 'up through the hatch, back to the URGENT: 5 RATS board; closing question in the top band',
          'So, what was your first Level 1 enemy?')]
# FINAL (Enes 11 Dec 2026): his new narration (tools/tts/shv.py, one clone voice), placed on the beats; word-pop subtitles
VOICE_ANCHORS = {'02_setup': 4.0, '03_rat_faceoff': 7.9, '04_mid_beat': 11.5, '05_twist': 17.2, '06_payoff': 22.6}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS)                  # 11 Dec evening: the video ends 0.12 s after the last word (no padding to 31 s)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone (tools/tts/shv.py, seed 3000, one pass)') if VOICE else None)

# ======================= beats =======================
T_POINT = (0.35, 3.1)                        # the innkeeper points at the hatch, fake panic
T_HATCH = (2.3, 2.9)                         # the hatch lid swings up
T_TOHATCH = (3.25, 4.35); T_DESC = (4.35, 6.9)
T_DOWN = 7.95                                # hidden cut 1 (black): tavern -> cellar
T_STAIRS = (7.95, 8.85)                      # the knight reaches the cellar floor
T_DRAW = (9.0, 9.45)                         # draws the sword
T_DOOR = (11.45, 12.0)                       # the back door swings open
T_BOB = (11.6, 12.75)                        # Bob walks in with the crate on his back
T_SET = (12.75, 13.2); T_LID = (13.35, 13.65)
T_RATS = [13.75 + 0.42 * i for i in range(5)]  # each rat hops out of the crate ...
T_QUEUE = 0.95                               # ... and walks to its place in the queue (s)
T_KEEP_IN = (14.3, 16.7)                     # the innkeeper comes down the stairs (off camera) to Bob
T_SIGN = (17.3, 19.2)                        # signs the delivery on Bob's clipboard
T_WATCH = 21.4                               # the next rat sits up with its stopwatch
T_WIND = (22.55, 22.85); T_HIT = 23.05; T_SWING = (22.85, 23.1)
T_POOF = (23.1, 23.8); T_LVL = (23.4, 25.3)
T_NEXT = (25.6, 26.5)                        # the stopwatch rat clicks, tucks it away, steps up
T_UP = 26.95                                 # FINAL: a clean hard cut, cellar -> the URGENT: 5 RATS board (no climb through the floor)
Q_T0 = 27.0
CARD_DELIV = (12.0, 14.2); LABEL_RAT = (9.45, 11.2)            # the label waits for the side view (not during the glide)
POPUPS = [('LVL 1 RAT label', *LABEL_RAT), ('WEEKLY DELIVERY card', *CARD_DELIV), ('LEVEL UP!', *T_LVL), ('closing question', Q_T0, DUR)]
def place(t): return 'cellar' if T_DOWN <= t < T_UP else 'tavern'

# ======================= the tavern part =======================
HATCH_C = np.array([1.6, 0.0, 2.5]); HATCH_YAW = PI / 2; HATCH_S = 1.5      # hole x 1.08..2.12, z 1.82..3.18; lid hinge on the -x edge
def hatch_u(t): return sm(seg01(t, *T_HATCH)) if t < T_UP + 5 else 1.0
TSTATIC = TI.static()
# ======================= the cellar (built here; far away at z ~ 30, reached through the hidden cut) =======================
CZ0, CZ1, CX, CH_ = 30.0, 37.5, 3.0, 2.7
STAIR_TOP = (0.0, 2.7, 30.95); STAIR_BOT = (0.0, 0.0, 33.0)
DOOR_X0, DOOR_X1 = 0.9, 2.1
SIGN_W = kit.plate_x(33.65, 34.95, 1.74, 2.4, CX - 0.06, -1)                # WITHOUT RATS... high on the right wall, between two beams (never in the early shots)
STONE = (104, 92, 80); STONE_D = (86, 76, 66); STONE_L = (122, 108, 94); PLANK = (96, 64, 38); PLANK_D = (74, 48, 28); BEAM = (64, 42, 26)
def cellar_static():
    Q = []
    st = lambda i, j: (STONE, STONE_D, STONE_L)[(i * 2 + j) % 3]
    Q += kit.tiles_floor(-CX, CX, CZ0, CZ1, 0.0, 0.6, lambda i, j: STONE_D if (i + j) % 2 else STONE, 'stone')
    Q += kit.tiles_ceiling(-CX, CX, CZ0, CZ1, CH_, 0.45, lambda i, j: PLANK if i % 2 else PLANK_D, 'wood')
    for x in (-CX, CX): Q += kit.wall_x(x, CZ0, CZ1, 0, CH_, 0.75, 0.38, st, 'stone')
    Q += kit.wall_z(CZ0, -CX, CX, 0, CH_, 0.75, 0.38, st, 'stone', stagger=0.5)
    Q += kit.wall_z(CZ1, -CX, CX, 0, CH_, 0.75, 0.38, st, 'stone', stagger=0.5, skip=lambda x, y: DOOR_X0 < x < DOOR_X1 and y < 2.05)
    for z in (31.6, 33.4, 35.2, 37.0): Q += box(-CX, CX, CH_ - 0.2, CH_, z - 0.12, z + 0.12, BEAM, mat='wood')     # ceiling beams
    # the hatch opening above the stairs (warm tavern light), the stairs + stringers
    Q += box(-0.5, 0.5, CH_ - 0.005, CH_, 30.4, 31.25, (255, 196, 120), emit=True)
    n = 9
    for k in range(n):
        y = CH_ - 0.3 * (k + 1); z = 31.0 + 0.23 * k
        Q += box(-0.45, 0.45, y - 0.05, y, z, z + 0.26, PLANK, top=(118, 80, 48), mat='wood')
    for sx in (-1, 1): Q += kit.retag(hd.limb((sx * 0.48, CH_ - 0.1, 30.9), (sx * 0.48, 0.0, 33.15), 0.05, 0.05, BEAM, n=4, m=1), {}, 'wood')
    # barrels + crates along the left wall, a crate stack in the corner
    Q += wooden_barrel((-2.5, 0.0, 31.2), 0.3) + wooden_barrel((-2.45, 0.0, 32.15), 1.1, 0.95) + wooden_barrel((-2.4, 0.42, 34.0), PI / 2, 0.95, lying=True)
    Q += box(-2.9, -2.2, 0, 0.42, 33.4, 34.6, PLANK_D, mat='wood')
    for (x0, z0, h) in ((2.2, 30.3, 0.6), (2.2, 30.95, 0.55), (2.25, 30.4, 1.15)):
        Q += box(x0, x0 + 0.62, h - 0.55 if h > 1 else 0.0, h, z0, z0 + 0.6, PLANK, top=(124, 86, 52), mat='wood')
    # the back door: frame (the leaf is dynamic), the night outside
    Q += box(DOOR_X0 - 0.1, DOOR_X0, 0, 2.15, CZ1 - 0.1, CZ1 + 0.05, BEAM, mat='wood') + box(DOOR_X1, DOOR_X1 + 0.1, 0, 2.15, CZ1 - 0.1, CZ1 + 0.05, BEAM, mat='wood')
    Q += box(DOOR_X0 - 0.1, DOOR_X1 + 0.1, 2.05, 2.15, CZ1 - 0.1, CZ1 + 0.05, BEAM, mat='wood')
    Q += box(-1.5, 4.5, 0, 0.02, CZ1, CZ1 + 3.0, (40, 52, 74))                                       # the yard outside (moonlit ground)
    Q += box(-1.5, 4.5, 0, 3.5, CZ1 + 3.0, CZ1 + 3.05, (34, 44, 82), emit=True)                     # night sky / far wall
    # the wall sign plank + a lantern on the beam
    Q += box(CX - 0.06, CX - 0.01, 1.68, 2.46, 33.58, 35.02, (122, 84, 50), mat='wood')
    return Q
CSTATIC = cellar_static()
LANTS = [(-1.2, 33.4), (1.6, 36.2)]
def cellar_dynamic(t):
    Q = []
    a = -1.6 * sm(seg01(t, *T_DOOR))                                                                    # the back door leaf swings out (+z)
    hinge = np.array([DOOR_X1, 0.0, CZ1 + 0.02]); R = hd.Ry(a)
    Q += kit.retag(hd.bx(hinge + R @ np.array([-(DOOR_X1 - DOOR_X0) / 2, 1.02, 0.03]), R, ((DOOR_X1 - DOOR_X0) / 2, 1.02, 0.03), PLANK), {}, 'wood')
    for y in (0.4, 1.6): Q += kit.retag(hd.bx(hinge + R @ np.array([-(DOOR_X1 - DOOR_X0) / 2, y, 0.065]), R, ((DOOR_X1 - DOOR_X0) / 2 - 0.05, 0.05, 0.01), BEAM), {}, 'wood')
    for x, z in LANTS:
        Q += box(x - 0.09, x + 0.09, 2.08, 2.36, z - 0.09, z + 0.09, (255, 196, 96), emit=True)
        Q += box(x - 0.11, x + 0.11, 2.36, 2.4, z - 0.11, z + 0.11, (40, 30, 24)); Q += box(x - 0.01, x + 0.01, 2.4, CH_ - 0.2, z - 0.01, z + 0.01, (40, 30, 24))
    return Q
def cellar_lights(t):
    f = 0.92 + 0.08 * math.sin(t * 9.0) * math.sin(t * 5.1)
    L = [((x, 2.0, z), (255, 186, 100), 1.25 * f) for x, z in LANTS]
    L.append(((0.0, 2.5, 31.0), (255, 200, 140), 0.7))
    L.append(((1.5, 1.9, CZ1 + 0.8), (150, 170, 255), 1.4 * sm(seg01(t, *T_DOOR))))
    return L
CFOG = (16, 10, 8)

# ======================= the knight =======================
A_ = body.arm
K_TALK = dict(r=body.REST, l=body.mirror(body.REST), face=('determined', dict(press=0.5)), osc=[('head', 1, 0.08, 1.6)])
K_STAND = dict(r=body.REST, l=body.mirror(body.REST), face=('neutral', dict(eyesR=1.0, eyesL=1.0)))
K_READY = dict(r=A_(0.2, -0.04, 0.36, palm=(-1, 0, 0.1), pole=(1, -0.6, -0.4), fingers='fist'), l=body.mirror(A_(0.2, -0.2, 0.22, fingers='fist')),
               lean=0.12, crouch=0.05, face=('determined', dict(press=0.8)), osc=[('lean', None, 0.012, 1.3)])
K_WHAT = dict(K_READY, face=('shocked', dict(eyes=1.1, open=0.25)), lean=0.0)
K_DEAD = dict(K_READY, face=('deadpan', dict(eyesR=0.55, eyesL=0.55)), lean=0.02, crouch=0.0)
K_WIND = dict(K_READY, r=A_(0.22, 0.42, -0.02, palm=(-1, 0, 0), pole=(1, 0.3, -0.6), fingers='fist'), lean=-0.08, twist=0.25, face=('determined', dict(press=1.0)))
K_STRIKE = dict(K_READY, r=A_(0.1, -0.22, 0.45, palm=(-1, 0, 0), pole=(1, -0.8, 0.0), fingers='fist'), lean=0.28, twist=-0.3, crouch=0.08)
K_PROUD = dict(K_STRIKE, lean=-0.05, twist=0.0, crouch=0.0, r=A_(0.22, -0.2, 0.3, fingers='fist'), face=('proud', dict(smR=0.7, smL=0.7)))
K_SIGH = dict(K_DEAD, lean=0.2, head=(0.0, 0.3, 0.0), face=('sad', dict(eyesR=0.5, eyesL=0.5)))
K_TAV_B = (2.3, 0.0, 3.6); K_EDGE = (2.32, 2.5); K_IN = (1.5, 2.5)
K_CEL_A = (0.0, 31.4); K_CEL_B = (0.0, 33.15); K_CEL_C = (-0.9, 34.0)
KPERF = body.Performer(KS, [(-5.0, K_TALK), (T_TOHATCH[0], K_STAND, dict(blend=0.3)), (T_DRAW[0], K_READY, dict(blend=0.6)),
                            (T_BOB[0] + 0.3, K_WHAT, dict(blend=0.35)), (T_RATS[0] + 1.0, K_DEAD, dict(blend=0.5)), (T_WIND[0] - 0.4, K_READY, dict(blend=0.3)),
                            (T_WIND[0], K_WIND, dict(blend=T_WIND[1] - T_WIND[0])), (T_SWING[0], K_STRIKE, dict(blend=T_SWING[1] - T_SWING[0])),
                            (T_POOF[1], K_PROUD, dict(blend=0.4)), (T_NEXT[0] + 0.2, K_SIGH, dict(blend=0.5))], seed=5)
KW_T = Walker([(0.0, (K_TAV_B[0], K_TAV_B[2])), (T_TOHATCH[0], (K_TAV_B[0], K_TAV_B[2])), (T_TOHATCH[1], K_EDGE), (T_DESC[0], K_EDGE), (T_DESC[1], K_IN)],
              stride=0.3, yaw0=PI / 2, faces=[])
KW_C = Walker([(0.0, K_CEL_A), (T_STAIRS[0], K_CEL_A), (T_STAIRS[1], K_CEL_B), (T_STAIRS[1] + 0.55, K_CEL_C)], stride=0.28, yaw0=0.0, faces=[])
def stair_y(z): return float(np.clip((STAIR_BOT[2] - z) / (STAIR_BOT[2] - STAIR_TOP[2]), 0, 1)) * (CH_ - 0.3)
def kstate(t):
    if place(t) == 'tavern':
        base, yaw, ph, ww = KW_T.state(t)
        y = -1.95 * float(np.clip((2.3 - base[0]) / 0.85, 0, 1)) if t >= T_DESC[0] - 0.05 else 0.0
        base = (base[0], y, base[2])
        if t < T_TOHATCH[0]: yaw = PI / 2                                    # facing the innkeeper
        P = KPERF.at(t, walk=ph, stride=0.3, walk_w=ww)
    else:
        base, yaw, ph, ww = KW_C.state(t)
        base = (base[0], stair_y(base[2]) if t < T_STAIRS[1] + 0.3 else 0.0, base[2])
        if t >= T_STAIRS[1] + 0.55: yaw = angl(yaw, ang_to((K_CEL_C[0], 0, K_CEL_C[1]), (RAT0[0], 0, RAT0[2])), sm(seg01(t, T_STAIRS[1] + 0.55, T_STAIRS[1] + 0.9)))
        if T_BOB[0] + 0.2 <= t < T_SIGN[1] + 0.7:                              # looks at the door / the crate, turns back after the signing
            yaw = angl(yaw, ang_to((K_CEL_C[0], 0, K_CEL_C[1]), (1.2, 0, 36.2)), sm(seg01(t, T_BOB[0] + 0.2, T_BOB[0] + 0.7)) * (1 - sm(seg01(t, T_SIGN[1], T_SIGN[1] + 0.6))))
        P = KPERF.at(t, walk=ph, stride=0.28, walk_w=ww)
    P['base'] = base; P['yaw'] = yaw; P['cape_t'] = t
    return P
def sword_dir(P, t):
    RW = hd.Ry(P['yaw'])
    if t < T_WIND[0]: return RW @ nz(V((0.05, 0.55, 1.0)))
    if t < T_SWING[0]: return RW @ nz(V((0.1, 1.0, -0.35)))
    if t < T_POOF[1]: return RW @ nz(V((-0.15, -0.45, 1.0)))
    return RW @ nz(V((0.1, -0.2, 1.0)))
def knight_faces(t):
    P = kstate(t); sw = sword_dir(P, t) if (place(t) == 'cellar' and t >= T_DRAW[0] + 0.15) else None
    Q = knight_q(P, sword=sw)
    if place(t) == 'cellar' and t < T_DRAW[0] + 0.15:                        # the sword in its scabbard (on the left hip) until he draws it
        pel = np.asarray(P['_pel'], float); RP = P['_RP']
        a = pel + RP @ np.array([-0.2, 0.0, 0.05]); b = a + RP @ np.array([-0.05, -0.65, -0.25])
        Q += kit.retag(hd.limb(tuple(a), tuple(b), 0.03, 0.025, (70, 50, 36), n=4, m=1), {}, 'leather')
    return Q, P

# ======================= the innkeeper =======================
I_FAKE = dict(r=A_(0.26, -0.08, 0.42, palm=(0, -1, 0.2), pole=(1, -0.8, -0.2), fingers='point'),
              l=dict(hc=(-0.12, -0.36, -0.2), palm_c=(1.0, 0.3, 0.0), pole_c=(-1, -0.3, 0.6), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
              face=('scared', dict(eyes=1.25)), osc=[('head', 0, 0.12, 4.5), ('lean', None, 0.03, 3.2)])
I_WAVE = dict(I_FAKE, r=A_(0.3, 0.22, 0.3, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='open'), osc=[('rhc', 0, 0.08, 2.6), ('head', 0, 0.1, 3.0)])
I_CALM = dict(r=A_(0.16, -0.1, 0.32, palm=(-1, 0.3, 0.3), fingers='relaxed'),
              l=dict(hc=(-0.12, -0.36, -0.2), palm_c=(1.0, 0.3, 0.0), pole_c=(-1, -0.3, 0.6), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
              face=('deadpan', dict(eyesR=0.6, eyesL=0.6, smR=0.25, smL=0.25)))
I_SIGN = dict(r=A_(0.12, -0.08, 0.42, palm=(0, -0.6, 1), pole=(1, -1, -0.3), fingers='fist'), l=body.mirror(A_(0.2, -0.05, 0.3, palm=(-1, 0.3, 0.3), fingers='fist')),
              face=('deadpan', dict(eyesR=0.55, eyesL=0.55)), lean=0.12, osc=[('rhc', 0, 0.03, 4.0)])
I_IDLE = dict(I_SIGN, r=body.REST, lean=0.0, osc=[])
B_OUT = (1.5, 38.7); B_IN = (1.6, 36.8); B_STAND = (2.35, 34.1)
IK_T = (3.95, 0.0, 3.25); IK_C0 = (0.0, 31.4); IK_C1 = (1.5, 34.45)
IPERF = body.Performer(KEEPER, [(-5.0, I_FAKE), (1.6, I_WAVE, dict(blend=0.3)), (T_DESC[0], I_FAKE, dict(blend=0.3)), (T_DESC[1], I_CALM, dict(blend=0.5)),
                                (T_KEEP_IN[0], I_IDLE, dict(blend=0.3)), (T_SIGN[0], I_SIGN, dict(blend=0.3)), (T_SIGN[1], I_IDLE, dict(blend=0.35))], seed=8)
IW_C = Walker([(0.0, IK_C0), (T_KEEP_IN[0], IK_C0), (T_KEEP_IN[0] + 0.9, (0.0, 33.05)), (T_KEEP_IN[0] + 1.3, (0.8, 33.2)), (T_KEEP_IN[1], IK_C1)], stride=0.3, yaw0=0.0,
              faces=[(T_KEEP_IN[1], ang_to((IK_C1[0], 0, IK_C1[1]), (B_STAND[0], 0, B_STAND[1])))])
def istate(t):
    if place(t) == 'tavern':
        P = IPERF.at(t); P['base'] = IK_T
        P['yaw'] = angl(ang_to(IK_T, (K_TAV_B[0], 0, K_TAV_B[2])), ang_to(IK_T, (HATCH_C[0], 0, HATCH_C[2])), sm(seg01(t, T_TOHATCH[1] - 0.25, T_TOHATCH[1] + 0.35)))
        if t >= T_UP: P['base'] = (4.3, 0.0, 6.0)                         # (the loop: he is still downstairs; keep him off the bar)
        return P, t < T_UP
    base, yaw, ph, ww = IW_C.state(t)
    vis = t >= T_KEEP_IN[0] + 0.3
    y = stair_y(base[2]) if base[2] < STAIR_BOT[2] + 0.05 else 0.0
    P = IPERF.at(t, walk=ph, stride=0.3, walk_w=ww); P['base'] = (base[0], y, base[2]); P['yaw'] = yaw
    return P, vis
def keeper_faces(t):
    P, vis = istate(t)
    if not vis: return [], P, False
    Q = keeper(P)
    g = grip_pt(P, 'l', 0.04, 0.0); Q += coffee_mug(g + np.array([0, 0.03, 0]), np.eye(3), t, steam=True, s=1.1)     # the coffee (always)
    if T_SIGN[0] <= t < T_SIGN[1]:                                                                                    # the quill
        gr = grip_pt(P, 'r', 0.05, 0.0); Q += hd.limb(tuple(gr), tuple(gr + P['_RW'] @ np.array([0.03, 0.12, 0.05])), 0.006, 0.003, (236, 232, 220), n=4, m=1)
    return Q, P, True

# ======================= Goblin Bob + the crate =======================
B_CARRY = dict(r=A_(0.2, 0.2, -0.02, palm=(0, -0.3, -1), pole=(1, -0.6, 0.4), fingers='fist'), l=body.mirror(A_(0.2, 0.2, -0.02, palm=(0, -0.3, -1), pole=(1, -0.6, 0.4), fingers='fist')),
               lean=0.32, face=('determined', dict(press=0.9)))
B_IDLE = dict(r=body.REST, l=LT.CLIP_L, face=('deadpan', dict(press=0.6)))
B_OPEN = dict(B_IDLE, r=A_(0.18, 0.05, 0.45, palm=(0, -1, 0.2), pole=(1, -0.8, -0.2), fingers='relaxed'), lean=0.25)
B_CLIP = dict(r=body.REST, l=dict(hc=(-0.02, 0.0, 0.36), palm_c=(0.2, 1.0, 0.4), pole_c=(-1, -0.6, -0.2), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
              face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
CRATE_FLOOR = np.array([1.05, 0.0, 36.3]); CRATE_YAW = -2.6
BOB_A = Actor(LT.BOB, [(-5.0, B_CARRY), (T_SET[0], B_IDLE, dict(blend=0.35)), (T_LID[0] - 0.2, B_OPEN, dict(blend=0.25)), (T_LID[1] + 0.3, B_IDLE, dict(blend=0.35)),
                       (T_SIGN[0] - 0.4, B_CLIP, dict(blend=0.4)), (T_SIGN[1] + 0.2, B_IDLE, dict(blend=0.4))],
              [(0.0, B_OUT), (T_BOB[0], B_OUT), (T_BOB[1], B_IN), (T_LID[1] + 0.35, B_IN), (15.9, B_STAND)], stride=0.18, seed=3, yaw0=PI,
              faces=[(T_BOB[1], ang_to((B_IN[0], 0, B_IN[1]), (CRATE_FLOOR[0], 0, CRATE_FLOOR[2]))), (15.9, ang_to((B_STAND[0], 0, B_STAND[1]), (IK_C1[0], 0, IK_C1[1])))])
CR_HALF = (0.4, 0.33, 0.3)
def crate_pose(t):
    """(centre, R) of the crate: on Bob's back while he walks in, set down on the floor at T_SET"""
    if t < T_SET[0] + 0.05:
        P = BOB_A.P(t); _ = goblin_q(LT.BOB, P); RW = P['_RW']
        return np.asarray(P['_chest'], float) + RW @ np.array([0, 0.24, -0.4]), RW
    u = sm(seg01(t, *T_SET)); P = BOB_A.P(T_SET[0] + 0.05); _ = goblin_q(LT.BOB, P)
    a = np.asarray(P['_chest'], float) + P['_RW'] @ np.array([0, 0.24, -0.4]); b = CRATE_FLOOR + np.array([0, CR_HALF[1], 0])
    R = hd.Ry(angl(P['yaw'], CRATE_YAW, u)); return np.array(lerp3(tuple(a), tuple(b), u)) + np.array([0, 0.15 * math.sin(PI * u), 0]), R
def crate_faces(t):
    c, R = crate_pose(t); hx, hy, hz = CR_HALF; Q = []
    Q += kit.retag(hd.bx(c, R, (hx, hy, hz), (138, 96, 58)), {}, 'wood')
    for y in (-0.2, 0.2): Q += kit.retag(hd.bx(c + R @ np.array([0, y, 0]), R, (hx + 0.01, 0.03, hz + 0.01), (100, 68, 40)), {}, 'wood')
    lid = sm(seg01(t, *T_LID)); hinge = c + R @ np.array([0, hy, -hz]); Rl = R @ hd.Rx(-1.9 * lid)
    Q += kit.retag(hd.bx(hinge + Rl @ np.array([0, 0.025, hz]), Rl, (hx + 0.02, 0.025, hz + 0.02), (150, 106, 64)), {}, 'wood')
    if lid > 0.3: Q += hd.bx(c + R @ np.array([0, hy - 0.01, 0]), R, (hx - 0.03, 0.005, hz - 0.03), (30, 20, 14))
    return Q, (c, R)
def crate_label_corners(c, R):
    """the label on the crate's front face (local +z), upper part (visible over Bob's hat while he carries it)"""
    hx, hy, hz = CR_HALF; f = c + R @ np.array([0, 0.06, hz + 0.004]); n = R @ np.array([0, 0, 1.0]); up = R @ np.array([0, 1.0, 0])
    return quad_corners(f, n, up, 2 * hx - 0.06, 2 * hy - 0.2)
CRATE_TEX = text_tex([('TUTORIAL RATS', (250, 236, 200), 2, 7), ('FRESH DELIVERY', (255, 200, 90), 2, 30)], (176, 52), bg=(92, 60, 34), border=(240, 220, 170), pad=1)
B_HEAD2 = ang_to((B_IN[0], 0, B_IN[1]), (B_STAND[0], 0, B_STAND[1])); B_CRATE_YAW = ang_to((B_IN[0], 0, B_IN[1]), (CRATE_FLOOR[0], 0, CRATE_FLOOR[2]))
def bob_faces(t):
    if place(t) == 'tavern' or t < T_BOB[0] - 0.1: return [], None
    P = BOB_A.P(t)
    if T_LID[1] + 0.35 <= t < T_LID[1] + 0.8:                                # leaving the crate: turn from it, not a snap
        P['yaw'] = angl(B_CRATE_YAW, B_HEAD2, sm(seg01(t, T_LID[1] + 0.35, T_LID[1] + 0.8)))
    if T_LID[0] - 0.2 <= t < T_LID[1] + 0.3:
        c, R = crate_pose(t); set_hand(LT.BOB, P, 'r', c + R @ np.array([0, CR_HALF[1] + 0.05, 0.2]), sm(seg01(t, T_LID[0] - 0.2, T_LID[0])) * (1 - sm(seg01(t, T_LID[1], T_LID[1] + 0.3))), 'relaxed')
    Q = goblin_q(LT.BOB, P, hat=HAT_Y)
    if t >= T_SET[1]:
        cq = clip_in_hand(P, 'l')
        if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    return Q, P

# ======================= the rats =======================
RAT0 = np.array([-0.9, 0.0, 35.5]); RAT0_S = 1.8
QUEUE = [np.array([-0.42, 0.0, 35.98]), np.array([-0.95, 0.0, 36.5]), np.array([-1.5, 0.0, 36.92]), np.array([-2.05, 0.0, 37.0]), np.array([-2.6, 0.0, 37.0])]
def rat_states(t):
    """[(pos, yaw, s, kw)] of every rat in the cellar at t"""
    out = []
    if t < T_POOF[0]:
        look = 0.25 * math.sin(t * 1.7) if t < T_WIND[0] else 0.0
        out.append((RAT0, PI + 0.1, RAT0_S, dict(look=look, squash=0.0)))
    if t >= T_LID[1] - 0.1:
        c, R = crate_pose(t)
        exit_pt = CRATE_FLOOR + R @ np.array([0, 0, 0.75])
        for i, t0 in enumerate(T_RATS):
            if t < t0: continue
            u = seg01(t, t0, t0 + 0.35)
            if u < 1:                                                                       # the hop out of the crate
                a = c + np.array([0, 0.0, 0]); p = np.array(lerp3(tuple(a), tuple(exit_pt), u)) + np.array([0, 0.45 * math.sin(PI * u), 0])
                p[1] = max(0.0, p[1] - 0.0); out.append((p, ang_to(tuple(a), tuple(exit_pt)), 1.0, dict(walk=None))); continue
            v = seg01(t, t0 + 0.35, t0 + 0.35 + T_QUEUE); tgt = QUEUE[i]
            p = np.array(lerp3(tuple(exit_pt), tuple(tgt), sm(v)))
            yaw = ang_to(tuple(exit_pt), tuple(tgt)) if v < 1 else ang_to(tuple(tgt), tuple(RAT0 if i == 0 else QUEUE[i - 1]))
            kw = dict(walk=(t - t0) * 22.0 if v < 1 else None, look=0.2 * math.sin(t * 2 + i))
            if i == 0 and t >= T_WATCH:                                                     # the next rat: sits up with a stopwatch
                kw = dict(walk=None, sit=sm(seg01(t, T_WATCH, T_WATCH + 0.4)) * (1 - sm(seg01(t, T_NEXT[0] + 0.25, T_NEXT[0] + 0.55))), stopwatch=t < T_NEXT[0] + 0.4)
                if t >= T_NEXT[0] + 0.4:
                    w = seg01(t, T_NEXT[0] + 0.4, T_NEXT[1] + 0.2); p = np.array(lerp3(tuple(tgt), tuple(RAT0), sm(w))); kw['walk'] = t * 22.0 if w < 1 else None
                    yaw = ang_to(tuple(tgt), tuple(RAT0)) if w < 1 else PI + 0.1
            out.append((p, yaw, 1.0, kw))
    return out
def rat_faces(t):
    Q = []
    for p, yaw, s, kw in rat_states(t): Q += tutorial_rat(p, yaw, s, t=t + hsh(int(p[0] * 10), 1), **kw)
    return Q
def poof_faces(t):
    u = seg01(t, *T_POOF)
    if u <= 0 or u >= 1: return []
    Q = []; c = RAT0 + np.array([0, 0.3, 0])
    for i in range(30):
        a = hsh(i, 3) * 2 * PI; e = hsh(i, 4) * 1.3; sp = 1.2 + 1.5 * hsh(i, 5)
        p = c + np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]) * sp * u + np.array([0, -0.8 * u * u, 0])
        s = 0.06 * (1 - u); col = ((255, 240, 160), (255, 210, 90), (255, 255, 230))[i % 3]
        Q.append(dict(quad([tuple(p + np.array([-s, 0, 0])), tuple(p + np.array([0, s, 0])), tuple(p + np.array([s, 0, 0])), tuple(p + np.array([0, -s, 0]))], col, True), wind=None))
    return Q

# ======================= camera =======================
# tavern
SH_BOARD = shot((0.9, 1.5, 8.55), (1.15, 1.45, 9.9), 56, 0.0, 0.0)                 # frame 0 / the loop end: the URGENT: 5 RATS board
SH_BAR = shot((0.75, 1.55, 1.15), (3.3, 1.35, 3.35), 60, 0.012, 0.03)               # the knight at the bar, the innkeeper points at the hatch
SH_BACK = shot((4.62, 2.05, 3.8), (1.75, 0.35, 2.45), 60, 0.01, 0.02)               # over the innkeeper's shoulder: the coffee behind his back
SH_HOLE = shot((1.75, 2.3, 1.2), (1.55, 0.0, 2.5), 58, 0.0, 0.0)                    # above the hatch, the knight sinks out of sight
SH_DIVE = shot((1.6, 0.35, 2.5), (1.6, -1.0, 2.52), 58, 0.0, 0.0)                    # into the black hole
SH_RISE = shot((1.62, 0.25, 2.35), (1.55, 1.8, 3.4), 62, 0.0, 0.0)                    # (loop) up out of the hole (no longer used: FINAL cuts)
SH_BOARD_W = shot((0.81, 1.52, 8.06), (1.15, 1.45, 9.9), 56, 0.0, 0.0)              # FINAL: 0.5 m back from SH_BOARD, pushes in to frame 0
# cellar
SH_TOP = shot((1.35, 1.2, 33.95), (0.0, 1.55, 31.85), 62, 0.0, 0.01)               # from the cellar floor: the knight comes down the stairs from the bright hatch
SH_FACE = shot((1.45, 1.15, 34.8), (-0.9, 0.8, 34.8), 60, 0.01, 0.02)             # side-on from the right (the sign wall stays behind the lens)
SH_DOOR = shot((1.3, 1.5, 33.3), (1.4, 1.0, 37.4), 60, 0.008, 0.03)               # the back door: Bob + the crate (the knight stays out of frame left)
SH_CRATE = shot((0.35, 1.4, 34.1), (0.75, 0.45, 36.4), 60, 0.01, 0.02)             # the rats hop out and queue
SH_SIGN = shot((0.9, 1.0, 32.9), (2.55, 1.72, 34.45), 62, 0.006, 0.02)             # the signing under the WITHOUT RATS sign (low: heads stay under it)
SH_HIT = shot((1.55, 1.2, 34.95), (-0.9, 0.8, 34.95), 64, 0.008, 0.02)             # side-on from the right: the swing, LEVEL UP!, the stopwatch rat
SH_CLIMB = shot((0.05, 2.25, 31.55), (0.0, 3.2, 30.85), 66, 0.0, 0.0)               # up into the bright hatch
CAM_T = CamPath([(0, 0, SH_BOARD), (0.0, 1.7, SH_BAR), (4.45, 5.6, SH_BACK, dict(arc=0.3)), (5.9, 6.7, SH_HOLE), (7.2, T_DOWN, SH_DIVE)])
CAM_L = CamPath([(0, 0, SH_BOARD_W), (T_UP + 0.05, DUR, SH_BOARD)])               # ends exactly on frame 0 (the loop)
CAM_C = CamPath([(0, 0, SH_TOP), (T_DOWN, T_DOWN + 0.01, SH_TOP), (8.55, 9.4, SH_FACE), (11.2, 12.0, SH_DOOR), (13.15, 13.9, SH_CRATE),
                 (16.55, 17.35, SH_SIGN), (21.1, 22.2, SH_HIT)])
def cam_at(t):
    if t < T_DOWN: return CAM_T(t)
    if t >= T_UP: return CAM_L(t)
    return CAM_C(t)

# ======================= render =======================
RND = Renderer(W, H, fog=TI.FOG)
def lights(t, sh):
    if place(t) == 'tavern':
        L = TI.lights(t)
        L.append(((sh['cam'][0], sh['cam'][1] + 1.2, sh['cam'][2]), (255, 236, 214), 0.55))
        return L
    L = cellar_lights(t); L.append(((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 232, 210), 0.75))
    if T_LVL[0] <= t < T_LVL[1]: L.append(((0.1, 1.6, 34.4), (255, 236, 150), 1.4 * win(t, *T_LVL, 0.3)))
    return L
WALL_TEX = text_tex([('WITHOUT RATS:', (255, 226, 160), 2, 8), ('PLAYERS DIE', (255, 120, 90), 2, 32), ('IN 4 SECONDS', (255, 120, 90), 2, 52)], (170, 72))
T_DECALS = [kit_decal(d) for d in TI.DECALS]
C_DECALS = [(SIGN_W, WALL_TEX, dict(light=True, front=(-1, 0, 0), kmin=0.75, kmax=1.3))]
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP = knight_faces(t); IQ, IP, ivis = keeper_faces(t)
    if place(t) == 'tavern':
        layers = [TSTATIC, TI.dynamic(t), trapdoor(HATCH_C, HATCH_YAW, hatch_u(t), HATCH_S), KQ, IQ]
        fr = Frame3D(RND, sh, layers, lights(t, sh), fog=TI.FOG_RANGE, ambient=TI.AMBIENT)
        fr.BP = None; fr.crate = None
    else:
        BQ, BP = bob_faces(t); CQ, crate = crate_faces(t) if t >= T_BOB[0] - 0.1 else ([], None)
        layers = [CSTATIC, cellar_dynamic(t), KQ, IQ, BQ, CQ, rat_faces(t), poof_faces(t)]
        if T_HIT - 0.05 <= t < T_HIT + 0.25:                                                   # the slash arc
            u = seg01(t, T_HIT - 0.05, T_HIT + 0.25); c = RAT0 + np.array([0, 0.55, -0.2])
            for k in range(6):
                a0 = -1.0 + 2.0 * k / 6; a1 = -1.0 + 2.0 * (k + 1) / 6; r = 0.55
                p0 = c + np.array([r * math.sin(a0), r * math.cos(a0) * 0.6, 0]); p1 = c + np.array([r * math.sin(a1), r * math.cos(a1) * 0.6, 0])
                layers.append([dict(quad([tuple(p0), tuple(p1), tuple(p1 + np.array([0, -0.06, 0])), tuple(p0 + np.array([0, -0.06, 0]))], (255, 250, 220), True), wind=None)] if u < 0.8 else [])
        fr = Frame3D(RND, sh, layers, lights(t, sh), fog=(9.0, 22.0), ambient=0.22)
        fr.BP = BP; fr.crate = crate
    fr.KP, fr.IP, fr.ivis = KP, IP, ivis
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('LVL 1: ', WHT), ('5 RATS', YEL)]], 0.0, 3.0, 0.045, sc=12, pop=False)               # 0:00 hook: one glance
QUESTION = BigText([[('WHAT WAS YOUR FIRST', WHT)], [('LVL 1 ENEMY?', YEL)]], Q_T0, 1e9, 0.1805, sc=5, gap=6)  # 2 rows inside 18-22 %
SUBS = voice_subs(SLUG, VOICE, hil=('dragons', 'basement', 'five', 'rats', 'panicked', 'hero', 'rodents', 'infestation', 'backstage', 'tuesday',
                                    'level-one', 'forest', 'wolf', 'four', 'monsters', 'unionized', 'interns', 'level', 'up', 'tavern', 'remember'),
                  line_y={'02_setup': 0.79, '04_mid_beat': 0.78, '05_twist': 0.79})   # tools/qa/sub_place.py: faces low in those shots + the crate label
DELIV = Card('WEEKLY DELIVERY card', [('WEEKLY DELIVERY:', GOLD, 2), ('5 RATS', WHT, 3)], *CARD_DELIV, cx=0.5, y=0.12)
LVL_T = BigText([[('LEVEL UP!', GOLD)]], T_LVL[0], T_LVL[1], 0.115, sc=9)
def ui(t, fr):
    cv = Canvas(); DELIV.draw(cv, t)
    if LABEL_RAT[0] <= t < LABEL_RAT[1] and place(t) == 'cellar':                     # LVL 1 RAT (2 HP) above the giant rat
        a = sm(seg01(t, LABEL_RAT[0], LABEL_RAT[0] + 0.15)) * (1 - sm(seg01(t, LABEL_RAT[1] - 0.12, LABEL_RAT[1])))
        if a > 0.3:
            hp = rat_head(RAT0, PI + 0.1, RAT0_S) + np.array([0, 0.5, 0])
            b = label_at(cv, fr, hp, 'LVL 1 RAT', (255, 236, 200), 2, dy=-14, name='LVL 1 RAT label')
            if b is not None:
                x = int(b[0] * CW); y = int(b[3] * CH) + 3; w = int((b[2] - b[0]) * CW)
                cv.d.rectangle([x - 1, y - 1, x + w + 1, y + 6], fill=(0, 0, 0, 255)); cv.d.rectangle([x, y, x + w, y + 5], fill=(230, 40, 40, 255))
                cv.ot('(2 HP)', x + w // 2 - font.width('(2 HP)', 1) // 2, y + 9, (255, 150, 130), 1, o=1)
                cv.boxes.append(('LVL 1 RAT label', (b[0], b[1], b[2], (y + 18) / CH)))
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    decs = T_DECALS if place(t) == 'tavern' else C_DECALS + ([(crate_label_corners(*fr.crate), CRATE_TEX, dict(light=True, front=fr.crate[1] @ np.array([0, 0, 1.0]), kmin=0.8, kmax=1.3))] if fr.crate else [])
    for c, tex, kw in decs: arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr)
    for b in (TITLE_T, LVL_T, QUESTION): arr = b.apply(arr, t)
    k = max(win(t, T_DOWN - 0.22, T_DOWN + 0.18, 0.2) * 1.0, 0.0)                    # the dive: black
    if k > 0: arr = fade(arr, min(1.0, k * 1.15), (0, 0, 0))
    if SUBS is not None: arr = SUBS.apply(arr, t)                                     # (FINAL: no warm wash at the cut any more)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    decs = T_DECALS if place(t) == 'tavern' else C_DECALS
    for c, tex, kw in decs: arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the knight with his sword drawn in front of the URGENT: 5 RATS board, red rat eyes glowing in the shadow under a table"""
    P = body.Performer(KS, [(-5.0, dict(K_READY, face=('determined', dict(press=0.9, eyes=1.05))))]).at(1.0)
    P['base'] = (0.2, 0.0, 8.45); P['yaw'] = PI + 0.35; P['cape_t'] = 1.0
    KQ = knight_q(P, sword=hd.Ry(P['yaw']) @ nz(V((0.05, 0.75, 1.0))))
    eyes = []
    for (x, y, z, s_) in ((-0.8, 0.2, 8.45, 1.0), (-0.45, 0.15, 8.75, 0.85), (-1.1, 0.13, 8.85, 0.8)):      # glowing rat eyes low in a shadow pool
        for sx in (-1, 1): eyes += hd.ellip((x + sx * 0.06 * s_, y, z), hd.Ry(0.4), (0.03 * s_, 0.035 * s_, 0.012), 5, 3, (255, 40, 30))
    for f in eyes: f['emit'] = True
    eyes += hd.decal((-0.8, 0.004, 8.65), (0, 1, 0), (0, 0, 1), 1.2, 0.9, (16, 9, 6), emit=True)                     # the dark shadow they sit in
    sh = shot((-0.35, 1.0, 6.2), (0.75, 1.45, 9.9), 58)
    fr = Frame3D(RND, sh, [TSTATIC, TI.dynamic(1.0), trapdoor(HATCH_C, HATCH_YAW, 0.0, HATCH_S), KQ, eyes],
                 TI.lights(1.0) + [((0.6, 2.0, 7.0), (255, 226, 200), 0.7)], fog=TI.FOG_RANGE, ambient=TI.AMBIENT)
    arr = final_rgb(fr.img)
    for c, tex, kw in T_DECALS: arr = decal(arr, fr, c, tex, **kw)
    rgb, a, box_ = big_text_layer([[('BASEMENT RATS', WHT)], [('AGAIN?', YEL)]], 11, int(FH * 0.6), outline=14)
    assert 0.2 <= box_[1] and box_[3] <= 0.8, box_
    arr = arr * (1 - a[..., None]) + rgb * a[..., None]
    os.makedirs(os.path.dirname(out), exist_ok=True); Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(out); return out, box_
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    for nm, b in (('question', QUESTION), ('LEVEL UP!', LVL_T), ('hook text', TITLE_T)):
        if b.on(t): boxes.append((nm, b.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    if fr.crate:                                                                          # the TUTORIAL RATS label (part of the joke): keep it clear
        pr = [fr.proj(np.asarray(c_, float)) for c_ in crate_label_corners(*fr.crate)]
        if all(q is not None for q in pr):
            xs = [q[0] / W for q in pr]; ys = [q[1] / H for q in pr]
            if max(xs) > 0 and min(xs) < 1 and max(ys) > 0 and min(ys) < 1: boxes.append(('3D crate label', (max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys)))))
    heads = [('knight', head_c(fr.KP), 0.2)]
    if fr.ivis: heads.append(('innkeeper', head_c(fr.IP), 0.22))
    if fr.BP is not None: heads.append(('bob', head_c(fr.BP), 0.22))
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, (), seed=9); rng = np.random.default_rng(12); n = m.n; tt = m.t
    tav = ((tt < T_DOWN) | (tt >= T_UP)).astype(float); cel = 1 - tav
    k_ = int(0.25 * SR); env = lambda x: np.convolve(x, np.ones(k_) / k_, mode='same') if False else x
    # ---- beds: tavern (fire + murmur + clinks), cellar (low drone + drips)
    fire = np.zeros(n)
    for k in range(int(DUR * 6)):
        t0 = rng.uniform(0, DUR - 0.1); d = rng.uniform(0.01, 0.03); x = m.T(d); i = int(t0 * SR)
        seg_ = m.bp(m.noise(d, 2000 + k), 900, 7000) * np.exp(-x * 160) * rng.uniform(0.02, 0.06); j = min(n, i + len(seg_)); fire[i:j] += seg_[:j - i]
    fire += m.lowpass_long(rng.normal(0, 1, n), 40, 300) * 0.05
    murmur = m.lowpass_long(rng.normal(0, 1, n), 180, 700) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * tt) * np.sin(2 * np.pi * 0.13 * tt + 1))
    m.bed += (fire + murmur) * tav + fire * 0.25 * cel
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 30, 180) * 0.08 * cel
    for k, t0 in enumerate(np.arange(0.9, T_DOWN, 1.7)): m.clink(t0 + 0.3 * hsh(k, 1), 0.02, 700 + k, 2200 + 600 * hsh(k, 2))
    for k, t0 in enumerate(np.arange(T_DOWN + 0.6, T_UP, 2.1)):
        x = m.T(0.18); m.put('fx', np.sin(2 * np.pi * (1300 + 700 * np.exp(-x * 40)) * x) * np.exp(-x * 30), t0 + 0.4 * hsh(k, 3), 0.025)
    # ---- music: a jaunty 8-bit tavern jig (6/8) upstairs, a tense low pulse at the face-off, a cheeky march for the delivery, the LEVEL UP fanfare
    st = 60 / 150
    jig = [72, 76, 79, 76, 72, 67, 69, 72, 74, 72, 69, 67]; bassj = [48, 55, 52, 55]
    def tavern_jig(a, b, v=1.0):
        k = int(math.ceil(a / (st / 3)))
        while k * st / 3 < b:
            t0 = k * st / 3
            m.tone(t0, jig[k % 12], st / 3 * 0.85, 0.022 * v, 'tri', dec=4, buf='mus')
            if k % 3 == 0: m.tone(t0, bassj[(k // 3) % 4], st * 0.9, 0.03 * v, 'sq', duty=0.25, dec=5, buf='mus')
            k += 1
    tavern_jig(0.0, T_DOWN - 0.25); tavern_jig(T_UP + 0.1, DUR + 0.1, 0.8)
    for k in range(int((11.4 - 8.0) / 0.5)): m.tone(8.0 + k * 0.5, 40, 0.3, 0.05, 'sq', duty=0.5, dec=6, buf='mus'); m.nb(8.0 + k * 0.5, 0.05, 40, 200, 0.06, 800 + k, buf='mus')
    march = [67, 67, 72, 67, 64, 67, 60, None]; bassm = [43, 50]
    for k in range(int((22.4 - 11.5) / 0.25)):
        t0 = 11.5 + k * 0.25; mm = march[k % 8]
        if mm is not None: m.tone(t0, mm, 0.18, 0.02, 'sq', duty=0.125, dec=6, buf='mus')
        if k % 2 == 0: m.tone(t0, bassm[(k // 2) % 2], 0.22, 0.03, 'tri', dec=5, buf='mus')
        if k % 4 == 2: m.nb(t0, 0.03, 3000, 9000, 0.015, 900 + k, buf='mus')
    m.put('fx', sfx.level_up(1.6, 9), T_LVL[0] - 0.05, 0.12)
    for k, mm in enumerate((72, 76, 79, 84)): m.tone(T_LVL[0] + k * 0.09, mm, 0.25 if k < 3 else 0.8, 0.04, 'sq', duty=0.25, dec=4 if k < 3 else 2, buf='mus')
    m.pad(T_LVL[1] - 0.3, T_UP + 0.1, [55, 59, 62, 67], 0.016)
    # ---- sfx
    m.creak(T_HATCH[0], T_HATCH[1] - T_HATCH[0] + 0.1, 0.06, 300, 1001); m.thud(T_HATCH[1], 90, 0.07, 0.3, 1002)
    for k in range(4): m.thud(T_TOHATCH[0] + 0.1 + k * 0.3, 110, 0.04, 0.18, 1010 + k)
    for k in range(6): m.thud(T_DESC[0] + 0.15 + k * 0.38, 95 - 4 * k, 0.05, 0.2, 1020 + k); m.creak(T_DESC[0] + 0.2 + k * 0.38, 0.18, 0.02, 420 + 20 * k, 1030 + k)
    m.whoosh(T_DOWN - 0.35, 0.5, 0.05, 1040, 200, 1500)
    for k in range(3): m.thud(T_STAIRS[0] + 0.1 + k * 0.3, 85, 0.05, 0.2, 1050 + k); m.creak(T_STAIRS[0] + 0.12 + k * 0.3, 0.15, 0.02, 380, 1060 + k)
    m.put('fx', sfx.slash(0.28, 1070), T_DRAW[0] + 0.05, 0.05); m.clink(T_DRAW[0] + 0.25, 0.04, 1071, 3100)
    def squeak(t0, v=0.05, f=2600, seed=0):
        x = m.T(0.12); r = np.random.default_rng(seed); ff = f * (1 + 0.25 * np.sin(2 * np.pi * r.uniform(18, 30) * x)) * (1 + 0.3 * x / 0.12)
        m.put('fx', np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * x / 0.12) ** 2, t0, v)
    squeak(8.7, 0.05, 2400, 1); squeak(9.6, 0.04, 2800, 2); squeak(10.6, 0.035, 2500, 3)
    m.creak(T_DOOR[0], T_DOOR[1] - T_DOOR[0] + 0.2, 0.07, 260, 1080)
    tt_ = T_BOB[0] + 0.1; k = 0
    while tt_ < T_BOB[1]: m.thud(tt_, 120, 0.04, 0.14, 1090 + k); m.creak(tt_ + 0.05, 0.1, 0.012, 500, 1095 + k); tt_ += 0.24; k += 1
    m.thud(T_SET[1], 70, 0.12, 0.35, 1100); m.creak(T_LID[0] - 0.05, 0.45, 0.08, 330, 1101)
    for i, t0 in enumerate(T_RATS): squeak(t0 + 0.05, 0.06, 2600 + 300 * (i % 3), 1110 + i); m.thud(t0 + 0.36, 160, 0.03, 0.1, 1120 + i)
    for k, mm in enumerate((84, 88)): m.tone(CARD_DELIV[0] + k * 0.06, mm, 0.1, 0.03, 'sq', duty=0.25, dec=14, buf='ui')
    for k in range(6): m.thud(T_KEEP_IN[0] + 0.2 + k * 0.35, 95, 0.025, 0.15, 1130 + k)
    for k in range(9): m.nb(T_SIGN[0] + 0.15 + k * 0.18, 0.08, 3000, 9000, 0.03, 1140 + k)                      # quill scratches
    for k in range(int((T_NEXT[0] - T_WATCH) / 0.5)): m.tick(T_WATCH + 0.4 + k * 0.5, 0.03, 3600)                 # the stopwatch ticks
    m.tone(T_NEXT[0] + 0.25, 96, 0.05, 0.05, 'sq', dec=40); m.tick(T_NEXT[0] + 0.25, 0.06, 2400)                   # click!
    m.whoosh(T_WIND[0], 0.3, 0.04, 1150); m.put('fx', sfx.slash(0.28, 1151), T_SWING[0], 0.12); m.thud(T_HIT, 140, 0.12, 0.2, 1152)
    squeak(T_HIT + 0.02, 0.07, 3200, 1153); m.put('fx', sfx.poof(0.45, 1154), T_POOF[0] + 0.02, 0.1)
    m.nb(T_NEXT[1] - 0.2, 0.6, 200, 1200, 0.02, 1160)                                                               # the sigh (breath)
    m.whoosh(T_UP - 0.35, 0.6, 0.05, 1170, 300, 3000); m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'tvr', SLUG)
