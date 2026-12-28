"""OVERENCUMBERED: 401 / 400 LB (overencumbered_401, 28 Dec 2026; story + structure by Gemini, pasted by Enes).
Title: Why do RPG players hoard junk until they can't move? NO narrator: the KNIGHT and GOBLIN BOB talk (tools/tts/ovr.py, the cast of
unpicked_loot_story). Set: scenes/crystal_vault_exit (NEW: sunlit cream marble + emerald crystal). Props: assets/giant_junk_pack (NEW).
Visual joke without sound: a knight under a tower of junk cannot take one step, dodge-rolls out instead of dropping one spoon, and one
white feather finishes him: stuck upside-down like a turtle.
Baits (CLAUDE.md s.9): Bob says "forty-six burnt brooms", the inventory says 47x SPOON / 12x BROOM; the pause-and-read inventory (REGRETS: 0);
the 3-row blue choice box; the jab at hoarders.
    python examples/overencumbered_401.py timings | TEST=0,3.2,12 python examples/overencumbered_401.py | PART=qa python examples/overencumbered_401.py
    bash tools/short_final_runner.sh overencumbered_401 ovr"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.crystal_vault_exit as CV
from assets.giant_junk_pack import giant_junk_pack, pack_straps, spoon_bundle, godslayer, white_feather, PACK_Z, PACK_Y0
from assets.tavern_keeper import coffee_mug
from nightkit.engine import refresh
from nightkit import sfx, fx as FX
import soundfile as _sf

# ---- fast 3-vector cross product (from uls_common: frames bit-identical, SLOWCROSS=1 switches it off)
_cross = np.cross
def _fast_cross(a, b, *k, **kw):
    """np.cross for two plain 3-vectors (same arithmetic, ~8x faster: the figures build tens of thousands of face normals per frame); anything else -> numpy"""
    if not k and not kw and os.environ.get('SLOWCROSS') is None:
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape == (3,) and b_.shape == (3,):
            t_ = np.result_type(a_, b_); x, y, z = a_.tolist(); u, v, w = b_.tolist()
            if t_ == np.float64 or t_.kind in 'iu': return np.array([y * w - z * v, z * u - x * w, x * v - y * u], t_)
    return _cross(a, b, *k, **kw)
np.cross = _fast_cross

SLUG = 'overencumbered_401'; TITLE = "Why do RPG players hoard junk until they can't move?"
BEATS = [('01_k_hook', 0.05, 3.2, 'frame 0: confident step under a giant junk pack, knees buckle at 0.35, 0.1 MPH', ''),
         ('02_b_spoon', 3.4, 7.2, 'Goblin Bob leans on an emerald pillar with his coffee', ''),
         ('03_k_mythic', 7.5, 11.6, 'he whips round and hugs his spoons', ''),
         ('04_b_sword', 11.9, 17.4, 'inventory window; Bob points his thumb down at the golden sword on the floor', ''),
         ('05_k_crit', 17.7, 21.4, 'smug finger wag, the foot still does not lift', ''),
         ('06_b_town', 22.0, 24.2, 'dodge-roll down the sunlit hall, Bob slowly turns his head', ''),
         ('07_k_roll', 24.3, 26.8, 'muffled mid-roll', ''),
         ('08_k_feather', 27.8, 29.9, 'rolls over one white feather: 402 lb, frozen upside-down (-> frame 0); choice box', '')]
VOICE, DUR = place_voice_tight(SLUG, {}, gap=0.43, lead=0.08, last_gap=0.85, end_air=0.12, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - KNIGHT + GOBLIN BOB (synthetic cast, tools/tts/ovr.py)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}
S1, S2, S3, S4, S5, S6, S7, S8 = (S_[b[0]] for b in BEATS); E1, E2, E3, E4, E5, E6, E7, E8 = (E_[b[0]] for b in BEATS)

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
T_BUCKLE = 0.35
T_SLURP = E1 + 0.05
T_HUG = S3 + 0.32
T_SET = S3 + 1.6                                                 # Bob puts the mug down (his hand is free for the thumb)
INV = (S4 + 0.30, E4 + 0.35)
T_THUMB = word_t('04_b_sword', 'godslayer', S4 + 1.6) - 0.25
T_TAP = word_t('04_b_sword', 'forty', S4 + 3.7)
T_WAG = S5 - 0.12
T_TWO = word_t('05_k_crit', 'two', S5 + 2.9) - 0.12
T_LAUNCH = E5 + 0.05
T_ROLL0 = T_LAUNCH + 0.18
T_FEATH = E7 + 0.06                                              # the feather: rolled over, weight 402
Q_T0 = T_FEATH - 0.34                                            # the box opens at 401 while he still rolls, then ticks to 402
HOOK1 = E1 + 0.12
POPUPS = [('weight HUD', 0.0, HOOK1), ('inventory', *INV), ('closing question', Q_T0, DUR)]

# ======================= the knight =======================
A_ = body.arm; mir = body.mirror
STRAP_R = A_(0.17, -0.02, 0.21, palm=(-0.5, 0, -1), pole=(1, -0.9, -0.2), fingers='fist')
STEP = dict(r=STRAP_R, l=mir(A_(0.27, -0.36, 0.16, fingers='fist')), lean=0.02, head=(0.0, -0.08, 0.0), face=('proud', {}), rf=(0.11, 0.075, 0.02), lf=(-0.11, 0.075, 0.02))
FEET_W = dict(rf=(0.17, 0.075, 0.12), lf=(-0.17, 0.075, -0.05), rkpole=(0.45, 0, 1.0), lkpole=(-0.45, 0, 1.0))
BUCKLE = dict(FEET_W, r=STRAP_R, l=mir(STRAP_R), crouch=0.34, lean=0.44, head=(0.0, -0.42, 0.0), face=('shocked', {}), osc=[('pel', 0, 0.012, 8.0), ('rhc', 1, 0.008, 9.0)])
STRAIN = dict(BUCKLE, crouch=0.27, lean=0.40, head=(0.0, -0.36, 0.06), face=('angry', dict(teeth=1.0, squintR=0.6, squintL=0.6)), osc=[('pel', 0, 0.014, 8.5), ('head', 2, 0.03, 7.0)])
LIFT = dict(STRAIN, rf=(0.17, 0.12, 0.22), head=(0.0, -0.32, -0.08), face=('scared', {}))
LOOK_B = dict(BUCKLE, crouch=0.24, lean=0.36, head=(-0.72, -0.28, 0.0), face=('deadpan', dict(eyesR=0.7, eyesL=0.7)))
WHIP = dict(BUCKLE, crouch=0.2, lean=0.26, twist=0.0, head=(-0.85, -0.22, 0.0), face=('shocked', {}))
HUGA = dict(r=A_(-0.05, -0.20, 0.335, palm=(0, 0, -1), pole=(1, -0.5, 0.3), fingers='relaxed'),
            l=dict(hc=(0.07, -0.07, 0.36), palm_c=(0, 0, -1), pole_c=(-1, -0.4, 0.3), fingers='relaxed', wrist=(0.0, 0.0), shrug=(0.02, 0.0)))
HUG = dict(FEET_W, **HUGA, crouch=0.2, lean=0.26, twist=0.22, head=(-0.95, -0.2, 0.0), face=('scared', dict(browR=0.8, browL=0.8)), osc=[('twist', None, 0.05, 1.6), ('pel', 0, 0.01, 7.0)])
HUG_ANGRY = dict(HUG, face=('angry', {}), head=(-0.8, -0.24, 0.08))
GLANCE = dict(HUG, twist=0.05, head=(-1.05, -0.1, 0.0), face=('embarrassed', {}))
INNOCENT = dict(HUG, twist=0.1, head=(0.35, -0.3, 0.1), face=('embarrassed', dict(look=(0.7, 0.5))))
WAG = dict(FEET_W, r=A_(0.33, 0.33, 0.30, palm=(0, 0, 1), pole=(1, -1, -0.2), fingers='one'), l=HUGA['l'], crouch=0.24, lean=0.3, head=(-0.12, -0.30, 0.1), face=('smug', {}),
           osc=[('rwrist', 1, 0.42, 2.6), ('pel', 0, 0.01, 8.0)])
WAG2 = dict(WAG, r=A_(0.33, 0.36, 0.30, palm=(0, 0, 1), pole=(1, -1, -0.2), fingers='two'), lf=(-0.17, 0.10, -0.03), head=(0.1, -0.32, -0.08), face=('proud', {}), osc=[('rhc', 1, 0.02, 3.0), ('pel', 0, 0.012, 8.0)])
WIND = dict(FEET_W, **HUGA, crouch=0.4, lean=0.5, head=(0.0, -0.3, 0.0), face=('determined', {}))
TUCK = dict(**HUGA, crouch=0.42, lean=0.55, head=(0.0, 0.05, 0.0), face=('determined', {}), rf=(0.17, 0.26, 0.26), lf=(-0.17, 0.30, 0.20), rkpole=(0.5, 0.2, 1.0), lkpole=(-0.5, 0.2, 1.0), osc=[('rf', 1, 0.05, 2.3), ('lf', 1, 0.05, 1.9)])
TURTLE = dict(r=A_(0.50, 0.16, 0.18, palm=(0, 0, 1), pole=(1, -0.4, -0.5), fingers='spread'), l=mir(A_(0.46, 0.22, 0.2, palm=(0, 0, 1), pole=(1, -0.4, -0.5), fingers='spread')),
              crouch=0.0, lean=0.06, head=(0.0, 0.0, 0.0), face=('shocked', {}), rf=(0.34, 0.46, 0.34), lf=(-0.30, 0.38, 0.42), rkpole=(0.9, 0.0, 1.0), lkpole=(-0.9, 0.0, 1.0))
TURTLE_T = dict(TURTLE, head=(0.24, 0.12, 0.0), face=('scared', dict(eyesR=1.3, eyesL=1.3)), osc=[('rf', 1, 0.035, 2.2), ('lf', 2, 0.04, 1.7), ('rhc', 1, 0.02, 3.1), ('lhc', 1, 0.02, 2.7)])
KPERF = body.Performer(KS, [(-5.0, STEP), (T_BUCKLE - 0.05, BUCKLE, dict(blend=0.2)), (T_BUCKLE + 0.55, STRAIN, dict(blend=0.4)), (word_t('01_k_hook', 'literally', 1.7) - 0.1, LIFT, dict(blend=0.45)),
                            (word_t('01_k_hook', 'move', 2.4), STRAIN, dict(blend=0.3)), (S2 + 0.35, LOOK_B, dict(blend=0.45)), (word_t('02_b_spoon', 'carrying', S2 + 2.0), dict(LOOK_B, head=(-0.55, -0.34, 0.12), face=('embarrassed', {})), dict(blend=0.4)),
                            (S3 - 0.14, WHIP, dict(blend=0.2)), (T_HUG, HUG, dict(blend=0.35)), (word_t('03_k_mythic', 'craft', S3 + 2.4) - 0.15, HUG_ANGRY, dict(blend=0.35)),
                            (T_THUMB + 0.3, GLANCE, dict(blend=0.5)), (T_TAP + 0.1, INNOCENT, dict(blend=0.5)), (T_WAG, WAG, dict(blend=0.46)), (T_TWO, WAG2, dict(blend=0.3)),
                            (E5 - 0.12, WIND, dict(blend=0.24)), (T_ROLL0, TUCK, dict(blend=0.3)), (T_FEATH - 0.12, TURTLE, dict(blend=0.22)), (T_FEATH + 0.62, TURTLE_T, dict(blend=0.3))], seed=61)
K_Z0 = -0.30                                                      # one confident step: z -0.30 -> 0
ROLL_TURNS, Z_END, HEAD_END = 2.5, 4.7, -0.10
C0 = np.array([0.0, 1.05, -0.34])                                 # the tumble pivot (body frame): between the man and the pack
def roll_u(t):
    u = seg01(t, T_ROLL0, T_FEATH); n = 5; return u - 0.78 * math.sin(2 * PI * n * u) / (2 * PI * n)
def roll(t):
    """(theta, x, z, heading) of the tumble"""
    w = roll_u(t); th = 2 * PI * ROLL_TURNS * w; hd_ = 0.22 * math.sin(PI * 2 * w) * (1 - w) + HEAD_END * w
    return th, 0.10 * math.sin(2 * PI * w) * (1 - w), lerp(0.06, Z_END, w), hd_
def wob(t):
    """tower bend (side, back) in metres: idle sway + kicks that ring down"""
    s = 0.05 * math.sin(4.1 * t) + 0.02 * math.sin(9.7 * t + 1); b = 0.03 * math.sin(3.3 * t + 0.7)
    for t0, a, bb in ((-0.25, 0.16, 0.05), (T_BUCKLE, -0.20, -0.16), (S3 - 0.1, 0.17, 0.05), (T_HUG + 0.2, -0.12, 0.05), (T_WAG, 0.08, 0.0), (E5, -0.1, -0.1)):
        if t >= t0: d = t - t0; e = math.exp(-2.6 * d); s += a * e * math.sin(8.5 * d); b += bb * e * math.sin(8.5 * d + 0.4)
    k = 1 - 0.75 * seg01(t, T_ROLL0, T_ROLL0 + 0.3); return s * k, b * k
def squash(t): return 0.55 * sm(seg01(t, T_LAUNCH, T_ROLL0 + 0.3))
def kstate(t):
    walk = t < T_BUCKLE
    if walk:
        u = seg01(t, -0.35, T_BUCKLE); z = lerp(-0.62, 0.0, u); P = KPERF.at(t, talk=talk('k', t), walk=(z / 0.42) * PI / 2 + 0.25, stride=0.42, walk_w=1 - seg01(t, T_BUCKLE - 0.12, T_BUCKLE))
    else: z = 0.0; P = KPERF.at(t, talk=talk('k', t))
    if t >= T_FEATH: P['cape_t'] = T_FEATH
    if t >= T_LAUNCH and t < T_ROLL0: z = 0.06 * seg01(t, T_LAUNCH, T_ROLL0)
    P['base'] = (0.0, 0.0, z if t < T_ROLL0 else 0.0); P['yaw'] = 0.0
    P['cape_sway'] = min(0.05, P.get('cape_sway', 0.0)); P['cape_side'] = float(np.clip(P.get('cape_side', 0.0), -0.12, 0.12))
    return P
def _cape_fix(Q, P, w):
    """the cape stays between his back and the pack; in the tumble (w > 0) its free part folds along the pack's underside"""
    c, R = P['_chest'], P['_RW']
    for q in Q:
        r, g, b = q['col']
        if not (b > r + 25 and b > g + 10): continue
        P3 = (np.array(q['p'], float) - c) @ R; ch = False
        for p in P3:
            if p[1] > PACK_Y0 - 0.03 and p[2] < PACK_Z + 0.015: p[2] = PACK_Z + 0.015; ch = True
            if w > 0 and p[1] < PACK_Y0 - 0.02:
                d = PACK_Y0 - 0.02 - p[1]; tz = min(0.0, p[2]) if d < 0.05 else PACK_Z - (d - 0.05) * 0.9; ty = PACK_Y0 - 0.035 - 0.05 * abs(math.sin(9 * p[0] + 5 * d))
                p[1] = lerp(p[1], ty, w); p[2] = lerp(p[2], tz, w); ch = True
        if ch: q['p'] = [tuple(v) for v in P3 @ R.T + c]; refresh(q)
    return Q
PKEYS = ('_head', '_chest', '_neck', '_pel', '_waist', '_rwrist', '_lwrist', '_rel', '_lel', '_rsh', '_lsh', '_rknee', '_lknee', '_rankle', '_lankle')
def knight_faces(t):
    P = kstate(t); w = sm(seg01(t, T_ROLL0 - 0.05, T_ROLL0 + 0.25)); K = _cape_fix(knight_q(P), P, w); c, R = P['_chest'], P['_RW']
    PK = giant_junk_pack(c, R, min(t, T_FEATH + 0.02) if t >= T_FEATH else t, wob(t), squash(t))
    EX = pack_straps(P) + spoon_bundle(c + R @ np.array([0.0, -0.17, 0.205]), R, n=7, L=0.38); parts = [K, EX, PK]
    if t >= T_ROLL0:
        th, x, z, hdg = roll(t); M = hd.Ry(hdg) @ hd.Rx(th)
        if T_FEATH <= t < T_FEATH + 0.5: M = hd.Rz(0.05 * math.exp(-(t - T_FEATH) * 9) * math.sin((t - T_FEATH) * 55)) @ M
        cb = np.array([0.0, C0[1], C0[2]]); allp = [np.array(q['p'], float) for Q in parts for q in Q]; Vv = (np.concatenate(allp) - cb) @ M.T
        hop = 0.22 * math.sin(PI * seg01(t, T_ROLL0, T_ROLL0 + 0.34)); org = np.array([x, -float(Vv[:, 1].min()) + 0.012 + hop, z]); i = 0
        blend = sm(seg01(t, T_ROLL0, T_ROLL0 + 0.12)); org0 = np.array([0.0, C0[1], C0[2] + 0.06]); org = org0 * (1 - blend) + org * blend if blend < 1 else org
        if blend < 1: org[1] = max(org[1], -float(Vv[:, 1].min()) + 0.012)
        Vv = Vv + org
        for Q in parts:
            for q in Q: n = len(q['p']); q['p'] = [tuple(v) for v in Vv[i:i + n]]; i += n; q['n'] = M @ q['n']; q['c'] = M @ (q['c'] - cb) + org
        for k in PKEYS:
            if k in P: P[k] = M @ (np.asarray(P[k], float) - cb) + org
        P['_M'] = M
    return parts, P

# ======================= Goblin Bob =======================
PIL = np.array([-2.15, 0.0, 0.55]); B_YAW = 0.88
B0 = PIL + np.array([math.sin(B_YAW), 0, math.cos(B_YAW)]) * 0.56
STUMP = np.array([-1.45, 0.0, 0.58]); STUMP_H = 0.46
MUG_AT = STUMP + np.array([0, STUMP_H + 0.062, 0])
CLIP = LT.CLIP_L
MUG_LOW = A_(0.2, -0.12, 0.34, palm=(-1, 0, 0.2), pole=(1, -0.8, -0.3), fingers='grip')
MUG_SIP = A_(0.06, 0.13, 0.33, palm=(-1, 0, -0.1), pole=(1, -0.7, 0.0), fingers='grip')
LEAN = dict(lean=-0.14, rf=(0.12, 0.075, 0.12), lf=(-0.12, 0.075, 0.02))
B_LEAN = dict(LEAN, r=MUG_LOW, l=CLIP, head=(0.0, -0.06, 0.0), face=('deadpan', {}))
B_SIP = dict(LEAN, r=MUG_SIP, l=CLIP, head=(0.05, -0.14, 0.0), face=('deadpan', dict(eyesR=0.35, eyesL=0.35)))
B_TALK = dict(LEAN, r=A_(0.27, -0.06, 0.32, palm=(-1, 0.1, 0.2), pole=(1, -0.8, -0.3), fingers='grip'), l=CLIP, head=(0.12, -0.12, 0.05), face=('deadpan', dict(browR=0.35)), osc=[('head', 1, 0.03, 1.7)])
B_COUNT = dict(B_TALK, head=(-0.04, -0.16, -0.07), face=('deadpan', dict(browR=0.6, browL=0.5, eyesR=0.7, eyesL=0.7)))
B_PUT = dict(LEAN, r=A_(0.32, -0.3, 0.2, palm=(-1, 0, 0.2), fingers='grip'), l=CLIP, head=(0.3, 0.1, 0.0), face=('deadpan', {}))
B_FREE = dict(LEAN, r=A_(0.25, -0.4, 0.1, fingers='relaxed'), l=CLIP, head=(0.0, -0.1, 0.06), face=('deadpan', {}))
B_BAFF = dict(LEAN, lean=-0.02, r=A_(0.31, -0.2, 0.28, palm=(0.2, 1, 0.2), pole=(1, -1, -0.4), fingers='open'), l=CLIP, head=(0.0, -0.12, 0.0), face=('angry', dict(teeth=0.2, open=0.2)))
B_THUMB = dict(LEAN, lean=0.02, r=A_(0.42, -0.04, 0.26, palm=(0, 0, -1), pole=(1, -0.8, -0.4), fingers='thumbs_up'), l=CLIP, head=(0.05, -0.1, 0.1), face=('shocked', dict(eyesR=1.0, eyesL=1.0, open=0.3)), osc=[('rhc', 1, 0.045, 2.6)])
B_TAPC = dict(LEAN, lean=0.04, r=A_(-0.02, -0.16, 0.42, palm=(0.2, -0.3, -1), pole=(1, -0.9, -0.2), fingers='point'), l=CLIP, head=(-0.05, 0.05, 0.0), face=('angry', dict(teeth=0.3)), osc=[('rhc', 1, 0.03, 4.2)])
B_WATCH = dict(B_LEAN, lean=-0.06, head=(0.0, -0.05, 0.0), face=('deadpan', dict(eyesR=0.85, eyesL=0.85, browR=0.5, browL=0.5)))
BPERF = body.Performer(BOB, [(-5.0, B_LEAN), (T_SLURP - 0.25, B_SIP, dict(blend=0.28)), (S2 - 0.12, B_TALK, dict(blend=0.35)), (word_t('02_b_spoon', 'carrying', S2 + 2.0) - 0.1, B_COUNT, dict(blend=0.4)),
                             (E2 + 0.25, B_SIP, dict(blend=0.4)), (T_SET - 0.45, B_PUT, dict(blend=0.4)), (T_SET + 0.12, B_FREE, dict(blend=0.35)), (S4 - 0.1, B_BAFF, dict(blend=0.35)), (T_THUMB, B_THUMB, dict(blend=0.35)),
                             (T_TAP - 0.15, B_TAPC, dict(blend=0.35)), (E4 + 0.1, B_FREE, dict(blend=0.4)), (S5 + 1.0, B_LEAN, dict(blend=0.4)), (S6 - 0.3, B_WATCH, dict(blend=0.4)), (E6 + 0.5, B_SIP, dict(blend=0.5))], seed=17)
def k_ref(t):
    """where Bob looks: the knight (rolling away in act 6)"""
    if t < T_ROLL0: return np.array([0.0, 1.25, 1.35])          # cheated towards the lens: his deadpan face must read
    _, x, z, _ = roll(t); return np.array([x, 0.95, z])
def bstate(t):
    P = BPERF.at(t, talk=talk('b', t)); tgt = k_ref(t); yaw = B_YAW
    if t >= S6 - 0.3:                                             # act 6: he stands off the pillar and slowly turns after the wrecking ball
        want = ang_to(B0, tgt); yaw = angl(B_YAW + 0.55, want, 0.62) ; yaw = angl(B_YAW, yaw, sm(seg01(t, S6 - 0.3, S6 + 0.3)))
    P['base'] = tuple(B0); P['yaw'] = yaw; dy = (ang_to(B0, tgt) - yaw + PI) % (2 * PI) - PI; hy, hn, ht = P['head']
    P['head'] = (float(np.clip(hy + 0.75 * dy, -1.15, 1.15)), hn, ht)
    w = win(t, T_SET - 0.46, T_SET + 0.36, 0.34)
    if w > 0: set_hand(BOB, P, 'r', MUG_AT + np.array([-0.03, 0.0, 0.03]), w)
    return P
def bob_faces(t):
    P = bstate(t); Q = bob_q(P, clip=True); held = t < T_SET or t >= S5 + 1.2
    if held:
        g = grip_pt(P, 'r', 0.05, 0.0); sip = win(t, T_SLURP - 0.1, S2 - 0.05, 0.15) + win(t, E2 + 0.45, T_SET - 0.45, 0.2) + win(t, E6 + 0.8, DUR + 9, 0.3)
        m = hd.Ry(P['yaw'] + 0.6) @ hd.Rx(-0.45 * min(1, sip))
        if t >= T_SET - 0.12: g = g + (MUG_AT - g) * seg01(t, T_SET - 0.12, T_SET)
        Q += coffee_mug(g, m, t, True, 1.05)
    else: Q += coffee_mug(MUG_AT, hd.Ry(B_YAW + 0.6), t, True, 1.05)
    return Q, P
def stump():
    from scenes.kit import cyl
    return cyl(STUMP, 0.12, 0.0, STUMP_H - 0.06, 8, CV.PIER, top=None) + cyl(STUMP, 0.145, STUMP_H - 0.06, STUMP_H, 8, CV.TRIM, top=(206, 196, 174), mat='metal')
_STUMP = stump()
SW_H = np.array([-1.30, 0.06, -0.55]); SW_D = nz(np.array([0.80, 0.0, -0.60]))
def feather_state(t):
    """(position, yaw, tilt): it hovers over the runner, is rolled over, pops up and sinks in front of his upside-down face"""
    f0 = np.array([0.36, 0.24 + 0.05 * math.sin(t * 2.2), Z_END - 0.15])
    if t < T_FEATH: return f0, 0.3 * math.sin(t * 1.3), 0.25 + 0.2 * math.sin(t * 1.9)
    u = seg01(t, T_FEATH, T_FEATH + 0.45); d = max(0.0, t - T_FEATH - 0.45); a = np.array([0.05, 0.25, Z_END - 0.62]); b = np.array([-0.62, 1.42, Z_END - 1.05])
    p = a + (b - a) * motion.ease_out(u); p = p + np.array([0.10 * math.sin(d * 3.0), -0.26 * d, 0.0]); return p, 0.4 * math.sin(d * 3.0), 0.35 + 0.45 * math.sin(d * 3.0 + 0.6)

# ======================= camera =======================
SH_HOOK = shot((0.50, 1.12, 2.08), (-0.02, 1.62, -0.30), 57, 0.012, 0.03)
SH_TWO = shot((-1.00, 1.24, 3.05), (-0.90, 1.42, 0.10), 58, 0.012, 0.03)
SH_HUG = shot((-0.40, 1.16, 2.35), (-0.16, 1.38, 0.05), 56, 0.012, 0.03)
SH_INV = shot((-0.95, 1.40, 3.05), (-0.92, 1.66, 0.0), 58, 0.008, 0.03)
SH_WAG = shot((0.18, 1.30, 1.40), (0.04, 1.36, -0.05), 56, 0.02, 0.02)
def SH_ROLL(t):
    z = roll(t)[2] if t >= T_ROLL0 else 0.0; k = sm(seg01(t, S7 - 0.3, T_FEATH)); d = z * lerp(0.55, 1.0, k)
    return dict(cam=(lerp(0.75, 0.25, k), lerp(1.70, 1.55, k), lerp(-2.75, -2.95, k) + d), tgt=(lerp(-0.42, 0.0, k), lerp(1.35, 1.74, k), lerp(1.2, 0.0, k) + d), fov=lerp(54, 55, k))
CAM = CamPath([(0, 0, SH_HOOK), (E1 + 0.10, E1 + 0.42, SH_TWO), (S3 - 0.1, S3 + 0.45, SH_HUG), (S4 - 0.25, S4 + 0.28, SH_INV), (E4 + 0.12, E4 + 0.46, SH_WAG), (T_LAUNCH, T_LAUNCH, SH_ROLL)])
SLAMS = [T_ROLL0 + (T_FEATH - T_ROLL0) * k / 5 for k in range(1, 5)]
SHAKES = [(T_BUCKLE, 0.05), (T_FEATH + 0.02, 0.05)] + [(s_, 0.045) for s_ in SLAMS]
def cam_at(t):
    if t >= T_FEATH: sh = SH_ROLL(T_FEATH); d = t - T_FEATH; g = np.array(sh['tgt']); c = np.array(sh['cam']); c = g + (c - g) * (1 - 0.018 * d) + np.array([0.03 * math.sin(d), 0, 0]); sh = dict(sh, cam=tuple(c))
    elif t >= T_LAUNCH: sh = SH_ROLL(t)
    else: sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.3: k = 1 - seg01(t, t0, t0 + 0.3); sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.6, amp * math.cos(t * 71), 0]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=CV.FOG)
def shadow(x, z, rx, rz, col, y=0.011, n=14):
    c = (x, y, z); P = [(x + rx * math.cos(2 * PI * k / n), y, z + rz * math.sin(2 * PI * k / n)) for k in range(n)]
    out = []
    for k in range(n): f = quad([c, P[(k + 1) % n], P[k], P[k]], col, True); f['wind'] = None; f['mat'] = None; out.append(f)
    return out
SH_G = (25, 94, 66)
def chips(t, t0, c, life=0.55, n=20, r0=0.3, r1=1.0, seed=3):
    """small marble grit kicked out along the floor (FX.dust's cubes are too big this close)"""
    if not (t0 <= t < t0 + life): return []
    u = (t - t0) / life; r = np.random.default_rng(seed); Q = []
    for k in range(n):
        a = 2 * PI * (k + r.random()) / n; rr = lerp(r0, r1 * r.uniform(0.7, 1.15), 1 - (1 - u) ** 2); h = r.uniform(0.15, 0.5) * 4 * u * (1 - u); s_ = r.uniform(0.012, 0.024) * (1 - 0.6 * u)
        Q += hd.bx((c[0] + rr * math.sin(a), 0.03 + h, c[2] + rr * math.cos(a)), hd.Ry(a + 5 * u) @ hd.Rx(4 * u), (s_, s_, s_), (236, 226, 204) if k % 3 else (196, 180, 150))
    return Q
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP = knight_faces(t); BQ, BP = bob_faces(t); th, x, z, _ = roll(t) if t >= T_ROLL0 else (0, 0.0, KP['base'][2], 0)
    sx_, sz_ = x, z - 0.3
    if t >= T_ROLL0: cc = np.mean([q['c'] for q in KQ[2]], axis=0); sx_, sz_ = float(cc[0]), float(cc[2])
    EX = list(_STUMP) + godslayer(SW_H, SW_D, (0, 1.0, 0), t) + shadow(sx_, sz_, 0.52, 0.52, SH_G) + shadow(B0[0], B0[2], 0.24, 0.24, (150, 134, 104), 0.012)
    if t >= T_LAUNCH: fp, fy, ft = feather_state(t); EX += white_feather(fp, fy + PI, ft, t, 0.27)
    EX += chips(t, T_BUCKLE + 0.02, (0.0, 0.0, 0.05), seed=3)
    for i, s_ in enumerate(SLAMS + [T_FEATH + 0.02]):
        if s_ <= t < s_ + 0.6: zz = roll(s_)[2]; EX += chips(t, s_, (0.0, 0.0, zz), n=26, r0=0.35, r1=1.25, seed=20 + i) + FX.sparks(t, s_, np.array([0.1, 0.25, zz - 0.4]), life=0.35, n=9, r=0.6, seed=40 + i)
    L = CV.lights(t) + [((SW_H[0] + 0.6, 0.7, SW_H[2] - 0.3), (255, 206, 90), 0.45), ((sh['cam'][0], sh['cam'][1] + 0.9, sh['cam'][2]), (255, 244, 226), 0.36)]
    fr = Frame3D(RND, sh, [CV.static(), CV.dynamic(t) + EX, KQ[0] + KQ[1] + KQ[2], BQ], L, fog=CV.FOG_RANGE, ambient=CV.AMBIENT); fr.KP, fr.BP, fr.KQ, fr.BQ = KP, BP, KQ, BQ
    return fr

# ======================= 2D =======================
RED_A, RED_B, YEL_ = (255, 64, 52), (255, 168, 150), (255, 226, 70)
HOOK_W = [BigText([[('WEIGHT: 401 / 400 LB', c)]], 0.0, HOOK1, 0.125, sc=7, pop=False) for c in (RED_A, RED_B)]
HOOK_S = BigText([[('SPEED: 0.1 MPH', YEL_)]], T_BUCKLE, HOOK1, 0.172, sc=8)
def hook_apply(arr, t): arr = HOOK_W[int(t * 6) % 2 if t > T_BUCKLE else 0].apply(arr, t); return HOOK_S.apply(arr, t)
INV_ROWS = [('HERO INVENTORY (401 / 400 LB)', (255, 226, 120)), ('47x WOODEN SPOON (0 GOLD)', WHT), ('12x BURNT BROOM (0 GOLD)', WHT), ('1x GODSLAYER SWORD (DROPPED)', (255, 206, 84)), ('REGRETS: 0', (150, 255, 160))]
INV_P = ListPanel(INV_ROWS, INV[0], INV[1], x1=0.955, y0=0.085, sc=5, gap=12)
class WeightStack(ChoiceStack):
    """the closing ChoiceStack whose title is a live scale: 401 / 400 -> +1 LB -> 402 / 400 (flashing red) when the feather lands"""
    OPT = ['DODGE-ROLL 4 MILES', 'DROP 1 WOODEN SPOON']
    def __init__(self, t0, tf):
        self.tf = tf; mk = lambda s: ChoiceStack(s, self.OPT, t0, 1e9, y0=0.10, y1=0.24, sc_title=6, sc_opt=7, ogap=12, side=18, tight=16)
        self.A, self.B, self.C = mk('WEIGHT: 401 / 400 LB:'), mk('WEIGHT: 401 +1 LB'), mk('WEIGHT: 402 / 400 LB:'); self.t0, self.t1, self.box, self.geo = t0, 1e9, self.A.box, self.A.geo
        def tint(S_, col): return [(np.where((np.abs(rgb - np.array([255, 226, 120], np.float32)).sum(-1) < 3)[..., None], np.array(col, np.float32), rgb), a) for rgb, a in S_.layers]
        self.B.layers = tint(self.B, (150, 255, 160)); red, pale = tint(self.C, RED_A), tint(self.C, (255, 190, 176)); self.red, self.pale = red, pale
    def apply(self, arr, t):
        if t < self.tf: return self.A.apply(arr, t)
        if t < self.tf + 0.42: return self.B.apply(arr, t)
        self.C.layers = self.red if int((t - self.tf) * 5) % 2 == 0 else self.pale; return self.C.apply(arr, t)
QUESTION = WeightStack(Q_T0, T_FEATH)
SUBS = voice_subs(SLUG, VOICE, hil=('one', 'move', 'drop', 'forty-seven', 'mythic', 'godslayer', 'forty-six', 'bad', 'crit', 'rolls', 'two', 'four', 'miles', 'feather'),
                  line_y={'01_k_hook': 0.72, '02_b_spoon': 0.76, '03_k_mythic': 0.76, '04_b_sword': 0.78, '05_k_crit': 0.78, '06_b_town': 0.76, '07_k_roll': 0.76, '08_k_feather': 0.76})
def DECALS_(): return [kit_decal(d) for d in CV.DECALS]
def flash(arr, t):
    for t0, dur, col, k in ((T_BUCKLE, 0.07, (255, 90, 70), 0.35), (T_FEATH, 0.08, (255, 255, 255), 0.35)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.35: arr = FX.speed_lines(arr, t, 0.55 * (1 - seg01(t, 0.15, 0.35)), cx=0.5, cy=0.5, col=(255, 250, 230))
    if T_BUCKLE <= t < T_BUCKLE + 0.2: arr = FX.zoom_punch(arr, t, T_BUCKLE, 0.2, 0.05, cx=0.5, cy=0.55)
    return arr
def daylight(arr):
    """bright-day curve on the 3D picture only (the shared video finish takes ~15 % + a vignette): a gain that keeps the contrast"""
    return 255.0 * np.clip(1.16 * np.clip(arr / 255.0, 0, 1) ** 0.95, 0, 1)
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(): arr = decal(arr, fr, c, tex, **kw)
    arr = flash(daylight(arr), t); arr = hook_apply(arr, t); arr = INV_P.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(): arr = decal(arr, fr, c, tex, **kw)
    return daylight(arr)
def thumbnail(out):
    """spoiler-free: the buckling knight under the junk tower (no roll, no feather, no Bob)"""
    return make_thumb(sys.modules[__name__], 1.95, [[('401 LB', (255, 72, 58))], [("CAN'T MOVE?!", (255, 226, 70))]], out, sc=11, y=0.215, cam=shot((0.62, 0.95, 2.55), (0.0, 1.66, -0.3), 54))
def qa_frame(t):
    fr = render3d(t); boxes = []
    if t < HOOK1: boxes.append(('weight HUD', HOOK_W[0].box))
    if HOOK_S.on(t): boxes.append(('speed HUD', HOOK_S.box))
    if INV_P.on(t): boxes.append(('inventory', INV_P.box))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    boxes.append(('subtitle', sub_box(SUBS, t))); heads = [('knight', head_c(fr.KP), 0.2), ('bob', head_c(fr.BP), 0.15)]
    return fr, dict(boxes=boxes, heads=heads, near=[('knight', fr.KQ[0]), ('pack', fr.KQ[2]), ('bob', fr.BQ)], near_min=0.4)
def _jk(t):
    if t >= T_ROLL0: return knight_faces(t)[1]                      # the tumble needs the whole load (it rolls on its lowest vertex)
    P = kstate(t); knight_q(P); return P
def JUMP_ACTORS(): return {'knight': _jk, 'bob': lambda t: bob_faces(t)[1]}
JUMP_ALLOW = [(T_BUCKLE - 0.06, T_BUCKLE + 0.2), (T_LAUNCH - 0.1, T_FEATH + 0.15)]       # the knee buckle, the dodge-roll

# ======================= audio =======================
def rattle(m, t0, v=1.0, n=9, seed=0, spread=0.35):
    """pots, pans and spoons knocking together (tuned metal + wood ticks, no raw noise)"""
    r = np.random.default_rng(seed)
    for k in range(n):
        a = t0 + spread * r.random() ** 1.3; g = v * r.uniform(0.5, 1.0)
        if k % 3 == 0: m.clank(a, 0.10 * g, seed * 31 + k, r.uniform(1.0, 1.9))
        elif k % 3 == 1: m.clink(a, 0.05 * g, seed * 37 + k, r.uniform(1500, 3200))
        else: s_ = m.T(0.06); f = r.uniform(420, 900); m.put('fx', np.sin(2 * np.pi * f * s_) * np.exp(-s_ * 75), a, 0.10 * g)          # wooden knock
def build_sting(path):
    """0.0 s: the junk tower CLATTER + a hard boot step (not ducked)"""
    m = Mix(0.5, (), seed=11); m.thud(0.0, 72, 0.3, 0.25, 902); m.clank(0.0, 0.34, 903, 1.2); m.clank(0.05, 0.2, 904, 1.7); m.clink(0.02, 0.12, 905, 2100); rattle(m, 0.0, 1.5, 9, 7, 0.3)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def slurp(m, t0, d=0.5, v=0.05):
    s_ = m.T(d); x = m.bp(m.noise(d, 77), 700, 3200) * np.sin(PI * s_ / d) ** 1.3 * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * s_)); f = 500 + 700 * s_ / d
    m.put('fx', x / (np.std(x) + 1e-9) * 0.6 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(PI * s_ / d) ** 2, t0, v)
def bed(m):
    """vault air: a soft breeze (band-passed, slow swell) + a few birds outside"""
    rng = np.random.default_rng(5); x = m.lowpass_long(rng.normal(0, 1, m.n), 90, 420); m.bed += x / (np.std(x) + 1e-9) * 0.013 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * m.t))
    for k in range(7):
        t0 = 1.3 + k * 4.1 + rng.uniform(0, 1.2)
        for j in range(3):
            if t0 + j * 0.13 < DUR - 0.3: s_ = m.T(0.09); f = 2500 + 500 * np.sin(np.pi * s_ / 0.09) + 180 * j; m.put('bed', np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s_ / 0.09) ** 2, t0 + j * 0.13, 0.020)
def build_audio(path):
    m = Mix(DUR, (), seed=7); bed(m)
    rattle(m, 0.02, 0.6, 7, 1, 0.3)                                                                    # 01 junk clatter, CRUNCH, error buzzer
    m.crunch(T_BUCKLE, 0.5, 12, k=12); m.crack(T_BUCKLE + 0.02, 0.28, 13, 3); m.thud(T_BUCKLE, 62, 0.45, 0.4, 14); rattle(m, T_BUCKLE + 0.02, 1.2, 12, 2, 0.45)
    for k in range(2): m.tone(T_BUCKLE + 0.04 + k * 0.16, 45, 0.13, 0.10, 'sq', dec=2.0, buf='ui'); m.tone(T_BUCKLE + 0.04 + k * 0.16, 46, 0.13, 0.07, 'saw', dec=2.0, buf='ui')
    tt = 0.95
    while tt < T_LAUNCH: rattle(m, tt, 0.34, 3, int(tt * 10), 0.3); m.creak(tt + 0.2, 0.35, 0.028, 210, int(tt * 7)); tt += 1.55                                              # the load never stops creaking
    slurp(m, T_SLURP - 0.02, 0.36, 0.16); m.creak(E1 + 0.12, 0.4, 0.07, 180, 21)                                                                                      # 02 slurp + straps
    m.creak(S3 - 0.12, 0.22, 0.12, 900, 31); m.clank(S3 - 0.08, 0.16, 32, 1.6); m.thud(T_HUG + 0.2, 110, 0.45, 0.2, 33); rattle(m, T_HUG + 0.18, 1.3, 9, 34, 0.35); slurp(m, E2 + 0.42 if E2 + 0.42 < S3 - 0.2 else S3 + 0.9, 0.3, 0.02)
    m.tick(T_SET, 0.05, 1500); m.thud(T_SET, 240, 0.05, 0.06, 35)                                                                                                     # mug on marble
    m.menu_tick(INV[0], 0.12); [m.tone(INV[0] + 0.05 + k * 0.06, n_, 0.16, 0.085, 'sq', duty=0.25, dec=10, buf='ui') for k, n_ in enumerate((76, 81, 88))]                 # 04 inventory chime
    m.put('fx', sfx.sparkle(0.6, 7, 41), T_THUMB + 0.2, 0.08)
    for k in range(3): m.tick(T_TAP + 0.05 + k * 0.17, 0.24, 1150); m.thud(T_TAP + 0.05 + k * 0.17, 210, 0.13, 0.05, 42 + k)                                            # clipboard taps
    for k, n_ in enumerate((79, 83, 86)): m.tone(T_WAG + 0.05 + k * 0.07, n_, 0.09, 0.11, 'sq', duty=0.25, dec=14, buf='ui')                                            # 05 smug blip
    m.blip(T_TWO + 0.1, 0.10, 88); m.blip(T_TWO + 0.2, 0.10, 91)
    m.whoosh(T_LAUNCH, 0.4, 0.13, 60, 250, 2600); rattle(m, T_LAUNCH + 0.02, 1.0, 10, 61, 0.4)                                                                          # 06 the dodge-roll
    for k, s_ in enumerate(SLAMS):
        m.clank(s_, 0.34, 70 + k, 0.75); m.thud(s_, 54, 0.5, 0.45, 80 + k); m.clank(s_ + 0.07, 0.18, 90 + k, 1.35); rattle(m, s_ + 0.02, 1.35, 14, 100 + k, 0.45)
        h_ = s_ - (T_FEATH - T_ROLL0) / 10; m.thud(h_, 85, 0.22, 0.2, 110 + k); rattle(m, h_, 0.6, 6, 120 + k, 0.25)
    m.put('ui', sfx.sparkle(0.5, 8, 130), T_FEATH - 0.02, 0.12)                                                                                                       # 07 feather, freeze THUD, cursor
    m.thud(T_FEATH + 0.12, 48, 0.6, 0.5, 131); m.clank(T_FEATH + 0.12, 0.2, 132, 0.7); m.clink(T_FEATH + 0.5, 0.035, 133, 1900); m.menu_tick(Q_T0 + 0.04, 0.11)
    for k in range(2): m.tone(T_FEATH + 0.44 + k * 0.12, 47, 0.09, 0.11, 'sq', dec=3, buf='ui')
    BPM = 116; st = 60 / BPM / 2; k = 0; bass = [48, 0, 55, 0, 53, 0, 55, 52]; mel = [72, 0, 76, 79, 0, 76, 74, 0, 77, 0, 81, 79, 0, 77, 76, 74]                        # bouncy shop pluck, stops dead at the feather
    while k * st < T_FEATH - 0.02:
        a = k * st
        if bass[k % 8]: m.tone(a, bass[k % 8] - (0 if (k // 16) % 2 == 0 else 5), st * 0.9, 0.115, 'tri', dec=7, buf='mus')
        if mel[k % 16]: m.tone(a, mel[k % 16] - (0 if (k // 16) % 2 == 0 else 5), st * 0.6, 0.045, 'sq', duty=0.25, dec=11, buf='mus')
        if k % 4 == 2: m.nb(a, 0.035, 2500, 7000, 0.015, 600 + k, buf='mus')
        k += 1
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'ovr', SLUG)
