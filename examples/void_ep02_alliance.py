"""THE UNRENDERED VOID, part 2 / 10: THE WORST ALLIANCE (void_ep02_alliance, 1 Jan 2027; story + structure by Gemini, pasted by Enes).
Title: What if the final boss joined your RPG party? NO narrator: KNIGHT, LORD VEX, MARROW, BARNABY talk (tools/tts/ve02.py, series cast void_series.py).
Set: scenes/void_series/rainy_stone_tavern (NEW). Cast: knight (blade still a third grey), lord_vex_damaged, shopkeeper_barnaby, skeleton_archer_marrow (NEW); tavern_props (NEW).
Visual joke without sound: the hero and the final boss at one table, blade to blade, then a party screen that lists four broke losers.
Baits (CLAUDE.md s.9): Marrow yells "my last TWO arrows", quiver and party screen show 3; pause-and-read party screen; the 3-row blue choice box; the cheese-pausing player.
    python examples/void_ep02_alliance.py timings | TEST=0,3.2,12 python examples/void_ep02_alliance.py | PART=qa python examples/void_ep02_alliance.py
    bash tools/short_final.sh void_ep02_alliance ve2"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from void_common import *
import scenes.void_series.rainy_stone_tavern as RT
from assets.void_series.shopkeeper_barnaby import BARNABY, barnaby
from assets.void_series.lord_vex_damaged import VEX, vex, greatsword, SWORD_L
import assets.void_series.skeleton_archer_marrow as MA
import assets.void_series.tavern_props as TP

SLUG = 'void_ep02_alliance'; TITLE = 'What if the final boss joined your RPG party?'
BEATS = [('01_k_forty', 0.08, 2.4, 'frame 0: two blades across the tavern table, hero vs final boss', ''), ('02_x_cheese', 2.5, 5.2, 'Vex points the cracked greatsword right back', ''),
         ('03_m_arrows', 5.5, 9.4, 'the door bursts open: Marrow aims at Vex, then shakes his quiver: 3 arrows', ''), ('04_x_missed', 9.5, 11.5, 'Vex squints: the guy who missed', ''),
         ('05_b_gold', 11.6, 15.2, 'Barnaby pops up behind the table, shoves the weapons aside: map + potion', ''), ('06_k_ending', 15.3, 17.7, 'the knight is outraged', ''), ('07_b_supply', 17.8, 18.7, 'deadpan', ''),
         ('08_m_two', 18.8, 21.8, 'party screen: ARCHER: 3 ARROWS LEFT', ''), ('09_k_where', 21.9, 24.2, 'where are we even going', ''), ('10_x_edge', 24.3, 27.8, 'the forbidden map, his finger crosses the INVISIBLE WALL', ''),
         ('11_x_cross', 27.9, 30.2, 'three stunned faces, then Vex', ''), ('12_k_nobody', 30.3, 32.2, 'nobody can cross it: hard cut', '')]
VOICE, DUR = place_voice_tight(SLUG, {'03_m_arrows': 5.40}, gap=0.09, lead=0.08, last_gap=0.10, end_air=0.13, measure=True)
N = int(round(DUR * FPS)); BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json'); _WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}; _CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default, nth=0):
    k = 0
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word):
            if k == nth: return _CLIP0[lid] + a
            k += 1
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - KNIGHT + LORD VEX + MARROW + BARNABY (synthetic cast, tools/tts/ve02.py)'))
S_A = [VS_[b[0]][0] for b in BEATS]; E_A = [VS_[b[0]][1] for b in BEATS]; (S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12), (E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12) = S_A, E_A

# ======================= speech envelopes =======================
def _env():
    out = {k: np.zeros(int(DUR * 100) + 40) for k in 'bkxm'}
    if not VOICE: return out
    rp = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json'), encoding='utf-8'))
    for c, p in zip(rp['clips'], VOICE):
        y, sr = _sf.read(os.path.join(ROOT, 'projects', SLUG, c['clip'].replace(chr(92), '/'))); y = y if y.ndim == 1 else y.mean(1)
        w = sr // 100; e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]); e = np.convolve(e / (e.max() + 1e-9), np.ones(4) / 4, 'same')
        i0 = max(0, int(round(p[1] * 100))); who = p[0][3]; n = min(len(e), len(out[who]) - i0); out[who][i0:i0 + n] = np.maximum(out[who][i0:i0 + n], e[:n])
    return out
ENV = _env()
def talk(who, t): i = int(t * 100); a = ENV[who]; return float(a[i]) if 0 <= i < len(a) else 0.0

# ======================= beats: hard cuts sit on exact frames =======================
T_FORTY = word_t('01_k_forty', 'forty', S1 + 1.5)
C2 = onframe(E2 + 0.05)                                           # BAM: the door
C2B = onframe(word_t('03_m_arrows', 'zero', S3 + 1.4) - 0.04)     # close-up: the quiver
C2C = onframe(E3 + 0.03)                                          # Vex squints
C3 = onframe(E4 + 0.03); T_POP = C3 + 0.28; T_SWEEP = C3 + 0.06   # Barnaby pops up, sweeps the blades aside
T_PUT = word_t('05_b_gold', 'map', S5 + 1.2) + 0.10; T_POT = word_t('05_b_gold', 'potions', S5 + 2.3)
C4 = onframe(E7 + 0.03)
C5 = onframe(E9 + 0.03); T_STAB = word_t('10_x_edge', 'edge', S10 + 2.9); T_LEAK = word_t('10_x_edge', 'leaking', S10 + 2.2)
C6A = onframe(E10 + 0.02); C6B = C6A + 10 * F; C6C = C6B + 12 * F; C6 = C6C + 9 * F
C6 = min(C6, onframe(word_t('11_x_cross', 'cross', S11 + 1.1)))
CUTS = (C2, C2B, C2C, C3, C4, C5, C6A, C6B, C6C, C6)
Q_T0 = C6 + 0.10
TITLE_T1, BADGE_T1 = 3.40, 3.60
CARD_T = (C4 + 0.34, min(S9 + 1.45, C5 - 0.1))
POPUPS = [('title + part badge', 0.0, BADGE_T1), ('party screen', *CARD_T), ('closing question', Q_T0, DUR)]

# ======================= helpers =======================
A_ = body.arm; mir = body.mirror; TOP = RT.T_TOP
def Lh(*a, **k): return mir(A_(*a, **k))
ST2 = dict(rf=(0.15, 0.075, 0.06), lf=(-0.15, 0.075, -0.04))
def key3(keys, t, hard=()):
    """smooth keyed 3-vectors (positions)"""
    if t <= keys[0][0]: return V(keys[0][1], float)
    for (a, p), (b, q_) in zip(keys, keys[1:]):
        if a <= t < b: u = seg01(t, a, b); u = u * u if b in hard else sm(u); return V(p, float) * (1 - u) + V(q_, float) * u
    return V(keys[-1][1], float)
def grip_of(P, key, off=0.05): g = P.get(f'_{key}grip'); return grip_pt(P, key, off, 0.0) if g is None else np.asarray(g, float)
def hold(Sp, P, draw, key, want, n=3, fingers='grip'):
    """put the GRIP (not the wrist) of hand `key` on the world point `want`: set_hand, measure, correct"""
    tgt = V(want, float)
    with nohead():
        for _ in range(n): P2 = dict(P); set_hand(Sp, P2, key, tgt, 1.0, fingers); body._raw_human()(dict(Sp, cloak=None), P2); tgt = tgt + (V(want, float) - grip_of(P2, key))
    set_hand(Sp, P, key, tgt, 1.0, fingers)

# ======================= the knight =======================
GUARD = dict(rf=(0.17, 0.075, -0.10), lf=(-0.15, 0.075, 0.16), crouch=0.04)
K_SLAM = dict(GUARD, r=A_(0.20, -0.12, 0.40, palm=(-1, 0, 0), pole=(1, -0.3, -0.5), fingers='grip'), l=Lh(0.26, -0.16, 0.36, palm=(0, -1, 0.2), pole=(1, -0.5, -0.2), fingers='spread'), lean=0.34, head=(-0.10, 0.00, 0.0), face=('angry', dict(open=0.5)), osc=[('head', 0, 0.05, 3.4), ('head', 2, 0.04, 2.6), ('pel', 1, 0.010, 3.2)])
K_POINT = dict(K_SLAM, l=Lh(0.17, 0.10, 0.46, palm=(0, -1, 0), pole=(1, -0.7, -0.2), fingers='point'), lean=0.40, head=(-0.08, -0.04, 0.05))
K_CAUGHT = dict(K_SLAM, l=Lh(0.33, -0.06, 0.26, palm=(0.2, 1, 0.2), pole=(1, -0.9, -0.3), fingers='open'), lean=0.14, head=(-0.25, -0.02, 0.14), face=('embarrassed', dict(eyesR=1.15, eyesL=1.15)), osc=[('head', 2, 0.05, 1.5), ('lhc', 1, 0.03, 2.4)])
K_WATCH = dict(ST2, r=A_(0.20, -0.06, 0.34, palm=(-1, 0, 0), pole=(1, -0.5, -0.5), fingers='grip'), l=Lh(0.28, -0.22, 0.26, palm=(0, -1, 0), pole=(1, -0.5, -0.5), fingers='relaxed'), lean=0.06, head=(-0.30, 0.02, 0.0), face=('shocked', dict(eyesR=1.15, eyesL=1.15)), osc=[('head', 2, 0.04, 1.3), ('pel', 0, 0.010, 1.0), ('rhc', 1, 0.012, 1.6)])
K_RAGE = dict(K_WATCH, l=Lh(0.34, 0.22, 0.28, palm=(0, 0.6, 1), pole=(1, -0.8, -0.3), fingers='spread'), lean=0.18, head=(-0.35, 0.04, 0.04), face=('angry', dict(open=0.5)), osc=[('lhc', 1, 0.07, 3.2), ('head', 2, 0.06, 3.0), ('pel', 1, 0.012, 3.2)])
K_GROAN = dict(K_WATCH, l=Lh(0.33, 0.02, 0.30, palm=(0.2, 1, 0.2), pole=(1, -0.9, -0.3), fingers='open', shrug=(0.03, 0.0)), lean=0.02, head=(-0.30, -0.14, 0.14), face=('sad', dict(open=0.45)), osc=[('lhc', 1, 0.05, 2.2), ('head', 2, 0.06, 1.6)])
K_GROAN2 = dict(K_GROAN, l=Lh(0.30, -0.10, 0.20, palm=(0.2, 1, 0.2), pole=(1, -0.6, -0.6), fingers='open', shrug=(0.03, 0.0)))
K_GLARE = dict(K_WATCH, head=(-0.15, 0.06, -0.05), face=('angry', dict(eyesR=0.8, eyesL=0.8)))
K_STUN = dict(K_WATCH, lean=-0.10, head=(-0.15, -0.34, 0.08), face=('shocked', dict(eyesR=1.5, eyesL=1.5, open=0.6)), osc=[('head', 1, 0.04, 2.4)])
K_NOBODY = dict(K_WATCH, r=A_(0.24, -0.16, 0.26, palm=(-1, 0, 0), pole=(1, -0.4, -0.6), fingers='grip'), l=Lh(0.36, 0.24, 0.14, palm=(0, 0.3, 1), pole=(1, -0.8, -0.3), fingers='spread'), lean=0.16, head=(-0.25, -0.06, 0.05), face=('shocked', dict(eyesR=1.45, eyesL=1.45, open=0.6)), osc=[('lhc', 1, 0.07, 3.0), ('head', 0, 0.10, 2.4), ('pel', 1, 0.012, 3.0)])
K_LISTEN = dict(K_WATCH, head=(-0.20, -0.10, 0.02), face=('shocked', dict(eyesR=1.3, eyesL=1.3)))
K_LISTEN2 = dict(K_LISTEN, l=Lh(0.36, 0.00, 0.10, palm=(0, 0, 1), pole=(1, -0.7, -0.4), fingers='relaxed'))
def kwhere(t):
    if t < C2: return (-0.90, -0.02), PI / 2 + 0.34
    if t < C4: return (-0.90, -0.02), PI / 2 + 0.30 - 0.50 * sm(seg01(t, C3 + 0.15, C3 + 0.6))
    if t < C5: return (-1.06, -0.04), PI / 2 + 0.45
    if t < C6A: return (-1.00, 0.0), PI / 2
    if t < C6: return (-1.00, 0.0), PI / 2 + 0.45
    return (-0.76, -0.06), PI / 2 + 0.28
KPERF = Shots(KS, [(-5.0, K_SLAM), (T_FORTY - 0.62, K_POINT, dict(blend=0.36)), (S2 + 0.50, K_CAUGHT, dict(blend=0.50)),
                   (C2, K_WATCH, dict(blend=0.02)), (C3, K_WATCH, dict(blend=0.02)), (S6 - 0.12, K_RAGE, dict(blend=0.34)), (S7 - 0.02, K_GROAN, dict(blend=0.45)),
                   (C4, K_GLARE, dict(blend=0.02)), (S9 - 0.12, K_GROAN2, dict(blend=0.40)), (C5, K_LISTEN, dict(blend=0.02)), (C6A, K_LISTEN, dict(blend=0.02)), (C6A + 0.05, K_STUN, dict(blend=0.26)),
                   (C6, K_LISTEN2, dict(blend=0.02)), (S12 - 0.20, K_NOBODY, dict(blend=0.50))], CUTS, 71)
BLADE = 1.06; EAT = 0.345; TIP = BLADE + 0.05 * 1.25
T_HIT = 0.045                                                     # the blade hits the wood 1 frame in
def k_sword(t):
    """(grip, direction, up) in the world"""
    if t < C2:
        lift = 0.34 * (1 - seg01(t, -0.06, T_HIT)) + 0.05 * math.sin(PI * seg01(t, T_HIT, T_HIT + 0.16)) + 0.42 * (sm(seg01(t, T_FORTY - 0.40, T_FORTY - 0.06)) - seg01(t, T_FORTY - 0.06, T_FORTY + 0.03) ** 2) + 0.03 * math.sin(PI * seg01(t, T_FORTY + 0.03, T_FORTY + 0.17))
        g = V((-0.545, 0.900 + 0.16 * lift, -0.235)); a = -0.052 + lift; d = V((math.cos(a), math.sin(a), 0.03)); return g, nz(d), V((0, 1.0, 0)) if lift < 0.01 else nz(V((0, math.cos(a), 0)) - V((math.sin(a), 0, 0)))
    if t < C4:
        u = sm(seg01(t, T_SWEEP, T_SWEEP + 0.30)); a = -0.052 * (1 - u) + 1.34 * u; g = V((-0.545, 0.900, -0.235)) * (1 - u) + V((-0.62, 1.00, -0.38)) * u - V((0.10, 0, 0.05)) * math.sin(PI * min(1.0, 1.6 * u)); return g, nz(V((math.cos(a), math.sin(a), 0.03 - 0.12 * u))), nz(V((-math.sin(a), math.cos(a), 0)))
    if t < C5: return V((-0.76, 1.00, -0.36)), nz(V((0.34, 1.0, -0.12))), nz(V((-1.0, 0.34, 0)))
    return None
_KC = {}
def knight_faces(t):
    key = round(t, 5)
    if key in _KC: return _KC[key]
    b, yaw = kwhere(t); P = KPERF.at(t, talk=talk('k', t)); P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw; sw = k_sword(t); X = []; Wi = []; P['_sw'] = None
    if sw is not None: hold(KS, P, None, 'r', sw[0])
    if C5 <= t < C6A: hold(KS, P, None, 'l', V((-0.50, TOP + 0.065, 0.02)), fingers='spread')
    K = knight_q(P); R = P['_RW']
    if sw is not None: g = grip_of(P, 'r'); X, Wi = VE.eaten_sword(g, sw[1], sw[2], BLADE, 1.25, EAT); P['_sw'] = (g, sw[1])
    else: g = grip_of(P, 'r'); d = nz(V((-0.25, -0.86, -0.30))); X, Wi = VE.eaten_sword(g, d, R @ V((1.0, 0, 0)), BLADE * 0.96, 1.25, EAT); P['_sw'] = (g, d)
    if len(_KC) > 6: _KC.clear()
    _KC[key] = (K, X, P, Wi); return _KC[key]

# ======================= Lord Vex =======================
XST = dict(rf=(0.20, 0.075, 0.08), lf=(-0.20, 0.075, -0.06))
X_POINT = dict(XST, r=A_(0.24, -0.04, 0.24, palm=(-1, 0, 0), pole=(1, -0.2, -0.8), fingers='grip'), l=Lh(0.28, -0.20, 0.34, palm=(0, -1, 0.1), pole=(1, -0.6, -0.2), fingers='fist'), lean=0.20, crouch=0.10, head=(0.10, 0.02, 0.0), osc=[('head', 2, 0.03, 2.0), ('lean', None, 0.018, 1.3)])
X_CHEESE = dict(X_POINT, l=Lh(0.27, 0.00, 0.44, palm=(0, 0.9, 0.2), pole=(1, -0.8, -0.2), fingers='claw'), lean=0.27, head=(0.10, 0.06, 0.05), osc=[('lhc', 1, 0.07, 3.0), ('head', 2, 0.05, 2.8), ('lean', None, 0.02, 2.0)])
X_TURN = dict(XST, r=A_(0.30, -0.36, 0.04, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.26, -0.16, 0.34, palm=(0, 1, 0.2), pole=(1, -0.7, -0.3), fingers='relaxed'), lean=0.02, head=(0.0, 0.02, 0.0), osc=[('head', 2, 0.04, 1.1), ('lean', None, 0.02, 0.8)])
X_SQUINT = dict(X_TURN, l=Lh(0.17, 0.02, 0.47, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), lean=0.16, head=(0.05, 0.06, 0.16), osc=[('lhc', 1, 0.045, 2.6), ('head', 2, 0.04, 1.4)])
X_GRUMP = dict(X_TURN, lean=0.06, head=(0.30, 0.02, 0.04))
X_MAP = dict(XST, r=A_(0.20, 0.0, 0.40, palm=(0, -1, 0), pole=(1, -0.2, -0.3), fingers='point'), l=Lh(0.30, -0.30, 0.20, palm=(0, -1, 0), pole=(1, -0.4, -0.6), fingers='fist'), lean=0.62, crouch=0.30, head=(0.0, 0.2, 0.0), osc=[])
X_COLD = dict(XST, r=A_(0.30, -0.36, 0.04, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.27, -0.22, 0.34, palm=(0, -1, 0), pole=(1, -0.5, -0.3), fingers='fist'), lean=0.12, crouch=0.03, head=(0.10, 0.04, 0.0), osc=[('head', 2, 0.025, 0.9), ('lean', None, 0.02, 0.7)])
X_WALL = dict(X_COLD, l=Lh(0.22, 0.06, 0.40, palm=(0, 0, -1), pole=(1, -0.8, -0.2), fingers='fist'), lean=0.18, head=(0.14, 0.08, 0.0), osc=[('lhc', 1, 0.03, 2.2), ('head', 1, 0.04, 1.6), ('lean', None, 0.02, 0.8)])
def xwhere(t):
    if t < C2: return (0.98, 0.06), -PI / 2 - 0.30
    if t < C3: return (1.12, 0.04), -0.91
    if t < C4: return (0.98, 0.06), -PI / 2 + 0.25
    if t < C5: return (1.15, 0.10), -PI / 2 - 0.42
    if t < C6A: return (0.80, 0.46), -PI / 2 - 0.62
    return (0.84, 0.24), -PI / 2 - 0.62
XPERF = Shots(VEX, [(-5.0, X_POINT), (word_t('02_x_cheese', 'eat', S2 + 1.2) - 0.20, X_CHEESE, dict(blend=0.42)), (C2, X_TURN, dict(blend=0.02)), (C2C, X_TURN, dict(blend=0.02)), (word_t('04_x_missed', "you're", S4 + 0.3) - 0.1, X_SQUINT, dict(blend=0.40)),
                    (C3, X_POINT, dict(blend=0.02)), (T_SWEEP + 0.02, X_TURN, dict(blend=0.36)), (C4, X_GRUMP, dict(blend=0.02)), (C5, X_MAP, dict(blend=0.02)), (C6A, X_COLD, dict(blend=0.02)), (C6, X_COLD, dict(blend=0.02)), (word_t('11_x_cross', 'invisible', S11 + 1.5) - 0.25, X_WALL, dict(blend=0.36)), (E11 + 0.15, X_COLD, dict(blend=0.6))], CUTS, 23)
def x_sword(t):
    """(grip, direction, up) while the greatsword is up; None = hanging from his hand, tip on the floor behind him"""
    if t < C2: th = 0.10 * (1 - motion.ease_out(seg01(t, -0.10, 0.18))) - 0.030 * math.sin(2 * PI * 1.1 * t) * seg01(t, 0.3, 0.8); jab = 0.07 * sum(math.sin(PI * seg01(t, a, a + 0.26)) for a in (S2 + 0.02, word_t('02_x_cheese', 'forty', S2 + 1.4))); return V((0.93 + th - jab, 1.40, 0.37)), nz(V((-1.0, 0.055 + 0.02 * math.sin(2.3 * t), -0.015))), V((0, 0, -1.0))
    if C3 <= t < T_SWEEP + 0.30: u = sm(seg01(t, T_SWEEP, T_SWEEP + 0.30)); a = 0.02 + 1.71 * u; return V((0.93 + 0.15 * u, 1.40 - 0.24 * u, 0.37 + 0.17 * u)), nz(V((-math.cos(a), math.sin(a), 0.10 * u))), nz(V((0, 0, -1.0)))
    if T_SWEEP + 0.30 <= t < C4: return V((1.08, 1.16, 0.54)), nz(V((0.16, 1.0, 0.10))), V((0, 0, -1.0))
    return None
FING = [(C5, (0.27, 0.03, -0.06)), (S10 + 0.25, (0.27, 0.014, -0.05)), (T_LEAK + 0.10, (0.24, 0.014, 0.02)), (T_STAB - 0.22, (0.25, 0.014, 0.05)), (T_STAB - 0.10, (0.26, 0.085, 0.12)), (T_STAB, (0.26, 0.006, 0.19)), (T_STAB + 0.5, (0.26, 0.006, 0.20))]
_XC = {}
def vex_faces(t):
    key = round(t, 5)
    if key in _XC: return _XC[key]
    b, yaw = xwhere(t); P = XPERF.at(t); P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw; tk = talk('x', t); P['head'] = tuple(V(P.get('head', (0, 0, 0)), float) + V((0, 0.10 * (tk - 0.3) * (tk > 0.02), 0))); sw = x_sword(t); P['_sw'] = None
    if sw is not None: hold(VEX, P, None, 'r', sw[0])
    if C5 <= t < C6A:                                             # the fingertip (not the wrist) rides on the map
        tip = V((0, TOP + 0.012, 0)) + key3(FING, t, (T_STAB,)); tgt = tip + V((0.15, 0.10, 0.03))
        with nohead():
          for _ in range(6): P2 = dict(P); set_hand(VEX, P2, 'r', tgt, 1.0, 'point'); body._raw_human()(dict(VEX, cloak=None), P2); tp = P2['_rtips']; tp = np.asarray(tp['index'] if isinstance(tp, dict) and 'index' in tp else (list(tp.values())[1] if isinstance(tp, dict) else tp[1]), float); tgt = tgt + 0.8 * (tip - tp)
        set_hand(VEX, P, 'r', tgt, 1.0, 'point')
    sq = 0.45 if C2C <= t < C3 else 0.70
    Q, Wi = vex(P, eyes=sq + 0.65 * tk, eaten=0.55)
    if C5 <= t < C6A: X = []
    elif sw is not None: g = grip_of(P, 'r', 0.06); X = greatsword(g, sw[1], sw[2])[0]; P['_sw'] = (g, sw[1])
    else:
        g = grip_of(P, 'r', 0.06); R0 = hd.Ry(yaw); h = nz(R0 @ V((0.35, 0, -1.0))); s = min(0.98, (g[1] - 0.04) / SWORD_L); d = nz(h * math.sqrt(1 - s * s) + V((0, -s, 0))); X = greatsword(g, d, R0 @ V((1.0, 0, 0.1)))[0]; P['_sw'] = (g, d)
    if len(_XC) > 6: _XC.clear()
    _XC[key] = (Q, X, P, Wi); return _XC[key]

# ======================= Marrow =======================
MW_ = Walker([(C2 - 0.10, (-2.28, 2.84)), (C2 + 0.85, (-1.42, 2.02))], 0.30, yaw0=PI)
M_HOME = (0.42, 1.06); AIM_T = V((1.08, 1.62, 0.10))
M_AIM = dict(lean=0.03, crouch=0.05, head=(-0.90, 0.0, 0.0), osc=(('head', 2, 0.05, 2.7), ('head', 1, 0.03, 3.3)))
M_SHAKE = dict(rh=(0.10, 0.33, 0.34), lh=(-0.52, 0.04, 0.02), lean=0.02, head=(0.16, 0.16, 0.10), osc=(('head', 0, 0.08, 2.2), ('head', 2, 0.07, 2.9)))
M_JAB = dict(rh=(0.30, 0.02, 0.26), lh=(-0.44, 0.58, 0.27), lean=0.06, head=(-0.62, 0.0, 0.05), osc=(('lh', 1, 0.05, 3.0), ('head', 2, 0.07, 2.8), ('head', 1, 0.05, 3.6)))
M_WAIT = dict(rh=(0.30, 0.02, 0.26), lh=(-0.30, 0.06, 0.16), lean=0.03, head=(-0.45, 0.02, 0.0), osc=(('head', 2, 0.05, 1.5), ('lh', 1, 0.015, 1.1)))
M_LOOKK = dict(M_WAIT, head=(0.62, 0.0, -0.06))
M_DROP = dict(rh=(0.30, 0.02, 0.26), lh=(-0.34, 0.28, 0.22), lean=-0.05, head=(0.0, -0.08, 0.05), osc=(('head', 0, 0.04, 6.0),))
MPERF = MA.Marrow([(-5.0, M_AIM, 0), (C2B, M_SHAKE, 0), (C2C, M_AIM, 0), (C4, M_WAIT, 0), (S8 - 0.08, M_JAB, 0.34), (E8 - 0.05, M_LOOKK, 0.45), (C6A, M_DROP, 0), (C6, M_WAIT, 0), (S12, M_LOOKK, 0.40)], seed=3)
def m_on(t): return C2 <= t < C2C or C4 <= t < C5 or t >= C6A
_MC = {}
def marrow_faces(t):
    key = round(t, 5)
    if key in _MC: return _MC[key]
    tk = talk('m', t); jaw = 0.05 + 0.62 * tk; X = []; drop = 0.0; back = True; n = 3; sway = 0.0; sw = None
    if t < C2B:
        b, _, ph, ww = MW_.state(t); base = (b[0], b[2]); phi = math.atan2(AIM_T[0] - b[0], AIM_T[2] - b[2]); yaw = phi + 0.90; dr = 0.70 * sm(seg01(t, C2 - 0.25, C2 + 0.55)) + 0.008 * math.sin(38 * t); g, nk, aim = MA.aim_pose(base, yaw, AIM_T, dr)
        rig = MPERF.at(t, base, yaw, walk=ph, stride=0.30, ww=ww, rh_w=nk, lh_w=g); X = MA.bow(g, aim, dr) + MA.arrow(nk + aim * 0.665, aim); n = 2; sway = 0.5 * ww; sw = (g, aim, nk)      # one arrow on the string, two in the quiver
    elif t < C2C:
        base = (-1.42, 2.02); rig = MPERF.at(t, base, PI - 0.16); back = False; w_ = math.sin(2 * PI * 4.6 * t) * (1 - seg01(t, C2C - 0.35, C2C)); h = np.asarray(rig['r']['wrist'], float); ax = nz(V((0.86, -0.34 + 0.13 * w_, -0.20))); c = h - ax * 0.20 + V((0, 0.085, -0.02)); X = MA.quiver(c, ax, 3, rattle=abs(w_) * 0.9, up=(0, 0.3, -1.0))
        X += MA.bow(np.asarray(rig['l']['wrist'], float), (0.1, 0, -1.0), 0.0); rig['_q'] = (c, ax)
    else:
        base = M_HOME; rig = MPERF.at(t, base, PI + 0.05); g = np.asarray(rig['r']['wrist'], float); X = MA.bow(g, (0.0, 0, -1.0), 0.0); rig['_bow'] = g
        if C6B - 1e-6 <= t < C6C: drop = back_out(seg01(t, C6B + 0.06, C6B + 0.22)); jaw = 0.35
        elif C6C <= t: jaw = 0.10 + 0.05 * math.sin(7 * t)
    Q = MA.marrow(rig, jaw=jaw, drop=drop, arrows=n, sway=sway, eyes=0.7 + 0.5 * tk, back=back, t=t); rig['_sw'] = None
    if len(_MC) > 6: _MC.clear()
    _MC[key] = (Q, X, rig); return _MC[key]
def back_out(u): return min(1.12, back(u)) if u > 0 else 0.0

# ======================= Barnaby =======================
B3, B4 = (-0.04, 1.00), (-0.45, 1.04)
B_SWEEP = dict(ST2, r=A_(0.46, -0.02, 0.24, palm=(0.5, 0, 0.8), pole=(1, -0.6, -0.3), fingers='spread'), l=Lh(0.46, -0.02, 0.24, palm=(0.5, 0, 0.8), pole=(1, -0.6, -0.3), fingers='spread'), lean=0.20, head=(0.0, 0.02, 0.0), face=('angry', dict(open=0.55)), osc=[('head', 0, 0.16, 2.6), ('pel', 1, 0.012, 3.4)])
B_IN = dict(B_SWEEP, r=A_(0.12, -0.02, 0.36, palm=(-0.3, -0.5, 0.5), pole=(1, -0.6, -0.2), fingers='spread'), l=Lh(0.12, -0.02, 0.36, palm=(-0.3, -0.5, 0.5), pole=(1, -0.6, -0.2), fingers='spread'))
B_UP = dict(B_IN, r=A_(0.16, 0.04, 0.20, palm=(-0.3, -0.5, 0.5), pole=(1, -0.8, -0.4), fingers='fist'), l=Lh(0.16, 0.04, 0.20, palm=(-0.3, -0.5, 0.5), pole=(1, -0.8, -0.4), fingers='fist'))
B_ME = dict(ST2, r=A_(0.08, -0.02, 0.20, palm=(0, 0.2, -1), pole=(1, -0.9, 0.0), fingers='point'), l=Lh(0.17, -0.10, 0.44, palm=(0, -1, 0), pole=(1, -0.6, -0.3), fingers='open'), lean=0.14, head=(0.05, -0.04, 0.05), face=('smug', dict(open=0.4)), osc=[('head', 2, 0.07, 2.4), ('rhc', 1, 0.02, 2.4)])
B_GOLD = dict(ST2, r=A_(0.30, 0.16, 0.30, palm=(0, 0.6, 0.5), pole=(1, -0.8, -0.3), fingers='spread'), l=Lh(0.27, 0.10, 0.32, palm=(0, 1, 0), pole=(1, -0.8, -0.3), fingers='pinch'), lean=0.12, head=(0.0, -0.08, -0.05), face=('laughing', dict(eyesR=1.25, eyesL=1.25)), osc=[('rhc', 1, 0.06, 3.0), ('lhc', 0, 0.03, 4.4), ('head', 2, 0.06, 2.6)])
B_DEAD = dict(body.GESTURES['shrug'], face=('deadpan', dict(eyesR=0.7, eyesL=0.7)), lean=0.02, osc=[('head', 2, 0.03, 1.2)])
B_CROSS = dict(body.GESTURES['arms_crossed'], lean=0.0, head=(0.35, 0.0, 0.0), face=('smug', dict(eyesR=0.75, eyesL=0.75)), osc=[('head', 0, 0.12, 0.7)])
B_HUG = dict(ST2, r=A_(0.03, -0.14, 0.300, palm=(-0.6, 0.0, -0.9), pole=(1, -0.6, 0.1), fingers='open'), l=Lh(0.05, -0.20, 0.300, palm=(-0.6, 0.0, -0.9), pole=(1, -0.6, 0.1), fingers='open'), lean=-0.02, crouch=0.04, head=(0.05, -0.04, 0.12), face=('scared', dict(eyesR=1.45, eyesL=1.45, open=0.4)), osc=[('pel', 0, 0.010, 8.0), ('head', 2, 0.05, 3.2)])
def b_on(t): return T_POP - 0.06 <= t < C5 or t >= C6A
BPERF = Shots(BARNABY, [(C3, B_UP), (T_POP + 0.14, B_SWEEP, dict(blend=0.38)), (T_PUT - 0.44, B_IN, dict(blend=0.40)), (T_PUT + 0.10, B_ME, dict(blend=0.42)), (T_POT - 0.50, B_IN, dict(blend=0.38)), (T_POT + 0.16, B_GOLD, dict(blend=0.44)), (S7 - 0.14, B_DEAD, dict(blend=0.34)),
                         (C4, B_CROSS, dict(blend=0.02)), (C6C, B_HUG, dict(blend=0.02)), (C6, B_HUG, dict(blend=0.02))], CUTS, 41)
ROLL_AT = V((0.13, TOP + 0.050, 0.10)); POT_AT = V((-0.17, TOP + 0.004, 0.08))
_BC = {}
def barnaby_faces(t):
    key = round(t, 5)
    if key in _BC: return _BC[key]
    b = B3 if t < C4 else B4; P = BPERF.at(t, talk=talk('b', t)); P['base'] = (b[0], 0.0, b[1]); P['yaw'] = PI if t < C4 else PI - 0.18; X = []
    if t < C4:
        P['crouch'] = P.get('crouch', 0.0) + 0.60 * (1 - motion.ease_out(seg01(t, T_POP - 0.04, T_POP + 0.36))); w = lambda a, c: sm(seg01(t, a - 0.32, a - 0.02)) * (1 - sm(seg01(t, c + 0.06, c + 0.38)))
        set_hand(BARNABY, P, 'l', prop_pos(t, 'roll') + V((0.02, 0.085, 0.10)), w(T_PUT - 0.34, T_PUT), 'grip'); set_hand(BARNABY, P, 'r', prop_pos(t, 'pot') + V((-0.02, 0.17, 0.13)), w(T_POT - 0.34, T_POT), 'grip')
    Q = barnaby(P)
    if t >= C6A: R = P['_RW']; X += TP.coin_sack(P['_chest'] + R @ V((0.0, -0.16, 0.270)), R, 0.92)
    P['_sw'] = None
    if len(_BC) > 6: _BC.clear()
    _BC[key] = (Q, X, P); return _BC[key]
def prop_pos(t, which):
    """roll / potion come up from behind the table edge in his hand and slide to the middle"""
    T, e, s = (T_PUT, ROLL_AT, V((0.16, TOP + 0.13, 0.66))) if which == 'roll' else (T_POT, POT_AT, V((-0.20, TOP + 0.10, 0.68))); u = sm(seg01(t, T - 0.36, T + 0.02)); return s + (e - s) * u + V((0, 0.05 * math.sin(PI * u), 0))
def props(t):
    Q = []
    if T_PUT - 0.36 <= t < C5: Q += TP.map_roll(prop_pos(t, 'roll'), 0.25)
    if T_POT - 0.36 <= t: p = prop_pos(t, 'pot') if t < C5 else V((-0.47, TOP + 0.004, 0.30)) ; Q += hd.potion(tuple(p), None, liquid=(236, 36, 48), glow=1.0 + 0.25 * math.sin(5 * t), scale=1.25)
    if t >= C5: Q += TP.map_flat(MAP_C)
    return Q
MAP_C = V((-0.02, TOP + 0.006, 0.0)); MAP_Q = TP.MAP_Q(MAP_C)
def leak(t): return 0.10 + 1.1 * sm(seg01(t, T_LEAK - 0.1, C6A + 0.2)) if t < C6A else 1.1

# ======================= camera =======================
SH_HOOK = shot((0.0, 1.56, -1.98), (0.03, 1.42, 0.05), 53, 0.014, 0.03)
SH_HOOK2 = shot((-0.02, 1.58, -1.94), (0.05, 1.46, 0.05), 53, 0.014, 0.03)
SH_DOOR = shot((-0.42, 1.52, -0.25), (-1.66, 1.34, 2.5), 52, 0.012, 0.03)
SH_DOOR2 = shot((-0.50, 1.52, 0.10), (-1.34, 1.32, 2.02), 52, 0.012, 0.03)
SH_QUIV = shot((-1.02, 1.50, 0.62), (-1.28, 1.28, 2.0), 47, 0.020, 0.02)
SH_SQNT = shot((-0.02, 1.66, 1.10), (1.06, 1.76, 0.08), 46, 0.022, 0.02)
SH_PAN0 = shot((0.25, 1.60, -1.90), (0.85, 1.52, 0.20), 52, 0.0, 0.0)
SH_BARN = shot((0.04, 1.64, -2.02), (0.04, 1.34, 0.60), 54, 0.014, 0.03)
SH_KB = shot((0.28, 1.60, -1.78), (-0.50, 1.38, 0.30), 52, 0.012, 0.02)
SH_DEAD = shot((-0.02, 1.52, -0.92), (-0.04, 1.34, 0.95), 50, 0.016, 0.02)
SH_ALL = shot((0.04, 1.74, -2.66), (0.05, 1.56, 0.50), 53, 0.014, 0.03)
SH_ALL2 = shot((-0.04, 1.72, -2.56), (-0.04, 1.55, 0.50), 53, 0.014, 0.03)
SH_MAP = shot((0.0, 1.96, -0.60), (0.0, 0.80, 0.05), 44, 0.020, 0.01)
SH_RK = shot((-0.22, 1.72, -1.05), (-0.92, 1.66, 0.0), 42, 0.05, 0.0)
SH_RM = shot((0.30, 1.58, -0.22), (0.42, 1.46, 1.06), 44, 0.05, 0.0)
SH_RB = shot((-0.36, 1.46, -0.18), (-0.45, 1.28, 1.04), 44, 0.05, 0.0)
SH_END = shot((0.04, 1.52, -2.10), (0.10, 1.66, 0.15), 52, 0.022, 0.02)
SH_VEX = shot((0.34, 1.50, -1.62), (0.62, 1.80, 0.20), 52, 0.055, 0.0)
CAM = CamPath([(0, 0, SH_HOOK), (S2 - 0.1, S2 + 0.9, SH_HOOK2), (C2, C2, SH_DOOR), (C2 + 0.25, C2 + 1.1, SH_DOOR2), (C2B, C2B, SH_QUIV), (C2C, C2C, SH_SQNT), (C3, C3, SH_PAN0), (C3 + 0.02, C3 + 0.40, SH_BARN), (S6 - 0.15, S6 + 0.35, SH_KB), (S7 - 0.16, S7 + 0.16, SH_DEAD),
               (C4, C4, SH_ALL), (S9 - 0.2, S9 + 0.9, SH_ALL2), (C5, C5, SH_MAP), (C6A, C6A, SH_RK), (C6B, C6B, SH_RM), (C6C, C6C, SH_RB), (C6, C6, SH_VEX), (S12 - 0.50, S12 + 0.30, SH_END)])
SHAKES = [(0.0, 0.045), (T_FORTY + 0.02, 0.028), (C2, 0.060), (T_SWEEP, 0.020), (T_STAB, 0.030), (C6, 0.045)]
def cam_at(t):
    sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.34: k = (1 - seg01(t, t0, t0 + 0.34)) ** 1.5; sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.5, amp * math.cos((t - t0) * 60), 0]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=RT.FOG)
def door_k(t): return 0.0 if not C2 <= t < C2C else 1.0 - 0.0 if t > C2 + 0.5 else min(1.0, 0.75 + 0.25 * seg01(t, C2, C2 + 0.10)) - 0.10 * math.sin(PI * seg01(t, C2 + 0.10, C2 + 0.36))
def bolt(t): return sum(k * (1 - seg01(t, a, a + 0.30)) ** 2 * (0.6 + 0.4 * math.cos(60 * (t - a))) for a, k in ((C2 + 0.02, 1.0), (C2 + 0.20, 0.5), (C6, 0.55)) if a <= t < a + 0.30)
SHD = (34, 36, 50)
def cast(t):
    """who is in the shot (the others are not built at all)"""
    k = t < C2 or C3 <= t < C6B or t >= C6; x = t < C2 or C2C <= t < C6A or t >= C6; m = C2 <= t < C2C or C4 <= t < C5 or C6B - 1e-6 <= t < C6C or t >= C6; b = (b_on(t) and t < C6A) or t >= C6C - 1e-6; return k, x, m, b
def render3d(t, cam=None):
    sh = cam or cam_at(t); dk, bo = door_k(t), bolt(t); L = RT.lights(t, dk, bo) + [((sh['cam'][0] - 0.3, sh['cam'][1] + 0.6, sh['cam'][2]), (255, 226, 200), 0.20)]; ly = [RT.static(), RT.dynamic(t, dk, bo)]; EX = []; WR = []; k, x, m, b = cast(t); KP = XP = MP = BP = None; KQ = XQ = MQ = BQ = []
    if k: q_, X, KP, w_ = knight_faces(t); KQ = q_ + X; ly.append(KQ); WR += w_; EX += shadow(KP['base'][0], KP['base'][2], 0.27, 0.22, SHD)
    if x: q_, X, XP, w_ = vex_faces(t); XQ = q_ + X; ly.append(XQ); WR += w_; EX += shadow(XP['base'][0], XP['base'][2], 0.42, 0.34, SHD); L.append((tuple(XP['_chest'] + V((-0.35, 0.7, -1.0))), (255, 206, 170), 0.30))
    if m: q_, X, MP = marrow_faces(t); MQ = q_ + X; ly.append(MQ); EX += shadow(MP['base'][0], MP['base'][2], 0.24, 0.20, SHD)
    if b: q_, X, BP = barnaby_faces(t); BQ = q_ + X; ly.append(BQ); EX += shadow(BP['base'][0], BP['base'][2], 0.29, 0.23, SHD)
    for t0, p, n in ((T_HIT, (0.15, TOP + 0.03, -0.20), 16), (T_FORTY + 0.03, (0.20, TOP + 0.03, -0.20), 10)):
        if t0 - 0.01 <= t < t0 + 0.4: EX += FX.sparks(t, t0 - 0.01, V(p), 0.35, n, 0.55, 5, (255, 244, 210), (255, 150, 60)) + FX.puff(t, t0 - 0.01, p, 0.4, 6, 0.22, (190, 150, 110), 3)
    if C2 <= t < C2 + 0.7: EX += FX.puff(t, C2, (-1.9, 0.1, 2.7), 0.7, 9, 0.5, (120, 130, 156), 9)
    if T_STAB <= t < T_STAB + 0.35: EX += FX.sparks(t, T_STAB, V((0.26, TOP + 0.03, 0.19)), 0.30, 9, 0.22, 6, (235, 255, 245), (110, 255, 170))
    ly[1] = ly[1] + props(t) + EX; fr = Frame3D(RND, sh, ly, L, fog=RT.FOG_RANGE, ambient=RT.AMBIENT); VE.draw_wires(fr, WR, ()); RT.glow(fr, t)
    fr.KP, fr.XP, fr.MP, fr.BP, fr.KQ, fr.XQ, fr.MQ, fr.BQ = KP, XP, MP, BP, KQ, XQ, MQ, BQ; return fr

# ======================= 2D =======================
YELLOW, RED_A, RED_B = (255, 226, 60), (255, 44, 40), (255, 120, 104)
TITLE_B = [BigText([[('WORST ALLIANCE', YELLOW)], [('IN RPG HISTORY.', c)]], 0.0, TITLE_T1, 0.115, sc=10, pop=False) for c in (RED_A, RED_B)]
BADGE = Badge('PART 2 ', '/ 10', BADGE_T1)
GREEN, GREY_T = (150, 240, 170), (196, 204, 226)
PARTY = ListPanel([('PARTY FORMED (RELUCTANTLY)', (255, 226, 120)), ('HERO: 1 HP (BROKE)', (150, 206, 255)), ('BOSS: 0 DUNGEONS', (255, 142, 128)), ('ARCHER: 3 ARROWS LEFT', WHT), ('MERCHANT: GREED LVL 99', (250, 208, 110))], *CARD_T, x1=0.885, y0=0.100, sc=5, gap=12)
QUESTION = ChoiceStack('BEYOND THE MAP EDGE:', ['CROSS THE INVISIBLE WALL (PT 3)', 'STAY AND GET DELETED'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=6, sc_opt=5, gap=26, ogap=24, side=10, tight=34, margin=0.04)
SUBS = voice_subs(SLUG, VOICE, hil=('you', 'forty', 'final', 'phase', 'forty-eight', 'cheese', 'zero', 'gold', 'arrows', 'missed', 'map', 'potions', 'five', 'hundred', 'ending', 'demand', 'two', 'back', 'pay', 'swords', 'going', 'inside', 'edge', 'invisible', 'wall', 'nobody'), line_y={b[0]: 0.76 for b in BEATS})
join_i(SUBS); clip_at_cuts(SUBS, (C2, C2C, C3, C4, C5, C6A))
def draw_decals(arr, fr, t):
    if t < C5: return arr
    im = TP.map_tex(t, leak(t)); return decal(arr, fr, MAP_Q, im, light=True, kmin=0.85, kmax=1.1, plane=0.010)
def grade(arr, t): return 255.0 * np.clip(1.10 * np.clip(arr / 255.0, 0, 1) ** 0.94, 0, 1)
def flash(arr, t):
    for t0, dur, col, k in ((C2, 0.08, (200, 216, 255), 0.30), (T_STAB, 0.06, (190, 255, 220), 0.16)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.28: arr = FX.speed_lines(arr, t, 0.34 * (1 - seg01(t, 0.10, 0.28)), cx=0.5, cy=0.52, col=(255, 236, 200))
    return arr
def frame_final(t):
    fr = render3d(t); arr = flash(grade(draw_decals(final_rgb(fr.img), fr, t), t), t); arr = TITLE_B[int(t * 6) % 2 if t > 0.6 else 0].apply(arr, t); arr = BADGE.apply(arr, t); arr = PARTY.apply(arr, t); arr = QUESTION.apply(arr, t)
    return SUBS.apply(arr, t) if SUBS is not None else arr
def frame_clean(t, cam=None): fr = render3d(t, cam); return grade(draw_decals(final_rgb(fr.img), fr, t), t)
def thumbnail(out):
    """spoiler-free: hero and final boss blade to blade across the table (no Marrow, no map)"""
    return make_thumb(sys.modules[__name__], T_FORTY - 0.02, [[('TEAM UP', (255, 226, 60))], [('WITH HIM?!', (255, 60, 50))]], out, sc=13, y=0.207, cam=shot((-0.02, 1.62, -2.0), (0.06, 1.62, 0.05), 53))
def qa_frame(t):
    fr = render3d(t); boxes = []; heads = []; near = []
    if TITLE_B[0].on(t): boxes.append(('title', TITLE_B[0].box))
    if BADGE.on(t): boxes.append(('part badge', BADGE.box))
    if PARTY.on(t): boxes.append(('party screen', PARTY.box))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    for nm, P, r in (('knight', fr.KP, 0.18), ('barnaby', fr.BP, 0.16), ('marrow', fr.MP, 0.17), ('lord vex', fr.XP, 0.24)):
        if P is not None: heads.append((nm, head_c(P), r))
    if fr.XP is not None: heads.append(('horn', fr.XP['_horn'], 0.02))
    for nm, Q in (('knight', fr.KQ), ('barnaby', fr.BQ), ('marrow', fr.MQ), ('lord vex', fr.XQ)): near += [(nm, Q)] if Q else []
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS(): return {'knight': lambda t: knight_faces(t)[2] if cast(t)[0] else None, 'vex': lambda t: vex_faces(t)[2] if cast(t)[1] else None, 'marrow': lambda t: marrow_faces(t)[2] if cast(t)[2] else None, 'barnaby': lambda t: barnaby_faces(t)[2] if cast(t)[3] else None}
JUMP_ALLOW = [(c - 0.05, c + 0.05) for c in CUTS]

# ======================= sound =======================
def rain(m, pts, v, lo, hi, seed):
    """rain = noise through a 2nd-order Butterworth band-pass (everything below 1600 Hz), slow gusts; pts = [(t, level 0..1), ...]"""
    x = sosfiltfilt(butter(2, [lo, min(hi, 1560)], 'bandpass', fs=SR, output='sos'), m.noise(m.n / SR + 0.1, seed)[:m.n]); x = x / (x.std() * 3.2); g = np.interp(m.t, [p[0] for p in pts], [p[1] for p in pts]); m.put('fx', np.clip(x, -1.3, 1.3) * g * (0.86 + 0.14 * np.sin(2 * np.pi * 0.31 * m.t + seed)), 0.0, v)
def crackle(m, a, b, v, seed):
    """torches: a few small wooden pops, no hiss"""
    r_ = np.random.default_rng(seed)
    for tt in np.sort(r_.uniform(a, b, int((b - a) * 2.6))): wood(m, float(tt), v * r_.uniform(0.4, 1.0), 360 + 420 * r_.uniform(), 0.045)
def rattle(m, t0, n, dt, v, seed=0):
    for k in range(n): wood(m, t0 + k * dt * (1 + 0.25 * hsh(k, seed)), v * (0.6 + 0.4 * hsh(k, seed + 1)), 620 + 380 * hsh(k, seed + 2), 0.05)
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def build_sting(path):
    """0.0 s: SLAM-CLANG, blade on wood + steel (not ducked)"""
    m = SMix(1.1, (), seed=11); m.thud(0.0, 88, 0.55, 0.40, 901); wood(m, 0.0, 0.42, 150, 0.22); m.clank(0.004, 0.42, 902, 1.0); m.clank(0.05, 0.18, 903, 1.5); return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.10)
def build_audio(path):
    m = SMix(DUR, (), seed=7)
    rain(m, [(0, 0.55), (C2 - 0.01, 0.55), (C2 + 0.04, 1.35), (C2B, 1.2), (C2C, 0.8), (C3, 0.55), (C4, 0.7), (C5, 0.6), (T_LEAK - 0.5, 0.45), (T_LEAK + 0.4, 0.14), (C6A, 0.14), (C6 + 0.4, 0.4), (DUR, 0.45)], 0.170, 260, 1500, 51); crackle(m, 0.3, C5, 0.060, 52); crackle(m, C5, DUR, 0.045, 53)
    for k, tt in enumerate(np.arange(0.42, C2 - 0.15, 0.24)): pluck(m, tt, (45, 57, 60, 57, 44, 56, 59, 56)[k % 8], 0.161, 0.32)                                        # 01 a tense little lute duel
    m.thud(T_FORTY + 0.03, 92, 0.20, 0.3, 21); wood(m, T_FORTY + 0.03, 0.18, 170, 0.15); m.clank(T_FORTY + 0.035, 0.10, 22, 1.2); m.whoosh(S2 + 0.02, 0.26, 0.07, 23, 260, 1500); m.clank(S2 + 0.16, 0.06, 24, 1.7)
    boom(m, C2, 0.36, 31); wood(m, C2, 0.34, 130, 0.22); wood(m, C2 + 0.11, 0.16, 170, 0.14); m.creak(C2 + 0.16, 0.45, 0.030, 300, 32)                                    # 02 BAM: the door; bones; the bow
    for k in range(4): rattle(m, C2 + 0.20 + 0.20 * k, 3, 0.045, 0.085, 40 + k)
    m.creak(C2 + 0.34, 0.50, 0.065, 520, 33); drone(m, C2 + 0.2, C2B, 0.055, 55, 0.3)
    for k in range(5): rattle(m, C2B + 0.06 + 0.33 * k, 4, 0.05, 0.10, 60 + k)
    for k, tt in enumerate(np.arange(C2B + 0.05, C2C - 0.1, 0.36)): pluck(m, tt, (57, 56, 55, 54, 53, 52)[k % 6], 0.115, 0.4)
    for k, tt in enumerate((C2C + 0.02, C2C + 0.75, C2C + 1.5)): m.thud(tt, 62, 0.13, 0.4, 70 + k)
    m.whoosh(T_POP - 0.06, 0.26, 0.09, 80, 300, 1550); m.whoosh(T_SWEEP - 0.04, 0.34, 0.13, 81, 240, 1500); m.clank(T_SWEEP + 0.10, 0.16, 82, 1.3); m.clank(T_SWEEP + 0.24, 0.09, 83, 0.8)                     # 03 greed waltz
    wood(m, T_PUT, 0.10, 260, 0.08); m.clink(T_POT + 0.02, 0.10, 84, 2100); m.clink(T_POT + 0.10, 0.05, 85, 2630); m.put('fx', sfx.coins(7, 1.4, 86), T_POT + 0.55, 0.050)
    for k, tt in enumerate(np.arange(C3 + 0.55, S6 - 0.25, 0.20)): pluck(m, tt, (48, 64, 67, 50, 65, 69)[k % 6], 0.143, 0.26)
    wood(m, S7 - 0.04, 0.10, 300, 0.08); m.put('fx', sfx.coin(87), S7 + 0.60, 0.050)
    for k, (dt, n_) in enumerate(((0.0, 72), (0.12, 76), (0.24, 80), (0.36, 83.4))): [m.tone(CARD_T[0] + dt, n_ + d_, 0.16 if k < 3 else 0.55, v_, 'sq', duty=0.25, dec=2.5, buf='mus') for d_, v_ in ((0, 0.055), (0.32, 0.035), (-11.5, 0.03))]   # 04 'party joined', badly out of tune
    for k, tt in enumerate(np.arange(CARD_T[0] + 0.95, C5 - 0.2, 0.30)): pluck(m, tt, (48, 55, 51, 55, 47, 55, 50, 54)[k % 8], 0.127, 0.34)
    rattle(m, S8 - 0.04, 4, 0.05, 0.08, 90); rattle(m, word_t('08_m_two', 'two', S8 + 0.8), 3, 0.05, 0.06, 91); surge(m, C4 + 0.1, 1.6, 0.08, 40, 52)
    m.whoosh(C5 - 0.06, 0.25, 0.07, 100, 260, 1400); drone(m, T_LEAK - 0.35, C6A + 0.05, 0.120, 49, 0.55)                                                                                # 05 the eerie low chord
    for n_ in (37, 44, 49, 52.0): s_ = m.T(C6A - T_LEAK + 0.5); x = sum(np.sign(np.sin(2 * np.pi * 440 * 2 ** ((n_ + d_ - 69) / 12) * s_)) for d_ in (-0.06, 0.07)); m.put('mus', sosfiltfilt(butter(2, 620, 'low', fs=SR, output='sos'), x) * np.minimum(1, s_ / 0.9) * np.minimum(1, (s_[-1] - s_) / 0.3), T_LEAK - 0.4, 0.036)
    for k in range(6): m.tick(S10 + 0.4 + 0.22 * k, 0.012, 700)
    m.thud(T_STAB, 84, 0.26, 0.35, 101); wood(m, T_STAB, 0.16, 190, 0.12); eaten(m, T_STAB + 0.05, 0.022)
    boom(m, C6A, 0.30, 111); wood(m, C6B + 0.10, 0.20, 520, 0.08); rattle(m, C6B + 0.14, 5, 0.045, 0.11, 112); [m.put('fx', sfx.coin(113 + k), C6C + 0.02 + 0.09 * k, 0.035) for k in range(3)]; m.thud(C6, 46, 0.24, 0.7, 114)                     # 06
    m.menu_tick(Q_T0 + 0.02, 0.10); drone(m, C6, DUR, 0.075, 46, 0.2); m.whoosh(S12 - 0.18, 0.24, 0.05, 115, 300, 1500)
    for k, tt in enumerate(np.arange(C6 + 0.5, DUR - 0.15, 0.48)): m.thud(tt, 70, 0.10, 0.18, 120 + k)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 've2', SLUG)
