"""INN SLEEP CURE (inn_sleep_cure, 29 Dec 2026; story + structure by Gemini, pasted by Enes).
Title: Why does sleeping at an inn cure everything in RPGs? NO narrator: the KNIGHT and GOBLIN BOB talk (tools/tts/isc.py, the cast of
unpicked_loot_story). Set: scenes/cozy_timber_inn (NEW). Props: assets/inn_bed, fire_extinguisher, giant_pliers (NEW).
Visual joke without sound: a burning knight with four arrows in his back dives into a tiny inn bed and sleeps; at night the goblins pull the
arrows out, pour antidote in and tape him up; he wakes up spotless, thanks the bed, and is back on fire four seconds later.
Baits (CLAUDE.md s.9): Bob says "three arrows" (four stick out), "twelve thousand" (the log says 14,000); the pause-and-read night-shift log
(PROFIT: -13,990 GOLD); the 3-row blue choice box; the jab at players who nap instead of paying a healer.
    python examples/inn_sleep_cure.py timings | TEST=0,3.2,12 python examples/inn_sleep_cure.py | PART=qa python examples/inn_sleep_cure.py
    bash tools/short_final_runner.sh inn_sleep_cure isc"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.cozy_timber_inn as CI
from scenes import kit as SKIT
from assets.inn_bed import Bed, nightstand, STAND_TOP, TOP, W2, L2
from assets.fire_extinguisher import extinguisher, foam_jet, foam_puffs, foam_blobs
from assets.giant_pliers import (pliers, arrow, arrow_head, antidote, pour_stream, tape_roll, medic_cap, soot_faces, bandages, zzz, bubbles, licks, TIN)
from nightkit.engine import refresh
from nightkit import sfx, fx as FX
import soundfile as _sf

# ---- fast 3-vector cross product (from uls_common: frames bit-identical, SLOWCROSS=1 switches it off)
_cross = np.cross
def _fast_cross(a, b, *k, **kw):
    if not k and not kw and os.environ.get('SLOWCROSS') is None:
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape == (3,) and b_.shape == (3,):
            t_ = np.result_type(a_, b_); x, y, z = a_.tolist(); u, v, w = b_.tolist()
            if t_ == np.float64 or t_.kind in 'iu': return np.array([y * w - z * v, z * u - x * w, x * v - y * u], t_)
    return _cross(a, b, *k, **kw)
np.cross = _fast_cross

SLUG = 'inn_sleep_cure'; TITLE = 'Why does sleeping at an inn cure everything in RPGs?'
BEATS = [('01_k_bed', 0.08, 2.8, 'frame 0: burning, 4 arrows, mid belly-flop onto the tiny bed; coins in the air', ''),
         ('02_b_fire', 3.2, 7.9, 'Bob kicks the door open, fire extinguisher', ''),
         ('03_k_nap', 8.4, 12.3, 'he pulls the quilt over helmet and arrows, thumbs-up', ''),
         ('04_b_surgery', 14.0, 18.7, '6 HOURS LATER: pit-crew surgery, the night shift log', ''),
         ('05_k_morning', 20.0, 22.9, 'golden morning, spotless, struts out', ''),
         ('06_b_raise', 24.3, 27.4, 'Bob wrecked at the wall', ''),
         ('07_b_four', 28.1, 29.7, 'BAM: he is back, on fire, 4 arrows (-> frame 0); choice box', '')]
def _anchors():
    """gaps between the lines (s): the 6-hours beat, the full-heal jingle and the walk out need room; the brief's total is 29.8-30.2 s"""
    rp = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json')
    if not os.path.exists(rp): return {}
    cl = json.load(open(rp, encoding='utf-8'))['clips']; S = [c['dur'] - 2 * c.get('pad', 0.08) for c in cl]; t = 0.08; out = {}
    for b, d, g in zip(BEATS[1:], S, (0.50, 0.46, 1.66, 1.40, 1.50, 0)): t += d + g; out[b[0]] = t
    return out
VOICE, DUR = place_voice_tight(SLUG, _anchors(), gap=0.40, lead=0.08, last_gap=0.72, end_air=0.12, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - KNIGHT + GOBLIN BOB (synthetic cast, tools/tts/isc.py)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}
S1, S2, S3, S4, S5, S6, S7 = (S_[b[0]] for b in BEATS); E1, E2, E3, E4, E5, E6, E7 = (E_[b[0]] for b in BEATS)

# ======================= speech envelopes =======================
def _env():
    out = {'k': np.zeros(int(DUR * 100) + 40), 'b': np.zeros(int(DUR * 100) + 40)}
    if not VOICE: return out
    rp = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json'), encoding='utf-8'))
    for c, p in zip(rp['clips'], VOICE):
        y, sr = _sf.read(os.path.join(ROOT, 'projects', SLUG, c['clip'].replace(chr(92), '/'))); y = y if y.ndim == 1 else y.mean(1)
        w = sr // 100; e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]); e = np.convolve(e / (e.max() + 1e-9), np.ones(4) / 4, 'same')
        i0 = max(0, int(round(p[1] * 100))); who = 'k' if '_k_' in p[0] else 'b'; n = min(len(e), len(out[who]) - i0); out[who][i0:i0 + n] = np.maximum(out[who][i0:i0 + n], e[:n])
    return out
ENV = _env()
def talk(who, t): i = int(t * 100); a = ENV[who]; return float(a[i]) if 0 <= i < len(a) else 0.0

# ======================= beats =======================
T_LAND = 0.42
T_KICK = S2 - 0.36                                               # the door bursts open
T_SPR0 = T_KICK + 0.56; T_SPR1 = word_t('02_b_fire', 'three', S2 + 1.9) - 0.30   # the extinguisher
T_THREE = T_SPR1 + 0.12
T_HEAL = word_t('02_b_fire', 'healer', S2 + 4.1) - 0.45
T_NAP = word_t('03_k_nap', 'inn', S3 + 2.0) - 0.15
Q_GO = (T_NAP - 0.75, T_NAP + 0.05)                              # the quilt goes over him
T_THUMB = word_t('03_k_nap', 'everything', S3 + 2.8) - 0.12
T_CUT4 = E3 + 0.22                                               # hard cut: 6 HOURS LATER
OV6 = (T_CUT4, T_CUT4 + 0.74)
POPS = [S4 + 0.55, S4 + 1.62, S4 + 2.72, S4 + 3.86]              # the four arrows
TAPES = [S4 + 1.0, S4 + 2.2, S4 + 3.35]
POUR = (S4 + 0.75, S4 + 3.3)
T_CUT5 = E4 + 0.20                                               # morning
T_POP = T_CUT5 + 0.16
T_HOP = word_t('05_k_morning', 'good', S5 + 1.5) - 0.24
T_LAND5 = T_HOP + 0.36
T_OUT = E5 + 0.84                                                # through the door
T_SHUT = T_OUT + 0.22
T_PAN = E5 + 0.86
T_DROP = E6 + 0.02                                               # the pliers fall
T_BAM = S7 - 0.52
Q_T0 = T_BAM + 0.10
HOOK1 = T_KICK - 0.02
HP = (T_CUT5 + 0.14, T_CUT5 + 1.75)
POPUPS = [('HP HUD', 0.0, HOOK1), ('6 hours later', *OV6), ('full HP', *HP), ('closing question', Q_T0, DUR)]

# ======================= the bed + the knight's rigid frame =======================
YB = PI - 0.80; BED = Bed((0.25, 0.15), YB); BH_ = BED.R @ np.array([0, 0, 1.0]); NEAR = BED.R @ np.array([1.0, 0, 0])
STAND_C = BED.o + BH_ * 0.50 - NEAR * 0.74
C0 = np.array([0.0, 0.99, 0.0]); REST_Y = TOP + 0.085; V_REST = -0.17
def on_bed(v, y, s=0.0): p = BED.o + BH_ * v + NEAR * s; return np.array([p[0], y, p[2]])
FL5 = (-0.62, -0.62)
W5 = Walker([(T_LAND5 + 0.10, FL5), (T_OUT, (-2.05, 2.55)), (T_OUT + 0.8, (-2.05, 3.75))], 0.34, yaw0=2.95)
W7 = Walker([(T_BAM + 0.02, (-2.05, 3.45)), (T_BAM + 0.52, (-1.98, 2.25)), (DUR - 0.16, (-0.80, 1.17)), (DUR + 0.1, (-0.50, 0.88))], 0.30, yaw0=PI)
def yaw5(t): return 2.95 + (2 * PI - 0.42 - 2.95) * sm(seg01(t, T_HOP - 0.16, T_LAND5 + 1.0))     # one smooth turn through the hop and the first steps
def present(t): return t < T_SHUT + 0.1 or t >= T_BAM
def lying(t): return t < T_POP
def xf(t):
    """the rigid frame of the body: world = M @ (p - C0) + org (p = body-local, solved at the origin); + (walk phase, weight)"""
    if t < T_LAND:
        tau = t + 0.0; u = seg01(t, -0.2, T_LAND); v = lerp(-0.92, V_REST, (t + 0.2) / (T_LAND + 0.2)); y0 = 1.30; vy = (REST_Y - y0 + 4.9 * T_LAND ** 2) / T_LAND
        return hd.Ry(YB) @ hd.Rx(lerp(0.80, PI / 2 + 0.03, sm(u))), on_bed(v, y0 + vy * tau - 4.9 * tau * tau), None, 0.0
    if t < T_POP:
        d = t - T_LAND; y = REST_Y + 0.16 * abs(math.sin(PI * min(1.0, d / 0.30))) * (d < 0.30) + 0.05 * abs(math.sin(PI * min(1.0, max(0.0, d - 0.30) / 0.2))) * (0.30 <= d < 0.5)
        ph = PI / 2 + 0.03 - 0.10 * math.sin(PI * seg01(t, T_LAND, T_LAND + 0.30)); br = 0.006 * math.sin(2 * PI * t / 2.1)
        jolt = sum(0.045 * math.exp(-(t - p) * 7) * math.sin((t - p) * 26) for p in POPS if p <= t < p + 0.7) if t > T_CUT4 else 0.0
        return hd.Ry(YB) @ hd.Rx(ph), on_bed(V_REST, y + br + max(0.0, jolt)), None, 0.0
    if t < T_HOP + 0.36:
        a = seg01(t, T_POP, T_POP + 0.36); ph = (PI / 2 + 0.03) * (1 - motion.ease_out(a)); stand = TOP + 0.965; y = lerp(REST_Y, stand, sm(a)) + 0.30 * math.sin(PI * a)
        yaw = lerp(YB, 2.95, sm(seg01(t, T_POP + 0.1, T_POP + 0.6))) if t < T_HOP - 0.16 else yaw5(t); p = on_bed(lerp(V_REST, 0.0, a), y)
        d = t - T_POP - 0.36
        if 0 <= d < 0.3: p[1] += 0.05 * math.sin(PI * d / 0.3)
        if t >= T_HOP:
            u = (t - T_HOP) / 0.36; yaw = yaw5(t); q = np.array([FL5[0], 0.99, FL5[1]]); p = p + (q - p) * u; p[1] = lerp(stand, 0.99, u) + 0.95 * u * (1 - u)
        return hd.Ry(yaw) @ hd.Rx(ph), p, None, 0.0
    if t < T_BAM:
        b, yaw, ph, ww = W5.state(t); return hd.Ry(yaw5(t)), np.array(b, float) + C0, ph, ww
    b, yaw, ph, ww = W7.state(t); d = t - T_BAM; sway = 0.10 * math.sin(d * 7.5); lp = seg01(t, DUR - 0.18, DUR + 0.02)
    o = np.array(b, float) + C0 + hd.Ry(yaw) @ np.array([sway, 0, 0]); o[1] += 0.30 * sm(lp); return hd.Ry(yaw) @ hd.Rz(-0.10 * math.sin(d * 7.5 + 0.6)) @ hd.Rx(0.10 + 0.55 * sm(lp)), o, ph, ww * (1 - lp)

A_ = body.arm; mir = body.mirror
PRONE_F = dict(rf=(0.13, 0.03, -0.05), lf=(-0.13, 0.05, -0.05), rkpole=(0.2, 0, 1.0), lkpole=(-0.2, 0, 1.0))
FACE_CAM = (1.02, -0.05, 0.0)
SLEEPY = ('proud', dict(eyesR=0.30, eyesL=0.30)); SHUT = ('neutral', dict(eyesR=0.0, eyesL=0.0, smR=0.5, smL=0.5, cheekR=0.4, cheekL=0.4))
SNORE = ('neutral', dict(eyesR=0.0, eyesL=0.0, open=0.34, round=0.7, smR=0.2, smL=0.2))
HANG = A_(0.47, -0.02, 0.30, palm=(-1, 0, 0), pole=(0.6, 0.2, -1.0), fingers='relaxed')
UP_L = mir(A_(0.30, 0.34, 0.02, palm=(0, 0, 1), pole=(1, -0.2, -0.3), fingers='relaxed'))
K_DIVE = dict(r=A_(0.46, 0.22, 0.02, palm=(0, 0, 1), pole=(1, -0.3, -0.6), fingers='spread'), l=mir(A_(0.36, 0.38, 0.10, palm=(0, 0, 1), pole=(1, -0.3, -0.6), fingers='open')), lean=-0.10, head=(0.80, -0.22, 0.0), face=('laughing', dict(eyesR=0.35, eyesL=0.35)),
              rf=(0.24, 0.10, -0.22), lf=(-0.20, 0.24, -0.34), rkpole=(0.4, 0, 1.0), lkpole=(-0.4, 0, 1.0))
K_FLOP = dict(PRONE_F, r=A_(0.50, 0.12, -0.08, palm=(0, 0, 1), pole=(0.6, 0.2, -1.0), fingers='spread'), l=UP_L, head=FACE_CAM, face=SHUT, rf=(0.14, 0.28, -0.36), lf=(-0.14, 0.20, -0.28))
K_REST = dict(PRONE_F, r=HANG, l=UP_L, head=FACE_CAM, face=SLEEPY)
K_FULL = dict(K_REST, r=A_(0.52, 0.10, -0.24, palm=(0, 1, 0), pole=(0.4, -1.0, 0.3), fingers='point'), osc=[('rhc', 1, 0.05, 2.6)])     # 'wake me up at full health': a lazy finger
K_SNORE = dict(K_REST, face=SNORE, osc=[('head', 2, 0.03, 0.5)])
K_WET = dict(K_SNORE, osc=[('rhc', 1, 0.018, 3.1), ('lf', 2, 0.02, 2.3)])
K_NAP = dict(K_REST, face=('smug', dict(eyesR=0.0, eyesL=0.0)))
K_GRAB = dict(K_NAP, l=mir(A_(0.44, 0.20, -0.06, palm=(0, 0, 1), pole=(1, -0.2, -0.6), fingers='fist')))
K_OVER = dict(K_NAP, l=mir(A_(0.14, 0.40, -0.22, palm=(0, 0, 1), pole=(1, 0.4, -0.9), fingers='fist')))
K_THUMB = dict(K_NAP, r=A_(0.60, 0.03, -0.24, palm=(0, 1, 0), pole=(0.1, -1.0, 0.3), fingers='thumbs_up'), osc=[('rhc', 2, 0.03, 2.4)])
STANCE = dict(rf=(0.15, 0.075, 0.03), lf=(-0.15, 0.075, 0.01))
K_WAKE = dict(STANCE, r=A_(0.30, 0.50, 0.06, palm=(-1, 0, 0), pole=(1, 0.0, -0.5), fingers='spread'), l=mir(A_(0.30, 0.50, 0.06, palm=(-1, 0, 0), pole=(1, 0.0, -0.5), fingers='spread')), lean=-0.10, head=(0.0, -0.18, 0.0), face='laughing')
K_STRETCH = dict(STANCE, r=A_(0.20, 0.62, -0.02, palm=(0, 0, 1), pole=(1, 0.0, -0.4), fingers='fist'), l=mir(A_(0.34, 0.40, -0.06, palm=(0, 0, 1), pole=(1, -0.2, -0.4), fingers='fist')), lean=-0.16, side=0.14, head=(0.10, -0.22, -0.10), face=('proud', dict(eyesR=0.35, eyesL=0.35)), osc=[('side', None, 0.05, 1.1)])
K_HIPS = dict(body.GESTURES['proud'], **STANCE)
K_HOP = dict(STANCE, r=A_(0.36, 0.10, 0.10, fingers='open'), l=mir(A_(0.36, 0.10, 0.10, fingers='open')), lean=0.12, face='laughing', rf=(0.15, 0.16, 0.10), lf=(-0.15, 0.24, -0.08))
K_STRUT = dict(r=body.REST, l=mir(body.REST), lean=-0.05, head=(0.0, -0.12, 0.0), face='proud')
K_BYE = dict(r=A_(0.36, 0.42, 0.02, palm=(0, 0, -1), pole=(1, -0.6, 0), fingers='wave'), l=mir(body.REST), lean=-0.04, twist=0.55, head=(1.0, -0.06, 0.06), face='laughing', osc=[('rwrist', 1, 0.36, 2.6)])
K_RUN = dict(r=A_(0.40, 0.24, 0.20, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread'), l=mir(A_(0.40, 0.10, 0.24, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread')), lean=0.10, head=(0.30, -0.10, 0.08), face=('laughing', dict(eyesR=0.35, eyesL=0.35)),
             osc=[('rhc', 1, 0.05, 2.7), ('lhc', 1, 0.05, 2.3), ('head', 2, 0.06, 1.6)])
K_TOSS = dict(K_RUN, l=mir(A_(0.24, 0.30, 0.44, palm=(0, 1, 0.3), pole=(1, -0.8, -0.3), fingers='open')))
KPERF = body.Performer(KS, [(-5.0, K_DIVE), (T_LAND - 0.10, K_FLOP, dict(blend=0.16)), (T_LAND + 0.30, K_REST, dict(blend=0.35)), (word_t('01_k_bed', 'wake', 1.66) - 0.22, K_FULL, dict(blend=0.45)), (E1 - 0.12, K_SNORE, dict(blend=0.5)), (T_SPR0 + 0.25, K_WET, dict(blend=0.4)),
                            (S3 - 0.08, K_NAP, dict(blend=0.3)), (Q_GO[0] - 0.38, K_GRAB, dict(blend=0.34)), (Q_GO[0], K_OVER, dict(blend=0.62)), (T_THUMB - 0.30, K_THUMB, dict(blend=0.42)), (E3 + 0.02, K_THUMB, dict(blend=0.2)),
                            (T_CUT4 - 0.001, K_SNORE, dict(blend=0.02)), (T_POP - 0.02, K_WAKE, dict(blend=0.34)), (S5 - 0.05, K_STRETCH, dict(blend=0.40)), (T_HOP - 0.12, K_HOP, dict(blend=0.42)),
                            (T_LAND5 - 0.05, K_STRUT, dict(blend=0.65)), (word_t('05_k_morning', 'see', S5 + 2.1) - 0.42, K_BYE, dict(blend=0.95)), (E5 + 0.04, K_STRUT, dict(blend=1.05)),
                            (T_BAM - 0.05, K_RUN, dict(blend=0.05)), (T_BAM + 0.62, K_TOSS, dict(blend=0.24)), (T_BAM + 1.05, K_RUN, dict(blend=0.3)), (DUR - 0.22, K_DIVE, dict(blend=0.25))], seed=61)
def is_blue(q): r, g, b = q['col']; return b > r + 25 and b > g + 10
def kpose(t):
    _, _, ph, ww = xf(t)
    P = KPERF.at(t, talk=talk('k', t)) if ph is None else KPERF.at(t, talk=talk('k', t), walk=ph, stride=0.34 if t < T_BAM else 0.30, walk_w=ww)
    P['base'] = (0.0, 0.0, 0.0); P['yaw'] = 0.0
    if lying(t):
        P['cape_sway'] = 0.0; P['cape_side'] = 0.0; dn = (0.12, -1.0, 0.30); P['rfdir'] = dn; P['lfdir'] = (-0.12, -1.0, 0.30)
    return P
def _cape_prone(Q, t):
    """lying on his belly: the cape lies on his back and droops over his sides (no stiff bell); it flutters up during the dive"""
    w = sm(seg01(t, T_LAND - 0.12, T_LAND + 0.18)); air = 1 - w
    for q in Q:
        if not is_blue(q) or np.mean([p[1] for p in q['p']]) > 1.50: continue
        P3 = np.array(q['p'], float)
        for p in P3:
            side = max(0.0, abs(p[0]) - 0.17); z_lie = -0.135 - 0.02 * math.sin(11 * p[0] + 6 * p[1]) + 1.05 * side; dn = max(0.0, 1.30 - p[1])
            z_air = min(p[2], -0.14) - 0.30 * dn * (0.75 + 0.25 * math.sin(t * 31 + 5 * p[1] + 4 * p[0])); p[2] = lerp(z_lie, z_air, air)
            p[0] = lerp(math.copysign(min(abs(p[0]), 0.30), p[0]), p[0], air)
        q['p'] = [tuple(v) for v in P3]; refresh(q)
    return Q
PKEYS = ('_head', '_chest', '_neck', '_pel', '_waist', '_rwrist', '_lwrist', '_rel', '_lel', '_rsh', '_lsh', '_rknee', '_lknee', '_rankle', '_lankle')
AR = [((0.09, 0.05, -0.095), (0.42, 0.34, -1.0)), ((-0.08, 0.02, -0.095), (-0.50, 0.30, -1.0)), ((0.03, -0.15, -0.09), (0.10, -0.12, -1.0)), ((-0.05, -0.37, -0.09), (-0.22, -0.50, -1.0))]   # chest frame: 4 arrows
AR7 = [((0.13, 0.05, -0.08), (0.80, 0.62, -0.55)), ((-0.13, 0.04, -0.08), (-0.86, 0.50, -0.55)), ((0.13, -0.20, -0.07), (0.95, 0.02, -0.45)), ((-0.12, -0.24, -0.07), (-0.95, -0.12, -0.45))]     # act 7, seen from the front: they fan out past his sides
AR_L = 0.52
def arrows_in(t):
    if T_CUT4 <= t < T_POP: return [k for k in range(4) if t < POPS[k]]
    return [] if T_POP <= t < T_BAM else [0, 1, 2, 3]
def _back_z(Vb, x, y, r=0.06):
    d = np.hypot(Vb[:, 0] - x, Vb[:, 1] - y); m = d < r; return float(Vb[m, 2].min()) if m.any() else -0.11
_KC = {}
def knight_faces(t):
    """-> dict(body, arrows, extra), solved pose with world joints"""
    key = round(t, 5)
    if key in _KC: return _KC[key]
    P = kpose(t); K = knight_q(P); c, R = P['_chest'], P['_RW']; M, org, _, _ = xf(t); lie = lying(t)
    if lie: K = _cape_prone(K, t)
    surg = T_CUT4 <= t < T_POP
    if surg: K = [q for q in K if not is_blue(q) or np.mean([p[1] for p in q['p']]) > 1.50]                  # the cape hangs on the coat peg
    EX = []
    for k in arrows_in(t): p, d = (AR7 if t >= T_BAM else AR)[k]; EX += arrow(c + R @ V(p), R @ V(d), AR_L, burn=0.0 if t > T_BAM else 0.5 * seg01(t, 1.0, 3.0))
    if surg:                                                                                                 # silver tape on the back plate
        Vb = (np.array([p for q in K for p in q['p']]) - c) @ R; Vb = Vb[(Vb[:, 1] < 0.12) & (Vb[:, 1] > -0.5) & (np.abs(Vb[:, 0]) < 0.24)]
        for k, tt in enumerate(TAPES):
            if t < tt: continue
            y0, tl = ((-0.06, 0.55), (-0.13, -0.6), (-0.27, 0.12))[k]; xs = np.linspace(-0.13, 0.13, 7) * seg01(t, tt, tt + 0.08); ps = [(x, y0 + tl * x) for x in xs]; ps = [V((x, y, _back_z(Vb, x, y) - 0.012)) for x, y in ps]
            for a, b in zip(ps, ps[1:]):
                if np.linalg.norm(b - a) < 1e-4: continue
                up = V((0, 0.034, 0)); f = hd.face([c + R @ (a - up), c + R @ (b - up), c + R @ (b + up), c + R @ (a + up)], TIN if k % 2 else (214, 218, 226))
                if f: f['wind'] = None; f['mat'] = 'metal'; EX.append(f)
    for Q in (K, EX):
        for q in Q: q['p'] = [tuple(M @ (np.asarray(p, float) - C0) + org) for p in q['p']]; q['n'] = M @ np.asarray(q['n'], float); q['c'] = M @ (np.asarray(q['c'], float) - C0) + org
    for k in PKEYS:
        if k in P: P[k] = M @ (np.asarray(P[k], float) - C0) + org
    P['_RW'] = M @ R; P['_RH'] = M @ P['_RH']; P['_M'] = M; P['_org'] = org
    if len(_KC) > 6: _KC.clear()
    _KC[key] = (K, EX, P); return _KC[key]
def bp_w(P, p): return P['_M'] @ (V(p) - C0) + P['_org']           # body-local point -> world
def verts(Q): return np.array([p for q in Q for p in q['p']], float).reshape(-1, 3)

# ---- fire, poison, smoke on him
FLAME_AT = [(0.02, 1.36, -0.15), (-0.20, 1.20, -0.10), (0.18, 1.12, -0.10), (0.0, 0.92, -0.16), (0.12, 0.58, -0.08), (-0.13, 0.36, -0.08)]
def burn(t, i):
    if t >= T_BAM: return 1.0
    if t >= T_CUT4: return 0.0
    return 1.0 - sm(seg01(t, T_SPR0 + 0.30 + 0.20 * i, T_SPR0 + 0.72 + 0.20 * i))
def knight_fire(t, P):
    Q = []
    for i, p in enumerate(FLAME_AT):
        k = burn(t, i); w = bp_w(P, p)
        if k > 0.02: Q += licks(t, w - V((0, 0.05, 0)), cam_at(t)['cam'], w=0.30, k=k, n=4, h=0.34 + 0.08 * (i % 2), seed=20 + 5 * i)
    if t >= T_BAM:
        for i, (p, ww, hh) in enumerate((((0.25, 1.38, 0.02), 0.14, 0.24), ((-0.25, 1.38, 0.02), 0.14, 0.24), ((0.20, 0.98, 0.10), 0.16, 0.30), ((-0.20, 0.92, 0.10), 0.16, 0.30), ((0.12, 0.52, 0.13), 0.16, 0.30), ((-0.13, 0.40, 0.13), 0.16, 0.28), ((0.0, 1.80, -0.06), 0.14, 0.22))): Q += licks(t, bp_w(P, p), cam_at(t)['cam'], w=ww, k=1.0, n=3, h=hh, seed=60 + 5 * i)
    if burn(t, 5) > 0.3: Q += FX.embers(t, bp_w(P, (0, 1.0, -0.2)), box=(0.9, 1.1, 0.7), n=12, period=1.3, seed=6)
    return Q
def smoke(t, P):
    if not (T_SPR0 + 0.8 < t < T_CUT4): return []
    Q = []; g = seg01(t, T_SPR0 + 0.8, T_SPR0 + 1.6)
    for i in range(9):
        u = (t / 1.9 + FX.hsh(i, 41)) % 1.0; b = bp_w(P, FLAME_AT[i % 6]) + V((0, 0.12, 0)); p = b + V((0.10 * math.sin(5 * u + i), 0.75 * u + 0.05, 0.05 * math.cos(4 * u + i))); r = (0.022 + 0.05 * u) * g * math.sin(PI * (0.1 + 0.9 * u)); c = hd.mix((150, 140, 136), (96, 84, 80), u)
        if r > 0.004: Q += hd.ellip(p, np.eye(3), (r, r, r), 6, 4, c)
    return Q
def poison_k(t):
    if t >= T_BAM: return 1.0
    if t >= T_CUT4: return 1.0 - sm(seg01(t, POUR[0] + 0.3, POUR[1] - 0.3)) if t < T_POP else 0.0
    return 1.0
def poison(t, P): return bubbles(t, [bp_w(P, p) for p in ((-0.27, 1.30, -0.16), (0.22, 0.86, -0.17), (-0.24, 0.98, -0.16), (-0.02, 0.62, -0.17))], poison_k(t), n=10, r=0.036)
SNORES = [(T_LAND + 0.08, 0.95), (E1 + 0.05, T_KICK + 0.1), (T_SPR1 + 0.4, S3 - 0.25), (E3 - 0.05, T_POP - 0.35)]
def snoring(t): return max([0.0] + [win(t, a, b, 0.18) for a, b in SNORES])

# ======================= coins =======================
def coin_q(p, R, r=0.036):
    a = R @ V((0, 1.0, 0)); return [dict(q, mat='metal') for q in hd.limb(p - a * 0.006, p + a * 0.006, r, r, (252, 206, 66), n=9, m=1)]
def coin_toss(t, t0, src, seed, layer, fly=0.44, gap=0.022, at=None, arc=0.42, spread=0.052):
    """10 coins fly from src(t) to a little pile on the nightstand and stay there"""
    Q = []
    for i in range(10):
        a = t0 + i * gap; tb = a + fly + 0.03 * FX.hsh(i, seed); an = 2.4 * i + seed; rr = spread * math.sqrt(i / 10.0) + 0.01; e = V(at) + V((rr * math.cos(an), 0.0, rr * math.sin(an))) if at is not None else STAND_C + V((rr * math.cos(an) - 0.03, STAND_TOP + 0.008 + 0.013 * (i // 4) + 0.026 * layer, rr * math.sin(an) - 0.04))
        if t < a: continue
        if t >= tb: Q += coin_q(e, hd.Rx(0.10 * math.sin(i)) @ hd.Rz(0.1 * math.cos(i))); continue
        u = (t - a) / (tb - a); s_ = np.asarray(src, float) + V((FX.hsh(i, seed + 1) - 0.5, FX.hsh(i, seed + 2) - 0.5, FX.hsh(i, seed + 3) - 0.5)) * 0.16; p = s_ + (e - s_) * u + V((0, arc * (1 + 0.5 * FX.hsh(i, seed + 4)) * 4 * u * (1 - u), 0)); Q += coin_q(p, hd.Ry(9 * u + i) @ hd.Rx(15 * u + i), 0.042)
    return Q
SRC0 = on_bed(-0.10, 1.40, -0.38); T_TOSS7 = T_BAM + 0.80
def coins(t):
    Q = coin_toss(t, -0.24, SRC0, 3, 0)
    if t >= T_TOSS7: P = knight_faces(T_TOSS7)[2]; Q += coin_toss(t, T_TOSS7, P['_lwrist'], 8, 1, fly=0.50, at=on_bed(-0.10, TOP + 0.012, 0.0), arc=0.10, spread=0.17)
    return Q

# ======================= Goblin Bob =======================
KB = BOB['h'] / 1.78
STOOL_H = 0.20
B2A, B2B = V((-2.05, 0, 3.2)), V((-0.98, 0, 0.16))
B4 = BED.o + BH_ * (-0.02) - NEAR * 0.76; B4[1] = STOOL_H
G1_AT = BED.o + BH_ * 1.02 - NEAR * 0.30; G1_AT[1] = 0.14
G2_AT = BED.o + BH_ * (-0.62) - NEAR * 0.72; G2_AT[1] = STOOL_H
B6 = V((1.42, 0, CI.ZB - 0.30)); B7 = V((0.44, 0, 1.74))
TANK_L = mir(A_(0.20, -0.20, 0.26, palm=(-1, 0, 0), pole=(1, -0.8, -0.4), fingers='fist'))
B_SPRAY = dict(r=A_(0.12, -0.04, 0.42, palm=(-1, 0, 0), pole=(1, -0.9, -0.2), fingers='grip'), l=TANK_L, lean=0.08, head=(0.0, 0.05, 0.0), face=('scared', dict(open=0.4)), rf=(0.15, 0.075, 0.12), lf=(-0.15, 0.075, -0.08), osc=[('rhc', 0, 0.06, 2.6), ('rhc', 1, 0.02, 9.0), ('pel', 0, 0.01, 9.0)])
B_3 = dict(r=A_(0.27, 0.24, 0.28, palm=(0, 0, 1), pole=(1, -0.9, -0.2), fingers='three'), l=TANK_L, lean=0.03, head=(0.10, -0.06, 0.05), face=('angry', dict(open=0.4)), osc=[('rhc', 1, 0.035, 2.8)])
B_HEALER = dict(r=A_(0.44, 0.22, -0.02, palm=(0, -1, 0), pole=(1, -0.6, -0.4), fingers='point'), l=TANK_L, lean=-0.06, head=(0.20, -0.14, -0.08), face=('shocked', dict(open=0.5)), osc=[('rhc', 1, 0.04, 3.0), ('head', 2, 0.04, 2.0)])
B_PANT = dict(r=A_(0.20, -0.34, 0.16, fingers='relaxed'), l=TANK_L, lean=0.16, head=(0.0, 0.10, 0.0), face=('sad', dict(open=0.35)), osc=[('lean', None, 0.03, 2.2)])
PLI = A_(0.09, -0.12, 0.34, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='grip')
B_PULL = dict(r=PLI, l=mir(PLI), lean=0.12, head=(0.0, 0.10, 0.0), face=('angry', dict(teeth=1.0, squintR=0.6, squintL=0.6)), osc=[('head', 2, 0.05, 5.0)])
B_YELL = dict(B_PULL, lean=-0.05, head=(-0.10, -0.10, 0.08), face=('shocked', dict(open=0.55)))
SLUMP = dict(r=A_(0.24, -0.36, 0.16, palm=(-1, 0, 0), fingers='grip'), l=mir(A_(0.27, -0.42, 0.10, fingers='relaxed')), crouch=0.42, lean=-0.10, side=0.08, head=(0.0, 0.02, 0.16), face=('deadpan', dict(eyesR=0.42, eyesL=0.62)), rf=(0.18, 0.075, 0.50), lf=(-0.20, 0.075, 0.42), rkpole=(0.3, 1.0, 0.5), lkpole=(-0.3, 1.0, 0.5))
B_SLUMP = dict(SLUMP, osc=[('lean', None, 0.02, 0.8)])
B_BREAK = dict(SLUMP, head=(-0.05, -0.08, 0.10), face=('deadpan', dict(eyesR=0.95, eyesL=0.55, browR=0.5)), osc=[('head', 0, 0.03, 0.9)])
B_LET = dict(SLUMP, r=A_(0.30, -0.34, 0.20, palm=(0, 1, 0.2), fingers='open'), head=(0.0, 0.22, 0.20), face=('deadpan', dict(eyesR=0.20, eyesL=0.20)))
HEADH = A_(0.185, 0.27, 0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.3), fingers='spread')
B_HORROR = dict(r=HEADH, l=mir(HEADH), crouch=0.02, lean=-0.03, head=(0.0, -0.10, 0.0), face=('shocked', dict(eyesR=1.45, eyesL=1.45)), rf=(0.16, 0.075, 0.12), lf=(-0.16, 0.075, 0.10), osc=[('head', 2, 0.07, 3.6), ('pel', 0, 0.012, 8.0)])
BPERF = body.Performer(BOB, [(-5.0, B_SPRAY), (T_SPR1 - 0.02, B_3, dict(blend=0.30)), (T_HEAL, B_HEALER, dict(blend=0.32)), (E2 + 0.10, B_PANT, dict(blend=0.55)), (T_CUT4 - 0.001, B_PULL, dict(blend=0.02)),
                             (word_t('04_b_surgery', 'every', S4 + 2.2) - 0.1, B_YELL, dict(blend=0.3)), (word_t('04_b_surgery', 'night', S4 + 3.0) + 0.1, B_PULL, dict(blend=0.3)), (POPS[3] + 0.06, B_YELL, dict(blend=0.2)),
                             (T_CUT5, B_SLUMP, dict(blend=0.02)), (word_t('06_b_raise', 'tomorrow', S6 + 0.9) - 0.15, B_BREAK, dict(blend=0.4)), (T_DROP - 0.06, B_LET, dict(blend=0.24)), (T_BAM + 0.06, B_HORROR, dict(blend=0.2))], seed=17)
def bob_on(t): return T_KICK <= t < T_CUT4 or T_CUT4 <= t < T_CUT5 or t >= T_CUT5
def slide(t, off, d0=0.0, d=0.5):
    """time lapse: the crew zips in from the side during the 6-hours overlay"""
    u = sm(seg01(t, T_CUT4 + d0, T_CUT4 + d0 + d)); return V(off) * (1 - u), u
def arrow_w(t, k):
    """world point + direction of arrow k while it is in him"""
    P = knight_faces(t)[2]; p, d = AR[k]; return P['_chest'] + P['_RW'] @ V(p), nz(P['_RW'] @ V(d))
def pliers_tip(t):
    """the jaws: on arrow k (0.30 up the shaft), pulling harder until the pop, then on to the next one; grip 0..1"""
    k = next((i for i in range(4) if t < POPS[i] + 0.16), 3); p, d = arrow_w(min(t, T_POP - 0.05), k); a = p + d * 0.27
    if t < POPS[k]:
        s0 = (POPS[k - 1] + 0.16) if k else T_CUT4 + 0.35; u = sm(seg01(t, s0, min(POPS[k] - 0.35, s0 + 0.42)))
        if k: pp, dd = arrow_w(t, k - 1); prev = pp + dd * 0.27 + V((0, 0.24, 0)) - NEAR * 0.16
        else: prev = a + V((0, 0.35, 0)) - NEAR * 0.15
        tug = 0.018 * math.sin(t * 34) * seg01(t, POPS[k] - 0.5, POPS[k]); return prev + (a - prev) * u + V((0, 0.10 * math.sin(PI * u), 0)) + d * tug, u, k
    e = motion.ease_out(seg01(t, POPS[k], POPS[k] + 0.12)); return a + (V((0, 0.24, 0)) - NEAR * 0.16) * e, 1.0, k
def bstate(t):
    P = BPERF.at(t, talk=talk('b', t)); aim = BED.o + BH_ * 0.10 + V((0, 0.62, 0))
    if t < T_CUT4:
        u = seg01(t, T_KICK, T_KICK + 0.66); e = motion.ease_out(u); b = B2A + (B2B - B2A) * e; yaw = angl(PI - 0.35, ang_to(B2B, aim), sm(seg01(t, T_KICK + 0.25, T_KICK + 0.62)))
        if u < 1: P = BPERF.at(t, talk=talk('b', t), walk=e * 13.0, stride=0.30, walk_w=1 - seg01(u, 0.8, 1.0))
        rc = 0.02 * math.sin(t * 60) * win(t, T_SPR0, T_SPR1, 0.1); P['base'] = (b[0] - 0.02 * abs(rc), 0.0, b[2] + rc * 0.4); P['yaw'] = yaw
        if t > T_THREE: P['yaw'] = angl(yaw, 2.45, sm(seg01(t, T_THREE - 0.1, T_THREE + 0.35)))
    elif t < T_CUT5:
        off, u = slide(t, (0.9, 0, 0.35), 0.0, 0.46); P['base'] = tuple(B4 + off); P['yaw'] = angl(-PI / 2, ang_to(B4, BED.o + BH_ * 0.12), sm(u))
        ex = seg01(t, POPS[3] + 0.1, POPS[3] + 0.5)
        tip, grip, k = pliers_tip(t); ch, RW = chest_frame(BOB, P); hold = ch + RW @ V((0, -0.05, 0.24)); d = nz(tip - hold); m = tip - d * 0.47; s_ = nz(np.cross(d, V((0, 1.0, 0)))); s_ = s_ if s_ @ (RW @ V((1.0, 0, 0))) > 0 else -s_; w = 0.085 - 0.030 * grip
        P['rh_w'] = tuple(m + s_ * w); P['lh_w'] = tuple(m - s_ * w); P['_tip'] = tip; P['_grip'] = grip
        pull = max([0.0] + [1 - seg01(t, p, p + 0.35) for p in POPS if t >= p]); P['lean'] = P['lean'] - 0.16 * pull
    else:
        hop = 0.10 * math.sin(PI * seg01(t, T_BAM + 0.04, T_BAM + 0.30)); jb = B6 + (B7 - B6) * sm(seg01(t, T_BAM + 0.04, T_BAM + 0.34)); P['base'] = (jb[0], hop, jb[2]); P['yaw'] = PI + 0.10 if t < T_BAM else angl(PI + 0.10, PI + 0.55, sm(seg01(t, T_BAM, T_BAM + 0.3)))
        if T_CUT5 <= t < T_BAM and P.get('face'):
            tw = 0.5 + 0.5 * math.sin(t * 31); tw = tw if math.sin(t * 5.3) > -0.2 else 0.0; P['face'] = dict(P['face']); P['face']['eyesL'] = P['face'].get('eyesL', 0.5) * (1 - 0.6 * tw)          # the twitching eye
    return P
def horn_state(t, P):
    """(tank centre, R, horn, aim): the horn in his right hand while he sprays, clipped to the tank otherwise"""
    R = P['_RW']; c = P['_lwrist'] + R @ V((0.015, -0.19, 0.045)); g = grip_pt(P, 'r', 0.05, 0.0); a = nz(dst(t) - g); w = sm(seg01(t, T_SPR1, T_SPR1 + 0.16)); rest = c + R @ V((0.10, 0.06, 0.08)); ar = nz(R @ V((0.25, 0.75, 0.6)))
    return c, R, g + (rest - g) * w, nz(a + (ar - a) * w)
def dst(t): u = seg01(t, T_SPR0, T_SPR1); return bp_w(knight_faces(max(t, T_LAND + 0.6))[2], (0.10 * math.sin(t * 9), lerp(1.42, 0.45, 0.5 - 0.5 * math.cos(u * 2 * PI * 1.25)), -0.14))
_HORN = {}
def horn_src(t):
    k = round(t, 2)
    if k not in _HORN: P = bstate(k); goblin_q(BOB, P); _, _, h, a = horn_state(k, P); _HORN[k] = h + a * 0.15
    return _HORN[k]
_BC = {}
def bob_faces(t):
    key = round(t, 5)
    if key in _BC: return _BC[key]
    P = bstate(t); Q = goblin_q(BOB, P, hat=None); late = t >= T_CUT5
    if late: Q = soot_faces(Q, 1.0, P['base'])
    Q += medic_cap(P, 0.34 if not late else 0.62, 1.0 if late else 0.0); X = []
    if t < T_CUT4: X += extinguisher(*horn_state(t, P), s=1.15)
    elif not late:
        g1, g2 = P['_rwrist'] + P['_rdir'] * 0.05, P['_lwrist'] + P['_ldir'] * 0.05; X += pliers(P['_tip'], g1, g2, P['_grip'])
    else:
        X += bandages(P)
        if t < T_DROP: g = grip_pt(P, 'r', 0.05, 0.0); d = nz(P['_rdir'] + V((0, -0.2, 0))); s_ = nz(P['_RW'] @ V((1.0, 0.1, 0.1))); X += pliers(g + d * 0.33 + V((0, max(0.0, 0.06 - (g + d * 0.33)[1]), 0)), g - s_ * 0.0, g + s_ * 0.13, 0.4, bent=1.6)
        else:
            u = min(1.0, (t - T_DROP) / 0.20); P0 = V((B6[0] - 0.56, 0, B6[2] - 0.40)); y = lerp(0.40, 0.045, u * u); a = lerp(1.0, 0.0, u); d = nz(V((-0.75, -0.9 * a, -0.5))); s_ = nz(V((0.5, 0, -0.75))); X += pliers(P0 + V((0, y, 0)) + d * 0.2, P0 + V((0, y, 0)) - d * 0.18 + s_ * 0.06, P0 + V((0, y, 0)) - d * 0.18 - s_ * 0.06, 0.4, bent=0.6)
    if len(_BC) > 6: _BC.clear()
    _BC[key] = (Q, X, P); return _BC[key]

# ======================= the two silent assistants =======================
G_WORK = dict(r=A_(0.12, 0.10, 0.36, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='grip'), l=mir(A_(0.18, -0.05, 0.32, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='grip')), lean=0.14, head=(0.0, 0.10, 0.0), face=('determined', dict(open=0.25)), osc=[('head', 2, 0.06, 2.9), ('pel', 1, 0.012, 5.0)])
G_TIRED = dict(G_WORK, lean=0.02, head=(0.1, -0.05, 0.12), face=('scared', {}))
G1P = body.Performer(G1, [(-5.0, G_WORK), (POPS[1], G_TIRED, dict(blend=0.4)), (POPS[2] - 0.3, G_WORK, dict(blend=0.4))], seed=5)
G2P = body.Performer(G2, [(-5.0, G_WORK), (POPS[2] + 0.2, G_TIRED, dict(blend=0.4)), (TAPES[2] - 0.4, G_WORK, dict(blend=0.3))], seed=9)
def crew_faces(t):
    out = []
    if not (T_CUT4 <= t < T_CUT5): return out
    KP = knight_faces(t)[2]
    P = G1P.at(t); off, u = slide(t, (1.0, 0, -0.1), 0.10, 0.48); P['base'] = tuple(G1_AT + off); P['yaw'] = ang_to(G1_AT, BED.o + BH_ * 0.45); head = KP['_head']; mouth = head + KP['_RH'] @ V((0, -0.03, 0.10))                  # antidote into the visor
    k = win(t, POUR[0] - 0.3, POUR[1] + 0.2, 0.3); up = head + BH_ * 0.15 - NEAR * 0.02 + V((0, 0.40 + 0.02 * math.sin(t * 6), 0)); hold = G1_AT - BH_ * 0.24 + V((0, 0.88, 0)) + NEAR * 0.10; bot = hold + (up - hold) * k + off
    P['rh_w'] = tuple(bot + BH_ * 0.10 + V((0, 0.02, 0)) - NEAR * 0.02); Q = goblin_q(G1, P, hat=None) + medic_cap(P, -0.28)
    R = hd.Ry(YB) @ hd.Rx(-2.05 * k); X = antidote(bot, R, fill=1.0 - 0.75 * seg01(t, *POUR), s=0.95)
    if win(t, *POUR, 0.05) > 0.5: X += pour_stream(bot + R @ V((0, 0.15, 0)), mouth, t)
    out.append(('g1', Q, X, P))
    P = G2P.at(t); off, u = slide(t, (-1.0, 0, 0.5), 0.04, 0.5); P['base'] = tuple(G2_AT + off); P['yaw'] = angl(PI / 2, ang_to(G2_AT, BED.o - BH_ * 0.2), sm(u)); near_t = min(TAPES, key=lambda a: abs(a - t)); s_ = win(t, near_t - 0.22, near_t + 0.18, 0.18)
    back_ = KP['_chest'] + KP['_RW'] @ V((-0.06, -0.24, -0.17)); ch = V(P['base']) + V((0, 0.74, 0)); rest = ch + nz(back_ - ch) * V((1, 0, 1)) * 0.26 + V((0, 0.04, 0)); P['rh_w'] = tuple(rest + (back_ - rest) * s_); Q = goblin_q(G2, P, hat=None) + medic_cap(P, 0.2)
    g = grip_pt(P, 'l', 0.06, 0.0); X = tape_roll(g, P['_RW'] @ hd.Ry(0.8), 1.1); out.append(('g2', Q, X, P))
    return out
def stools(t):
    if not (T_CUT4 <= t < T_CUT5): return []
    Q = []
    for p, h in ((B4, STOOL_H), (G1_AT, 0.14), (G2_AT, STOOL_H)): Q += SKIT.obox((p[0], h - 0.02, p[2]), YB, (0.21, 0.02, 0.17), (158, 104, 58), mat='wood') + SKIT.obox((p[0], (h - 0.04) / 2, p[2]), YB, (0.17, (h - 0.04) / 2, 0.13), (112, 72, 40), mat='wood')
    return Q
def flung(t):
    """the pulled arrows fly over Bob's shoulder and drop behind the bed"""
    Q = []
    for k, tp in enumerate(POPS):
        d = t - tp
        if not (0 <= d < 0.85) or t >= T_POP: continue
        p, a = arrow_w(tp - 1e-4, k); v = V((-0.55 - 0.25 * (k % 2), 1.9, 1.15)); q = p + a * 0.24 + v * d - V((0, 4.9 * d * d, 0)); an = 9.5 * d; dd = nz(a * math.cos(an) + nz(v * V((1, 0, 1))) * math.sin(an))
        if q[1] < 0.05: continue
        Q += arrow(q - dd * 0.25, dd, AR_L * 0.92, 0.5) + arrow_head(q - dd * 0.28, dd)
    return Q

# ======================= the room state =======================
def morning(t): return 1.0 if t >= T_CUT5 else 0.0
def swing(t): return 1.0 if T_CUT4 <= t < T_CUT5 else 0.12
def door_k(t):
    if T_KICK - 0.02 <= t < T_CUT4: d = t - T_KICK; return min(1.0, max(0.0, d) / 0.09) * (1 - 0.07 * math.exp(-5 * d) * abs(math.sin(d * 20)))
    if t >= T_BAM: d = t - T_BAM; return min(1.0, d / 0.09) * (1 - 0.07 * math.exp(-5 * d) * abs(math.sin(d * 20)))
    if t >= T_CUT5: return sm(seg01(t, T_OUT - 0.62, T_OUT - 0.22)) * (1 - sm(seg01(t, T_OUT + 0.16, T_SHUT + 0.12)))
    return 0.0
def quilt_state(t):
    """(free edge s, lift, wave)"""
    if t >= T_CUT4 or t < Q_GO[0]: return -W2 + 0.07, 0.0, 0.05
    u = sm(seg01(t, *Q_GO)); return lerp(-W2 + 0.07, W2 + 0.045, u), 0.30 * math.sin(PI * u) ** 0.8, lerp(0.05, 0.012, u)
def bed_faces(t, KQ, KX):
    Vk = verts([q for q in KQ if not is_blue(q)]) if present(t) and t < T_LAND5 else None; dip = 0.10 * math.exp(-(t - T_LAND) * 7) * abs(math.cos((t - T_LAND) * 16)) if T_LAND <= t < T_LAND + 0.7 else 0.0
    Q = BED.frame() + BED.mattress(Vk, dip); e, lift, wave = quilt_state(t); Vq = None
    if e > -W2 + 0.10 and Vk is not None:
        Vq = verts(KQ + KX)                                  # the thumbs-up arm comes out under the near edge
    u = seg01(t, Q_GO[1] - 0.12, Q_GO[1] + 0.12) if e > 0 else 0.0; arm = BED.l(knight_faces(t)[2]['_rwrist'])[2] if e > 0 else 0.0
    return Q + BED.quilt(Vq, e, lift, wave=wave, near_hang=0.42 * u, gap=(arm, 0.075))

# ======================= camera =======================
SH_HOOK = shot((-0.12, 1.42, -1.72), (0.10, 1.12, 0.35), 60, 0.012, 0.03)
SH_TWO = shot((-0.22, 1.34, -2.62), (-0.08, 0.95, 0.20), 53, 0.012, 0.03)
SH_NAP = shot((-0.22, 1.42, -1.42), (0.28, 0.88, 0.10), 56, 0.03, 0.03)
SH_SURG = shot((0.12, 1.75, -2.30), (0.86, 1.03, 0.75), 50, 0.010, 0.03)
SH_WAKE = shot((-0.45, 1.25, -2.60), (0.08, 1.44, 0.20), 54, 0.014, 0.03)
SH_EXIT = shot((-0.55, 1.45, -1.65), (-1.45, 1.16, 1.70), 54, 0.012, 0.03)
SH_BOB = shot((1.48, 0.92, 0.55), (1.27, 0.80, 2.40), 50, 0.02, 0.02)
SH_EYE = shot((1.46, 0.86, 1.16), (1.35, 0.74, 2.40), 46, 0.01, 0.01)
SH_END = shot((0.15, 1.50, -2.05), (-0.52, 1.26, 1.60), 54, 0.012, 0.03)
CAM = CamPath([(0, 0, SH_HOOK), (T_KICK - 0.10, T_KICK + 0.22, SH_TWO), (S3 - 0.32, S3 + 0.08, SH_NAP), (T_CUT4, T_CUT4, SH_SURG), (T_CUT5, T_CUT5, SH_WAKE), (T_HOP + 0.1, T_HOP + 0.75, SH_EXIT), (T_PAN, T_PAN + 0.46, SH_BOB), (S6 + 0.9, E6 - 0.2, SH_EYE), (T_BAM - 0.06, T_BAM + 0.24, SH_END)])
SHAKES = [(T_LAND, 0.05), (T_KICK + 0.05, 0.03), (T_BAM + 0.04, 0.05)] + [(p, 0.02) for p in POPS]
def cam_at(t):
    sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.3: k = 1 - seg01(t, t0, t0 + 0.3); sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.6, amp * math.cos(t * 71), 0]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=CI.FOG)
def shadow(x, z, rx, rz, col=(92, 56, 32), y=0.014, n=14):
    c = (x, y, z); P = [(x + rx * math.cos(2 * PI * k / n), y, z + rz * math.sin(2 * PI * k / n)) for k in range(n)]; out = []
    for k in range(n): f = quad([c, P[(k + 1) % n], P[k], P[k]], col, True); f['wind'] = None; f['mat'] = None; out.append(f)
    return out
BLOB_AT = [(0.05, 1.40, -0.15), (-0.12, 1.22, -0.15), (0.14, 1.05, -0.15), (-0.05, 0.90, -0.16), (0.12, 0.62, -0.09), (-0.14, 0.42, -0.08), (-0.13, 1.42, -0.12), (0.10, 0.30, -0.07)]
def render3d(t, cam=None):
    sh = cam or cam_at(t); m = morning(t); K_on = present(t); EX = list(nightstand(STAND_C, YB)) + coins(t); layers = [CI.static(), None]; KQ, KX, KP = knight_faces(t) if K_on else ([], [], None)
    L = CI.lights(t, m, swing(t)) + [((sh['cam'][0], sh['cam'][1] + 0.7, sh['cam'][2]), (255, 224, 190), 0.24 - 0.12 * m)]
    EX += bed_faces(t, KQ, KX) + stools(t)
    if K_on:
        EX += knight_fire(t, KP) + poison(t, KP) + smoke(t, KP); kf = max(burn(t, i) for i in range(6))
        if kf > 0.05: c = KP['_chest']; L.append(((c[0] - 0.25, c[1] + 0.75, c[2] - 0.55), (255, 150, 60), 0.55 * (1 - 0.6 * m) * kf * (0.9 + 0.1 * math.sin(t * 23))))
        sn = snoring(t)
        if sn > 0.05: S4z = T_CUT4 <= t < T_POP; EX += zzz(t, KP['_head'] + (NEAR * 0.24 + V((0, 0.13, 0)) if S4z else V((0.05, 0.24, 0))), sh['cam'], sn, s=0.052 if S4z else (0.07 if t < T_KICK else 0.055), drift=(-0.06, 0.34) if S4z else (0.10, 0.55))
        if T_SPR0 + 0.2 < t < T_CUT4: g = seg01(t, T_SPR0 + 0.3, T_SPR1) * (1 - 0.5 * seg01(t, S3, T_CUT4)); EX += foam_blobs([bp_w(KP, p) for p in BLOB_AT], g)
        if not lying(t): b = KP['_org']; EX += shadow(b[0], b[2], 0.28, 0.24) if t >= T_LAND5 else []
        if HP[0] <= t < HP[0] + 1.5: EX += FX.heal(t, HP[0], KP['_pel'] + V((0, 0.2, 0)), 1.4, 12, 0.55, (130, 255, 150), 3) + FX.sparks(t, HP[0] + 0.35, KP['_chest'] + V((0.12, -0.18, -0.3)), 0.3, 8, 0.4, 7, (255, 255, 240), (255, 240, 150))
        L.append((tuple(KP['_head'] + V((-0.3, 0.5, -0.9))), (255, 236, 210), 0.22 - 0.14 * m))
    layers[1] = CI.dynamic(t, m, door_k(t), swing(t)) + EX
    layers += [KQ + KX] if K_on else []
    crew = crew_faces(t); BQ = BX = []; BP = None
    if bob_on(t):
        BQ, BX, BP = bob_faces(t); L.append((tuple(BP['_head'] + V((-0.35, 0.4, -0.8))), (255, 236, 210), 0.34))
        if t < T_CUT4:
            BX = BX + foam_jet(t, T_SPR0, T_SPR1, horn_src, dst) + foam_puffs(t, T_SPR0 + 0.2, T_SPR1 + 0.1, dst, r1=0.13)
        if not (T_CUT4 <= t < T_CUT5): EX2 = shadow(BP['base'][0], BP['base'][2], 0.22, 0.20); layers[1] += EX2
        layers.append(BQ + BX)
    for _, Q, X, _ in crew: layers.append(Q + X)
    layers[1] += flung(t) + (FX.sparks(t, T_KICK + 0.06, (-1.6, 1.0, 2.4), 0.35, 12, 0.6, 3) if t < T_KICK + 0.5 else []) + (FX.sparks(t, T_BAM + 0.06, (-1.6, 1.0, 2.4), 0.35, 12, 0.6, 4) if t >= T_BAM else [])
    for p in POPS:
        if p <= t < p + 0.35: k = POPS.index(p); a, d = arrow_w(p - 1e-4, k); layers[1] += FX.sparks(t, p, a + d * 0.05, 0.3, 9, 0.35, 11 + k, (255, 255, 230), (255, 220, 120))
    amb = CI.ambient(m); fr = Frame3D(RND, sh, [l for l in layers if l], L, fog=CI.FOG_RANGE, ambient=amb); fr.KP, fr.BP, fr.KQ, fr.BQ, fr.crew = KP, BP, KQ + KX, BQ + BX, crew
    return fr

# ======================= 2D =======================
RED_A, RED_B, YEL_ = (255, 64, 52), (255, 178, 160), (255, 220, 84)
HOOK_H = [BigText([[('HP: 1 / 100 (ON FIRE)', c)]], 0.0, HOOK1, 0.125, sc=7, pop=False) for c in (RED_A, RED_B)]
HOOK_C = BigText([[('CURE: 10-GOLD NAP', YEL_)]], 0.0, HOOK1, 0.172, sc=8, pop=False)
HP_T = [BigText([[('HP: 100 / 100', c)]], *HP, 0.135, sc=10) for c in ((96, 255, 120), (220, 255, 214))]
QUESTION = ChoiceStack('1 HP + ON FIRE + POISONED:', ['SLEEP 6 HOURS (10 GOLD)', 'VISIT ACTUAL HEALER'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=5, sc_opt=6, gap=26, ogap=26, side=8, tight=24)
class SixHours:
    """time lapse: a pixel clock whose hands race through six hours + '6 HOURS LATER...'"""
    def __init__(self, t0, t1): self.t0, self.t1 = t0, t1; self.tx = BigText([[('6 HOURS LATER...', (255, 246, 220))]], t0, t1, 0.215, sc=9, pop=False); self.box = (min(self.tx.box[0], 0.40), 0.105, max(self.tx.box[2], 0.60), self.tx.box[3])
    def on(self, t): return self.t0 <= t < self.t1
    def apply(self, arr, t):
        if not self.on(t): return arr
        u = (t - self.t0) / (self.t1 - self.t0); arr = arr * (0.55 + 0.1 * u); n = 23; px = 8; cx, cy = FW // 2, int(FH * 0.155); g = np.zeros((n, n), int); c = n // 2
        yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot(xx - c, yy - c); g[r <= 11.2] = 1; g[r <= 9.6] = 2
        for k in range(12): a = 2 * PI * k / 12; g[int(round(c - 8 * math.cos(a))), int(round(c + 8 * math.sin(a)))] = 3
        for turns, ln, col in ((6.0, 7, 3), (0.5, 5, 4)):
            a = 2 * PI * (turns * u + (0.0 if turns > 1 else 0.0))
            for s in np.linspace(0, ln, ln * 2): g[int(round(c - s * math.cos(a))), int(round(c + s * math.sin(a)))] = col
        pal = {1: (70, 40, 24), 2: (255, 244, 214), 3: (60, 44, 40), 4: (214, 48, 44)}
        for k, col in pal.items():
            m = np.kron((g == k), np.ones((px, px), bool)); y0, x0 = cy - n * px // 2, cx - n * px // 2; arr[y0:y0 + n * px, x0:x0 + n * px][m] = col
        return self.tx.apply(arr, t)
SIX = SixHours(*OV6)
SUBS = voice_subs(SLUG, VOICE, hil=('ten', 'gold', 'full', 'health', 'on', 'fire', 'three', 'arrows', 'fifty', 'everything', 'twelve', 'thousand', 'ten-gold', 'sleep', 'four', 'seconds'),
                  line_y={b[0]: 0.80 for b in BEATS})
CH_W, CH_Y, CH_R = (244, 242, 232), (255, 222, 110), (255, 138, 118)
def board_tex(full):
    s = 4; rows = [('INN NIGHT SHIFT LOG', CH_Y), ('ROOM FEE: 10 GOLD', CH_W)] + ([('ARROWS REMOVED: 4', CH_W), ('SECRET SURGERY: 14,000 GOLD', CH_W), ('PROFIT: -13,990 GOLD', CH_R)] if full else []); im = Image.new('RGBA', (174 * s, 84 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, (tx, col) in enumerate(rows):
        x = (174 * s - font.width(tx, s)) // 2; y = (8 + k * 15) * s; font.text(d, tx, x, y, col + (255,), s, None)
    d.rectangle([30 * s, 17 * s + 2, 144 * s, 17 * s + 5], fill=CH_Y + (255,)); return im
_BT = {}
def draw_decals(arr, fr, t):
    for d in CI.DECALS: c, tex, kw = kit_decal(d); arr = decal(arr, fr, c, tex, **kw)
    full = t >= T_CUT4; _BT.setdefault(full, board_tex(full)); return decal(arr, fr, CI.board_corners(), _BT[full], light=False)
def grade(arr, t): return 255.0 * np.clip(1.10 * np.clip(arr / 255.0, 0, 1) ** (0.94 if t < T_CUT5 else 0.90), 0, 1)
def flash(arr, t):
    for t0, dur, col, k in ((T_LAND, 0.06, (255, 220, 160), 0.14), (T_CUT5, 0.30, (255, 226, 150), 0.75), (T_BAM + 0.05, 0.07, (255, 200, 120), 0.35)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.32: arr = FX.speed_lines(arr, t, 0.45 * (1 - seg01(t, 0.14, 0.32)), cx=0.5, cy=0.5, col=(255, 240, 210))
    if T_LAND <= t < T_LAND + 0.2: arr = FX.zoom_punch(arr, t, T_LAND, 0.2, 0.05, cx=0.5, cy=0.55)
    return arr
def frame_final(t):
    fr = render3d(t); arr = flash(grade(draw_decals(final_rgb(fr.img), fr, t), t), t); arr = SIX.apply(arr, t); arr = HOOK_H[int(t * 6) % 2 if t > 0.5 else 0].apply(arr, t); arr = HOOK_C.apply(arr, t)
    arr = HP_T[int((t - HP[0]) * 8) % 2 if t < HP[0] + 0.6 else 0].apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None): fr = render3d(t, cam); return grade(draw_decals(final_rgb(fr.img), fr, t), t)
def thumbnail(out):
    """spoiler-free: the burning knight with four arrows asleep in the tiny bed (no Bob, no surgery log; the board is wiped so the words stand alone)"""
    _BT[False] = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
    return make_thumb(sys.modules[__name__], 1.55, [[('1 HP?', (255, 72, 58))], [('JUST NAP!', (255, 226, 70))]], out, sc=13, y=0.225, cam=shot((-0.30, 1.50, -1.75), (0.08, 1.10, 0.25), 56))
def qa_frame(t):
    fr = render3d(t); boxes = []
    if t < HOOK1: boxes += [('HP HUD', HOOK_H[0].box), ('cure HUD', HOOK_C.box)]
    if SIX.on(t): boxes.append(('6 hours', SIX.box))
    if HP_T[0].on(t): boxes.append(('full HP', HP_T[0].box))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    boxes.append(('subtitle', sub_box(SUBS, t))); heads = []; near = []
    if fr.KP is not None: heads.append(('knight', head_c(fr.KP), 0.155 if lying(t) else 0.2)); near.append(('knight', fr.KQ))
    if fr.BP is not None: heads.append(('bob', head_c(fr.BP), 0.15)); near.append(('bob', fr.BQ))
    for nm, Q, X, P in fr.crew: heads.append((nm, head_c(P), 0.14)); near.append((nm, Q + X))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS(): return {'knight': lambda t: knight_faces(t)[2] if present(t) else None, 'bob': lambda t: bob_faces(t)[2] if bob_on(t) else None}
JUMP_ALLOW = [(0, T_LAND + 0.12), (T_KICK - 0.05, T_KICK + 0.7), (T_CUT4 - 0.05, T_CUT4 + 0.6), (T_CUT5 - 0.05, T_POP + 0.42), (T_HOP, T_LAND5 + 0.05), (T_BAM - 0.05, T_BAM + 0.32), (DUR - 0.2, DUR)]

# ======================= audio =======================
from scipy.signal import butter, sosfiltfilt
class SMix(Mix):
    """every noise burst goes through a smooth 2nd-order Butterworth band-pass (brief: no raw white noise, no bit-crush static)"""
    def bp(self, x, lo, hi):
        if len(x) < 32: return x
        return sosfiltfilt(butter(2, [max(20.0, lo), min(hi, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x, padlen=min(len(x) - 1, 200))
def _n(x): return x / (np.std(x) + 1e-9)
def fire_bed(m, a, b, v, seed=1, kf=None):
    """cozy fire: a low rumble (90-520 Hz) + sparse soft wooden pops"""
    d = b - a; s_ = m.T(d); x = _n(m.bp(m.noise(d, seed), 90, 520)) * (0.75 + 0.25 * np.sin(2 * np.pi * 2.3 * s_) * np.sin(2 * np.pi * 0.9 * s_)); g = np.minimum(1, s_ / 0.05) * np.minimum(1, (d - s_) / 0.15)
    if kf is not None: g = g * np.interp(s_ + a, np.arange(0, DUR, 0.05), [kf(q) for q in np.arange(0, DUR, 0.05)])
    m.put('bed', x * g, a, v); r = np.random.default_rng(seed); tt = a + 0.05
    while tt < b - 0.1:
        k = 1.0 if kf is None else kf(tt); w = m.T(0.05); f = r.uniform(420, 1300)
        m.put('fx', (np.sin(2 * np.pi * f * w) * np.exp(-w * 130) + 0.35 * _n(m.bp(m.noise(0.05, int(tt * 977)), 500, 2400)) * np.exp(-w * 150)) * np.minimum(1, w / 0.0015), tt, v * 3.2 * k * r.uniform(0.4, 1.0)); tt += r.uniform(0.05, 0.20)
def hiss(m, t0, d, v, seed=9, lo=900, hi=4200):
    """extinguisher PSSSSH: band-passed air with a soft attack and tail"""
    s_ = m.T(d); x = _n(m.bp(m.noise(d, seed), lo, hi)) * (0.9 + 0.1 * np.sin(2 * np.pi * 7 * s_)); m.put('fx', x * np.minimum(1, s_ / 0.05) * np.minimum(1, (d - s_) / 0.22) ** 1.5, t0, v)
def snore(m, t0, v=0.05, d=0.85, mute=False, seed=3):
    """HRRRonk (a rough low buzz) + a small whistled breath out"""
    s_ = m.T(d * 0.55); f = 62 + 22 * np.sin(np.pi * s_ / (d * 0.55)); ph = np.cumsum(f) / SR % 1; x = m.bp((2 * ph - 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 24 * s_)), 90, 520 if mute else 1100); m.put('fx', _n(x) * np.sin(np.pi * s_ / (d * 0.55)) ** 1.2, t0, v)
    w = m.T(d * 0.4); f = (820 - 260 * w / (d * 0.4)) * (0.7 if mute else 1); m.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * w / (d * 0.4)) ** 2, t0 + d * 0.58, v * 0.35)
def boing(m, t0, v):
    s_ = m.T(0.7); f = 150 + 90 * np.exp(-s_ * 5) * np.sin(2 * np.pi * 11 * s_) + 60 * np.exp(-s_ * 9); m.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_ * 5.5) * np.minimum(1, s_ / 0.004), t0, v)
def pop(m, t0, v):
    s_ = m.T(0.12); f = 260 + 900 * np.minimum(1, s_ / 0.05); m.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_ * 34) * np.minimum(1, s_ / 0.002), t0, v)
def rip(m, t0, v, d=0.24, seed=5):
    """duct tape RRRIP: band-passed noise chopped into a fast smooth flutter with rising pitch"""
    s_ = m.T(d); x = _n(m.bp(m.noise(d, seed), 700, 3400)) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(70 + 90 * s_ / d) / SR)) ** 2; m.put('fx', x * np.minimum(1, s_ / 0.01) * np.minimum(1, (d - s_) / 0.03), t0, v)
def pant(m, t0, v, seed=1, hi=1500):
    s_ = m.T(0.22); m.put('fx', _n(m.bp(m.noise(0.22, seed), 380, hi)) * np.sin(np.pi * s_ / 0.22) ** 2, t0, v)
def coinfall(m, t0, v, n=7, seed=1, gap=0.045):
    r = np.random.default_rng(seed)
    for k in range(n): m.clink(t0 + k * gap + r.uniform(0, 0.02), v * r.uniform(0.6, 1), seed + k, r.uniform(2100, 3100))
def slam(m, t0, v=0.5, seed=1): m.thud(t0, 58, v, 0.5, seed); m.thud(t0, 120, v * 0.6, 0.2, seed + 1); m.crack(t0, v * 0.3, seed + 2, 2); m.creak(t0 + 0.06, 0.35, 0.05, 260, seed + 3)
def build_sting(path):
    """0.0 s: a hard coin + steel CLANG and a flame burst (not ducked)"""
    m = SMix(0.5, (), seed=11); m.clank(0.0, 0.36, 903, 1.1); m.thud(0.0, 70, 0.32, 0.25, 902); coinfall(m, 0.01, 0.16, 5, 21, 0.035); m.whoosh(0.0, 0.42, 0.22, 904, 160, 1100)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = SMix(DUR, (), seed=7); hearth = lambda t: 0.0 if t >= T_CUT5 else 0.55
    fire_bed(m, 0.0, T_CUT5, 0.012, 2, hearth); fire_bed(m, 0.0, T_SPR1 + 0.4, 0.040, 3, lambda t: max(burn(t, i) for i in range(6))); fire_bed(m, T_BAM + 0.05, DUR, 0.045, 4)
    coinfall(m, 0.18, 0.05, 6, 31, 0.03); m.whoosh(0.05, 0.34, 0.10, 32, 220, 1500)                                                                                   # 01 coins, BOING-THUD, snore
    boing(m, T_LAND, 0.34); m.thud(T_LAND, 62, 0.42, 0.4, 14); m.creak(T_LAND + 0.05, 0.3, 0.10, 330, 15); snore(m, T_LAND + 0.22, 0.07); snore(m, E1 + 0.02, 0.07, 0.7)
    slam(m, T_KICK, 0.42, 40); hiss(m, T_SPR0, T_SPR1 - T_SPR0 + 0.05, 0.062)                                                                                         # 02 the door + PSSSSH
    for k, tt in enumerate(np.arange(T_KICK + 0.12, T_KICK + 0.62, 0.13)): m.thud(tt, 105, 0.12, 0.12, 50 + k)
    m.tick(T_THREE + 0.15, 0.06, 1200); snore(m, T_SPR1 + 0.6, 0.026); snore(m, T_SPR1 + 1.9, 0.026); snore(m, E2 - 0.35, 0.05)
    for k, tt in enumerate((Q_GO[0] - 0.3, Q_GO[0] + 0.05, Q_GO[0] + 0.4)): s_ = m.T(0.42); m.put('fx', _n(m.bp(m.noise(0.42, 60 + k), 240, 1500)) * np.sin(np.pi * s_ / 0.42) ** 2, tt, 0.020)          # 03 cloth
    [m.tone(T_THUMB + 0.12 + k * 0.07, n_, 0.12, 0.05, 'sq', duty=0.25, dec=12, buf='ui') for k, n_ in enumerate((79, 84))]; snore(m, E3 - 0.02, 0.05, 0.5, True)
    for k in range(9): m.tick(OV6[0] + 0.02 + k * 0.075, 0.13, 1500 if k % 2 else 1150)                                                                              # 04 clock spin
    m.whoosh(OV6[0], 0.72, 0.10, 70, 260, 1900); m.tone(OV6[1] - 0.05, 60, 0.5, 0.07, 'tri', dec=5, buf='ui'); m.tone(OV6[1] - 0.05, 67, 0.5, 0.05, 'tri', dec=5, buf='ui')
    for k, tt in enumerate(np.arange(OV6[1], S4 - 0.05, 0.27)): pant(m, tt, 0.022, 80 + k, 1500 if k % 2 else 2100)
    for k, p in enumerate(POPS): pop(m, p, 0.30); m.thud(p, 150, 0.10, 0.12, 90 + k); m.creak(p - 0.28, 0.26, 0.05, 520, 95 + k); m.clink(p + 0.62, 0.03, 99 + k, 1500)
    for k, p in enumerate(TAPES): rip(m, p - 0.10, 0.034, 0.24, 110 + k); m.thud(p + 0.12, 190, 0.10, 0.08, 113 + k)
    for k, tt in enumerate(np.arange(POUR[0], POUR[1], 0.21)): s_ = m.T(0.09); m.put('fx', np.sin(2 * np.pi * np.cumsum(330 + 260 * s_ / 0.09 + 40 * (k % 3)) / SR) * np.sin(np.pi * s_ / 0.09) ** 2, tt, 0.022)
    snore(m, S4 + 1.9, 0.024); snore(m, E4 - 0.05, 0.04, 0.4)
    for k, (dt, n_) in enumerate(((0.0, 72), (0.17, 76), (0.34, 79), (0.51, 84), (0.72, 91))):                                                                        # 05 the inn jingle (5 notes)
        d = 0.9 if k == 4 else 0.35; m.tone(T_CUT5 + 0.10 + dt, n_, d, 0.17, 'tri', dec=3.2, buf='ui'); m.tone(T_CUT5 + 0.10 + dt, n_, d, 0.055, 'sq', duty=0.25, dec=5, buf='ui'); m.tone(T_CUT5 + 0.10 + dt, n_ - 12, d, 0.07, 'tri', dec=4, buf='ui')
    m.put('fx', sfx.sparkle(0.8, 9, 41), T_CUT5 + 0.75, 0.05); boing(m, T_POP + 0.36, 0.07); boing(m, T_HOP, 0.08); m.thud(T_LAND5, 80, 0.25, 0.2, 120)
    for k, tt in enumerate(np.arange(T_LAND5 + 0.25, T_OUT + 0.15, 0.27)): m.thud(tt, 95, 0.13, 0.12, 130 + k); m.tick(tt + 0.01, 0.02, 700)
    wh = [(0.0, 79, 0.13), (0.15, 84, 0.13), (0.30, 88, 0.22), (0.55, 86, 0.12), (0.69, 84, 0.24)]
    for dt, n_, d in wh: s_ = m.T(d); f = 440 * 2 ** ((n_ - 69) / 12) * (1 + 0.012 * np.sin(2 * np.pi * 6 * s_)); m.put('fx', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s_ / d) ** 0.6, E5 + 0.10 + dt, 0.040 * (1 - 0.5 * dt))
    m.creak(T_OUT - 0.6, 0.35, 0.05, 340, 140); m.thud(T_SHUT + 0.10, 85, 0.28, 0.22, 141); m.tick(T_SHUT + 0.12, 0.16, 900); m.tick(T_SHUT + 0.17, 0.12, 1300)
    s_ = m.T(0.55); m.put('fx', _n(m.bp(m.noise(0.55, 150), 260, 1100)) * np.sin(np.pi * s_ / 0.55) ** 2, S6 - 0.62, 0.030)                                             # 06 exhale, pliers
    m.clank(T_DROP + 0.18, 0.20, 151, 1.5); m.clink(T_DROP + 0.20, 0.08, 152, 1750)
    slam(m, T_BAM, 0.55, 160); m.whoosh(T_BAM + 0.02, 0.5, 0.12, 163, 160, 1300); m.menu_tick(Q_T0 + 0.10, 0.13); coinfall(m, T_TOSS7 + 0.35, 0.055, 8, 170, 0.04)       # 07 BAM, flames, cursor, coins
    for k, tt in enumerate(np.arange(T_BAM + 0.3, DUR - 0.2, 0.25)): m.thud(tt, 100, 0.12, 0.12, 180 + k)
    m.whoosh(DUR - 0.22, 0.22, 0.08, 190, 220, 1500)
    BPM = 104; st = 60 / BPM / 2; bass = (48, 43, 45, 41); arp = ((60, 64, 67), (59, 62, 67), (60, 64, 69), (57, 60, 65)); mel = (76, 0, 79, 77, 0, 74, 76, 0, 72, 74, 0, 0)          # a cozy inn waltz
    def waltz(a, b, tr=0, v=1.0, sp=1.0):
        k = 0; dt = st / sp
        while a + k * dt < b - 0.03:
            tt = a + k * dt; bar = (k // 6) % 4; q = k % 6
            if q == 0: m.tone(tt, bass[bar] + tr, dt * 3, 0.105 * v, 'tri', dec=4, buf='mus')
            if q in (2, 4): [m.tone(tt, n_ + tr, dt * 1.4, 0.026 * v, 'tri', dec=7, buf='mus') for n_ in arp[bar]]
            if mel[(k // 2 + (k // 24) * 3) % 12] and q % 2 == 0: m.tone(tt, mel[(k // 2 + (k // 24) * 3) % 12] + tr, dt * 1.8, 0.038 * v, 'sq', duty=0.25, dec=5, buf='mus')
            k += 1
    waltz(0.0, T_CUT4); k = 0                                                                                                                                         # night, then the sneaky pit crew, then the morning
    while OV6[1] + k * 0.15 < T_CUT5 - 0.05:
        tt = OV6[1] + k * 0.15; sq = (45, 0, 52, 45, 0, 51, 50, 0)[k % 8]
        if sq: m.tone(tt, sq, 0.13, 0.12, 'tri', dec=11, buf='mus')
        if k % 4 == 2: m.nb(tt, 0.04, 1500, 5000, 0.02, 700 + k, buf='mus')
        if k % 16 in (6, 7, 14): m.tone(tt, (69, 68, 72)[(6, 7, 14).index(k % 16)], 0.12, 0.03, 'sq', duty=0.25, dec=12, buf='mus')
        k += 1
    waltz(T_CUT5 + 1.15, T_SHUT + 0.12, 5, 1.0, 1.25)
    for k, (dt, n_) in enumerate(((0.0, 57), (0.9, 56), (1.8, 55), (2.7, 50))): m.tone(S6 + dt, n_, 0.85, 0.055, 'tri', dec=1.8, buf='mus')                                # Bob: four tired notes
    waltz(T_BAM + 0.12, DUR, 0, 1.0, 1.5)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'isc', SLUG)
