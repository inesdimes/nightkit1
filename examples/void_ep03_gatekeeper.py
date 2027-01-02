"""THE UNRENDERED VOID, part 3 / 10: THE GATEKEEPER (void_ep03_gatekeeper, 2 Jan 2027; story + structure by Gemini, pasted by Enes).
Title: Why do RPG maps have invisible walls? NO narrator: KNIGHT, GOBLIN BOB, LORD VEX, MARROW talk (tools/tts/ve03.py, series cast void_series.py); Barnaby steals in silence.
Set: scenes/void_series/invisible_wall_border (NEW). Cast: knight (blade still a third grey), lord_vex_damaged, shopkeeper_barnaby, skeleton_archer_marrow, goblin_bob_guard (NEW look).
Visual joke without sound: the hero runs flat into thin air; then a goblin in a high-vis vest asks for paperwork while the world ends.
Baits (CLAUDE.md s.9): Bob says "all THREE plates", four rivals stand on 4 / 4; the pause-and-read checkpoint board; the pickpocket; the 3-row blue choice box.
    python examples/void_ep03_gatekeeper.py timings | TEST=0,3.2,12 python examples/void_ep03_gatekeeper.py | PART=qa python examples/void_ep03_gatekeeper.py
    bash tools/short_final.sh void_ep03_gatekeeper ve3"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from void_common import *
import scenes.void_series.invisible_wall_border as IW
from assets.void_series.shopkeeper_barnaby import BARNABY, barnaby
from assets.void_series.lord_vex_damaged import VEX, vex, greatsword, SWORD_L
import assets.void_series.skeleton_archer_marrow as MA
import assets.void_series.goblin_bob_guard as GB

SLUG = 'void_ep03_gatekeeper'; TITLE = 'Why do RPG maps have invisible walls?'
BEATS = [('01_k_wall', 0.08, 2.9, 'frame 0: the knight runs flat into the invisible wall, falls on the moss', ''), ('02_g_security', 3.8, 8.9, 'booth: coffee slurp, clipboard; the others step out of the mist', ''), ('03_x_aside', 9.0, 10.4, 'Vex growls', ''),
         ('04_g_behind', 10.5, 11.2, 'Bob points behind them', ''), ('05_m_rocks', 11.8, 14.8, 'the Void eats the pines; Marrow turns round', ''), ('06_g_three', 16.2, 20.6, 'four rivals on four plates (4 / 4), Bob says THREE; Barnaby steals the pouch', ''),
         ('07_g_shift', 21.6, 24.5, 'the wall powers down: the abyss; Bob closes his shutter', ''), ('08_k_pouch', 24.7, 26.4, 'the knight pats his empty belt', ''), ('09_x_jump', 27.0, 28.4, 'cliff edge, Vex leaps first', ''), ('10_m_fall', 28.9, 30.8, 'Marrow mid-leap: hard cut', '')]
VOICE, DUR = place_voice_tight(SLUG, {'02_g_security': 3.72, '05_m_rocks': 11.72, '06_g_three': 16.25, '07_g_shift': 21.72, '08_k_pouch': 25.02, '09_x_jump': 27.30}, gap=0.10, lead=0.08, last_gap=0.42, end_air=0.13, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - KNIGHT + GOBLIN BOB + LORD VEX + MARROW (synthetic cast, tools/tts/ve03.py)'))
(S1, S2, S3, S4, S5, S6, S7, S8, S9, S10), (E1, E2, E3, E4, E5, E6, E7, E8, E9, E10) = [VS_[b[0]][0] for b in BEATS], [VS_[b[0]][1] for b in BEATS]

# ======================= speech envelopes =======================
def _env():
    out = {k: np.zeros(int(DUR * 100) + 40) for k in 'bkxmg'}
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
T_PEEL, T_BUTT = 0.17, 0.66
C2 = onframe(E1 + 0.28)                                           # whip-pan to the booth (hidden cut)
T_SIP = C2 + 0.10; T_MUG = S2 + 0.34                              # slurp, mug down on the counter
T_TAP = [word_t('02_g_security', w, S2 + d) for w, d in (('trying', 1.5), ('out', 2.0), ('buddy', 2.5))]
T_WIDE = word_t('02_g_security', 'nobody', S2 + 3.0); T_PLATE = word_t('02_g_security', 'trust', S2 + 4.3)
C2C = onframe(E2 + 0.03); C2D = onframe(E3 + 0.03)                # Vex growls | Bob points
C3 = onframe(E4 + 0.03); T_GREAT = S5
C4 = onframe(E5 + 0.05); STEP = [C4 + 0.10 + 0.30 * k for k in range(4)]; LAND = [s + 0.24 for s in STEP]
T_REACH = word_t('06_g_three', 'shocked', S6 + 2.2); T_STEAL = word_t('06_g_three', 'trusted', S6 + 3.1); T_HIDE = T_STEAL + 0.55
C5 = onframe(E6 + 0.06); T_OFF = (C5 + 0.04, C5 + 0.95)           # the wall powers down
C5B = onframe(word_t('07_g_shift', 'my', S7 + 1.3) - 0.03); T_SHUT = (word_t('07_g_shift', 'twelve', S7 + 2.2) - 0.06, word_t('07_g_shift', 'twelve', S7 + 2.2) + 0.40)
C5C = onframe(E7 + 0.20)
C6 = onframe(E8 + 0.06); T_LEAP = (word_t('09_x_jump', 'later', S9 + 0.5) + 0.10, E9 + 0.12)
T_MJ = S10 - 0.06
CUTS = (C2, C2C, C2D, C3, C4, C5, C5B, C5C, C6)
Q_T0 = min(S9 + 0.60, DUR - 2.6)
TITLE_T1, BADGE_T1 = min(3.40, C2 - 0.02), min(3.60, C2 + 0.30)
GOLD_T = (T_STEAL + 0.06, T_STEAL + 0.95)
POPUPS = [('title + part badge', 0.0, BADGE_T1), ('+15 gold', *GOLD_T), ('closing question', Q_T0, DUR)]

# ======================= helpers =======================
A_ = body.arm; mir = body.mirror
def Lh(*a, **k): return mir(A_(*a, **k))
ST2 = dict(rf=(0.15, 0.075, 0.06), lf=(-0.15, 0.075, -0.04))
def key3(keys, t, hard=()):
    if t <= keys[0][0]: return V(keys[0][1], float)
    for (a, p), (b, q_) in zip(keys, keys[1:]):
        if a <= t < b: u = seg01(t, a, b); u = u * u if b in hard else sm(u); return V(p, float) * (1 - u) + V(q_, float) * u
    return V(keys[-1][1], float)
def grip_of(P, key, off=0.05): g = P.get(f'_{key}grip'); return grip_pt(P, key, off, 0.0) if g is None else np.asarray(g, float)
def hold(Sp, P, key, want, w=1.0, n=3, fingers='grip'):
    """put the GRIP (not the wrist) of hand `key` on the world point `want`: set_hand, measure, correct"""
    if w <= 0: return
    tgt = V(want, float)
    with nohead():
        for _ in range(n): P2 = dict(P); set_hand(Sp, P2, key, tgt, 1.0, fingers); body._raw_human()(dict(Sp, cloak=None), P2); tgt = tgt + (V(want, float) - grip_of(P2, key))
    set_hand(Sp, P, key, tgt, w, fingers)
def floor_clamp(Q, y=0.012):
    for f in Q:
        if any(p[1] < y for p in f['p']): f['p'] = [(p[0], max(y, p[1]), p[2]) for p in f['p']]; f['c'] = np.mean(np.asarray(f['p'], float), 0)
    return Q
def squash(Q, x0=-0.13, m=0.115):
    """nothing goes through the invisible wall (x = 0): what is nearer than 13 cm gets pressed flat, order kept"""
    f = lambda p: (x0 + m * (1 - math.exp(-(p[0] - x0) / m)), p[1], p[2]) if p[0] > x0 else tuple(p)
    for q_ in Q:
        if any(p[0] > x0 for p in q_['p']): q_['p'] = [f(p) for p in q_['p']]; q_['c'] = np.array(f(tuple(q_['c'])))
    return Q
def hop(t, a, b, p0, p1, h):
    """a jump from p0 to p1 between a and b, h metres over the straight line"""
    u = seg01(t, a, b); return V(p0, float) * (1 - u) + V(p1, float) * u + V((0, 4 * h * u * (1 - u), 0))
def lit(t): return [0.0] * 4 if t < C4 else [motion.ease_out(seg01(t, a, a + 0.14)) for a in LAND]
def front(t):
    """x of the Void behind them"""
    if t < C3: return None
    if t < C4: return -9.0 + 2.5 * sm(seg01(t, C3 - 0.3, C3 + 1.3)) + 0.40 * (t - C3)
    if t < C5: return -6.1 + 0.16 * (t - C4)
    if t < C6: return -5.4 + 0.10 * (t - C5)
    return -2.7 + 1.55 * sm(seg01(t, C6 - 0.2, E9)) + 0.08 * max(0.0, t - E9)
ROW = [-2.14, -1.30, -0.43, 0.70]; EX_ = -0.55                    # where the four stand on the cliff edge: knight, Barnaby, Marrow, Vex (z), x

# ======================= the knight =======================
K_SPLAT = dict(r=A_(0.44, 0.10, 0.10, palm=(0, 0, 1), pole=(1, -0.4, -0.6), fingers='grip'), l=Lh(0.40, 0.34, 0.17, palm=(0, 0, 1), pole=(1, -0.3, -0.6), fingers='spread'), lean=0.0, head=(0.62, -0.06, 0.16), face=('shocked', dict(eyesR=1.5, eyesL=1.5, open=0.7)), rf=(0.16, 0.075, -0.16), lf=(-0.18, 0.40, 0.02), lkpole=(-0.7, 0, 1.0), osc=[('head', 2, 0.10, 9.0)])
K_FLY = dict(r=A_(0.50, 0.16, 0.12, palm=(-1, 0, 0), pole=(1, -0.3, -0.5), fingers='grip'), l=Lh(0.44, 0.30, 0.22, palm=(0, 0, 1), pole=(1, -0.3, -0.5), fingers='spread'), lean=-0.20, head=(0.0, -0.20, 0.0), face=('shocked', dict(eyesR=1.5, eyesL=1.5, open=0.8)), rf=(0.18, 0.34, 0.30), lf=(-0.18, 0.28, 0.36))
K_SIT = dict(r=A_(0.46, -0.30, 0.02, palm=(0, -1, 0), pole=(1, 0.2, -0.8), fingers='grip'), l=Lh(0.13, 0.36, 0.13, palm=(-0.3, 0.1, -1), pole=(1, -0.6, 0.1), fingers='open'), lean=-0.10, crouch=0.765, head=(0.10, 0.10, 0.14), face=('sad', dict(eyesR=0.55, eyesL=0.55, open=0.3)), rf=(0.24, 0.09, 0.60), lf=(-0.22, 0.09, 0.52), rkpole=(0.5, 1.0, 0.4), lkpole=(-0.5, 1.0, 0.4), osc=[('head', 0, 0.12, 1.6), ('head', 2, 0.05, 2.2)])
K_RANT = dict(K_SIT, l=Lh(0.30, 0.16, 0.40, palm=(0, 0.9, 0.4), pole=(1, -0.8, -0.3), fingers='spread'), lean=0.04, head=(0.05, -0.10, 0.0), face=('angry', dict(open=0.5)), osc=[('lhc', 1, 0.07, 3.0), ('head', 2, 0.07, 2.8)])
K_POINT = dict(K_RANT, l=Lh(0.24, 0.30, 0.44, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), lean=0.16, head=(-0.04, -0.20, -0.08), osc=[('lhc', 1, 0.05, 3.2), ('lhc', 2, 0.03, 3.2), ('head', 2, 0.08, 2.4)])
K_LOOKUP = dict(ST2, r=A_(0.25, -0.42, 0.04, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.13, 0.36, 0.06, palm=(-0.3, 0.1, -1), pole=(1, -0.4, 0.1), fingers='open'), lean=-0.04, head=(0.0, -0.26, 0.05), face='neutral', osc=[('head', 0, 0.08, 1.2), ('pel', 0, 0.012, 1.0), ('lhc', 0, 0.025, 2.4)])
K_BACK = dict(K_LOOKUP, l=Lh(0.38, 0.14, 0.24, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread'), lean=-0.12, head=(0.0, -0.06, 0.0), osc=[('lhc', 1, 0.04, 3.1), ('pel', 0, 0.014, 2.4), ('head', 2, 0.04, 3.0)])
K_PLATE = dict(ST2, r=A_(0.27, -0.44, -0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.25, -0.34, 0.02, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed'), lean=-0.02, head=(0.10, -0.10, 0.0), face=('proud', dict(eyesR=1.1, eyesL=1.1)), osc=[('head', 0, 0.06, 0.7), ('pel', 0, 0.012, 0.8), ('head', 2, 0.03, 1.1)])
K_AWE = dict(K_PLATE, lean=-0.07, head=(0.0, -0.16, 0.0), face='shocked', osc=[('head', 0, 0.16, 0.5), ('pel', 0, 0.014, 1.0)])
K_PAT = dict(ST2, r=A_(0.30, -0.40, 0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.13, -0.33, 0.20, palm=(0, 0.0, -1), pole=(1, -0.3, -0.3), fingers='open'), lean=0.10, head=(0.0, 0.34, 0.0), face=('shocked', dict(eyesR=1.4, eyesL=1.4, open=0.5)), osc=[('lhc', 1, 0.045, 4.2), ('lhc', 0, 0.06, 2.1), ('head', 0, 0.06, 2.2)])
K_WHERE = dict(K_PAT, l=Lh(0.36, 0.06, 0.28, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='spread'), lean=0.04, head=(0.05, -0.06, 0.06), osc=[('lhc', 1, 0.06, 3.0), ('head', 0, 0.12, 1.9)])
K_EDGE = dict(ST2, r=A_(0.42, -0.10, 0.14, palm=(-1, 0, 0), pole=(1, -0.4, -0.6), fingers='grip'), l=Lh(0.44, 0.06, 0.16, palm=(0, -1, 0), pole=(1, -0.5, -0.4), fingers='spread'), lean=0.05, head=(0.50, 0.04, 0.05), face=('angry', dict(open=0.3)), osc=[('side', None, 0.05, 1.6), ('lhc', 1, 0.07, 1.6), ('rhc', 1, 0.05, 1.7), ('head', 2, 0.05, 2.0)])
K_EDGE2 = dict(K_EDGE, head=(0.25, 0.14, -0.04), lean=0.12, face=('shocked', dict(eyesR=1.4, eyesL=1.4, open=0.5)))
KPERF = Shots(KS, [(-5.0, K_SPLAT), (T_PEEL - 0.02, K_FLY, dict(blend=0.16)), (T_BUTT - 0.20, K_SIT, dict(blend=0.24)), (word_t('01_k_wall', 'invisible', S1 + 1.0) - 0.30, K_RANT, dict(blend=0.42)), (word_t('01_k_wall', 'middle', S1 + 1.9) - 0.16, K_POINT, dict(blend=0.44)), (E1 - 0.34, K_SIT, dict(blend=0.44)),
                   (C2, K_LOOKUP, dict(blend=0.02)), (C2C, K_LOOKUP, dict(blend=0.02)), (C2D, K_LOOKUP, dict(blend=0.02)), (C3, K_BACK, dict(blend=0.02)), (C4, K_PLATE, dict(blend=0.02)), (C5, K_AWE, dict(blend=0.02)), (C5B, K_AWE, dict(blend=0.02)),
                   (C5C, K_PAT, dict(blend=0.02)), (word_t('08_k_pouch', "where", S8 + 0.5) - 0.04, K_WHERE, dict(blend=0.50)), (E8 - 0.25, K_PAT, dict(blend=0.35)), (C6, K_EDGE, dict(blend=0.02)), (T_LEAP[0] + 0.2, K_EDGE2, dict(blend=0.5))], CUTS, 71)
def step_on(t, i, p0=0.62):
    """(z, walk phase, weight) of rival i stepping forward onto his plate"""
    u = seg01(t, STEP[i], LAND[i] + 0.10); return IW.PLATES[i][2] + p0 * (1 - sm(u)), (PI * u if 0 < u < 1 else None), math.sin(PI * u)
def kwhere(t):
    """(base xyz, yaw, pitch, walk, ww)"""
    if t < C2:
        if t < T_PEEL: return V((-0.215 + 0.03 * seg01(t, 0, 0.05) - 0.01 * math.sin(60 * t), 0.10 * (1 - seg01(t, 0, T_PEEL)), 0.0)), PI / 2, 0.0, None, 0
        u = seg01(t, T_PEEL, T_BUTT); x = -0.185 - 1.02 * motion.ease_out(u) - 0.20 * motion.ease_out(seg01(t, T_BUTT, T_BUTT + 0.35)); y = 0.30 * math.sin(PI * u) + 0.06 * math.sin(PI * seg01(t, T_BUTT, T_BUTT + 0.22)); return V((x, y, 0.0)), PI / 2, -0.55 * math.sin(PI * min(1, u * 1.05)) ** 1.2, None, 0
    if t < C2C: return V((-2.38, 0, 0.72)), 0.42, 0.0, None, 0
    if t < C3: return V((-4.15, 0, 1.55)), 1.35, 0.0, None, 0
    if t < C4: b = 0.45 * sm(seg01(t, C3 + 0.25, C3 + 1.5)); return V((-4.15 + b, 0, -0.42)), -PI / 2 + 0.15, 0.0, -9 * b if 0 < b < 0.45 else None, 0.8
    if t < C5: z, ph, w = step_on(t, 0); return V((IW.PLATES[0][0], 0.07 * sm(seg01(t, STEP[0], LAND[0])), z)), PI / 2 + 0.62, 0.0, ph, w
    if t < C5C: return V((EX_, 0, ROW[0])), PI / 2, 0.0, None, 0
    if t < C6: return V((EX_, 0, ROW[0])), -PI / 2 + 0.10, 0.0, None, 0
    return V((-0.16, 0, ROW[0])), PI / 2 + 0.12, 0.0, None, 0
BLADE = 1.06; EAT = 0.345
SWK = [(0.0, (-0.06, 0.66, -0.74)), (T_PEEL, (-0.06, 0.66, -0.74)), (T_BUTT, (-0.30, 0.35, -0.90)), (T_BUTT + 0.24, (-0.42, -0.02, -0.90))]
def k_sword(t):
    if t < C2: return slerp_keys(SWK, t, (T_BUTT + 0.24,))
    if t < C4: return None
    if t < C5: return nz(V((-0.62, -0.78, -0.10)))
    if t < C5C: return nz(V((-0.30, -0.90, -0.28)))
    if t < C6: return nz(V((0.18, -0.95, -0.30)))
    return nz(V((-0.05, -0.55 + 0.04 * math.sin(4 * t), -0.80)))
def pouch_at(t, KP, BP):
    """(centre, rotation) of the gold pouch, or None"""
    hip = None
    if KP is not None: RP = KP['_RP']; hip = np.asarray(KP['_pel'], float) + RP @ V((-0.125, -0.050, 0.170)); R = RP
    if t < T_STEAL: return (hip, R) if hip is not None and t >= C4 - 1e-6 or (hip is not None and t < C2) else ((hip, R) if hip is not None else None)
    if BP is None: return None
    if t < C5:
        g = grip_of(BP, 'r', 0.07) + V((0, -0.07, 0)); u = sm(seg01(t, T_STEAL, T_STEAL + 0.08)); return (hip * (1 - u) + g * u if hip is not None and u < 1 else g), hd.Ry(0.5)
    if t < C6: return None
    R = BP['_RW']; return BP['_chest'] + R @ V((0.0, -0.13, 0.245)), R
_KC = {}
def knight_faces(t):
    key = round(t, 5)
    if key in _KC: return _KC[key]
    b, yaw, pitch, ph, ww = kwhere(t); P = KPERF.at(t, talk=talk('k', t), walk=ph, stride=0.24, walk_w=ww); P['base'] = tuple(b); P['yaw'] = yaw; P['pitch'] = pitch; d = k_sword(t)
    if C5 > t >= T_STEAL - 0.05: P['pel'] = (P['pel'][0] + 0.015 * math.sin(PI * seg01(t, T_STEAL - 0.05, T_STEAL + 0.25)),) + tuple(P['pel'][1:])
    K = knight_q(P); g = grip_of(P, 'r')
    if d is None: d = nz(P['_RW'] @ V((0.10, -0.93, -0.36)))
    g = V(g); L_ = BLADE + 0.05 * 1.25
    if g[1] + d[1] * L_ < 0.03: s = max(-0.999, (0.03 - g[1]) / L_); h = nz(V((d[0], 0, d[2]))); d = nz(h * math.sqrt(1 - s * s) + V((0, s, 0)))               # the tip slides on the ground
    up = V((1.0, 0.0, 0.0)) if t < C2 else P['_RW'] @ V((1.0, 0, 0)); X, Wi = VE.eaten_sword(g, d, up, BLADE, 1.25, EAT); P['_sw'] = (g, d)
    if t < C2: floor_clamp(K)
    if t < T_PEEL + 0.2: squash(K); squash(X)
    if len(_KC) > 6: _KC.clear()
    _KC[key] = (K, X, P, Wi); return _KC[key]

# ======================= Goblin Bob =======================
FB_ = IW.FLOOR_B; BOB_AT = V((IW.BX, FB_, 2.02)); CNT = IW.COUNTER; MUG_AT = V((IW.BX - 0.40, CNT + 0.002, 1.345))
G_CLIP = Lh(0.27, -0.14, 0.32, palm=(-1, 0.1, -0.2), pole=(1, -0.7, -0.3), fingers='grip')
G_SIP = dict(ST2, r=A_(0.10, 0.18, 0.24, palm=(-1, 0, 0), pole=(1, -0.8, -0.1), fingers='grip'), l=G_CLIP, lean=0.10, head=(0.0, -0.10, 0.0), face=('deadpan', dict(eyesR=0.45, eyesL=0.45)), osc=[('head', 2, 0.02, 0.8)])
G_TAP = dict(G_SIP, r=A_(0.03, 0.02, 0.38, palm=(0, -0.6, 1), pole=(1, -0.9, -0.2), fingers='point'), lean=0.20, head=(0.05, 0.04, 0.04), face=('deadpan', dict(eyesR=0.65, eyesL=0.65)), osc=[('head', 2, 0.05, 1.3), ('pel', 0, 0.008, 0.9)])
G_RIM = dict(G_TAP, r=A_(0.25, -0.20, 0.30, palm=(0, -1, 0), pole=(1, -0.6, -0.3), fingers='relaxed'), osc=[('head', 2, 0.05, 1.5), ('head', 0, 0.05, 0.8)])
G_DOWN = dict(G_TAP, r=A_(0.24, 0.00, 0.46, palm=(0, -1, 0), pole=(1, -0.7, -0.2), fingers='point'), lean=0.30, head=(0.15, 0.20, 0.0), osc=[('rhc', 1, 0.045, 2.6), ('head', 2, 0.04, 1.6)])
G_THUMB = dict(G_TAP, r=A_(0.44, 0.10, 0.26, palm=(0, -1, 0), pole=(1, -0.7, -0.4), fingers='point'), lean=0.14, head=(0.42, 0.0, 0.05), face=('deadpan', dict(eyesR=0.75, eyesL=0.75)), osc=[('rhc', 0, 0.03, 3.0), ('head', 2, 0.03, 1.4)])
G_READ = dict(G_TAP, lean=0.12, head=(-0.10, 0.22, 0.0), face=('deadpan', dict(eyesR=0.5, eyesL=0.5)), osc=[('rhc', 1, 0.03, 1.7), ('head', 2, 0.05, 1.1), ('head', 0, 0.06, 0.6)])
G_OPEN = dict(G_RIM, r=A_(0.40, 0.05, 0.34, palm=(-0.3, 0.4, 0.8), pole=(1, -0.8, -0.3), fingers='open'), lean=0.14, head=(-0.20, 0.0, 0.06), face=('smug', dict(eyesR=0.6, eyesL=0.6)))
G_WAVE = dict(G_SIP, r=A_(0.30, 0.20, 0.20, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='wave'), lean=0.02, head=(0.10, 0.0, 0.08), face=('deadpan', dict(eyesR=0.45, eyesL=0.45)), osc=[('rhc', 0, 0.05, 1.5), ('head', 2, 0.03, 0.9)])
G_PULL = dict(G_WAVE, r=A_(0.14, 0.50, 0.20, palm=(0, 0, 1), pole=(1, -0.2, -0.2), fingers='fist'), lean=0.0, osc=[])
GPERF = Shots(GB.BOB, [(C2, G_SIP), (T_MUG + 0.16, G_TAP, dict(blend=0.40)), (T_WIDE - 0.12, G_RIM, dict(blend=0.40)), (T_PLATE - 0.34, G_DOWN, dict(blend=0.42)), (C2C, G_RIM, dict(blend=0.02)), (C2D, G_THUMB, dict(blend=0.02)), (C4, G_READ, dict(blend=0.02)), (word_t('06_g_three', "door", S6 + 3.9) - 0.2, G_OPEN, dict(blend=0.45)),
                       (C5, G_OPEN, dict(blend=0.02)), (C5B, G_WAVE, dict(blend=0.02)), (T_SHUT[0] - 0.36, G_PULL, dict(blend=0.30)), (C5C, G_PULL, dict(blend=0.02)), (C6, G_PULL, dict(blend=0.02))], CUTS, 3)
def g_on(t): return C2 <= t < C2C or C2D <= t < C3 or C4 <= t < C5 or C5B - 1e-6 <= t < C5C
def shut(t): return 0.0 if t < T_SHUT[0] else motion.ease_out(seg01(t, *T_SHUT)) ** 1.3 if t < C5C else 1.0
MUG_LIP = V((0.0, -0.030, 0.150))
_GC = {}
def board(P): RW = P['_RW']; n_ = nz(RW @ V((0.10, 0.50, -1.0))); u_ = nz(RW @ V((0, 1.0, 0.45))); return grip_of(P, 'l', 0.05) + u_ * 0.085 + RW @ V((0.055, 0, 0.012)), n_, u_
def bob_faces(t):
    key = round(t, 5)
    if key in _GC: return _GC[key]
    P = GPERF.at(t, talk=talk('g', t)); out = C2 <= t < C4; P['base'] = (BOB_AT[0], BOB_AT[1], BOB_AT[2] - (0.14 if out else 0.0)); P['yaw'] = PI if t < C5B else PI + 0.50; X = []
    if t < T_MUG + 0.40 and t >= C2:                              # the mug: lips -> counter
        u = sm(seg01(t, T_SIP + 0.42, T_MUG)); tip_ = sm(seg01(t, C2 - 0.1, T_SIP + 0.08)) * (1 - sm(seg01(t, T_SIP + 0.34, T_SIP + 0.52))); ch, Rc = chest_frame(GB.BOB, P); m0 = ch + Rc @ V((0.055, 0.165 + 0.03 * tip_, 0.225)); m = m0 * (1 - u) + MUG_AT * u + V((0, 0.05 * math.sin(PI * u), -0.05 * math.sin(PI * u)))
        Rm = hd.Ry(PI) @ hd.Rx(-0.50 * tip_ * (1 - u)); hx = Rm @ V(((GB.CM.RADIUS + 0.055) * 0.42, 0.17 * 0.42, 0)); hold(GB.BOB, P, 'r', m + hx, 1 - sm(seg01(t, T_MUG + 0.05, T_MUG + 0.38)), fingers='grip'); X += GB.CM.mug(m, Rm, 0.42, steam_t=t)
    elif t >= C2: X += GB.CM.mug(MUG_AT, hd.Ry(PI), 0.42, steam_t=t if t < C5 else None)
    if T_MUG + 0.40 <= t < T_WIDE + 0.45:
        tp = sum(math.sin(PI * seg01(t, a_ - 0.10, a_ + 0.12)) for a_ in T_TAP); w = sm(seg01(t, T_MUG + 0.40, T_MUG + 0.86)) * (1 - sm(seg01(t, T_WIDE - 0.10, T_WIDE + 0.42)))
        with nohead(): P2 = dict(P); body._raw_human()(dict(GB.BOB, cloak=None), P2)
        c_, n2, u2 = board(P2); hold(GB.BOB, P, 'r', c_ + P2['_RW'] @ V((0.120 + 0.075 * (1 - tp), -0.01, 0)) + n2 * 0.030, w, fingers='point')
    Q = GB.bob(P); RW = P['_RW']; X += GB.clipboard(*board(P), 0.95); P['_sw'] = None
    if len(_GC) > 6: _GC.clear()
    _GC[key] = (Q, X, P); return _GC[key]

# ======================= Lord Vex =======================
XST = dict(rf=(0.20, 0.075, 0.08), lf=(-0.20, 0.075, -0.06))
X_WALK = dict(XST, r=A_(0.30, -0.36, 0.04, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.28, -0.34, 0.06, palm=(-1, 0, 0), pole=(1, -0.2, -0.8), fingers='fist'), lean=0.08, head=(0.0, 0.02, 0.0), osc=[('head', 2, 0.03, 1.0)])
X_GROWL = dict(X_WALK, l=Lh(0.20, 0.02, 0.44, palm=(0, 0.8, 0.3), pole=(1, -0.8, -0.2), fingers='claw'), lean=0.22, head=(0.05, 0.02, 0.04), osc=[('lhc', 1, 0.06, 2.8), ('head', 2, 0.05, 2.6), ('lean', None, 0.02, 1.8)])
X_PLANT = dict(XST, r=A_(0.20, 0.02, 0.36, palm=(-1, 0, 0), pole=(1, -0.3, -0.5), fingers='grip'), l=Lh(0.28, -0.30, 0.06, palm=(-1, 0, 0), pole=(1, -0.2, -0.8), fingers='fist'), lean=0.04, head=(0.05, 0.0, 0.0), osc=[('head', 0, 0.08, 0.5), ('head', 2, 0.03, 0.9), ('lean', None, 0.018, 0.7)])
X_CROUCH = dict(XST, r=A_(0.34, -0.30, -0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip'), l=Lh(0.38, -0.12, -0.10, palm=(-1, 0, 0), pole=(1, -0.2, -0.8), fingers='fist'), lean=0.34, crouch=0.26, head=(0.0, -0.20, 0.0), osc=[])
X_ARGUE = dict(X_CROUCH, l=Lh(0.26, 0.10, 0.34, palm=(0, 0, 1), pole=(1, -0.7, -0.3), fingers='spread'), lean=0.12, crouch=0.05, head=(0.55, 0.0, 0.0), osc=[('lhc', 0, 0.07, 2.4), ('head', 2, 0.05, 2.6)])
X_AIR = dict(r=A_(0.42, 0.10, 0.10, palm=(-1, 0, 0), pole=(1, -0.2, -0.6), fingers='grip'), l=Lh(0.46, 0.34, 0.10, palm=(0, 0, 1), pole=(1, -0.2, -0.5), fingers='claw'), lean=0.16, head=(0.0, -0.04, 0.0), rf=(0.20, 0.46, 0.30), lf=(-0.20, 0.16, -0.34), osc=[])
X_LANDED = dict(XST, r=A_(0.16, -0.22, 0.42, palm=(-1, 0, 0), pole=(1, -0.4, -0.5), fingers='grip'), l=Lh(0.40, -0.10, 0.16, palm=(0, -1, 0), pole=(1, -0.5, -0.4), fingers='spread'), lean=0.14, crouch=0.16, head=(0.0, -0.02, 0.0), osc=[('lean', None, 0.03, 1.1), ('head', 0, 0.14, 0.6)])
XW_ = Walker([(C2 - 0.4, (-4.75, 5.3)), (C2 + 1.9, (-3.55, 3.55)), (T_WIDE + 1.5, (-3.80, 1.75))], 0.42, yaw0=2.3)
XPERF = Shots(VEX, [(-5.0, X_WALK), (C2, X_WALK, dict(blend=0.02)), (C2C, X_GROWL, dict(blend=0.02)), (C4, X_PLANT, dict(blend=0.02)), (C5, X_PLANT, dict(blend=0.02)), (C5B, X_PLANT, dict(blend=0.02)), (C6, X_ARGUE, dict(blend=0.02)), (T_LEAP[0] - 0.66, X_CROUCH, dict(blend=0.58)), (T_LEAP[0] - 0.03, X_AIR, dict(blend=0.30)), (T_LEAP[1] - 0.16, X_LANDED, dict(blend=0.32))], CUTS, 23)
def xwhere(t):
    if t < C2C: b, yaw, ph, ww = XW_.state(t); return V(b, float), yaw, ph, ww
    if t < C3: return V((-3.05, 0, 0.72)), 1.12, None, 0
    if t < C5: z, ph, w = step_on(t, 3); return V((IW.PLATES[3][0], 0.07 * sm(seg01(t, STEP[3], LAND[3])), z)), PI / 2 + 0.78, ph, w
    if t < C6: return V((EX_, 0, ROW[3])), PI / 2, None, 0
    i0 = IW.ISLES[0]; p1 = V((i0[0] - 0.05, i0[1] + IW.isle_dy(t, 0), i0[2])); p0 = V((-0.12, 0, ROW[3]))
    if t < T_LEAP[0]: return p0, PI / 2, None, 0
    return hop(t, *T_LEAP, p0, p1, 0.55) + V((0, -0.05 * math.sin(PI * seg01(t, T_LEAP[1], T_LEAP[1] + 0.3)), 0)), PI / 2 + 0.10 * seg01(t, *T_LEAP), None, 0
_XC = {}
def vex_faces(t):
    key = round(t, 5)
    if key in _XC: return _XC[key]
    b, yaw, ph, ww = xwhere(t); P = XPERF.at(t, walk=ph, stride=0.42 if t < C3 else 0.26, walk_w=ww); P['base'] = tuple(b); P['yaw'] = yaw; tk = talk('x', t); P['head'] = tuple(V(P.get('head', (0, 0, 0)), float) + V((0, 0.10 * (tk - 0.3) * (tk > 0.02), 0))); sw = None
    if C4 <= t < C6:                                              # leaning on the planted greatsword (right hand, in front of him)
        f_ = hd.Ry(yaw); tip = V((b[0], 0.10, b[2])) + f_ @ V((0.30, 0, 0.56)); d = nz(V((0.04 * f_[0, 0], -1.0, 0.04 * f_[2, 0]))); g0 = tip - d * SWORD_L * 0.985; hold(VEX, P, 'r', g0); sw = d
    Q, Wi = vex(P, eyes=0.72 + 0.65 * tk, eaten=0.55); g = grip_of(P, 'r', 0.06); R0 = hd.Ry(yaw)
    if sw is None:
        if t < C6: h = nz(R0 @ V((0.30, 0, -1.0))); s = min(0.98, (g[1] - b[1] - 0.04) / SWORD_L); sw = nz(h * math.sqrt(1 - s * s) + V((0, -s, 0)))
        else: sw = nz(R0 @ key3([(T_LEAP[0] - 0.05, (-0.10, -0.42, -1.0)), (T_LEAP[0] + 0.25, (-0.16, 0.45, -0.95)), (T_LEAP[1] - 0.34, (-0.16, 0.55, -0.85)), (T_LEAP[1] - 0.06, (-0.10, 0.95, 0.10)), (T_LEAP[1] + 0.26, (-0.85, 0.12, 0.34))], t))
    X = greatsword(g, sw, R0 @ V((1.0, 0, 0.1)))[0]; P['_sw'] = (g, sw)
    if len(_XC) > 6: _XC.clear()
    _XC[key] = (Q, X, P, Wi); return _XC[key]

# ======================= Marrow =======================
M_WAIT = dict(rh=(0.30, 0.02, 0.24), lh=(-0.30, 0.06, 0.16), lean=0.03, head=(0.0, 0.02, 0.0), osc=(('head', 2, 0.05, 1.5), ('lh', 1, 0.015, 1.1), ('head', 0, 0.06, 0.7)))
M_GASP = dict(M_WAIT, lh=(-0.40, 0.34, 0.24), lean=-0.06, head=(0.0, -0.05, 0.05), osc=(('head', 0, 0.05, 6.0), ('lh', 1, 0.03, 6.5)))
M_RANT = dict(M_WAIT, lh=(-0.42, 0.40, 0.30), lean=0.08, head=(0.0, 0.0, 0.05), osc=(('lh', 1, 0.08, 3.0), ('head', 2, 0.08, 2.8), ('head', 1, 0.06, 3.5)))
M_DOWN = dict(M_WAIT, lh=(-0.30, 0.10, 0.52), lean=0.14, head=(0.0, -0.16, 0.05), osc=(('lh', 1, 0.06, 3.2), ('head', 2, 0.08, 2.9)))
M_RIBS = dict(M_WAIT, lh=(-0.06, 0.30, 0.28), lean=0.0, head=(0.0, 0.02, 0.10), osc=(('head', 0, 0.08, 4.5), ('lh', 0, 0.02, 6.0)))
M_COIL = dict(M_WAIT, rh=(0.34, -0.06, 0.06), lh=(-0.34, -0.06, -0.04), lean=0.24, crouch=0.16, head=(0.0, 0.10, 0.0), osc=())
M_AIR = dict(rh=(0.32, 0.56, 0.16), lh=(-0.46, 0.62, 0.12), lean=0.10, head=(0.0, 0.04, 0.0), osc=(('lh', 1, 0.12, 2.9), ('rh', 1, 0.10, 2.6), ('head', 2, 0.12, 3.1), ('head', 0, 0.12, 2.0)))
MW_ = Walker([(C2 + 0.1, (-5.2, 6.2)), (C2 + 2.3, (-2.62, 4.35)), (T_WIDE + 1.7, (-3.47, 2.75))], 0.32, yaw0=2.4)
T_TURN = (C3 + 0.26, C3 + 0.84); MP_ = V((-3.05, 0, 0.62))
MPERF = MA.Marrow([(-5.0, M_WAIT, 0), (C3, M_GASP, 0), (S5 + 0.10, M_RANT, 0.30), (word_t('05_m_rocks', 'step', S5 + 0.8) - 0.1, M_DOWN, 0.34), (word_t('05_m_rocks', 'before', S5 + 1.7) - 0.05, M_RIBS, 0.34), (C4, M_WAIT, 0), (C6, M_WAIT, 0), (S10 - 0.56, M_COIL, 0.28), (T_MJ - 0.18, M_AIR, 0.56)], seed=3)
_MC = {}
def marrow_faces(t):
    key = round(t, 5)
    if key in _MC: return _MC[key]
    tk = talk('m', t); jaw = 0.05 + 0.62 * tk; dy = 0.0; drop = 0.0; ph = None; ww = 0.0; stride = 0.30; sway = 0.0
    if t < C2C: b, yaw, ph, ww = MW_.state(t); base = (b[0], b[2]); sway = 0.4 * ww
    elif t < C3: base = (-4.45, 2.15); yaw = 1.25
    elif t < C4:
        base = (MP_[0] + 0.25 * sm(seg01(t, *T_TURN)), MP_[2]); a = sm(seg01(t, *T_TURN)); yaw = -PI / 2 - 0.10 + (PI + 0.80 + 0.10 - 2 * PI) * a; sway = 0.5 * math.sin(PI * a); jaw = max(jaw, 0.55 * (1 - seg01(t, T_TURN[1], T_TURN[1] + 0.1)))
    elif t < C5: z, ph, ww = step_on(t, 2); base = (IW.PLATES[2][0], z); yaw = PI / 2 + 0.66; dy = 0.05 * sm(seg01(t, STEP[2], LAND[2]))
    elif t < C6: base = (EX_, ROW[2]); yaw = PI / 2
    else:
        x0, z0 = -0.10, ROW[2]; yaw = PI / 2 + 0.10; base = (x0, z0)
        if t >= T_MJ: d = t - T_MJ; D_ = DUR - T_MJ; base = (x0 + 1.15 * (d / D_) ** 0.9, z0 - 0.04 * d / D_); dy = 0.62 * math.sin(PI * 0.5 * min(1, d / (0.45 * D_))) if d < 0.45 * D_ else 0.62 - 0.50 * ((d - 0.45 * D_) / (0.55 * D_)) ** 2; ph = 13.0 * d; ww = min(1.0, d / 0.16); stride = 0.34; sway = 0.9
    rig = MPERF.at(t, base, yaw, walk=ph, stride=stride, ww=ww); g = np.asarray(rig['r']['wrist'], float); fw = hd.Ry(yaw) @ V((0, 0, 1.0)); X = MA.bow(g, tuple(fw), 0.0)
    Q = MA.marrow(rig, jaw=jaw, drop=drop, arrows=3, sway=sway, eyes=0.8 + 0.5 * tk, back=True, t=t); rig['_sw'] = None
    if dy: o = V((0, dy, 0)); Q = IW._float(Q, o); X = IW._float(X, o); rig = dict(rig, **{k: np.asarray(rig[k], float) + o for k in ('_head', '_rwrist', '_lwrist', '_chest')})
    if len(_MC) > 6: _MC.clear()
    _MC[key] = (Q, X, rig); return _MC[key]

# ======================= Barnaby =======================
B_WALK = dict(ST2, r=A_(0.24, -0.20, 0.20, palm=(-1, 0, 0), pole=(1, -0.5, -0.5), fingers='fist'), l=Lh(0.24, -0.20, 0.20, palm=(-1, 0, 0), pole=(1, -0.5, -0.5), fingers='fist'), lean=0.08, head=(0.0, 0.0, 0.0), face='scared', osc=[('head', 0, 0.15, 0.9)])
B_STAND = dict(ST2, r=A_(0.26, -0.40, 0.06, palm=(-1, 0, 0), pole=(1, -0.1, -0.8), fingers='relaxed'), l=Lh(0.20, -0.18, 0.26, palm=(0, 0.3, -1), pole=(1, -0.5, -0.3), fingers='relaxed'), lean=0.02, head=(0.10, -0.06, 0.0), face=('smug', dict(eyesR=0.9, eyesL=0.9)), osc=[('head', 0, 0.10, 0.6), ('head', 2, 0.03, 1.1)])
B_SNEAK = dict(B_STAND, lean=0.04, twist=-0.34, side=-0.16, head=(0.42, -0.06, 0.06), face=('smug', dict(eyesR=0.7, eyesL=0.7)), osc=[('pel', 1, 0.008, 2.6)])
B_GOT = dict(B_STAND, r=A_(0.17, -0.06, 0.24, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.2), fingers='fist'), head=(0.0, -0.04, 0.08), face=('laughing', dict(eyesR=0.7, eyesL=0.7)), osc=[('pel', 1, 0.014, 4.0), ('head', 2, 0.06, 3.6)])
B_WHISTLE = dict(ST2, r=A_(0.16, -0.36, -0.20, palm=(0, 0, 1), pole=(1, 0.0, -0.6), fingers='fist'), l=Lh(0.16, -0.36, -0.20, palm=(0, 0, 1), pole=(1, 0.0, -0.6), fingers='fist'), lean=-0.06, head=(-0.45, -0.30, 0.05), face=('neutral', dict(open=0.25, round=1.0, eyesR=0.9, eyesL=0.9)), osc=[('pel', 0, 0.020, 1.4), ('head', 2, 0.07, 1.4)])
B_HUG = dict(ST2, r=A_(0.035, -0.17, 0.285, palm=(-0.6, 0.0, -0.9), pole=(1, -0.6, 0.1), fingers='open'), l=Lh(0.045, -0.09, 0.285, palm=(-0.6, 0.0, -0.9), pole=(1, -0.6, 0.1), fingers='open'), lean=-0.02, crouch=0.03, head=(-0.28, -0.04, 0.12), face=('smug', dict(eyesR=1.2, eyesL=1.2, open=0.3, smR=1.0, smL=1.0)), osc=[('pel', 0, 0.010, 6.0), ('head', 2, 0.06, 2.6), ('head', 0, 0.10, 0.8)])
BW_ = Walker([(C2 + 0.3, (-5.9, 6.6)), (C2 + 2.6, (-3.55, 4.85)), (T_WIDE + 1.8, (-3.00, 3.60))], 0.26, yaw0=2.4)
BPERF = Shots(BARNABY, [(-5.0, B_WALK), (C2, B_WALK, dict(blend=0.02)), (C2C, B_WALK, dict(blend=0.02)), (C4, B_STAND, dict(blend=0.02)), (T_REACH - 0.25, B_SNEAK, dict(blend=0.45)), (T_STEAL + 0.10, B_GOT, dict(blend=0.48)), (C5, B_STAND, dict(blend=0.02)), (C5B, B_STAND, dict(blend=0.02)), (C5C, B_WHISTLE, dict(blend=0.02)), (C6, B_HUG, dict(blend=0.02))], CUTS, 41)
_BC = {}
def barnaby_faces(t):
    key = round(t, 5)
    if key in _BC: return _BC[key]
    if t < C2C: b, yaw, ph, ww = BW_.state(t); b = V(b, float)
    elif t < C4: b, yaw, ph, ww = V((-3.85, 0, 2.75)), 1.5, None, 0
    elif t < C5: z, ph, ww = step_on(t, 1); k = sm(seg01(t, T_REACH - 0.2, T_STEAL - 0.1)) * (1 - sm(seg01(t, T_STEAL + 0.15, T_STEAL + 0.6))); b = V((IW.PLATES[1][0] - 0.10 * k, 0.07 * sm(seg01(t, STEP[1], LAND[1])), z)); yaw = PI / 2 + 0.66 + 0.25 * k
    elif t < C5C: b, yaw, ph, ww = V((EX_, 0, ROW[1])), PI / 2, None, 0
    elif t < C6: b, yaw, ph, ww = V((EX_, 0, ROW[1] + 0.06)), -PI / 2 - 0.10, None, 0
    else: b, yaw, ph, ww = V((-0.14, 0, ROW[1])), PI / 2, None, 0
    P = BPERF.at(t, walk=ph, stride=0.26, walk_w=ww); P['base'] = tuple(b); P['yaw'] = yaw; X = []
    if C4 <= t < C5 and T_REACH - 0.30 < t < T_STEAL + 0.45:
        w = sm(seg01(t, T_REACH - 0.25, T_STEAL - 0.06)) * (1 - sm(seg01(t, T_STEAL + 0.06, T_STEAL + 0.42))); pc = pouch_at(min(t, T_STEAL - 0.001), knight_faces(t)[2], None)[0]; hold(BARNABY, P, 'r', pc + V((0.03, 0.085, -0.03)), w, fingers='pinch' if t < T_STEAL - 0.03 else 'fist')
    Q = barnaby(P); P['_sw'] = None
    if len(_BC) > 6: _BC.clear()
    _BC[key] = (Q, X, P); return _BC[key]

# ======================= camera =======================
SH_HOOK = shot((1.62, 1.46, -0.42), (-0.30, 1.33, -0.05), 45, 0.02, 0.0)
SH_SIT = shot((0.72, 1.14, -0.40), (-1.40, 0.92, 0.0), 47, 0.016, 0.03)
SH_WHIP = shot((0.62, 1.60, -0.55), (-1.15, 2.10, 1.70), 50, 0.0, 0.0)
SH_BOB0 = shot((-1.60, 2.02, -0.66), (-2.10, 2.16, 1.40), 43, 0.0, 0.0)
SH_BOB = shot((-1.56, 2.04, -0.66), (-1.40, 2.16, 1.45), 43, 0.022, 0.03)
SH_WIDE = shot((-2.25, 2.25, -3.05), (-2.20, 1.72, 0.60), 54, 0.014, 0.03)
SH_VEX = shot((-1.10, 1.95, 0.62), (-3.05, 2.06, 0.86), 50, 0.040, 0.02)
SH_BOB2 = shot((-1.72, 2.04, -0.62), (-1.46, 2.16, 1.45), 44, 0.030, 0.02)
SH_VOID = shot((-1.30, 1.72, 0.10), (-5.6, 2.10, 0.42), 54, 0.016, 0.02)
SH_MAR = shot((-1.42, 1.62, 0.16), (-3.3, 1.72, 0.40), 50, 0.020, 0.02)
SH_PLATE = shot((-2.10, 2.30, -3.62), (-2.24, 1.74, 0.0), 56, 0.016, 0.03)
SH_ABYSS = shot((-3.85, 2.15, -0.86), (1.5, 2.08, -0.76), 57, 0.012, 0.04)
SH_BYE = shot((-2.36, 2.04, -0.50), (-0.98, 2.18, 1.50), 42, 0.022, 0.02)
SH_PAT = shot((-2.66, 1.62, -1.66), (-0.5, 1.50, -1.66), 48, 0.030, 0.02)
SH_END0 = shot((4.50, 1.90, -0.42), (-0.2, 1.96, -0.60), 49, 0.0, 0.0)
SH_END = shot((4.25, 1.84, -0.30), (-0.2, 1.92, -0.36), 50, 0.016, 0.02)
CAM = CamPath([(0, 0, SH_HOOK), (T_PEEL + 0.02, T_BUTT + 0.28, SH_SIT), (C2 - 0.20, C2 + 0.02, SH_WHIP), (C2, C2, SH_BOB0), (C2 + 0.01, C2 + 0.26, SH_BOB), (T_WIDE - 0.05, T_WIDE + 0.75, SH_WIDE), (C2C, C2C, SH_VEX), (C2D, C2D, SH_BOB2), (C3, C3, SH_VOID), (T_TURN[0], T_TURN[1] + 0.3, SH_MAR), (C4, C4, SH_PLATE),
               (C5, C5, SH_ABYSS), (C5B, C5B, SH_BYE), (C5C, C5C, SH_PAT), (C6, C6, SH_END0), (C6 + 0.02, C6 + 1.6, SH_END)])
SHAKES = [(0.0, 0.070), (T_BUTT, 0.035), (C3, 0.040), (T_OFF[0], 0.035), (T_SHUT[1], 0.020), (C6, 0.050), (T_LEAP[1], 0.030)]
def cam_at(t):
    sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.34: k = (1 - seg01(t, t0, t0 + 0.34)) ** 1.5; sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.5, amp * math.cos((t - t0) * 60), 0]) * k))
    return sh

# ======================= render =======================
R_F = Renderer(W, H, fog=IW.FOG); R_A = Renderer(W, H, fog=IW.FOG_A); RND = R_F
def off(t): return 0.0 if t < C5 else seg01(t, *T_OFF)
def cast(t):
    """who is in the shot: knight, vex, marrow, barnaby, bob"""
    if t < C2: return True, False, False, False, False
    if t < C2C: return t > T_WIDE - 0.05, True, True, True, True
    if t < C2D: return False, True, True, True, False
    if t < C3: return False, False, False, False, True
    if t < C4: return True, False, True, False, False
    if t < C5: return True, True, True, True, True
    if t < C5B: return True, True, True, True, False
    if t < C5C: return False, False, False, False, True
    if t < C6: return True, False, False, True, False
    return True, True, True, True, False
SHD = (42, 104, 62)
def render3d(t, cam=None):
    sh = cam or cam_at(t); ab = t >= C5; of = off(t); li = lit(t) if t < C5 else [1.0] * 4; st, dy, WR, deep = IW.world(t, front(t), li, shut(t), ab, motes=t < C6)
    L = IW.lights(t, ab, 1 - of, li) + [((sh['cam'][0], sh['cam'][1] + 0.7, sh['cam'][2] - 0.3), (255, 244, 232), 0.34)]; EX = []; k, x, m, b, g = cast(t); KP = XP = MP = BP = GP = None; KQ = XQ = MQ = BQ = GQ = []; ly = [st, dy]
    def sh_(P, rx, rz):
        b_ = P['base']
        if b_[0] < 0.3: EX.extend(shadow(b_[0], b_[2], rx, rz, SHD, y=0.010 if not C4 <= t < C5 or abs(b_[2]) > 0.3 else 0.082))
    if k: q_, X, KP, w_ = knight_faces(t); KQ = q_ + X; ly.append(KQ); WR = WR + w_; sh_(KP, 0.27, 0.22)
    if x: q_, X, XP, w_ = vex_faces(t); XQ = q_ + X; ly.append(XQ); WR = WR + w_; sh_(XP, 0.42, 0.34); L.append((tuple(np.asarray(XP['_chest']) + (V((0.9, 0.7, -0.9)) if not ab else V((1.5, 0.8, -0.3)) if t >= C6 else V((-1.0, 0.8, -0.3)))), (255, 222, 206), 0.42))
    if m: q_, X, MP = marrow_faces(t); MQ = q_ + X; ly.append(MQ); sh_(MP, 0.24, 0.20)
    if b: q_, X, BP = barnaby_faces(t); BQ = q_ + X; ly.append(BQ); sh_(BP, 0.29, 0.23)
    if g: q_, X, GP = bob_faces(t); GQ = q_ + X; ly.append(GQ)
    pa = pouch_at(t, KP, BP)
    if pa is not None: EX += squash(GB.gold_pouch(pa[0], pa[1])) if t < T_PEEL + 0.2 else GB.gold_pouch(pa[0], pa[1], 1.0 if t < C6 else 1.25)
    EX += FX.puff(t, T_BUTT, (-1.25, 0.08, 0.0), 0.5, 9, 0.5, (150, 200, 140), 9)
    for a, c in zip(LAND, IW.PLATES): EX += FX.sparks(t, a, c + V((0, 0.12, -0.2)), 0.35, 7, 0.45, 3, (230, 255, 230), (90, 255, 140))
    if T_STEAL <= t < T_STEAL + 0.5 and pa is not None: EX += FX.sparks(t, T_STEAL, pa[0], 0.45, 9, 0.35, 8, (255, 255, 220), (255, 200, 60))
    EX += FX.puff(t, T_LEAP[0], (-0.05, 0.06, ROW[3]), 0.5, 8, 0.5, (150, 170, 150), 4) + FX.puff(t, T_LEAP[1], IW.ISLES[0] + V((0, 0.05, 0)), 0.45, 9, 0.6, (170, 190, 160), 6)
    if T_MJ <= t: EX += FX.puff(t, T_MJ, (-0.05, 0.06, ROW[2]), 0.4, 7, 0.4, (150, 170, 150), 2)
    ly[1] = ly[1] + EX; fr = Frame3D(R_A if ab else R_F, sh, ly, L, fog=IW.FOG_RANGE_A if ab else IW.FOG_RANGE, ambient=IW.AMBIENT + (0.06 if ab else 0))
    if ab and t < C6: WR = WR + [IW.grid_sky(t, sh['cam'])]
    VE.draw_wires(fr, WR, deep)
    if of < 1: IW.barrier(fr, t, [(0.0, -0.05, 1.55, 0.95), (0.06, -0.25, 1.10, 0.55)], of, 0.13 if sh['cam'][0] > 0 else 0.66, 1.0 if sh['cam'][0] <= 0 else 0.85)
    fr.KP, fr.XP, fr.MP, fr.BP, fr.GP, fr.KQ, fr.XQ, fr.MQ, fr.BQ, fr.GQ = KP, XP, MP, BP, GP, KQ, XQ, MQ, BQ, GQ; return fr

# ======================= 2D =======================
TITLE_B = [BigText([[('NOBODY CROSSES', YELLOW)], [('THE INVISIBLE WALL.', c)]], 0.0, TITLE_T1, 0.115, sc=8, pop=False) for c in (RED_A, RED_B)]
BADGE = Badge('PART 3 ', '/ 10', BADGE_T1)
QUESTION = ChoiceStack('OUT OF BOUNDS UNLOCKED:', ['JUMP INTO THE VOID (PART 4)', "SEARCH BARNABY'S POCKETS"], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=6, sc_opt=5, gap=26, ogap=24, side=10, tight=34, margin=0.04)
class GoldPop:
    """'+15 GOLD' small, rises from the thief's hand"""
    def __init__(self, a, b): self.a, self.b = a, b; w = font.width('+15 GOLD', 6); self.w, self.h = w + 16, 60; im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [font.text(d, '+15 GOLD', 8 + ox, 8 + oy, (40, 20, 0, 255), 6, None) for ox in range(-6, 7, 6) for oy in range(-6, 7, 6)]; font.text(d, '+15 GOLD', 8, 8, (255, 224, 80, 255), 6, None); self.im = np.asarray(im).astype(np.float32)
    def on(self, t): return self.a <= t < self.b
    def at(self, fr, t):
        p = fr.proj(tuple(IW.PLATES[0] + V((0.42, 1.06, -0.25)))); u = seg01(t, self.a, self.b); return None if p is None else (int(p[0] * S - self.w / 2), int(p[1] * S - 20 - 70 * motion.ease_out(u)))
    def box(self, fr, t): x, y = self.at(fr, t); return (x / FW, y / FH, (x + self.w) / FW, (y + self.h) / FH)
    def apply(self, arr, fr, t):
        if not self.on(t) or (c := self.at(fr, t)) is None: return arr
        x, y = c; al = self.im[..., 3:] / 255 * (1 - seg01(t, self.b - 0.2, self.b)); arr[y:y + self.h, x:x + self.w] = arr[y:y + self.h, x:x + self.w] * (1 - al) + self.im[..., :3] * al; return arr
GOLD_P = GoldPop(*GOLD_T)
def own_i(subs):
    """a lone "I" reads as "0" in the WordPop font: it goes with the word after it ("I DON'T"), at the end of a line with the word before it ("BEFORE I -")"""
    if subs is None: return
    wp = [v for v in vars(subs).values() if isinstance(getattr(v, 'items', None), list)] + ([subs] if isinstance(getattr(subs, 'items', None), list) else [])
    for w in wp:
        for i in range(1, len(w.items)):
            a, b = w.items[i - 1], w.items[i]
            if b[1] - b[0] < 0.16 and a[1] - a[0] > 0.35 and abs(a[1] - b[0]) < 0.01: m = (a[0] + b[1]) / 2; w.items[i - 1] = (a[0], m) + tuple(a[2:]); w.items[i] = (m, b[1]) + tuple(b[2:])
    for w in [v for v in vars(subs).values() if isinstance(getattr(v, 'items', None), list)] + ([subs] if isinstance(getattr(subs, 'items', None), list) else []):
        L = [tuple(i) for i in w.items]; out = []; i = 0
        while i < len(L):
            it = L[i]; s = it[2].strip()
            if s in ('-', '') and out: out[-1] = (out[-1][0], it[1]) + out[-1][2:]; i += 1; continue
            if s in ('I', 'I-') and i + 1 < len(L) and L[i + 1][0] - it[1] < 0.30 and L[i + 1][2].strip() != '-' and not any(abs(L[i + 1][0] + 0.03 - b_[1]) < 0.20 and it[0] < b_[1] - 0.25 for b_ in BEATS): n_ = L[i + 1]; out.append((it[0], n_[1], 'I ' + n_[2]) + n_[3:]); i += 2; continue
            if s in ('I', 'I-') and out: a = out[-1]; out[-1] = (a[0], it[1], a[2] + ' I-') + a[3:]; i += 1; continue
            out.append(it); i += 1
        w.items = out
SUBS = voice_subs(SLUG, VOICE, hil=('ow', 'invisible', 'wall', 'forest', 'out', 'bounds', 'four', 'aside', 'behind', 'glowing', 'rocks', 'ribs', 'deleted', 'three', 'trusted', 'open', 'twelve', 'minutes', 'gold', 'pouch', 'later', 'jump', 'fall', 'damage'), line_y={b[0]: 0.81 if b[0] == '06_g_three' else 0.76 for b in BEATS})
own_i(SUBS); clip_at_cuts(SUBS, (C2, C2C, C2D, C3, C4, C5, C5C, C6))
def lit_n(t): return 0 if t < C4 else sum(t >= a for a in LAND) if t < C5 else 4
def draw_decals(arr, fr, t):
    if t < C2 or t >= C6: return arr
    arr = decal(arr, fr, IW.SIGN_Q, IW.sign_tex(lit_n(t)), plane=0.02, kmin=0.9); arr = decal(arr, fr, IW.HEAD_Q, IW.head_tex(), plane=0.02, kmin=0.9)
    return decal(arr, fr, IW.shut_q(shut(t)), IW.shut_tex(), plane=0.02, kmin=0.9) if shut(t) > 0.72 else arr
def grade(arr, t): return 255.0 * np.clip(1.06 * np.clip(arr / 255.0, 0, 1) ** 0.96, 0, 1)
def flash(arr, t):
    for t0, dur, col, k in ((0.0, 0.10, (255, 120, 140), 0.30), (T_OFF[0], 0.10, (255, 200, 240), 0.34)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.28: arr = FX.speed_lines(arr, t, 0.30 * (1 - seg01(t, 0.10, 0.28)), cx=0.5, cy=0.55, col=(255, 236, 220))
    for a, b in ((C2 - 0.17, C2), (C2, C2 + 0.17)):               # the whip-pan smears sideways
        if a <= t < b: n_ = int(150 * (seg01(t, a, b) if b == C2 else 1 - seg01(t, a, b))) // 6; arr = sum(np.roll(arr, 6 * k, 1) for k in range(-n_, n_ + 1, max(1, n_ // 4))) / len(range(-n_, n_ + 1, max(1, n_ // 4))) if n_ > 0 else arr
    return arr
def frame_final(t):
    fr = render3d(t); arr = flash(grade(draw_decals(final_rgb(fr.img), fr, t), t), t); arr = TITLE_B[int(t * 6) % 2 if t > 0.6 else 0].apply(arr, t); arr = BADGE.apply(arr, t); arr = GOLD_P.apply(arr, fr, t); arr = QUESTION.apply(arr, t)
    return SUBS.apply(arr, t) if SUBS is not None else arr
def frame_clean(t, cam=None): fr = render3d(t, cam); return grade(draw_decals(final_rgb(fr.img), fr, t), t)
def thumbnail(out):
    """spoiler-free: the knight flat against the red hexagons (no Bob, no abyss)"""
    return make_thumb(sys.modules[__name__], 0.06, [[('WHO PUT A', (255, 226, 60))], [('WALL HERE?!', (255, 60, 50))]], out, sc=13, y=0.207, cam=shot((1.62, 1.56, -0.42), (-0.30, 1.72, -0.06), 52))
def qa_frame(t):
    fr = render3d(t); boxes = []; heads = []; near = []
    if TITLE_B[0].on(t): boxes.append(('title', TITLE_B[0].box))
    if BADGE.on(t): boxes.append(('part badge', BADGE.box))
    if GOLD_P.on(t): boxes.append(('+15 gold', GOLD_P.box(fr, t)))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    for nm, P, r in (('knight', fr.KP, 0.18), ('barnaby', fr.BP, 0.16), ('marrow', fr.MP, 0.17), ('lord vex', fr.XP, 0.24), ('bob', fr.GP, 0.15)):
        if P is not None: heads.append((nm, head_c(P), r))
    if fr.XP is not None: heads.append(('horn', fr.XP['_horn'], 0.02))
    if C4 <= t < C5:                                              # the checkpoint board must stay clear of every head
        pr = [fr.proj(c) for c in IW.SIGN_Q]
        if all(pr): boxes.append(('checkpoint board', (min(p[0] for p in pr) / W, min(p[1] for p in pr) / H, max(p[0] for p in pr) / W, max(p[1] for p in pr) / H)))
    for nm, Q in (('knight', fr.KQ), ('barnaby', fr.BQ), ('marrow', fr.MQ), ('lord vex', fr.XQ), ('bob', fr.GQ)): near += [(nm, Q)] if Q else []
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
_FN = dict(knight=(knight_faces, 0), vex=(vex_faces, 1), marrow=(marrow_faces, 2), barnaby=(barnaby_faces, 3), bob=(bob_faces, 4))
def JUMP_ACTORS(): return {n: (lambda t, f=f, i=i: f(t)[2] if cast(t)[i] else None) for n, (f, i) in _FN.items()}
JUMP_ALLOW = [(c - 0.05, c + 0.05) for c in CUTS] + [(T_PEEL - 0.05, T_BUTT + 0.10), (T_LEAP[0] - 0.05, T_LEAP[1] + 0.05), (T_MJ - 0.05, T_MJ + 0.35)]

# ======================= sound =======================
def wind(m, pts, v, lo, hi, seed, buf='fx'):
    """wind = noise through a 2nd-order Butterworth band-pass twice (smooth, below 900 Hz), slow gusts; pts = [(t, level), ...]"""
    so = butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'); x = sosfiltfilt(so, sosfiltfilt(so, m.noise(m.n / SR + 0.1, seed)[:m.n])); x = x / (x.std() * 3.2); g = np.interp(m.t, [p[0] for p in pts], [p[1] for p in pts]); m.put(buf, np.clip(x, -1.2, 1.2) * g * (0.70 + 0.30 * np.sin(2 * np.pi * 0.23 * m.t + seed) * np.sin(2 * np.pi * 0.11 * m.t)), 0.0, v)
def hum(m, a, b, v, f0=110.0, fall=False):
    """the barrier: a clean detuned hum (sines only), low-passed at 700 Hz; fall = it dies like a generator"""
    s_ = m.T(b - a); d = b - a; f = f0 * (1 - 0.86 * (s_ / d) ** 0.8) if fall else f0 * np.ones_like(s_); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(g * np.sin(r * ph + p) for r, g, p in ((1, 1, 0), (1.006, .8, 1), (2, .6, .5), (3.01, .35, 2), (5.02, .16, .3))); x = sosfiltfilt(butter(2, 700, 'low', fs=SR, output='sos'), x) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * s_)); m.put('fx', x * np.minimum(1, s_ / 0.05) * np.minimum(1, (d - s_) / 0.08), a, v)
def rattle(m, t0, n, dt, v, seed=0):
    for k in range(n): wood(m, t0 + k * dt * (1 + 0.25 * hsh(k, seed)), v * (0.6 + 0.4 * hsh(k, seed + 1)), 620 + 380 * hsh(k, seed + 2), 0.05)
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def zap(m, t0, d, v, f0=62):
    """retro forcefield BZZT: a gritty low square pair with a fast tremolo, falling, low-passed at 2.6 kHz (no noise)"""
    s_ = m.T(d); f = 440 * 2 ** ((f0 - 69) / 12) * (1 - 0.45 * s_ / d); ph = np.cumsum(f) / SR; x = np.sign(np.sin(2 * np.pi * ph)) + 0.7 * np.sign(np.sin(2 * np.pi * 1.013 * ph * 2)); x *= 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 47 * s_)); m.put('fx', sosfiltfilt(butter(2, 2600, 'low', fs=SR, output='sos'), x) * np.exp(-s_ * 5.5) * np.minimum(1, s_ / 0.002) * np.minimum(1, (d - s_) / 0.03), t0, v)
def slurp(m, t0, v):
    """a casual coffee slurp: rising wet little bubbles (sine chirps), no hiss"""
    for k in range(9): d = 0.035; s_ = m.T(d); f = 420 + 75 * k + 160 * s_ / d; m.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s_ / d) ** 2, t0 + 0.036 * k, v * (0.5 + 0.5 * hsh(k, 5)) * (0.6 + 0.05 * k))
def build_sting(path):
    """0.0 s: BZZZT-BONK (not ducked)"""
    m = SMix(1.1, (), seed=11); zap(m, 0.0, 0.50, 0.34, 57); m.thud(0.0, 96, 0.60, 0.34, 901); wood(m, 0.0, 0.40, 230, 0.16); m.clank(0.010, 0.40, 902, 0.9); m.clank(0.09, 0.16, 903, 1.5); return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.10)
def build_audio(path):
    m = SMix(DUR, (), seed=7)
    wind(m, [(0, 0.55), (C2, 0.5), (C3 - 0.05, 0.5), (C3 + 0.5, 0.25), (C4, 0.4), (C5, 0.3), (C5 + 0.5, 0.8), (C6, 0.6), (DUR, 0.5)], 0.105, 140, 620, 51); hum(m, 0.25, C2, 0.030); hum(m, C2, C2C, 0.022); hum(m, C4, C5 + 0.02, 0.026); hum(m, C5 + 0.02, T_OFF[1] + 0.05, 0.130, 220, True)
    m.clank(T_BUTT, 0.20, 21, 1.1); m.thud(T_BUTT, 84, 0.26, 0.3, 22); [m.clank(T_BUTT + d, v, 23 + k, kk) for k, (d, v, kk) in enumerate(((0.10, 0.10, 1.5), (0.21, 0.07, 0.8), (0.34, 0.045, 1.3)))]; m.whoosh(T_PEEL, 0.34, 0.08, 27, 240, 1400)                    # 01
    for k, tt in enumerate(np.arange(1.0, C2 - 0.2, 0.26)): pluck(m, tt, (52, 59, 64, 55, 62, 67)[k % 6], 0.120, 0.34)
    m.whoosh(C2 - 0.19, 0.36, 0.14, 30, 260, 1550); slurp(m, T_SIP + 0.04, 0.080); wood(m, T_MUG, 0.15, 340, 0.07); m.clink(T_MUG + 0.01, 0.030, 31, 1500); [wood(m, a + 0.03, 0.13, 520, 0.05) for a in T_TAP]                                          # 02 elevator music
    for k, tt in enumerate(np.arange(S2 + 0.2, C2C - 0.1, 0.30)): pluck(m, tt, (48, 60, 64, 55, 62, 65, 50, 57)[k % 8], 0.120, 0.36)
    for k in range(4): m.thud(T_WIDE + 0.1 + 0.34 * k, 70, 0.07, 0.2, 35 + k)
    for k, tt in enumerate((C2C + 0.02, C2C + 0.62)): m.thud(tt, 60, 0.15, 0.4, 40 + k)
    boom(m, C3, 0.22, 51); surge(m, C3 - 0.02, 0.9, 0.11, 40, 62); drone(m, C3, C4 + 0.1, 0.058, 46, 0.2)                                                                                                                                    # 03 the pines go silent one by one
    for k, (d, f) in enumerate(((0.10, 330), (0.42, 280), (0.80, 250), (1.25, 220))): m.creak(C3 + d, 0.34, 0.055 * (1 - 0.18 * k), f, 52 + k); eaten(m, C3 + d + 0.30, 0.020)
    rattle(m, T_TURN[0], 6, 0.045, 0.11, 60); rattle(m, word_t('05_m_rocks', 'ribs', S5 + 2.1), 4, 0.05, 0.08, 61)
    for k, a in enumerate(LAND): n_ = (64, 68, 71, 76)[k]; chime(m, a, n_, 0.130, 0.6); m.tone(a, n_ + 12, 0.16, 0.040, 'sq', duty=0.25, dec=7, buf='ui'); m.thud(a, 78, 0.12, 0.2, 70 + k)                                                       # 04
    for k, tt in enumerate(np.arange(LAND[3] + 0.5, C5 - 0.15, 0.32)): pluck(m, tt, (52, 64, 56, 68, 59, 71, 56, 64)[k % 8], 0.095, 0.34)
    for k in range(3): m.tick(T_REACH + 0.05 + 0.17 * k, 0.018, 900)
    m.put('fx', sfx.coin(75), T_STEAL + 0.02, 0.055); m.clink(T_STEAL + 0.12, 0.030, 76, 2400)
    m.thud(T_OFF[0], 58, 0.30, 0.6, 80); m.clank(T_OFF[0] + 0.02, 0.14, 81, 0.6); drone(m, C5 + 0.5, C6, 0.060, 41, 0.8, 0.6)                                                                                                             # 05 awe
    for k, (n_, d) in enumerate(((57, 0.30), (64, 0.62), (69, 0.94), (72, 1.26), (76, 1.58))): chime(m, C5 + 0.35 + d, n_, 0.040, 1.6)
    for k in range(7): wood(m, T_SHUT[0] + 0.045 * k, 0.085, 420 - 16 * k, 0.05)
    m.clank(T_SHUT[1] - 0.02, 0.20, 90, 0.8); wood(m, T_SHUT[1] - 0.02, 0.16, 210, 0.12); [wood(m, C5C + 0.08 + 0.15 * k, 0.07, 260, 0.06) for k in range(3)]
    boom(m, C6, 0.24, 100); surge(m, C6, 1.2, 0.12, 40, 74); drone(m, C6, DUR, 0.058, 46, 0.15); m.menu_tick(Q_T0 + 0.02, 0.10)                                                                                                            # 06
    m.whoosh(T_LEAP[0] - 0.04, 0.42, 0.13, 101, 220, 1400); m.thud(T_LEAP[1], 60, 0.20, 0.40, 102); m.clank(T_LEAP[1] + 0.02, 0.10, 103, 0.7); m.whoosh(T_MJ - 0.04, 0.40, 0.09, 104, 280, 1500); [rattle(m, T_MJ + 0.10 + 0.42 * k, 4, 0.05, 0.065, 105 + k) for k in range(4)]
    for k, tt in enumerate(np.arange(C6 + 0.4, DUR - 0.12, 0.40)): m.thud(tt, 70, 0.065, 0.18, 120 + k)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 've3', SLUG)
