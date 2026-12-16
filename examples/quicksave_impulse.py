"""WHY DO RPG PLAYERS QUICKSAVE IN PEACEFUL TOWNS? (quicksave_impulse, 13 Dec 2026, Enes's brief "3 new Shorts", episode 1).
Set: scenes/village_square (bright daytime green + white cottages + blue sky) - the opposite of the dark green / amber / navy batch.
Cast: the series knight; a smiling farmer (assets/village_folk FARMER), the blacksmith (SMITH), maid / baker / elder behind round shields,
2 cube chickens (assets/cube_chicken), the tavern cat with a tiny dagger (assets/tavern_cat), 12 angry town guards (assets/town_guard).
Visual joke without sound: a giant glowing blue floppy spins over the hero's head the second he quicksaves; the whole village
reads it as a threat (VILLAGE PROTOCOL board: 1. LOCK DOORS 2. HIDE CHICKENS 3. RUN ON F5 4. NEVER MENTION SKYRIM).
Baits (CLAUDE.md s.9): count slip SAVE #2 -> SAVE #4 (no #3), pause-to-read board 1.0 s, blue PS1 two-choice box, a jab at quicksavers.
One take: the camera glides between the beats; the LOADING SAVE... blue screen is the only wipe (the reset), the loop cut goes to frame 0.
    python examples/quicksave_impulse.py timings | TEST=0,3.2,12 python examples/quicksave_impulse.py | PART=qa python examples/quicksave_impulse.py
    bash tools/short_final.sh quicksave_impulse qsi"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.village_square as VS
from scenes import kit
from assets.cube_chicken import chicken, head_point as chick_head
from assets.tavern_cat import cat
from assets.save_floppy import floppy
from assets.village_folk import FARMER, MAID, BAKER, ELDER, SMITH, folk, smith, hammer, round_shield, epic_sword
from assets.town_guard import GUARD, town_guard
from nightkit import sfx, fx as FX

SLUG = 'quicksave_impulse'; TITLE = 'Why do RPG players quicksave in peaceful towns?'
BEATS = [('01_hook', 0.05, 2.6, 'knight frozen nose-to-nose with a smiling villager, giant blue floppy spinning over his head, SAVE #1', ''),
         ('02_setup', 2.7, 6.8, 'sunny fountain, blacksmith hammering, 2 cube chickens; the knight behind, hand on his hilt', ''),
         ('03_double_save', 6.9, 11.2, 'zoom into his face, he squints and saves again: 2nd floppy, SAVE #2', ''),
         ('04_midbeat', 11.3, 16.0, 'lockdown: windows boarded TAK-TAK, villager runs with a chicken, tavern cat pulls a dagger; VILLAGE PROTOCOL board slams in', ''),
         ('05_roast', 16.1, 21.5, 'over the shoulder: the new purple-gold sword raised, the villagers tremble behind shields', ''),
         ('06_payoff', 21.6, 26.7, 'he taps one chicken: SAVE #4 flashes, 12 guards fill the screen, CRT flash LOADING SAVE...', ''),
         ('07_loop', 27.05, 30.2, 'all reset: he waves, the villager steps back; blue PS1 choice box WHY DID YOU QUICKSAVE?', '')]
VOICE_ANCHORS = {'02_setup': 2.7, '03_double_save': 6.9, '04_midbeat': 11.3, '05_roast': 16.1, '06_payoff': 21.6}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}     # speech start / end per line
_WORDS = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json'), encoding='utf-8')) if VOICE and os.path.exists(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default):
    """absolute time of a spoken word (Whisper on the clean clip, tools/tts/clip_words.py); default when there is no voice yet"""
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-').startswith(word): return _CLIP0[lid] + a
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py qsv, seed 3000, one pass)'))

# ======================= beats (from the voice) =======================
S2, S3, S4, S5, S6, S7 = (VS_[k][0] for k in ('02_setup', '03_double_save', '04_midbeat', '05_roast', '06_payoff', '07_loop'))
E6 = VS_['06_payoff'][1]
T_SAVE1 = -0.1                                  # the first floppy is already popping at frame 0
T_LEAVE = S2 - 0.2                              # the farmer walks off to the fountain
T_HILT = S2 + 0.4                               # the knight puts his hand on the hilt
T_SAVE2 = word_t('03_double_save', 'second', S3 + 0.55)                             # "...hits quicksave a second time" (2nd floppy, SAVE #2)
T_ALARM = S3 + 0.35                             # the music turns tense (brief: 7.2 s)
T_BOARDS = [S4 + 0.15 + 0.22 * k for k in range(10)]       # windows boarded one after another (TAK-TAK)
T_SIGN = word_t('04_midbeat', 'lockdown', S4 + 0.75) - 0.1                              # VILLAGE PROTOCOL slams into the ground (on screen 1.0 s readable: SIGN_READ)
SIGN_READ = (T_SIGN + 0.12, T_SIGN + 1.12)
T_CAT = word_t('04_midbeat', 'pulls', S4 + 3.55)                               # "...even the tavern cat pulls a dagger"
T_DRAW = S5 - 0.25                              # the new sword in his hand (SHING)
T_TAP = word_t('06_payoff', 'tap', S6 + 0.55) - 0.1                               # the tip touches one chicken (BWAAK) - SAVE #4 flashes
T_GUARDS = T_TAP + 0.45                         # the 12 guards rush in
T_LOAD = word_t('06_payoff', 'reload', E6 - 1.05) - 0.05                              # CRT collapse + LOADING SAVE... ("reload save")
T_RESET = T_LOAD + 0.5                          # back in the sunny square, everything as at frame 0
Q_T0 = DUR - 2.85                               # the choice box (2.6-3.0 s)
POPUPS = [('VILLAGE PROTOCOL board', T_SIGN, SIGN_READ[1] + 0.4), ('LOADING SAVE screen', T_LOAD, T_RESET), ('closing question', Q_T0, DUR)]

# ======================= places =======================
FC = VS.FC
K0 = (1.4, 9.0)                                 # the knight's spot (behind the fountain, seen from the plaza front)
K_YAW0 = 1.9
V0 = (K0[0] + 0.62 * math.sin(K_YAW0), K0[1] + 0.62 * math.cos(K_YAW0))     # the farmer, nose to nose with him
V_YAW0 = K_YAW0 - PI - 0.45                     # (turned a little to the lens: his smile reads)
K_YAW1 = K_YAW0 + 0.3                           # the knight, a little to the lens too
K_YAW_PLAZA = PI - 0.25                         # facing the plaza (the camera side)
CHICKS = [((0.55, 4.0), 0.4), ((-1.15, 3.3), 2.6)]                       # the two chickens of the setup (peck round the fountain)
TAP_CHICK = (1.1, 8.25)                                                    # the chicken by his feet that he taps
GROUP = [(MAID, (-0.95, 10.75), 0.0), (BAKER, (-0.2, 11.25), 0.1), (ELDER, (0.55, 11.0), 0.2), (SMITH, (-0.45, 11.95), 0.3)]   # behind shields (05), out of the panic shot
G_C = (-0.2, 11.2)

# ======================= the knight =======================
A_ = body.arm
FROZEN = dict(r=A_(0.33, 0.12, 0.2, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='spread'), l=body.mirror(A_(0.26, -0.3, 0.12, fingers='spread')),
              lean=-0.04, head=(0.0, -0.05, 0.0), face=('neutral', dict(eyesR=1.3, eyesL=1.3, browR=0.9, browL=0.9, open=0.0, press=0.5)))
WAIT = dict(r=A_(-0.02, -0.4, 0.18, palm=(0, 0, -1), pole=(1, -0.4, 0.3), fingers='fist'), l=body.mirror(body.REST), lean=0.02,
            face=('determined', dict(eyesR=0.8, eyesL=0.8)), osc=[('head', 0, 0.18, 0.35)])
SQUINT = dict(WAIT, face=('deadpan', dict(eyesR=0.3, eyesL=0.3, browR=-0.5, browL=-0.5, press=0.9)), lean=0.12, osc=[])
INSPECT = dict(r=A_(0.12, 0.08, 0.36, palm=(-1, 0.2, 0.2), pole=(1, -0.8, -0.3), fingers='fist'), l=body.mirror(A_(0.2, -0.38, 0.05)),
               lean=-0.05, head=(0.1, -0.12, 0.0), face=('proud', dict(eyesR=0.8, eyesL=0.8)), osc=[('head', 0, 0.08, 0.5)])
LOWER = dict(INSPECT, r=A_(0.2, -0.3, 0.32, palm=(-1, 0.2, 0.2), pole=(1, -0.8, -0.3), fingers='fist'), head=(0.0, 0.35, 0.0), lean=0.08,
             face=('neutral', dict(eyesR=1.0, eyesL=1.0)), osc=[])
OOPS = dict(LOWER, face=('shocked', dict(eyes=1.25)), lean=-0.04, head=(0.0, 0.1, 0.0))
SURROUND = dict(body.GESTURES['hands_up'], face=('scared', {}))
WAVE = dict(body.GESTURES['wave'])
KPERF = body.Performer(KS, [(-5.0, FROZEN), (T_HILT - 0.45, WAIT, dict(blend=0.45)), (T_SAVE2 - 0.35, SQUINT, dict(blend=0.3)),
                            (S4 + 1.5, WAIT, dict(blend=0.4)), (T_DRAW, INSPECT, dict(blend=0.45)), (S6 - 0.1, LOWER, dict(blend=0.55)),
                            (T_TAP + 0.08, OOPS, dict(blend=0.15)), (T_GUARDS + 0.3, SURROUND, dict(blend=0.65)),
                            (T_RESET, FROZEN, dict(blend=0.02)), (T_RESET + 0.35, WAVE, dict(blend=0.4)), (DUR - 0.45, FROZEN, dict(blend=0.4))], seed=31)
def kyaw(t):
    if t < T_HILT - 0.6 or t >= T_RESET: return K_YAW1 if t < T_RESET + 0.2 else angl(K_YAW1, K_YAW1 + 0.15, sm(seg01(t, T_RESET + 0.2, T_RESET + 0.8)))
    y = angl(K_YAW1, K_YAW_PLAZA, sm(seg01(t, T_HILT - 0.6, T_HILT + 0.2)))
    if t >= S5 - 0.6: y = angl(y, ang_to((K0[0], 0, K0[1]), (G_C[0], 0, G_C[1])), sm(seg01(t, S5 - 0.6, S5)))          # turns to the trembling villagers
    if t >= S6 - 0.3: y = angl(y, ang_to((K0[0], 0, K0[1]), (TAP_CHICK[0], 0, TAP_CHICK[1])) + 0.25, sm(seg01(t, S6 - 0.3, S6 + 0.3)))
    return y
def kstate(t):
    P = KPERF.at(t); P['base'] = (K0[0], 0.0, K0[1]); P['yaw'] = kyaw(t); P['cape_t'] = t
    if t < 0.5:                                                                                  # frame 0: the freeze judder
        P['base'] = (K0[0] + 0.012 * math.sin(t * 90) * (1 - t / 0.5), 0.0, K0[1])
    if T_HILT - 0.5 <= t < T_DRAW + 0.1:                                                         # right hand on the hilt at his left hip
        w = sm(seg01(t, T_HILT - 0.5, T_HILT)) * (1 - sm(seg01(t, T_DRAW - 0.2, T_DRAW + 0.1)))
        if T_SAVE2 - 0.75 <= t < T_SAVE2 + 0.9: w *= 1 - win(t, T_SAVE2 - 0.75, T_SAVE2 + 0.9, 0.6)     # the save "button": hand up to the temple
        set_hand(KS, P, 'r', hilt_pt(P) + np.array([0, 0.03, 0]), w, 'fist')
    if T_SAVE2 - 0.75 <= t < T_SAVE2 + 0.9:                                                      # taps his temple = "save"
        ch, RW = chest_frame(KS, P); set_hand(KS, P, 'r', ch + RW @ np.array([0.12, 0.42, 0.18]), win(t, T_SAVE2 - 0.75, T_SAVE2 + 0.9, 0.6), 'point')
    return P
def hilt_pt(P):
    pel = np.asarray(P['base'], float) + hd.Ry(P['yaw']) @ np.array([-0.2, 0.98, 0.12]); return pel
def scabbard_q(P, empty=False):
    """the old sword in its scabbard at the left hip (hilt up-front, sheath down-back)"""
    a = hilt_pt(P); R = hd.Ry(P['yaw']); d = R @ nz(np.array([0.0, -1.0, -0.55]))
    Q = tag(hd.limb(tuple(a), tuple(a + d * 0.8), 0.035, 0.028, (70, 46, 30), n=5, m=1), 'leather')
    if not empty:
        Q += tag(hd.limb(tuple(a), tuple(a - d * 0.16), 0.017, 0.017, (80, 50, 34), n=5, m=1), 'leather')
        Q += tag(hd.bx(a - d * 0.01, np.column_stack([R @ np.array([1.0, 0, 0]), d, np.cross(R @ np.array([1.0, 0, 0]), d)]), (0.07, 0.012, 0.016), (170, 140, 80)), 'metal')
    return Q
def sword_dir(P, t):
    """the new sword: up and a little forward while he admires it, lowered to the chicken for the tap"""
    R = hd.Ry(P['yaw']); up = R @ nz(np.array([0.05, 1.0, 0.35]))
    low = nz(np.array([TAP_CHICK[0], 0.32, TAP_CHICK[1]]) - grip_pt(P, 'r', 0.05, 0.0))
    if t >= S6 - 0.1: up = nz(np.array(lerp3(tuple(up), tuple(low), sm(seg01(t, S6 - 0.1, T_TAP)))))
    if t >= T_GUARDS + 0.35: up = nz(np.array(lerp3(tuple(low), tuple(R @ nz(np.array([0.3, 0.6, 0.4]))), sm(seg01(t, T_GUARDS + 0.35, T_GUARDS + 0.7)))))
    return up
def knight_faces(t):
    P = kstate(t); Q = knight_q(P); X = dict(tip=None)
    has_new = T_DRAW <= t < T_RESET
    Q += scabbard_q(P)
    if has_new:
        g = grip_pt(P, 'r', 0.05, 0.0); d = sword_dir(P, t); cam = np.asarray(cam_at(t)['cam'], float)
        Q += epic_sword(g, d, cam - g, t, length=1.0)                           # the flat of the blade turned to the lens
        X['tip'] = g + d * 1.0
    return Q, P, X

# ======================= the farmer (hook + loop) =======================
F_SMILE = dict(r=body.REST, l=body.mirror(body.REST), face=('proud', dict(eyesR=0.75, eyesL=0.75)), lean=0.06, osc=[('head', 2, 0.05, 0.7)])
F_SUSP = dict(r=A_(0.2, -0.2, 0.25, palm=(0, 0, 1), fingers='open'), l=body.mirror(A_(0.2, -0.2, 0.25, palm=(0, 0, 1), fingers='open')),
              lean=-0.1, face=('scared', dict(eyesR=0.7, eyesL=0.95)), head=(0.15, 0.0, 0.1))
V_AWAY = (1.6, 4.2)                             # he waits by the fountain (out of every later shot)
FARM = Actor(FARMER, [(-5.0, F_SMILE), (T_LEAVE + 0.4, dict(F_SMILE, face='laughing'), dict(blend=0.4)), (T_RESET, F_SMILE, dict(blend=0.02)),
                      (S7 + 0.5, F_SUSP, dict(blend=0.4))],
             [(0.0, V0), (T_LEAVE, V0), (T_LEAVE + 1.6, (2.5, 6.8)), (T_LEAVE + 3.4, V_AWAY), (T_RESET - 0.01, V_AWAY), (T_RESET, V0), (S7 + 0.6, V0), (S7 + 1.35, (V0[0] + 0.45, V0[1] + 0.2))],
             stride=0.26, seed=41, yaw0=V_YAW0, faces=[(T_LEAVE + 3.45, ang_to((V_AWAY[0], 0, V_AWAY[1]), (4.0, 0, 2.4)))])
def farmer_q(t):
    P = FARM.P(t)
    if t >= T_RESET: P['yaw'] = V_YAW0 if t < S7 + 0.6 else angl(V_YAW0, V_YAW0, 1.0)            # backs away still facing the knight
    if t < T_LEAVE + 0.1: P['yaw'] = V_YAW0
    return folk(FARMER, P), P

# ======================= the blacksmith (setup), the chickens, the cat =======================
SM_POS = (-2.7, 5.18)
SM_UP = dict(r=A_(0.2, 0.1, 0.3, palm=(-1, 0, 0), pole=(1, -0.5, -0.4), fingers='fist'), l=body.mirror(A_(0.18, -0.25, 0.3, fingers='fist')),
             lean=0.15, face=('determined', {}))
SM_DOWN = dict(SM_UP, r=A_(0.12, -0.15, 0.45, palm=(-1, 0, 0), pole=(1, -0.6, -0.2), fingers='fist'), lean=0.3)
def smith_state(t):
    keys = [(-5.0, SM_UP)]; k = 0; tt = 0.0
    while tt < DUR:
        keys.append((tt + 0.0, SM_DOWN, dict(blend=0.3))); keys.append((tt + 0.34, SM_UP, dict(blend=0.4))); tt += 0.8
    return keys
SMITH_P = body.Performer(SMITH, smith_state(0), seed=51)
HAMMER_HITS = [tt + 0.26 for tt in np.arange(0.0, DUR, 0.8)]
def smith_q(t):
    if t >= S4 + 0.6 and t < T_RESET: return [], None                     # he is with the others behind the shields (gone once the panic shot hides him)
    P = SMITH_P.at(t); P['base'] = (SM_POS[0], 0.0, SM_POS[1]); P['yaw'] = PI - 0.15
    Q = smith(P); g = grip_pt(P, 'r', 0.05, 0.0); Q += hammer(g, P['_RW'] @ nz(np.array([0.0, 0.2, 1.0])))
    return Q, P
def chicks_q(t):
    Q = []; heads = []
    if t < S4 + 0.2 or t >= T_RESET:                                           # pecking round the fountain
        for i, ((x, z), y) in enumerate(CHICKS):
            xx = x + 0.25 * math.sin(t * 0.5 + i); zz = z + 0.15 * math.cos(t * 0.4 + i)
            Q += chicken((xx, 0, zz), y + 0.4 * math.sin(t * 0.5 + i), t, 'peck', 1.25, seed=i)
    elif t < S5:                                                               # evacuated: they run off (panic)
        for i, ((x, z), y) in enumerate(CHICKS):
            u = (t - S4 - 0.2); xx = x + (2.5 if i == 0 else -2.0) * u; zz = z - 1.2 * u
            Q += chicken((xx, 0, zz), (PI / 2 if i == 0 else -PI / 2) - 0.4, t, 'panic', 1.25, seed=i)
    # the tap chicken by his feet (there from the setup on, out of the hook's frame), flies up when tapped
    if t < T_TAP: Q += chicken((TAP_CHICK[0], 0, TAP_CHICK[1]), 2.4, t, 'peck', 1.25, seed=7)
    elif t < T_RESET:
        u = t - T_TAP; hop = max(0.0, 0.9 * u - 2.2 * u * u) if u < 0.42 else 0.0
        Q += chicken((TAP_CHICK[0] + 0.5 * min(u, 0.6), hop, TAP_CHICK[1] - 0.6 * min(u, 0.6)), 2.4 + 6 * min(u, 0.5), t, 'panic', 1.25, seed=7)
    else: Q += chicken((TAP_CHICK[0], 0, TAP_CHICK[1]), 2.4, t, 'peck', 1.25, seed=7)
    return Q
RUN_CHICK = Actor(MAID, [(-5.0, dict(r=A_(0.06, -0.12, 0.32, palm=(-1, 0.4, 0), fingers='relaxed'), l=body.mirror(A_(0.06, -0.12, 0.32, palm=(-1, 0.4, 0), fingers='relaxed')),
                                    face=('scared', {}), lean=0.12))],
                  [(0.0, (6.2, 9.6)), (S4 + 0.9, (6.2, 9.6)), (S4 + 3.6, (3.2, 2.2))], stride=0.42, seed=61, yaw0=-PI / 2)
def runner_q(t):
    if not (S4 + 0.9 <= t < S5 - 0.3): return [], None
    P = RUN_CHICK.P(t); Q = folk(MAID, P); ch, RW = P['_chest'], P['_RW']
    Q += chicken(np.asarray(ch, float) + RW @ np.array([0, -0.32, 0.28]), P['yaw'], t, 'held', 1.15, seed=9)
    return Q, P
def cat_q(t):
    d = sm(seg01(t, T_CAT, T_CAT + 0.25)) if t < T_RESET else 0.0
    Q, hc = cat(VS.BARREL_TOP, ang_to(VS.BARREL_TOP, SH_PANIC_CAM), t, dagger=d, s=2.1, angry=sm(seg01(t, S4 + 0.3, S4 + 1.0)) if t < T_RESET else 0.0)
    return Q, hc

# ======================= the villagers behind shields (05) =======================
HIDE = dict(r=A_(0.12, -0.05, 0.32, palm=(0, 0, 1), fingers='relaxed'), l=body.mirror(A_(0.12, -0.05, 0.32, palm=(0, 0, 1), fingers='relaxed')),
            crouch=0.12, lean=0.18, head=(0.0, 0.05, 0.0), face=('scared', {}), osc=[('lean', None, 0.025, 7.0), ('head', 2, 0.04, 6.0)])
GROUP_P = [body.Performer(S, [(-5.0, HIDE)], seed=70 + i) for i, (S, _, _) in enumerate(GROUP)]
def group_q(t):
    if not (S4 + 2.0 <= t < T_RESET): return [], []
    Q = []; heads = []
    for i, (S, (x, z), dt) in enumerate(GROUP):
        P = GROUP_P[i].at(t); P['base'] = (x, 0.0, z); P['yaw'] = ang_to((x, 0, z), (K0[0], 0, K0[1])); P['cape_t'] = t
        Q += smith(P) if S is SMITH else folk(S, P)
        ch, RW = P['_chest'], P['_RW']; n = RW @ np.array([0, 0, 1.0])
        Q += round_shield(np.asarray(ch, float) + RW @ np.array([0, -0.05, 0.42]) + np.array([0, 0.01 * math.sin(t * 40 + i), 0]), n, (0, 1, 0), 1.05 if S is not SMITH else 1.25)
        heads.append(('villager%d' % i, head_c(P), 0.17))
    return Q, heads

# ======================= the 12 guards (06) =======================
GUARD_END = []
_CA = math.atan2(2.3 - K0[0], 5.9 - K0[1])                                       # the tap camera's side: no guard there (the knight stays visible)
for k in range(12):
    a = _CA + 0.75 + (2 * PI - 1.5) * k / 11; r = (1.45, 2.15, 2.85)[k % 3]
    GUARD_END.append((K0[0] + r * math.sin(a), K0[1] + r * math.cos(a)))
ANGRY = dict(r=A_(0.25, -0.2, 0.2, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.22, -0.3, 0.2, fingers='fist')), lean=0.1, face=('angry', {}))
GUARD_P = [body.Performer(GUARD, [(-5.0, ANGRY)], seed=90 + k) for k in range(12)]
def guards_q(t):
    if not (T_GUARDS <= t < T_RESET): return [], []
    Q = []; heads = []
    for k, (ex, ez) in enumerate(GUARD_END):
        d0 = 5.0 + 0.6 * (k % 4); sx, sz = ex - K0[0], ez - K0[1]; L_ = math.hypot(sx, sz); ux, uz = sx / L_, sz / L_
        u = min(1.0, (t - T_GUARDS - 0.05 * (k % 5)) / 0.75); u = max(0.0, u); e = 1 - (1 - u) ** 2
        x = ex + ux * d0 * (1 - e); z = ez + uz * d0 * (1 - e)
        P = GUARD_P[k].at(t, walk=(t * 14 + k) if u < 1 else None, stride=0.45, walk_w=1.0 if u < 1 else 0.0)
        P['base'] = (x, 0.0, z); P['yaw'] = ang_to((x, 0, z), (K0[0], 0, K0[1]))
        Q += town_guard(P, t, spear='hand', zzz_on=False); heads.append(('guard%d' % k, head_c(P), 0.2))
    return Q, heads

# ======================= the VILLAGE PROTOCOL board (3D, slams in) =======================
SH_PANIC_CAM = np.array([3.3, 1.6, 3.6]); SH_PANIC_TGT = np.array([6.9, 1.15, 5.7])
SIGN_POS = SH_PANIC_CAM * np.array([1, 0, 1]) + hd.Ry(-0.42) @ nz((SH_PANIC_TGT - SH_PANIC_CAM) * np.array([1, 0, 1])) * 2.75
SH_PANIC_TGT = SH_PANIC_CAM + hd.Ry(-0.13) @ (SH_PANIC_TGT - SH_PANIC_CAM)          # turned so the cat's barrel sits right of the board
SIGN_YAW = ang_to(SIGN_POS, SH_PANIC_CAM)            # faces the panic camera, left middle of the frame
SIGN_W, SIGN_H = 1.45, 1.05
def sign_geo(t):
    """(faces, corners of the text plate) - drops from above and slams in at T_SIGN (overshoot + wobble), gone at the reset"""
    if t < T_SIGN - 0.22 or t >= T_RESET: return [], None
    u = seg01(t, T_SIGN - 0.22, T_SIGN); drop = 3.2 * (1 - u * u)
    wob = 0.08 * math.sin((t - T_SIGN) * 30) * math.exp(-(t - T_SIGN) * 6) if t >= T_SIGN else 0.0
    R = hd.Ry(SIGN_YAW) @ hd.Rz(wob); c = SIGN_POS + np.array([0, drop, 0])
    n = R @ np.array([0, 0, 1.0]); up = R @ np.array([0, 1.0, 0]); rt = R @ np.array([1.0, 0, 0])
    Q = []
    for sx in (-1, 1): Q += tag(hd.limb(tuple(c + rt * sx * 0.55 - up * 0.1), tuple(c + rt * sx * 0.55 + up * 1.95), 0.05, 0.05, (110, 74, 44), n=5, m=1), 'wood')
    pc = c + up * (0.9 + SIGN_H / 2)
    Q += tag(hd.bx(pc - n * 0.03, R, (SIGN_W / 2 + 0.06, SIGN_H / 2 + 0.06, 0.03), (150, 104, 60)), 'wood')
    corners = quad_corners(pc + n * 0.002, n, up, SIGN_W, SIGN_H)
    return Q, corners
def _sign_tex():
    TW_, TH_ = 290, 210
    im = Image.new('RGBA', (TW_, TH_), (196, 150, 96, 255)); d = ImageDraw.Draw(im)
    for y in range(0, TH_, 26): d.line([(0, y), (TW_, y)], fill=(170, 126, 78, 255), width=2)            # plank lines
    d.rectangle([0, 0, TW_ - 1, TH_ - 1], outline=(90, 58, 30, 255), width=4)
    rows = [('VILLAGE PROTOCOL:', (150, 20, 20), 2, 14), ('1. LOCK DOORS', (40, 24, 12), 2, 52), ('2. HIDE CHICKENS', (40, 24, 12), 2, 84),
            ('3. RUN ON F5', (40, 24, 12), 2, 116), ('4. NEVER MENTION', (40, 24, 12), 2, 148), ('SKYRIM', (40, 24, 12), 2, 176)]
    for s, col, sc, y in rows:
        x = 16 if s[0].isdigit() or s == 'SKYRIM' else (TW_ - font.width(s, sc)) // 2
        if s == 'SKYRIM': x = 16 + font.width('4. ', sc)
        font.text(d, s, x, y, col + (255,), sc, None)
    return im
SIGN_TEX = _sign_tex()

# ======================= camera (one take) =======================
SH_HOOK = shot((1.05, 1.78, 7.15), (1.72, 1.8, 8.95), 54, 0.012, 0.02)            # two-shot: the knight (left) nose to nose with the farmer
SH_SETUP = shot((4.0, 1.7, 2.4), (-0.2, 1.1, 6.6), 62, 0.006, 0.03)        # from the right: smith left, fountain, the knight right of it              # the fountain: smith left, chickens, the knight behind
SH_FACE = shot((1.3, 1.78, 7.72), (1.4, 1.68, 9.0), 52, 0.03, 0.0)                # fast zoom into his face (squint)
SH_PANIC = shot(tuple(SH_PANIC_CAM), tuple(SH_PANIC_TGT), 62, 0.006, 0.03)              # the lockdown: tavern + cat, cottages, the board
_YG = ang_to((K0[0], 0, K0[1]), (G_C[0], 0, G_C[1]))
SH_CAT = shot(tuple(VS.BARREL_TOP + nz((SH_PANIC_CAM - VS.BARREL_TOP) * np.array([1, 0, 1])) * 1.35 + np.array([0, 0.55, 0])), tuple(VS.BARREL_TOP + np.array([0, 0.35, 0])), 52, 0.01, 0.02)
SH_ROAST = shot(tuple(np.array([K0[0], 1.98, K0[1]]) + hd.Ry(_YG) @ np.array([-0.42, 0, -0.95])), (G_C[0], 1.2, G_C[1]), 58, 0.006, 0.02)           # over his right shoulder at the shields
SH_TAP = shot((2.4, 2.4, 5.85), (1.25, 0.95, 8.9), 60, 0.006, 0.03)                  # higher: the chicken tap + the guards fill the frame
SH_LOOP = shot((1.05, 1.78, 7.1), (1.72, 1.8, 8.95), 55, 0.012, 0.02)              # back to the hook's two-shot (loop to frame 0)
CAM = CamPath([(0, 0, SH_HOOK), (S2 - 0.25, S2 + 0.85, SH_SETUP, dict(arc=2.0)), (S3 + 0.1, S3 + 0.6, SH_FACE, dict(arc=1.6)), (S4 - 0.3, S4 + 0.55, SH_PANIC), (T_CAT - 0.65, T_CAT - 0.05, SH_CAT),
               (S5 - 0.55, S5 + 0.3, SH_ROAST), (S6 - 0.35, S6 + 0.35, SH_TAP), (T_RESET, T_RESET + 0.001, SH_LOOP)])
def cam_at(t):
    sh = CAM(t)
    if T_GUARDS <= t < T_LOAD:                                                    # alarm shake when the guards land
        k = math.exp(-(t - T_GUARDS - 0.75) * 5) if t > T_GUARDS + 0.75 else 0.0
        c = np.array(sh['cam']) + np.array([0.03 * math.sin(t * 60), 0.02 * math.cos(t * 51), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=VS.FOG)
STATIC = VS.static()
def boards(t):
    if t < S4 or t >= T_RESET: return None
    return [sm(seg01(t, T_BOARDS[k % 10] - 0.12, T_BOARDS[k % 10] + 0.08)) for k in range(len(VS.WINDOWS))]
def lights(t, sh):
    L = VS.lights(t)
    L.append(((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 250, 240), 1.2))
    if T_GUARDS + 0.5 <= t < T_LOAD: L.append(((K0[0], 3.0, K0[1]), (255, 90, 70), 1.2 * (0.6 + 0.4 * math.sin(t * 18))))   # red alarm wash
    return L
def render3d(t, cam=None):
    sh = cam or cam_at(t)
    KQ, KP, KX = knight_faces(t); FQ, FP = farmer_q(t); SQ, SP = smith_q(t); RQ, RP = runner_q(t); CQ, chc = cat_q(t)
    GQ, gheads = group_q(t); GDQ, gdheads = guards_q(t); SGQ, SGC = sign_geo(t)
    layers = [STATIC, VS.dynamic(t, boards(t)), KQ, FQ, SQ, RQ, CQ, GQ, GDQ, SGQ, chicks_q(t)]
    if t < S2 - 0.1: layers.append(floppy(head_c(KP) + np.array([0, 0.62, 0]), t, T_SAVE1, 1.7, 1.0 - sm(seg01(t, S2 - 0.5, S2 - 0.1))))
    if T_SAVE2 - 0.1 <= t < S4 + 0.2:
        layers.append(floppy(head_c(KP) + np.array([0, 0.5, 0]), t, T_SAVE2, 1.1, 1.0 - sm(seg01(t, S4 - 0.2, S4 + 0.2))))
    if T_TAP <= t < T_TAP + 0.5: layers.append(FX.sparks(t, T_TAP, np.array([TAP_CHICK[0], 0.4, TAP_CHICK[1]]), life=0.35, n=10, r=0.4, seed=3))
    if T_TAP <= t < T_TAP + 0.9: layers.append(FX.puff(t, T_TAP, np.array([TAP_CHICK[0], 0.35, TAP_CHICK[1]]), life=0.8, n=10, r=0.4, seed=4))
    if T_SIGN <= t < T_SIGN + 0.7: layers.append(FX.dust(t, T_SIGN, SIGN_POS, life=0.6, n=10, r0=0.2, r1=0.9, size=0.07, seed=5))
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=VS.FOG_RANGE, ambient=VS.AMBIENT)
    fr.KP, fr.FP, fr.SP, fr.RP, fr.chc, fr.gheads, fr.gdheads, fr.sign = KP, FP, SP, RP, chc, gheads, gdheads, SGC
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('HE JUST', WHT)], [('QUICKSAVED.', YEL)]], 0.0, S2 - 0.05, 0.075, sc=11, pop=False, gap=14)
QUESTION = ChoiceBox('WHY DID YOU QUICKSAVE?', ['TEST NEW SWORD', 'STEAL EVERYTHING'], Q_T0, 1e9, cy=0.20)
SUBS = voice_subs(SLUG, VOICE, hil=('quicksaved', 'zero', 'crime', 'second', 'lockdown', 'dagger', 'npc', 'sword', 'twelve', 'guards', 'regret', 'reload', 'freezes'),
                  line_y={'01_hook': 0.74, '03_double_save': 0.7, '04_midbeat': 0.74, '05_roast': 0.38, '06_payoff': [(0, 0.38), (22.75, 0.7)], '07_loop': 0.7})   # sub_place 0.125 s + PART=qa
def save_no(t):
    if t >= T_RESET: return None
    if t >= T_TAP: return 4
    if t >= T_SAVE2: return 2
    return 1
def hud(cv, t):
    """small top-right PS1 HUD: [floppy] SAVE #n; the #4 flashes"""
    n = save_no(t)
    if n is None: return
    s = f'SAVE #{n}'; sc = 2; w = font.width(s, sc) + 30; x1 = int(CW * 0.95); x0 = x1 - w; y0 = int(CH * 0.028); y1 = y0 + 24
    flash = n == 4 and (t - T_TAP) < 1.2 and int((t - T_TAP) * 8) % 2 == 0
    pop = (n == 2 and t - T_SAVE2 < 0.25) or (n == 4 and t - T_TAP < 0.25)
    if pop: y0 -= 2; y1 += 2
    panel(cv.d, x0, y0, x1, y1, (10, 20, 70, 230), (255, 236, 120) if flash else (150, 190, 255))
    cv.d.rectangle([x0 + 6, y0 + 6, x0 + 18, y0 + 18], fill=(60, 130, 255, 255)); cv.d.rectangle([x0 + 9, y0 + 6, x0 + 15, y0 + 10], fill=(240, 240, 250, 255))
    cv.ot(s, x0 + 24, y0 + 5, (255, 236, 120) if flash or pop else WHT, sc, o=1)
    cv.boxes.append(('SAVE HUD', (x0 / CW, y0 / CH, x1 / CW, y1 / CH)))
def ui(t, fr):
    cv = Canvas(); hud(cv, t); return cv
def loading(arr, t):
    """CRT collapse (white line) -> blue LOADING SAVE... screen -> back (the reset)"""
    if not (T_LOAD - 0.02 <= t < T_RESET + 0.12): return arr
    if t < T_LOAD + 0.12:                                                    # the picture squeezes into a white horizontal line
        u = seg01(t, T_LOAD - 0.02, T_LOAD + 0.12); h = max(6, int(FH * (1 - u) ** 2)); y0 = (FH - h) // 2
        out = np.zeros_like(arr); sq = np.asarray(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((FW, h), Image.NEAREST)).astype(np.float32)
        out[y0:y0 + h] = sq * (1 - u) + 255 * u; return out
    if t < T_RESET:
        g = np.linspace(0, 1, FH)[:, None, None]; out = (np.array([40, 60, 200]) * (1 - g) + np.array([8, 12, 80]) * g) * np.ones((1, FW, 1))
        out = out.astype(np.float32); im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im)
        s = 'LOADING SAVE' + '.' * (1 + int((t - T_LOAD) * 10) % 3); sc = 9; x = (FW - font.width('LOADING SAVE...', sc)) // 2; y = int(FH * 0.46)
        font.text(d, s, x + 5, y + 5, (0, 0, 30), sc, None); font.text(d, s, x, y, (255, 255, 255), sc, None)
        bx = (FW - 300) // 2; by = y + 110; d.rectangle([bx, by, bx + 300, by + 22], outline=(255, 255, 255), width=4)
        d.rectangle([bx + 6, by + 6, bx + 6 + int(288 * seg01(t, T_LOAD + 0.12, T_RESET - 0.05)), by + 16], fill=(255, 226, 120))
        out = np.asarray(im).astype(np.float32)
        if int(t * 24) % 3 == 0: out[::6] *= 0.8                             # flicker scanlines
        return out
    u = seg01(t, T_RESET, T_RESET + 0.12); return arr * u + 255 * (1 - u)      # white flash back into the square
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr): arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr); arr = TITLE_T.apply(arr, t); arr = loading(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None and not (T_LOAD <= t < T_RESET): arr = SUBS.apply(arr, t)
    return arr
def DECALS_(fr):
    D_ = [kit_decal(d) for d in VS.DECALS]
    if fr.sign is not None: D_.append((fr.sign, SIGN_TEX, dict(light=False, front=None)))
    return D_
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the frozen knight with the giant floppy over his head + the smiling farmer (no chicken / guards)"""
    cam = shot((1.85, 1.75, 7.05), (1.62, 1.85, 9.1), 50)
    return make_thumb(sys.modules[__name__], 0.62, [[('HE JUST', WHT)], [('QUICKSAVED.', YEL)]], out, sc=12, y=0.62, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    if fr.sign is not None:
        pr = [fr.proj(c) for c in fr.sign]
        if all(p is not None for p in pr): boxes.append(('3D sign', (min(p[0] for p in pr) / W, min(p[1] for p in pr) / H, max(p[0] for p in pr) / W, max(p[1] for p in pr) / H)))
    heads = [('knight', head_c(fr.KP), 0.2)]
    if fr.FP is not None: heads.append(('farmer', head_c(fr.FP), 0.18))
    if fr.SP is not None: heads.append(('smith', head_c(fr.SP), 0.2))
    if fr.RP is not None: heads.append(('maid', head_c(fr.RP), 0.17))
    heads += fr.gheads + fr.gdheads + [('cat', np.asarray(fr.chc, float), 0.16)]
    near = [('knight', knight_q(dict(fr.KP)))]
    if fr.FP is not None: near.append(('farmer', folk(FARMER, dict(fr.FP))))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)

def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    def fa(t): Q, P = farmer_q(t); return P
    def smi(t): Q, P = smith_q(t); return P
    def run_(t): Q, P = runner_q(t); return P
    return {'knight': kn, 'farmer': fa, 'smith': smi, 'maid': run_}
JUMP_ALLOW = [(T_RESET - 0.1, T_RESET + 0.1)]              # the reset (behind the LOADING SAVE screen)

# ======================= audio =======================
def beep_save(m, t0, v=1.0, buf='fx'):
    """BEEP-SAVE!: two hard square beeps + a bright 3-note 'saved' arpeggio + a click"""
    m.nb(t0, 0.015, 2000, 9000, 0.12 * v, int(t0 * 100) + 1, buf=buf)
    m.tone(t0, 96, 0.07, 0.16 * v, 'sq', duty=0.5, dec=6, buf=buf); m.tone(t0 + 0.08, 96, 0.07, 0.16 * v, 'sq', duty=0.5, dec=6, buf=buf)
    for k, mm in enumerate((84, 88, 91)): m.tone(t0 + 0.17 + k * 0.05, mm, 0.12, 0.09 * v, 'sq', duty=0.25, dec=10, buf=buf)
def build_sting(path):
    """the 0.0 s hard retro BEEP-SAVE! (voice_pipeline --sting: laid on top after the narrator ducking)"""
    m = Mix(0.6, (), seed=9); beep_save(m, 0.0, 1.0); m.thud(0.0, 70, 0.2, 0.25, 901)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(3); n = m.n
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 600, 5000) * 0.006                          # light outdoor air
    for k in range(int(DUR * 1.2)):                                                           # birds (short chirps) in the calm parts
        t0 = rng.uniform(0, DUR - 0.3)
        if T_ALARM <= t0 < T_RESET: continue
        f = rng.uniform(3200, 5200)
        for j in range(rng.integers(2, 4)): m.tone(t0 + j * 0.07, 69 + 12 * math.log2(f / 440) + rng.uniform(-1, 1), 0.05, 0.012, 'sin', dec=30, glide=0.3, buf='bed')
    def splash(a, b):
        for k in range(int((b - a) * 6)): m.nb(a + k / 6 + rng.uniform(0, 0.1), 0.2, 1500, 7000, 0.006, 700 + k, buf='bed')
    splash(0.0, T_ALARM); splash(T_RESET, DUR)
    # ---- music: cheerful flute + lute town tune -> sudden tense alarm ostinato at T_ALARM -> the innocent tune again at the reset
    BPM = 120; st = 60 / BPM / 2
    mel = [72, 74, 76, 79, 76, 74, 72, None, 74, 76, 77, 76, 74, 72, 71, None, 72, 76, 79, 81, 79, 76, 74, 76, 72, None, 67, 69, 71, 72, None, None]
    lute = [(48, 55, 60), (48, 55, 60), (53, 57, 60), (55, 59, 62)]
    def town(a, b, v=1.0):
        k = int(math.ceil(a / st))
        while k * st < b:
            tt = k * st; mm = mel[k % 32]
            if mm is not None: m.tone(tt, mm, st * 1.6, 0.028 * v, 'tri', dec=1.5, att=0.02, buf='mus'); m.tone(tt, mm + 12, st * 1.2, 0.005 * v, 'sin', dec=2, buf='mus')
            ch = lute[(k // 8) % 4]
            if k % 2 == 0: m.tone(tt, ch[(k // 2) % 3], st * 1.8, 0.024 * v, 'saw', dec=9, buf='mus')               # plucked lute
            if k % 4 == 0: m.tone(tt, ch[0] - 12, st * 3, 0.03 * v, 'tri', dec=3, buf='mus')
            k += 1
    def alarm(a, b, v=1.0):
        st2 = 60 / 150 / 2; seq = [45, 45, 48, 45, 51, 45, 48, 44]; k = int(math.ceil(a / st2))
        while k * st2 < b:
            tt = k * st2
            m.tone(tt, seq[k % 8], st2 * 0.9, 0.05 * v, 'sq', duty=0.25, dec=6, buf='mus')
            if k % 4 == 0: m.nb(tt, 0.08, 40, 220, 0.12 * v, 800 + k, buf='mus')
            if k % 4 == 2: m.nb(tt, 0.06, 1500, 7000, 0.05 * v, 900 + k, buf='mus')
            if k % 16 == 0: m.tone(tt, 69, st2 * 6, 0.02 * v, 'saw', dec=0.8, glide=0.04, buf='mus')
            k += 1
    town(0.0, T_ALARM - 0.02); alarm(T_ALARM, T_LOAD - 0.05)
    m.tone(T_ALARM, 60, 0.4, 0.05, 'sq', duty=0.5, dec=4, glide=-0.3, buf='mus')                    # record-scratch style drop into the alarm
    town(T_RESET + 0.05, DUR + 0.1, 0.9)
    # ---- sfx
    for th in HAMMER_HITS:                                                                           # the smith (setup only, in shot)
        if S2 - 0.3 < th < S4 - 0.3: m.clank(th, 0.05, 100 + int(th * 10), 1.9); m.clink(th + 0.01, 0.02, 101, 3100)
    for k in range(4): m.tone(S2 + 0.6 + k * 0.85, 76 + (k % 2) * 3, 0.06, 0.01, 'sq', dec=20)       # chicken bocks (tiny squares)
    m.whoosh(S3 + 0.1, 0.35, 0.05, 110, 800, 6000)                                                  # the zoom
    beep_save(m, T_SAVE2, 0.9); beep_save(m, T_SAVE2 + 0.32, 0.8)                                   # the double BEEP-SAVE
    for k, tb in enumerate(T_BOARDS):                                                                # TAK-TAK nails
        m.thud(tb, 180, 0.05, 0.12, 120 + k); m.nb(tb, 0.03, 1500, 6000, 0.05, 140 + k); m.thud(tb + 0.1, 200, 0.04, 0.1, 160 + k)
    m.thud(T_SIGN, 60, 0.3, 0.4, 170); m.crunch(T_SIGN, 0.15, 171, 6); m.whoosh(T_SIGN - 0.25, 0.25, 0.05, 172)
    for k in range(5): m.tone(S4 + 1.0 + k * 0.32, 79 + (k % 3) * 2, 0.07, 0.016, 'sq', duty=0.25, dec=14, glide=0.3)   # panicked clucks
    tt = S4 + 0.95
    while tt < S5 - 0.4: m.thud(tt, 150, 0.025, 0.1, 180 + int(tt * 10)); tt += 0.17             # running feet
    m.nb(T_CAT, 0.25, 3000, 9000, 0.06, 190); m.clink(T_CAT + 0.18, 0.05, 191, 3600)                # the cat's tiny SHING
    m.nb(T_DRAW, 0.35, 2500, 9000, 0.08, 200); m.clink(T_DRAW + 0.25, 0.06, 201, 2900); m.put('fx', sfx.sparkle(1.0, 10, 202), T_DRAW + 0.2, 0.06)
    for k in range(6): m.nb(S5 + 0.4 + k * 0.6, 0.25, 300, 2500, 0.012, 210 + k)                     # trembling shields rattle
    m.tone(T_TAP, 86, 0.18, 0.05, 'sq', duty=0.25, dec=6, glide=0.6); m.tone(T_TAP + 0.05, 91, 0.25, 0.04, 'sq', duty=0.25, dec=5, glide=-0.4)   # BWAAK
    m.nb(T_TAP, 0.3, 2000, 6000, 0.04, 220)
    beep_save(m, T_TAP - 0.05, 0.7)                                                                   # SAVE #4 (reflex save)
    for k in range(3): m.tone(T_GUARDS + 0.1 + k * 0.45, 62, 0.4, 0.06, 'saw', dec=1.5, buf='fx'); m.tone(T_GUARDS + 0.1 + k * 0.45, 69, 0.4, 0.04, 'saw', dec=1.5)   # alarm horn
    tt = T_GUARDS
    while tt < T_GUARDS + 0.9: m.thud(tt, 120, 0.05, 0.12, 230 + int(tt * 10)); m.clank(tt + 0.02, 0.015, 240 + int(tt * 10), 1.6); tt += 0.09   # armoured stampede
    m.nb(T_LOAD - 0.02, 0.15, 200, 8000, 0.1, 250); m.tone(T_LOAD, 40, 0.3, 0.08, 'sq', dec=8, glide=-0.5)           # CRT collapse
    m.nb(T_LOAD + 0.1, 0.25, 300, 3000, 0.04, 251, shape=1)                                                             # VZZZT (disc spin)
    m.tone(T_RESET - 0.1, 93, 0.12, 0.06, 'sq', duty=0.25, dec=12); m.tone(T_RESET - 0.02, 100, 0.15, 0.05, 'sq', duty=0.25, dec=10)   # -BIP!
    m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'qsi', SLUG)
