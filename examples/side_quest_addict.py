"""WHY DO RPG PLAYERS DO SIDE QUESTS WHILE THE WORLD ENDS? (side_quest_addict, 13 Dec 2026, Enes's brief "3 new Shorts", episode 2).
Set: scenes/apocalypse_pond (blood-red apocalypse sky + calm turquoise pond) -> the boss room = scenes/obsidian_lava_bridge (gold flash wipe).
Cast: the series knight in a straw hat with a fishing rod + camp chair; the horned final boss (dns_common.boss_q, scaled x1.5 on the hill)
holding a flaming meteor with one hand and checking a tiny gold wristwatch; two tiny villagers fleeing in the distance.
Visual joke without sound: the world burns behind him and he is happily fishing; he catches a rusty boot (+1 RUSTY BOOT (1 GOLD));
later, LVL 99, he one-shots the boss with a golden rod, turns his back on the corpse and stares at a map full of '?'.
Baits (CLAUDE.md s.9): PLAYTIME 420:19 while the line says forty-two hours (count slip), pause-to-read QUEST LOG (absurd: REMEMBER MAIN PLOT),
blue PS1 two-choice box, a jab at completionists.
    python examples/side_quest_addict.py timings | TEST=0,3.2,12 python examples/side_quest_addict.py | PART=qa python examples/side_quest_addict.py
    bash tools/short_final.sh side_quest_addict sqa"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.apocalypse_pond as AP
import scenes.obsidian_lava_bridge as LB
from scenes import kit
from assets.fishing_gear import straw_hat, rod, line_and_bobber, camp_chair, seat_point, rusty_boot, wristwatch, meteor, map_tex
from assets.village_folk import FARMER, MAID, folk
import final_boss as FB
from dns_common import boss_q
from nightkit import sfx, fx as FX

SLUG = 'side_quest_addict'; TITLE = 'Why do RPG players do side quests while the world ends?'
BEATS = [('01_hook', 0.05, 2.7, 'red sky, burning castle, a flaming meteor; in front the knight in a straw hat casts into a calm turquoise pond', ''),
         ('02_setup', 2.8, 6.8, 'smoke, two tiny villagers flee with arms up; he rocks gently in a camp chair watching the float', ''),
         ('03_contrast', 6.9, 11.2, 'the float dips, he yanks: a wet rusty boot; +1 RUSTY BOOT (1 GOLD), victory fanfare', ''),
         ('04_midbeat', 11.3, 16.0, 'he re-baits; QUEST LOG card right-middle (ACTIVE: BOB\'S SOCKS 47/50 ... main: save reality)', ''),
         ('05_boss_roast', 16.1, 22.0, 'tilt + zoom up to the hill: the horned final boss holds the meteor with one hand, checks his watch; PLAYTIME 420:19', ''),
         ('06_payoff', 22.1, 26.8, 'gold flash: boss room, LVL 99 gold aura, one slap with the golden rod: 99999 DMG, HP 0 / 99999, the boss topples', ''),
         ('07_loop', 27.15, 30.4, 'he turns his back on the boss and stares at a map of 40 blinking ?; choice box WORLD ENDING. YOU:', '')]
VOICE_ANCHORS = {'02_setup': 2.8, '03_contrast': 6.9, '04_midbeat': 11.3, '05_boss_roast': 16.1, '06_payoff': 22.1}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default):
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word): return _CLIP0[lid] + a
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py sqv, seed 3000, one pass)'))

# ======================= beats =======================
S2, S3, S4, S5, S6, S7 = (VS_[k][0] for k in ('02_setup', '03_contrast', '04_midbeat', '05_boss_roast', '06_payoff', '07_loop'))
T_LAND = 0.12                                         # the float hits the water (SHIP!)
T_SIT = (S2 - 0.35, S2 + 0.45)                        # he sits down in the camp chair
T_DIP = S3 - 0.35                                     # the float jerks under
T_YANK = word_t('03_contrast', 'caught', S3 + 1.0) - 0.45
T_GOT = T_YANK + 0.55                                 # the boot lands in his hand
BOOT_CARD = (word_t('03_contrast', 'boot', T_GOT) - 0.05, 0.0)
BOOT_CARD = (BOOT_CARD[0], BOOT_CARD[0] + 1.9)
T_SIT2 = (S4 - 0.2, S4 + 0.55)                        # back in the chair, re-baiting
QLOG = (word_t('04_midbeat', 'main', S4) + 0.25, 0.0); QLOG = (QLOG[0], QLOG[0] + 1.45)
T_UP = (S5 - 0.45, S5 + 0.4)                          # the tilt + zoom up to the hill
T_WATCH = word_t('05_boss_roast', 'watch', S5 + 1.5) - 0.55                                    # the boss lifts his watch
T_WIPE = S6 - 0.18                                    # gold flash -> the boss room
T_SLAP = word_t('06_payoff', 'one', S6 + 1.9) + 0.05  # "...he ONE-shots the boss"
T_FALL = (T_SLAP + 0.25, T_SLAP + 1.15)
LVL_LABEL = (T_WIPE + 0.2, T_SLAP - 0.85)
DMG = (T_SLAP + 0.02, T_SLAP + 1.3)
T_TURN = (S7 - 0.35, S7 + 0.45)                       # he turns his back on the boss, looks at the map
Q_T0 = DUR - 2.85
POPUPS = [('BOOT card', *BOOT_CARD), ('QUEST LOG', *QLOG), ('LVL 99 label', *LVL_LABEL), ('99999 DMG', *DMG), ('closing question', Q_T0, DUR)]

# ======================= places =======================
SH_ = AP.SHORE; KX, KZ = 0.0, 2.55; K_YAW = 0.0                        # the knight faces +z (the pond)
CHAIR = np.array([0.0, 0.0, 2.45])
BOB_P = np.array([0.35, AP.WATER_Y, 6.4])
BOSS_S = 1.5                                                            # the hill boss is 1.5x (a giant)
BOSS_BASE = AP.BOSS_TOP; BOSS_YAW = ang_to(AP.BOSS_TOP, (KX, 0, KZ))
RM_BOSS = np.array([0.0, 0.0, 13.6]); RM_K0 = (0.0, 8.4); RM_K1 = (0.0, 11.3)   # the boss room (lava bridge): +z = to the boss

# ======================= the knight =======================
A_ = body.arm
ROD_OUT = 0.08                                                          # 14 Dec (Enes): the rod hand 8 cm further out to his right, the pole 18 deg outward
CAST = dict(r=A_(0.2 + ROD_OUT, 0.05, 0.42, palm=(-1, 0, 0), pole=(1, -0.6, -0.2), fingers='fist'), l=body.mirror(A_(0.06, -0.12, 0.38, palm=(1, 0, 0), fingers='fist')),
            lean=0.12, face=('proud', dict(eyesR=0.7, eyesL=0.7)))
SIT = dict(r=A_(0.16 + ROD_OUT, -0.22, 0.36, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.06, -0.28, 0.32, palm=(1, 0, 0), fingers='fist')),
           crouch=0.5, lean=-0.12, rf=(0.13, 0.075, 0.46), lf=(-0.13, 0.075, 0.44), rkpole=(0.1, 1.0, 1.0), lkpole=(-0.1, 1.0, 1.0),
           face=('proud', dict(eyesR=0.65, eyesL=0.65)), osc=[('head', 2, 0.06, 0.4)])
YANK = dict(r=A_(0.26 + ROD_OUT, 0.3, 0.22, palm=(-1, 0, 0), pole=(1, -0.3, -0.4), fingers='fist'), l=body.mirror(A_(0.1, 0.2, 0.25, palm=(1, 0, 0), fingers='fist')),
            lean=-0.22, face=('determined', {}))
SHOW = dict(r=A_(0.33 + ROD_OUT, -0.04, 0.25, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.3, 0.42, 0.22, palm=(0, 0, 1), pole=(1, -0.5, -0.3), fingers='fist')),
            lean=-0.08, head=(0.25, -0.15, 0.0), face=('laughing', {}))
REBAIT = dict(SIT, r=A_(0.06 + ROD_OUT, -0.12, 0.34, palm=(-1, 0.3, 0), fingers='relaxed'), l=body.mirror(A_(0.04, -0.14, 0.33, palm=(1, 0.3, 0), fingers='relaxed')),
              head=(0.0, 0.35, 0.0), face=('proud', dict(eyesR=0.6, eyesL=0.6)), osc=[('rhc', 1, 0.02, 2.5)])
WALK99 = dict(r=A_(0.25, -0.25, 0.2, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(body.REST), face=('smug', {}))
SLAP = dict(r=A_(0.35, 0.1, 0.4, palm=(0, -1, 0), pole=(1, -0.3, -0.3), fingers='fist'), l=body.mirror(A_(0.25, -0.3, 0.1)), lean=0.1, twist=0.4, face=('determined', {}))
LOOK = dict(r=A_(0.2, -0.35, 0.2, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.12, -0.2, 0.3, palm=(0, 1, 0), fingers='relaxed')),
            lean=0.25, head=(0.0, 0.22, 0.0), face=('proud', dict(eyesR=0.9, eyesL=0.9)), osc=[('head', 0, 0.12, 0.6)])   # 14 Dec: nod 0.5 -> 0.22, eyes under the brim
KPERF = body.Performer(KS, [(-5.0, CAST), (T_SIT[0], SIT, dict(blend=T_SIT[1] - T_SIT[0])), (T_YANK - 0.3, YANK, dict(blend=0.45)),
                            (T_GOT, SHOW, dict(blend=0.35)), (T_SIT2[0], REBAIT, dict(blend=T_SIT2[1] - T_SIT2[0])),
                            (T_WIPE, WALK99, dict(blend=0.05)), (T_SLAP - 0.35, SLAP, dict(blend=0.3)), (T_SLAP + 0.6, WALK99, dict(blend=0.5)),
                            (T_TURN[0], LOOK, dict(blend=0.7))], seed=11)
def in_room(t): return t >= T_WIPE
def kstate(t):
    if not in_room(t):
        P = KPERF.at(t); P['base'] = (KX, 0.0, KZ); P['yaw'] = K_YAW; P['cape_t'] = t
        if T_YANK - 0.3 <= t < T_SIT2[0] + 0.3:                                       # he stands up out of the chair for the yank
            P['base'] = (KX, 0.0, KZ + 0.12 * sm(seg01(t, T_YANK - 0.3, T_YANK + 0.15)) * (1 - sm(seg01(t, T_SIT2[0], T_SIT2[0] + 0.3))))
        return P
    u = sm(seg01(t, T_WIPE + 0.1, T_SLAP - 0.4)); z = lerp(RM_K0[1], RM_K1[1], u)
    walking = T_WIPE + 0.1 < t < T_SLAP - 0.4
    P = KPERF.at(t, walk=(z - RM_K0[1]) * PI / (2 * 0.32) if walking else None, stride=0.32, walk_w=1.0 if walking else 0.0)
    P['base'] = (RM_K0[0], 0.0, z); P['yaw'] = 0.0 if t < T_TURN[0] else angl(0.0, PI - 0.25, sm(seg01(t, *T_TURN))); P['cape_t'] = t
    return P
ROD_TILT = math.radians(18)
HAT_BACK = -0.3
def rod_frame(P, t):
    """(grip, direction, bend): the rod forward-up over the water; bends when the fish (boot) bites"""
    g = grip_pt(P, 'r', 0.05, 0.0); R = hd.Ry(P['yaw'])
    d = R @ nz(np.array([0.05, 0.5, 1.0])); bend = 0.0
    if t < 0.3: d = R @ nz(np.array([0.05, lerp(1.4, 0.5, sm(seg01(t, -0.2, 0.25))), 1.0]))           # the cast: whipping forward at frame 0
    if T_DIP <= t < T_GOT: bend = 0.12 + 0.05 * math.sin(t * 30)
    if T_YANK <= t < T_GOT + 0.4: d = R @ nz(np.array([0.05, lerp(0.5, 2.2, sm(seg01(t, T_YANK, T_YANK + 0.3))), 1.0]))
    if t >= T_GOT + 0.4 and t < T_SIT2[1]: d = R @ nz(np.array([0.2, 1.2, 0.6]))
    if not in_room(t):                                                                                  # 14 Dec: tilt the pole 18 deg out to his right (never across hat/face)
        x = R @ np.array([1.0, 0, 0]); d = nz(d); d = nz(math.cos(ROD_TILT) * d + math.sin(ROD_TILT) * nz(x - (x @ d) * d))
    if in_room(t): d = R @ nz(np.array([0.3, 0.8, 0.5]))
    if in_room(t) and T_SLAP - 0.35 <= t < T_SLAP + 0.6:                                               # the slap: a flat swing to the boss
        u = sm(seg01(t, T_SLAP - 0.35, T_SLAP)); d = R @ nz(np.array([lerp(1.0, -0.3, u), lerp(1.2, 0.35, u), lerp(-0.2, 1.0, u)]))
    return g, d, bend
def knight_faces(t):
    P = kstate(t); Q = knight_q(P); X = dict(tip=None, boot=None)
    Q += straw_hat(P, tilt=-0.08 + HAT_BACK * sm(seg01(t, *T_TURN)) if in_room(t) else -0.08)    # 14 Dec: brim tipped back in the closing shot
    g, d, bend = rod_frame(P, t); RQ, tip = rod(g, d, 2.1 if not in_room(t) else 1.7, gold=in_room(t), bend=bend); Q += RQ; X['tip'] = tip
    if not in_room(t):
        if t < T_LAND:                                                               # the float flies out
            u = seg01(t, -0.25, T_LAND); b = np.array(lerp3(tuple(tip), tuple(BOB_P), u)) + np.array([0, 0.8 * math.sin(PI * u), 0])
            Q += line_and_bobber(tip, b, t, sag=0.05)
        elif t < T_YANK:
            dip = 0.08 * (0.5 + 0.5 * math.sin(t * 25)) if t >= T_DIP else 0.0
            Q += line_and_bobber(tip, BOB_P, t, sag=0.25 if t < T_DIP else 0.08, dip=dip)
        elif t < T_GOT:                                                              # the boot flies out of the water into his left hand
            u = sm(seg01(t, T_YANK + 0.05, T_GOT)); hand = grip_pt(P, 'l', 0.05, 0.0)
            b = np.array(lerp3(tuple(BOB_P), tuple(hand), u)) + np.array([0, 1.2 * math.sin(PI * u), 0]); X['boot'] = b
            Q += line_and_bobber(tip, b + np.array([0, 0.25, 0]), t, sag=0.02, bob_on=False)
            Q += rusty_boot(b, hd.Rx(u * 7) @ hd.Rz(u * 3), 1.3, 1.0, t)
        elif t < T_SIT2[0] + 0.4:
            hand = grip_pt(P, 'l', 0.05, 0.0); X['boot'] = hand
            Q += rusty_boot(hand + np.array([0, 0.12, 0]), P['_RW'] @ hd.Rx(-0.3), 1.3, 1.0, t)
            Q += line_and_bobber(tip, hand + np.array([0, 0.35, 0]), t, sag=0.02, bob_on=False)
        else:
            Q += line_and_bobber(tip, BOB_P if t > S4 + 1.2 else np.array(lerp3(tuple(tip - np.array([0, 0.6, 0])), tuple(BOB_P), sm(seg01(t, S4 + 0.6, S4 + 1.2)))), t, sag=0.2)
    return Q, P, X

# ======================= the hill boss + meteor =======================
def boss_pose(t):
    """boss-local hands: right hand up holding the meteor; the left wrist comes up in front of his face (the watch)"""
    rh = (0.95, 4.45, 0.35); w = sm(seg01(t, T_WATCH, T_WATCH + 0.4))
    lh = lerp3((-0.92, 1.55, 0.2), (-0.6, 3.05, 1.05), w)
    head = lerp(-0.25, 0.35, w); lean = 0.05 * math.sin(t * 2.0)
    return rh, lh, head, lean
def scale_about(Q, c, s):
    c = np.asarray(c, float); return FB.xform(Q, lambda p: tuple(c + (np.asarray(p, float) - c) * s))
def hill_boss(t):
    rh, lh, head, lean = boss_pose(t)
    Q = boss_q(tuple(BOSS_BASE), BOSS_YAW, rh=rh, lh=lh, lean=lean, head=head, sword=None)
    R = hd.Ry(BOSS_YAW); wr = np.asarray(BOSS_BASE, float) + R @ np.array([lh[0], lh[1], lh[2] - 0.25])
    WQ, wface = wristwatch(wr, R @ hd.Rx(PI / 2 - 0.35), 2.2); Q += WQ
    Q = scale_about(Q, BOSS_BASE, BOSS_S)
    hand = np.asarray(BOSS_BASE, float) + (R @ np.array(rh)) * BOSS_S
    return Q, hand, np.asarray(BOSS_BASE, float) + (np.asarray(wface) - np.asarray(BOSS_BASE, float)) * BOSS_S
METEOR_R = 2.3
def meteor_pos(t, hand):
    """falls from the sky behind the castle side, passes overhead, and is caught above the boss's hand at ~S4 (off screen)"""
    held = hand + np.array([0, METEOR_R * 0.95, 0])
    start = np.array([-13.0, 26.0, -36.0]); mid = np.array([-6.0, 18.0, -4.0])
    T_CATCH = S4 + 1.5
    if t >= T_CATCH: return held + np.array([0, 0.08 * math.sin(t * 9), 0]), held - start
    u = t / T_CATCH; a = np.array(lerp3(tuple(start), tuple(mid), u)); b = np.array(lerp3(tuple(mid), tuple(held), u))
    p = a + (b - a) * u; return p, (held - start)

# ======================= the fleeing villagers (far) =======================
FLEE = dict(body.GESTURES['hands_up'], face=('scared', {}))
FLEERS = [Actor(FARMER, [(-5.0, FLEE)], [(0.0, (-9.0, -9.0)), (14.0, (6.0, -12.0))], stride=0.45, seed=81, yaw0=PI / 2),
          Actor(MAID, [(-5.0, FLEE)], [(0.0, (-11.0, -7.0)), (14.0, (4.5, -10.5))], stride=0.45, seed=82, yaw0=PI / 2)]
def fleers_q(t):
    Q = []
    if t >= S4: return Q
    for i, (A, S) in enumerate(zip(FLEERS, (FARMER, MAID))):
        P = A.P(t); P['walk'] = t * 11 + i; Q += folk(S, P)
    return Q

# ======================= the boss room (lava bridge) =======================
def room_boss(t):
    """the boss at the platform; after the slap he topples backwards (rotate about his heels)"""
    Q = boss_q(tuple(RM_BOSS), PI, rh=(0.95, 2.3, 0.9), tip=(0.9, 3.4, 2.6), lean=0.0, head=0.1 * math.sin(t * 2), sword='hand')
    if t >= T_FALL[0]:
        a = (PI / 2 - 0.08) * sm(seg01(t, *T_FALL)) ** 1.6; piv = RM_BOSS + np.array([0, 0, 0.5]); R = hd.Rx(-a)       # falls back (+z)
        Q = FB.xform(Q, lambda p: tuple(piv + R @ (np.asarray(p, float) - piv)))
        if t >= T_FALL[1]:                                                                                         # a small bounce
            b = 0.06 * abs(math.sin((t - T_FALL[1]) * 14)) * math.exp(-(t - T_FALL[1]) * 6)
            Q = FB.xform(Q, lambda p: (p[0], p[1] + b, p[2]))
    return Q
MAP_C = np.array([-0.15, 0.012, 9.95]); MAP_W, MAP_H = 1.25, 0.9
MAP_CORNERS = quad_corners(MAP_C, np.array([0, 1.0, 0]), np.array([0, 0, -1.0]), MAP_W, MAP_H)
def aura(t, P):
    """the LVL 99 gold aura: rising emissive sparks + a floor ring"""
    if not in_room(t): return []
    c = np.asarray(P['base'], float); Q = []
    for k in range(16):
        u = ((t * 0.9 + k / 16) % 1.0); a = k * 2.4 + t; r = 0.45 + 0.1 * math.sin(t * 3 + k)
        p = c + np.array([r * math.cos(a), 0.1 + 2.0 * u, r * math.sin(a)]); s = 0.05 * (1 - u)
        Q.append(dict(quad([tuple(p + np.array([-s, 0, 0])), tuple(p + np.array([0, s * 2, 0])), tuple(p + np.array([s, 0, 0])), tuple(p + np.array([0, -s * 2, 0]))], (255, 220, 90), True), wind=None))
    Q += FX.shock_ring(t, int(t / 0.8) * 0.8, c + np.array([0, 0.02, 0]), life=0.8, r0=0.2, r1=0.9, w=0.06, col=(255, 220, 110), n=20) if t < T_TURN[0] else []
    return Q

# ======================= camera =======================
SH_HOOK = shot((0.35, 1.2, 5.0), (-0.25, 2.5, -2.5), 62, 0.01, 0.02)             # from the water: the knight casting, the burning castle + meteor behind
SH_SETUP = shot((2.6, 1.25, 4.1), (-1.4, 1.35, -0.4), 58, 0.006, 0.03)             # side: the camp chair, the float, the fleeing villagers + smoke behind
SH_BOOT = shot((1.35, 1.45, 4.45), (0.0, 1.5, 2.6), 54, 0.01, 0.02)              # the boot held up
SH_MID = shot((-0.9, 1.3, 5.0), (0.55, 1.2, 2.3), 56, 0.006, 0.02)              # re-baiting, card on the right half
SH_HILL = shot((0.9, 1.5, 3.9), tuple(BOSS_BASE + np.array([0, 6.4, 0])), 31, 0.004, 0.01)    # tilt + zoom up to the giant boss
SH_ROOM = shot((-1.6, 2.05, 3.2), (0.2, 2.2, 12.5), 60, 0.012, 0.02)            # boss room: behind the knight's left, the boss ahead
SH_MAP = shot((1.1, 1.6, 7.4), (-0.05, 1.45, 11.2), 58, 0.008, 0.02)                # 14 Dec: lower pitch so the brim never hides his eyes
SH_ROOM2 = shot((-1.35, 2.1, 7.9), (0.3, 2.2, 13.2), 60, 0.01, 0.02)           # closer for the slap          # looking down at the map, the boss lying behind
CAM = CamPath([(0, 0, SH_HOOK), (S2 - 0.3, S2 + 0.7, SH_SETUP), (T_YANK - 0.3, T_YANK + 0.35, SH_BOOT), (S4 - 0.1, S4 + 0.7, SH_MID),
               (T_UP[0], T_UP[1], SH_HILL), (T_WIPE, T_WIPE + 0.001, SH_ROOM), (T_WIPE + 0.5, T_SLAP - 0.4, SH_ROOM2), (T_TURN[0] - 0.15, T_TURN[1] + 0.3, SH_MAP)])
def cam_at(t):
    sh = CAM(t)
    if in_room(t) and T_SLAP <= t < T_SLAP + 0.45:                                    # impact shake
        k = 1 - seg01(t, T_SLAP, T_SLAP + 0.45); c = np.array(sh['cam']) + np.array([0.06 * math.sin(t * 70), 0.05 * math.cos(t * 61), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND_P = Renderer(W, H, fog=AP.FOG); RND_R = Renderer(W, H, fog=LB.FOG)
STATIC_P = AP.static(); STATIC_R = LB.static()
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KXD = knight_faces(t)
    if not in_room(t):
        BQ, hand, wface = hill_boss(t); mp, mv = meteor_pos(t, hand)
        layers = [STATIC_P, AP.dynamic(t), KQ, camp_chair(CHAIR, 0.0, 0.05 * math.sin(t * 1.6) if t >= T_SIT[1] else 0.0), BQ, meteor(mp, t, METEOR_R if t >= S4 + 1.5 else 3.0, mv, trail=0.3 if t >= S4 + 1.5 else 1.0), fleers_q(t)]
        if T_LAND <= t < T_LAND + 0.6: layers.append(FX.puff(t, T_LAND, BOB_P + np.array([0, 0.05, 0]), life=0.5, n=10, r=0.35, col=(200, 250, 250), seed=2))
        if T_YANK <= t < T_YANK + 0.6: layers.append(FX.puff(t, T_YANK, BOB_P + np.array([0, 0.05, 0]), life=0.55, n=12, r=0.5, col=(200, 250, 250), seed=3))
        L = AP.lights(t) + [((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 236, 220), 1.1), ((KX, 2.4, KZ + 1.2), (255, 220, 200), 0.6)]
        L.append((tuple(mp), (255, 140, 50), 3.0))
        fr = Frame3D(RND_P, sh, layers, L, fog=AP.FOG_RANGE, ambient=AP.AMBIENT)
        fr.KP, fr.KX, fr.room, fr.boss_head, fr.wface = KP, KXD, False, np.asarray(BOSS_BASE, float) + np.array([0, 3.2 * BOSS_S, 0]), wface
        return fr
    layers = [STATIC_R, LB.lava(t), LB.embers(t), LB.braziers(t), KQ, room_boss(t), aura(t, KP)]
    if T_SLAP <= t < T_SLAP + 0.5: layers.append(FX.sparks(t, T_SLAP, RM_BOSS + np.array([0, 2.4, -0.6]), life=0.45, n=18, r=1.0, seed=6))
    if T_SLAP <= t < T_SLAP + 0.7: layers.append(FX.shock_ring(t, T_SLAP, RM_BOSS + np.array([0, 2.4, -0.6]), life=0.6, r0=0.2, r1=2.0, w=0.1))
    if T_FALL[1] - 0.05 <= t < T_FALL[1] + 0.9: layers.append(FX.dust(t, T_FALL[1] - 0.05, RM_BOSS + np.array([0, 0, 1.8]), life=0.9, n=14, r0=0.5, r1=2.2, size=0.12, seed=7))
    L = LB.lights(t) + [((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (200, 200, 255), 1.0), (tuple(np.asarray(KP['base']) + np.array([0, 1.6, 0])), (255, 220, 120), 1.4)]
    if T_SLAP <= t < T_SLAP + 0.4: L.append(((0, 2.5, RM_BOSS[2] - 1.0), (255, 250, 220), 6.0 * (1 - seg01(t, T_SLAP, T_SLAP + 0.4))))
    fr = Frame3D(RND_R, sh, layers, L, fog=(12, 40), ambient=0.26)
    fr.KP, fr.KX, fr.room, fr.boss_head, fr.wface = KP, KXD, True, RM_BOSS + np.array([0, 3.2, 0]), None
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('WORLD ENDING.', (255, 120, 90))], [('TIME TO FISH.', YEL)]], 0.0, S2 - 0.05, 0.075, sc=10, pop=False, gap=14)
QUESTION = ChoiceBox('WORLD ENDING. YOU:', ['FIGHT THE BOSS', 'FISH 6 HOURS'], Q_T0, 1e9, cy=0.20)
SUBS = voice_subs(SLUG, VOICE, hil=('ending', 'fishing', 'meteor', 'burning', 'boot', 'one', 'bliss', 'ignored', 'socks', 'watch', 'forty-two', 'seriously',
                                    'ninety-nine', 'golden', 'rod', 'apocalypse', 'question'), line_y={'01_hook': 0.76, '02_setup': 0.76, '03_contrast': 0.76, '04_midbeat': 0.76, '05_boss_roast': 0.7, '06_payoff': 0.66})   # 01-04 by eye: the straw hat hides the head centre from the z-test
BOOT_C = Card('BOOT card', [('+1 RUSTY BOOT', WHT, 3), ('(1 GOLD)', GOLD, 2)], *BOOT_CARD, cx=0.5, y=0.17)
def quest_log(cv, t):
    if not (QLOG[0] <= t < QLOG[1]): return
    a = sm(seg01(t, QLOG[0], QLOG[0] + 0.12)) * (1 - sm(seg01(t, QLOG[1] - 0.1, QLOG[1])))
    if a < 0.05: return
    rows = [("ACTIVE: BOB'S SOCKS", (255, 220, 90), 2), ('(47/50)', (255, 220, 90), 2), ('QUEST LOG:', WHT, 2), ('1. CATCH SHINY CARP', (220, 226, 236), 2),
            ('2. PET 12 DOGS', (220, 226, 236), 2), ('3. WIN CARD GAME', (220, 226, 236), 2), ('4. REMEMBER MAIN PLOT', (220, 226, 236), 2), ('main: save reality', (120, 120, 130), 1)]
    w = max(font.width(s, sc) for s, _, sc in rows) + 26; h = sum(7 * sc + 5 for _, _, sc in rows) + 18     # 14 Dec: tighter, up in the sky (y 10-36 %)
    cx = int(CW * 0.6); x0 = cx - w // 2 + int((1 - a) * 30); y0 = int(CH * 0.10); x1 = x0 + w
    panel(cv.d, x0, y0, x1, y0 + h, (12, 16, 50, 232), (150, 190, 255)); y = y0 + 8
    glow = 0.5 + 0.5 * math.sin(t * 10)
    for k, (s, col, sc) in enumerate(rows):
        if k < 2: col = tuple(int(c * (0.85 + 0.15 * glow)) for c in col)
        if k == 2: cv.d.line([(x0 + 8, y - 3), (x1 - 8, y - 3)], fill=(150, 190, 255, 255), width=1)
        cv.ot(s.upper() if k == 7 else s, x0 + 13, y, col, sc, o=1); y += 7 * sc + 5
    cv.boxes.append(('QUEST LOG', (x0 / CW, y0 / CH, x1 / CW, (y0 + h) / CH)))
def playtime(cv, t):
    if not (S5 - 0.2 <= t < T_WIPE): return
    s = 'PLAYTIME: 420:19'; sc = 2; w = font.width(s, sc) + 16; x1 = int(CW * 0.95); x0 = x1 - w; y0 = int(CH * 0.03)
    panel(cv.d, x0, y0, x1, y0 + 24, (10, 20, 70, 230), (150, 190, 255)); cv.ot(s, x0 + 8, y0 + 6, WHT, sc, o=1)
    cv.boxes.append(('PLAYTIME HUD', (x0 / CW, y0 / CH, x1 / CW, (y0 + 24) / CH)))
def boss_bar(cv, t):
    if not (T_WIPE + 0.2 <= t < T_TURN[0]): return
    frac = 1.0 if t < T_SLAP else max(0.0, 1 - seg01(t, T_SLAP, T_SLAP + 0.25))
    x0, x1 = int(CW * 0.14), int(CW * 0.86); y = int(CH * 0.035)
    cv.ot('FINAL BOSS', CW // 2 - font.width('FINAL BOSS', 2) // 2, y, WHT, 2)
    cv.d.rectangle([x0 - 2, y + 18, x1 + 2, y + 30], fill=(0, 0, 0, 255)); cv.d.rectangle([x0, y + 20, x1, y + 28], fill=(50, 40, 46, 255))
    cv.d.rectangle([x0, y + 20, x0 + int((x1 - x0) * frac), y + 28], fill=(230, 40, 40, 255))
    hp = f'{int(99999 * frac)} / 99999'; cv.ot(hp, CW // 2 - font.width(hp, 1) // 2, y + 34, (255, 230, 200), 1)
    cv.boxes.append(('boss bar', (x0 / CW, y / CH, x1 / CW, (y + 42) / CH)))
def ui(t, fr):
    cv = Canvas(); BOOT_C.draw(cv, t); quest_log(cv, t); playtime(cv, t); boss_bar(cv, t)
    if LVL_LABEL[0] <= t < LVL_LABEL[1] and fr.room:
        b = label_at(cv, fr, head_c(fr.KP, 0.55), 'LVL 99', (255, 220, 90), 3, name='LVL 99 label')
    if DMG[0] <= t < DMG[1] and fr.room:
        u = seg01(t, DMG[0], DMG[1]); label_at(cv, fr, fr.boss_head + np.array([0, 0.6 + 0.8 * u, -1.0]), '99999 DMG', (255, 80, 60) if int(t * 12) % 2 else (255, 240, 120), 4, name='99999 DMG')
    return cv
def flash(arr, t):
    if T_WIPE - 0.2 <= t < T_WIPE + 0.3:                                             # the gold flash wipe into the boss room
        k = sm(seg01(t, T_WIPE - 0.2, T_WIPE)) if t < T_WIPE else 1 - sm(seg01(t, T_WIPE, T_WIPE + 0.3))
        arr = arr * (1 - k) + np.array([255, 226, 120], np.float32) * k
    if T_SLAP <= t < T_SLAP + 0.12: arr = arr * 0.4 + 255 * 0.6
    return arr
def DECALS_(fr, t):
    if not fr.room: return []
    return [(MAP_CORNERS, map_tex(t), dict(light=True, front=(0, 1, 0)))]
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr); arr = flash(arr, t); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: red sky + flaming meteor behind, the straw-hat knight casting into the turquoise pond (no boss, no golden rod)"""
    cam = shot((0.45, 1.05, 5.4), (-0.3, 2.9, -2.5), 60)
    return make_thumb(sys.modules[__name__], 0.0, [[('WORLD ENDING.', (255, 120, 90))], [('TIME TO FISH.', YEL)]], out, sc=10, y=0.6, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.2), ('boss', fr.boss_head, 0.45 * (1.0 if fr.room else BOSS_S))]
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(T_WIPE - 0.05, T_WIPE + 0.1)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: METEOR BOOM (low impact) + the float's SHIP! into the water"""
    m = Mix(1.2, (), seed=9)
    m.put('fx', sfx.impact(0.9, 80, 32, 901), 0.0, 0.5); m.thud(0.0, 48, 0.35, 0.6, 902); m.nb(0.0, 0.08, 300, 4000, 0.15, 903)
    tt = m.T(0.12); m.put('fx', np.sin(2 * np.pi * (900 + 1400 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30), T_LAND, 0.22)     # SHIP!
    m.nb(T_LAND, 0.12, 2000, 9000, 0.08, 904)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(3); n = m.n
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 30, 260) * 0.05                       # distant fire roar
    for k in range(int(DUR * 4)):                                                      # crackle
        t0 = rng.uniform(0, DUR - 0.1)
        if t0 >= T_WIPE: continue
        d = 0.02; x = m.T(d); m.put('bed', m.bp(m.noise(d, 900 + k), 1200, 6000) * np.exp(-x * 200), t0, rng.uniform(0.006, 0.016))
    for k in range(int(DUR * 2)):                                                      # water laps
        t0 = rng.uniform(0, T_WIPE - 0.3); m.nb(t0, 0.25, 300, 1800, 0.006, 300 + k, buf='bed')
    # ---- music: peaceful 8-bit fishing tune vs. epic doom orchestra hits (comic back-and-forth)
    BPM = 100; st = 60 / BPM / 2
    mel = [67, None, 69, 71, 72, None, 71, 69, 67, None, 64, None, 62, 64, 67, None, 69, None, 71, 72, 74, None, 72, 71, 69, None, 67, None, 64, None, None, None]
    def fish(a, b, v=1.0):
        k = int(math.ceil(a / st))
        while k * st < b:
            tt = k * st; mm = mel[k % 32]
            if mm is not None: m.tone(tt, mm, st * 1.4, 0.03 * v, 'sq', duty=0.25, dec=4, buf='mus')
            if k % 2 == 0: m.tone(tt, (43, 43, 48, 50)[(k // 8) % 4], st * 1.8, 0.03 * v, 'tri', dec=3, buf='mus')
            if k % 4 == 3: m.nb(tt, 0.03, 4000, 9000, 0.01 * v, 500 + k, buf='mus')
            k += 1
    def doom(t0, v=1.0):
        for mm in (36, 43, 48): m.tone(t0, mm, 1.4, 0.05 * v, 'saw', dec=1.6, buf='mus')
        m.thud(t0, 45, 0.35 * v, 1.0, int(t0 * 100)); m.nb(t0, 0.5, 60, 400, 0.08 * v, int(t0 * 50), buf='mus')
    doom(0.02, 1.0); fish(0.5, S2 + 1.8); doom(S2 + 1.9, 0.8); fish(S2 + 3.0, S5 - 0.4)
    doom(S5 - 0.35, 1.0); doom(S5 + 1.4, 0.6)
    for k in range(int((T_WIPE - S5 - 0.5) / 0.5)): m.tick(S5 + 0.6 + k * 0.5, 0.05, 2400 if k % 2 else 1800)          # TIK-TAK
    m.cut('mus', S5 + 0.3, S5 + 1.35)                                                                                 # the meteor sizzle stops, only the clock
    fish(T_FALL[1] + 0.3, DUR + 0.1, 0.9)
    m.boss_ostinato(T_WIPE + 0.1, T_SLAP - 0.05, 0.035, 150)
    # ---- sfx
    m.nb(T_SIT[0] + 0.3, 0.3, 300, 2000, 0.03, 101); m.creak(T_SIT[1] - 0.15, 0.4, 0.04, 380, 102)
    for k in range(int((S4 - T_SIT[1]) / 1.25)): m.creak(T_SIT[1] + 0.6 + k * 1.25, 0.35, 0.015, 420, 103 + k)       # the rocking chair
    for k in range(6): m.nb(T_DIP + k * 0.08, 0.05, 800, 3000, 0.03, 120 + k)                                       # the float bobs
    m.whoosh(T_YANK, 0.35, 0.07, 130, 600, 5000); m.nb(T_YANK + 0.05, 0.4, 400, 3000, 0.08, 131)                     # yank + splash
    m.thud(T_GOT, 150, 0.06, 0.15, 132); m.nb(T_GOT, 0.1, 1000, 4000, 0.03, 133)
    for k, mm in enumerate((72, 72, 72, 77)): m.tone(BOOT_CARD[0] + k * 0.13, mm, 0.12 if k < 3 else 0.6, 0.05, 'sq', duty=0.5, dec=6 if k < 3 else 2, buf='ui')   # DA-DA-DA-DAAA
    m.menu_tick(QLOG[0], 0.05); m.whoosh(T_UP[0], 0.6, 0.05, 140, 300, 3000)
    m.nb(T_WIPE - 0.2, 0.5, 2000, 9000, 0.05, 150); m.put('fx', sfx.level_up(1.4, 151), T_WIPE - 0.1, 0.12)
    tt = T_WIPE + 0.3
    while tt < T_SLAP - 0.45: m.clank(tt, 0.02, 160 + int(tt * 10), 1.2); m.thud(tt, 120, 0.03, 0.1, 170 + int(tt * 10)); tt += 0.36
    m.whoosh(T_SLAP - 0.3, 0.3, 0.08, 180, 800, 6000)
    m.put('fx', sfx.impact(0.8, 110, 40, 181), T_SLAP, 0.5); m.nb(T_SLAP, 0.06, 2000, 9000, 0.2, 182); m.tone(T_SLAP + 0.05, 88, 0.3, 0.05, 'sq', duty=0.25, dec=5, buf='ui')   # CRIT-BAM
    m.thud(T_FALL[1], 40, 0.5, 0.9, 183); m.crunch(T_FALL[1], 0.2, 184, 7)
    m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'sqa', SLUG)
