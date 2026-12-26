"""THE WRONG PATH FIRST (wrong_path, 26 Dec 2026; story by Claude, approved by Enes).
Title: Why do RPG players always take the wrong path first? Set: scenes/snowy_mountain_pass (first use: ice blue + white) + the dead-end ice chamber,
the far tower and the boss's holiday corner (assets/wrong_path_props). Cast: the series knight, the princess (tiny, far away), the final boss.
Visual joke without sound: a huge light-bulb arrow says BOSS: THIS WAY, he runs the other way into a DEAD END and is delighted with every wall;
at the far end of the bridge the final boss paints the same arrow and lies down in a deck chair; the idiot is the viewer's own save file.
Baits (CLAUDE.md s.9): voice "wall number four" vs WALLS: 5; the boss's list (4. LEARN UKULELE); the blue choice box; the jab at 61-hour / 2 % players.
    python examples/wrong_path.py timings | TEST=0,3.2,12 python examples/wrong_path.py | PART=qa python examples/wrong_path.py
    bash tools/short_final_runner.sh wrong_path wrp"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.snowy_mountain_pass as SP
from scenes import kit
from scenes.kit import Decal, rows_centered
from assets.wrong_path_props import (arrow_sign, arrow_plate, ice_chamber, cave_mouth, MOUTH_PLATE, CH, tower, TOWER_BALCONY, deck_chair, bucket, brush, ukulele, plan_board, snow_pile)
from assets.sunset_princess import PRINCESS, princess
from assets.coffee_mug_boss import mug
from dns_common import boss_q, boss_head, boss_local, boss_world
from final_boss import xform
from nightkit import fx as FX

SLUG = 'wrong_path'; TITLE = 'Why do RPG players always take the wrong path first?'
BEATS = [('01_hook', 0.05, 3.3, 'frame 0: skids to a stop under a huge light-bulb arrow BOSS: THIS WAY, looks back at it, runs the other way', ''),
         ('02_treasure', 3.6, 6.6, 'stops at a cave mouth marked DEAD END, chest in his thoughts, dives in', ''),
         ('03_wall', 7.0, 10.3, 'face-plants into an ice wall, turns round, thumbs up', ''),
         ('04_princess', 10.7, 14.4, 'the tiny princess waves on a far tower while he hits wall after wall, WALLS: 5', ''),
         ('05_boss', 14.7, 18.8, 'the camera flies back out and over the bridge: the final boss paints the same arrow', ''),
         ('06_safest', 19.1, 23.5, 'he sits down in a deck chair behind the arrow, cocoa in hand, his list on the board', ''),
         ('07_save', 23.8, 25.7, 'the picture shrinks into a save slot: SLOT 1: YOU, 61 HOURS, MAIN QUEST: 2%', ''),
         ('08_loop', 26.0, 28.6, 'CONTINUE is pressed: he runs up to the arrow and skids to a stop (-> frame 0); choice box', '')]
VOICE, DUR = place_voice_tight(SLUG, {}, gap=0.33, lead=0.08, last_gap=0.35, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default, nth=0, end=False):
    k = 0
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word):
            if k == nth: return _CLIP0[lid] + (b if end else a)
            k += 1
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py wpv, one speed for every line)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
HOOK_T1 = E_['01_hook'] - 0.1
T_LOOK = word_t('01_hook', 'found', S_['01_hook'] + 1.15) - 0.1            # looks back at the arrow
T_NOPE = word_t('01_hook', 'and', S_['01_hook'] + 2.05) - 0.12             # makes up his mind
T_RUN1 = (T_NOPE + 0.12, E_['01_hook'] + 0.25)
T_IDEA = S_['02_treasure'] + 0.15
T_BUB = (max(HOOK_T1 + 0.82, word_t('02_treasure', 'wrong', S_['02_treasure'] + 1.5) - 0.25), E_['02_treasure'] + 0.02)
T_B1 = word_t('03_wall', 'wall', S_['03_wall'] + 0.85) + 0.05
T_DIVE = (E_['02_treasure'] - 0.42, T_B1)
T_THR = word_t('03_wall', 'thrilled', S_['03_wall'] + 1.5) - 0.12           # peels off the wall and turns to the camera
T_B2 = S_['04_princess'] + 0.72; T_B3 = T_B2 + 0.66; T_B4 = T_B3 + 0.68
T_B5 = max(word_t('04_princess', 'four', E_['04_princess'] - 0.4) + 0.02, T_B4 + 0.6)
COUNT = (max(T_B1, T_BUB[1] + 0.82), E_['04_princess'] + 0.12)
T_FLY = (E_['04_princess'] + 0.02, S_['05_boss'] + 0.95)
T_TURNB = word_t('05_boss', "he's", S_['05_boss'] + 1.2)                    # the boss looks at the camera, waves
T_A = word_t('05_boss', 'painted', S_['05_boss'] + 2.4) - 0.1; T_Y = word_t('05_boss', 'arrow', S_['05_boss'] + 3.0)      # the last two letters
T_BW = (E_['05_boss'] - 0.05, E_['05_boss'] + 0.75); T_SIT = (T_BW[1] - 0.1, T_BW[1] + 0.45)
T_L6 = (E_['05_boss'] - 0.1, S_['06_safest'] + 0.75)
T_SIP = word_t('06_safest', 'world', S_['06_safest'] + 1.7)
T_UKE = word_t('06_safest', 'this', E_['06_safest'] - 0.5) - 0.2
T_SAVE = (S_['07_save'] - 0.12, S_['07_save'] + 0.3)                        # the picture shrinks into the save slot
T_SWAP = word_t('07_save', 'your', S_['07_save'] + 1.05) - 0.03             # the preview flips to the knight
T_CONT = word_t('08_loop', 'continue', S_['08_loop'] + 0.75) + 0.24
T_GROW = (T_CONT + 0.06, T_CONT + 0.36)
T_RUN2 = (T_CONT, DUR - 0.58); T_SKID = DUR - 0.58
Q_T0 = DUR - 2.6
POPUPS = [('hook text', 0.0, HOOK_T1), ('chest bubble', *T_BUB), ('wall counter', *COUNT), ('closing question', Q_T0, DUR)]

# ======================= places =======================
ARROW_C = np.array([-0.55, 3.2, 8.75]); ARROW_T = -0.24
ARROW2_C = np.array([-1.0, 2.05, 21.2]); ARROW2_T = -0.06; A2S = 0.86
K0 = np.array([0.55, 0.0, 5.3]); K0B = np.array([0.5, 0.0, 4.9]); K1 = np.array([-0.45, 0.0, 1.75]); KS2 = np.array([0.15, 0.0, 2.5])
WX = CH[0] + 0.44
BK1 = np.array([WX, 0, 1.2]); KP1 = np.array([CH[0] + 1.25, 0, 1.15]); BK2 = np.array([-6.55, 0, CH[2] - 0.44]); BK3 = np.array([WX, 0, 1.75]); BK4 = np.array([-6.5, 0, CH[1] + 0.44]); BK5 = np.array([WX, 0, 0.85]); KP5 = np.array([CH[0] + 1.3, 0, 1.2])
TOWER_C = np.array([-24.0, -4.3, 1.0]); PR_S = 2.7
BP0 = np.array([1.05, 0.0, 20.35]); BP1 = np.array([1.35, 0.0, 22.0]); PLAN_C = np.array([-0.35, 4.95, 23.6]); BUCK_C = np.array([-0.35, 0.0, 20.15])

# ======================= set =======================
_ST = {}
def set_static(part):
    """near = pass + cave + chamber, far = the other side of the bridge"""
    if not _ST:
        near, far, hol = [], [], []
        for f in SP.static():
            c = np.mean(np.asarray(f['p'], float), 0)
            if abs(c[0] - SP.SIGN_AT[0]) < 0.72 and abs(c[2] - SP.SIGN_AT[2]) < 0.2 and c[1] > 1e-3 and c[1] < 2.0: continue          # the old signpost
            if c[0] < -2.0 and 0.3 < c[2] < 2.1 and c[1] < 9 and c[0] > -5.5: continue                                               # the gap in the cliff
            if c[0] < -4.35 and -1.0 < c[2] < 3.4 and c[1] < 12 and c[0] > -9.0: continue
            if c[2] > 17.3 and c[2] < 30.5 and c[0] < -2.0 and c[1] > -0.5 and c[0] > -6: continue                                    # rocks where the boss's plaza is
            if 16.95 < c[2] < 17.4 and 0.0 <= c[1] <= 1.4 and 0.7 < abs(c[0]) < 1.0: continue                                             # the far bridge posts (in front of the lens later)
            (far if c[2] > 16.9 else near).append(f)
        near += ice_chamber() + cave_mouth() + tower(TOWER_C)
        for (x, y, z, r, h) in ((-34, -9, -16, 12, 22), (-40, -9, 16, 14, 27), (-30, -9, 9, 7, 13), (-52, -9, 0, 18, 32), (-28, -9, -9, 7, 12)): near += SP._peak((x, y, z), r, h)
        near += kit.box(-60, -8.6, -3.2, -3.0, -30, 30, (214, 224, 242))
        sn = lambda i, j: (SP.SNOW, SP.SNOW_B, SP.SNOW)[(i * 3 + j * 5) % 3]
        far += kit.tiles_floor(-6.0, -2.0, 17.0, 27.0, 0.0, 0.8, sn, 'stone') + kit.tiles_floor(2.0, 6.0, 17.0, 27.0, 0.0, 0.8, sn, 'stone')
        for i, (x, z, h) in enumerate(((-4.9, 25.5, 2.4), (-3.2, 26.3, 1.7), (3.0, 26.4, 1.9), (4.6, 25.4, 2.7), (5.6, 23.4, 1.8), (-5.8, 23.2, 2.0), (0.2, 27.0, 1.2))): far += SP._rock((x, h / 2, z), (1.0, h / 2, 0.8), 0.35 * i, 90 + i)
        hol += deck_chair(BP1) + plan_board(PLAN_C, 4.0, 2.0) + bucket(BUCK_C) + snow_pile((2.9, 0, 21.4), 0.7, 0.4)
        hol += ukulele((2.72, 0.02, 21.3), hd.Ry(0.25) @ hd.Rx(0.2) @ hd.Rz(0.22), 1.35)
        _ST['near'], _ST['far'], _ST['hol'] = near, far, hol
    return _ST[part]
def look_k(t): return 1.0 + 0.0 * t
def arrows(t):
    Q = arrow_sign(ARROW_C, ARROW_T, t)
    if T_FLY[0] <= t < T_SWAP + 0.05:                                      # the copy on an easel, still wet
        Q += arrow_sign(ARROW2_C, ARROW2_T, t, bulbs=False, s=A2S, post=False)
        for x in (-2.0, -0.25): Q += kit.box(x - 0.06, x + 0.06, 0.0, 2.3, ARROW2_C[2] + 0.1, ARROW2_C[2] + 0.22, (84, 56, 34), mat='wood')
        Q += kit.box(-2.2, -0.05, 1.3, 1.4, ARROW2_C[2] - 0.02, ARROW2_C[2] + 0.2, (118, 82, 50), mat='wood')
    return Q
def flakes(t, cam):
    """a snow field that lives round the camera (never closer than 1 m to the lens)"""
    Q = []; cam = np.asarray(cam, float); B_ = np.array([11.0, 7.0, 11.0])
    for i in range(170):
        s0 = np.array([hsh(i, 1), hsh(i, 2), hsh(i, 3)]) * B_; v = np.array([1.1, -(1.2 + 0.9 * hsh(i, 4)), -0.4]); p = cam + (s0 + v * t - cam) % B_ - B_ / 2
        if np.linalg.norm(p - cam) < 1.3 or p[1] < 0.02 and p[0] > -9 and -6 < p[2] < 9: continue
        s = 0.012 + 0.012 * hsh(i, 5); x, y, z = p + np.array([0.1 * math.sin(t * 1.7 + i), 0, 0]); Q.append(kit.q([(x - s, y, z - s), (x, y + s, z), (x + s, y, z + s), (x, y - s, z)], (248, 251, 255), emit=True))
    return Q
def spray(t, t0, c, d, seed=0, n=26, life=0.62):
    """snow thrown up by the boots along d"""
    if not (t0 <= t < t0 + life): return []
    Q = []; c = np.asarray(c, float); d = nz(d); sd = np.array([d[2], 0, -d[0]])
    for i in range(n):
        ts = t0 + 0.2 * hsh(i, seed); u = t - ts
        if u < 0 or u > life - 0.2: continue
        v = d * (0.6 + 1.7 * hsh(i, seed + 1)) + sd * (1.5 * (hsh(i, seed + 2) - 0.5) * 2) + np.array([0, 1.1 + 1.9 * hsh(i, seed + 3), 0]); p = c + v * u + np.array([0, 0.05 - 4.2 * u * u, 0])
        if p[1] < 0.0: continue
        s = (0.035 + 0.05 * hsh(i, seed + 4)) * (1 - 0.6 * u / life); Q += kit.box(p[0] - s, p[0] + s, p[1] - s, p[1] + s, p[2] - s, p[2] + s, (246, 250, 255) if i % 3 else (206, 222, 244), emit=i % 3 > 0)
    return Q

# ======================= the knight =======================
A_ = body.arm
BRAKE = dict(r=A_(0.44, 0.02, 0.2, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread'), l=body.mirror(A_(0.4, 0.2, 0.24, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='spread')), lean=-0.24, crouch=0.14, head=(0.0, 0.1, 0.0),
             face=('shocked', dict(open=0.5)), rf=(0.2, 0.075, 0.3), lf=(-0.2, 0.075, -0.14), osc=[('rhc', 1, 0.03, 5.0), ('lhc', 1, -0.03, 5.0)])
GAWK = dict(r=A_(0.4, 0.06, 0.2, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='open'), l=body.mirror(A_(0.24, -0.36, 0.16, fingers='spread')), lean=-0.04, twist=0.35, head=(0.55, -0.12, 0.0), face=('shocked', dict(open=0.35)), osc=[('head', 0, 0.05, 1.8)])
NOPE = dict(r=A_(0.1, 0.0, 0.36, palm=(0, 0, 1), pole=(1, -0.8, -0.2), fingers='open'), l=body.mirror(A_(0.12, -0.08, 0.36, palm=(0, 0, 1), pole=(1, -0.8, -0.2), fingers='open')), lean=0.06, crouch=0.06, head=(0.0, 0.02, 0.0), face=('laughing', {}))
RUNP = dict(**body.both(A_(0.25, -0.2, 0.22, fingers='fist')), lean=0.26, head=(0.0, -0.12, 0.0), face=('laughing', {}), osc=[('rhc', 2, 0.08, 3.2), ('lhc', 2, -0.08, 3.2)])
IDEA = dict(r=A_(0.24, 0.26, 0.26, palm=(0, 0, 1), pole=(1, -0.8, -0.1), fingers='one'), l=body.mirror(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed')), lean=0.0, head=(0.0, -0.04, 0.12), face=('smug', dict(smR=0.9, smL=0.5, look=(0.0, 0.3))), osc=[('rhc', 1, 0.02, 2.2), ('side', None, 0.03, 0.9)])
DREAM = dict(**body.both(A_(0.09, 0.02, 0.26, palm=(-1, 0.2, 0), pole=(1, -1, -0.2), fingers='relaxed')), lean=0.05, head=(0.0, -0.18, 0.0), face=('proud', dict(eyesR=1.3, eyesL=1.3, smR=1.0, smL=1.0, open=0.4)), osc=[('side', None, 0.05, 1.6), ('crouch', None, 0.02, 3.2)])
SPLAT = dict(r=A_(0.5, 0.34, 0.2, palm=(0, 0, 1), pole=(1, -0.3, -0.5), fingers='spread'), l=body.mirror(A_(0.5, 0.2, 0.2, palm=(0, 0, 1), pole=(1, -0.3, -0.5), fingers='spread')), lean=0.0, head=(0.0, -0.05, 0.0), face=('shocked', dict(open=0.2)), rf=(0.22, 0.075, 0.02), lf=(-0.22, 0.075, 0.02))
THUMB = dict(r=A_(0.27, 0.1, 0.42, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='thumbs_up'), l=body.mirror(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed')), lean=-0.08, head=(0.0, -0.06, 0.12), face=('laughing', dict(open=0.55)), osc=[('rhc', 1, 0.035, 2.4), ('side', None, 0.035, 1.1), ('head', 2, 0.06, 1.1)])
DIZZY = dict(**body.both(A_(0.36, -0.24, 0.16, fingers='spread')), lean=-0.1, crouch=0.05, head=(0.0, 0.05, 0.1), face=('laughing', dict(eyesR=1.0, eyesL=1.0)), osc=[('side', None, 0.1, 2.0)])
THUMB2 = dict(**body.both(A_(0.27, 0.12, 0.42, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='thumbs_up')), lean=-0.08, head=(0.0, -0.06, -0.1), face=('laughing', dict(open=0.7)), osc=[('rhc', 1, 0.03, 2.4), ('lhc', 1, 0.03, 2.4), ('side', None, 0.045, 1.2), ('head', 2, 0.07, 1.2)])
_hop = lambda tb: [(tb - 0.52, RUNP, dict(blend=0.2)), (tb - 0.12, SPLAT, dict(blend=0.12))]
KPERF = body.Performer(KS, [(-5.0, BRAKE), (0.42, NOPE, dict(blend=0.35)), (T_LOOK - 0.1, GAWK, dict(blend=0.55)), (T_NOPE - 0.12, NOPE, dict(blend=0.4)), (T_RUN1[0] + 0.02, RUNP, dict(blend=0.25)),
                            (T_RUN1[1] - 0.1, IDEA, dict(blend=0.4)), (T_BUB[0], DREAM, dict(blend=0.4)), (T_DIVE[0] - 0.08, RUNP, dict(blend=0.28)), (T_B1 - 0.12, SPLAT, dict(blend=0.12)),
                            (T_THR, DIZZY, dict(blend=0.3)), (T_THR + 0.42, THUMB, dict(blend=0.35))] + _hop(T_B2) + _hop(T_B3) + _hop(T_B4) + _hop(T_B5) +
                           [(T_B5 + 0.3, DIZZY, dict(blend=0.3)), (T_B5 + 0.75, THUMB2, dict(blend=0.35)), (T_CONT - 0.02, RUNP, dict(blend=0.06)), (T_SKID - 0.04, BRAKE, dict(blend=0.3))], seed=93)
CAM_HOOK = np.array([1.22, 1.28, 3.28]); CAM_GAP = np.array([0.95, 1.42, -1.15]); CAM_ICE = np.array([-4.25, 1.42, 1.2])
YAW0 = ang_to(K0, CAM_HOOK) + 0.12; YAW_G = ang_to(K1, CAM_GAP)
YAW_P = ang_to(KP1, CAM_ICE); YAW_P5 = ang_to(KP5, CAM_ICE)
# legs: (t0, t1, [points], yaw at the end, seconds of turning at the end)
LEGS = [(-0.4, 0.34, [K0B, K0], YAW0, 0.0, False), (*T_RUN1, [K0, K1], YAW_G, 0.3, True), (*T_DIVE, [K1, np.array([-1.7, 0, 1.25]), BK1], -PI / 2, 0.1, True), (T_THR + 0.02, T_THR + 0.42, [BK1, KP1], YAW_P, 0.4, True),
        (T_B2 - 0.42, T_B2, [KP1, BK2], 0.0, 0.1, True), (T_B3 - 0.42, T_B3, [BK2, BK3], -PI / 2, 0.1, True), (T_B4 - 0.44, T_B4, [BK3, BK4], PI, 0.1, True), (T_B5 - 0.44, T_B5, [BK4, BK5], -PI / 2, 0.1, True),
        (T_B5 + 0.3, T_B5 + 0.72, [BK5, KP5], YAW_P5, 0.42, True)]
def _along(pts, u):
    L = [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]; T_ = sum(L); d = u * T_
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l or b is pts[-1]: return a + (b - a) * min(1.0, d / l), ang_to(a, b), u * T_, T_
        d -= l
def kloco(t):
    """(base, yaw, walk phase or None, stride)"""
    if t >= T_CONT:                                                         # CONTINUE: runs up to the arrow (away from the camera) and skids round
        if t < T_SKID:
            u = seg01(t, *T_RUN2); p, yw, d, _ = _along([KS2, K0B], u); return p, yw, d * PI / (2 * 0.42), 0.42
        u = seg01(t, T_SKID, T_SKID + 0.74 + 0.18); e = 1 - (1 - u) ** 2; yr = ang_to(KS2, K0B)
        return K0B + (K0 - K0B) * e, yr + ((YAW0 - yr) % (2 * PI)) * sm(seg01(t, T_SKID + 0.03, DUR - 0.03)), None, 0.42
    if t < 0.4: u = seg01(t + 0.52, 0.0, 0.92); return K0B + (K0 - K0B) * (1 - (1 - u) ** 2), YAW0, None, 0.4
    base, yaw = K0, YAW0
    for t0, t1, pts, y1, tt, walk in LEGS[1:]:
        if t < t0: break
        if t >= t1: base, yaw = pts[-1], y1; continue
        u = seg01(t, t0, t1); e = u * 0.7 + 0.3 * sm(u); p, hd_, d, _ = _along(pts, e)
        y = angl(yaw, hd_, sm(seg01(t, t0, t0 + 0.2))) if t1 - tt - t0 > 0.05 else yaw; y = angl(y, y1, sm(seg01(t, t1 - tt, t1))); st = 0.42 if t1 - t0 > 0.43 or len(pts) > 2 else 0.36
        return p, y, d * PI / (2 * st), st
    return base, yaw, None, 0.4
def kstate(t):
    base, yaw, ph, st = kloco(t); P = KPERF.at(t, walk=ph, stride=st, walk_w=1.0) if ph is not None else KPERF.at(t)
    if t < T_NOPE + 0.12: yaw = yaw + 0.55 * win(t, T_LOOK - 0.1, T_NOPE + 0.12, 0.42)
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = t; return P
def knight_faces(t): P = kstate(t); return QEA.knight(P), P
def bonks(t):
    """puffs of snow + stars on every wall hit, snow falling off the wall top"""
    Q = []
    for k, (tb, c, n) in enumerate(((T_B1, BK1, (1, 0, 0)), (T_B2, BK2, (0, 0, -1)), (T_B3, BK3, (1, 0, 0)), (T_B4, BK4, (0, 0, 1)), (T_B5, BK5, (1, 0, 0)))):
        if not (tb <= t < tb + 0.9): continue
        n = V(n, float); w = c - n * 0.2
        if t < tb + 0.7: Q += FX.puff(t, tb, w + np.array([0, 1.4, 0]) + n * 0.1, life=0.55, n=10, r=0.6, col=(240, 247, 255), seed=20 + k)
        if t < tb + 0.4: Q += FX.sparks(t, tb - 0.04, w + np.array([0, 1.75, 0]) + n * 0.1, life=0.4, n=8, r=0.6, seed=30 + k)
        sd = np.array([n[2], 0, -n[0]])
        for i in range(12):
            u = t - tb - 0.04 - 0.12 * hsh(i, k); y = 2.42 - 4.6 * u * u
            if u < 0 or y < 0.02: continue
            p = w + sd * (1.5 * (hsh(i, k + 3) - 0.5)) + n * (0.07 + 0.35 * u); s = 0.03 + 0.05 * hsh(i, k + 5); Q += kit.box(p[0] - s, p[0] + s, y - s, y + s, p[2] - s, p[2] + s, (244, 249, 255), emit=True)
    return Q

# ======================= the princess (far away) =======================
PPERF = body.Performer(PRINCESS, [(-5.0, dict(**body.both(A_(0.36, 0.52, 0.1, palm=(0, 0, 1), pole=(1, -0.4, -0.3), fingers='spread')), lean=0.0, head=(0.0, 0.0, 0.0), face=('shocked', {}), osc=[('rhc', 0, 0.2, 1.7), ('lhc', 0, 0.2, 1.7), ('side', None, 0.08, 1.7)]))], seed=8)
PR_AT = TOWER_BALCONY(TOWER_C) + np.array([0.35, 0.0, 0.0])
def princess_faces(t):
    P = PPERF.at(t); P['base'] = (0, 0, 0); P['yaw'] = PI / 2; Q = princess(P, t); hop = 0.25 * abs(math.sin(t * 5.3))
    return xform(Q, lambda p: tuple(np.asarray(p, float) * PR_S + PR_AT + np.array([0, hop, 0])))

# ======================= the final boss =======================
YAW_PAINT = -PI / 2 - 0.5
def boss_on(t): return T_FLY[0] <= t < T_SWAP + 0.05
def bstate(t):
    u = sm(seg01(t, *T_BW)); base = BP0 + (BP1 - BP0) * u; yaw = angl(YAW_PAINT, PI, sm(seg01(t, T_BW[0], T_BW[1] - 0.05))); sit = 0.68 * sm(seg01(t, *T_SIT)); walk = 6.0 * u if 0 < u < 1 else 0.0
    st = dict(base=tuple(base), yaw=yaw, sit=sit, walk=walk, lean=lerp(0.1, -0.2, sm(seg01(t, *T_SIT))) + 0.012 * math.sin(t * 1.9))
    # painting: the brush goes up and down on the last letters
    lt = seg01(t, T_A, T_Y + 0.25); x = lerp(-0.72, -0.42, lt); y = 1.78 + 0.17 * math.sin(t * 7.5) * (1 - 0.6 * win(t, T_TURNB, T_A, 0.2)); tip = np.array([x, y, ARROW2_C[2] - 0.13]); g = tip + np.array([0.66, -0.5, -0.34])
    kp = 1 - sm(seg01(t, T_BW[0] - 0.02, T_BW[0] + 0.4)); lp = np.array(boss_local(base, yaw, g, sit)); lrest = np.array([-1.08, 1.95, 0.55]); st['lh'] = tuple(lrest + (lp - lrest) * kp); st['brush'] = (g, tip) if t < T_BW[0] else None
    # right hand: a wave on "he's not even hiding", then the mug
    wv = win(t, T_TURNB - 0.1, T_A + 0.05, 0.22); r0 = np.array([0.98, 1.55, 0.3]); rw = np.array([1.0 + 0.2 * math.sin(t * 11), 3.75, 0.75]); mu = np.array([0.72, 2.2, 0.85]); sp = np.array([0.26, 2.7, 0.74]); km = sm(seg01(t, T_BW[0] + 0.1, T_SIT[1])); ks = win(t, T_SIP - 0.4, T_SIP + 1.0, 0.35)
    r = r0 + (rw - r0) * wv; r = r + (mu - r) * km; st['rh'] = tuple(r + (sp - r) * ks); st['sip'] = ks
    toC = angl(0.0, PI - yaw if abs(PI - yaw) < PI else PI - yaw - 2 * PI, 1.0); st['head'] = 0.0 + toC * 0.86 * win(t, T_TURNB - 0.15, T_A + 0.1, 0.25) + 0.05 * math.sin(t * 1.3) + 0.35 * win(t, T_UKE, T_SAVE[0] + 0.6, 0.25) * -1.0
    st['eyes'] = 1.0 - 0.55 * km; return st
def boss_faces(t):
    st = bstate(t); Q = boss_q(st['base'], st['yaw'], rh=st['rh'], lh=st['lh'], lean=st['lean'], head=st['head'], walk=st['walk'], eyes=st['eyes'], sword=None, sit=st['sit'])
    if st['brush'] is not None: Q += brush(*st['brush'])
    if t >= T_BW[0] + 0.15:
        h = boss_world(st['base'], st['yaw'], np.array(st['rh']) + np.array([0.0, 0.02, 0.28]), st['lean'], st['sit']); R = hd.Ry(st['yaw']) @ hd.Rx(-0.5 * st['sip']); Q += mug(h - R @ np.array([0, 0.18, 0]), R, 1.35, steam_t=t)
    return Q, st

# ======================= camera (one take; the only hidden cuts are inside the save-slot preview) =======================
def _yp(c, g): d = np.asarray(g, float) - np.asarray(c, float); return math.atan2(d[0], d[2]), math.atan2(d[1], math.hypot(d[0], d[2])), float(np.linalg.norm(d))
def _spline(P, u):
    """Catmull-Rom through P, constant speed"""
    P = [np.asarray(p, float) for p in P]; E_p = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    def at(s):
        i = min(int(s), len(P) - 2); f = s - i; a, b, c, d = E_p[i:i + 4]; return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    key = tuple(map(tuple, P))
    if key not in _SPL: xs = np.linspace(0, len(P) - 1, 121); pt = np.array([at(x) for x in xs]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pt, axis=0), axis=1))]); _SPL[key] = (xs, L / L[-1])
    xs, L = _SPL[key]; return at(float(np.interp(u, L, xs)))
_SPL = {}
SH_HOOK = shot(CAM_HOOK, (0.02, 1.62, 6.2), 62, 0.0, 0.0)
SH_GAP = shot(CAM_GAP, (-1.38, 1.62, 1.75), 60, 0.012, 0.03)
SH_ICE = shot((-4.72, 1.5, 1.2), (-7.8, 1.72, 1.2), 56, 0.014, 0.03)
SH_ICE2 = shot((-3.7, 1.5, 1.2), (-7.8, 2.72, 1.2), 58, 0.01, 0.03)
SH_BOSS = shot((0.2, 1.75, 15.5), (0.12, 2.2, 21.0), 56, 0.014, 0.05)
SH_CHAIR = shot((0.55, 2.2, 16.0), (0.22, 2.85, 22.2), 55, 0.016, 0.05)
SH_SLOT = shot((-5.0, 1.62, 1.35), (KP5[0], 1.5, KP5[2]), 40, 0.0, 0.0)
KEYS = [(0.0, 0.0, SH_HOOK, ()), (T_RUN1[0] + 0.02, T_RUN1[1] + 0.1, SH_GAP, ()), (T_DIVE[0] + 0.12, T_B1 + 0.12, SH_ICE, ((0.1, 1.45, 0.45), (-1.8, 1.45, 1.2))), (T_B2 - 0.85, T_B2 - 0.1, SH_ICE2, ()),
        (*T_FLY, SH_BOSS, ((-1.7, 1.5, 1.2), (-0.2, 1.55, 4.2), (0.25, 1.5, 9.0))), (*T_L6, SH_CHAIR, ())]
from dns_common import _resolve
from nightkit import motion as _mo
SHAKES = [(T_B1, 0.09), (T_B2, 0.06), (T_B3, 0.06), (T_B4, 0.06), (T_B5, 0.08)]
def cam_at(t):
    if t >= T_CONT: return dict(cam=SH_HOOK['cam'], tgt=SH_HOOK['tgt'], fov=SH_HOOK['fov'])
    if t >= T_SWAP: return _resolve(SH_SLOT, t, T_SWAP)
    i = max(j for j, k in enumerate(KEYS) if k[0] <= t or j == 0); a, b, sh, via = KEYS[i]; B = _resolve(sh, t, b)
    if i and t < b:
        A = _resolve(KEYS[i - 1][2], t, KEYS[i - 1][1]); u = seg01(t, a, b); e = _mo.glide(u); c = _spline([A['cam'], *via, B['cam']], e)
        ya, pa, la = _yp(A['cam'], A['tgt']); yb, pb, lb = _yp(B['cam'], B['tgt']); ey = sm(seg01(u, 0.18, 0.62)) if len(via) == 3 else e; y = angl(ya, yb, ey); p = lerp(pa, pb, e); l = lerp(la, lb, e)
        sh = dict(cam=tuple(c), tgt=tuple(c + l * np.array([math.sin(y) * math.cos(p), math.sin(p), math.cos(y) * math.cos(p)])), fov=lerp(A['fov'], B['fov'], e))
    else: sh = B
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.32: k = 1 - seg01(t, t0, t0 + 0.32); sh = dict(sh, cam=tuple(np.array(sh['cam']) + np.array([0, amp * math.sin(t * 83), amp * math.cos(t * 71)]) * k))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=SP.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); far = boss_on(t); slot = T_SWAP <= t < T_CONT; KQ, KP = [], None; st = None
    layers = [set_static('near')] if not (T_FLY[1] < t < T_SWAP) else []
    layers += [set_static('far')] if far or t < T_DIVE[1] or t >= T_CONT else []
    if far: layers.append(set_static('hol'))
    layers.append(arrows(t) if not slot else [])
    kn = t < T_FLY[0] + 0.55 or t >= T_SWAP
    if kn: KQ, KP = knight_faces(t); layers.append(KQ)
    if T_DIVE[1] - 0.4 < t < T_FLY[0] + 0.5 or slot: layers.append(princess_faces(t))
    if far: BQ, st = boss_faces(t); layers.append(BQ)
    layers += [bonks(t), spray(t, -0.3, K0 + np.array([0, 0, 0.2]), (-0.25, 0, 1), 3), spray(t, T_SKID + 0.22, K0 + np.array([0, 0, 0.2]), (-0.25, 0, 1), 3), spray(t, T_RUN1[0], K0, (0.3, 0, 1), 5, 18), spray(t, T_RUN1[1] - 0.2, K1, (-0.2, 0, -1), 7, 18),
               spray(t, T_DIVE[0], K1, (1, 0, 0.3), 9, 18), flakes(t, sh['cam'])]
    c = sh['cam']
    L = [(p, col, k * 0.62) for p, col, k in SP.lights(t)[:3]] + [((c[0], c[1] + 0.9, c[2]), (255, 246, 232), 0.45), ((ARROW_C[0] + 0.4, 2.6, 7.6), (255, 214, 90), 0.9)]
    ice = c[0] < -1.0 and not far
    if ice: L = [(p, col, k * 0.55) for p, col, k in L[:-1]]
    if ice: L += [((-5.0, 3.3, 1.2), (226, 240, 255), 0.62)]
    if far: L += [((0.6, 4.2, 18.0), (255, 250, 240), 0.8), ((1.0, 2.6, 18.6), (255, 226, 200), 0.5)]
    fr = Frame3D(RND, sh, [l for l in layers if l], L, fog=SP.FOG_RANGE, ambient=0.44); fr.KP, fr.BS = KP, st
    return fr

# ======================= decals =======================
INK = (120, 16, 24)
ARROW_DEC = Decal(arrow_plate(ARROW_C, ARROW_T), [('BOSS:', INK, 2, 3), ('THIS WAY', INK, 2, 21)], (104, 38), lit=False)
def arrow2_dec(t):
    n = 'THIS W  ' if t < T_A + 0.12 else 'THIS WA ' if t < T_Y + 0.15 else 'THIS WAY'
    return Decal(arrow_plate(ARROW2_C, ARROW2_T, A2S), [('BOSS:', INK, 2, 3), (n, INK, 2, 21)], (104, 38), lit=False)
MOUTH_DEC = Decal(MOUTH_PLATE, rows_centered(('DEAD END',), (112, 30), (255, 240, 206), 2), (112, 30))
PLAN_DEC = Decal(kit.plate(PLAN_C - np.array([0, 0, 0.075]), (0, 0, -1.0), 3.95, 1.95), [(s, c, 1, 5 + 11 * i) for i, (s, c) in enumerate((('1. PAINT ARROW        ', WHT), ('2. SIT DOWN           ', WHT), ('3. DAYS WITHOUT A HERO', WHT), ('   4,015              ', (255, 226, 110)), ('4. LEARN UKULELE      ', (150, 230, 255))))], (138, 62))
def DECALS_(fr, t):
    if T_SWAP <= t < T_CONT: return []
    out = [ARROW_DEC] if t < T_DIVE[1] or T_FLY[0] < t < T_FLY[1] or t >= T_CONT else []
    if t < T_B1: out.append(MOUTH_DEC)
    if boss_on(t): out += [arrow2_dec(t), PLAN_DEC]
    return [kit_decal(d) for d in out]

# ======================= 2D =======================
HOOK = BigText([[('RIGHT WAY?', (255, 226, 70))], [('NOPE!', (255, 70, 56))]], 0.0, HOOK_T1, 0.10, sc=13, pop=False, gap=18)
QUESTION = ChoiceStack('PATH WITH THE ARROW:', ['TAKE IT', 'WRONG WAY FIRST'], Q_T0, 1e9, y0=0.10, y1=0.245, sc_title=6, sc_opt=8)
SUBS = voice_subs(SLUG, VOICE, hil=('this', 'idiot.', 'right', 'way', 'running', 'treasure.', 'wall.', 'thrilled.', 'happy', 'screaming', 'four.', 'final', 'boss?', 'hiding.', 'painted', 'safest', 'your', 'save', 'continue.'), line_y={k: 0.78 for k in S_})
def _chest(im, x, y, s):
    d = ImageDraw.Draw(im); r = lambda a, b, c, e, col: d.rectangle([x + a * s, y + b * s, x + c * s - 1, y + e * s - 1], fill=col + (255,))
    r(0, 3, 16, 13, (40, 22, 14)); r(1, 0, 15, 3, (40, 22, 14)); r(1, 1, 15, 6, (176, 108, 48)); r(1, 7, 15, 12, (150, 88, 38)); r(1, 6, 15, 7, (255, 236, 130)); r(3, 1, 4, 12, (232, 182, 60)); r(12, 1, 13, 12, (232, 182, 60)); r(7, 5, 9, 9, (255, 226, 90)); r(7, 7, 9, 8, (60, 36, 16))
_BUB = None
def bubble(arr, t):
    """a thought bubble with a treasure chest over his head (full res, follows him softly)"""
    global _BUB
    if not (T_BUB[0] <= t < T_BUB[1]): return arr
    if _BUB is None:
        im = Image.new('RGBA', (420, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for g, col in ((8, (20, 24, 50)), (0, (250, 252, 255))):
            for x, y, r in ((110, 130, 78), (200, 96, 84), (300, 126, 78), (160, 180, 70), (255, 184, 66)): d.ellipse([x - r - g, y - r - g, x + r + g, y + r + g], fill=col + (255,))
        _chest(im, 208 - 88, 66, 11); _BUB = im
    k = back(seg01(t, T_BUB[0], T_BUB[0] + 0.2)) * (1 - seg01(t, T_BUB[1] - 0.1, T_BUB[1])); s = max(0.05, k * (1 + 0.025 * math.sin(t * 9)))
    im = _BUB.resize((int(420 * s), int(330 * s)), Image.NEAREST); cx, cy = int(FW * 0.63), int(FH * 0.2); x0, y0 = cx - im.width // 2, cy - im.height // 2
    a = np.asarray(im).astype(np.float32); arr[y0:y0 + im.height, x0:x0 + im.width] = arr[y0:y0 + im.height, x0:x0 + im.width] * (1 - a[..., 3:4] / 255) + a[..., :3] * a[..., 3:4] / 255
    for j, (fx, fy, r) in enumerate(((0.655, 0.3, 17), (0.66, 0.325, 11))):
        yy, xx = np.mgrid[int(FH * fy) - r - 5:int(FH * fy) + r + 6, int(FW * fx) - r - 5:int(FW * fx) + r + 6]; dd = np.hypot(yy - int(FH * fy), xx - int(FW * fx)); sl = (slice(yy[0, 0], yy[-1, 0] + 1), slice(xx[0, 0], xx[0, -1] + 1))
        if k > 0.5: arr[sl] = np.where((dd < r)[..., None], np.float32([250, 252, 255]), np.where((dd < r + 5)[..., None], np.float32([20, 24, 50]), arr[sl]))
    return arr
BUB_BOX = (0.63 - 210 / FW, 0.2 - 165 / FH, 0.63 + 210 / FW, 0.335)
def count_n(t): return sum(t >= x for x in (T_B1, T_B2, T_B3, T_B4, T_B5))
_CN = {}
def counter(arr, t):
    if not (COUNT[0] <= t < COUNT[1]): return arr
    n = count_n(t)
    if n not in _CN: _CN[n] = big_text_layer([[('WALLS: ', WHT), (f'{n}', (255, 226, 70))]], 13, int(FH * 0.11))
    rgb, a, _ = _CN[n]; k = min(1.0, (t - COUNT[0]) / 0.1) * (1 - seg01(t, COUNT[1] - 0.1, COUNT[1])); al = a[..., None] * k; return arr * (1 - al) + rgb * al
COUNT_BOX = big_text_layer([[('WALLS: 5', WHT)]], 13, int(FH * 0.11))[2]
def help_label(arr, fr, t):
    """a tiny HELP! that jumps out of the tower, twice"""
    for a, b in ((S_['04_princess'] + 0.25, S_['04_princess'] + 1.0), (S_['04_princess'] + 1.2, S_['04_princess'] + 2.0)):
        if a <= t < b:
            p = fr.proj(PR_AT + np.array([0, 5.0, 0]))
            if p is None: return arr
            im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); FX.outline_text(ImageDraw.Draw(im), 'HELP!', int(p[0] * S + 95), int(p[1] * S + 40 - 40 * sm(seg01(t, a, b))), (255, 110, 160), 9); return np.asarray(im).astype(np.float32)
    return arr
# ---- the save screen
SLOT = (96, 590, 486, 1130)                                                # preview rectangle (px): x0, y0, x1, y1
_MENU = {}
def _menu(stage, cur, press):
    key = (stage, cur, press)
    if key in _MENU: return _MENU[key]
    im = Image.new('RGB', (FW, FH), (12, 16, 54)); d = ImageDraw.Draw(im)
    for y in range(0, FH, 60):
        for x in range(0, FW, 60):
            if (x // 60 + y // 60) % 2: d.rectangle([x, y, x + 59, y + 59], fill=(16, 22, 68))
    d.rectangle([48, 500, 1032, 1372], fill=(0, 0, 0)); d.rectangle([52, 504, 1028, 1368], fill=(214, 218, 232))
    g = np.linspace(0, 1, 852)[:, None, None]; im.paste(Image.fromarray((np.array([52, 74, 210]) * (1 - g) + np.array([12, 18, 96]) * g).repeat(964, 1).astype(np.uint8)), (58, 510)); d = ImageDraw.Draw(im)
    tx = lambda s, x, y, col, sc: (font.text(d, s, x + sc // 2 + 1, y + sc // 2 + 1, (4, 6, 40), sc, None), font.text(d, s, x, y, col, sc, None))
    d.rectangle([SLOT[0] - 10, SLOT[1] - 10, SLOT[2] + 9, SLOT[3] + 9], fill=(0, 0, 0)); d.rectangle([SLOT[0] - 6, SLOT[1] - 6, SLOT[2] + 5, SLOT[3] + 5], fill=(255, 226, 120))
    tx('LOAD GAME', (FW - font.width('LOAD GAME', 6)) // 2, 530, (255, 226, 120), 6); X = 524
    tx('SLOT 1:', X, 606, WHT, 7); tx('YOU' if stage >= 1 else '???', X, 672, (255, 226, 70), 15)
    if stage >= 2: tx('61 HOURS', X, 822, WHT, 8)
    if stage >= 3:
        tx('MAIN QUEST:', X, 916, WHT, 7); tx('2%', X, 984, (255, 84, 66), 16); d.rectangle([X + 214, 1016, 990, 1060], fill=(4, 6, 40)); d.rectangle([X + 220, 1022, X + 226, 1054], fill=(255, 84, 66))
    col = (255, 255, 255) if not press else (255, 226, 70)
    if press: d.rectangle([330, 1186, 800, 1266], fill=(40, 60, 190))
    tx('CONTINUE', 400, 1198, col, 8)
    if cur or press: tx('>', 340, 1198, (255, 210, 60), 8)
    tx('NEW GAME', 400, 1288, (140, 150, 200), 7); _MENU[key] = np.asarray(im).astype(np.float32); return _MENU[key]
def save_ui(arr, t):
    if not (T_SAVE[0] <= t < T_GROW[1]): return arr
    u = sm(seg01(t, *T_SAVE)) * (1 - sm(seg01(t, *T_GROW))); r = [lerp(a, b, u) for a, b in zip((0, 0, FW, FH), SLOT)]; x0, y0, x1, y1 = [int(round(v)) for v in r]; w, h = max(2, x1 - x0), max(2, y1 - y0)
    asp = w / h; ch = min(FH, int(FW / asp)); cw = int(ch * asp) if ch == FH else FW; cy = int(lerp(FH / 2, FH * 0.46, u)); ya = max(0, min(FH - ch, cy - ch // 2)); xa = (FW - cw) // 2
    pic = np.asarray(Image.fromarray(np.clip(arr[ya:ya + ch, xa:xa + cw], 0, 255).astype(np.uint8)).resize((w, h), Image.BOX if u > 0.5 else Image.NEAREST)).astype(np.float32)
    fl = max(1 - seg01(t, T_SWAP, T_SWAP + 0.14) if t >= T_SWAP else 0.0, (1 - seg01(t, T_CONT, T_CONT + 0.12)) if t >= T_CONT else 0.0); pic = pic + (255 - pic) * 0.9 * fl
    st = 0 if t < T_SWAP else 1 if t < T_SWAP + 0.3 else 2 if t < T_SWAP + 0.62 else 3
    out = _menu(st, int(t * 4) % 2, t >= T_CONT - 0.1).copy(); out[y0:y0 + h, x0:x0 + w] = pic[:FH - y0, :FW - x0]; return out
def flash(arr, t):
    for t0 in (T_B1, T_B2, T_B3, T_B4, T_B5):
        if t0 <= t < t0 + 0.07: arr = FX.flash(arr, t, t0, 0.07, (235, 245, 255), 0.45)
        if t0 <= t < t0 + 0.25: arr = FX.zoom_punch(arr, t, t0, 0.25, 0.05, cx=0.5, cy=0.5)
    if T_FLY[0] + 0.2 <= t < T_FLY[1] - 0.15: arr = FX.speed_lines(arr, t, 0.5, cx=0.5, cy=0.45, col=(255, 255, 255))
    return arr
def scene(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr, fr
def frame_clean(t, cam=None): return scene(t, cam)[0]
def frame_final(t):
    arr, fr = scene(t); arr = help_label(arr, fr, t); arr = flash(arr, t); arr = save_ui(arr, t); arr = HOOK.apply(arr, t); arr = bubble(arr, t); arr = counter(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def thumbnail(out):
    """spoiler-free: he runs away from the huge arrow, laughing; no wall, no boss, no save slot"""
    return make_thumb(sys.modules[__name__], T_RUN1[0] + 0.2, [[('WHY THE', (255, 255, 255))], [('WRONG WAY?!', (255, 70, 56))]], out, sc=14, y=0.65, cam=shot((1.3, 1.35, 3.05), (-0.02, 1.6, 6.2), 54))
def qa_frame(t):
    fr = render3d(t); boxes = []; menu = T_SAVE[0] <= t < T_GROW[1]
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if HOOK.on(t): boxes.append(('hook text', HOOK.box))
    if T_BUB[0] <= t < T_BUB[1]: boxes.append(('chest bubble', BUB_BOX))
    if COUNT[0] <= t < COUNT[1]: boxes.append(('wall counter', COUNT_BOX))
    if menu: boxes.append(('save menu', (48 / FW, 500 / FH, 1032 / FW, 1372 / FH)))
    boxes.append(('subtitle', sub_box(SUBS, t))); heads, near = [], []
    if fr.KP is not None and not menu: heads.append(('knight', head_c(fr.KP), 0.2)); near.append(('knight', QEA.knight(dict(fr.KP))))
    if fr.BS is not None and not menu: b = fr.BS; heads.append(('boss', boss_head(b['base'], b['yaw'], b['lean'], b['head'], b['sit']), 0.34)); near.append(('boss', boss_faces(t)[0]))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); QEA.knight(P); return P
    return {'knight': kn}
JUMP_ALLOW = [T_RUN1, (T_RUN1[1] - 0.1, T_RUN1[1] + 0.1), T_DIVE, (T_THR, T_THR + 0.45)] + [(x - 0.46, x + 0.08) for x in (T_B2, T_B3, T_B4, T_B5)] + [(T_B5 + 0.28, T_B5 + 0.76), (T_CONT - 0.05, DUR)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: a hard retro error buzz + the boots tearing through the snow"""
    m = Mix(0.5, (), seed=11); m.clank(0.0, 0.2, 901, 1.1); m.tone(0.0, 45, 0.2, 0.09, 'sq', duty=0.3, dec=7, buf='ui'); m.tone(0.0, 51, 0.2, 0.06, 'sq', duty=0.3, dec=7, buf='ui'); m.nb(0.0, 0.42, 900, 6000, 0.2, 902, shape=1)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def steps(m, a, b, k, v=0.09, seed=60):
    for i in range(k): t0 = lerp(a, b, (i + 0.5) / k); m.thud(t0, 95, v, 0.07, seed + i); m.nb(t0, 0.07, 1500, 5200, v * 0.5, seed + 20 + i, shape=1)
def build_audio(path):
    m = Mix(DUR, (), seed=7)
    # 01: skid tail, a proud arrow "ding ding", the nope blip, sprint
    m.nb(0.1, 0.4, 900, 5000, 0.09, 21, shape=1)
    for k in range(3): m.tone(T_LOOK + 0.14 * k, 79 + 5 * (k % 2), 0.12, 0.04, 'sq', duty=0.5, dec=14, buf='ui')
    for k, mi in enumerate((64, 57)): m.tone(T_NOPE + 0.1 * k, mi, 0.12, 0.05, 'sq', duty=0.25, dec=9, buf='ui')
    m.whoosh(T_RUN1[0], 0.4, 0.09, 25, 400, 3600); steps(m, *T_RUN1, 6); m.nb(T_RUN1[1] - 0.2, 0.35, 900, 5000, 0.09, 26, shape=1)
    # 02: idea, bubble pop, sparkle, dive
    m.tone(T_IDEA, 88, 0.25, 0.035, 'sin', dec=9, buf='ui'); m.tone(T_BUB[0], 70, 0.12, 0.05, 'sin', dec=16, glide=0.9, buf='ui')
    for k, mi in enumerate((79, 83, 86, 91)): m.tone(T_BUB[0] + 0.12 + 0.06 * k, mi, 0.5, 0.024, 'sin', dec=5, buf='ui')
    m.whoosh(T_DIVE[0], 0.5, 0.1, 35, 300, 3200); steps(m, *T_DIVE, 9, seed=80)
    # 03 + 04: BONK x5 (higher every time), thumbs-up ding, far screams
    for k, tb in enumerate((T_B1, T_B2, T_B3, T_B4, T_B5)):
        v = 0.55 if k == 0 else 0.4; m.thud(tb, 82 + 6 * k, v, 0.35, 120 + k); m.clink(tb, 0.12, 130 + k, 1900 + 160 * k); m.crack(tb, 0.16, 140 + k, n=2); m.nb(tb + 0.22, 0.3, 700, 4000, 0.05, 150 + k, shape=1); m.tone(tb + 0.02, 58 + 3 * k, 0.16, 0.05, 'sq', duty=0.5, dec=11, glide=-0.35, buf='ui')
        if k: steps(m, tb - 0.4, tb - 0.05, 3, 0.07, 160 + 5 * k)
    m.creak(T_B1 + 0.2, 0.35, 0.04, 700, 171)
    for k, mi in enumerate((84, 91)): m.tone(T_THR + 0.55 + 0.07 * k, mi, 0.4, 0.045, 'sq', duty=0.5, dec=7, buf='ui')
    for a in (S_['04_princess'] + 0.25, S_['04_princess'] + 1.2): m.tone(a, 86, 0.55, 0.018, 'tri', dec=2.5, glide=-0.12, buf='fx')
    # 05: the flight, brush strokes, wave
    m.whoosh(T_FLY[0], T_FLY[1] - T_FLY[0] + 0.1, 0.16, 180, 200, 2600)
    k = 0; t0 = T_FLY[1] - 0.15
    while t0 < T_BW[0]: m.nb(t0, 0.17, 1400, 4200, 0.045, 190 + k, shape=1); t0 += 0.42; k += 1
    for a in (T_A + 0.12, T_Y + 0.15): m.tone(a, 76, 0.1, 0.04, 'sq', duty=0.5, dec=18, buf='ui')
    for k in range(2): m.thud(T_BW[0] + 0.2 + 0.32 * k, 48, 0.28, 0.3, 200 + k)
    # 06: the chair creaks, a sip, two ukulele plucks
    m.creak(T_SIT[0] + 0.15, 0.5, 0.07, 260, 210); m.thud(T_SIT[1] - 0.05, 60, 0.22, 0.25, 211); m.nb(T_SIP, 0.4, 1800, 5200, 0.045, 212, shape=2)
    for k, mi in enumerate((67, 72, 76, 81)): m.tone(T_UKE + 0.07 * k, mi, 0.6, 0.05, 'tri', dec=6, buf='ui')
    # 07: the picture snaps into the slot, shutter, stats ticks, a sad 2 %
    m.whoosh(T_SAVE[0], 0.36, 0.12, 220, 500, 4200); m.menu_tick(T_SAVE[1], 0.07); m.nb(T_SWAP, 0.07, 1500, 7000, 0.2, 221, shape=1); m.tick(T_SWAP + 0.06, 0.16, 1500)
    m.menu_tick(T_SWAP + 0.3, 0.05)
    for k, mi in enumerate((60, 56, 51)): m.tone(T_SWAP + 0.62 + 0.1 * k, mi, 0.2, 0.05, 'sq', duty=0.3, dec=7, buf='ui')
    # 08: CONTINUE, run, skid
    m.menu_ok(T_CONT - 0.1, 0.08); m.whoosh(T_GROW[0], 0.34, 0.12, 230, 400, 3600); steps(m, T_CONT + 0.12, T_SKID, 5, 0.09, 240); m.nb(T_SKID, 0.5, 900, 6000, 0.16, 250, shape=1); m.menu_tick(Q_T0 + 0.12, 0.05)
    # music: a bouncy winter march; only a soft pad on the save screen
    BPM = 124; bt = 60 / BPM; line = [60, 67, 64, 67, 62, 67, 65, 71]; k = 0; tt = 0.0
    while tt < DUR:
        if not (T_SAVE[0] - 0.05 < tt < T_CONT) and not (T_B1 - 0.03 < tt < T_B1 + 0.55):
            m.tone(tt, line[k % 8] + (0 if tt < T_FLY[1] else -5), bt * 0.3, 0.014, 'tri', dec=9, buf='mus')
            if k % 2 == 0: m.tone(tt, line[k % 8] - 24, bt * 0.4, 0.013, 'sq', duty=0.3, dec=8, buf='mus')
            if k % 4 == 2: m.nb(tt, 0.05, 5000, 11000, 0.012, 700 + k, buf='mus')
        k += 1; tt += bt / 2
    m.pad(T_SAVE[0], T_CONT + 0.3, (48, 55, 60, 63), 0.03)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'wrp', SLUG)
