"""THE UNRENDERED VOID, part 1 / 10: SILENCE (void_ep01_silence, 30 Dec 2026; story + structure by Gemini, pasted by Enes).
Title: What if your RPG world started deleting itself? NO narrator: BARNABY, the KNIGHT and LORD VEX talk (tools/tts/ve01.py, series cast void_series.py).
Set: scenes/void_series/village_square_corrupted (NEW). Series assets: assets/void_series (void_effect, shopkeeper_barnaby, lord_vex_damaged, potion_stall).
Visual joke without sound: a black wireframe wall eats a sunny village, the hero's slash does nothing but delete his own blade, and the final boss asks for a truce.
Baits (CLAUDE.md s.9): Barnaby says "thirteen villages", the board says 14 / 32; pause-and-read board; the 3-row blue choice box; "untextured customers can't buy potions".
    python examples/void_ep01_silence.py timings | TEST=0,3.2,12 python examples/void_ep01_silence.py | PART=qa python examples/void_ep01_silence.py
    bash tools/short_final.sh void_ep01_silence ve1"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.void_series.village_square_corrupted as VQ
from assets.void_series import void_effect as VE
from assets.void_series.shopkeeper_barnaby import BARNABY, barnaby, broom
from assets.void_series.lord_vex_damaged import VEX, vex, greatsword, SWORD_L
from assets.village_folk import FARMER, folk
from assets.clay_pot import clay_pot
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
_slow_quad, _slow_face = hd.quad, hd.face
def _fast_quad(p, col, emit=False):                              # the same maths as engine.quad / hd.face in plain floats (checked: tools/qa/ve1_geo.py SELFTEST=1)
    P = [(float(v[0]), float(v[1]), float(v[2])) for v in p]; (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = P[0], P[1], P[2]; a, b, c = x1 - x0, y1 - y0, z1 - z0; d, e, f = x2 - x0, y2 - y0, z2 - z0
    x, y, z = b * f - c * e, c * d - a * f, a * e - b * d; l = math.sqrt(x * x + y * y + z * z) + 1e-9; m = len(P); sx = sy = sz = 0.0
    for v in P: sx += v[0]; sy += v[1]; sz += v[2]
    return dict(p=P, col=col, emit=emit, n=np.array((x / l, y / l, z / l)), c=np.array((sx / m, sy / m, sz / m)))
def _fast_face(pts, col, inside=None, emit=False, closed=True):
    P = []
    for p in pts:
        p = (float(p[0]), float(p[1]), float(p[2]))
        if not P or max(abs(p[0] - P[-1][0]), abs(p[1] - P[-1][1]), abs(p[2] - P[-1][2])) > 1e-7: P.append(p)
    if len(P) > 2 and max(abs(P[0][0] - P[-1][0]), abs(P[0][1] - P[-1][1]), abs(P[0][2] - P[-1][2])) <= 1e-7: P.pop()
    if len(P) < 3: return None
    q = _fast_quad(P, col, emit); n = q['n']
    if float(n[0]) ** 2 + float(n[1]) ** 2 + float(n[2]) ** 2 < 0.98: return _slow_face(pts, col, inside, emit, closed)      # (nearly) degenerate: the original decides
    if inside is not None:
        c = q['c']
        if n[0] * (c[0] - inside[0]) + n[1] * (c[1] - inside[1]) + n[2] * (c[2] - inside[2]) < 0: q = _fast_quad(P[::-1], col, emit)
        if closed: q['wind'] = 1.0
    return q
hd.quad, hd.face = _fast_quad, _fast_face

SLUG = 'void_ep01_silence'; TITLE = 'What if your RPG world started deleting itself?'
BEATS = [('01_b_stall', 0.08, 2.7, 'frame 0: broom vs knight; the Void turns the right half of the stall grey', ''),
         ('02_b_textures', 5.02, 9.1, 'a villager is touched by a tendril: flat grey, frozen, silent', ''),
         ('03_k_hitbox', 9.42, 12.7, 'heroic slash through the wall: no hitbox, the blade comes back grey', ''),
         ('04_b_thirteen', 14.7, 18.0, 'the notice board: chunks erased 14 / 32', ''),
         ('05_k_vex', 21.6, 24.8, 'crimson eyes in the black, Lord Vex stumbles out', ''),
         ('06_x_truce', 25.4, 31.0, 'he plants the greatsword: the final boss wants a truce', '')]
VOICE, DUR = place_voice_tight(SLUG, {'02_b_textures': 5.02, '03_k_hitbox': 9.42, '04_b_thirteen': 14.70, '05_k_vex': 21.60}, gap=0.30, lead=0.08, last_gap=0.60, end_air=0.12, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - BARNABY + KNIGHT + LORD VEX (synthetic cast, tools/tts/ve01.py)'))
S1, S2, S3, S4, S5, S6 = (VS_[b[0]][0] for b in BEATS); E1, E2, E3, E4, E5, E6 = (VS_[b[0]][1] for b in BEATS)

# ======================= speech envelopes =======================
def _env():
    out = {k: np.zeros(int(DUR * 100) + 40) for k in 'bkx'}
    if not VOICE: return out
    rp = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json'), encoding='utf-8'))
    for c, p in zip(rp['clips'], VOICE):
        y, sr = _sf.read(os.path.join(ROOT, 'projects', SLUG, c['clip'].replace(chr(92), '/'))); y = y if y.ndim == 1 else y.mean(1)
        w = sr // 100; e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]); e = np.convolve(e / (e.max() + 1e-9), np.ones(4) / 4, 'same')
        i0 = max(0, int(round(p[1] * 100))); who = p[0][3]; n = min(len(e), len(out[who]) - i0); out[who][i0:i0 + n] = np.maximum(out[who][i0:i0 + n], e[:n])
    return out
ENV = _env()
def talk(who, t): i = int(t * 100); a = ENV[who]; return float(a[i]) if 0 <= i < len(a) else 0.0

# ======================= beats =======================
def onframe(t): return math.ceil(float(t) * FPS - 1e-6) / FPS     # hard cuts sit exactly on a frame
T_WAIT = word_t('01_b_stall', 'wait', 1.9)                        # he spins round to his stall
T_C2 = onframe(3.66)                                              # whip-pan (hidden cut)
T_GREY = onframe(4.40)                                            # the tendril touches the villager; all music dead for 0.6 s
T_C3 = onframe(E2 + 0.12)
T_DRAW = S3 + 0.42; T_SLASH = word_t('03_k_hitbox', 'dark', S3 + 1.5) + 0.02
T_PULL = E3 - 0.10; T_SEE = T_PULL + 0.34                         # the blade comes back
T_C4 = onframe(S4 - 0.34)
T_C5 = onframe(E4 + 0.80)
T_C6 = onframe(E5 + 0.20)
T_PLANT = T_C6 + 0.42
T_THUMB = word_t('06_x_truce', 'dungeon', S6 + 1.2) - 0.30; T_DROP = word_t('06_x_truce', 'drop', S6 + 3.5); T_NEED = word_t('06_x_truce', 'we', S6 + 4.8)
Q_T0 = max(28.5, T_DROP - 0.45)
TITLE_T1, BADGE_T1 = 3.20, 3.60
BOX_T = (T_GREY + 0.02, T_C3)
NULL_T = (T_SLASH + 0.10, T_C4 - 0.45)
BOARD_READ = (S4 - 0.1, S4 + 2.0)
POPUPS = [('title + part badge', 0.0, BADGE_T1), ('silent speech box', *BOX_T), ('no hitbox card', *NULL_T), ('closing question', Q_T0, DUR)]

# ======================= the void front =======================
def adv(t):
    if t < T_C2: return 0.80 - 0.80 * motion.ease_out(seg01(t, -0.35, 2.3)) + 0.05 * math.sin(5 * t)
    if t < T_C4: return -0.02 * (t - T_C2)
    if t < T_C5: return 0.12 - 0.05 * (t - T_C4)
    return 0.0
def wall_at(t): nm = 'base' if t < T_C4 else 'board' if t < T_C5 else 'arrive'; return VE.Wall(VQ.path(adv(t), nm), seed=1)
def stall_d(t): u = seg01(t, -0.25, 2.2); return 1.30 - 0.62 * (math.floor(u * 9) + sm(min(1, (u * 9 % 1) * 2.2))) / 9
def board_d(t): return 1.36 - 0.24 * sm(seg01(t, BOARD_READ[1] - 0.4, T_C5))

# ======================= helpers =======================
A_ = body.arm; mir = body.mirror
def Lh(*a, **k): return mir(A_(*a, **k))
class Shots:
    """one body.Performer per camera shot: no blend, head lag or face lag leaks over a hard cut"""
    def __init__(self, spec, keys, cuts, seed):
        self.c = [-9.0] + sorted(cuts); self.p = []
        for a, b in zip(self.c, self.c[1:] + [1e9]):
            ks = [k for k in keys if a - 1e-6 <= k[0] < b - 1e-6]; self.p.append(body.Performer(spec, [(a - 5.0 if a > 0 else ks[0][0],) + tuple(ks[0][1:])] + ks[1:], seed=seed) if ks else None)
    def at(self, t, **kw): i = max(k for k, c in enumerate(self.c) if t >= c - 1e-6); return (self.p[i] or self.p[i - 1]).at(t, **kw)
def slerp_keys(keys, t, hard=()):
    if t <= keys[0][0]: return nz(V(keys[0][1]))
    for (a, da), (b, db) in zip(keys, keys[1:]):
        if a <= t < b:
            u = (t - a) / max(1e-6, b - a); u = u * u if b in hard else sm(u); x, y = nz(V(da)), nz(V(db)); om = math.acos(max(-1, min(1, float(x @ y))))
            return x if om < 1e-4 else nz((x * math.sin((1 - u) * om) + y * math.sin(u * om)) / math.sin(om))
    return nz(V(keys[-1][1]))
ST2 = dict(rf=(0.15, 0.075, 0.05), lf=(-0.15, 0.075, -0.02))

# ======================= Barnaby =======================
B1 = (0.42, 0.54); B2 = (-1.80, 4.98); B3 = (-1.22, 4.55); B5 = (-0.86, 3.74)
BW2 = Walker([(T_GREY + 0.10, (-2.35, 4.55)), (S2 + 0.10, B2)], 0.24, yaw0=PI / 2)
BW4 = Walker([(T_C4 - 0.6, (-0.08, 4.42)), (T_C5 - 0.75, (-0.71, 4.30))], 0.17, yaw0=PI / 2)
def b_on(t): return t < T_C2 or T_GREY + 0.08 <= t < T_C6
def bwhere(t):
    if t < T_C2: return B1, angl(PI + 0.72, PI / 2 + 0.52, sm(seg01(t, T_WAIT - 0.14, T_WAIT + 0.42))), None, 0.0
    if t < T_C3: b, y, ph, ww = BW2.state(t); return (b[0], b[2]), angl(y, PI / 2 + 0.62, sm(seg01(t, S2 - 0.25, S2 + 0.15))), ph, ww
    if t < T_C4: return B3, PI / 2 + 0.35, None, 0.0
    if t < T_C5: b, y, ph, ww = BW4.state(t); return (b[0], b[2]), PI / 2 + 0.52, (-ph if ph is not None else None), ww        # walks backwards
    u = sm(seg01(t, T_OUT - 0.15, T_OUT + 0.40)); a, b = V((-1.06, 4.34)), V(B5); p = a + (b - a) * u; return (float(p[0]), float(p[1])), PI / 2 - 0.25, None, 0.0
B_SHOUT = dict(ST2, l=Lh(0.34, 0.12, 0.24, palm=(-1, 0, 0.1), pole=(1, -0.5, -0.4), fingers='grip'), r=A_(0.20, 0.06, 0.37, palm=(0, -1, 0), pole=(1, -0.8, -0.3), fingers='point'), lean=0.12, twist=-0.06, head=(0.0, 0.0, 0.05), face=('angry', dict(open=0.5)), osc=[('lhc', 1, 0.06, 3.6), ('rhc', 1, 0.05, 3.6), ('head', 0, 0.05, 3.2), ('pel', 1, 0.012, 3.6)])
B_LUNGE = dict(B_SHOUT, l=Lh(0.34, 0.20, 0.28, palm=(-1, 0, 0.1), pole=(1, -0.5, -0.4), fingers='grip'), r=A_(0.18, 0.10, 0.39, palm=(0, -1, 0), pole=(1, -0.8, -0.3), fingers='point'), lean=0.18, head=(0.05, 0.02, -0.06))
B_HORROR = dict(ST2, l=Lh(0.27, -0.02, 0.24, palm=(-1, 0, 0.1), pole=(1, -0.5, -0.4), fingers='grip'), r=A_(0.27, -0.06, 0.36, palm=(0, 0, 1), pole=(1, -0.8, -0.4), fingers='spread'), lean=-0.10, head=(0.05, -0.08, 0.06), face=('shocked', dict(eyesR=1.4, eyesL=1.4, open=0.7)), osc=[('rhc', 0, 0.025, 6.0), ('pel', 0, 0.012, 7.0), ('head', 2, 0.05, 4.0)])
B_HORROR2 = dict(B_HORROR, r=A_(0.22, -0.10, 0.40, palm=(0, 1, 0), pole=(1, -0.8, -0.3), fingers='open'), lean=0.04, head=(0.10, 0.02, -0.08), face=('scared', dict(open=0.5)))
B_RUNIN = dict(r=A_(0.27, 0.05, 0.26, palm=(-1, 0, 0), pole=(1, -0.5, -0.6), fingers='spread'), l=Lh(0.27, 0.0, 0.24, palm=(-1, 0, 0), pole=(1, -0.5, -0.6), fingers='spread'), lean=0.12, head=(0.0, -0.04, 0.0), face='shocked')
B_WAVEF = dict(ST2, l=Lh(0.18, 0.20, 0.35, palm=(0, 0, 1), pole=(1, -0.7, -0.3), fingers='open'), r=A_(0.30, -0.14, 0.26, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='spread'), lean=0.06, head=(0.0, 0.0, 0.05), face=('shocked', dict(eyesR=1.35, eyesL=1.35)), osc=[('lhc', 0, 0.09, 2.6), ('head', 2, 0.05, 2.2)])
B_THROAT = dict(B_WAVEF, r=A_(0.04, -0.02, 0.18, palm=(0, 0, -1), pole=(1, -0.9, 0.0), fingers='open', wrist=(-0.3, 0.0)), l=Lh(0.30, 0.10, 0.34, palm=(0, 1, 0), pole=(1, -0.8, -0.3), fingers='open'), head=(-0.15, -0.05, -0.08), face=('scared', dict(open=0.4)), osc=[('lhc', 1, 0.05, 3.0), ('head', 0, 0.05, 2.6)])
B_MONEY = dict(ST2, r=A_(0.29, 0.10, 0.34, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='pinch'), l=Lh(0.30, 0.10, 0.34, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='pinch'), lean=0.04, head=(0.42, -0.02, 0.06), face=('angry', dict(open=0.4)), osc=[('rhc', 1, 0.05, 3.4), ('lhc', 1, 0.05, 3.4), ('head', 0, 0.04, 2.6)])
B_PULLH = dict(body.GESTURES['shocked'], lean=0.02, head=(0.30, 0.04, 0.08), face=('sad', dict(open=0.5)))
B_COWER = dict(ST2, r=A_(0.10, 0.10, 0.22, palm=(-0.5, 0, -0.6), pole=(1, -0.7, 0.0), fingers='fist'), l=Lh(0.10, 0.10, 0.22, palm=(-0.5, 0, -0.6), pole=(1, -0.7, 0.0), fingers='fist'), crouch=0.05, lean=0.08, head=(0.0, 0.0, 0.0), face='scared', osc=[('pel', 0, 0.010, 8.0), ('head', 2, 0.05, 1.8)])
B_THIRT = dict(r=A_(0.34, 0.02, 0.28, palm=(0, 0, 1), pole=(1, -0.7, -0.2), fingers='spread'), l=Lh(0.27, 0.20, 0.26, palm=(0, 0, 1), pole=(1, -0.7, -0.2), fingers='spread'), lean=-0.04, head=(0.30, -0.04, 0.05), face=('scared', dict(open=0.5)), osc=[('rhc', 1, 0.05, 3.2), ('lhc', 1, 0.05, 3.2), ('head', 0, 0.05, 2.8), ('pel', 0, 0.008, 8.0)])
B_ROAD = dict(B_THIRT, r=A_(0.34, 0.10, 0.34, palm=(0, -1, 0), pole=(1, -0.8, -0.3), fingers='point'), l=Lh(0.17, 0.27, 0.06, palm=(-1, 0, 0), pole=(1, 0.0, -0.3), fingers='spread'), head=(0.10, -0.02, -0.06), face=('shocked', dict(open=0.5)))
B_FREEZE = dict(B_COWER, lean=-0.06, head=(0.05, -0.06, 0.0), face=('shocked', dict(eyesR=1.45, eyesL=1.45)))
B_HIDE = dict(r=A_(0.16, 0.10, 0.40, palm=(-0.4, 0, 1), pole=(1, -0.7, -0.2), fingers='grip'), l=Lh(0.16, 0.06, 0.36, palm=(-0.4, 0, 1), pole=(1, -0.7, -0.2), fingers='grip'), rf=(0.16, 0.075, 0.10), lf=(-0.16, 0.075, -0.12), crouch=0.24, lean=0.20, head=(0.30, -0.12, -0.12), face=('scared', dict(eyesR=1.4, eyesL=1.4)), osc=[('pel', 0, 0.010, 8.0), ('head', 2, 0.05, 1.3)])
w2 = lambda w, d: word_t('02_b_textures', w, S2 + d)
_FT = []                                                         # Vex's footfalls, filled below
VW = Walker([(T_C5 - 0.30, (1.36, 8.55)), (S5 - 0.15, (0.80, 5.42))], 0.36, yaw0=PI)
def _falls():
    out = []; last = None
    for i in range(int((T_C5 - 0.3) * 200), int(S5 * 200)):
        ph = VW.state(i / 200)[2]
        if ph is None: continue
        k = math.floor(ph / PI + 0.5)
        if last is not None and k != last: out.append(i / 200)
        last = k
    return out + [S5 - 0.12]
FALLS = [E4 + 0.22] + _falls(); T_OUT = next(t for t in np.arange(T_C5, S5, 0.02) if VE.Wall(VQ.path(0.0, 'arrive'), seed=1).side([(VW.state(t)[0][0], 0, VW.state(t)[0][2] - 0.2)])[0] > 0)
BPERF = Shots(BARNABY, [(-5.0, B_SHOUT), (word_t('01_b_stall', 'my', 1.0) - 0.15, B_LUNGE, dict(blend=0.30)), (T_WAIT - 0.12, B_HORROR, dict(blend=0.48)), (E1 + 0.10, B_HORROR2, dict(blend=0.45)),
                        (T_C2, B_RUNIN, dict(blend=0.02)), (S2 - 0.10, B_WAVEF, dict(blend=0.46)), (w2('and', 1.0) - 0.05, B_THROAT, dict(blend=0.40)), (w2('untextured', 2.4) - 0.22, B_MONEY, dict(blend=0.40)), (w2('potions', 3.6) - 0.15, B_PULLH, dict(blend=0.36)),
                        (T_C3, B_COWER, dict(blend=0.02)), (T_SLASH - 0.1, B_FREEZE, dict(blend=0.3)), (T_SEE + 0.4, B_COWER, dict(blend=0.4)),
                        (T_C4, B_THIRT, dict(blend=0.02)), (word_t('04_b_thirteen', 'even', S4 + 1.6) - 0.10, B_ROAD, dict(blend=0.40)), (FALLS[0] + 0.02, B_FREEZE, dict(blend=0.22)),
                        (T_C5, B_COWER, dict(blend=0.02)), (T_OUT - 0.15, B_HIDE, dict(blend=0.45))], (T_C2, T_C3, T_C4, T_C5), 41)
_BD = [(-0.2, (0.06, 0.96, 0.10)), (0.16, (-0.46, 0.86, 0.22)), (0.42, (0.04, 0.96, 0.14)), (0.70, (-0.48, 0.85, 0.22)), (0.98, (0.04, 0.96, 0.12)), (1.28, (-0.46, 0.86, 0.22)), (1.55, (0.00, 0.98, 0.14)), (T_WAIT - 0.05, (-0.10, 0.98, 0.10)), (T_WAIT + 0.45, (-0.30, 0.95, 0.10)), (E1 + 0.4, (-0.42, 0.90, 0.12)), (T_C2, (-0.36, 0.92, 0.18))]
_BC = {}
def barnaby_faces(t):
    key = round(t, 5)
    if key in _BC: return _BC[key]
    b, yaw, ph, ww = bwhere(t); P = BPERF.at(t, talk=talk('b', t)) if ph is None else BPERF.at(t, talk=talk('b', t), walk=ph, stride=0.24 if t < T_C3 else 0.17, walk_w=ww)
    P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw; Q = barnaby(P); X = []; P['_br'] = None
    if t < T_C2: g = P.get('_lgrip'); g = grip_pt(P, 'l', 0.05, 0.0) if g is None else np.asarray(g, float); d = hd.Ry(yaw) @ slerp_keys(_BD, t); X += broom(g, d, hd.Ry(yaw) @ V((0, 0, 1.0))); P['_br'] = (g, d)
    if len(_BC) > 6: _BC.clear()
    _BC[key] = (Q, X, P); return _BC[key]

# ======================= the villager =======================
V0, V1 = (0.42, 6.15), (-0.90, 5.32)
WV = Walker([(T_C2 - 0.55, V0), (T_GREY + 0.10, V1)], 0.42, yaw0=-2.13)
V_RUN = dict(r=A_(0.30, 0.02, 0.30, palm=(-1, 0, 0), pole=(1, -0.5, -0.6), fingers='spread'), l=Lh(0.44, 0.02, -0.10, palm=(0, 0, 1), pole=(0.6, -0.8, -0.5), fingers='spread'), lean=0.20, head=(0.05, -0.12, 0.0), face=('scared', dict(eyesR=1.4, eyesL=1.4)), osc=[('head', 0, 0.10, 2.0)])
VPERF = body.Performer(FARMER, [(-5.0, V_RUN)], seed=9)
_VC = {}
def v_on(t): return T_C2 <= t < T_C5
def villager_faces(t):
    tt = min(t, T_GREY); mo = 0.0 if t < T_GREY else math.floor(seg01(t, T_GREY + 0.10, T_GREY + 0.38) * 4) / 4; key = (round(tt, 5), mo)
    if key in _VC: return _VC[key]
    b, y, ph, ww = WV.state(tt); P = VPERF.at(tt, talk=0.15 + 0.85 * mo, walk=ph, stride=0.42, walk_w=ww); P['base'] = b; P['yaw'] = y; Q = folk(FARMER, P); W_ = []
    if t >= T_GREY: Q = VE.kill(Q); W_ = [VE.wires(VE.edges(Q, 23), (120, 150, 136))]
    if len(_VC) > 8: _VC.clear()
    _VC[key] = (Q, W_, P); return _VC[key]
_TP = None
def tendril(t):
    """reaches out of the wall, brushes his shoulder at T_GREY, curls back"""
    global _TP
    if not (T_C2 <= t < T_GREY + 1.3): return [], []
    if _TP is None: P = villager_faces(T_GREY)[2]; _TP = np.asarray(P['_lsh'], float) + V((0.05, 0.07, 0.02))
    a = V((1.10, 1.55, 6.10)); u = motion.ease_out(seg01(t, T_C2 - 0.1, T_GREY)) * (1 - sm(seg01(t, T_GREY + 0.25, T_GREY + 1.25))); e = a + (_TP - a) * max(0.06, u)
    m1 = a + (e - a) * 0.35 + V((0, 0.30 * math.sin(2.6 * t) * u, 0.12)); m2 = a + (e - a) * 0.72 + V((0.02, 0.26 * math.sin(2.6 * t + 1.9) * u * (1 - 0.7 * u), -0.10)); return VE.tendril([a, m1, m2, e], 0.13, 0.022, t)

# ======================= the knight =======================
K1 = (-0.47, 0.34); K3 = (-0.04, 3.62); K5 = (-0.36, 3.94); K6 = (-0.44, 4.34)
KW3 = Walker([(T_C3 - 0.25, (-0.62, 3.70)), (S3 + 0.55, (0.02, 3.66))], 0.26, yaw0=PI / 2)
KW4 = Walker([(T_C4 - 0.6, (0.62, 4.36)), (T_C5 - 0.70, (0.10, 4.22))], 0.17, yaw0=PI / 2)
def kwhere(t):
    if t < T_C2: u = sm(seg01(t, T_WAIT + 0.10, T_WAIT + 0.7)); return (K1[0] - 0.05 * u, K1[1]), angl(PI - 0.72, PI - 1.00, u), None, 0.0
    if t < T_C4:
        b, y, ph, ww = KW3.state(t); x = b[0] + 0.20 * sm(seg01(t, T_SLASH - 0.12, T_SLASH + 0.16)) - 0.56 * sm(seg01(t, T_PULL - 0.10, T_PULL + 0.42)); return (x, b[2]), PI / 2 - 0.02 + 0.40 * sm(seg01(t, T_SLASH + 0.35, T_SLASH + 0.8)), ph, ww
    if t < T_C5: b, y, ph, ww = KW4.state(t); return (b[0], b[2]), PI / 2 + 0.30, (-ph if ph is not None else None), ww
    if t < T_C6: return K5, PI / 2 - 0.10 - 0.28 * sm(seg01(t, T_C5 + 0.2, T_OUT)), None, 0.0
    return K6, 0.62, None, 0.0
def k_on(t): return t < T_C2 or t >= T_C3
K_POT = dict(ST2, r=A_(0.13, -0.10, 0.30, palm=(-1, 0.1, 0), pole=(1, -0.6, -0.5), fingers='open'), l=Lh(0.13, -0.10, 0.30, palm=(-1, 0.1, 0), pole=(1, -0.6, -0.5), fingers='open'), lean=-0.06, head=(0.16, -0.05, 0.08), face=('laughing', dict(eyesR=0.85, eyesL=0.85)), osc=[('head', 2, 0.06, 2.4), ('pel', 1, 0.010, 3.0), ('rhc', 1, 0.02, 2.4), ('lhc', 1, 0.02, 2.4)])
K_POT2 = dict(K_POT, lean=-0.14, head=(0.10, -0.10, -0.06), face=('smug', dict(eyesR=0.8, eyesL=0.8)))
K_POT3 = dict(K_POT, lean=-0.10, head=(0.30, -0.12, 0.0), face=('shocked', dict(eyesR=1.4, eyesL=1.4, open=0.3)), osc=[('head', 2, 0.04, 3.0), ('pel', 0, 0.010, 6.0)])
K_REACH = dict(r=A_(0.24, 0.32, -0.06, palm=(-0.6, 0, -0.6), pole=(1, 0.2, -0.2), fingers='grip'), l=Lh(0.36, 0.06, 0.26, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='open'), lean=-0.05, head=(0.25, -0.10, 0.04), face='proud')
K_UP = dict(r=A_(0.33, 0.42, -0.10, palm=(-1, 0, 0.2), pole=(1, 0.1, -0.4), fingers='grip'), l=Lh(0.32, 0.02, 0.22, palm=(0, 0, 1), fingers='open'), lean=-0.08, twist=-0.12, head=(0.10, -0.04, 0.0), face=('determined', dict(open=0.3)))
K_HIT = dict(r=A_(0.10, 0.02, 0.44, palm=(-0.2, -1, 0), pole=(1, -0.6, -0.4), fingers='grip'), l=Lh(0.34, -0.08, -0.04, fingers='open'), lean=0.20, twist=0.16, head=(0.05, 0.0, 0.0), face=('angry', dict(open=0.4)))
K_HUH = dict(r=A_(0.16, -0.04, 0.42, palm=(-0.4, -1, 0), pole=(1, -0.6, -0.4), fingers='grip'), l=Lh(0.32, 0.12, 0.30, palm=(0, 1, 0), pole=(1, -0.8, -0.4), fingers='open'), lean=0.04, head=(0.45, -0.16, 0.10), face=('shocked', dict(eyesR=1.35, eyesL=1.35, open=0.3)), osc=[('head', 0, 0.09, 1.7), ('lhc', 1, 0.05, 2.6), ('rhc', 1, 0.015, 2.0)])
K_STARE = dict(r=A_(0.18, 0.02, 0.38, palm=(-1, 0, 0), pole=(1, -0.7, -0.4), fingers='grip'), l=Lh(0.26, 0.14, 0.32, palm=(-0.3, 0, 1), pole=(1, -0.8, -0.3), fingers='spread'), lean=-0.08, head=(-0.10, -0.24, 0.06), face=('shocked', dict(eyesR=1.45, eyesL=1.45, open=0.25)), osc=[('head', 1, 0.05, 1.6), ('lhc', 0, 0.02, 3.0), ('pel', 0, 0.008, 5.0)])
K_BACKUP = dict(r=A_(0.22, -0.04, 0.32, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='grip'), l=Lh(0.32, 0.04, 0.24, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='open'), lean=-0.05, head=(0.0, -0.04, 0.0), face='scared', osc=[('head', 0, 0.12, 1.1), ('rhc', 1, 0.02, 2.6)])
K_READB = dict(K_BACKUP, head=(-0.75, -0.26, 0.05), face=('shocked', dict(eyesR=1.2, eyesL=1.2)))
K_LISTEN = dict(K_BACKUP, lean=-0.02, head=(0.10, -0.06, 0.0), face=('shocked', dict(eyesR=1.4, eyesL=1.4)))
GUARD = dict(rf=(0.19, 0.075, -0.16), lf=(-0.15, 0.075, 0.24), crouch=0.10)
K_WARY = dict(GUARD, crouch=0.04, r=A_(0.22, 0.02, 0.34, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='grip'), l=Lh(0.32, 0.02, 0.26, palm=(0, 0, 1), pole=(1, -0.8, -0.3), fingers='open'), lean=0.02, head=(0.10, -0.06, 0.0), face=('scared', dict(eyesR=1.2, eyesL=1.2)), osc=[('rhc', 1, 0.014, 3.0), ('head', 0, 0.05, 1.2)])
K_GUARD = dict(GUARD, crouch=0.16, r=A_(0.17, 0.02, 0.33, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='grip'), l=Lh(0.34, 0.10, 0.10, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread'), lean=0.14, head=(0.30, -0.10, 0.0), face=('shocked', dict(open=0.4)), osc=[('rhc', 1, 0.020, 2.6), ('pel', 1, 0.012, 2.6), ('head', 2, 0.03, 1.8)])
K_ACCUSE = dict(K_GUARD, l=Lh(0.24, 0.16, 0.44, palm=(0, -1, 0), pole=(1, -0.7, -0.3), fingers='point'), face=('angry', dict(open=0.4)))
K_LETSGO = dict(K_GUARD, l=Lh(0.30, 0.30, 0.20, palm=(-0.4, 0, 1), pole=(1, -0.5, -0.3), fingers='fist'), lean=0.18, face=('laughing', dict(eyesR=1.1, eyesL=1.1)), osc=[('lhc', 1, 0.05, 3.0), ('pel', 1, 0.02, 3.0), ('rhc', 1, 0.02, 3.0)])
K_HOLD = dict(K_GUARD, r=A_(0.18, -0.10, 0.34, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='grip'), crouch=0.06, head=(0.05, -0.16, 0.0), lean=0.06, face='shocked')
K_LOWER = dict(ST2, r=A_(0.20, -0.30, 0.24, palm=(-1, 0, 0), pole=(1, -0.3, -0.7), fingers='grip'), l=Lh(0.28, -0.34, 0.08, fingers='relaxed'), crouch=0.02, lean=0.0, head=(0.05, -0.20, 0.08), face='shocked', osc=[('head', 2, 0.05, 1.3), ('pel', 0, 0.012, 1.0)])
KPERF = Shots(KS, [(-5.0, K_POT), (word_t('01_b_stall', 'away', 0.8) - 0.1, K_POT2, dict(blend=0.35)), (T_WAIT + 0.12, K_POT3, dict(blend=0.30)),
                   (T_C3, K_REACH, dict(blend=0.02)), (T_DRAW + 0.04, K_UP, dict(blend=0.36)), (T_SLASH - 0.12, K_HIT, dict(blend=0.14)), (T_SLASH + 0.34, K_HUH, dict(blend=0.40)), (T_PULL - 0.06, K_STARE, dict(blend=0.40)),
                   (T_C4, K_BACKUP, dict(blend=0.02)), (S4 + 0.55, K_READB, dict(blend=0.45)), (S4 + 1.7, K_BACKUP, dict(blend=0.45)), (FALLS[0] + 0.04, K_LISTEN, dict(blend=0.25)),
                   (T_C5, K_WARY, dict(blend=0.02)), (T_OUT - 0.05, K_GUARD, dict(blend=0.30)), (word_t('05_k_vex', 'you', S5 + 0.8) - 0.15, K_ACCUSE, dict(blend=0.34)), (word_t('05_k_vex', "i'm", S5 + 1.8) - 0.15, K_LETSGO, dict(blend=0.36)),
                   (T_C6, K_HOLD, dict(blend=0.02)), (T_DROP + 0.45, K_LOWER, dict(blend=0.75))], (T_C2, T_C3, T_C4, T_C5, T_C6), 71)
def LW(x, y, z): return tuple(hd.Ry(-0.62) @ V((x, y, z)))          # world direction -> the knight's yaw frame in scene 6
SHEATH = nz(V((-0.42, -0.90, -0.05))); BLADE = 1.06; EAT = 0.345
_SD = [(T_DRAW, SHEATH), (T_DRAW + 0.22, (0.10, 0.52, -0.85)), (T_SLASH - 0.14, (0.16, 0.62, -0.77)), (T_SLASH, (-0.05, 0.30, 0.95)), (T_SLASH + 0.12, (-0.10, -0.16, 0.98)), (T_PULL - 0.06, (-0.06, -0.02, 1.0)), (T_PULL + 0.40, (-0.52, 0.60, 0.60)), (T_C4 - 0.01, (-0.50, 0.66, 0.56)),
       (T_C4, (0.10, 0.80, 0.58)), (T_C5 - 0.01, (0.12, 0.74, 0.66)), (T_C5, (0.02, 0.985, 0.17)), (T_OUT - 0.05, (0.02, 0.985, 0.17)), (T_OUT + 0.28, (-0.02, 0.985, 0.17)), (T_C6 - 0.01, (0.0, 0.99, 0.14)), (T_C6, LW(-0.05, 0.995, 0.05)), (T_DROP + 0.40, LW(-0.05, 0.995, 0.05)), (T_DROP + 0.80, LW(-0.10, 0.25, 0.96)), (T_DROP + 1.20, LW(-0.16, -0.80, 0.55)), (DUR, LW(-0.18, -0.82, 0.50))]
_KC = {}
def knight_faces(t):
    key = round(t, 5)
    if key in _KC: return _KC[key]
    b, yaw, ph, ww = kwhere(t); P = KPERF.at(t, talk=talk('k', t)) if ph is None else KPERF.at(t, talk=talk('k', t), walk=ph, stride=0.26 if t < T_C4 else 0.17, walk_w=ww); P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw
    K = knight_q(P); X = []; Wi = []; Ry_ = hd.Ry(yaw); g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); P['_sw'] = None; fr_ = EAT if t >= T_SLASH + 0.05 else 0.0
    if T_DRAW <= t: d = Ry_ @ slerp_keys(_SD, t, (T_SLASH,)); up = V((0.15, 0, -1.0)) if t >= T_C6 else P['_rpalm'] if abs(float(nz(P['_rpalm']) @ d)) < 0.93 else P['_RW'] @ V((1.0, 0, 0)); Q, Wi = VE.eaten_sword(g, d, up, BLADE, 1.25, fr_); X += Q; P['_sw'] = (g, d)
    else: R = P['_RW']; X += VE.eaten_sword(P['_chest'] + R @ V((0.19, 0.19, -0.18)), R @ SHEATH, R @ V((0, 0, -1.0)), 0.96, 1.25)[0]
    if t < T_C2: m = (np.asarray(P['_rwrist'], float) + np.asarray(P['_lwrist'], float)) / 2 + P['_RW'] @ V((0, -0.10, 0.085)); X += clay_pot(m, 0.46, yaw + 0.4); P['_pot'] = m
    if len(_KC) > 6: _KC.clear()
    _KC[key] = (K, X, P, Wi); return _KC[key]

# ======================= Lord Vex =======================
X6 = (0.50, 5.42); YX6 = PI + 0.30
def x_on(t): return t >= T_C5
def xwhere(t):
    if t < T_C6: b, y, ph, ww = VW.state(t); return (b[0], b[2]), PI + 0.16 + 0.14 * sm(seg01(t, S5 - 0.2, S5 + 0.3)), ph, ww
    return X6, YX6, None, 0.0
DRAGR = A_(0.27, -0.33, -0.02, palm=(-1, 0, 0), pole=(1, 0.0, -0.8), fingers='grip')
X_STAG = dict(r=DRAGR, l=Lh(0.14, -0.16, 0.24, palm=(0, 0, -1), pole=(1, -0.6, -0.3), fingers='claw', wrist=(-0.3, 0.0)), lean=0.24, head=(0.0, -0.10, 0.10), osc=[('head', 2, 0.07, 1.3), ('pel', 0, 0.03, 1.3)])
X_PANT = dict(rf=(0.19, 0.075, 0.10), lf=(-0.19, 0.075, -0.10), r=DRAGR, l=Lh(0.22, -0.34, 0.18, palm=(-1, 0, 0.2), pole=(1, -0.2, -0.7), fingers='claw'), lean=0.20, crouch=0.05, head=(0.05, -0.12, 0.06), osc=[('lean', None, 0.045, 0.9), ('head', 1, 0.05, 0.9)])
X_LIFT = dict(X_PANT, r=A_(0.26, 0.20, 0.36, palm=(-1, 0, 0), pole=(1, -0.5, -0.4), fingers='grip'), lean=-0.04, head=(0.0, -0.02, 0.0), osc=[])
X_LEAN = dict(X_PANT, r=A_(0.26, 0.02, 0.38, palm=(-1, 0, 0), pole=(1, -0.6, -0.4), fingers='grip'), lean=0.12, crouch=0.03, head=(0.16, 0.02, 0.0), osc=[('lean', None, 0.03, 0.8), ('head', 2, 0.04, 1.0), ('lhc', 1, 0.02, 2.0)])
X_THUMB = dict(X_LEAN, l=Lh(0.35, 0.20, 0.10, palm=(-0.75, 0.0, -0.65), pole=(1, -0.8, -0.2), fingers='thumbs_up'), lean=0.06, head=(0.10, -0.04, -0.08), osc=[('lhc', 2, 0.035, 2.6), ('lhc', 0, 0.008, 9.0), ('head', 2, 0.03, 1.2), ('lean', None, 0.02, 0.8)])
X_PALM = dict(X_LEAN, l=Lh(0.31, -0.04, 0.30, palm=(0, -1, 0.1), pole=(1, -0.8, -0.3), fingers='open'), head=(0.14, 0.06, 0.04), osc=[('lhc', 1, 0.035, 2.4), ('head', 2, 0.03, 1.2), ('lean', None, 0.02, 0.8)])
X_TALK = dict(X_LEAN, l=Lh(0.27, -0.02, 0.32, palm=(0, 1, 0.2), pole=(1, -0.8, -0.3), fingers='open'), lean=0.16, head=(0.16, 0.08, 0.0), osc=[('lhc', 1, 0.03, 2.0), ('head', 1, 0.05, 1.6), ('lean', None, 0.02, 0.8)])
XPERF = Shots(VEX, [(T_C5, X_STAG), (S5 - 0.10, X_PANT, dict(blend=0.45)), (T_C6, X_LIFT, dict(blend=0.02)), (T_PLANT - 0.12, X_LEAN, dict(blend=0.12)), (T_THUMB - 0.12, X_THUMB, dict(blend=0.62)), (T_DROP - 0.25, X_PALM, dict(blend=0.42)), (T_NEED - 0.15, X_TALK, dict(blend=0.36))], (T_C5, T_C6), 23)
_XD = [(T_C5 - 1, (0.10, -0.50, -0.86)), (T_C6 - 0.01, (0.10, -0.50, -0.86))]
PLANT = V((X6[0] - 0.36, 1.36, X6[1] - 0.30))                    # where the hilt ends up (world); 0.22 m of blade in the cobbles
_XC = {}
def vex_faces(t):
    key = round(t, 5)
    if key in _XC: return _XC[key]
    b, yaw, ph, ww = xwhere(t); P = XPERF.at(t) if ph is None else XPERF.at(t, walk=ph, stride=0.36, walk_w=ww); P['base'] = (b[0], 0.0, b[1]); P['yaw'] = yaw; tk = talk('x', t); P['head'] = tuple(V(P.get('head', (0, 0, 0)), float) + V((0, 0.10 * (tk - 0.3) if t >= S6 else 0, 0)))
    if t >= T_C6: set_hand(VEX, P, 'r', PLANT + V((0, 0.13 * (1 - seg01(t, T_PLANT - 0.12, T_PLANT) ** 2), 0)), 1.0, 'grip')
    Q, Wi = vex(P, eyes=(0.62 + 0.75 * tk) if t >= S6 - 0.1 else 0.95 + 0.15 * math.sin(9 * t), eaten=0.55); g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.06, 0.0) if g is None else np.asarray(g, float)
    if t < T_C6: d = hd.Ry(yaw) @ nz(V((0.10, 0, -1.0))); gy = max(0.1, g[1] - 0.05); s = min(0.98, gy / SWORD_L); d = nz(d * math.sqrt(1 - s * s) + V((0, -s, 0))); up = hd.Ry(yaw) @ V((1.0, 0, 0.1))
    else:                                                       # held at a slant, tip just above the cobbles, driven upright at T_PLANT
        d = nz(V((0.02, -1.0, -0.03))); up = V((0.30, 0, -1.0)); a_ = math.acos(min(1.0, (g[1] - 0.04) / SWORD_L)) * (1 - seg01(t, T_PLANT - 0.12, T_PLANT) ** 2) if t < T_PLANT else 0.0
        if a_ > 0: d = nz(d * math.cos(a_) + nz(V((0.25, 0, -1.0))) * math.sin(a_))
    X = greatsword(g, d, up)[0]; P['_sw'] = (g, d)
    if len(_XC) > 6: _XC.clear()
    _XC[key] = (Q, X, P, Wi); return _XC[key]

# ======================= camera =======================
SH_HOOK = shot((0.0, 1.46, -1.30), (0.06, 1.17, 0.42), 53, 0.016, 0.03)
SH_SIL = shot((-1.46, 1.52, 2.85), (-1.17, 1.22, 5.2), 50, 0.012, 0.03)
SH_NULL = shot((-0.12, 1.50, 1.62), (0.16, 1.30, 3.65), 50, 0.012, 0.03)
SH_BLADE = shot((-0.10, 1.52, 1.72), (0.10, 1.42, 3.65), 48, 0.014, 0.03)
SH_BOARD = shot((-0.12, 1.92, 2.35), (0.02, 1.62, 5.0), 51, 0.012, 0.03)
SH_ARR = shot((-0.14, 1.45, 1.62), (0.10, 1.42, 5.2), 52, 0.010, 0.03)
SH_ARR2 = shot((-0.16, 1.46, 1.78), (0.06, 1.40, 5.2), 52, 0.010, 0.03)
SH_TRUCE = shot((-0.14, 1.64, 2.78), (0.12, 1.52, 5.42), 51, 0.022, 0.015)
CAM = CamPath([(0, 0, SH_HOOK), (T_C2, T_C2, SH_SIL), (T_C3, T_C3, SH_NULL), (T_SLASH + 0.5, T_SLASH + 1.4, SH_BLADE), (T_C4, T_C4, SH_BOARD), (T_C5, T_C5, SH_ARR), (T_OUT, T_OUT + 0.9, SH_ARR2), (T_C6, T_C6, SH_TRUCE)])
WHIP = 0.17
def whip_k(t):
    """signed whip-pan angle: accelerates out of shot 1, brakes into shot 2"""
    if T_C2 - WHIP <= t < T_C2: return -0.85 * seg01(t, T_C2 - WHIP, T_C2) ** 2
    if T_C2 <= t < T_C2 + WHIP: return 0.85 * (1 - seg01(t, T_C2, T_C2 + WHIP)) ** 2
    return 0.0
SHAKES = [(0.0, 0.03), (T_GREY, 0.012), (T_PLANT, 0.055)] + [(f, 0.022 + 0.030 * min(1, max(0, (f - T_C5 + 0.8) / 2.4))) for f in FALLS]
def cam_at(t):
    sh = CAM(t); a = whip_k(t)
    if a: c, g = np.array(sh['cam']), np.array(sh['tgt']); sh = dict(sh, tgt=tuple(c + hd.Ry(a) @ (g - c)))
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.34: k = (1 - seg01(t, t0, t0 + 0.34)) ** 1.5; sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([amp * math.sin(t * 83) * 0.5, amp * math.cos((t - t0) * 60), 0]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=VQ.FOG)
def shadow(x, z, rx, rz, col=(140, 112, 74), y=0.008, n=14):
    c = (x, y, z); P = [(x + rx * math.cos(2 * PI * k / n), y, z + rz * math.sin(2 * PI * k / n)) for k in range(n)]; out = []
    for k in range(n): f = quad([c, P[(k + 1) % n], P[k], P[k]], col, True); f['wind'] = None; f['mat'] = None; f['nobias'] = True; out.append(f)
    return out
def eyes_in_the_black(fr, wall, P, t):
    """before he is out, only his two eyes burn through the wall (painted on void pixels at the native resolution)"""
    hc = np.asarray(P['_head'], float); s = float(wall.side(hc[None])[0])
    if s > 0.05: return
    im = np.asarray(fr.img).astype(np.float32).copy(); k = min(1.0, seg01(t, T_C5 + 0.05, T_C5 + 0.5)); RH = P['_RH']; yy, xx = np.mgrid[0:H, 0:W]
    for sd in (-1, 1):
        p = fr.proj(tuple(hc + RH @ (V((sd * 0.055, 0.016, 0.17)))))
        if p is None: continue
        x, y = p[0], p[1]; r2 = ((xx - x) / 1.0) ** 2 + ((yy - y) / 0.72) ** 2; im += np.exp(-r2 / 26)[..., None] * V((190, 14, 8)) * k; core = (np.abs(xx - x) <= 2.3) & (np.abs(yy - y - sd * 0.28 * (xx - x)) <= 1.15); im[core] = im[core] * (1 - k) + V((255, 70, 40)) * k
        c2 = (np.abs(xx - x) <= 0.8) & (np.abs(yy - y) <= 0.6); im[c2] = im[c2] * (1 - k) + V((255, 214, 170)) * k
    fr.img = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); fr.low = fr.img.copy()
def render3d(t, cam=None):
    sh = cam or cam_at(t); wall = wall_at(t); L = [(p_, c_, i_ * (0.90 if t < T_C5 else 0.80)) for p_, c_, i_ in VQ.lights(t)] + [((sh['cam'][0] - 0.2, sh['cam'][1] + 0.7, sh['cam'][2]), (255, 244, 224), 0.30 if t < T_C5 else 0.10)]
    st, dy, WR, deep = VQ.world(t, wall, stall_d(t) if t < T_C2 else None, board_d(t) if T_C4 <= t < T_C5 else None, show=('stall',) if t < T_C2 else ('board',) if T_C4 <= t < T_C5 else ()); layers = [st, dy]; EX = []
    KQ = KX = BQ = BX = XQ = XX = []; KP = BP = XP = VP = None
    if k_on(t): KQ, KX, KP, w_ = knight_faces(t); layers.append(KQ + KX); WR += w_; EX += shadow(KP['base'][0], KP['base'][2], 0.27, 0.22)
    if b_on(t): BQ, BX, BP = barnaby_faces(t); layers.append(BQ + BX); EX += shadow(BP['base'][0], BP['base'][2], 0.29, 0.23)
    if v_on(t): VQ_, w_, VP = villager_faces(t); layers.append(VQ_); WR += w_; EX += shadow(VP['base'][0], VP['base'][2], 0.25, 0.20, (140, 112, 74) if t < T_GREY else (104, 104, 108))
    tq, tw = tendril(t)
    if tq: dy += tq; WR.append(tw)
    if x_on(t):
        XQ, XX, XP, w_ = vex_faces(t); layers.append(XQ + XX); WR += w_; L.append((tuple(XP['_chest'] + V((0.45, 0.8, -0.95))), (255, 226, 210), 0.34))
        if wall.side(np.asarray(XP['base'], float)[None])[0] > 0: EX += shadow(XP['base'][0], XP['base'][2], 0.42, 0.34)
        for f_ in FALLS[1:]:
            if f_ <= t < f_ + 0.5: b0 = VW.state(f_)[0]; EX += FX.puff(t, f_, (b0[0], 0.06, b0[2] - 0.1), 0.45, 6, 0.24, (206, 182, 140), int(f_ * 10)) if wall.side([(b0[0], 0, b0[2])])[0] > 0 else []
        if T_PLANT <= t < T_PLANT + 0.7: tip = (PLANT[0], 0.05, PLANT[2] - 0.04); EX += FX.puff(t, T_PLANT, tip, 0.6, 9, 0.30, (206, 182, 140), 77) + FX.sparks(t, T_PLANT, tip, 0.45, 14, 0.5, 5, (255, 240, 210), (255, 130, 60))
    if T_GREY <= t < T_GREY + 0.35 and VP is not None: EX += FX.sparks(t, T_GREY, _TP, 0.35, 12, 0.35, 6, (235, 255, 245), (110, 255, 170))
    if T_SLASH <= t < T_SLASH + 0.35 and KP is not None and KP['_sw']: EX += FX.sparks(t, T_SLASH, V((1.02, 1.42, 3.6)), 0.25, 8, 0.30, 7, (200, 255, 225), (80, 200, 130))
    layers[1] = dy + EX; fr = Frame3D(RND, sh, layers, L, fog=VQ.FOG_RANGE, ambient=VQ.AMBIENT); VE.draw_wires(fr, WR, deep)
    if XP is not None: eyes_in_the_black(fr, wall, XP, t)
    fr.KP, fr.BP, fr.VP, fr.XP, fr.KQ, fr.BQ, fr.XQ, fr.wall = KP, BP, VP, XP, KQ + KX, BQ + BX, XQ, wall; return fr

# ======================= 2D =======================
YELLOW, RED_A, RED_B, CYAN = (255, 226, 60), (255, 44, 40), (255, 120, 104), (120, 244, 255)
TITLE_B = [BigText([[('THE WORLD IS', YELLOW)], [('DELETING ITSELF.', c)]], 0.0, TITLE_T1, 0.115, sc=10, pop=False) for c in (RED_A, RED_B)]
class Badge:
    """the series badge: 'PART 1 / 10', tiny + crisp, top-left safe corner (y 7-10 %)"""
    def __init__(self, a, b, t1, x=0.055, y=0.072, sc=5):
        self.t1 = t1; w = font.width(a + b, sc); x0, y0 = int(FW * x), int(FH * y); h = 7 * sc + 18; self.box = (x0 / FW, y0 / FH, (x0 + w + 26) / FW, (y0 + h) / FH); ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([x0, y0, x0 + w + 26, y0 + h], fill=(4, 8, 14, 235), outline=CYAN + (255,), width=3); font.text(d, a, x0 + 15, y0 + 10, CYAN + (255,), sc, None); font.text(d, b, x0 + 15 + len(a) * 6 * sc, y0 + 10, WHT + (255,), sc, None); z = np.asarray(ov).astype(np.float32); self.rgb, self.a = z[..., :3], z[..., 3:] / 255
    def on(self, t): return t < self.t1
    def apply(self, arr, t): return arr if not self.on(t) else arr * (1 - self.a * (1 - seg01(t, self.t1 - 0.08, self.t1))) + self.rgb * self.a * (1 - seg01(t, self.t1 - 0.08, self.t1))
BADGE = Badge('PART 1 ', '/ 10', BADGE_T1)
class SilentBox:
    """a crisp PS1 speech box with nothing in it but dots, pinned over the villager's head"""
    W_, H_ = 330, 132
    def __init__(self, t0, t1): self.t0, self.t1 = t0, t1; self.box = None
    def on(self, t): return self.t0 <= t < self.t1
    def place(self, fr):
        p = fr.proj(tuple(head_c(fr.VP, 0.30))); return int(min(FW * 0.94 - self.W_, max(FW * 0.06, p[0] * S - self.W_ / 2))), int(max(FH * 0.10, p[1] * S - self.H_ - 30)), int(p[0] * S)
    def draw(self, arr, fr, t):
        self.box = None
        if not self.on(t) or fr.VP is None: return arr
        x, y, px = self.place(fr); k = min(1.0, (t - self.t0) / 0.08); h = int(self.H_ * k); y += (self.H_ - h) // 2; w = self.W_; ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if k >= 1: d.polygon([(px - 20, y + h - 6), (px + 20, y + h - 6), (px, y + h + 30)], fill=(236, 240, 250, 255)); d.polygon([(px - 11, y + h - 10), (px + 11, y + h - 10), (px, y + h + 14)], fill=(14, 22, 92, 255))
        d.rectangle([x - 4, y - 4, x + w + 4, y + h + 4], fill=(0, 0, 0, 255)); d.rectangle([x, y, x + w, y + h], fill=(236, 240, 250, 255)); d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], fill=(18, 28, 110, 255))
        n = 3 if t > self.t0 + 1.4 else int((t - self.t0) / 0.28) + 1
        if k >= 1:
            for i in range(min(3, n)): cx = x + w // 2 + (i - 1) * 78; d.rectangle([cx - 13, y + h // 2 - 13, cx + 13, y + h // 2 + 13], fill=(255, 255, 255, 255))
        self.box = (x / FW, y / FH, (x + w) / FW, (y + h) / FH); z = np.asarray(ov).astype(np.float32); al = z[..., 3:] / 255; return arr * (1 - al) + z[..., :3] * al
SBOX = SilentBox(*BOX_T)
NULLC = Card('no hitbox card', [('TARGET: NULL', (255, 90, 80), 3), ('DAMAGE: 0 (NO HITBOX)', WHT, 2)], *NULL_T, cx=0.575, y=0.115, edge=(255, 70, 60), fill=(20, 8, 12, 235))
QUESTION = ChoiceStack('THE FINAL BOSS WANTS A TRUCE:', ['HEAR HIM OUT (PART 2)', 'FIGHT HIM AT 1 HP'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=5, sc_opt=6, gap=26, ogap=26, side=16, tight=0, margin=0.055)
SUBS = voice_subs(SLUG, VOICE, hil=('pots', 'wait', 'stall', 'textures', 'voice', 'untextured', 'potions', 'slay', 'no', 'health', 'bar', 'thirteen', 'gone', 'dungeon', 'blank', 'lord', 'vex', 'one', 'hp', 'erased', 'boss', 'music', 'idiot', 'talk'), line_y={b[0]: 0.76 for b in BEATS})
def join_i(subs):
    """a lone "I" (thin bar + thick round outline) reads as "0": show it with the word before it"""
    if subs is None: return
    for w in [v for v in vars(subs).values() if hasattr(v, 'items') and isinstance(v.items, list)] + ([subs] if isinstance(getattr(subs, 'items', None), list) else []):
        out = []
        for it in w.items:
            if it[2] == 'I' and out: a, b, tx, spk, hot = out[-1]; out[-1] = (a, it[1], tx + ', I', spk, hot)
            else: out.append(it)
        w.items = out
join_i(SUBS)
def clip_at_cuts(subs, cuts):
    """the last word of a line must not hang over into the next speaker's shot"""
    for w in [v for v in vars(subs).values() if isinstance(getattr(v, 'items', None), list)] if subs is not None else []: w.items = [(it[0], min([it[1]] + [c for c in cuts if it[0] < c])) + tuple(it[2:]) for it in w.items]
clip_at_cuts(SUBS, (T_C2, T_C3, T_C4, T_C5, T_C6))
def board_tex():
    s = 6; w, h = 166, 97; im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); INK, RED_ = (40, 26, 22), (186, 22, 24)
    d.rectangle([2 * s, 2 * s, (w - 3) * s, (h - 3) * s], fill=(250, 238, 206, 255)); d.rectangle([4 * s, 4 * s, (w - 5) * s, (h - 5) * s], outline=(186, 150, 92, 255), width=s); d.rectangle([4 * s, 4 * s, (w - 5) * s, 24 * s], fill=RED_ + (255,))
    for x in (6, w - 10): d.rectangle([x * s, 6 * s, (x + 3) * s, 9 * s], fill=(250, 214, 96, 255))
    for tx, y, col in (('ROYAL SYSTEM ALERT', 11, (255, 246, 214)), ('CHUNKS ERASED: 14 / 32', 32, INK), ('TEXTURE MEMORY: 2%', 52, INK), ('STATUS: DISC 1 CORRUPTING', 72, RED_)): font.text(d, tx, (w * s - font.width(tx, s)) // 2, y * s, col + (255,), s, None)
    return im
_BT = board_tex(); _BG = np.asarray(_BT).astype(np.float32); BQD = VQ.BOARD_Q
def draw_decals(arr, fr, t): return decal(arr, fr, BQD, _BT, light=False) if T_C4 <= t < T_C5 else arr
def board_box(fr):
    P = [fr.proj(tuple(c)) for c in BQD]; return None if any(p is None for p in P) else (min(p[0] for p in P) / W, min(p[1] for p in P) / H, max(p[0] for p in P) / W, max(p[1] for p in P) / H)
def grade(arr, t): return 255.0 * np.clip(1.06 * np.clip(arr / 255.0, 0, 1) ** 0.98, 0, 1)
def whip_blur(arr, t):
    v = abs(whip_k(t + 0.5 * F) - whip_k(t - 0.5 * F)) if T_C2 - WHIP <= t - 0.5 * F and t + 0.5 * F < T_C2 else abs(whip_k(t + F) - whip_k(t)) if T_C2 <= t < T_C2 + WHIP else 0.0; n = int(min(420, v * FW * 0.9)) // 2 * 2 + 1
    if n < 9: return arr
    p = np.pad(arr, ((0, 0), (n // 2 + 1, n // 2), (0, 0)), 'edge'); c = np.cumsum(p, 1, dtype=np.float64); return ((c[:, n:] - c[:, :-n]) / n).astype(np.float32)
def flash(arr, t):
    for t0, dur, col, k in ((T_GREY, 0.09, (190, 255, 220), 0.35), (T_SLASH, 0.06, (200, 255, 225), 0.18), (T_PLANT, 0.06, (255, 230, 200), 0.18)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.28: arr = FX.speed_lines(arr, t, 0.36 * (1 - seg01(t, 0.10, 0.28)), cx=0.55, cy=0.5, col=(255, 250, 230))
    return arr
def frame_final(t):
    fr = render3d(t); arr = flash(whip_blur(grade(draw_decals(final_rgb(fr.img), fr, t), t), t), t); arr = TITLE_B[int(t * 6) % 2 if t > 0.6 else 0].apply(arr, t); arr = BADGE.apply(arr, t); arr = SBOX.draw(arr, fr, t); cv = D.Canvas(); NULLC.draw(cv, t); arr = cv.apply(arr) if cv.used else arr; arr = QUESTION.apply(arr, t)
    return SUBS.apply(arr, t) if SUBS is not None else arr
def frame_clean(t, cam=None): fr = render3d(t, cam); return grade(draw_decals(final_rgb(fr.img), fr, t), t)
def thumbnail(out):
    """spoiler-free: Barnaby's horror as the black wireframe wall turns his stall grey (no Lord Vex)"""
    return make_thumb(sys.modules[__name__], T_WAIT + 0.18, [[('WORLD', (255, 226, 60))], [('DELETED?!', (255, 60, 50))]], out, sc=16, y=0.205, cam=shot((0.03, 1.56, -1.14), (0.06, 1.42, 0.42), 54))
def qa_frame(t):
    fr = render3d(t); boxes = []; heads = []; near = []
    if TITLE_B[0].on(t): boxes.append(('title', TITLE_B[0].box))
    if BADGE.on(t): boxes.append(('part badge', BADGE.box))
    if SBOX.on(t): x, y, _ = SBOX.place(fr); boxes.append(('speech box', (x / FW, y / FH, (x + SBOX.W_) / FW, (y + SBOX.H_) / FH)))
    if NULLC.on(t): cv = D.Canvas(); NULLC.draw(cv, t); boxes += cv.boxes
    if T_C4 <= t < T_C5: boxes.append(('notice board', board_box(fr)))
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    for nm, P, r in (('knight', fr.KP, 0.18), ('barnaby', fr.BP, 0.16), ('villager', fr.VP, 0.15), ('lord vex', fr.XP, 0.24)):
        if P is not None: heads.append((nm, head_c(P), r))
    if fr.XP is not None: heads.append(('horn', fr.XP['_horn'], 0.02))
    for nm, Q in (('knight', fr.KQ), ('barnaby', fr.BQ), ('lord vex', fr.XQ)): near += [(nm, Q)] if Q else []
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS(): return {'knight': lambda t: knight_faces(t)[2] if k_on(t) else None, 'barnaby': lambda t: barnaby_faces(t)[2] if b_on(t) else None, 'villager': lambda t: villager_faces(t)[2] if v_on(t) else None, 'vex': lambda t: vex_faces(t)[2] if x_on(t) else None}
JUMP_ALLOW = [(c - 0.05, c + 0.05) for c in (T_C2, T_C3, T_C4, T_C5, T_C6)] + [(T_SLASH - 0.16, T_SLASH + 0.08), (T_PLANT - 0.12, T_PLANT + 0.05)]

# ======================= audio =======================
from scipy.signal import butter, sosfiltfilt
class SMix(Mix):
    """every noise burst goes through a smooth 2nd-order Butterworth band-pass (brief: no raw noise, no digital hiss)"""
    def bp(self, x, lo, hi):
        if len(x) < 32: return x
        return sosfiltfilt(butter(2, [max(20.0, lo), min(hi, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x, padlen=min(len(x) - 1, 200))
def _n(x): return x / (np.std(x) + 1e-9)
def drone(m, a, b, v, f0=55.0, fade=0.12, wob=0.35, buf='fx'):
    """the Void's voice: detuned low sines + harmonics, 4th-order Butterworth low-pass at 380 Hz, slow beating. No noise in it at all."""
    s_ = m.T(b - a); x = sum(g * np.sin(2 * np.pi * f0 * r * s_ + p) for r, g, p in ((1, 1.0, 0), (1.007, 0.8, 1.1), (2.0, 0.55, 0.4), (2.013, 0.45, 2.0), (3.0, 0.22, 0.9), (4.02, 0.16, 1.7), (5.97, 0.07, 0.2)))
    x = sosfiltfilt(butter(4, 380, 'low', fs=SR, output='sos'), x) * (1 - wob / 2 + wob / 2 * np.sin(2 * np.pi * 0.9 * s_)); m.put(buf, x * np.minimum(1, s_ / fade) * np.minimum(1, (b - a - s_) / fade), a, v)
def surge(m, t0, d, v, f0=42, f1=96):
    s_ = m.T(d); f = f0 + (f1 - f0) * (s_ / d) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + 0.6 * np.sin(2 * ph + 0.5) + 0.3 * np.sin(3 * ph); m.put('fx', sosfiltfilt(butter(4, 390, 'low', fs=SR, output='sos'), x) * np.sin(np.pi * np.minimum(1, s_ / d)) ** 0.7, t0, v)
def pluck(m, t0, n_, v, d=0.7, warp=0.0, buf='mus'):
    """lute string: decaying harmonics; warp = semitones it slides down (a tape that dies)"""
    s_ = m.T(d); f = 440 * 2 ** ((n_ - warp * np.clip((s_ - 0.16) / (d - 0.16), 0, 1) ** 1.3 - 69) / 12); ph = 2 * np.pi * np.cumsum(f) / SR; m.put(buf, sum(np.sin(k * ph) * np.exp(-s_ * (3.2 + 1.9 * k)) / k ** 1.15 for k in range(1, 8)) * np.minimum(1, s_ / 0.003) * np.minimum(1, (d - s_) / 0.05), t0, v)
def chime(m, t0, n_, v, d=0.5): s_ = m.T(d); f = 440 * 2 ** ((n_ - 69) / 12); m.put('fx', (np.sin(2 * np.pi * f * s_) + 0.35 * np.sin(2 * np.pi * 2.0 * f * s_) + 0.12 * np.sin(2 * np.pi * 3.01 * f * s_)) * np.exp(-s_ * 9) * np.minimum(1, s_ / 0.002), t0, v)
def wood(m, t0, v, f=190, d=0.14):
    s_ = m.T(d); m.put('fx', (np.sin(2 * np.pi * f * s_) + 0.55 * np.sin(2 * np.pi * f * 2.76 * s_) + 0.25 * np.sin(2 * np.pi * f * 5.4 * s_)) * np.exp(-s_ * 34) * np.minimum(1, s_ / 0.001), t0, v)
def error_buzz(m, t0, v):
    for k in range(2):
        for n_ in (44, 50): m.tone(t0 + 0.16 * k, n_, 0.12, v, 'sq', duty=0.5, dec=1.0, buf='ui')
def eaten(m, t0, v):                                              # texture loss: a fast falling run of clean square blips
    for k, n_ in enumerate((91, 86, 82, 77, 72, 65)): m.tone(t0 + 0.026 * k, n_, 0.045, v * (1 - 0.1 * k), 'sq', duty=0.25, dec=8, buf='ui')
def boom(m, t0, v, seed): m.thud(t0, 46, v, 0.7, seed); m.thud(t0, 96, v * 0.65, 0.35, seed + 1); m.clank(t0 + 0.015, v * 0.16, seed + 2, 0.55)
def build_sting(path):
    """0.0 s: a cheerful lute chord that glitches and warps down + the sub-bass surge (not ducked)"""
    m = SMix(1.1, (), seed=11)
    for k, n_ in enumerate((60, 64, 67, 72, 76)): pluck(m, 0.0 + 0.010 * k, n_, 0.17, 0.95, 9.0)
    for k in range(4): [pluck(m, 0.17 + 0.052 * k, n_, 0.07, 0.06, 0) for n_ in (72, 76)]
    m.thud(0.0, 62, 0.40, 0.45, 902); surge(m, 0.0, 0.95, 0.26); return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.10)
def build_audio(path):
    m = SMix(DUR, (), seed=7); st = 0.21
    m.whoosh(0.0, 0.25, 0.08, 21, 240, 1500)                                                                                            # 01
    for k in range(9): eaten(m, 0.25 + 0.27 * k, 0.018)
    for k, tt in enumerate((0.16, 0.70, 1.28)): m.whoosh(tt - 0.10, 0.18, 0.05, 22 + k, 300, 1800)
    for k, tt in enumerate(np.arange(0.85, T_GREY - 0.02, st)):                                                                         # a village tune that keeps slipping out of key
        n_ = (60, 67, 64, 72, 59, 67, 62, 71)[k % 8] - (0.0 if tt < T_WAIT else 0.45 * (k % 3)); pluck(m, tt, n_ - 12 * (k % 4 == 0), 0.060 if tt < T_C2 else 0.075, 0.34, 0.6)
    drone(m, 0.9, T_GREY, 0.045, 55, 0.4); m.whoosh(T_C2 - 0.16, 0.34, 0.14, 31, 260, 2200)
    for k, tt in enumerate(np.arange(T_C2 + 0.05, T_GREY - 0.03, 0.165)): wood(m, tt, 0.13, 320 + 30 * (k % 2), 0.08); m.tick(tt, 0.03, 900)
    drone(m, T_GREY - 0.02, S2 + 0.05, 0.034, 62, 0.05)                                                                                 # 02: all music dead for 0.6 s, only the hum
    drone(m, S2 - 0.1, T_C3, 0.030, 55, 0.3); eaten(m, S2 + 0.02, 0.022)
    for k, tt in enumerate(np.arange(S2 + 0.10, T_C3 - 0.2, 0.62)): chime(m, tt, (76, 71, 75, 70)[k % 4], 0.026, 0.55)
    for k, tt in enumerate((T_GREY + 0.20, T_GREY + 0.36, T_GREY + 0.52)): wood(m, tt, 0.05, 300, 0.07)
    for k in range(3): m.tick(S2 + 0.30 + 0.28 * k, 0.02, 1250)
    m.clank(T_DRAW + 0.02, 0.12, 41, 1.6); m.put('fx', sfx.sparkle(0.5, 7, 41), T_DRAW + 0.08, 0.05)                                    # 03: hero fanfare... whoosh... nothing
    for k, (dt, n_, d) in enumerate(((0.0, 67, 0.11), (0.13, 67, 0.09), (0.24, 72, 0.13), (0.40, 76, 0.13), (0.56, 79, 0.42))):
        for det, vv in ((0.0, 0.050), (0.05, 0.030)): m.tone(T_C3 + 0.05 + dt, n_ + det, d, vv, 'sq', duty=0.25, dec=2.0, buf='mus'); m.tone(T_C3 + 0.05 + dt, n_ - 24, d, 0.05, 'tri', dec=3, buf='mus')
    m.whoosh(T_SLASH - 0.20, 0.36, 0.17, 42, 260, 2600); surge(m, T_SLASH + 0.02, 0.55, 0.10, 110, 48); drone(m, T_SLASH + 0.5, T_C4, 0.020, 49, 0.4); m.menu_tick(NULL_T[0], 0.06)
    m.whoosh(T_PULL - 0.02, 0.26, 0.06, 43, 300, 1500); eaten(m, T_SEE - 0.10, 0.030); error_buzz(m, T_SEE + 0.12, 0.085)
    for k, tt in enumerate(np.arange(T_C4 + 0.02, FALLS[0] - 0.1, 0.42)): surge(m, tt, 0.40, 0.075, 52, 74); chime(m, tt + 0.21, (69, 68, 72, 68)[k % 4], 0.016, 0.3)          # 04
    for k, tt in enumerate(np.arange(T_C4 + 0.06, FALLS[0] - 0.1, 0.235)): wood(m, tt, 0.075, 250 + 45 * (k % 2), 0.07); m.tick(tt, 0.02, 800)
    m.menu_tick(T_C4 + 0.12, 0.05); drone(m, FALLS[0], T_OUT, 0.040, 49, 0.3)                                                          # 05: THOOM... THOOM...
    for k, f_ in enumerate(FALLS): boom(m, f_, 0.24 + 0.05 * min(k, 4), 60 + 3 * k)
    s_ = m.T(1.4); m.put('fx', sosfiltfilt(butter(2, [140, 900], 'bandpass', fs=SR, output='sos'), sum(np.sin(2 * np.pi * f * s_ + 3 * np.sin(2 * np.pi * 23 * s_)) for f in (310, 447, 602))) * 0.25 * np.sin(np.pi * s_ / 1.4), T_OUT - 0.1, 0.07)
    cut = S5 - 0.13                                                                                                                      # the boss theme starts... and is deleted mid-note
    for k, tt in enumerate(np.arange(T_OUT - 0.02, cut, 0.15)):
        d = min(0.14, cut - tt); n_ = (38, 38, 50, 38, 41, 38, 44, 43)[k % 8]; m.tone(tt, n_, d, 0.10, 'saw' if False else 'sq', duty=0.5, dec=2, buf='mus'); m.tone(tt, n_ + 24, d, 0.030, 'sq', duty=0.25, dec=3, buf='mus')
    for n_ in (62, 65, 68): m.tone(cut - 0.30, n_, 0.30, 0.055, 'sq', duty=0.25, dec=0.2, buf='mus')
    eaten(m, cut + 0.01, 0.022); drone(m, S5 - 0.1, T_C6, 0.022, 49, 0.2); m.clank(T_OUT + 0.10, 0.08, 91, 1.5)
    for k, tt in enumerate(np.arange(S5 + 0.1, T_C6 - 0.1, 0.36)): m.thud(tt, 82, 0.09, 0.14, 100 + k)
    m.whoosh(T_PLANT - 0.24, 0.24, 0.12, 111, 180, 1200); boom(m, T_PLANT, 0.46, 112); m.clank(T_PLANT, 0.20, 115, 0.7); wood(m, T_PLANT + 0.01, 0.20, 140, 0.2)                         # 06: THUD, then dead quiet
    drone(m, T_PLANT + 0.25, DUR, 0.030, 55, 0.5); m.menu_tick(Q_T0 + 0.10, 0.10); m.clank(T_DROP + 0.95, 0.035, 116, 1.8)
    for tt, n_ in ((S6 + 1.95, 74), (S6 + 3.25, 69), (T_NEED - 0.12, 67)): chime(m, tt, n_, 0.018, 0.8)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 've1', SLUG)
