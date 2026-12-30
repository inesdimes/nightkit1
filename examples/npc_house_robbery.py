"""NPC HOUSE ROBBERY (npc_house_robbery, 30 Dec 2026; story + structure by Gemini, pasted by Enes).
Title: Why do RPG heroes rob every villager's house? NO narrator: the KNIGHT and VILLAGER TOM talk (tools/tts/nhr.py).
Set: scenes/cold_stone_cottage (NEW). Props: assets/family_chest, wooden_latch, villager_tom (NEW), clay_pot (+ pot_burst, tall, rubble).
Visual joke without sound: a knight with a saint's halo smashes a poor man's pots and empties his chest under a note that begs him not to; the
villager shuts a thin door with ONE tiny latch, and the giant sword cannot scratch it.
Baits (CLAUDE.md s.9): Tom says "five pots" and "last ten gold", the note says POTS SMASHED: 6 / CONTENTS: 12 GOLD (six broken pots really are in the
room: 2 by the door at frame 0, the urn, 3 on the table); pause-and-read savings note; the 3-row blue choice box; the jab at players who loot houses.
    python examples/npc_house_robbery.py timings | TEST=0,3.2,12 python examples/npc_house_robbery.py | PART=qa python examples/npc_house_robbery.py
    bash tools/short_final_runner.sh npc_house_robbery nhr"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.cold_stone_cottage as CC
from assets.clay_pot import clay_pot, pot_burst, rubble
from assets.family_chest import chest, coin, coin_spots, lip
from assets.wooden_latch import latch, tip as latch_tip
from assets.villager_tom import TOM, tom, ladle, halo, badge
from nightkit import sfx, fx as FX
import soundfile as _sf

_cross = np.cross                                                # fast 3-vector cross product (from uls_common: frames bit-identical)
def _fast_cross(a, b, *k, **kw):
    if not k and not kw:
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape == (3,) and b_.shape == (3,):
            t_ = np.result_type(a_, b_); x, y, z = a_.tolist(); u, v, w = b_.tolist()
            if t_ == np.float64 or t_.kind in 'iu': return np.array([y * w - z * v, z * u - x * w, x * v - y * u], t_)
    return _cross(a, b, *k, **kw)
np.cross = _fast_cross

SLUG = 'npc_house_robbery'; TITLE = "Why do RPG heroes rob every villager's house?"
BEATS = [('01_k_greet', 0.08, 2.7, 'frame 0: the urn explodes under his sword, golden halo, 2 coins', ''),
         ('02_t_urn', 3.2, 6.4, 'Tom drops his ladle; the knight marches along the table: 3 more pots', ''),
         ('03_k_law', 6.9, 10.9, 'gold hero badge, he kicks the family chest open', ''),
         ('04_t_karma', 11.9, 16.3, 'the savings note above the chest; he reads it, nods, takes all 12 coins', ''),
         ('05_k_tax', 16.8, 20.9, 'sunbeam on his halo, wipes his gauntlets', ''),
         ('06_t_latch', 22.9, 26.3, 'door slam, ONE tiny latch, the giant sword does nothing', ''),
         ('07_k_missed', 26.7, 29.7, 'bangs on the door, spots the last pot (-> frame 0); choice box', '')]
GAPS = (0.50, 0.48, 0.92, 0.56, 2.02, 0)
def _anchors():
    rp = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json')
    if not os.path.exists(rp): return {}
    cl = json.load(open(rp, encoding='utf-8'))['clips']; S = [c['dur'] - 2 * c.get('pad', 0.08) for c in cl]; t = 0.08; out = {}
    for b, d, g in zip(BEATS[1:], S, GAPS): t += d + g; out[b[0]] = t
    return out
VOICE, DUR = place_voice_tight(SLUG, _anchors(), gap=0.40, lead=0.08, last_gap=0.40, end_air=0.12, measure=True)
N = int(round(DUR * FPS)); BEATS = voice_beats(BEATS, VOICE, SLUG)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - KNIGHT + VILLAGER TOM (synthetic cast, tools/tts/nhr.py)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}
S1, S2, S3, S4, S5, S6, S7 = (S_[b[0]] for b in BEATS); E1, E2, E3, E4, E5, E6, E7 = (E_[b[0]] for b in BEATS)

# ======================= speech envelopes =======================
def _env():
    out = {'k': np.zeros(int(DUR * 100) + 40), 't': np.zeros(int(DUR * 100) + 40)}
    if not VOICE: return out
    rp = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json'), encoding='utf-8'))
    for c, p in zip(rp['clips'], VOICE):
        y, sr = _sf.read(os.path.join(ROOT, 'projects', SLUG, c['clip'].replace(chr(92), '/'))); y = y if y.ndim == 1 else y.mean(1)
        w = sr // 100; e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]); e = np.convolve(e / (e.max() + 1e-9), np.ones(4) / 4, 'same')
        i0 = max(0, int(round(p[1] * 100))); who = 'k' if '_k_' in p[0] else 't'; n = min(len(e), len(out[who]) - i0); out[who][i0:i0 + n] = np.maximum(out[who][i0:i0 + n], e[:n])
    return out
ENV = _env()
def talk(who, t): i = int(t * 100); a = ENV[who]; return float(a[i]) if 0 <= i < len(a) else 0.0

# ======================= beats =======================
def onframe(t): return math.ceil(float(t) * FPS - 1e-6) / FPS   # hard cuts sit exactly on a frame
T_URN = -0.05                                                    # the urn is already breaking in frame 0
T_LADLE = E1 + 0.22
SM = [S2 + 0.72, S2 + 1.36, S2 + 2.00]                           # the three table pots
T_CUT3 = onframe(E2 + 0.20)
T_KICK = word_t('03_k_law', 'locked', S3 + 2.5) + 0.34           # "your door would be LOCKED" -> CREAK-BANG
T_CUT4 = onframe(E3 + 0.12)
T_READ = (S4 + 0.30, S4 + 0.82)                                  # he reads the note, nods
SC = [T_CUT4 + 0.10 + 0.17 * k for k in range(4)] + [S4 + 1.10 + 0.21 * k for k in range(8)]     # 12 coins
T_CUT5 = onframe(E4 + 0.18)
T_CUT6 = onframe(E5 + 0.10)
T_SLAM = T_CUT6 + 0.74
T_OUT6 = onframe(T_CUT6 + 0.88); T_LATCH = T_OUT6 + 0.29                  # hard cut outside: *CLICK*
T_IN6 = onframe(T_LATCH + 0.45)
_c6 = _CLIP0.get('06_t_latch', S6 - 0.08)
TH = [_c6 + 0.70, _c6 + 2.24]                                    # THUNK in the pauses: "Oh no. | A tiny wooden latch. | Guess..."
T_STEP = TH[1] + 0.35
BANG = [S7 - 0.05 + 0.27 * k for k in range(5)]
T_SPOT = word_t('07_k_missed', 'ooh', S7 + 2.3) - 0.52           # freezes: the last pot
T_WIND = word_t('07_k_missed', 'missed', S7 + 2.5) - 0.28
Q_T0 = S7 - 0.02
LOCK = (T_IN6 + 0.10, Q_T0 - 0.82)
HOOK1 = E1 + 0.12
KARMA = (S5 + 0.75, S5 + 2.45)
POPUPS = [('karma HUD', 0.0, HOOK1), ('karma sparkle', *KARMA), ('locked', *LOCK), ('closing question', Q_T0, DUR)]

# ======================= set pieces =======================
CH = V((1.45, 0.0, 1.75)); STAND = V((0.13, 0.0, -0.10)); STAND_H = 0.60; URN = STAND + V((0, STAND_H, 0)); URN_S, URN_T = 0.88, 1.38
TX0, TX1, TZ0, TZ1, TTOP = CC.TABLE
PX = (-0.52, -0.07, 0.34); POTZ = 2.10; POTS = [V((x, TTOP, POTZ)) for x in PX]; POT_S = (0.74, 0.80, 0.72)
LAST = V((-0.925, CC.LEDGE_Y, CC.ZB + 0.12)); LAST_S = 0.56
def ground(x, z): return TTOP if TX0 - 0.01 < x < TX1 + 0.01 and TZ0 - 0.01 < z < TZ1 + 0.01 else 0.0
def ground0(x, z): return STAND_H if math.hypot(x - STAND[0], z - STAND[2]) < 0.17 else 0.0
_RUB = None
def pots(t):
    global _RUB
    if _RUB is None: _RUB = rubble((-1.55, 0, 1.25), 0.85, 5) + rubble((-2.25, 0, 0.75), 0.8, 9)                                    # the two pots behind the kicked-in door
    Q = list(_RUB) + pot_burst(URN, URN_S, t - T_URN, (0.95, 0.05, -0.55), ground0, 3, URN_T, 0.95)
    for k, (p, s) in enumerate(zip(POTS, POT_S)):
        Q += clay_pot(p, s, 0.7 * k) if t < SM[k] else pot_burst(p, s, t - SM[k], (0.75, 0.2, 0.1), ground, 20 + k, 1.0, 0.9, zmax=CC.ZB - 0.05)
    Q += clay_pot(LAST, LAST_S, 0.4)
    if t < 1.1: Q += FX.puff(t, T_URN, URN + V((0.04, 0.30, 0)), 0.9, 8, 0.27, (120, 122, 130), 4)                                    # grandmother
    return Q
def stand_q():
    Q = kit_.cyl(STAND, 0.17, STAND_H - 0.05, STAND_H, 10, CC.PLANK_B, top=CC.PLANK_A, mat='wood')
    for a in (0.5, 2.6, 4.7): d = V((math.cos(a), 0, math.sin(a))); Q += tag(hd.limb(tuple(STAND + d * 0.15 + V((0, 0.01, 0))), tuple(STAND + d * 0.10 + V((0, STAND_H - 0.05, 0))), 0.022, 0.022, CC.BEAM, n=5, m=1), 'wood')
    return Q
from scenes import kit as kit_
def dinner():
    Q = kit_.cyl((0.12, 0, 1.98), 0.075, TTOP, TTOP + 0.05, 9, (206, 218, 232), top=(150, 116, 84)) + hd.ellip((-0.30, TTOP + 0.035, 1.99), np.eye(3), (0.09, 0.04, 0.055), 8, 4, (214, 176, 120))   # soup + bread
    return tag(Q, 'dirt')
def door_k(t):
    if t < T_CUT6: return 1.0
    return 1.0 - motion.smooth(seg01(t, T_SLAM - 0.15, T_SLAM)) ** 1.5 if t < T_SLAM else 0.0
def door_jolt(t): return sum(0.014 * math.exp(-(t - p) * 16) * math.sin((t - p) * 90) for p in TH + BANG if 0 <= t - p < 0.3)
LP = V((CC.DOOR[1] + 0.045, 1.22, CC.ZO + 0.044))
def latch_k(t): return 0.0 if t < T_LATCH - 0.09 else back(seg01(t, T_LATCH - 0.09, T_LATCH + 0.04), 1.2)
def lid_k(t):
    if t < T_KICK: return 0.0
    u = seg01(t, T_KICK, T_KICK + 0.20); return motion.ease_out(u) + (0.05 * math.sin((t - T_KICK - 0.2) * 26) * math.exp(-(t - T_KICK - 0.2) * 9) if u >= 1 else 0.0)
def coins_left(t): return 12 - sum(1 for s in SC if t >= s)

# ======================= the knight =======================
A_ = body.arm; mir = body.mirror
K1 = (-0.42, 0.30); K3 = (0.61, 1.38); K4 = (0.52, 1.66); K5 = (0.45, 0.95); KD = (-1.86, 1.22); KB = (-1.36, 2.12); KW = (-1.52, 1.62)
YAW1 = PI - 0.75; YAW2 = PI / 2 - 0.42
W2 = Walker([(E1 + 0.02, K1), (SM[0] - 0.12, (PX[0] - 0.33, 1.34)), (SM[1], (PX[1] - 0.33, 1.40)), (SM[2] - 0.06, (-0.25, 1.24))], 0.30, yaw0=YAW1)
W6 = Walker([(T_CUT6 - 0.02, (-0.42, 0.80)), (T_CUT6 + 0.62, (-1.02, 1.00))], 0.28, yaw0=-PI / 2)
W7 = Walker([(T_STEP, KD), (T_STEP + 0.70, KB), (T_SPOT + 0.02, KB), (T_WIND + 0.12, KW)], 0.24, yaw0=0.0)
def kwhere(t):
    """base (x, z), yaw, walk phase, walk weight"""
    if t < T_CUT3:
        b, y, ph, ww = W2.state(t); u = sm(seg01(t, E1 - 0.05, SM[0] - 0.35)); yw = angl(YAW1, YAW2, u) + (0.42 * sm(seg01(t, SM[2] + 0.15, SM[2] + 0.5))); return (b[0], b[2]), yw, ph, ww
    if t < T_CUT4: return K3, PI + 0.12 - 0.10 * sm(seg01(t, T_KICK - 0.3, T_KICK)), None, 0.0
    if t < T_CUT5: return K4, PI / 2 + 0.16, None, 0.0
    if t < T_CUT6: return K5, PI + 0.04, None, 0.0
    if t < T_OUT6: b, y, ph, ww = W6.state(t); return (b[0], b[2]), -PI / 2 + 0.35 + 0.35 * sm(seg01(t, T_SLAM - 0.1, T_SLAM + 0.1)), ph, ww
    b, y, ph, ww = W7.state(t); yw = 0.32 - 0.10 * sm(seg01(t, T_STEP, T_STEP + 0.5)) + (0.98 * sm(seg01(t, T_SPOT + 0.02, T_SPOT + 0.50))); return (b[0], b[2]), yw, ph, ww
ST2 = dict(rf=(0.15, 0.075, 0.03), lf=(-0.15, 0.075, 0.01))
def Lh(*a, **k): return mir(A_(*a, **k))
SWR = A_(0.10, 0.02, 0.44, palm=(-0.2, -1, 0), pole=(1, -0.6, -0.4), fingers='grip')                       # the blow lands in front of him
K_SLASH0 = dict(ST2, r=A_(0.24, 0.16, 0.40, palm=(-0.3, -1, 0), pole=(1, -0.2, -0.4), fingers='grip'), l=Lh(0.40, 0.10, 0.16, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='open'), lean=0.10, twist=-0.10, head=(0.10, -0.04, 0.0), face='laughing', rf=(0.17, 0.075, 0.20), lf=(-0.16, 0.075, -0.14))
K_SLASH1 = dict(K_SLASH0, r=A_(-0.02, -0.12, 0.42, palm=(-0.3, -1, 0), pole=(1, -0.6, -0.4), fingers='grip'), twist=0.22, lean=0.14)
K_SNATCH = dict(K_SLASH1, r=A_(0.27, -0.06, 0.24, palm=(-1, 0, 0), pole=(1, -0.6, -0.6), fingers='grip'), l=Lh(0.26, 0.20, 0.36, palm=(0.2, 0.6, -1), pole=(1, -0.8, -0.2), fingers='fist'), twist=0.0, lean=-0.02, head=(0.10, -0.08, 0.06), face=('proud', dict(eyesR=0.85, eyesL=0.85)))
K_GREET = dict(K_SNATCH, l=Lh(0.36, 0.34, 0.14, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='wave'), lean=-0.06, head=(0.25, -0.10, 0.10), face='laughing', osc=[('lwrist', 1, 0.34, 2.6), ('head', 2, 0.03, 1.4)])
K_CHECK = dict(K_SNATCH, l=Lh(0.20, 0.10, 0.42, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), lean=0.06, head=(0.05, 0.12, -0.08), face=('smug', dict(look=(0.0, -0.2))), osc=[('lhc', 0, 0.03, 2.2)])
K_UP = dict(r=A_(0.27, 0.40, 0.02, palm=(-1, 0, 0.2), pole=(1, 0.1, -0.4), fingers='grip'), l=Lh(0.30, -0.18, 0.18, fingers='relaxed'), lean=-0.06, twist=-0.10, head=(-0.25, -0.02, 0.0), face='smug')
K_HIT = dict(r=SWR, l=Lh(0.32, -0.10, -0.06, fingers='open'), lean=0.13, twist=0.24, head=(-0.25, 0.04, 0.0), face='laughing')
class Shots:
    """one body.Performer per camera shot: no blend, head lag or face lag leaks over a hard cut"""
    def __init__(self, spec, keys, cuts, seed):
        self.c = [-9.0] + sorted(cuts); self.p = []
        for a, b in zip(self.c, self.c[1:] + [1e9]):
            ks = [k for k in keys if a - 1e-6 <= k[0] < b - 1e-6]; self.p.append(body.Performer(spec, [(a - 5.0 if a > 0 else ks[0][0],) + tuple(ks[0][1:])] + ks[1:], seed=seed) if ks else None)
    def at(self, t, **kw): i = max(k for k, c in enumerate(self.c) if t >= c - 1e-6); return (self.p[i] or self.p[i - 1]).at(t, **kw)
K_STROLL = dict(r=A_(0.25, -0.06, 0.24, palm=(-1, 0, 0), pole=(1, -0.8, -0.5), fingers='grip'), l=mir(body.REST), lean=-0.05, head=(0.0, -0.10, 0.0), face='proud')
K_ADMIRE = dict(K_STROLL, osc=[('head', 2, 0.05, 1.5), ('pel', 0, 0.015, 1.1), ('rhc', 1, 0.012, 1.7)])          # v2: stays at the table, never walks behind Tom
K_BADGE = dict(ST2, r=A_(0.27, 0.13, 0.37, palm=(0, 0.1, -1), pole=(1, -0.9, -0.2), fingers='pinch', wrist=(-0.2, 0.0)), l=Lh(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0)), lean=-0.07, head=(0.12, -0.08, 0.08), face=('smug', dict(look=(0.0, 0.0))), osc=[('rhc', 1, 0.016, 2.0), ('head', 2, 0.03, 1.2), ('pel', 0, 0.012, 0.9)])
K_BADGE2 = dict(K_BADGE, head=(-0.10, -0.06, -0.08), face=('proud', dict(eyesR=0.8, eyesL=0.8)))
K_CHAMB = dict(K_BADGE, lf=(-0.12, 0.50, 0.10), lkpole=(-0.5, 0.2, 1.0), side=0.10, lean=-0.08)
K_KICK = dict(K_BADGE, lf=(-0.51, 0.61, 0.04), lkpole=(-0.5, 0.6, 1.0), side=0.17, lean=-0.10, head=(0.10, -0.08, 0.10), face='smug')
K_LAW = dict(K_BADGE, r=A_(0.31, 0.22, 0.34, palm=(0, 0.1, -1), pole=(1, -0.9, -0.2), fingers='pinch', wrist=(-0.2, 0.0)), l=Lh(0.26, 0.20, 0.30, palm=(0, 0, 1), pole=(1, -0.9, -0.2), fingers='one'), head=(0.05, -0.12, 0.0), face='proud', osc=[('lhc', 1, 0.03, 3.0), ('head', 0, 0.04, 2.0)])
BEND = dict(rf=(0.17, 0.075, 0.10), lf=(-0.17, 0.075, -0.16), crouch=0.17, lean=0.62)
K_SCOOP = dict(BEND, r=A_(0.18, -0.16, 0.44, palm=(-0.2, -1, 0.1), pole=(1, 0.3, -0.6), fingers='claw'), l=Lh(0.16, -0.18, 0.42, palm=(-0.2, -1, 0.1), pole=(1, 0.3, -0.6), fingers='claw'), head=(0.10, -0.16, 0.0), face=('laughing', dict(eyesR=0.5, eyesL=0.5)), osc=[('rhc', 2, 0.055, 2.5), ('lhc', 2, -0.055, 2.5), ('lean', None, 0.02, 2.5)])
K_READ = dict(rf=(0.17, 0.075, 0.10), lf=(-0.17, 0.075, -0.16), crouch=0.06, r=A_(-0.03, -0.03, 0.17, palm=(0, 0, -1), pole=(1, -0.9, 0.0), fingers='open', wrist=(-0.3, 0.0)), l=Lh(0.26, -0.40, 0.12, fingers='relaxed'), lean=0.10, head=(-0.42, -0.34, 0.10), face=('sad', dict(eyesR=0.8, eyesL=0.8, look=(0.0, 0.35))))
K_NOD = dict(K_READ, head=(-0.36, 0.20, 0.04), face=('sad', dict(eyesR=0.05, eyesL=0.05)))
K_POCKET = dict(rf=(0.17, 0.075, 0.08), lf=(-0.17, 0.075, -0.10), r=A_(0.23, -0.32, 0.10, palm=(-1, 0, 0), pole=(1, 0, -0.8), fingers='fist'), l=Lh(0.30, -0.10, 0.24, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='open'), lean=-0.08, head=(0.35, -0.10, 0.08), face='smug', osc=[('rhc', 1, 0.025, 4.0), ('head', 2, 0.04, 1.6)])
WIPE = dict(ST2, r=A_(0.075, -0.14, 0.32, palm=(-1, 0, 0), pole=(1, -0.8, -0.3), fingers='open', wrist=(-0.3, 0.0)), l=Lh(0.075, -0.14, 0.32, palm=(-1, 0, 0), pole=(1, -0.8, -0.3), fingers='open', wrist=(-0.3, 0.0)))
K_WIPE = dict(WIPE, lean=-0.05, head=(0.06, -0.10, 0.06), face='proud', osc=[('rhc', 1, 0.045, 3.0), ('lhc', 1, -0.045, 3.0), ('head', 2, 0.03, 1.1)])
K_FIVE = dict(ST2, r=A_(0.31, 0.22, 0.24, palm=(0, 0, 1), pole=(1, -0.8, -0.2), fingers='five'), l=Lh(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0)), lean=-0.08, head=(0.10, -0.12, 0.08), face='proud', osc=[('rhc', 1, 0.03, 2.4), ('head', 0, 0.03, 1.8)])
K_TAX = dict(K_FIVE, r=A_(0.13, -0.05, 0.20, palm=(0, 0, -1), pole=(1, -0.9, 0.0), fingers='open', wrist=(-0.3, 0.0)), lean=-0.10, head=(-0.08, -0.16, -0.08), face=('smug', dict(eyesR=0.35, eyesL=0.35)))
K_BYE = dict(K_FIVE, r=A_(0.33, 0.33, 0.12, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='wave'), head=(0.05, -0.06, 0.12), face='laughing', osc=[('rwrist', 1, 0.38, 3.0)])
K_STRUT = dict(r=body.REST, l=mir(body.REST), lean=-0.06, head=(0.0, -0.10, 0.0), face='proud')
K_HUH = dict(body.GESTURES['shocked'], head=(0.0, -0.06, 0.12))
K_WIND = dict(r=A_(0.24, 0.36, 0.02, palm=(-1, 0, 0.2), pole=(1, 0.1, -0.4), fingers='grip'), l=Lh(0.08, 0.30, 0.10, palm=(-1, 0, 0.2), pole=(1, 0.0, -0.3), fingers='grip'), lean=-0.12, twist=-0.08, head=(0.0, -0.04, 0.0), face='determined')
K_THUNK = dict(r=A_(0.10, 0.02, 0.44, palm=(-1, 0, 0), pole=(1, -0.6, -0.4), fingers='grip'), l=Lh(0.02, -0.04, 0.38, palm=(-1, 0, 0), pole=(1, -0.8, -0.3), fingers='grip'), lean=0.18, twist=0.06, head=(0.0, 0.02, 0.0), face='angry')
K_STARE = dict(r=A_(0.27, -0.20, 0.26, palm=(-1, 0, 0), fingers='grip'), l=Lh(0.30, 0.02, 0.30, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='open'), lean=0.02, head=(0.55, -0.04, 0.12), face='shocked', osc=[('head', 1, 0.10, 2.4)])
K_RATTLE = dict(r=A_(0.30, -0.26, 0.10, palm=(-1, 0, 0), fingers='grip'), l=Lh(0.16, -0.22, 0.32, palm=(0, -1, 0), pole=(1, -0.6, -0.4), fingers='grip'), lean=0.10, head=(0.20, 0.0, 0.0), face='scared', osc=[('lhc', 1, 0.030, 5.0), ('pel', 0, 0.02, 5.0), ('head', 2, 0.05, 2.5)])
K_BANG = dict(r=A_(0.30, -0.26, 0.10, palm=(-1, 0, 0), fingers='grip'), l=Lh(0.18, 0.14, 0.32, palm=(0, -0.2, 1), pole=(1, -0.8, -0.3), fingers='fist'), lean=0.08, head=(0.60, -0.06, 0.05), face='scared', osc=[('head', 2, 0.05, 3.7)])
K_SPOT = dict(r=A_(0.30, -0.22, 0.14, palm=(-1, 0, 0), fingers='grip'), l=Lh(0.26, 0.04, 0.34, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='spread'), lean=0.0, head=(0.10, -0.02, 0.0), face=('shocked', dict(eyesR=1.35, eyesL=1.35, open=0.15, look=(0.3, 0.0))))
K_GREED = dict(K_SPOT, l=Lh(0.10, -0.02, 0.26, palm=(0, 0, -1), pole=(1, -0.9, 0.0), fingers='claw'), lean=0.10, head=(0.0, 0.0, 0.06), face=('laughing', dict(eyesR=1.15, eyesL=1.15, open=0.5)))
K_RAISE = dict(r=A_(0.26, 0.42, 0.00, palm=(-1, 0, 0.2), pole=(1, 0.0, -0.4), fingers='grip'), l=Lh(0.30, 0.02, 0.30, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='open'), lean=-0.10, twist=-0.18, head=(0.05, -0.02, 0.0), face=('laughing', dict(eyesR=0.9, eyesL=0.9)))
K_DOWN = dict(K_RAISE, r=A_(0.14, 0.16, 0.36, palm=(-1, 0, 0.0), pole=(1, -0.3, -0.4), fingers='grip'), lean=0.08, twist=0.06)
_k = [(-5.0, K_SLASH0), (-0.02, K_SLASH1, dict(blend=0.20)), (0.24, K_SNATCH, dict(blend=0.34)), (0.72, K_GREET, dict(blend=0.36)), (word_t('01_k_greet', 'just', 1.4) - 0.1, K_CHECK, dict(blend=0.42)), (E1 - 0.06, K_STROLL, dict(blend=0.80))]
for k, p in enumerate(SM): _k += [(p - 0.49, K_UP, dict(blend=0.36)), (p - 0.11, K_HIT, dict(blend=0.13))]
_k += [(SM[2] + 0.24, K_ADMIRE, dict(blend=0.4)), (T_CUT3, K_BADGE, dict(blend=0.02)), (S3 + 1.0, K_BADGE2, dict(blend=0.5)), (T_KICK - 0.36, K_CHAMB, dict(blend=0.24)), (T_KICK - 0.10, K_KICK, dict(blend=0.12)), (T_KICK + 0.14, K_CHAMB, dict(blend=0.24)), (T_KICK + 0.36, K_LAW, dict(blend=0.55)),
       (T_CUT4, K_SCOOP, dict(blend=0.02)), (T_READ[0] - 0.22, K_READ, dict(blend=0.40)), (T_READ[1] - 0.08, K_NOD, dict(blend=0.22)), (T_READ[1] + 0.16, K_SCOOP, dict(blend=0.36)), (SC[-1] + 0.28, K_POCKET, dict(blend=0.50)),
       (T_CUT5, K_WIPE, dict(blend=0.02)), (word_t('05_k_tax', 'five', S5 + 0.8) - 0.30, K_FIVE, dict(blend=0.42)), (word_t('05_k_tax', 'last', S5 + 2.0), K_WIPE, dict(blend=0.45)), (word_t('05_k_tax', 'hero', S5 + 3.0) - 0.30, K_TAX, dict(blend=0.40)), (word_t('05_k_tax', 'bye', S5 + 3.7) - 0.22, K_BYE, dict(blend=0.36)),
       (T_CUT6, K_STRUT, dict(blend=0.02)), (T_SLAM - 0.16, K_HUH, dict(blend=0.24)), (T_IN6, K_WIND, dict(blend=0.02))]
for p in TH: _k += [(p - 0.58, K_WIND, dict(blend=0.44)), (p - 0.12, K_THUNK, dict(blend=0.12)), (p + 0.14, K_STARE, dict(blend=0.34))]
_k += [(T_STEP + 0.18, K_RATTLE, dict(blend=0.45)), (S7 - 0.32, K_BANG, dict(blend=0.26)), (T_SPOT, K_SPOT, dict(blend=0.22)), (T_SPOT + 0.42, K_GREED, dict(blend=0.30)), (T_WIND, K_RAISE, dict(blend=0.48)), (DUR - 0.20, K_DOWN, dict(blend=0.22))]
KPERF = Shots(KS, _k, (T_CUT3, T_CUT4, T_CUT5, T_CUT6, T_IN6), 71)
# the blade: direction in the body's yaw frame, slerped between keys
UPB = (0.14, 0.46, -0.87); FWD = (-0.45, 0.02, 0.90); LOW = (0.34, 0.52, -0.78); BACKD = (0.20, 0.34, -0.92); TRAIL = (0.34, -0.66, -0.66)
_sd = [(-0.14, (0.75, 0.35, 0.55)), (0.0, (-0.10, -0.05, 1.0)), (0.13, (-0.36, -0.62, 0.70)), (0.45, LOW), (SM[0] - 0.42, LOW)]
for p in SM: f_ = FWD if p < SM[2] else (-0.66, 0.02, 0.75); _sd += [(p - 0.13, UPB), (p, f_), (p + 0.12, (-0.45, -0.02, 0.89) if p < SM[2] else (-0.66, -0.02, 0.75))]      # v2: the third blow goes straight over the table, away from Tom
_sd += [(SM[2] + 0.42, (-0.50, 0.85, 0.10)), (T_CUT3, (-0.40, 0.88, 0.14)), (T_OUT6, BACKD)]      # v2: raised over the table, clear of both faces
for p in TH: _sd += [(p - 0.14, (0.10, 0.46, -0.88)), (p, (-0.20, 0.10, 1.0)), (p + 0.06, (-0.17, 0.24, 0.97)), (p + 0.42, (-0.06, -0.62, 0.55))]
_sd += [(T_STEP + 0.3, TRAIL), (T_WIND, TRAIL), (T_WIND + 0.34, (0.0, 0.42, -0.90)), (DUR - 0.20, (0.05, 0.46, -0.88)), (DUR - 0.11, (0.80, 0.42, -0.10)), (DUR - 0.01, (0.0, 0.22, 0.97))]
def sword_dir(t):
    if t <= _sd[0][0]: return nz(V(_sd[0][1]))
    for (a, da), (b, db) in zip(_sd, _sd[1:]):
        if a <= t < b:
            u = (t - a) / max(1e-6, b - a); u = u * u if b in SM + TH else sm(u); x, y = nz(V(da)), nz(V(db)); om = math.acos(max(-1, min(1, float(x @ y))))
            return x if om < 1e-4 else nz((x * math.sin((1 - u) * om) + y * math.sin(u * om)) / math.sin(om))
    return nz(V(_sd[-1][1]))
def giant(g, d, up, length=1.02, k=1.32):
    """the series sword, 1.3x: broader and longer (it has to look absurd next to the latch)"""
    g = np.asarray(g, float); Q = hd.sword((0, 0, 0), tuple(d), tuple(up), length=length / k)
    for q in Q: q['p'] = [tuple(g + k * np.asarray(p, float)) for p in q['p']]; q['c'] = g + k * np.asarray(q['c'], float)
    return tag(Q, 'metal')
BLADE = 1.02 + 0.066
def in_hand(t): return t < T_CUT3 or t >= T_OUT6
HOP = lambda t: 0.0
def kstate(t):
    b, yaw, ph, ww = kwhere(t); P = KPERF.at(t, talk=talk('k', t)) if ph is None else KPERF.at(t, talk=talk('k', t), walk=ph, stride=0.28, walk_w=ww)
    P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw
    if t >= S7 - 0.35 and t < T_SPOT + 0.1:                       # the fist on the door
        w = sm(seg01(t, S7 - 0.30, S7 - 0.12)) * (1 - sm(seg01(t, T_SPOT - 0.08, T_SPOT + 0.08))); d = min(abs(t - p) for p in BANG); off = 0.17 * sm(seg01(d, 0.0, 0.12))
        set_hand(KS, P, 'l', (KB[0] - 0.24, 1.42, CC.DOOR_Z - 0.10 - off), w, 'fist')
    if T_STEP + 0.4 <= t < S7 - 0.25:
        w = sm(seg01(t, T_STEP + 0.4, T_STEP + 0.72)) * (1 - sm(seg01(t, S7 - 0.42, S7 - 0.26))); set_hand(KS, P, 'l', CC.KNOB + V((0.012 * math.sin(t * 40), 0.018 * math.sin(t * 33), -0.055)), w, 'grip')
    return P
_KC = {}
def knight_faces(t):
    key = round(t, 5)
    if key in _KC: return _KC[key]
    P = kstate(t); K = knight_q(P); X = []; Ry_ = hd.Ry(P['yaw']); g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); P['_sw'] = None
    if in_hand(t):
        d = Ry_ @ sword_dir(t); up = P['_rpalm'] if abs(float(nz(P['_rpalm']) @ d)) < 0.93 else P['_RW'] @ V((1.0, 0, 0)); X += giant(g, d, up); P['_sw'] = (g, d)
    else:                                                         # sheathed across his back
        R = P['_RW']; h = P['_chest'] + R @ V((0.19, 0.19, -0.18)); X += giant(h, R @ nz(V((-0.42, -0.90, -0.05))), R @ V((0, 0, -1.0)), 0.95)
    HR = P['_RH']; hc = np.asarray(P['_head'], float) + V((0, 0.345 + 0.012 * math.sin(2 * PI * t / 1.7), 0)); cam = np.asarray(cam_at(t)['cam'], float); to = cam - hc; to[1] = 0; to = nz(to); ax = np.cross(V((0, 1.0, 0)), to)
    a = 0.52; nrm = nz(V((0, 1.0, 0)) * math.cos(a) + to * math.sin(a)); RR = np.column_stack([ax, nrm, np.cross(ax, nrm)]); P['_halo'] = hc
    X += halo(hc, RR, t * (2.2 if t < T_CUT5 or t >= T_CUT6 else 5.0), 0.150)
    if T_CUT3 <= t < T_CUT4: X += badge(g + P['_rpalm'] * 0.0 + V((0, 0.085, -0.03)), nz(cam - g), (0.05 * math.sin(t * 3), 1, 0), 1.25)
    if 0.5 <= t < 0.95: pass
    if len(_KC) > 6: _KC.clear()
    _KC[key] = (K, X, P); return _KC[key]

# ======================= Tom =======================
T1 = (0.68, 0.44); T4 = (0.04, 1.00); T5 = (1.22, 1.16); TL = (-0.93, CC.ZO + 0.48); TW = (-0.535, CC.ZO + 0.24)
W6T = Walker([(T_CUT6 - 0.02, (0.22, 1.56)), (T_CUT6 + 0.24, (-1.05, 1.66)), (T_CUT6 + 0.44, (-1.82, 2.30)), (T_CUT6 + 0.68, (-1.80, 3.40))], 0.42, yaw0=-PI / 2)
def twhere(t):
    if t < T_CUT3: return T1, angl(PI + 0.42, -PI / 2 - 0.35, sm(seg01(t, E1 + 0.05, S2 + 0.35))) + (0.30 * sm(seg01(t, SM[1], SM[2]))) , None, 0.0, 0.0
    if t < T_CUT4: return T4, PI / 2, None, 0.0, 0.0
    if t < T_CUT5: return T4, PI / 2 + 0.95 + 0.12 * math.sin(t * 1.3), None, 0.0, 0.0
    if t < T_CUT6: return T5, PI + 0.40, None, 0.0, 0.0
    if t < T_OUT6: b, y, ph, ww = W6T.state(t); return (b[0], b[2]), y, ph, ww, 0.0
    if t < T_IN6: return TL, -PI / 2 - 0.30, None, 0.0, -0.02
    return TW, PI + 0.10 * math.sin((t - T_IN6) * 1.1) - 0.12, None, 0.0, 0.12
HEADH = A_(0.185, 0.27, 0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.3), fingers='spread')
T_COOK = dict(r=A_(0.27, 0.10, 0.30, palm=(-1, 0, 0), pole=(1, -0.8, -0.3), fingers='grip'), l=Lh(0.30, 0.18, 0.24, palm=(0, 0, 1), pole=(1, -0.8, -0.2), fingers='spread'), lean=-0.16, head=(0.16, -0.04, -0.06), face=('shocked', dict(eyesR=1.4, eyesL=1.4)), osc=[('head', 2, 0.05, 4.0), ('pel', 0, 0.010, 7.0), ('rhc', 1, 0.012, 6.0)])
T_DROPP = dict(T_COOK, r=A_(0.30, 0.02, 0.32, palm=(0, 1, 0), pole=(1, -0.8, -0.3), fingers='spread'))
T_URNP = dict(r=A_(0.28, 0.06, 0.38, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='open'), l=Lh(0.30, 0.08, 0.36, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='open'), lean=0.04, head=(-0.20, -0.02, 0.0), face=('angry', dict(open=0.5)), osc=[('rhc', 1, 0.045, 3.2), ('lhc', 1, 0.045, 3.2), ('head', 2, 0.05, 3.2)])
T_OUTP = dict(r=A_(0.40, 0.16, 0.26, palm=(0, -1, 0), pole=(1, -0.7, -0.4), fingers='point'), l=Lh(0.24, -0.20, 0.16, palm=(-1, 0, 0), pole=(1, -0.4, -0.7), fingers='fist'), lean=0.08, head=(-0.15, -0.06, 0.05), face='angry', osc=[('rhc', 1, 0.05, 3.4), ('head', 0, 0.05, 3.0)])
T_PULL = dict(r=HEADH, l=mir(HEADH), lean=-0.06, head=(0.0, -0.10, 0.0), face=('angry', dict(open=0.6)), osc=[('head', 2, 0.07, 3.6), ('pel', 0, 0.012, 7.0)])
T_GASP = dict(T_PULL, face=('shocked', dict(eyesR=1.4, eyesL=1.4)))
T_FIVE = dict(r=A_(0.30, 0.20, 0.30, palm=(0, 0, 1), pole=(1, -0.9, -0.2), fingers='five'), l=Lh(0.26, -0.18, 0.18, palm=(-1, 0, 0), pole=(1, -0.4, -0.7), fingers='fist'), lean=0.05, head=(0.10, -0.04, 0.0), face=('angry', dict(open=0.5)), osc=[('rhc', 1, 0.045, 3.4), ('head', 0, 0.04, 3.0)])
T_TEN = dict(r=A_(0.31, 0.16, 0.30, palm=(0, 0, 1), pole=(1, -0.9, -0.2), fingers='five'), l=Lh(0.31, 0.16, 0.30, palm=(0, 0, 1), pole=(1, -0.9, -0.2), fingers='five'), lean=0.03, head=(0.10, -0.04, 0.05), face=('scared', dict(open=0.5)), osc=[('rhc', 1, 0.035, 3.6), ('lhc', 1, 0.035, 3.6)])
T_HALO = dict(r=A_(0.27, 0.34, 0.30, palm=(0, -0.2, 1), pole=(1, -0.6, -0.3), fingers='point'), l=Lh(0.30, -0.14, 0.24, palm=(0.2, 1, 0.1), pole=(1, -0.9, -0.4), fingers='open'), lean=0.0, head=(0.05, -0.14, 0.08), face=('shocked', dict(open=0.5)), osc=[('rhc', 0, 0.035, 3.0), ('head', 2, 0.05, 2.6)])
T_EMPTY = dict(r=A_(0.22, -0.16, 0.30, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='open'), l=Lh(0.22, -0.16, 0.30, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='open'), lean=0.10, head=(0.0, 0.26, 0.0), face='sad', osc=[('head', 1, 0.06, 1.2)])
T_SLY = dict(body.GESTURES['arms_crossed'], head=(0.30, 0.04, 0.06), face=('deadpan', dict(eyesR=0.42, eyesL=0.42, look=(0.35, 0.0))), osc=[('head', 2, 0.02, 1.0)])
T_IDEA = dict(T_SLY, head=(-0.35, -0.04, 0.0), face=('smug', dict(eyesR=0.7, eyesL=0.7)))
T_RUN = dict(r=A_(0.27, -0.12, 0.26, palm=(-1, 0, 0), pole=(1, -0.3, -0.9), fingers='fist'), l=Lh(0.27, -0.26, -0.06, palm=(-1, 0, 0), pole=(1, -0.3, -0.9), fingers='fist'), lean=0.26, head=(0.0, -0.18, 0.0), face='determined')
T_CALM = dict(r=A_(0.10, -0.20, 0.17, palm=(0, 0, -1), pole=(1, -0.8, -0.4), fingers='fist'), l=mir(body.REST), lean=0.04, head=(0.0, 0.10, 0.0), face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
T_FLICK = dict(T_CALM, head=(0.12, 0.08, 0.0))
T_PEER = dict(r=body.REST, l=mir(body.REST), lean=0.10, head=(0.0, 0.0, 0.0), face=('deadpan', dict(eyesR=0.50, eyesL=0.50)), osc=[('head', 2, 0.05, 0.6), ('head', 0, 0.02, 0.9)])
T_PEER2 = dict(T_PEER, head=(-0.10, 0.02, 0.14), face=('deadpan', dict(eyesR=0.38, eyesL=0.55, browR=0.5)))
T_PEER3 = dict(T_PEER, head=(0.05, -0.04, -0.08), face=('smug', dict(eyesR=0.5, eyesL=0.5, look=(0.0, 0.0))))
TPERF = Shots(TOM, [(-5.0, T_COOK), (T_LADLE - 0.05, T_DROPP, dict(blend=0.20)), (S2 - 0.12, T_URNP, dict(blend=0.36)), (word_t('02_t_urn', 'get', S2 + 1.6) - 0.22, T_OUTP, dict(blend=0.36)), (word_t('02_t_urn', 'psycho', S2 + 2.6) - 0.20, T_PULL, dict(blend=0.50)),
                             (T_CUT4, T_GASP, dict(blend=0.02)), (word_t('04_t_karma', 'five', S4 + 0.4) - 0.36, T_FIVE, dict(blend=0.46)), (word_t('04_t_karma', 'ten', S4 + 1.9) - 0.32, T_TEN, dict(blend=0.36)), (word_t('04_t_karma', 'how', S4 + 2.8) - 0.10, T_HALO, dict(blend=0.42)),
                             (T_CUT5, T_EMPTY, dict(blend=0.02)), (S5 + 1.6, T_SLY, dict(blend=0.65)), (word_t('05_k_tax', 'hero', S5 + 3.0), T_IDEA, dict(blend=0.4)), (T_CUT6, T_RUN, dict(blend=0.02)), (T_OUT6, T_FLICK, dict(blend=0.02)),
                             (T_IN6, T_PEER, dict(blend=0.02)), (word_t('06_t_latch', 'latch', S6 + 1.6) - 0.1, T_PEER2, dict(blend=0.5)), (word_t('06_t_latch', 'trapped', S6 + 2.8) - 0.1, T_PEER3, dict(blend=0.5))], (T_CUT4, T_CUT5, T_CUT6, T_OUT6, T_IN6), 23)
def tom_on(t): return not (T_CUT3 <= t < T_CUT4)
def tstate(t):
    b, yaw, ph, ww, y = twhere(t); P = TPERF.at(t, talk=talk('t', t)) if ph is None else TPERF.at(t, talk=talk('t', t), walk=ph, stride=0.42, walk_w=ww)
    P['base'] = (b[0], y, b[1]); P['yaw'] = yaw
    if T_OUT6 <= t < T_IN6:                                       # one finger flicks the latch
        k = latch_k(t); w = sm(seg01(t, T_OUT6 - 0.06, T_LATCH - 0.10)); tp = latch_tip(LP, min(1.0, k)); set_hand(TOM, P, 'l', tp + V((0.10, 0.045 - 0.05 * (1 - k), 0.075)), w * (1 - 0.6 * sm(seg01(t, T_LATCH + 0.06, T_LATCH + 0.24))), 'point')
    return P
_TC = {}
def tom_faces(t):
    key = round(t, 5)
    if key in _TC: return _TC[key]
    P = tstate(t); Q = tom(P); X = []
    if t < T_LADLE: g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); X += ladle(g, hd.Ry(P['yaw']) @ nz(V((0.05, 0.85, 0.5))), P['_RW'] @ V((0, 0, 1.0)))
    if len(_TC) > 6: _TC.clear()
    _TC[key] = (Q, X, P); return _TC[key]
_LG = None
def ladle_drop(t):
    """slips out of his hand, one bounce, rolls to a stop"""
    global _LG
    if t < T_LADLE or t >= T_CUT3: return []
    if _LG is None: P = tom_faces(T_LADLE - 1e-3)[2]; g = P.get('_rgrip'); _LG = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); _TC.clear()
    u = t - T_LADLE; f = math.sqrt(2 * (_LG[1] - 0.05) / 9.8); end = _LG + V((-0.14, 0, -0.22)); end[1] = 0.035
    if u < f: p = _LG + (end - _LG) * (u / f); p[1] = _LG[1] - 4.9 * u * u; a = 5.0 * u
    else: v = u - f; h = max(0.0, 1.35 * v - 4.9 * v * v) if v < 0.2755 else 0.0; s = 1 - math.exp(-v * 4); p = end + V((-0.12 * s, h, -0.05 * s)); a = 5.0 * f + (2 * PI + PI / 2 - 5.0 * f) * sm(min(1, v / 0.2755))
    d = hd.Ry(0.6 + 0.8 * min(1, u)) @ V((math.cos(a) if u < f + 0.2755 else 1.0, math.sin(a) if u < f + 0.2755 else 0.0, 0.0)); d = d if abs(d[1]) < 0.99 else nz(d + V((0.05, 0, 0))); return ladle(p, d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))

# ======================= coins in the air =======================
def coin_fx(t):
    Q = []
    if t < 0.62:                                                  # frame 0: two coins hop out of the rubble into his left hand
        P = knight_faces(t)[2]; dst = np.asarray(P['_lwrist'], float) + V((0, 0.03, 0))
        for i in range(2):
            t1 = 0.46 + 0.12 * i; u = seg01(t, -0.10, t1)
            if u >= 1: continue
            s = URN + V((0.02 + 0.07 * i, 0.26 + 0.16 * i, -0.06)); p = s + (dst - s) * u * u + V((0.05 * i, (0.42 + 0.10 * i) * 4 * u * (1 - u) * 0.55, -0.10 * math.sin(PI * u))); Q += coin(p, hd.Ry(12 * t + i) @ hd.Rx(1.2 + 14 * t + i), 0.060)
            Q += FX.sparks(t, 0.0, p, 0.5, 5, 0.12, 70 + i, (255, 255, 230), (255, 220, 90))
    if T_CUT4 <= t < SC[-1] + 0.5:                                # chest -> his hip pouch
        P = knight_faces(t)[2]; dst = np.asarray(P['_pel'], float) + P['_RP'] @ V((0.17, 0.0, 0.10)); sp = coin_spots(CH)
        for k, s_ in enumerate(SC):
            u = seg01(t, s_, s_ + 0.34)
            if 0 < u < 1: p = sp[k] + (dst - sp[k]) * u + V((0, 0.34 * 4 * u * (1 - u), -0.16 * math.sin(PI * u))); Q += coin(p, hd.Ry(9 * u + k) @ hd.Rx(13 * u + k), 0.046)
    return Q

# ======================= camera =======================
SH_HOOK = shot((-0.02, 1.40, -1.62), (0.05, 1.235, 0.35), 50, 0.014, 0.03)
SH_TWO = shot((0.02, 1.55, -1.75), (-0.10, 0.98, 1.05), 52, 0.012, 0.03)
SH_BADGE = shot((0.60, 1.50, -0.36), (0.55, 1.36, 1.42), 41, 0.02, 0.03)
SH_KICK = shot((0.88, 1.44, -0.86), (0.89, 1.02, 1.45), 47, 0.014, 0.03)
SH_NOTE = shot((0.86, 1.56, -1.42), (0.90, 1.28, 1.75), 49, 0.012, 0.03)
SH_NOTE2 = shot((0.90, 1.56, -1.22), (0.95, 1.34, 1.75), 48, 0.012, 0.03)
SH_SAINT = shot((0.52, 1.46, -0.92), (0.55, 1.40, 0.95), 45, 0.012, 0.03)
SH_DOOR = shot((-0.95, 1.52, -0.72), (-1.18, 1.26, 2.4), 50, 0.010, 0.02)
SH_LATCH = shot((-1.60, 1.42, CC.ZO + 1.20), (-1.17, 1.31, CC.ZO + 0.12), 49, 0.02, 0.02)
SH_TRAP = shot((-0.42, 1.52, -0.70), (-1.66, 1.34, 2.6), 53, 0.008, 0.02)
SH_END = shot((-0.48, 1.52, -0.62), (-1.40, 1.38, 2.6), 47, 0.010, 0.02)
CAM = CamPath([(0, 0, SH_HOOK), (E1 + 0.02, E1 + 0.55, SH_TWO), (T_CUT3, T_CUT3, SH_BADGE), (T_KICK - 0.62, T_KICK - 0.10, SH_KICK), (T_CUT4, T_CUT4, SH_NOTE), (T_READ[0], T_READ[0] + 0.8, SH_NOTE2), (T_CUT5, T_CUT5, SH_SAINT),
               (T_CUT6, T_CUT6, SH_DOOR), (T_OUT6, T_OUT6, SH_LATCH), (T_IN6, T_IN6, SH_TRAP), (S7 - 0.3, S7 + 0.4, SH_END)])
SHAKES = [(0.0, 0.035), (T_KICK, 0.03), (T_SLAM, 0.05)] + [(p, 0.018) for p in SM] + [(p, 0.035) for p in TH] + [(p, 0.012) for p in BANG]
def cam_at(t):
    sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.3: k = 1 - seg01(t, t0, t0 + 0.3); sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.6, amp * math.cos(t * 71), 0]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=CC.FOG)
def shadow(x, z, rx, rz, col=(66, 78, 104), y=0.018, n=14):
    c = (x, y, z); P = [(x + rx * math.cos(2 * PI * k / n), y, z + rz * math.sin(2 * PI * k / n)) for k in range(n)]; out = []
    for k in range(n): f = quad([c, P[(k + 1) % n], P[k], P[k]], col, True); f['wind'] = None; f['mat'] = None; out.append(f)
    return out
def saint(t): return win(t, T_CUT5 - 0.3, T_CUT6 + 0.3, 0.3) if T_CUT5 <= t < T_CUT6 else 0.0
_DN = None
def render3d(t, cam=None):
    global _DN
    if _DN is None: _DN = stand_q() + dinner()
    sh = cam or cam_at(t); out = T_OUT6 <= t < T_IN6; dk = door_k(t); L = CC.lights(t, dk) + [((sh['cam'][0], sh['cam'][1] + 0.6, sh['cam'][2]), (224, 236, 255), 0.13)]; KQ, KX, KP = ([], [], None) if out else knight_faces(t)
    EX = _DN + pots(t) + chest(CH, lid_k(t), coins_left(t)) + ladle_drop(t) + coin_fx(t) + latch(LP, latch_k(t))
    if KP is not None:
        h = KP['_halo']; L += [(tuple(h + V((0, 0.05, -0.12))), (255, 214, 96), 0.10 + 0.12 * saint(t)), (tuple(KP['_head'] + V((-0.35, 0.35, -0.95))), (240, 244, 255), 0.13)]; EX += shadow(KP['base'][0], KP['base'][2], 0.27, 0.23)
        if saint(t) > 0: L.append(((K5[0] + 0.1, 2.5, K5[1] - 0.35), (255, 226, 150), 0.13 * saint(t))); EX += FX.heal(t, T_CUT5 + 0.1, KP['_pel'] + V((0, 0.1, 0)), 1.5, 10, 0.5, (255, 232, 130), 3)
    layers = [CC.static(), CC.dynamic(t, dk, door_jolt(t))] + ([KQ + KX] if KQ else []); TQ, TX, TP = tom_faces(t) if tom_on(t) else ([], [], None)
    if TP is not None: layers.append(TQ + TX); EX += shadow(TP['base'][0], TP['base'][2], 0.24, 0.20); L.append((tuple(TP['_head'] + (V((-0.25, 0.3, 0.8)) if out else V((-0.3, 0.25, -0.75)))), (238, 242, 252), 0.17))
    for p in TH:
        if p <= t < p + 0.35 and KP is not None: EX += FX.sparks(t, p, (-1.50, 1.45, CC.DOOR_Z - 0.06), 0.32, 14, 0.5, 5, (255, 255, 235), (255, 210, 120))
    for k, p in enumerate(SM):
        if p <= t < p + 0.5: EX += FX.puff(t, p, POTS[k] + V((0, 0.2, 0)), 0.5, 7, 0.28, (206, 176, 154), 30 + k)
    if T_KICK <= t < T_KICK + 0.6: EX += FX.sparks(t, T_KICK, CH + V((0, 0.5, 0)), 0.55, 14, 0.55, 8, (255, 252, 220), (255, 214, 90))
    if t >= T_SPOT + 0.35: EX += FX.sparks(t, T_SPOT + 0.35 + 0.5 * int((t - T_SPOT - 0.35) / 0.5), LAST + V((0, 0.2, -0.05)), 0.45, 9, 0.28, 12, (255, 255, 235), (255, 220, 110))
    layers[1] = layers[1] + EX; fr = Frame3D(RND, sh, layers, L, fog=CC.FOG_RANGE, ambient=CC.AMBIENT); fr.KP, fr.TP, fr.KQ, fr.TQ, fr.KX = KP, TP, KQ, TQ, KX; return fr

# ======================= 2D =======================
GOLDC, RED_A, RED_B = (255, 216, 66), (255, 58, 48), (255, 150, 130)
HOOK_H = BigText([[('KARMA: +999 (SAINT)', GOLDC)]], 0.0, HOOK1, 0.125, sc=8, pop=False)
HOOK_C = [BigText([[('YOUR POTS: SMASHED.', c)]], 0.0, HOOK1, 0.170, sc=8, pop=False) for c in (RED_A, RED_B)]
KARMA_T = [BigText([[('KARMA: +999', c)]], *KARMA, 0.125, sc=8) for c in (GOLDC, (255, 246, 190))]
LOCK_T = [BigText([[('LOCKED FROM', c)], [('OTHER SIDE', c)]], *LOCK, 0.115, sc=11) for c in (RED_A, RED_B)]
QUESTION = ChoiceStack('UNLOCKED VILLAGER HOUSE:', ['SMASH EVERY POT (+12G)', 'RESPECT PRIVATE PROPERTY'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=5, sc_opt=6, gap=26, ogap=26, side=16, tight=24, margin=0.055)
SUBS = voice_subs(SLUG, VOICE, hil=('citizen', 'pots', 'evil', "grandmother's", 'urn', 'psycho', 'free', 'loot', 'locked', 'hero', 'law', 'five', 'ten', 'gold', 'max', 'karma', 'rats', 'tax', 'latch', 'trapped', 'forever', 'unlock', 'pot'), line_y={b[0]: 0.78 for b in BEATS})
def join_i(subs):
    """v2: a lone "I" (thin bar + thick round outline) reads as "0": show it with the word before it ("Hey, I")"""
    if subs is None: return
    for w in [v for v in vars(subs).values() if hasattr(v, 'items') and isinstance(v.items, list)] + ([subs] if isinstance(getattr(subs, 'items', None), list) else []):
        out = []
        for it in w.items:
            if it[2] == 'I' and out: a, b, tx, spk, hot = out[-1]; out[-1] = (a, it[1], tx + ', I', spk, hot)
            else: out.append(it)
        w.items = out
join_i(SUBS)
NOTE_C, NOTE_W, NOTE_H = V((1.83, 2.235, CC.ZB - 0.03)), 1.50, 0.96
def note_tex():
    s = 6; w, h = 134, 90; im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(4); INK = (44, 28, 24); INK_R = (190, 26, 26)
    top = [(x * s, int(r.integers(0, 3)) * s) for x in range(0, w + 1, 7)]; bot = [(x * s, (h - 1 - int(r.integers(0, 4))) * s) for x in range(w, -1, -7)]
    d.polygon(top + [(w * s - s, 0)] + bot + [(0, h * s - s)], fill=(250, 240, 212, 255)); d.rectangle([4 * s, 4 * s, (w - 5) * s, (h - 6) * s], outline=(196, 170, 124, 255), width=s // 2)
    for x in (6, w - 9): d.rectangle([x * s, 5 * s, (x + 3) * s, 8 * s], fill=(90, 100, 124, 255))
    for k, (tx, col) in enumerate((('FAMILY SAVINGS CHEST', INK), ('CONTENTS: 12 GOLD', INK), ('RENT DUE: TOMORROW', INK), ('PLEASE DO NOT STEAL', INK_R), ('POTS SMASHED: 6', INK_R))):
        font.text(d, tx, (w * s - font.width(tx, s)) // 2, (11 + k * 14) * s, col + (255,), s, None)
    d.rectangle([14 * s, 20 * s, (w - 14) * s, 20 * s + s // 2], fill=INK + (255,)); return im
_NT = note_tex(); NOTE_Q = kit_.plate_z(NOTE_C[0] - NOTE_W / 2, NOTE_C[0] + NOTE_W / 2, NOTE_C[1] - NOTE_H / 2, NOTE_C[1] + NOTE_H / 2, NOTE_C[2], -1)
SHOW_NOTE = lambda t: T_CUT4 <= t < T_CUT5
def draw_decals(arr, fr, t): return decal(arr, fr, NOTE_Q, _NT, light=False) if SHOW_NOTE(t) else arr
_yy, _xx = np.mgrid[0:FH, 0:FW]
def beam2d(arr, fr, t):
    """the golden sunbeam behind / around him: an additive shaft from the top (soft edges, screen space)"""
    k = saint(t)
    if k <= 0: return arr
    pr = fr.proj(tuple(fr.KP['_halo'])); cx = pr[0] * S if pr else FW / 2; y = _yy / FH; half = FW * (0.13 + 0.30 * y); c = cx + FW * 0.10 * (0.25 - y); e = np.clip(1 - np.abs(_xx - c) / half, 0, 1); e = np.minimum(1.0, e * 2.2) * np.clip(1.05 - 0.75 * y, 0, 1)
    e = np.floor(e * 6) / 6 * (0.92 + 0.08 * math.sin(t * 5)); return arr + e[..., None] * np.array([34, 26, 4], np.float32) * k
def grade(arr, t): return 255.0 * np.clip(1.10 * np.clip(arr / 255.0, 0, 1) ** 0.95, 0, 1)
def flash(arr, t):
    for t0, dur, col, k in ((T_KICK + 0.02, 0.08, (255, 232, 150), 0.25), (T_CUT5, 0.24, (255, 230, 150), 0.45), (T_LATCH + 0.02, 0.05, (255, 255, 255), 0.14), (TH[0], 0.05, (255, 255, 255), 0.10), (TH[1], 0.05, (255, 255, 255), 0.10)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.30: arr = FX.speed_lines(arr, t, 0.40 * (1 - seg01(t, 0.12, 0.30)), cx=0.55, cy=0.5, col=(236, 246, 255))
    return arr
def frame_final(t):
    fr = render3d(t); arr = flash(beam2d(grade(draw_decals(final_rgb(fr.img), fr, t), t), fr, t), t); arr = HOOK_H.apply(arr, t); arr = HOOK_C[int(t * 6) % 2 if t > 0.5 else 0].apply(arr, t)
    arr = KARMA_T[int((t - KARMA[0]) * 8) % 2 if t < KARMA[0] + 0.6 else 0].apply(arr, t); arr = LOCK_T[int((t - LOCK[0]) * 8) % 2 if t < LOCK[0] + 0.7 else 0].apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None): fr = render3d(t, cam); return beam2d(grade(draw_decals(final_rgb(fr.img), fr, t), t), fr, t)
def thumbnail(out):
    """spoiler-free: the saint with the halo smashing the urn beside horrified Tom (no latch, no locked door)"""
    return make_thumb(sys.modules[__name__], 0.10, [[('FREE LOOT?', (255, 226, 70))]], out, sc=14, y=0.205, cam=shot((0.0, 1.50, -1.66), (0.06, 1.47, 0.35), 48))
def note_box(fr):
    P = [fr.proj(tuple(c)) for c in NOTE_Q]
    return None if any(p is None for p in P) else (min(p[0] for p in P) / W, min(p[1] for p in P) / H, max(p[0] for p in P) / W, max(p[1] for p in P) / H)
def qa_frame(t):
    fr = render3d(t); boxes = []
    if t < HOOK1: boxes += [('karma HUD', HOOK_H.box), ('pots HUD', HOOK_C[0].box)]
    if KARMA_T[0].on(t): boxes.append(('karma sparkle', KARMA_T[0].box))
    if LOCK_T[0].on(t): boxes.append(('locked', LOCK_T[0].box))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if SHOW_NOTE(t): boxes.append(('note', note_box(fr)))
    boxes.append(('subtitle', sub_box(SUBS, t))); heads = []; near = []
    if fr.KP is not None: heads += [('knight', head_c(fr.KP), 0.2), ('halo', fr.KP['_halo'], 0.12)]; near.append(('knight', fr.KQ + fr.KX))
    if fr.TP is not None: heads.append(('tom', head_c(fr.TP), 0.15)); near.append(('tom', fr.TQ))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS(): return {'knight': lambda t: None if T_OUT6 <= t < T_IN6 else knight_faces(t)[2], 'tom': lambda t: tom_faces(t)[2] if tom_on(t) else None}
JUMP_ALLOW = [(0, 0.45)] + [(p - 0.16, p + 0.06) for p in SM + TH] + [(c - 0.05, c + 0.05) for c in (T_CUT3, T_CUT4, T_CUT5, T_IN6)] + [(T_KICK - 0.12, T_KICK + 0.25), (T_CUT6 - 0.05, T_OUT6 + 0.05), (T_LATCH - 0.12, T_LATCH + 0.10), (S7 - 0.35, T_SPOT + 0.15), (DUR - 0.22, DUR)]

# ======================= audio =======================
from scipy.signal import butter, sosfiltfilt
class SMix(Mix):
    """every noise burst goes through a smooth 2nd-order Butterworth band-pass (brief: no raw white noise, no bit-crush static); no ambience bed at all"""
    def bp(self, x, lo, hi):
        if len(x) < 32: return x
        return sosfiltfilt(butter(2, [max(20.0, lo), min(hi, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x, padlen=min(len(x) - 1, 200))
def _n(x): return x / (np.std(x) + 1e-9)
def smash(m, t0, v, seed=1, k=1.0):
    """CRASH: a dull ceramic knock, a short band-passed crunch, then ringing shards (damped inharmonic sines) that land one after another"""
    r = np.random.default_rng(seed); s_ = m.T(0.16); m.put('fx', np.sin(2 * np.pi * np.cumsum(310 * k * np.exp(-s_ * 9) + 90) / SR) * np.exp(-s_ * 30) * np.minimum(1, s_ / 0.001), t0, v * 0.9)
    s_ = m.T(0.22); m.put('fx', _n(m.bp(m.noise(0.22, seed), 900, 5200)) * np.exp(-s_ * 26) * np.minimum(1, s_ / 0.0012), t0, v * 0.16)
    for i in range(16):
        dt = 0.0 if i < 4 else float(r.uniform(0.03, 0.55)) ** 1.15; w = m.T(0.13); f = r.uniform(1150, 4300) * k; g = (1.0 if i < 4 else 0.62) * math.exp(-dt * 3.2) * r.uniform(0.5, 1)
        m.put('fx', (np.sin(2 * np.pi * f * w) + 0.5 * np.sin(2 * np.pi * f * 1.52 * w) + 0.25 * np.sin(2 * np.pi * f * 2.37 * w)) * np.exp(-w * r.uniform(34, 70)) * np.minimum(1, w / 0.0008), t0 + dt, v * 0.21 * g)
def coin_up(m, t0, v):                                            # the shiny PS1 pickup: two quick square notes
    m.tone(t0, 83, 0.07, v, 'sq', duty=0.5, dec=6, buf='ui'); m.tone(t0 + 0.07, 88, 0.42, v, 'sq', duty=0.5, dec=6, buf='ui'); m.tone(t0 + 0.07, 100, 0.3, v * 0.3, 'tri', dec=8, buf='ui')
def wood(m, t0, v, f=190, d=0.14):
    s_ = m.T(d); m.put('fx', (np.sin(2 * np.pi * f * s_) + 0.55 * np.sin(2 * np.pi * f * 2.76 * s_) + 0.25 * np.sin(2 * np.pi * f * 5.4 * s_)) * np.exp(-s_ * 34) * np.minimum(1, s_ / 0.001), t0, v)
def slam(m, t0, v=0.5, seed=1): m.thud(t0, 58, v, 0.5, seed); m.thud(t0, 120, v * 0.6, 0.2, seed + 1); wood(m, t0, v * 0.4, 150, 0.2)
def gasp(m, t0, v, d=0.34, seed=3): s_ = m.T(d); m.put('fx', _n(m.bp(m.noise(d, seed), 500, 1900)) * np.sin(np.pi * s_ / d) ** 1.6, t0, v)
def choir(m, a, b, notes, v):
    """soft angelic pad: detuned triangles through a slow swell"""
    d = b - a; s_ = m.T(d); env = np.minimum(1, s_ / 0.35) * np.minimum(1, (d - s_) / 0.6)
    for k, n_ in enumerate(notes):
        for det in (-0.06, 0.05): f = 440 * 2 ** ((n_ + det - 69) / 12) * (1 + 0.004 * np.sin(2 * np.pi * 5.1 * s_ + k)); ph = 2 * np.pi * np.cumsum(f) / SR; m.put('mus', (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)) * env, a, v)
def build_sting(path):
    """0.0 s: pottery CRASH + the coin pickup (not ducked)"""
    m = SMix(0.7, (), seed=11); smash(m, 0.0, 0.62, 901); m.thud(0.0, 78, 0.26, 0.2, 902); coin_up(m, 0.05, 0.085); return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.08)
def build_audio(path):
    m = SMix(DUR, (), seed=7)
    m.whoosh(0.0, 0.22, 0.10, 21, 260, 1900); coin_up(m, 0.50, 0.07); m.clink(0.62, 0.05, 23)                                                                          # 01
    g = math.sqrt(2 * 1.0 / 9.8); wood(m, T_LADLE + g, 0.20, 420); wood(m, T_LADLE + g + 0.27, 0.13, 460); wood(m, T_LADLE + g + 0.38, 0.07, 440); gasp(m, E1 + 0.10, 0.035)      # 02 ladle clatter, three pots in rhythm
    for k, p in enumerate(SM): m.whoosh(p - 0.16, 0.18, 0.07, 30 + k, 300, 2100); smash(m, p, 0.34, 40 + k, (1.0, 1.12, 0.92)[k])
    for k, tt in enumerate(np.arange(E1 + 0.35, T_CUT3, 0.33)): m.thud(tt, 95, 0.10, 0.12, 60 + k); m.tick(tt + 0.01, 0.015, 700)
    for k, (dt, n_, d) in enumerate(((0.0, 72, 0.10), (0.10, 72, 0.10), (0.20, 76, 0.10), (0.30, 79, 0.42))):                                                        # 03 a tiny heroic trumpet
        for det, vv in ((0.0, 0.055), (0.05, 0.035)): m.tone(T_CUT3 - 0.02 + dt, n_ + det, d, vv, 'sq', duty=0.25, dec=2.2, buf='ui')
    m.put('fx', sfx.sparkle(0.6, 8, 41), T_CUT3 + 0.25, 0.045); m.creak(T_KICK - 0.02, 0.22, 0.12, 300, 61); m.thud(T_KICK, 90, 0.30, 0.2, 62); wood(m, T_KICK + 0.01, 0.20, 240); slam(m, T_KICK + 0.19, 0.30, 63); m.put('fx', sfx.sparkle(0.7, 9, 42), T_KICK + 0.12, 0.05)
    for k, s_ in enumerate(SC): m.clink(s_ + 0.02, 0.05, 80 + k, 2200 + 130 * (k % 5)); m.clink(s_ + 0.30, 0.040, 95 + k, 2900)                                          # 04 coins: the last one gets the +12 chime
    coin_up(m, SC[-1] + 0.36, 0.055); gasp(m, T_CUT4 + 0.20, 0.045, 0.5, 71); m.tone(T_READ[0] + 0.02, 67, 0.4, 0.035, 'tri', dec=4, buf='ui')
    choir(m, T_CUT5 - 0.02, T_CUT6 + 0.05, (60, 64, 67, 72, 76), 0.016); m.put('fx', sfx.sparkle(0.9, 10, 43), T_CUT5 + 0.05, 0.05); coin_up(m, KARMA[0], 0.035)            # 05
    for k in range(5): m.clank(S5 + 0.02 + 0.33 * k if k < 2 else word_t('05_k_tax', 'last', S5 + 2) + 0.10 + 0.33 * (k - 2), 0.035, 110 + k, 1.9)
    for k, tt in enumerate(np.arange(T_CUT6 + 0.02, T_CUT6 + 0.66, 0.115)): m.thud(tt, 125, 0.13, 0.09, 120 + k)                                                        # 06 sprint, SLAM, *click*, the buzzer
    m.whoosh(T_CUT6 + 0.05, 0.5, 0.08, 121, 240, 1500); m.creak(T_SLAM - 0.16, 0.16, 0.07, 380, 122); slam(m, T_SLAM, 0.55, 123)
    wood(m, T_LATCH, 0.30, 880, 0.07); m.tick(T_LATCH, 0.22, 2300); m.tick(T_LATCH + 0.045, 0.12, 1700)
    for k in range(2): [m.tone(LOCK[0] + 0.17 * k, n_, 0.13, 0.075, 'sq', duty=0.5, dec=1.2, buf='ui') for n_ in (45, 51)]
    for k, p in enumerate(TH): m.whoosh(p - 0.18, 0.18, 0.10, 130 + k, 260, 1900); m.thud(p, 74, 0.34, 0.25, 132 + k); wood(m, p, 0.24, 165, 0.2); m.clank(p, 0.15, 134 + k, 0.85)
    for k, tt in enumerate(np.arange(T_STEP + 0.72, S7 - 0.34, 0.085)): m.tick(tt, 0.055, 1500 if k % 2 else 1150); wood(m, tt, 0.030, 520, 0.05)
    for k, p in enumerate(BANG): m.thud(p, 98, 0.20, 0.16, 140 + k); wood(m, p, 0.12, 200)                                                                             # 07
    m.menu_tick(Q_T0 + 0.10, 0.10); m.put('fx', sfx.sparkle(0.6, 9, 44), T_SPOT + 0.36, 0.07); m.tone(T_SPOT + 0.02, 79, 0.10, 0.05, 'tri', dec=6, buf='ui'); m.tone(T_SPOT + 0.13, 86, 0.30, 0.05, 'tri', dec=5, buf='ui')
    m.whoosh(T_WIND + 0.02, 0.32, 0.07, 150, 200, 1100); m.whoosh(DUR - 0.24, 0.24, 0.12, 151, 320, 2400)
    BPM = 126; st = 60 / BPM / 2; bass = (48, 48, 53, 55, 48, 45, 53, 55); arp = ((60, 64, 67), (60, 64, 67), (60, 65, 69), (59, 62, 67), (60, 64, 67), (60, 64, 69), (60, 65, 69), (59, 62, 67))
    mel = (79, 0, 76, 79, 84, 0, 83, 81, 79, 0, 77, 76, 74, 76, 77, 0)                                                                                                 # a pompous little hero march
    def march(a, b, tr=0, v=1.0, melody=True):
        k = 0
        while a + k * st < b - 0.03:
            tt = a + k * st; bar = (k // 4) % 8
            if k % 2 == 0: m.tone(tt, bass[bar] + tr - (5 if k % 4 == 2 else 0), st * 1.4, 0.095 * v, 'tri', dec=6, buf='mus')
            else: [m.tone(tt, n_ + tr, st * 0.8, 0.022 * v, 'sq', duty=0.25, dec=11, buf='mus') for n_ in arp[bar]]
            if melody and mel[k % 16]: m.tone(tt, mel[k % 16] + tr, st * 1.3, 0.034 * v, 'sq', duty=0.25, dec=5, buf='mus')
            k += 1
    march(0.0, T_CUT3 - 0.05); march(T_CUT3 + 0.45, T_CUT4 - 0.05, 0, 0.9, False)
    k = 0
    while T_CUT4 + 0.1 + k * 0.24 < T_CUT5 - 0.1:                                                                                                                      # sneaky pizzicato while he robs the chest
        n_ = (57, 0, 60, 57, 0, 56, 0, 0, 52, 0, 56, 57, 0, 59, 0, 0)[k % 16]
        if n_: m.tone(T_CUT4 + 0.1 + k * 0.24, n_, 0.16, 0.085, 'tri', dec=10, buf='mus')
        k += 1
    for k, n_ in enumerate((45, 0, 44, 0, 43, 0, 42)):                                                                                                                 # deadpan: four slow notes
        if n_: m.tone(S6 - 0.05 + k * 0.52, n_, 0.9, 0.090, 'tri', dec=2.4, buf='mus')
    march(S7 - 0.05, T_SPOT - 0.02, 0, 0.9, False); march(T_SPOT + 0.40, DUR, 0, 1.0)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'nhr', SLUG)
