"""WHY DO RPG BOSSES NEVER DROP LOOT FOR YOUR CLASS? (wrong_class_loot, 16 Dec 2026, Enes's brief).
Set: scenes/boss_vault (dark charcoal tiles + black obsidian pillars, red banners, gold braziers, toxic-green backstage hatch, glowing EXIT).
Cast: the series knight (warrior build), the tired Final Boss (dns_common.boss_q: slumped "dead", sits up, strolls out), Goblin Bob.
Visual joke without sound: a blazing gold mythic beam -> a tiny pink wizard wand; rewind: Bob kicks the real greatsword back down the hatch,
pulls a pink wand out of the TRASH and duct-tapes a gold glow-stick on it (the "mythic" glow); the knight throws it away, freezes, dives
back on it, dumps FOUR potions to hoard it; frozen in his inventory while the boss and Bob walk out for lunch with coffee mugs.
Baits (CLAUDE.md s.9): "three health potions" vs 4 dropped + "level ninety-nine" vs LVL 98 WAND; the ANTI-PLAYER PROTOCOL whiteboard with
"(WORKS 100% ON POE PLAYERS)"; the blue PS1 choice box; a jab at hoarders / PoE players.
    python examples/wrong_class_loot.py timings | TEST=0,3.2,12 python examples/wrong_class_loot.py | PART=qa python examples/wrong_class_loot.py
    bash tools/short_final_runner.sh wrong_class_loot wcl"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import boss_q, boss_head, boss_local, boss_world, ps1_panel
import scenes.boss_vault as BV
from scenes import kit
from assets.mythic_loot_beam import beam, beam_light
from assets.pink_wizard_wand import wand, stick_alone
from assets.goblin_hatch import hatch, hatch_light
from assets.vault_props import trash_bin, whiteboard, potion, hourglass, inventory_holo, greatsword
from assets.coffee_mug_boss import mug
from nightkit import sfx, fx as FX

SLUG = 'wrong_class_loot'; TITLE = 'Why do RPG bosses never drop loot for your class?'
BEATS = [('01_hook', 0.05, 2.5, 'frame 0: the golden mythic beam erupts, the boss crumbles, the knight catches a tiny pink wand', ''),
         ('02_question', 2.6, 5.8, 'snap-zoom: the wand pinched in two fingers, deadpan; MYTHIC WAND / REQ: 99 INT / YOUR INT: 1', ''),
         ('03_backstage', 5.9, 9.2, 'rewind behind the pedestal: green hatch opens, Bob pops out, kicks the glowing greatsword back down', ''),
         ('04_on_purpose', 9.3, 10.7, 'Bob pulls a pink wand out of the TRASH, duct-tapes a gold glow-stick on it', ''),
         ('05_whiteboard', 10.9, 14.1, 'push-in: ANTI-PLAYER PROTOCOL whiteboard (readable), Bob taps it, points back at the knight', ''),
         ('06_warfare', 14.3, 15.7, 'Bob taps his temple with the wand, the boss confused', ''),
         ('07_trap', 15.9, 19.0, 'present: the knight chucks the wand, walks off, freezes, head turn, WHAT IF I ROLL A MAGE?, sprints back + dives', ''),
         ('08_tetris', 19.2, 23.3, 'kneeling in the blue inventory: tosses 4 potions; LVL 98 WAND / STASH: 99/100 FULL', ''),
         ('09_lunch', 23.5, 26.9, 'wide: the knight frozen + hourglass; the boss sits up, high-fives Bob, takes a coffee', ''),
         ('10_loop', 27.2, 30.6, 'they stroll out of the glowing exit sipping coffee; choice box OFF-CLASS MYTHIC DROPS', '')]
VOICE, DUR = place_voice_tight(SLUG, {}, gap=0.15, lead=0.08, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default, nth=0):
    k = 0
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word):
            if k == nth: return _CLIP0[lid] + a
            k += 1
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py wcv, seed 3000, one pass, speed 1.26)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
T_ERUPT = -0.06                                         # the beam is already erupting at frame 0
T_CRUMBLE = (0.0, 0.75)                                 # the boss slumps (dust + thud at the end)
T_CATCH = 0.78
T_BEAM_OFF = (T_CATCH + 0.05, T_CATCH + 0.45)          # the beam collapses once the wand is caught
T_SNAP = 1.40                                           # snap-zoom
TITLE_T1 = 1.45
CARD = (TITLE_T1 + 0.8, 0.0)                            # MYTHIC WAND card (>= 0.8 s after the hook text)
T_INT = CARD[0] + 0.45                                  # YOUR INT: 1 row (flash + buzz)
T_W1 = S_['03_backstage'] - 0.32                        # whip-pan + rewind into the past (behind the pedestal)
CARD = (CARD[0], T_W1 - 0.3)
T_HOPEN = S_['03_backstage'] + 0.05
T_SWORD_UP = (T_HOPEN + 0.1, T_HOPEN + 0.55)
T_BOB_UP = (T_HOPEN + 0.3, T_HOPEN + 0.9)
T_BOB_OUT = (T_BOB_UP[1], T_BOB_UP[1] + 0.35)
T_POINT = word_t('03_backstage', 'loot', S_['03_backstage'] + 1.05) - 0.1
T_KICK = word_t('03_backstage', 'actually', S_['03_backstage'] + 2.0) + 0.05
T_SWORD_DOWN = (T_KICK + 0.05, T_KICK + 0.38)
T_BIN = word_t('03_backstage', 'swords', S_['03_backstage'] + 2.7) + 0.15      # the left hand dips into the TRASH bin
T_FACE = T_BIN + 0.35                                   # turns to the camera
T_TAPE = (word_t('04_on_purpose', 'hid', S_['04_on_purpose'] + 0.15), 0.0)
T_TAPE = (T_TAPE[0], T_TAPE[0] + 0.5)
T_SHOW = word_t('04_on_purpose', 'purpose', S_['04_on_purpose'] + 0.85) - 0.15
T_PUSH = S_['05_whiteboard'] - 0.25                    # push-in on the whiteboard
BOARD_READ = (T_PUSH + 0.5, T_PUSH + 0.5 + 1.15)       # nothing in front of the text (>= 1.1 s)
T_TAPS = [BOARD_READ[0] + 0.1, BOARD_READ[0] + 0.45, BOARD_READ[0] + 0.8]
T_POINTBACK = max(BOARD_READ[1] + 0.05, word_t('05_whiteboard', 'next', S_['05_whiteboard'] + 1.4) - 0.1)
T_WIGGLE = word_t('05_whiteboard', 'shiny', S_['05_whiteboard'] + 2.1) - 0.1
T_TEMPLE = word_t('06_warfare', 'psychological', S_['06_warfare'] + 0.25) - 0.05
T_W2 = S_['07_trap'] - 0.3                              # fast-forward whip back to the present
T_WIND = T_W2 - 0.06                                   # the wind-up starts under the whip smear
T_THROW = T_W2 + 0.42                                   # chucks it while "You try to leave it" starts
T_LAND = T_THROW + 0.42
T_TURN = T_THROW + 0.1; T_TURN1 = T_TURN + 0.5           # turns away (147 deg) over 0.5 s, already stepping off in the second half
T_WALK0 = T_TURN + 0.28
T_FREEZE = max(word_t('07_trap', 'then', S_['07_trap'] + 0.9), T_WALK0 + 0.42)
T_LOOK = max(word_t('07_trap', 'brain', S_['07_trap'] + 1.15) - 0.1, T_FREEZE + 0.15)
T_BUBBLE = word_t('07_trap', 'what', S_['07_trap'] + 2.05) - 0.08
T_SPRINT = E_['07_trap'] - 0.12
BUBBLE = (T_BUBBLE, T_SPRINT + 0.05)
T_DIVE = T_SPRINT + 0.62
T_GRAB = T_DIVE + 0.16
T_HOLO = T_GRAB + 0.18                                  # the inventory hologram opens
INV_CARD = (max(BUBBLE[1] + 0.85, T_GRAB + 0.45), 0.0)
T_TOSS = [INV_CARD[0] + 0.25 + 0.5 * k for k in range(4)]    # FOUR potions (the narrator says three)
T_CRAM = (T_TOSS[3] + 0.42, T_TOSS[3] + 1.0)
INV_CARD = (INV_CARD[0], E_['08_tetris'] - 0.2)
T_STATUE = T_CRAM[1] + 0.15
T_PULL = (S_['09_lunch'] - 0.1, S_['09_lunch'] + 0.75)   # pull back to the wide shot
T_SITUP = word_t('09_lunch', 'boss', S_['09_lunch'] + 1.55) - 0.35
T_FIVE = word_t('09_lunch', 'early', S_['09_lunch'] + 2.6) - 0.05      # the high-five slap
T_MUG = T_FIVE + 0.45                                    # the boss takes his mug
T_STAND = (T_MUG + 0.35, T_MUG + 1.15)
T_STROLL = T_STAND[1] - 0.1
Q_T0 = DUR - 3.0
T_SIP_B = Q_T0 + 0.8; T_SIP_G = Q_T0 + 1.6
POPUPS = [('hook text', 0.0, TITLE_T1), ('MYTHIC WAND card', *CARD), ('thought bubble', *BUBBLE), ('inventory card', *INV_CARD), ('closing question', Q_T0, DUR)]
def in_rewind(t): return T_W1 <= t < T_W2
TWHIP = 0.16                                             # half length of the whip smear

# ======================= places =======================
K0 = np.array([-0.3, 0.0, 4.2]); K_YAW0 = PI - 0.25                        # faces the camera
B0 = np.array([0.75, 0.0, 6.1])                                            # the first drop (beam)
BOSS = BV.BOSS_SPOT; BOSS_YAW = ang_to(BOSS, K0)
W1 = np.array([-1.55, 0.0, 3.0])                                           # where the thrown wand lands (2nd beam)
K1 = np.array([0.25, 0.0, 5.8])                                            # walking away
KN = np.array([-1.45, 0.0, 3.62]); KN_YAW = PI - 0.32                      # kneels here, facing the camera
HC = BV.HATCH_C; BS = np.array([1.74, 0.0, 13.95]); BOB_LADDER = np.array([2.12, 0.0, 13.95]); BOB_TAP = np.array([1.32, 0.0, 14.2])
SWORD_HILT = np.array([2.32, 0.6, 13.6]); SWORD_D = nz(np.array([0.7, -1.0, 0.0]))

# ======================= the knight =======================
A_ = body.arm
FIST = dict(fingers='fist')
CATCH_UP = dict(r=A_(0.12, 0.1, 0.36, palm=(0, 1, 0.3), pole=(1, -0.6, -0.2), fingers='open'), l=body.mirror(A_(0.12, 0.1, 0.36, palm=(0, 1, 0.3), pole=(1, -0.6, -0.2), fingers='open')),
                head=(0.25, -0.35, 0.0), lean=-0.06, face=('shocked', {}))
CUPPED = dict(r=A_(0.07, -0.08, 0.32, palm=(0, 1, 0.2), pole=(1, -0.6, -0.2), fingers='relaxed'), l=body.mirror(A_(0.07, -0.08, 0.32, palm=(0, 1, 0.2), pole=(1, -0.6, -0.2), fingers='relaxed')),
              head=(0.0, 0.42, 0.0), lean=0.05, face=('neutral', dict(eyesR=1.1, eyesL=1.1, browR=0.4, browL=0.4)))
PINCH = dict(r=A_(0.33, 0.02, 0.3, palm=(-0.2, 0, 1), pole=(1, -0.8, -0.1), fingers='pinch'), l=body.mirror(body.REST),
             head=(0.0, 0.0, 0.06), face=('deadpan', dict(eyesR=0.42, eyesL=0.42)), osc=[('rhc', 1, 0.008, 0.9)])
WINDUP = dict(r=A_(0.3, 0.32, -0.16, palm=(0, 0, 1), pole=(1, -0.2, -0.6), fingers='pinch'), l=body.mirror(A_(0.24, -0.25, 0.18)),
              twist=0.32, lean=-0.1, head=(-0.2, 0.0, 0.0), face=('angry', {}))
THROW = dict(r=A_(0.1, 0.1, 0.5, palm=(-0.3, -1, 0.2), pole=(1, -0.6, -0.2), fingers='open'), l=body.mirror(A_(0.26, -0.32, -0.1)),
             twist=-0.35, lean=0.18, head=(0.15, 0.1, 0.0), face=('angry', {}))
WALKAWAY = dict(r=body.REST, l=body.mirror(body.REST), head=(0.0, 0.08, 0.0), face=('angry', dict(teeth=0.0, open=0.0, sm=-0.4)))
FREEZE = dict(r=A_(0.25, -0.4, 0.22), l=body.mirror(A_(0.25, -0.42, -0.14)), head=(0.0, 0.0, 0.0), face=('neutral', dict(eyesR=1.15, eyesL=1.15, browR=0.6, browL=0.6)))
LOOKBACK = dict(FREEZE, head=(-1.15, -0.05, -0.05), twist=-0.18, face=('neutral', dict(eyesR=1.25, eyesL=1.25, browR=0.85, browL=0.85, open=0.25)))
SPRINT = dict(r=A_(0.24, -0.2, 0.3, fingers='fist'), l=body.mirror(A_(0.24, -0.3, -0.18, fingers='fist')), lean=0.32, head=(0.0, -0.25, 0.0),
              face=('determined', {}), osc=[('rhc', 2, 0.1, 3.0), ('lhc', 2, -0.1, 3.0)])
DIVE = dict(r=A_(0.16, -0.1, 0.55, palm=(0, -1, 0.3), fingers='open'), l=body.mirror(A_(0.16, -0.1, 0.55, palm=(0, -1, 0.3), fingers='open')),
            crouch=0.3, lean=0.55, head=(0.0, -0.3, 0.0), face=('shocked', {}))
_KN = body.GESTURES['kneel']
KNEEL_HOLD = dict(_KN, r=A_(0.1, -0.12, 0.33, palm=(0, 1, 0.2), pole=(1, -0.6, -0.2), fingers='relaxed'), l=body.mirror(A_(0.1, -0.12, 0.33, palm=(0, 1, 0.2), pole=(1, -0.6, -0.2), fingers='relaxed')),
                  lean=0.2, twist=0.0, head=(0.0, 0.25, 0.0), face=('smug', dict(eyesR=0.9, eyesL=0.9)), osc=[])
W_HOLD = A_(0.1, -0.12, 0.33, palm=(0, 1, 0.2), pole=(1, -0.6, -0.2), fingers='grip')                  # right hand keeps the wand
TOSS_IN = dict(KNEEL_HOLD, l=body.mirror(A_(0.3, 0.08, 0.36, palm=(-0.5, 0, 1), pole=(1, -0.6, -0.2), fingers='grip')), r=W_HOLD,
               head=(0.35, 0.0, 0.0), face=('determined', {}))
TOSS_OUT = dict(KNEEL_HOLD, l=body.mirror(A_(0.46, 0.0, 0.12, palm=(0, -1, 0), pole=(1, -0.2, -0.5), fingers='open')), r=W_HOLD,
                head=(0.2, 0.0, 0.0), twist=-0.15, face=('determined', {}))
CRAM = dict(KNEEL_HOLD, r=A_(-0.02, 0.12, 0.44, palm=(0.3, 0, 1), pole=(1, -0.6, -0.2), fingers='grip'), l=body.mirror(A_(0.22, 0.12, 0.42, palm=(-0.3, 0, 1), pole=(1, -0.6, -0.2), fingers='open')),
            head=(0.3, 0.05, 0.0), lean=0.28, face=('angry', dict(teeth=1.0)))
STATUE = dict(KNEEL_HOLD, r=A_(0.06, 0.0, 0.36, palm=(0.3, 0, 1), pole=(1, -0.6, -0.2), fingers='relaxed'), l=body.mirror(A_(0.22, 0.02, 0.36, palm=(-0.3, 0, 1), pole=(1, -0.6, -0.2), fingers='relaxed')),
              head=(0.32, 0.05, 0.0), lean=0.2, face=('neutral', dict(eyesR=1.2, eyesL=1.2, open=0.15)))
def _toss_keys():
    ks = []
    for k, t0 in enumerate(T_TOSS):
        ks += [(t0 - 0.3, TOSS_IN, dict(blend=0.24)), (t0, TOSS_OUT, dict(blend=0.22))]
    return ks
KPERF = body.Performer(KS, [(-5.0, CATCH_UP), (T_CATCH - 0.12, CUPPED, dict(blend=0.28)), (T_SNAP - 0.25, PINCH, dict(blend=0.42)),
                            (T_WIND, WINDUP, dict(blend=0.42)), (T_THROW - 0.05, THROW, dict(blend=0.14)), (T_THROW + 0.12, WALKAWAY, dict(blend=0.45)),
                            (T_FREEZE, FREEZE, dict(blend=0.18)), (T_LOOK, LOOKBACK, dict(blend=0.7)), (T_SPRINT - 0.05, SPRINT, dict(blend=0.3)),
                            (T_DIVE - 0.12, DIVE, dict(blend=0.14)), (T_GRAB + 0.1, KNEEL_HOLD, dict(blend=0.35))] + _toss_keys() +
                           [(T_CRAM[0], CRAM, dict(blend=0.3)), (T_STATUE, STATUE, dict(blend=0.4))], seed=17)
RW_IDLE = dict(r=A_(0.27, -0.4, 0.12, fingers='fist'), l=body.mirror(A_(0.27, -0.4, 0.12, fingers='fist')), lean=0.04, face=('determined', {}))
KPERF_RW = body.Performer(KS, [(-5.0, RW_IDLE)], seed=18)
STRIDE_W = 0.3; STRIDE_S = 0.5
_FZ = None
def _freeze_pt():
    global _FZ
    if _FZ is None:
        d = np.linalg.norm(K1 - K0); u = min(1.0, (T_FREEZE - T_WALK0) * 1.05 / d); _FZ = K0 + (K1 - K0) * u
    return _FZ
def kloco(t):
    """(base, yaw, walk phase or None, walk weight)"""
    away = ang_to(K0, K1)
    if t < T_TURN: return K0, K_YAW0, None, 0.0
    yw = angl(K_YAW0, away, sm(seg01(t, T_TURN, T_TURN1)))
    if t < T_WALK0: return K0, yw, None, 0.0
    fz = _freeze_pt(); dist_fz = float(np.linalg.norm(fz - K0))
    if t < T_FREEZE:
        d = min(dist_fz, (t - T_WALK0) * 1.05); p = K0 + nz(K1 - K0) * d
        return p, yw, d * PI / (2 * STRIDE_W), min(1.0, (t - T_WALK0) * 4)
    ph_fz = dist_fz * PI / (2 * STRIDE_W)
    if t < T_SPRINT: return fz, angl(away, ang_to(fz, KN), sm(seg01(t, T_SPRINT - 0.1, T_SPRINT + 0.4))), ph_fz, 1.0   # frozen mid-step
    back_ = ang_to(fz, KN)
    if t < T_DIVE:
        u = seg01(t, T_SPRINT, T_DIVE); e = u * u * (3 - 2 * u) * 0.25 + u * 0.75; p = fz + (KN - fz) * e
        d = float(np.linalg.norm(KN - fz)) * e
        return p, angl(away, back_, sm(seg01(t, T_SPRINT - 0.1, T_SPRINT + 0.4))), ph_fz + d * PI / (2 * STRIDE_S), 1.0
    return KN, angl(back_, KN_YAW, sm(seg01(t, T_DIVE, T_DIVE + 0.4))), None, 0.0
def kstate(t):
    if in_rewind(t):
        P = KPERF_RW.at(t); P['base'] = tuple(K0); P['yaw'] = ang_to(K0, BOSS); P['cape_t'] = t; return P
    base, yaw, ph, ww = kloco(t)
    stride = STRIDE_S if T_SPRINT <= t < T_DIVE else STRIDE_W
    P = KPERF.at(t, walk=ph, stride=stride, walk_w=ww) if ph is not None else KPERF.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = t
    if t < T_CATCH + 0.6:                                                     # the hands meet the wand
        w = sm(seg01(t, T_CATCH - 0.5, T_CATCH)) * (1 - sm(seg01(t, T_CATCH + 0.3, T_CATCH + 0.6)))
        if w > 0:
            cp = _cup_pt(P); c = cp + (wand_flight(t) - cp) * 0.3 * (1 - seg01(t, T_CATCH - 0.35, T_CATCH)) if t < T_CATCH else cp
            R = hd.Ry(yaw)
            set_hand(KS, P, 'r', c + R @ np.array([0.06, -0.04, 0.0]), w); set_hand(KS, P, 'l', c + R @ np.array([-0.06, -0.04, 0.0]), w)
    return P
def _cup_pt(P):
    R = hd.Ry(P['yaw']); return np.asarray(P['base'], float) + R @ np.array([0.0, 1.08, 0.36])
def wand_flight(t):
    """0 -> T_CATCH: from the beam up and over into the knight's cupped hands"""
    a = B0 + np.array([0, 1.1, 0]); b = K0 + hd.Ry(K_YAW0) @ np.array([0.0, 1.12, 0.38]); u = seg01(t, -0.1, T_CATCH)
    p = a + (b - a) * u; p[1] += 1.6 * math.sin(PI * u) * (1 - 0.3 * u); return p
def throw_flight(t, rel):
    u = seg01(t, T_THROW, T_LAND); p = rel + (W1 + np.array([0, 0.03, 0]) - rel) * u; p[1] += 0.7 * math.sin(PI * u); return p
_REL = None
def release_pt():
    global _REL
    if _REL is None:
        P = kstate(T_THROW); knight_q(P); _REL = grip_pt(P, 'r', 0.05, 0.02)
    return _REL
def wand_state(t, P=None):
    """(grip, dir, owner) of the pink wand at t, or None"""
    if in_rewind(t): return None
    if t < T_CATCH: p = wand_flight(t); a = t * 9; return p, np.array([math.cos(a), math.sin(a), 0.2]), 'air'
    if t < T_SNAP - 0.1: return _cup_pt(P) + np.array([0, 0.05, 0]), hd.Ry(P['yaw']) @ np.array([0.9, 0.25, 0.1]), 'cup'
    if t < T_THROW:
        g = grip_pt(P, 'r', 0.07, 0.0); return g, nz(P['_rdir'] * 0.2 + np.array([0, 1.0, 0]) + P['_rpalm'] * 0.3), 'pinch'
    if t < T_LAND:
        rel = release_pt(); p = throw_flight(t, rel); a = (t - T_THROW) * 14; return p, np.array([math.cos(a), math.sin(a), 0.3]), 'air'
    if t < T_GRAB: return W1 + np.array([0.0, 0.035, 0.0]), np.array([0.9, 0.0, 0.42]), 'floor'
    if t < T_CRAM[0] + 0.3:
        g = (grip_pt(P, 'r', 0.05, 0.02) + grip_pt(P, 'l', 0.05, 0.02)) / 2 if T_GRAB + 0.2 < t < T_TOSS[0] - 0.3 else grip_pt(P, 'r', 0.05, 0.02)
        return g, hd.Ry(P['yaw']) @ np.array([0.35, 0.9, 0.3]), 'held'
    if t < T_CRAM[1]:
        u = sm(seg01(t, T_CRAM[0] + 0.3, T_CRAM[1])); g0 = grip_pt(P, 'r', 0.05, 0.02); c = holo_c(t) + np.array([0, -0.05, 0])
        return g0 + (c - g0) * u, hd.Ry(P['yaw']) @ np.array([0.35, 0.9, 0.3]), 'cram'
    return None
def knight_faces(t):
    P = kstate(t); Q = knight_q(P); X = dict(wand=None)
    ws = wand_state(t, P)
    if ws is not None:
        g, d, own = ws; s = 1.0 if own != 'cram' else max(0.05, 1 - sm(seg01(t, T_CRAM[0] + 0.3, T_CRAM[1])))
        WQ, tip = wand(g, d, t, s=s, stick=True, glow=1.0); Q += WQ; X['wand'] = tip
    return Q, P, X

# ======================= the hologram + potions =======================
def holo_R(): return hd.Ry(KN_YAW) @ hd.Ry(0.22)                  # faces between the 06 and the wide camera
def holo_c(t): return KN + hd.Ry(KN_YAW) @ np.array([-0.5, 0.95, 0.42])                  # at his LEFT front (the wide shot sees him past it)
def holo_k(t): return 0.0 if t < T_HOLO else sm(seg01(t, T_HOLO, T_HOLO + 0.3))
POT_LAND = [KN + hd.Ry(KN_YAW) @ np.array(p) for p in ((0.95, 0.0, 0.28), (0.48, 0.0, 0.48), (-0.3, 0.0, 0.5), (-0.82, 0.0, 0.3))]   # all 4 in front of him (countable)
def potions(t):
    Q = []
    if t < T_TOSS[0] - 0.05 or in_rewind(t): return Q
    for k, t0 in enumerate(T_TOSS):
        if t < t0 - 0.05: continue
        a = holo_c(t) + hd.Ry(KN_YAW) @ np.array([0.05 * k - 0.1, -0.05, 0.0]); b = POT_LAND[k]; u = seg01(t, t0, t0 + 0.38)
        p = a + (b - a) * u; p[1] = lerp(a[1], 0.0, u) + 0.45 * math.sin(PI * u)
        R = hd.Rz(PI / 2 * sm(u)) if u < 1 else hd.Ry(k * 1.3) @ hd.Rz(PI / 2)
        if u >= 1: p = b + np.array([0, 0.065, 0])
        Q += potion(p, R, 1.0)
    return Q
CELL_FILL = {(0, 0): (230, 40, 50), (1, 0): (230, 40, 50), (2, 0): (230, 40, 50), (3, 0): (230, 40, 50), (4, 0): (120, 200, 255), (5, 0): (240, 200, 70),
             (0, 1): (150, 150, 160), (1, 1): (120, 90, 60), (2, 1): (240, 200, 70), (3, 1): (90, 200, 90), (4, 1): (150, 150, 160), (5, 1): (200, 120, 60),
             (0, 2): (240, 200, 70), (1, 2): (150, 150, 160), (2, 2): (180, 60, 200), (3, 2): (120, 200, 255), (4, 2): (90, 200, 90), (5, 2): (240, 200, 70),
             (0, 3): (200, 120, 60), (1, 3): (150, 150, 160), (2, 3): (90, 200, 90), (3, 3): (240, 200, 70), (4, 3): (120, 90, 60)}
def cell_fill(t):
    f = dict(CELL_FILL)
    for k, t0 in enumerate(T_TOSS):
        if t >= t0: f.pop((k, 0), None)                                        # the four potions leave the grid
    if t >= T_CRAM[1] - 0.1: f[(5, 3)] = (255, 110, 196)                      # the wand takes the last cell
    return f

# ======================= the boss =======================
SLUMP = dict(rh=(0.82, 1.3, 0.62), lh=(-0.86, 1.28, 0.6), lean=0.44, head=0.0, sit=1.0, eyes=0.22, walk=0.0)
def bstate(t):
    d = dict(base=tuple(BOSS), yaw=BOSS_YAW, sword=None, **SLUMP)
    if t < T_CRUMBLE[1]:                                                       # kneeling -> slumped (crumbles)
        u = sm(seg01(t, T_CRUMBLE[0], T_CRUMBLE[1])); d['sit'] = lerp(0.62, 1.0, u); d['lean'] = lerp(0.18, 0.44, u)
        d['rh'] = lerp3((0.9, 1.75, 0.7), SLUMP['rh'], u); d['lh'] = lerp3((-0.9, 1.75, 0.7), SLUMP['lh'], u); d['eyes'] = lerp(0.8, 0.22, u)
        d['head'] = 0.15 * math.sin(t * 14) * (1 - u)
        return d
    if in_rewind(t):
        d['eyes'] = 0.25 + 0.2 * (math.sin(t * 11) > 0.6)
        if T_POINT - 0.3 <= t < T_SWORD_DOWN[1] + 0.4:                       # groans + points back at the greatsword
            k = sm(seg01(t, T_POINT - 0.3, T_POINT + 0.15)) * (1 - sm(seg01(t, T_SWORD_DOWN[1], T_SWORD_DOWN[1] + 0.4)))
            d['head'] = 1.15 * k; d['lean'] = lerp(0.44, 0.2, k); d['eyes'] = lerp(d['eyes'], 0.9, k)
            d['rh'] = lerp3(SLUMP['rh'], (1.55, 2.55, -0.55), k)
        if t >= T_PUSH - 0.3:                                                  # confused: looks round, head tilts side to side
            k = sm(seg01(t, T_PUSH - 0.3, T_PUSH + 0.4))
            d['head'] = (0.7 + 0.3 * math.sin((t - T_PUSH) * 2.2)) * k; d['lean'] = lerp(0.44, 0.3, k); d['eyes'] = lerp(d['eyes'], 0.75, k)
            d['lh'] = lerp3(SLUMP['lh'], (-0.7, 2.35, 0.85), k * 0.8)          # scratches his helmet... almost
        return d
    if t < T_SITUP: return d
    # ---- 07: sits up, high-fives Bob (left hand), takes the mug (left hand), stands, strolls to the EXIT sipping
    u = sm(seg01(t, T_SITUP, T_SITUP + 0.55)); d['lean'] = lerp(0.44, -0.04, u); d['eyes'] = lerp(0.22, 1.0, u)
    to_bob = boss_local(BOSS, BOSS_YAW, BOB_MEET + np.array([0, 1.4, 0]), 1.0)
    hb = math.atan2(to_bob[0], to_bob[2]); d['head'] = hb * 0.7 * u
    d['rh'] = lerp3(SLUMP['rh'], (0.9, 1.65, 0.75), u); d['lh'] = lerp3(SLUMP['lh'], (-0.95, 1.7, 0.75), u)
    hf = boss_local(BOSS, BOSS_YAW, HF_PT + _TB * 0.1, 1.0)
    k5 = sm(seg01(t, T_FIVE - 0.32, T_FIVE)) * (1 - sm(seg01(t, T_FIVE + 0.12, T_FIVE + 0.4)))
    d['lh'] = lerp3(d['lh'], hf, k5)
    km = sm(seg01(t, T_MUG - 0.3, T_MUG)) * (1 - sm(seg01(t, T_MUG + 0.05, T_MUG + 0.4)))
    mg = boss_local(BOSS, BOSS_YAW, MG_PT + np.array([0, 0.16, 0]), 1.0)
    d['lh'] = lerp3(d['lh'], mg, km)
    if t >= T_MUG + 0.05: d['lh'] = lerp3(d['lh'], (-0.62, 2.05, 0.8), sm(seg01(t, T_MUG + 0.05, T_MUG + 0.45)))   # mug at his chest
    if t >= T_STAND[0]:
        s_ = sm(seg01(t, T_STAND[0], T_STAND[1])); d['sit'] = lerp(1.0, 0.0, s_); d['lean'] = lerp(d['lean'], 0.05, s_) + 0.12 * math.sin(PI * s_)
        d['rh'] = lerp3(d['rh'], (0.92, 1.55, 0.2), s_)
    if t >= T_STROLL:
        (x, z), dist, mv = boss_path(t); d['base'] = (x, 0.0, z); d['yaw'] = angl(BOSS_YAW, ang_to(BOSS, BOSS_EXIT), sm(seg01(t, T_STROLL - 0.3, T_STROLL + 0.25)))
        d['walk'] = dist * PI / 0.94; d['head'] = lerp(d['head'], -0.25, sm(seg01(t, T_STROLL, T_STROLL + 0.5)))
        d['rh'] = (0.92, 1.55 + 0.04 * math.sin(d['walk']), 0.2 + 0.12 * math.sin(d['walk']))
        sp = sm(seg01(t, T_SIP_B - 0.35, T_SIP_B)) * (1 - sm(seg01(t, T_SIP_B + 0.45, T_SIP_B + 0.8)))
        d['lh'] = lerp3((-0.62, 2.05, 0.8), (-0.14, 2.95, 0.66), sp); d['lean'] = 0.05 - 0.08 * sp
    return d
BOSS_EXIT = np.array([BV.XW + 0.4, 0.0, 10.4])          # fixed stroll target (17 Dec: the EXIT door grew and moved to z 9.85; his walk is unchanged)
def boss_path(t):
    u = seg01(t, T_STROLL, DUR + 0.6); dist_all = float(np.linalg.norm((BOSS_EXIT - BOSS)[[0, 2]]))
    e = u * 0.85 + 0.15 * u * u; p = BOSS + (BOSS_EXIT - BOSS) * e
    return (p[0], p[2]), dist_all * e, True
def boss_mug_pose(d):
    """world centre + rotation of the boss's mug (in his left hand) once he holds it"""
    hw = boss_world(d['base'], d['yaw'], d['lh'], d['lean'], d['sit']); R = hd.Ry(d['yaw'])
    return hw + R @ np.array([0.1, -0.16, 0.12]), R
def boss_faces(t):
    d = bstate(t)
    Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], walk=d['walk'], eyes=d['eyes'], sword=None, sit=d['sit'])
    if not in_rewind(t) and t >= T_MUG:
        c, R = boss_mug_pose(d); Q += mug(c, R, MUG_S, steam_t=t)
    return Q, d

# ======================= Goblin Bob =======================
BOB_MEET = BOSS + hd.Ry(BOSS_YAW) @ np.array([-1.05, 0.0, 1.35])           # in front-left of the boss (07)
_TB = nz((BOSS - BOB_MEET) * np.array([1, 0, 1]))
HF_PT = BOB_MEET + np.array([0, 1.15, 0]) + _TB * 0.34                    # the high-five meets here
MG_PT = BOB_MEET + np.array([0, 0.82, 0]) + _TB * 0.36                    # the mug handover
MUG_S = 0.8
B_CLIP = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(body.REST), face=('smug', {}))
B_CLIMB = dict(r=A_(0.2, 0.35, 0.25, palm=(0, -1, 0.3), fingers='grip'), l=body.mirror(A_(0.2, 0.3, 0.25, palm=(0, -1, 0.3), fingers='grip')), face=('determined', {}))
B_LOOK = dict(B_CLIP, head=(-0.6, -0.1, 0.0), face=('neutral', dict(browR=0.5, browL=0.5)))
B_KICK = dict(r=A_(0.3, -0.1, 0.0, fingers='grip'), l=body.mirror(A_(0.32, -0.05, -0.05)), lean=-0.18, rf=(0.11, 0.38, 0.42), rkpole=(0.15, 0.3, 1.0),
              face=('smug', {}))
B_REACH = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(A_(0.12, -0.32, 0.42, palm=(0, -1, 0.2), fingers='grip')), lean=0.32, head=(0.0, 0.3, 0.0), face=('smug', {}))
B_TAPE = dict(r=A_(0.06, -0.05, 0.3, palm=(-1, 0, 0), fingers='grip'), l=body.mirror(A_(0.08, -0.08, 0.3, palm=(1, 0, 0), fingers='grip')), head=(0.0, 0.32, 0.0),
              face=('smug', {}), osc=[('rhc', 1, 0.05, 6.0), ('rhc', 0, 0.04, 6.0)])
B_SHOW = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(A_(0.2, 0.38, 0.18, palm=(0, 0, 1), fingers='grip')), lean=-0.06, head=(0.0, -0.1, 0.0),
              face=('smug', dict(smR=1.0, smL=1.0)))
B_TAP = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(A_(0.34, 0.2, 0.2, palm=(-1, 0, 0), fingers='grip')), head=(0.45, -0.05, 0.0), face=('smug', {}),
             osc=[('lhc', 0, 0.03, 3.0)])
B_POINT = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(A_(0.2, 0.25, -0.4, palm=(0, -1, 0), fingers='grip')), twist=0.3, head=(0.2, -0.05, 0.0),
               face=('smug', dict(smR=1.0, smL=0.6)))
B_WIGGLE = dict(B_SHOW, osc=[('lhc', 0, 0.05, 4.0)])
B_TEMPLE = dict(r=A_(0.2, -0.3, 0.2, fingers='grip'), l=body.mirror(A_(0.12, 0.42, 0.06, palm=(1, 0, 0), fingers='grip')), head=(0.0, -0.05, 0.12),
                face=('smug', dict(smR=1.0, smL=1.0, eyesR=0.5, eyesL=0.5)), osc=[('lhc', 1, 0.02, 4.0)])
B_MUGS = dict(r=A_(0.16, -0.18, 0.24, palm=(-1, 0, 0), fingers='grip'), l=body.mirror(A_(0.1, -0.12, 0.26, palm=(1, 0, 0), fingers='grip')), face=('laughing', {}))
B_FIVE = dict(B_MUGS, r=A_(0.2, 0.42, 0.12, palm=(0, 0, 1), pole=(1, -0.4, -0.3), fingers='open'), face=('laughing', {}))
B_GIVE = dict(B_MUGS, l=body.mirror(A_(0.12, 0.05, 0.38, palm=(0, 1, 0.3), fingers='grip')))
B_SIP = dict(B_MUGS, l=body.mirror(A_(0.04, 0.3, 0.12, palm=(1, 0, 0), fingers='grip')), head=(0.0, -0.25, 0.0), face=('neutral', dict(eyesR=0.0, eyesL=0.0)))
BPERF_RW = body.Performer(LT.BOB, [(-5.0, B_CLIMB), (T_BOB_UP[1] - 0.1, B_CLIP, dict(blend=0.45)), (T_POINT + 0.1, B_LOOK, dict(blend=0.5)),
                                   (T_KICK - 0.25, B_KICK, dict(blend=0.22)), (T_KICK + 0.3, B_CLIP, dict(blend=0.35)), (T_BIN - 0.3, B_REACH, dict(blend=0.3)),
                                   (T_FACE, B_TAPE, dict(blend=0.35)), (T_SHOW - 0.2, B_SHOW, dict(blend=0.3)), (T_PUSH + 0.35, B_TAP, dict(blend=0.35)),
                                   (T_POINTBACK, B_POINT, dict(blend=0.35)), (T_WIGGLE, B_WIGGLE, dict(blend=0.35)), (T_TEMPLE, B_TEMPLE, dict(blend=0.35))], seed=31)
BPERF_07 = body.Performer(LT.BOB, [(-5.0, B_MUGS), (T_FIVE - 0.35, B_FIVE, dict(blend=0.3)), (T_FIVE + 0.15, B_MUGS, dict(blend=0.3)),
                                   (T_MUG - 0.35, B_GIVE, dict(blend=0.3)), (T_MUG + 0.25, B_MUGS, dict(blend=0.3)), (T_SIP_G - 0.35, B_SIP, dict(blend=0.3)),
                                   (T_SIP_G + 0.55, B_MUGS, dict(blend=0.3))], seed=32)
BOB_ARRIVE = (T_PULL[0] - 1.7, T_SITUP - 0.15)             # walks in from behind the pedestal (seen at the right edge of the 06 shot)
BOB_FROM = np.array([3.6, 0.0, 11.2]); BOB_VIA = np.array([3.55, 0.0, 6.9])
def bob_rw_loco(t):
    """rewind: (base, yaw, walk phase, ww)"""
    if t < T_BOB_UP[1]:
        u = sm(seg01(t, *T_BOB_UP)); return np.array([BOB_LADDER[0], -1.15 * (1 - u), BOB_LADDER[2]]), 0.0, None, 0.0
    if t < T_BOB_OUT[1]:
        u = seg01(t, *T_BOB_OUT); p = BOB_LADDER + (BS - BOB_LADDER) * sm(u); return p, -0.6 * sm(u), u * 3.0, min(1.0, u * 4, (1 - u) * 4)
    yaw = -0.6
    yaw = angl(yaw, PI / 2, sm(seg01(t, T_KICK - 0.55, T_KICK - 0.25)))                  # faces the sword (+x) to kick
    to_bin = ang_to(BS, BV.BIN_C); yaw = angl(yaw, to_bin, sm(seg01(t, T_KICK + 0.35, T_BIN - 0.15)))
    yaw = angl(yaw, -0.15, sm(seg01(t, T_FACE - 0.1, T_FACE + 0.3)))
    if t < T_PUSH - 0.05: return BS, yaw, None, 0.0
    u = seg01(t, T_PUSH - 0.05, T_PUSH + 0.45); p = BS + (BOB_TAP - BS) * sm(u)
    yaw = angl(yaw, -0.55, sm(u))
    return p, yaw, u * 2.6 if u < 1 else None, min(1.0, u * 5, (1 - u) * 5) if u < 1 else 0.0
def bob_07_loco(t):
    if t < BOB_ARRIVE[1]:
        L1 = float(np.linalg.norm(BOB_VIA - BOB_FROM)); L2 = float(np.linalg.norm(BOB_MEET - BOB_VIA)); u = seg01(t, *BOB_ARRIVE); dd = (L1 + L2) * (u * 0.9 + 0.1 * sm(u))
        if dd < L1: p = BOB_FROM + (BOB_VIA - BOB_FROM) * (dd / L1); hdg = ang_to(BOB_FROM, BOB_VIA)
        else: p = BOB_VIA + (BOB_MEET - BOB_VIA) * ((dd - L1) / L2); hdg = ang_to(BOB_VIA, BOB_MEET)
        hdg = angl(ang_to(BOB_FROM, BOB_VIA), ang_to(BOB_VIA, BOB_MEET), sm((dd - L1 + 0.3) / 0.6))
        return p, hdg, dd * PI / (2 * 0.24), min(1.0, u * 8, (1 - u) * 6)
    face_boss = ang_to(BOB_MEET, BOSS)
    if t < T_STROLL + 0.2:
        return BOB_MEET, angl(ang_to(BOB_VIA, BOB_MEET), face_boss, sm(seg01(t, BOB_ARRIVE[1], BOB_ARRIVE[1] + 0.4))), None, 0.0
    tgt = BOSS_EXIT + np.array([-0.6, 0.0, -1.3]); u = seg01(t, T_STROLL + 0.2, DUR + 0.5); p = BOB_MEET + (tgt - BOB_MEET) * u
    return p, angl(face_boss, ang_to(BOB_MEET, tgt), sm(seg01(t, T_STROLL + 0.2, T_STROLL + 0.5))), float(np.linalg.norm(tgt - BOB_MEET)) * u * PI / (2 * 0.24), min(1.0, u * 10)
def bob_visible(t): return in_rewind(t) or t >= BOB_ARRIVE[0]
def bstate_bob(t):
    if in_rewind(t):
        base, yaw, ph, ww = bob_rw_loco(t); P = BPERF_RW.at(t, walk=ph, stride=0.22, walk_w=ww) if ph is not None else BPERF_RW.at(t)
    else:
        base, yaw, ph, ww = bob_07_loco(t); P = BPERF_07.at(t, walk=ph, stride=0.24, walk_w=ww) if ph is not None else BPERF_07.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw
    if in_rewind(t):
        if T_TAPS[0] - 0.2 <= t < T_POINTBACK:                                 # wand tip taps the board's right frame
            k = sm(seg01(t, T_TAPS[0] - 0.2, T_TAPS[0])) * (1 - sm(seg01(t, T_POINTBACK - 0.25, T_POINTBACK)))
            tap = max(0.0, max(math.sin(PI * seg01(t, a, a + 0.22)) for a in T_TAPS))
            set_hand(LT.BOB, P, 'l', BV.WB_C + np.array([0.8, 0.98, 0.16 + 0.07 * (1 - tap)]), k, 'grip')
        if T_BIN - 0.15 <= t < T_BIN + 0.35:
            k = win(t, T_BIN - 0.15, T_BIN + 0.35, 0.15); set_hand(LT.BOB, P, 'l', BV.BIN_C + np.array([0.12, 0.62, 0.18]), k, 'grip')
    else:
        k5 = sm(seg01(t, T_FIVE - 0.3, T_FIVE)) * (1 - sm(seg01(t, T_FIVE + 0.12, T_FIVE + 0.4)))
        if k5 > 0: set_hand(LT.BOB, P, 'r', HF_PT - _TB * 0.08, k5, 'open')
        km = sm(seg01(t, T_MUG - 0.3, T_MUG)) * (1 - sm(seg01(t, T_MUG + 0.05, T_MUG + 0.35)))
        if km > 0: set_hand(LT.BOB, P, 'l', MG_PT - _TB * 0.12, km, 'grip')
    return P
def bob_faces(t):
    if not bob_visible(t): return [], None, {}
    P = bstate_bob(t); Q = goblin_q(LT.BOB, P, hat=HAT_Y); X = {}
    if in_rewind(t):
        if t < T_BIN + 0.4:                                                     # clipboard in the right hand
            cq = clip_in_hand(P, 'r')
            if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
        if t >= T_BIN:                                                          # the pink wand in the left hand
            g = grip_pt(P, 'l', 0.05, 0.02); d = nz(P['_ldir'] * 0.15 + np.array([0, 1.0, 0]) + P['_lpalm'] * 0.2)
            stick = t >= T_TAPE[0] - 0.15; tape = seg01(t, T_TAPE[0], T_TAPE[1])
            WQ, tip = wand(g, d, t, s=1.0, stick=stick, glow=0.85 + 0.15 * (t >= T_TAPE[1]), tape=tape); Q += WQ; X['wand'] = tip
            if T_FACE - 0.1 <= t < T_TAPE[0] - 0.15:                            # the glow-stick comes out of his vest
                Q += stick_alone(grip_pt(P, 'r', 0.04, 0.02), P['_rdir'], 1.0)
        if t >= T_BIN + 0.4 and t < T_TAPE[1]:
            pass
    else:
        R = hd.Ry(P['yaw']); gl = grip_pt(P, 'l', 0.05, 0.02)
        Q += mug(gl + R @ np.array([0.0, -0.06, 0.05]), R @ hd.Ry(-PI / 2), 0.42, steam_t=t)       # his own small mug
        if t < T_MUG:                                                            # the boss's big mug, held out in front
            Q += mug(gl + R @ np.array([0.0, -0.16, 0.16]), R @ hd.Ry(-PI / 2), MUG_S, steam_t=None)
    return Q, P, X

# ======================= props per time =======================
def hatch_u(t):
    if in_rewind(t): return sm(seg01(t, T_HOPEN, T_HOPEN + 0.45))
    return 0.0
def sword_q(t):
    if not in_rewind(t) or t < T_SWORD_UP[0] or t >= T_SWORD_DOWN[1]: return []
    up = sm(seg01(t, *T_SWORD_UP)); dn = seg01(t, *T_SWORD_DOWN); off = -1.4 * (1 - up) - 2.0 * dn * dn
    return greatsword(SWORD_HILT + SWORD_D * (-off), SWORD_D, (0, 0, 1), t, glow=1.0)
_THUMB = [False]                                         # the thumbnail keeps the first beam burning behind the knight
def beam_state(t):
    """(centre, strength, eruption time) of the loot beam"""
    if _THUMB[0]: return B0, 1.0, -5.0
    if in_rewind(t): return None
    if t < T_BEAM_OFF[1]: return B0, 1.0 - sm(seg01(t, *T_BEAM_OFF)), T_ERUPT
    if T_LAND <= t < T_GRAB + 0.4: return W1, 1.0 - sm(seg01(t, T_GRAB, T_GRAB + 0.4)), T_LAND
    return None

# ======================= camera =======================
SH_HOOK = shot((0.4, 1.42, 2.0), (0.25, 1.85, 6.6), 60, 0.02, 0.02)
SH_SNAP = shot((0.08, 1.6, 2.85), (-0.38, 1.42, 4.2), 50, 0.012, 0.015)
SH_BACK = shot((2.55, 1.5, 16.05), (2.42, 0.8, 13.0), 60, 0.008, 0.03)
SH_BOARD = shot((1.05, 1.22, 15.9), (0.5, 1.1, 13.6), 58, 0.006, 0.015)
SH_K05 = shot((1.9, 1.55, 2.4), (-0.7, 1.0, 4.1), 56, 0.006, 0.02)
SH_TET = shot((-0.5, 1.32, 1.4), (-1.42, 0.86, 3.65), 56, 0.01, 0.02)
SH_WIDE = shot((-2.4, 2.0, 0.4), (2.0, 1.35, 7.6), 54, 0.004, 0.03)
CAM = CamPath([(0, 0, SH_HOOK), (T_SNAP, T_SNAP + 0.2, SH_SNAP), (T_W1, T_W1 + 0.001, SH_BACK), (T_PUSH, T_PUSH + 0.5, SH_BOARD),
               (T_W2, T_W2 + 0.001, SH_K05), (T_DIVE - 0.05, T_DIVE + 0.45, SH_TET), (T_PULL[0], T_PULL[1], SH_WIDE)])
def cam_at(t):
    sh = CAM(t)
    if t < 0.45:                                                              # impact shake at the eruption
        k = 1 - seg01(t, 0.0, 0.45); c = np.array(sh['cam']) + np.array([0.05 * math.sin(t * 80), 0.05 * math.cos(t * 67), 0]) * k; sh = dict(sh, cam=tuple(c))
    if T_DIVE <= t < T_DIVE + 0.3:
        k = 1 - seg01(t, T_DIVE, T_DIVE + 0.3); c = np.array(sh['cam']) + np.array([0.02 * math.sin(t * 70), 0.02 * math.cos(t * 61), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=BV.FOG)
STATIC = BV.static()
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KX = knight_faces(t); BQ, BD = boss_faces(t); GQ, GP, GX = bob_faces(t)
    layers = [STATIC, BV.dynamic(t), KQ, BQ, GQ, hatch(HC, hatch_u(t), t), potions(t)]
    L = BV.lights(t) + [hatch_light(HC, hatch_u(t), t), ((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 236, 220), 0.9)]
    bs = beam_state(t)
    if bs is not None:
        c, k, t0 = bs; layers.append(beam(t, c, k, t0=t0)); L.append(beam_light(c, k, t, burst=math.exp(-max(0.0, t - t0) * 5.0)))
    fr_extra = dict(bin=None, board=None)
    if in_rewind(t):
        TQ, tc = trash_bin(BV.BIN_C, 0.35, t, wand_in=t < T_BIN); WQ, wc = whiteboard(BV.WB_C, 0.0)
        layers += [TQ, WQ, sword_q(t)]; fr_extra = dict(bin=tc, board=wc)
        if t >= T_SWORD_UP[0] and t < T_SWORD_DOWN[1]: L.append(((SWORD_HILT[0], 1.0, SWORD_HILT[2]), (150, 230, 255), 2.5))
    if T_CRUMBLE[1] - 0.05 <= t < T_CRUMBLE[1] + 0.8:
        layers.append(FX.dust(t, T_CRUMBLE[1] - 0.05, BOSS + np.array([0, 0.1, 0]), life=0.8, n=16, r0=0.5, r1=2.0, size=0.12, col0=(90, 86, 96), col1=(140, 136, 146), seed=3))
    if T_DIVE <= t < T_DIVE + 0.7:
        layers.append(FX.dust(t, T_DIVE, KN + np.array([0, 0.05, 0]), life=0.7, n=12, r0=0.2, r1=1.0, size=0.07, col0=(90, 90, 96), col1=(150, 150, 156), seed=4))
    if t >= T_HOLO and not in_rewind(t):
        layers.append(inventory_holo(holo_c(t), holo_R(), t, holo_k(t), fill=cell_fill(t))); L.append((tuple(holo_c(t)), (90, 160, 255), 2.2 * holo_k(t)))
    if t >= T_STATUE - 0.3 and not in_rewind(t):
        layers.append(hourglass(head_c(KP, 0.48), t, 0.72))
    fr = Frame3D(RND, sh, layers, L, fog=BV.FOG_RANGE, ambient=BV.AMBIENT)
    fr.KP, fr.BD, fr.GP, fr.KX, fr.GX = KP, BD, GP, KX, GX; fr.bin, fr.board = fr_extra['bin'], fr_extra['board']
    return fr

# ======================= 2D =======================
PINK2D = (255, 96, 200)
TITLE_T = BigText([[('WARRIOR BUILD.', (255, 226, 70))], [('PINK WIZARD WAND.', PINK2D)]], 0.0, TITLE_T1, 0.15, sc=9, pop=False, gap=16)
QUESTION = ChoiceBox('OFF-CLASS MYTHIC DROPS:', ['HOARD IT FOREVER', 'SELL FOR 12 GOLD'], Q_T0, 1e9, cy=0.20, sc_title=3, sc_opt=4, pad=10, cursor_only=0)
SUBS = voice_subs(SLUG, VOICE, hil=('four', 'pink', 'never', 'class', 'backstage', 'swords', 'purpose', 'better', 'useless', 'psychological',
                                    'leave', 'mage', 'three', 'ninety-nine', 'never', 'tetris', 'lunch', 'accident', 'spending'),
                  line_y={'01_hook': 0.77, '02_question': 0.74, '03_backstage': [(0.0, 0.74), (S_['03_backstage'] - 0.03, 0.2)], '04_on_purpose': 0.77, '05_whiteboard': 0.77, '06_warfare': 0.77,
                          '07_trap': 0.77, '08_tetris': 0.77, '09_lunch': 0.77, '10_loop': 0.77})     # 03: Bob climbs out of the hatch low in the frame -> words up in the dark vault ceiling
def blue_card(cv, x0, y0, rows, a=1.0, name='card'):
    w = max(font.width(s, sc) for s, _, sc in rows) + 28; h = sum(7 * sc + 8 for _, _, sc in rows) + 16
    x0 = int(x0); y0 = int(y0); x1 = x0 + w; y1 = y0 + h
    ps1_panel(cv.d, x0, y0, x1, y1); y = y0 + 11
    for s, col, sc in rows: cv.ot(s, x0 + 14, y, col, sc, o=1); y += 7 * sc + 8
    cv.used = True; cv.boxes.append((name, (x0 / CW, y0 / CH, x1 / CW, y1 / CH))); return (x0, y0, x1, y1)
def item_card(cv, t):
    if not (CARD[0] <= t < CARD[1]): return
    a = sm(seg01(t, CARD[0], CARD[0] + 0.12))
    rows = [('MYTHIC WAND', (255, 120, 210), 3), ('REQ: 99 INT', WHT, 2)]
    if t >= T_INT:
        fl = int((t - T_INT) * 8) % 2 == 0; rows.append(('YOUR INT: 1', (255, 60, 50) if fl else (140, 40, 40), 2))
    else: rows.append(('YOUR INT: ?', (90, 90, 120), 2))
    w = max(font.width(s, sc) for s, _, sc in rows) + 28
    blue_card(cv, CW * 0.95 - w + int((1 - a) * 30), CH * 0.075, rows, name='MYTHIC WAND card')
def bubble(cv, t, fr):
    if not (BUBBLE[0] <= t < BUBBLE[1]): return
    u = min(1.0, (t - BUBBLE[0]) / 0.14); pr = fr.proj(head_c(fr.KP, 0.32))
    if pr is None: return
    hx, hy = pr[0] * CW / W, pr[1] * CH / H
    rows = ['WHAT IF I', 'ROLL A MAGE?']; sc = 2; tw = max(font.width(s, sc) for s in rows); bw, bh = int((tw + 26) * (0.6 + 0.4 * u)), int((2 * 7 * sc + 22) * (0.6 + 0.4 * u))
    cx = int(min(CW * 0.92 - bw / 2, max(CW * 0.08 + bw / 2, hx + 34))); cy = int(max(CH * 0.07 + bh / 2, hy - 64))
    x0, y0, x1, y1 = cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2
    d = cv.d
    for k, (dx, dy, r) in enumerate(((-0.42, 0.0, 0.55), (0.0, -0.18, 0.62), (0.42, 0.0, 0.55), (0.0, 0.2, 0.6))):        # cloud puffs
        ex, ey = cx + dx * bw, cy + dy * bh; rx, ry = r * bw * 0.62, r * bh * 0.95
        d.ellipse([ex - rx - 2, ey - ry - 2, ex + rx + 2, ey + ry + 2], fill=(0, 0, 0, 255))
    for k, (dx, dy, r) in enumerate(((-0.42, 0.0, 0.55), (0.0, -0.18, 0.62), (0.42, 0.0, 0.55), (0.0, 0.2, 0.6))):
        ex, ey = cx + dx * bw, cy + dy * bh; rx, ry = r * bw * 0.62, r * bh * 0.95
        d.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=(250, 250, 246, 255))
    for k, (f, r) in enumerate(((0.35, 5), (0.65, 3.5))):                       # the trail of small circles to his head
        ex, ey = lerp(cx - bw * 0.25, hx, f), lerp(y1, hy - 8, f)
        d.ellipse([ex - r - 1.5, ey - r - 1.5, ex + r + 1.5, ey + r + 1.5], fill=(0, 0, 0, 255)); d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(250, 250, 246, 255))
    if u >= 1.0:
        y = cy - (2 * 7 * sc + 6) // 2
        for s in rows: font.text(d, s, cx - font.width(s, sc) // 2, y, (30, 30, 60, 255), sc, None); y += 7 * sc + 6
    cv.used = True; cv.boxes.append(('thought bubble', ((cx - bw * 0.72) / CW, (cy - bh * 0.75) / CH, (cx + bw * 0.72) / CW, (cy + bh * 0.75) / CH)))
def inv_card(cv, t):
    if not (INV_CARD[0] <= t < INV_CARD[1]): return
    a = sm(seg01(t, INV_CARD[0], INV_CARD[0] + 0.12)) * (1 - sm(seg01(t, INV_CARD[1] - 0.1, INV_CARD[1])))
    if a < 0.05: return
    x0, y0 = int(CW * 0.05), int(CH * 0.065); w = 246; h = 94
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.d.rectangle([x0 + 10, y0 + 9, x0 + 34, y0 + 33], fill=(60, 30, 70, 255)); cv.d.line([x0 + 14, y0 + 30, x0 + 29, y0 + 14], fill=(255, 120, 210, 255), width=3)
    cv.d.ellipse([x0 + 26, y0 + 9, x0 + 34, y0 + 17], fill=(255, 200, 240, 255))
    cv.ot('LVL 98 WAND', x0 + 44, y0 + 12, (255, 140, 220), 3, o=1)
    u = sm(seg01(t, INV_CARD[0] + 0.1, INV_CARD[0] + 0.9)); fill = 0.4 + 0.59 * u; blink = u >= 1 and int(t * 6) % 2 == 0
    s = f'STASH: {int(round(40 + 59 * u))}/100' + (' FULL' if u >= 1 else ''); cv.ot(s, x0 + 12, y0 + 44, (255, 90, 80) if u >= 1 else WHT, 2, o=1)
    bx0, by0, bx1, by1 = x0 + 12, y0 + 66, x0 + w - 12, y0 + 82
    cv.d.rectangle([bx0 - 1, by0 - 1, bx1 + 1, by1 + 1], fill=(0, 0, 0, 255)); cv.d.rectangle([bx0, by0, bx1, by1], fill=(40, 20, 26, 255))
    cv.d.rectangle([bx0, by0, bx0 + int((bx1 - bx0) * fill), by1], fill=(255, 70, 60, 255) if blink else (200, 40, 40, 255))
    cv.used = True; cv.boxes.append(('inventory card', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); item_card(cv, t); bubble(cv, t, fr); inv_card(cv, t); return cv
def whip(arr, t):
    """whip-pan smear across the time cut + VHS rewind (into the past) / fast-forward (back) tracking bars"""
    for tc, rew in ((T_W1, True), (T_W2, False)):
        if not (tc - TWHIP <= t < tc + TWHIP): continue
        k = 1 - abs(t - tc) / TWHIP; k = k * k * (3 - 2 * k)
        out = arr.copy(); n = 7; sh = int(FW * 0.22 * k)
        for j in range(1, n + 1): out += np.roll(arr, (j * sh // n) * (1 if rew else -1), axis=1)
        out /= (n + 1)
        rng = np.random.default_rng(int(t * 1000))
        for _ in range(int(3 + 6 * k)):                                         # tracking bars
            y = int(rng.uniform(0, FH)); hgt = int(rng.uniform(6, 30)); out[y:y + hgt] = out[y:y + hgt] * 0.4 + rng.uniform(150, 255) * 0.6
        out[..., 2] = np.minimum(255, out[..., 2] + 30 * k) if rew else out[..., 2]
        return out
    return arr
def DECALS_(fr, t):
    D_ = [kit_decal(dcl) for dcl in BV.DECALS]
    if fr.board is not None:
        rows = [('ANTI-PLAYER PROTOCOL', (200, 30, 30), 2, 10), ('1. DROP WRONG CLASS', (30, 40, 140), 2, 44), ('2. ADD GOLD BEAM', (30, 40, 140), 2, 72),
                ('3. WATCH HIM HOARD', (30, 40, 140), 2, 100), ('WORKS ON POE PLAYERS', (200, 30, 30), 2, 128)]                         # 17 Dec: sc 2 (was sc 1, unreadable at 180x320)
        im = Image.new('RGBA', (256, 160), (0, 0, 0, 0)); d_ = ImageDraw.Draw(im)
        for s, col, sc, y in rows: font.text(d_, s, (256 - font.width(s, sc)) // 2, y, col + (255,), sc, None)
        d_.line([(14, 30), (242, 30)], fill=(200, 30, 30, 255), width=2)
        D_.append((fr.board, im, dict(light=True, front=None)))
    if fr.bin is not None:
        D_.append((fr.bin, text_tex([('TRASH', (240, 240, 230), 2, 6)], (60, 26), bg=(60, 70, 64)), dict(light=True, front=None)))
    return D_
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr); arr = whip(arr, t); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the knight in the gold beam light holding up the tiny pink wand, deadpan (no Bob, no hatch, no answer)"""
    cam = shot((0.35, 1.45, 2.35), (-0.05, 1.6, 4.6), 56); _THUMB[0] = True
    return make_thumb(sys.modules[__name__], 2.0, [[('4 HOURS FOR', (255, 226, 70))], [('A PINK WAND?!', PINK2D)]], out, sc=10, y=0.24, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    if fr.board is not None:
        pr = [fr.proj(c) for c in fr.board]
        if all(p is not None for p in pr):
            xs = [p[0] / W for p in pr]; ys = [p[1] / H for p in pr]; boxes.append(('3D whiteboard', (max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys)))))
    heads = [('knight', head_c(fr.KP), 0.2)]
    d = fr.BD; heads.append(('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head'], sit=d['sit']), 0.42))
    if fr.GP is not None: heads.append(('bob', head_c(fr.GP), 0.15))
    near = [('knight', knight_q(dict(fr.KP)))]
    if fr.GP is not None: near.append(('bob', goblin_q(LT.BOB, dict(fr.GP))))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    def bb(t):
        if not bob_visible(t): return None
        P = bstate_bob(t); goblin_q(LT.BOB, P); return P
    return {'knight': kn, 'bob': bb}
JUMP_ALLOW = [(T_W1 - 0.1, T_W1 + 0.1), (T_W2 - 0.1, T_W2 + 0.1), (BOB_ARRIVE[0] - 0.1, BOB_ARRIVE[0] + 0.1), (T_DIVE - 0.2, T_DIVE + 0.4),
              (T_THROW - 0.06, T_THROW + 0.12),                         # the arm whip of the throw itself (a real throw is this fast)
              (T_SPRINT, T_DIVE + 0.05)]                                # the sprint back: ~3 m/s body travel + pumping arms (real speed, no snap)

# ======================= audio =======================
def build_sting(path):
    """0.0 s: the mythic loot BWAANG + bass impact (short: the 'F' of 'Four' starts at 0.08 s)"""
    m = Mix(0.3, (), seed=11)                               # 16 Dec: everything ~20 dB down by 0.08 s (the long DING shimmer lives in the ducked bed)
    m.thud(0.0, 48, 0.5, 0.16, 901); m.put('fx', sfx.impact(0.14, 90, 40, 902), 0.0, 0.3)
    for k, (mi, v) in enumerate(((52, 0.11), (59, 0.08), (64, 0.07))): m.tone(0.0, mi, 0.14, v, 'saw', dec=28, glide=0.0)
    m.tone(0.0, 88, 0.08, 0.05, 'sq', duty=0.25, dec=35)
    tt = np.arange(m.n) / SR; env = np.where(tt < 0.03, 1.0, np.exp(-(tt - 0.03) * 36))
    for k in ('bed', 'mus', 'fx', 'ui'): setattr(m, k, getattr(m, k) * env)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 30, 220) * 0.022                       # big stone vault tone
    for k in range(int(DUR * 1.5)):                                                   # brazier crackles
        t0 = rng.uniform(0, DUR - 0.1); x = m.T(0.012); m.put('bed', m.bp(m.noise(0.012, 300 + k), 1200, 5000) * np.exp(-x * 260), t0, 0.003)
    # ---- the mythic drop: chime cascade + shimmer (the sting carries the 0.0 s hit)
    for k, mi in enumerate((76, 81, 84, 88, 93)): m.tone(0.05 + k * 0.07, mi, 0.7, 0.035, 'tri', dec=3, buf='fx')
    m.put('fx', sfx.sparkle(1.2, 14, 210), 0.1, 0.05); m.put('fx', sfx.shockwave(0.9, 211), 0.0, 0.05)
    m.thud(T_CRUMBLE[1], 55, 0.35, 0.5, 212); m.crunch(T_CRUMBLE[1] + 0.02, 0.12, 213)                  # the boss slumps
    m.tick(T_CATCH, 0.05, 2400); m.tone(T_CATCH, 96, 0.15, 0.02, 'tri', dec=10, buf='fx')               # catch
    m.put('fx', sfx.whoosh(0.18, 600, 3000, 214), T_SNAP - 0.05, 0.06)                                 # snap-zoom
    # ---- music: a short victory fanfare cut by the snap, a dry hold, then the sneaky backstage groove, drama, Tetris, lunch jingle
    for k, mi in enumerate((60, 64, 67, 72)): m.tone(0.0 + k * 0.12, mi, 0.4 if k < 3 else 0.9, 0.03, 'sq', duty=0.5, dec=2.5, buf='mus')
    m.cut('mus', T_SNAP)
    m.pad(T_SNAP + 0.05, T_W1, [48, 55, 58], 0.014)
    m.nb(T_INT, 0.25, 300, 3000, 0.06, 215, buf='ui'); m.put('ui', sfx.scratch(0.3, 216), T_INT, 0.12)      # record scratch
    m.tone(T_INT + 0.05, 40, 0.4, 0.06, 'saw', dec=4, buf='ui'); m.tone(T_INT + 0.05, 41, 0.4, 0.05, 'sq', duty=0.5, dec=4, buf='ui')   # error buzz
    m.menu_tick(CARD[0], 0.04)
    m.put('fx', sfx.rewind(0.5, 217), T_W1 - 0.2, 0.09); m.whoosh(T_W1 - 0.15, 0.3, 0.06, 218)
    m.creak(T_HOPEN, 0.45, 0.07, 300, 219); m.clank(T_HOPEN + 0.42, 0.08, 220, 0.8)                   # metallic hatch
    m.put('fx', sfx.magic(1.0, 221), T_SWORD_UP[0], 0.03)
    m.tone(T_POINT, 38, 0.8, 0.05, 'saw', dec=1.5, glide=-0.1, buf='fx'); m.nb(T_POINT, 0.7, 80, 400, 0.04, 222)   # boss groan
    m.thud(T_KICK + 0.03, 120, 0.12, 0.15, 223); m.clank(T_SWORD_DOWN[1] - 0.05, 0.16, 224, 1.3); m.thud(T_SWORD_DOWN[1], 45, 0.3, 0.4, 225)   # kick + sword clank
    m.nb(T_BIN, 0.2, 800, 4000, 0.03, 226)                                                              # rummage
    m.nb(T_TAPE[0], 0.32, 1500, 9000, 0.07, 227, shape=1); m.nb(T_TAPE[0] + 0.33, 0.12, 2000, 9000, 0.06, 228)   # duct-tape rip
    m.put('fx', sfx.sparkle(0.6, 6, 229), T_SHOW, 0.04)
    BPM = 104; bt = 60 / BPM
    def groove(a, b, v=1.0):                                                              # sneaky retro bass groove (staccato walk)
        line = [36, 0, 43, 41, 36, 0, 39, 38]; k = int(math.ceil(a / (bt / 2)))
        while k * bt / 2 < b:
            tt = k * bt / 2; mi = line[k % 8]
            if mi: m.tone(tt, mi, bt * 0.35, 0.05 * v, 'sq', duty=0.3, dec=8, buf='mus')
            if k % 2 == 0: m.nb(tt, 0.03, 4000, 9000, 0.012 * v, 400 + k, buf='mus')
            k += 1
    groove(T_PUSH - 0.1, T_W2 - 0.05)
    for a in T_TAPS: m.tick(a + 0.11, 0.05, 1500)                                         # pointer taps on the board
    m.put('fx', sfx.whoosh(0.2, 700, 3500, 230), T_POINTBACK, 0.04)
    m.put('fx', sfx.rewind(0.35, 231)[::-1].copy(), T_W2 - 0.18, 0.07); m.whoosh(T_W2 - 0.12, 0.25, 0.06, 232)   # fast-forward back
    m.whoosh(T_THROW, 0.3, 0.08, 233, 400, 4000)                                          # throw
    m.put('fx', sfx.coin(234, 1.6), T_LAND, 0.05); m.put('fx', sfx.shockwave(0.6, 235), T_LAND, 0.04)
    for k, mi in enumerate((79, 84, 88)): m.tone(T_LAND + 0.02 + k * 0.06, mi, 0.5, 0.025, 'tri', dec=4, buf='fx')
    for k in range(2): m.thud(T_WALK0 + 0.05 + 0.36 * k, 110, 0.05, 0.08, 236 + k)              # steps away
    sc = m.T(0.45); m.put('fx', np.sin(2 * np.pi * (2600 - 1800 * sc / 0.45) * sc) * np.exp(-sc * 3) * 0.6 + m.bp(m.noise(0.45, 238), 2000, 6000) * 0.3, T_FREEZE, 0.07)   # brake screech
    m.pad(T_BUBBLE - 0.05, T_SPRINT, [50, 57, 62, 66], 0.03); m.tone(T_BUBBLE, 74, 0.9, 0.04, 'tri', dec=1.5, buf='mus')   # realization chord
    for k in range(5): m.thud(T_SPRINT + 0.05 + k * 0.1, 130, 0.06, 0.06, 240 + k)            # sprint steps
    m.whoosh(T_DIVE - 0.12, 0.25, 0.06, 246); m.nb(T_DIVE, 0.4, 300, 2500, 0.05, 247); m.thud(T_DIVE + 0.05, 80, 0.2, 0.25, 248)   # dive slide
    m.tone(T_HOLO, 84, 0.1, 0.04, 'sq', duty=0.5, dec=15, buf='ui'); m.tone(T_HOLO + 0.07, 91, 0.12, 0.04, 'sq', duty=0.5, dec=15, buf='ui')   # menu open
    for k, t0 in enumerate(T_TOSS):
        m.whoosh(t0, 0.15, 0.03, 250 + k); m.clink(t0 + 0.38, 0.09, 260 + k, 2600 + 300 * k); m.clink(t0 + 0.42, 0.05, 270 + k, 3900 + 200 * k)   # 4 glass clinks
    tt = T_TOSS[0]
    while tt < T_CRAM[1] + 0.3:                                                           # rapid PS1 menu Tetris blips
        m.tone(tt, 81 + int(rng.integers(0, 3)) * 2, 0.04, 0.025, 'sq', duty=0.25, dec=40, buf='ui'); tt += 0.13
    m.thud(T_CRAM[1] - 0.1, 160, 0.08, 0.1, 280); m.tone(T_CRAM[1] - 0.05, 60, 0.18, 0.04, 'sq', duty=0.5, dec=8, glide=-0.2, buf='ui')   # squish into the cell
    m.tone(INV_CARD[0] + 0.9, 45, 0.3, 0.04, 'sq', duty=0.5, dec=5, buf='ui')               # STASH FULL buzz
    groove(T_TOSS[0] - 0.1, T_PULL[0], 0.8)
    # ---- 07: casual lunch-break jingle (light, under the voice)
    jing = [72, 76, 79, 76, 74, 77, 81, 77]; k = 0; tt = T_PULL[0] + 0.2
    while tt < DUR:
        m.tone(tt, jing[k % 8], 0.25, 0.022, 'tri', dec=5, buf='mus'); k += 1; tt += bt / 2
    m.pad(T_PULL[0], DUR, [53, 57, 60], 0.012)
    for k in range(3): m.tick(T_PULL[0] + 0.4 + k * 0.6, 0.025, 1100)                    # the hourglass ticks
    sl = m.T(0.08); m.put('fx', m.bp(m.noise(0.08, 290), 800, 6000) * np.exp(-sl * 60), T_FIVE, 0.22); m.thud(T_FIVE, 200, 0.06, 0.06, 291)   # high-five slap
    m.clink(T_MUG, 0.04, 292, 2200)
    m.thud(T_STAND[1] - 0.1, 50, 0.2, 0.3, 293)
    for t0 in (T_SIP_B, T_SIP_G):                                                         # coffee slurps
        s_ = m.T(0.35); m.put('fx', m.bp(m.noise(0.35, int(t0 * 10)), 400, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * s_)) * np.exp(-s_ * 4), t0, 0.05)
    k = 0
    while T_STROLL + k * 0.5 < DUR: m.thud(T_STROLL + k * 0.5, 60, 0.09, 0.12, 300 + k); k += 1   # boss steps
    m.menu_tick(Q_T0, 0.05)                                                               # cursor blip
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'wcl', SLUG)
