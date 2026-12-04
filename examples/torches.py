"""WHY DO DUNGEONS ALWAYS HAVE LIT TORCHES? - "Tibs the Lamplighter" (Insert Disc 2, 4 Dec 2026). nightkit HD, 9:16, x1.2 master.
Brief: briefs/dungeon_torches.md v2 (story Claude + Enes). Kit: examples/torches_assets.py, torches_environment.py, torches_music.py (Codex,
handoff briefs/handoffs/TIBS_HANDOFF.md). Voice: tools/tts/tib.py (narrator + Tibs = Betul clone, knight + boss = Enes clone).
Heroes never bring a light, so every dungeon hires a goblin (Tibs) to run ahead and light the torches. The knight sees BOSS ROOM, rolls,
blows out Tibs's light, beats him to the boss room: pitch dark, even the boss can't see. Last match: WHOOMP. "HE... was... early." Loop.
ONE take: corridor 1 (+Z) -> right turn -> corridor 2 (+X) -> boss door -> round boss room (Codex's world space). The torch layout is
re-staged here (E.TORCHES is replaced) so corridor 2 has room for the reveal, the hop gag AND the roll race.
Build seconds below (master x1.2). Stills: TEST=seq python examples/torches.py -> test_tib.png"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, cta
import examples.torches_assets as A
import examples.torches_environment as E
import quest_egg_assets as QE
import quest_egg as QEG

W, H, S = 270, 480, 4
I3 = np.eye(3)
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.2
sm = motion.smooth
def F(x): return round(x * SPEED, 4)
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def ss(t, a, b): return sm(seg01(t, a, b))
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def alerp(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def yfwd(yaw): return V((math.sin(yaw), 0.0, math.cos(yaw)))
def arc(p0, p1, h, u): return lerp3(p0, p1, u) + V((0, 4 * h * u * (1 - u), 0))
def path(pts, t, smooth=True):
    """position along [(t, p), ...]"""
    if t <= pts[0][0]: return V(pts[0][1], float)
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        if t < b: u = (t - a) / (b - a); return lerp3(pa, pb, sm(u) if smooth else u)
    return V(pts[-1][1], float)
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'tib', 'script.json'), encoding='utf-8'))

# =====================================================================================================================
#                                                      TIMELINE (build seconds)
# =====================================================================================================================
ORDER = ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13']
GAP = {'01': 1.1, '02': 1.3, '03': 1.15, '04': 0.15, '05': 0.85, '06': 0.1, '07': 1.4, '08': 2.6, '09': 0.25, '10': 1.0, '11': 0.15,
       '12': 0.4, '13': 0.15}
def _lines():
    out = {}; prev = None
    for k in ORDER:
        out[k] = 0.15 if prev is None else round(out[prev] + SCR['dur'][prev] + GAP[k], 3); prev = k
    return out
T0 = _lines(); LINES = [(k, T0[k]) for k in ORDER]
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): return T0[k] + SCR['sent'][k][i][0]                      # sentence start
def wt(k, word, n=0):
    hits = [a for a, b, w in SCR['words'][k] if word.lower() in w.lower()]
    return T0[k] + hits[min(n, len(hits) - 1)] if hits else 0.5 * (T0[k] + tend(k))

# corridor 1 (S1-S2): the knight runs at the lens; torches POOF just before he reaches them (Tibs is ahead, behind the camera)
K_V = 2.2; K_Z0 = 2.0; T_DECEL = 3.6; K_STOP = V((-0.35, 0.0, 11.3)); T_STOP = 4.75
T_SNIFF = (ws('01', 0) + 0.55, ws('01', 0) + 1.6)                      # turns back to the torch he just passed, sniffs the smoke
T_SHADOW = ws('01', 1) - 0.55                                          # the horned shadow slides onto the wall ahead
T_GUARD = (T_SHADOW + 0.05, T_SHADOW + 0.45)
# S3 reveal: he creeps to the corner, the lens rounds it over his shoulder
T_CREEP = (tend('01') + 0.25, tend('01') + 1.6)
K_CORNER = V((0.55, 0.0, 13.25))
T_C1 = wt('02', 'tibs') - 0.12                                         # "Tibs does." = POOF on Tibs's face
# S4: light, run, light, run ... the high torch: three hops, the knight waits in the dark
T_C2 = wt('03', 'light', 0) + 0.05; T_C3 = wt('03', 'light', 1) + 0.05
T_HOPS = [ws('04', 0) + 0.55 + 1.05 * i for i in range(3)]             # hop starts; each 0.55 s
T_HIGH = T_HOPS[2] + 0.3                                               # lit at the apex of hop 3
T_THUMB = (T_HIGH + 0.25, T_HIGH + 0.75); T_WIPE = (T_HIGH + 0.8, T_HIGH + 1.3)
K_WAIT = V((5.55, 0.0, 14.05))
T_KWAIT = (T_C3 + 0.2, T_HIGH + 0.35)                                  # stands at the edge of the dark, taps his foot
# S5: BOSS ROOM
T_C4 = tend('04') - 0.35
T_SIGN = (tend('04') - 0.5, T0['05'] + 0.1)                            # the lens lifts to the sign
T_DRAW = (wt('05', 'boss') + 0.1, wt('05', 'boss') + 0.5)
T_GO = wt('05', 'go') + 0.25
# S6: the race - rolls (start, x0, x1)
ROLL_T = 0.9
ROLLS = [(T_GO + 0.3, 7.05, 8.35), (T_GO + 1.35, 8.5, 9.85), (T_GO + 2.55, 10.0, 11.35), (T_GO + 3.65, 11.45, 12.55)]
T_OUT1 = ROLLS[0][0] + ROLL_T - 0.05                                   # roll wind blows Tibs's flame out (match 3 -> strike -> 2)
T_STRIKE1 = (T_OUT1 + 0.15, T_OUT1 + 0.75)
T_PASS = ROLLS[1][0] + 0.35                                            # rolls past him: out again, he spins
T_SPIN = (T_PASS + 0.05, T_PASS + 0.65)
T_STRIKE2 = (T_SPIN[1] + 0.05, T_SPIN[1] + 0.6)
T_OUT3 = T_STRIKE2[1] + 0.75                                           # runs after him; the run wind takes the last flame
T_DOOR = (ROLLS[3][0] + ROLL_T + 0.25, ROLLS[3][0] + ROLL_T + 0.8)     # he shoulders the door open
K_DARK = V((18.15, 0.0, 14.5))
T_INROOM = (T_DOOR[1] - 0.1, T_DOOR[1] + 1.75)                         # runs into the dark room, stops behind the boss
T_EYES = T_INROOM[1] + 0.45                                            # two red eyes open (wordless moment)
T_GULP = (T_EYES + 0.5, T_EYES + 1.2)
# S8: last match
T_TIBS_DOOR = T0['09'] - 1.25
T_COLLAPSE = (T_TIBS_DOOR + 0.45, T_TIBS_DOOR + 0.85)
T_STRIKE3 = (T0['09'] - 0.15, T0['09'] + 0.45)
T_THROWM = (T0['09'] + 0.55, tend('09') + 0.05)                        # the lit match flies into the brazier
T_WHOOMP = T_THROWM[1] + 0.05
T_BTURN = (T_WHOOMP + 0.35, T_WHOOMP + 1.05)                           # the boss turns from the wall: the knight is under his nose
T_KBACK = (T_BTURN[1] - 0.1, T_BTURN[1] + 0.3)
T_POINT = (T0['11'] - 0.1, tend('11') + 0.4)                           # "HE... was... early." - Tibs points at the knight
T_LOWER = (tend('11') - 0.3, tend('11') + 0.2)                         # the knight lowers his sword
# S9: the manager
T_SIGH = (tend('11') + 0.05, T0['12'] - 0.05)
T_BTHROW = (T0['12'] - 0.1, T0['12'] + 0.3)
T_BOX = (T0['12'] + 0.25, T0['12'] + 0.8)                              # the new matchbox flies; Tibs catches it
T_BPOINT = (T0['12'] + 0.5, tend('13'))
T_KOUT = (T0['13'] - 0.2, tend('13') + 1.15)                           # he walks back to the door ...
T_TURNRUN = (T_KOUT[1], T_KOUT[1] + 0.35)                              # ... turns into the corridor, ducks ... and RUNS
T_TAIL = T_TURNRUN[1] + 0.3
TAIL = 0.95                                                            # the tail = the opening at negative time (seamless loop)
DUR = round(T_TAIL + TAIL, 3); N = int(round(DUR * FPS))
T_LIKE = T_SPIN[1] + 0.1                                               # like toast right after the pass + spin (payoff)
# matches left in the box
def matches(t):
    if t < T_STRIKE1[0] + 0.2: return 3
    if t < T_STRIKE2[0] + 0.2: return 2
    if t < T_STRIKE3[0] + 0.2: return 1
    if t < T_BOX[1]: return 0
    return 3

# camera beats (glide boundaries)
CUTS = [('run', 0.0), ('stop', T_DECEL + 0.2), ('shadow', T_SHADOW - 0.6), ('reveal', T_CREEP[0] - 0.1), ('work', T_C1 + 0.9),
        ('hops', T_HOPS[0] - 0.6), ('sign', T_SIGN[0]), ('race', T_GO - 0.15), ('door', ROLLS[3][0] + ROLL_T + 0.1), ('dark', T_DOOR[1] + 0.2),
        ('whoomp', T_TIBS_DOOR + 0.2), ('loop', T_KOUT[0] + 0.3), ('tail', T_TAIL)]
_CT = dict(CUTS); _CN = [n for n, _ in CUTS]
def scene(t):
    if t < 0: return 'run'
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(_CT['reveal'])), ('s2', fr(_CT['reveal']), fr(_CT['sign'])), ('s3', fr(_CT['sign']), fr(_CT['dark'])),
        ('s4', fr(_CT['dark']), fr(_CT['loop'])), ('s5', fr(_CT['loop']), N)]

# =====================================================================================================================
#                                                      THE TORCHES (re-staged)
# =====================================================================================================================
NEAR, FAR = (0, 0, 1), (0, 0, -1)                                     # corridor 2 walls: near z=12.5 faces +Z, far z=15.5 faces -Z
TORCHES = (("c1_pre", (-1.5, 1.48, 1.2), (1, 0, 0)), ("c1_a", (1.5, 1.48, 3.4), (-1, 0, 0)), ("c1_b", (-1.5, 1.48, 5.6), (1, 0, 0)),
           ("c1_c", (1.5, 1.48, 7.6), (-1, 0, 0)), ("c1_d", (-1.5, 1.48, 9.6), (1, 0, 0)), ("c1_e", (1.5, 1.48, 11.6), (-1, 0, 0)),
           ("c2_1", (3.2, 1.48, 12.5), NEAR), ("c2_2", (4.3, 1.48, 15.5), FAR), ("c2_3", (5.25, 1.48, 12.5), NEAR),
           ("high", (6.6, 2.08, 15.5), FAR), ("c2_4", (8.4, 1.48, 12.5), NEAR), ("c2_5", (10.2, 1.48, 15.5), FAR),
           ("c2_6", (11.9, 1.48, 12.5), NEAR))
E.TORCHES = TORCHES; E.FIXTURES = {n: (p, d) for n, p, d in TORCHES}
E.NAVY_LIGHTS = E.NAVY_LIGHTS[:3] + (((10.5, 2.65, 14.10), (90, 120, 190), 0.55),)   # the unlit end of corridor 2 reads DARK
TPOS = {n: (V(p), V(d, float)) for n, p, d in TORCHES}
def wick(n): return E.torch_wick(*TPOS[n])
def kz_run(t):
    if t < T_DECEL: return K_Z0 + K_V * t
    z1 = K_Z0 + K_V * T_DECEL; u = seg01(t, T_DECEL, T_STOP)            # ease-out to the stop
    return z1 + (K_STOP[2] - z1) * (1 - (1 - u) ** 2)
def _ign_c1(z):
    """corridor 1: a torch POOFs when the knight is 2.4 m short of it (the lens is right there; Tibs just beyond it)"""
    tz = z - 2.4
    if tz <= K_Z0 + K_V * T_DECEL: return (tz - K_Z0) / K_V
    return T_DECEL + 0.3
IGN = {'c1_pre': -9.0, 'c1_a': _ign_c1(3.4), 'c1_b': _ign_c1(5.6), 'c1_c': _ign_c1(7.6), 'c1_d': _ign_c1(9.6), 'c1_e': T_DECEL - 0.05,
       'c2_1': T_C1, 'c2_2': T_C2, 'c2_3': T_C3, 'high': T_HIGH, 'c2_4': T_C4, 'c2_5': 1e9, 'c2_6': 1e9}
def states(t):
    out = {}
    for n in IGN:
        a = IGN[n]
        out[n] = 'unlit' if t < a else (('poof', t - a) if t - a < 0.25 else 'lit')
    return out

# =====================================================================================================================
#                                                      KNIGHT
# =====================================================================================================================
def roll_at(t):
    for i, (a, x0, x1) in enumerate(ROLLS):
        if a <= t < a + ROLL_T: return i, (t - a) / ROLL_T, x0, x1
    return None
def k_track(t):
    """(base, yaw, mode, roll_u)"""
    if t < T_STOP + 0.01:
        z = kz_run(t); mode = 'run' if t < T_DECEL + 0.5 else 'walk'
        return V((K_STOP[0] * ss(t, 0, T_STOP), 0, z)), 0.0, mode if t < T_STOP - 0.1 else 'stand', None
    if t < T_CREEP[0]:
        yaw = 0.0
        if T_SNIFF[0] - 0.3 < t < T_SNIFF[1] + 0.4: yaw = alerp(0.0, 1.15, ss(t, T_SNIFF[0] - 0.3, T_SNIFF[0] + 0.15) * (1 - ss(t, T_SNIFF[1], T_SNIFF[1] + 0.4)))
        if t >= T_SNIFF[1] + 0.3: yaw = alerp(0.0, 0.45, ss(t, T_SHADOW - 0.2, T_SHADOW + 0.3))           # faces the shadow (end wall, right)
        return K_STOP.copy(), yaw, 'stand', None
    if t < T_C1 + 0.6:                                                    # creeps to the corner, turns right into corridor 2
        b = lerp3(K_STOP, K_CORNER, ss(t, *T_CREEP)); yaw = alerp(0.45, PI / 2 - 0.15, ss(t, T_CREEP[0] + 0.5, T_CREEP[1]))
        return b, yaw, 'walk' if t < T_CREEP[1] else 'stand', None
    if t < T_GO:
        pts = [(T_C1 + 0.6, K_CORNER), (T_C3 - 0.3, V((3.6, 0, 14.0))), (T_KWAIT[0] + 0.6, K_WAIT)]
        if t < T_KWAIT[1]:
            b = path(pts, t, smooth=False); moving = t < T_KWAIT[0] + 0.6
            return b, PI / 2, 'walk' if moving else 'stand', None
        b = path([(T_KWAIT[1], K_WAIT), (T_SIGN[1], V((6.85, 0, 14.0)))], t)
        return b, PI / 2, 'walk' if t < T_SIGN[1] else 'stand', None
    r = roll_at(t)
    if r is not None:
        i, u, x0, x1 = r; return V((lerp(x0, x1, u), 0, 14.2 + 0.05 * math.sin(i))), PI / 2, 'roll', u
    if t < ROLLS[-1][0] + ROLL_T:                                         # between rolls: hops up, a running step
        prev = [x for x in ROLLS if x[0] + ROLL_T <= t][-1] if t > ROLLS[0][0] else (T_GO, 6.85, 7.05)
        nxt = [x for x in ROLLS if x[0] > t][0]
        a = prev[0] + ROLL_T if prev[0] != T_GO else T_GO; xa = prev[2]
        return V((lerp(xa, nxt[1], seg01(t, a, nxt[0])), 0, lerp(14.0, 14.2, ss(t, T_GO, ROLLS[0][0])))), PI / 2, 'run', None
    if t < T_DOOR[1]:
        b = path([(ROLLS[-1][0] + ROLL_T, V((12.55, 0, 14.2))), (T_DOOR[0], V((12.95, 0, 14.05))), (T_DOOR[1], V((13.5, 0, 14.05)))], t)
        return b, PI / 2, 'walk' if t > T_DOOR[0] else 'run', None
    if t < T_KOUT[0]:
        b = path([(T_INROOM[0], V((13.5, 0, 14.05))), (lerp(T_INROOM[0], T_INROOM[1], 0.55), V((16.1, 0, 14.85))), (T_INROOM[1], K_DARK)], t, smooth=False) if t < T_INROOM[1] else K_DARK.copy()
        if t >= T_KBACK[0]: b = lerp3(K_DARK, K_DARK + V((-0.22, 0, 0)), ss(t, *T_KBACK))
        yaw = PI / 2 + 0.06
        if T_POINT[0] + 0.5 < t: yaw = alerp(yaw, -PI / 2 - 0.1, ss(t, T_POINT[0] + 0.5, T_POINT[0] + 1.0))   # turns to look at Tibs
        return b, yaw, 'run' if t < T_INROOM[1] - 0.15 else 'stand', None
    if t < T_TURNRUN[0]:
        pts = [(T_KOUT[0], K_DARK + V((-0.22, 0, 0))), (T_KOUT[0] + 1.3, V((16.0, 0, 15.75))), (T_KOUT[0] + 2.2, V((14.35, 0, 15.45))), (T_KOUT[1], V((13.35, 0, 14.25)))]
        b = path(pts, t, smooth=False)
        return b, ang_to(b, path(pts, t + 0.1, smooth=False)) if t < T_KOUT[1] - 0.1 else -PI / 2, 'walk', None
    b = V((13.35, 0, 14.25)) + V((-2.4 * max(0.0, t - T_TURNRUN[1] + 0.1), 0, 0))
    return b, alerp(-PI / 2, -PI / 2 - 0.05, 1.0), 'run' if t > T_TURNRUN[1] - 0.1 else 'stand', None

_GP = {}
def gait_phase(t, stride):
    key = (round(t, 4), stride)
    if key in _GP: return _GP[key]
    m = k_track(t)[2]; d = 0.0; tt = t; prev = V(k_track(t)[0])
    for _ in range(240):
        t2 = tt - 1 / 48
        if t2 < -TAIL - 0.5: break
        tr = k_track(t2)
        if tr[2] != m: break
        b2 = V(tr[0]); d += float(np.linalg.norm((prev - b2)[[0, 2]])); prev = b2; tt = t2
    if len(_GP) > 4000: _GP.clear()
    _GP[key] = PI * d / (2 * stride); return _GP[key]
def has_sword(t): return T_DRAW[0] + 0.15 <= t
def knight_pose(t):
    b, yaw, mode, ru = k_track(t); Wk = hd.Ry(yaw); fw = yfwd(yaw); sc = scene(t)
    P = dict(base=tuple(b), yaw=yaw, eyes='open', mouth='neutral', brow=0.0, lean=0.04 + 0.012 * math.sin(t * 2.7), cape_t=t,
             cape_sway=0.2 * math.sin(t * 2.0), rpalm_local=False, lpalm_local=False, rgrip=0.85, lgrip=0.4,
             head=(0.12 * math.sin(t * 0.9), 0.0, 0.0))
    if mode == 'walk': P.update(walk=gait_phase(t, 0.3), stride=0.3, lift=0.11)
    if mode == 'run': P.update(walk=gait_phase(t, 0.45), stride=0.45, lift=0.17, lean=0.2, mouth='grit', eyes='wide', brow=0.5)
    rest_r = b + Wk @ V((0.3, 0.88, 0.1)); rest_l = b + Wk @ V((-0.3, 0.88, 0.1))
    P['rh_w'] = tuple(rest_r + V((0, 0.02 * math.sin(t * 2.1), 0))); P['lh_w'] = tuple(rest_l + V((0, 0.02 * math.sin(t * 2.3), 0)))
    P['rpalm'] = tuple(Wk @ V((-1.0, 0, 0.2))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0.2)))
    blade = None
    if t < T_STOP:
        P.update(mouth='smile' if t < T_DECEL else 'neutral', eyes='open', brow=-0.2)
        if mode == 'run':                                                 # running arms swing
            ph = gait_phase(t, 0.45); sw = math.sin(ph)
            P['rh_w'] = tuple(b + Wk @ V((0.3, 1.0 + 0.08 * sw, 0.2 + 0.25 * sw))); P['lh_w'] = tuple(b + Wk @ V((-0.3, 1.0 - 0.08 * sw, 0.2 - 0.25 * sw)))
    elif t < T_CREEP[0]:
        sn = win(t, T_SNIFF[0], T_SNIFF[1], 0.25)
        P.update(lean=0.1 * sn, head=(0.0, 0.15 * sn, 0.1 * sn), eyes='half' if sn > 0.5 else 'open', mouth='o' if sn > 0.5 else 'neutral', brow=0.3)
        if t > T_SHADOW - 0.3:
            g = ss(t, *T_GUARD); P.update(eyes='wide', mouth='o', brow=0.9, crouch=0.08 * g, lean=-0.06 * g, head=(0.0, 0.12 * g, 0.0))
            P['rh_w'] = tuple(lerp3(rest_r, b + Wk @ V((0.18, 1.35, 0.32)), g)); P['lh_w'] = tuple(lerp3(rest_l, b + Wk @ V((-0.2, 1.3, 0.32)), g))
            P['rpalm'] = tuple(Wk @ V((0, 0, 1.0))); P['lpalm'] = tuple(Wk @ V((0, 0, 1.0)))
            P['rgrip'] = 0.95; P['lgrip'] = 0.95
    elif t < T_C1 + 0.6:
        P.update(eyes='wide', mouth='o' if t > T_C1 else 'grit', brow=0.8, crouch=0.06, lean=0.08)
        P['rh_w'] = tuple(b + Wk @ V((0.2, 1.25, 0.3))); P['lh_w'] = tuple(b + Wk @ V((-0.2, 1.2, 0.3))); P['rgrip'] = 0.95; P['lgrip'] = 0.95
    elif t < T_GO:
        P.update(mouth='smile', brow=-0.3)
        if T_KWAIT[0] + 0.6 <= t < T_KWAIT[1]:                            # waits in the dark: taps his foot, arms crossed
            tap = abs(math.sin((t - T_KWAIT[0]) * 7.0)); P['rf'] = (0.13, 0.09 + 0.07 * tap, 0.12); P['lf'] = (-0.12, 0.08, -0.02)
            P['rh_w'] = tuple(b + Wk @ V((0.27, 1.0, -0.02))); P['lh_w'] = tuple(b + Wk @ V((-0.27, 1.0, -0.02)))
            P['rpalm'] = tuple(Wk @ V((-1.0, 0, 0))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0))); P['rgrip'] = 0.7; P['lgrip'] = 0.7
            P['rpole_c'] = (1.0, 0.2, -0.6); P['lpole_c'] = (-1.0, 0.2, -0.6)
            P.update(mouth='neutral', brow=0.4, head=(0.0, -0.05, 0.12 * math.sin(t * 2)))
        if T_HIGH < t < T_HIGH + 0.6: P.update(head=(0.0, -0.25 * win(t, T_HIGH, T_HIGH + 0.6, 0.15), 0.0), mouth='smile')   # nods: thanks
        if t >= T_SIGN[0] + 0.3:
            P.update(eyes='wide', mouth='open' if T0['05'] < t < tend('05') and int(t * 7) % 2 else 'smile', brow=-0.6)
    elif t < ROLLS[-1][0] + ROLL_T + 0.3:
        P.update(eyes='wide', mouth='open', brow=-0.5)
    elif t < T_INROOM[1]:
        P.update(eyes='wide', mouth='grit', brow=0.4)
    elif t < T_KOUT[0]:
        dark = t < T_WHOOMP
        P.update(eyes='wide', mouth='o' if T_GULP[0] < t < T_GULP[1] or t > T_WHOOMP else 'grit', brow=0.9 if dark else 0.6)
        if t > T_GULP[0]: P['head'] = (0.25 * math.sin(t * 1.6) * (1 if dark else 0), 0.25 if dark else 0.15, 0.0)
        g = ss(t, T_GULP[0], T_GULP[1])
        if t > T_KBACK[0]: P.update(lean=-0.18 * ss(t, *T_KBACK) * (1 - ss(t, T_POINT[0], T_POINT[0] + 0.5)), head=(0.0, 0.3, 0.0))
        if t > T_POINT[0] + 0.5: P.update(mouth='o', brow=0.5, head=(0.0, 0.0, 0.0))
        if t > T_LOWER[0]: P.update(mouth='frown', eyes='half', brow=0.7, head=(0.0, -0.2 * ss(t, *T_LOWER), 0.0))
    else:
        P.update(mouth='frown', eyes='half', brow=0.6, head=(0.0, -0.25, 0.0), lean=0.1)
        if t > T_TURNRUN[0]: P.update(mouth='grit', eyes='wide', brow=0.5, head=(0.0, 0.0, 0.0), crouch=0.15 * win(t, T_TURNRUN[0], T_TURNRUN[1] + 0.2, 0.1))
    # the sword: drawn on "Boss room!", held through the race, lowered in shame
    if has_sword(t) and t < T_TAIL:
        dr = ss(t, *T_DRAW)
        hand = lerp3(b + Wk @ V((-0.15, 0.95, -0.05)), b + Wk @ V((0.35, 1.45, 0.35)), dr)
        blade = nz(lerp3(Wk @ V((0.3, -0.6, -0.3)), Wk @ V((0.15, 0.85, 0.45)), dr))
        if t >= T_GO - 0.2:
            hand = b + Wk @ V((0.33, 1.05, 0.3)); blade = nz(Wk @ V((0.1, 0.35, 1.0)))
        if t >= T_INROOM[1] - 0.2:
            g = ss(t, T_GULP[0], T_GULP[1]); hand = b + Wk @ V((0.25, lerp(1.05, 1.3, g), 0.35)); blade = nz(Wk @ V((0.05, lerp(0.35, 1.0, g), 1.0)))
            if t > T_LOWER[0]:
                lw = ss(t, *T_LOWER); hand = lerp3(hand, b + Wk @ V((0.32, 0.85, 0.12)), lw); blade = nz(lerp3(blade, Wk @ V((0.1, -0.8, 0.5)), lw))
        P['rh_w'] = tuple(hand); P['_blade'] = blade; P['rgrip'] = 0.95
        P['rpalm'] = tuple(nz(np.cross(blade, fw)) if np.linalg.norm(np.cross(blade, fw)) > 0.2 else Wk @ V((-1, 0, 0)))
    if mode == 'roll':                                                    # tucked forward roll about the hips
        u = ru; a = 2 * PI * (0.3 * sm(u) + 0.7 * u)
        P.pop('walk', None); P.update(crouch=0.36, lean=0.6, head=(0.0, -0.8, 0.0), eyes='closed', mouth='grit')
        P['rh_w'] = None; P['lh_w'] = None; P['rh'] = (0.22, 0.75, 0.35); P['lh'] = (-0.22, 0.75, 0.35)
        P['rf'] = (0.13, 0.28, 0.18); P['lf'] = (-0.13, 0.28, 0.12)
        P['pitch'] = a; piv = V((0.0, 0.55, 0.0)); Rb = hd.Ry(yaw) @ hd.Rx(a)
        lift = 0.34 * math.sin(PI * u)
        P['base'] = tuple(b + V((0, lift, 0)) + Wk @ piv - Rb @ piv)
        if '_blade' in P: P['_blade'] = nz(Rb @ V((0.1, 0.35, 1.0)))
        P['_roll'] = True
    for k_ in ('rh_w', 'lh_w'):
        if P.get(k_) is None: P.pop(k_, None)
    P.setdefault('rpole_c', (1.0, -0.4, -0.3)); P.setdefault('lpole_c', (-1.0, -0.4, -0.3))
    return P
def _xf(X, Pa, Pb):
    """a world point of pose Pa carried into pose Pb's base + yaw"""
    rel = hd.Ry(Pa['yaw']).T @ (V(X, float) - V(Pa['base'], float)); return V(Pb['base'], float) + hd.Ry(Pb['yaw']) @ rel
def smooth_switch(t, key_fn, pose_fn, build_fn, blend=0.16):
    """when the motion mode switches, hands + feet + spine glide from the old pose into the new one (no snaps, body_qa 'pop')"""
    P = pose_fn(t); k0 = key_fn(t); ts = None
    for i in range(1, int(blend * 48) + 1):
        if key_fn(t - i / 48) != k0: ts = t - (i - 1) / 48; break
    if ts is None: return P, build_fn(P)
    w = sm(min(1.0, (t - ts) / blend)); live = hd.human; hd.human = getattr(live, '__wrapped__', live)   # dry solves are not characters (body_qa)
    try:
        Po = pose_fn(ts - 1 / 48); build_fn(Po)
        P['yaw'] = alerp(Po['yaw'], P['yaw'], w); Pn = dict(P); build_fn(Pn)
    finally: hd.human = live
    for sd in 'rl':
        P[sd + 'h_w'] = tuple(lerp3(_xf(Po['_' + sd + 'wrist'], Po, P), Pn['_' + sd + 'wrist'], w))
        P[sd + 'f_w'] = tuple(lerp3(_xf(Po['_' + sd + 'ankle'], Po, P), Pn['_' + sd + 'ankle'], w))
    for k_ in ('lean', 'crouch', 'side', 'twist'):
        if isinstance(Po.get(k_, 0.0), (int, float)) and isinstance(P.get(k_, 0.0), (int, float)): P[k_] = lerp(Po.get(k_, 0.0), P.get(k_, 0.0), w)
    if Po.get('head') is not None and P.get('head') is not None: P['head'] = tuple(lerp3(Po['head'], P['head'], w))
    return P, build_fn(P)
_KP = {}
def knight_pose_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        _KP[t] = smooth_switch(t, lambda x: k_track(x)[2], knight_pose, QE.knight)
    return _KP[t]
def hand_grip(P): return V(P['_rwrist']) + 0.07 * V(P['_rdir'])
def knight_layers(t):
    P, Qk = knight_pose_cache(t); q = [Qk, QEG.shield_back(P)]
    if '_blade' in P:
        q.append(hd.sword(tuple(hand_grip(P)), P['_blade'], P['_rpalm'], length=0.85))
    if not P.get('_roll'): q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.26, y=0.006, color=(22, 27, 42)))
    return q

# =====================================================================================================================
#                                                      TIBS
# =====================================================================================================================
_SOLVE = {}
def _solved(base, yaw, action, t, progress):
    p = A.tibs_pose(base, yaw, action, t=t, progress=progress); A.tibs(p); return p
def reach_base(name, action='reach', apex=1.0, side=0.0):
    """where Tibs stands so the pole tip (1.36 m from his grip) just meets the wick of torch `name` at full reach"""
    key = (name, action, apex, side)
    if key in _SOLVE: return _SOLVE[key]
    w = wick(name); pos, n = TPOS[name]; out = nz(V((n[0], 0, n[2])))
    side_v = V((-out[2], 0, out[0])) * side
    yaw = ang_to(V((0, 0, 0)), -out)
    lo, hi = 0.3, 1.6
    for _ in range(18):
        d = 0.5 * (lo + hi); b = V((w[0], 0, w[2])) + out * d + side_v
        p = _solved(b, yaw, action, 0.0, 0.5 * apex)
        g = A.tibs_anchors(p)['right_grip']; dist = np.linalg.norm(w - g)
        if dist > 1.33: hi = d
        else: lo = d
    _SOLVE[key] = (b, yaw); return _SOLVE[key]
for _n in ('c2_1', 'c2_2', 'c2_3', 'c2_4'): reach_base(_n)
reach_base('high', 'hop', 1.0)                                        # solved once at load (QA sees one Tibs, not the search)
def tb_track(t):
    """(base, yaw, action, progress, flame, pole) ; pole = 'reach:<torch>' | 'run' | 'low' | 'left' | 'none'"""
    flame = 1.0
    if t < 0 or t < T_STOP - 0.3:                                         # ahead of the lens in corridor 1 (never in shot)
        z = min(kz_run(max(t, -TAIL)) + 3.4, 12.6)
        return V((0.5, 0, z)), 0.0, 'run', 0.0, 1.0, 'run'
    if t < T_C1 - 0.55:                                                   # round the corner already; creeps: pole low ahead -> his shadow on the wall
        u = ss(t, T_SHADOW - 0.3, T_SHADOW + 0.9)
        b = lerp3(V((4.15, 0, 14.2)), V((3.5, 0, 14.0)), u)
        return b, PI, 'run', 0.0, 1.0, 'low'
    if t < T_C1 + 0.35:
        b, yaw = reach_base('c2_1'); b0 = V((3.5, 0, 14.0))
        u = ss(t, T_C1 - 0.55, T_C1 - 0.15)
        return lerp3(b0, b, u), alerp(PI, yaw, u), 'reach', ss(t, T_C1 - 0.4, T_C1), 1.0, 'reach:c2_1'
    legs = [('c2_1', T_C1 + 0.35, 'c2_2', T_C2), ('c2_2', T_C2 + 0.3, 'c2_3', T_C3)]
    for a_n, a_t, b_n, b_t in legs:
        if t < b_t + 0.3:
            pa, ya = reach_base(a_n); pb, yb = reach_base(b_n)
            if t < b_t - 0.35:
                u = ss(t, a_t, b_t - 0.35); b = lerp3(pa, pb, u); return b, ang_to(pa, pb), 'run', 0.0, 1.0, 'run'
            return pb, yb, 'reach', ss(t, b_t - 0.35, b_t), 1.0, 'reach:' + b_n
    hb, hy = reach_base('high', 'hop', 1.0)
    if t < T_HOPS[0]:
        pa, _ = reach_base('c2_3'); u = ss(t, T_C3 + 0.3, T_HOPS[0] - 0.3)
        if t < T_HOPS[0] - 0.3: return lerp3(pa, hb, u), ang_to(pa, hb), 'run', 0.0, 1.0, 'run'
        return hb, hy, 'reach', ss(t, T_HOPS[0] - 0.3, T_HOPS[0]), 1.0, 'reach:high'
    if t < T_HOPS[2] + 0.55:
        i = min(2, int((t - T_HOPS[0]) / 1.05)); u = seg01(t, T_HOPS[i], T_HOPS[i] + 0.55)
        return hb, hy, 'hop', u, 1.0, f'hop{i}:high'
    if t < T_WIPE[1]:
        act = 'thumbs_up' if t < T_THUMB[1] else 'wipe'; pr = ss(t, *(T_THUMB if t < T_THUMB[1] else T_WIPE))
        return hb, hy - 0.9 * win(t, T_THUMB[0], T_THUMB[1] + 0.2, 0.15), act, pr, 1.0, 'rest'
    c4b, c4y = reach_base('c2_4')
    if t < T_C4:
        u = ss(t, T_WIPE[1], T_C4 - 0.35)
        if t < T_C4 - 0.35: return lerp3(hb, c4b, u), ang_to(hb, c4b), 'run', 0.0, 1.0, 'run'
        return c4b, c4y, 'reach', ss(t, T_C4 - 0.35, T_C4), 1.0, 'reach:c2_4'
    if t < ROLLS[0][0] + 0.2:                                             # turns: NO NO NO, waves his arm
        u = ss(t, T_C4 + 0.2, T_C4 + 0.6); return c4b, alerp(c4y, -PI / 2, u), 'panic' if t > T0['06'] - 0.4 else 'reach', 0.6, 1.0, 'rest'
    p_run0 = c4b; p_flee = V((9.35, 0, 13.12))
    if t < T_OUT1:                                                        # bolts down the corridor
        u = ss(t, ROLLS[0][0] + 0.2, T_OUT1); return lerp3(p_run0, p_flee, u), PI / 2, 'run', 0.0, 1.0, 'run'
    if t < T_STRIKE1[1]:
        return p_flee, PI / 2 - 0.4, 'strike', ss(t, *T_STRIKE1), 0.0, 'left'
    if t < T_PASS:
        return p_flee, PI / 2 - 0.4, 'run', 0.0, 1.0, 'run'
    if t < T_SPIN[1]:
        return p_flee, PI / 2, 'spin', seg01(t, *T_SPIN), 0.0, 'run'
    if t < T_STRIKE2[1]:
        return p_flee, PI / 2 - 0.4, 'strike', ss(t, *T_STRIKE2), 0.0, 'left'
    p_door = V((12.2, 0, 13.2)); p_in = V((15.25, 0, 14.75))
    if t < T_TIBS_DOOR:                                                   # runs after him (the run wind takes the flame at T_OUT3)
        b = path([(T_STRIKE2[1], p_flee), (T_TIBS_DOOR - 2.0, p_door), (T_TIBS_DOOR, p_in)], t, smooth=False)
        if T_STRIKE2[1] + 2.4 < t < T_TIBS_DOOR - 2.0: b = p_door.copy()       # catches his breath by the door
        fl = 0.0 if t > T_OUT3 else 1.0
        return b, PI / 2 if t < T_TIBS_DOOR - 2.0 else ang_to(p_door, p_in), 'run' if not (T_STRIKE2[1] + 2.4 < t < T_TIBS_DOOR - 2.0) else 'panic', 0.0, fl, 'run' if fl else 'low'
    yb = ang_to(p_in, V(E.BRAZIER_CENTER))
    if t < T_STRIKE3[0]: return p_in, yb, 'collapse', ss(t, *T_COLLAPSE), 0.0, 'left'
    if t < T_THROWM[0]: return p_in, yb, 'strike', ss(t, *T_STRIKE3), 0.0, 'left'
    if t < T_POINT[0]:
        return p_in, yb, 'strike' if t < T_THROWM[1] else 'collapse', 1.0, 0.0, 'left'
    yk = ang_to(p_in, K_DARK)
    if t < T_BOX[0]: return p_in, alerp(yb, yk, ss(t, T_POINT[0], T_POINT[0] + 0.3)), 'kneeling_point', 1.0, 0.0, 'left'
    if t < T_BOX[1] + 0.3: return p_in, yk, 'catch', ss(t, T_BOX[0], T_BOX[1]), 0.0, 'left'
    return p_in, alerp(yk, ang_to(p_in, V((13.3, 0, 14.2))), ss(t, T0['13'] - 0.3, T0['13'] + 0.2)), 'point_pole', 1.0, 0.0, 'pointdoor'
def tibs_pose_at(t):
    b, yaw, act, pr, flame, pole = tb_track(t)
    tt = t * (0.45 if pole == 'low' else 1.0)
    p = A.tibs_pose(b, yaw, act, t=tt, progress=pr)
    if act == 'hop':
        i = int(pole[3]); p['base'] = V(p['base']) - V((0, 0.19 * math.sin(PI * pr) * (1 - (0.45, 0.72, 1.0)[i]), 0))
    if act in ('strike', 'collapse', 'kneeling_point', 'catch') and t > T_TIBS_DOOR: p['crouch'] = 0.3
    return p
def tibs_state(t):
    """solved pose + pole (grip, rotation, flame) or None"""
    b, yaw, act, pr, flame, pole = tb_track(t)
    sweat = 0.0 if t < T_HOPS[0] else 1.0
    p, Q = smooth_switch(t, lambda x: tb_track(x)[2], tibs_pose_at, lambda P_: A.tibs(P_, sweat=sweat, t=t))
    an = A.tibs_anchors(p); g = an['right_grip']; Wy = hd.Ry(yaw); fw = yfwd(yaw)
    axis = None; grip = g
    if pole.startswith('reach:') or pole.startswith('hop'):
        w = wick(pole.split(':')[1]); axis = nz(w - g)
    elif pole == 'run': axis = nz(fw * 0.55 + V((0, 0.83, 0)))
    elif pole == 'low': axis = nz(fw * 0.95 + V((0, 0.12, 0)))
    elif pole == 'rest': axis = nz(fw * 0.25 + V((0, 0.97, 0)))
    elif pole == 'left': grip = an['left_grip']; axis = nz(V((0, 1.0, 0)) + fw * 0.15)
    elif pole == 'pointdoor': axis = nz(fw * 0.9 + V((0, 0.4, 0)))
    pole_st = None
    if axis is not None:
        R = A._rotation(axis); pole_st = (grip, R, flame)
    return p, Q, pole_st, (act, pr)
_TB = {}
def tibs_cache(t):
    if t not in _TB:
        if len(_TB) > 64: _TB.pop(next(iter(_TB)))
        _TB[t] = tibs_state(t)
    return _TB[t]
def pole_tip(t):
    _, _, ps, _ = tibs_cache(t)
    if ps is None: return None
    return V(ps[0]) + ps[1] @ A.POLE_TIP
def tibs_layers(t):
    p, Q, ps, (act, pr) = tibs_cache(t); L = [Q, QE.contact_shadow(p['base'][0], p['base'][2], 0.2, 0.16, y=0.007, color=(22, 27, 42))]
    if ps is not None: L.append(A.lighter_pole(ps[0], ps[1], flame=ps[2], t=t))
    an = A.tibs_anchors(p)
    for (a_, b_) in (T_STRIKE1, T_STRIKE2, T_STRIKE3):                    # a match in the right hand, struck on the box
        if a_ - 0.1 <= t < b_ + (0.0 if (a_, b_) != T_STRIKE3 else T_THROWM[0] - b_):
            lit = ss(t, a_ + 0.35, a_ + 0.45)
            L.append(A.strike_match(an['right_grip'], nz(yfwd(p['yaw']) * 0.4 + V((0, 0.9, 0))), flame=lit, t=t))
    if t < T_BOX[0] or t >= T_BOX[1]:
        pass
    return L
def tibs_shadow(t):
    """the horned shadow on the left wall of corridor 1 (cast by his pole flame from round the corner)"""
    if not (T_SHADOW - 0.35 <= t < T_C1 - 0.4): return []
    p, _, ps, _ = tibs_cache(t)
    tip = pole_tip(t)
    if tip is None: return []
    head = V(p['_head']); src = head + V((0.0, -0.2, -0.42))               # his low flame right in front of him: a clean, symmetric horned head
    q = A.horn_shadow(p, src, (0.0, 0.0, 15.5), (0.0, 0.0, -1.0))
    if not q: return q
    allp = np.concatenate([V(f['p']) for f in q]); c0 = V((allp[:, 0].mean(), allp[:, 1].min(), 15.5))
    c1 = V((0.35 + 1.3 * (head[0] - 3.5), 0.75, 15.5)); k = 1.75            # staged: big, thrown down corridor 1's end wall (slides as he creeps)
    out = []
    for f in q:
        g = dict(f); g['p'] = [tuple(c1 + (V(v) - c0) * V((k, k, 1.0))) for v in f['p']]
        if 'c' in g: g['c'] = c1 + (V(f['c']) - c0) * V((k, k, 1.0))
        out.append(g)
    return out

# =====================================================================================================================
#                                                      THE MANAGER (boss)
# =====================================================================================================================
B_POS = V((19.2, 0.0, 14.6)); B_WALL_YAW = PI / 2 + 0.08; B_FACE_YAW = ang_to(B_POS, K_DARK)
def boss_state(t):
    if t < T_EYES - 0.1: return None
    if t < T_WHOOMP:
        p = A.manager_pose(tuple(B_POS), B_WALL_YAW, 'wall_pose'); scan = 0.55 * math.sin((t - T_EYES) * 1.7) + 0.25 * math.sin(t * 4.1) * ss(t, T0['08'], T0['08'] + 0.3)
        p['head'] = (scan, 0.1, 0.0); return p, dict(eyes=ss(t, T_EYES - 0.1, T_EYES + 0.3), dark=True)
    if t < T_BTURN[0]: return A.manager_pose(tuple(B_POS), B_WALL_YAW, 'wall_pose'), dict(eyes=1.0, dark=False)
    if t < T_BTURN[1] + 0.05:
        p = A.manager_pose(tuple(B_POS), B_WALL_YAW, 'turn', progress=seg01(t, *T_BTURN))
        p['yaw'] = alerp(B_WALL_YAW, B_FACE_YAW, ss(t, *T_BTURN)); return p, dict(eyes=1.0, dark=False)
    if t < T_SIGH[0]: p = A.manager_pose(tuple(B_POS), B_FACE_YAW, 'glare'); return p, dict(eyes=1.0, dark=False)
    if t < T_BTHROW[0]: return A.manager_pose(tuple(B_POS), B_FACE_YAW, 'sigh', progress=ss(t, *T_SIGH)), dict(eyes=1.0, dark=False)
    if t < T_BTHROW[1] + 0.15: return A.manager_pose(tuple(B_POS), B_FACE_YAW + 0.1, 'throw', progress=ss(t, *T_BTHROW)), dict(eyes=1.0, dark=False)
    return A.manager_pose(tuple(B_POS), B_FACE_YAW + 0.12, 'point', progress=1.0), dict(eyes=1.0, dark=False)
def boss_key(t):
    for i, c_ in enumerate((T_WHOOMP, T_BTURN[0], T_BTURN[1] + 0.05, T_SIGH[0], T_BTHROW[0], T_BTHROW[1] + 0.15)):
        if t < c_: return i
    return 6
_BS = {}
def boss_cache(t):
    if t not in _BS:
        if len(_BS) > 64: _BS.pop(next(iter(_BS)))
        st = boss_state(t)
        if st is None: _BS[t] = None
        else:
            P_, Q_ = smooth_switch(t, boss_key, lambda x: (boss_state(x) or boss_state(T_EYES))[0], lambda P__: A.manager(P__, t=t, **st[1]))
            _BS[t] = (P_, Q_)
    return _BS[t]

# =====================================================================================================================
#                                                      FLYING PROPS
# =====================================================================================================================
_HAND_AT = {}
def _hand_at(which, t):
    if (which, t) not in _HAND_AT:
        if which == 'tibs_r': _HAND_AT[(which, t)] = A.tibs_anchors(tibs_cache(t)[0])['right_grip']
        elif which == 'tibs_l': _HAND_AT[(which, t)] = A.tibs_anchors(tibs_cache(t)[0])['left_grip']
        else:
            bs = boss_cache(t); _HAND_AT[(which, t)] = A.manager_anchors(bs[0])['throw_hand'] if bs else B_POS + V((0, 1.6, 0))
    return _HAND_AT[(which, t)]
def props(t):
    L = []
    if T_THROWM[0] <= t < T_WHOOMP:                                       # the last lit match arcs into the brazier
        u = seg01(t, T_THROWM[0], T_WHOOMP); p0 = _hand_at('tibs_r', T_THROWM[0]); p1 = V(E.BRAZIER_WICK) + V((0, 0.15, 0))
        L.append(A.strike_match(arc(p0, p1, 0.9, u), nz(V((math.sin(t * 14), 1.0, math.cos(t * 14)))), flame=1.0, t=t))
    if T_BOX[0] <= t < T_BOX[1]:                                          # the new matchbox, spinning, big and readable
        u = seg01(t, T_BOX[0], T_BOX[1]); p0 = _hand_at('boss', T_BOX[0]); p1 = _hand_at('tibs_l', T_BOX[1])
        L.append(A.matchbox(arc(p0, p1, 0.8, u), hd.Ry(u * 9) @ hd.Rx(u * 5), scale=1.0))
    if t >= T_BOX[1] and t < T_TAIL:                                      # held up in his left hand
        p = tibs_cache(t)[0]; an = A.tibs_anchors(p)
        L.append(A.matchbox(V(an['left_grip']) + V((0, 0.05, 0)), hd.Ry(p['yaw']), scale=0.9))
    return L

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
GLIDE = {'stop': 0.8, 'work': 0.9, 'sign': 0.6, 'race': 0.5, 'door': 0.7, 'dark': 1.2, 'loop': 0.9}
def crom(pts, u):
    """Catmull-Rom through key points (u = 0..1 over the whole list)"""
    P_ = [V(p, float) for p in pts]; n = len(P_) - 1; x = min(max(u, 0.0), 1.0) * n; i = min(int(x), n - 1); f = x - i
    p0 = P_[max(i - 1, 0)]; p1 = P_[i]; p2 = P_[i + 1]; p3 = P_[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
def kpos(t): return V(k_track(t)[0])
def cam_shot(t):
    if t >= 0:
        sc = scene(t); i = _CN.index(sc); tc = _CT[sc]
        if sc in GLIDE and i > 0 and t < tc + GLIDE[sc]:
            pa, ga, fa = cam_raw(t, _CN[i - 1]); pb, gb, fb = cam_raw(t, sc); w = ss(t, tc, tc + GLIDE[sc])
            return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_raw(t, scene(t))
SH_END = V((0.6, 1.45, 9.4)); SH_LOOK = V((0.25, 1.75, 15.5))
def cam_raw(t, sc):
    a, b_ = _CT[sc], cut_end(sc); u = ss(t, a, b_)
    if sc == 'run' or t < 0:
        kb = V(k_track(t)[0]) if t >= 0 else V((0.0, 0, kz_run(t)))
        bob = 0.03 * math.sin(t * 9.0)
        return kb + V((0.32, 1.45 + bob, 2.05)), kb + V((0.04, 1.3, 0.0)), 56
    if sc == 'stop':                                                      # slow push-in on his eyes
        kb = K_STOP; w = ss(t, a, T_SNIFF[0] + 0.3)
        return lerp3(kb + V((0.32, 1.45, 2.05)), kb + V((0.12, 1.56, 1.45)), w), kb + V((0.0, 1.55, 0.0)), lerp(56, 46, w)
    if sc == 'shadow':                                                    # orbits round his LEFT side to behind him: the end wall + shadow
        w = ss(t, a, a + 1.0); kb = K_STOP
        p0 = kb + V((0.12, 1.56, 1.45)); pos = crom([p0, V((0.9, 1.55, 12.3)), V((1.1, 1.5, 10.6)), SH_END], w)
        g = lerp3(kb + V((0.0, 1.55, 0.0)), SH_LOOK, ss(t, a + 0.55, a + 1.1))
        return pos, g, lerp(46, 62, w)
    if sc == 'reveal':                                                    # over his shoulder round the corner: Tibs big, the knight behind
        w = ss(t, a, T_C1 - 0.2)
        pos = crom([SH_END, V((0.95, 2.25, 11.4)), V((1.2, 2.15, 12.9)), V((2.6, 1.45, 14.6)), V((4.0, 1.0, 15.0)), V((4.55, 0.95, 14.95))], w)
        g = crom([SH_LOOK, V((2.0, 1.3, 15.2)), V((3.3, 1.0, 13.6)), V((2.4, 1.0, 13.3)), V((2.0, 1.0, 13.3))], w)
        return pos, g, 62
    if sc == 'work':                                                      # alongside Tibs down corridor 2
        tb = V(tb_track(t)[0]); x = min(max(tb[0] + 2.1, 4.9), 6.6)
        return V((x, 1.1, 15.1)), V((x - 2.5, 0.95, 13.5)), 62
    if sc == 'hops':                                                      # past Tibs, looking back: Tibs hopping at the high torch, the knight waiting
        if t < a + 1.0:
            w = ss(t, a, a + 1.0); tb = V(tb_track(a)[0]); x0 = min(max(tb[0] + 2.1, 4.9), 6.6)
            return crom([V((x0, 1.1, 15.1)), V((7.4, 1.2, 15.1)), V((8.4, 1.2, 14.0)), V((8.3, 1.15, 12.95))], w), lerp3(V((x0 - 2.5, 0.95, 13.5)), V((6.15, 1.4, 14.95)), w), lerp(62, 60, w)
        return lerp3((8.3, 1.15, 12.95), (8.2, 1.18, 13.0), u), lerp3((6.15, 1.4, 14.95), (6.15, 1.45, 14.95), u), 60
    if sc == 'sign':                                                      # lifts to the sign down the corridor, then down to his face
        k_ = ss(t, T_SIGN[1] - 0.2, T_SIGN[1] + 0.6); kb = kpos(t)
        p1, g1 = V((6.3, 2.05, 15.0)), V((13.1, 2.5, 14.0))
        p2, g2 = kb + V((1.65, 1.45, 0.6)), kb + V((0.0, 1.45, 0.0))
        return lerp3(p1, p2, k_), lerp3(g1, g2, k_), lerp(52, 54, k_)
    if sc == 'race':                                                      # first ahead of them looking back, then alongside as he passes Tibs
        kb = kpos(t); side = ss(t, T_PASS + 0.2, T_PASS + 1.0)
        pA, gA = V((min(kb[0] + 2.7, 12.6), 1.2, 14.95)), V((kb[0] - 0.2, 0.75, 13.85))
        pB, gB = V((kb[0] - 1.6, 1.35, 15.25)), V((kb[0] + 0.6, 0.8, 13.8))
        return lerp3(pA, pB, side), lerp3(gA, gB, side), 62
    if sc == 'door':                                                      # behind him as he shoulders the door
        kb = kpos(t); return V((min(kb[0], 13.3) - 2.0, 1.55, 14.85)), V((min(kb[0], 13.3) + 2.0, 1.25, 14.0)), 60
    if sc == 'dark':                                                      # through the door after him, then round to his face: the red eyes above
        w = ss(t, a, T_INROOM[1] + 0.8)
        pos = crom([V((11.4, 1.55, 14.85)), V((14.2, 1.55, 15.1)), V((16.9, 1.5, 16.1)), V((18.35, 1.45, 16.2))], w)
        g = crom([V((15.4, 1.25, 14.0)), V((17.2, 1.3, 14.4)), V((18.6, 1.7, 14.5)), V((18.8, 1.8, 14.5))], w)
        push = ss(t, T_EYES, T_EYES + 3.0)
        return lerp3(pos, V((19.0, 1.5, 15.65)), push), lerp3(g, V((18.75, 1.75, 14.4)), push), lerp(58, 54, push)
    if sc == 'whoomp':                                                    # Tibs big at the door; on the WHOOMP the lens pulls up and back: all three + the fire
        r_ = ss(t, T_WHOOMP - 0.05, T_WHOOMP + 0.9)
        p0, g0 = V((13.7, 1.0, 15.25)), V((15.6, 0.75, 14.0))
        if t < a + 0.9:                                                   # swing from the knight's close-up round his back (north) to the door
            w = ss(t, a, a + 0.9); return crom([V((19.0, 1.5, 15.65)), V((17.6, 1.6, 16.6)), V((15.2, 1.3, 16.2)), p0], w), lerp3(V((18.75, 1.75, 14.4)), g0, w), lerp(54, 58, w)
        p1, g1 = V((17.55, 1.75, 17.7)), V((17.7, 1.2, 14.5))
        return lerp3(p0, p1, r_), lerp3(g0, g1, r_), lerp(58, 72, r_)
    if sc == 'loop':                                                      # the manager points; the knight trudges back to the door
        return lerp3((17.6, 1.6, 16.6), (17.9, 1.65, 16.8), u), lerp3((14.8, 1.15, 14.3), (14.1, 1.15, 14.2), u), 66
    return V((16.8, 1.6, 15.9)), V((13.3, 1.2, 14.2)), 62

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def in_room(t): return scene(t) in ('dark', 'whoomp', 'loop', 'tail') or (scene(t) == 'door' and t > T_DOOR[0] - 0.4)
def fire_state(t):
    if t < T_WHOOMP: return 'unlit', 0.0
    return ('whoomp', t - T_WHOOMP) if t - T_WHOOMP < 0.25 else ('lit', 0.0)
def world_layers(t):
    L = []; st = states(t); door = ss(t, *T_DOOR) if t >= 0 else 0.0
    tt = t if t >= 0 else t + 100.0
    L += list(E.corridor_environment(tt, states=st, door_open=door, rat=t < T_SIGN[0]))
    if in_room(t) or door > 0.02:
        fs, since = fire_state(t); L += list(E.boss_room_environment(tt, fire=fs, since=since, door_open=max(door, 0.0)))
        bs = boss_cache(t) if t >= 0 else None
        if bs is not None:
            L.append(bs[1])
            if t < T_WHOOMP:                                                # a soft red glow round each eye so they read in the dark
                k_ = ss(t, T_EYES - 0.1, T_EYES + 0.3)
                for e_ in A.manager_anchors(bs[0])['eyes']:
                    g_ = hd.ellip(V(e_), I3, (0.06 * k_ + 1e-3, 0.035 * k_ + 1e-3, 0.02), 8, 4, (150, 30, 40), closed=False)
                    for f_ in g_: f_['emit'] = f_['nobias'] = True
                    L.append(g_)
    L.append(tibs_shadow(t))
    if t >= T_SHADOW - 0.5 or scene(t) in ('shadow',): L += tibs_layers(t)
    L += props(t)
    L += knight_layers(t)
    # roll wind: a dust puff + a whoosh streak behind each roll
    for (a_, x0, x1) in ROLLS:
        if a_ + 0.2 <= t < a_ + 1.1: L.append(fx.puff(t, a_ + 0.2, (lerp(x0, x1, 0.5), 0.1, 14.0), life=0.8, n=8, r=0.5, col=(86, 92, 112), seed=int(a_ * 10)))
    for tb_ in (T_OUT1, T_PASS, T_OUT3):                                  # the flame blown out: a smoke curl at the pole tip
        if tb_ <= t < tb_ + 0.7:
            tip = pole_tip(tb_ - 0.02)
            if tip is not None: L.append(fx.puff(t, tb_, tuple(tip), life=0.7, n=7, r=0.25, col=(140, 140, 150), seed=int(tb_ * 7)))
    if T_WHOOMP <= t < T_WHOOMP + 0.9: L.append(fx.shock_ring(t, T_WHOOMP, tuple(V(E.BRAZIER_CENTER) + V((0, 0.95, 0))), life=0.9, r0=0.6, r1=3.6, col=(255, 170, 90)))
    return [l for l in L if l]
def world(t, cam=None, fov=None): return world_layers(t - DUR if t >= T_TAIL else t), None
def lights_for(t):
    st = states(t); extra = []
    tip = pole_tip(t) if t >= T_SHADOW - 0.5 else None
    if tip is not None and tibs_cache(t)[2][2] > 0.5: extra.append((tuple(tip + V((0, 0.12, 0))), (255, 160, 90), 1.25))
    for (a_, b_) in (T_STRIKE1, T_STRIKE2, T_STRIKE3):
        if a_ + 0.4 <= t < b_ + 0.1 or (a_, b_) == T_STRIKE3 and a_ + 0.4 <= t < T_WHOOMP:
            extra.append((tuple(A.tibs_anchors(tibs_cache(t)[0])['right_grip'] + V((0, 0.2, 0))), (255, 170, 100), 0.9))
    L = list(E.corridor_lights(t, states=st, extra=tuple(extra)))
    if in_room(t) or ss(t, *T_DOOR) > 0.02:
        fs, since = fire_state(t); dk = 0.12 if t < T_WHOOMP else 1.0           # pitch dark until the WHOOMP: only a thin door spill
        L += list(E.boss_room_lights(t, fire=fs, since=since, door_open=ss(t, *T_DOOR) * dk))
        if t >= T_WHOOMP: L.append(((17.4, 2.6, 15.6), (255, 170, 110), 1.6 * ss(t, T_WHOOMP, T_WHOOMP + 0.2)))   # fill so the faces read
    return L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    room_lit = t >= T_WHOOMP
    amb = 0.29 if not in_room(t) else (0.2 if not room_lit else 0.3)
    if not in_room(t) and pos[0] > 7.5: amb = lerp(0.29, 0.2, min(1.0, (pos[0] - 7.5) / 3.0))
    if in_room(t) and not room_lit: amb = 0.13 + 0.12 * (1 - ss(t, T_INROOM[0], T_INROOM[1]))
    R_ = Renderer(W, H, fog=E.FOG)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights_for(t), fov=fov, fog_start=7, fog_end=22, ambient=amb, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.22, tint=(16, 20, 32))
    arr[zb == 0] = V(E.FOG, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(q=('WHY DO DUNGEONS', 'ALWAYS HAVE', 'LIT TORCHES?'), m='MATCHES')
for _s in [*TX['q'], TX['m'], '0', '1', '2', '3']: font.check(_s)
WHT = (246, 242, 230); GOLD = (255, 214, 90); RED = (232, 52, 46); ORANGE = (255, 150, 70)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def question(d, t):
    a, b = T0['00'] - 0.05, tend('00') + 0.25
    if not (a <= t < b): return
    k = pop(t, a); y = 700 - 3 * 50
    for s, c, col in zip(TX['q'], (12, 13, 14), (WHT, WHT, ORANGE)):
        c = min(c, int(1020 / (len(s) * 6 - 1))); c = max(4, int(round(c * (0.6 + 0.4 * k)))); ctext(d, s, y, c, col, o=7); y += 8 * c + 30
M_CHANGES = [T_STRIKE1[0] + 0.2, T_STRIKE2[0] + 0.2, T_STRIKE3[0] + 0.2, T_BOX[1]]
def matches_hud(d, t):
    if not (T_C1 + 0.1 <= t < T_TAIL): return
    n = matches(t); k = pop(t, T_C1 + 0.1, 0.2)
    flash = max([win(t, c_, c_ + 0.6, 0.08) for c_ in M_CHANGES] + [0.0])
    x0, y0 = 46, 150; sc_ = 6
    d.rectangle([x0 - 12, y0 - 12, x0 + 470, y0 + 70], fill=(18, 16, 26))
    d.rectangle([x0 - 2, y0 + 2, x0 + 40, y0 + 46], fill=(163, 59, 52)); d.rectangle([x0 + 4, y0 + 8, x0 + 34, y0 + 40], fill=(217, 81, 54))
    ctext(d, TX['m'], y0 + 6, sc_, WHT, o=3, x=x0 + 60)
    col = RED if (flash > 0.3 and n < 3) or n == 0 else (GOLD if flash > 0.3 else WHT)
    big = int(round(sc_ * (1 + 0.5 * flash))); ctext(d, str(n), y0 + 6 - 4 * (big - sc_), big, col, o=4, x=x0 + 60 + tw(TX['m'], sc_) + 40)
def overlays(d, t):
    question(d, t); matches_hud(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'K': (244, 240, 58), 'N': (236, 236, 246), 'G': (120, 236, 110), 'B': (255, 96, 80)},
                    sub_y=0.66, hil={'TIBS', 'LIGHT', 'RUN', 'NEVER', 'BOSS', 'WALK', 'EITHER', 'SEE', 'ENTRANCE', 'EARLY', 'TOP', 'GOBLIN'})
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def dark_wipe(arr, t, t0, d):
    k = 1 - abs(t - t0) / d; k = k * k * (3 - 2 * k)
    return arr * (1 - 0.95 * k) + V(E.FOG, np.float32) * 0.95 * k
def frame_final(t):
    if t >= DUR: t = t - DUR
    if t >= T_TAIL: t = t - DUR                                           # the tail IS the moment before frame 0
    img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t); arr = np.asarray(im).astype(np.float32)
    for c_ in [IGN[n] for n in IGN if 0 <= IGN[n] < T_SIGN[0]]:           # every POOF: a warm flash
        if c_ <= t < c_ + 0.2: arr = fx.flash(arr, t, c_, 0.12, (255, 190, 120), 0.18)
    if T_WHOOMP <= t < T_WHOOMP + 0.4: arr = fx.flash(arr, t, T_WHOOMP, 0.1, (255, 200, 140), 0.55); arr = fx.shake(arr, t, T_WHOOMP, 0.35, 18)
    if T_SHADOW <= t < T_SHADOW + 0.3: arr = fx.zoom_punch(arr, t, T_SHADOW, 0.3, 0.05, 0.4, 0.4)
    if abs(t - (T_TAIL - DUR)) < 0.12 or abs(t - T_TAIL) < 0.12: arr = dark_wipe(arr, t if t >= 0 else t + DUR, T_TAIL, 0.12)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS[:-1] for f in (0.1, 0.5, 0.9)]))
    elif TEST == 'loop': ts = [round(T_TAIL - 0.2, 2), round(-TAIL + 0.05, 2) + DUR, 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_tib.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def cues():
    c = [('sneak', 0.0, T_C1 - 0.3), ('light_run', T_C1 - 0.3, T_GO - 0.3), ('chase', T_GO - 0.3, T_INROOM[1] + 0.2),
         ('heartbeat', T_INROOM[1] + 0.3, T0['08'] - 0.05), ('blind_sting', wt('08', 'see') - 0.6, wt('08', 'see') + 0.7),
         ('whoomp', T_WHOOMP, T_WHOOMP + 0.8), ('reset', T_WHOOMP + 1.1, T_TAIL - 0.05), ('sneak', T_TAIL, DUR)]
    return c
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.torches_music as TM
    s = Sound(DUR, loop=False, seed=91); sr = s.sr; n = s.n; t = s.t
    FX = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def T_(d): return s.T(d)
    def tone(t0, m, d, v, dec=3.0, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = T_(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX, x * np.minimum(1, tt / 0.005) * np.exp(-tt * dec), t0, v)
    def thud(t0, f=60, v=0.1, d=0.3): tt = T_(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def knock(t0, f=420, v=0.2, seed=0):
        tt = T_(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        put(FX, x + sfx.bandpass(r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5, 1500, 6000), t0, v)
    def clink(t0, v=0.03, seed=0, f=2600): knock(t0, f, v, seed)
    def hiss(t0, d, lo, hi, v, seed, att=0.01, dec=8.0):
        tt = T_(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), lo, hi) * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def fsst(t0, v=0.05, seed=0): hiss(t0, 0.16, 2500, 7000, v, seed, 0.004, 14)          # the match off-screen
    def flare(t0, v=0.08, seed=0): put(FX, sfx.poof(0.45, seed), t0, v); hiss(t0, 0.5, 300, 2000, v * 0.5, seed + 1, 0.01, 6)
    def steps(a, b, rate, v=0.05, heavy=False, seed=0, light=False):
        x = a; k = 0
        while x < b:
            if light: knock(x, 900 + 80 * (k % 3), v, seed + k)                 # goblin feet: quick light pats
            else: thud(x, 70 if not heavy else 50, v, 0.18); clink(x + 0.01, v * 0.35, seed + k)
            x += rate; k += 1
    # torches: fsst (off-screen match) + POOF on every ignition
    for k_, (nm, a_) in enumerate(sorted(IGN.items(), key=lambda kv: kv[1])):
        if 0 <= a_ < DUR: fsst(a_ - 0.14, 0.045, 10 + k_); flare(a_, 0.075, 20 + k_)
    for k_, nm in enumerate(n_ for n_ in IGN if -TAIL <= IGN[n_] < 0):   # the tail = before frame 0: its POOFs too
        fsst(IGN[nm] + DUR - 0.14, 0.045, 96 + k_); flare(IGN[nm] + DUR, 0.075, 97 + k_)
    # knight feet
    steps(0.0, T_DECEL, 0.27, 0.05, seed=100); steps(T_DECEL, T_STOP, 0.38, 0.04, seed=110)
    steps(T_CREEP[0], T_CREEP[1], 0.55, 0.03, seed=120)
    steps(T_C1 + 0.6, T_KWAIT[0] + 0.6, 0.42, 0.035, seed=130); steps(T_KWAIT[1], T_SIGN[1], 0.42, 0.035, seed=140)
    for k_ in range(int((T_KWAIT[1] - T_KWAIT[0] - 0.6) / 0.45)): knock(T_KWAIT[0] + 0.6 + 0.45 * k_, 300, 0.035, 150 + k_)   # foot taps
    put(FX, sfx.slash(0.3, 160), T_DRAW[0] + 0.1, 0.07); clink(T_DRAW[1] - 0.05, 0.05, 161, 3400)              # sword drawn
    steps(T_GO - 0.1, ROLLS[0][0], 0.24, 0.05, seed=170)
    for k_, (a_, x0, x1) in enumerate(ROLLS):                             # rolls: whoosh + armour clatter + landing
        put(FX, sfx.whoosh(0.5, 250, 1800, 180 + k_), a_, 0.09)
        for j in range(4): clink(a_ + 0.12 + 0.12 * j, 0.03, 190 + 10 * k_ + j, 2000 + 300 * j)
        thud(a_ + ROLL_T - 0.05, 55, 0.1, 0.25)
    steps(ROLLS[-1][0] + ROLL_T, T_DOOR[0], 0.24, 0.05, seed=230)
    tt = T_(0.9); creak = np.sin(2 * np.pi * np.cumsum(180 + 120 * np.sin(tt * 9) + 60 * tt) / sr) * (0.5 + 0.5 * np.sin(tt * 37)) * np.minimum(1, tt / 0.05) * np.exp(-tt * 2.5)
    put(FX, creak, T_DOOR[0] + 0.1, 0.04); thud(T_DOOR[0], 70, 0.12, 0.3)                                       # the door
    steps(T_INROOM[0], T_INROOM[1] - 0.15, 0.26, 0.045, seed=240); thud(T_INROOM[1] - 0.1, 50, 0.08, 0.3)
    tone(T_GULP[0] + 0.2, 52, 0.18, 0.025, dec=18)                                                              # gulp
    steps(T_KOUT[0], T_KOUT[1], 0.5, 0.035, seed=250); steps(T_TURNRUN[1], DUR, 0.24, 0.05, seed=260)
    # Tibs feet + gags
    for a_, b_ in ((T_C1 + 0.4, T_C2 - 0.35), (T_C2 + 0.35, T_C3 - 0.35), (T_C3 + 0.35, T_HOPS[0] - 0.3), (T_WIPE[1], T_C4 - 0.35),
                   (ROLLS[0][0] + 0.2, T_OUT1), (T_STRIKE2[1], T_STRIKE2[1] + 2.4), (T_TIBS_DOOR - 2.0, T_TIBS_DOOR)):
        steps(a_, b_, 0.13, 0.025, seed=int(a_ * 10), light=True)
    for k_, h_ in enumerate(T_HOPS):                                       # three hops, the third connects
        put(FX, sfx.whoosh(0.25, 600, 2200, 300 + k_), h_, 0.03); knock(h_ + 0.55, 500, 0.06, 310 + k_)
        tone(h_ + 0.25, 72 + 3 * k_, 0.12, 0.02, dec=20)
    for k_, tb_ in enumerate((T_OUT1, T_PASS, T_OUT3)):                    # the flame blown out: pff
        hiss(tb_, 0.35, 400, 3000, 0.07, 320 + k_, 0.005, 9); tone(tb_ + 0.02, 40, 0.3, 0.02, dec=10)
    for k_, (a_, b_) in enumerate((T_STRIKE1, T_STRIKE2, T_STRIKE3)):      # shaky strikes on the box, then the flare
        for j in range(3 if k_ < 2 else 2): put(FX, sfx.scratch(0.18, 330 + 10 * k_ + j), a_ + 0.05 + 0.12 * j, 0.05)
        flare(a_ + 0.38, 0.06, 340 + k_)
    put(FX, sfx.whoosh(0.6, 400, 2600, 350), T_SPIN[0], 0.07)                                                 # the spin
    put(FX, sfx.whoosh(0.5, 300, 1500, 351), T_THROWM[0], 0.05)                                               # the last match flies
    thud(T_COLLAPSE[0] + 0.2, 70, 0.06, 0.2)
    # WHOOMP
    put(FX, sfx.impact(1.4, 80, 30, 352, 1.3), T_WHOOMP, 0.5); hiss(T_WHOOMP, 1.6, 150, 2500, 0.18, 353, 0.02, 2.2)
    put(FX, sfx.whoosh(0.8, 200, 1200, 354), T_WHOOMP - 0.05, 0.12)
    tt = T_(DUR - T_WHOOMP - 1.0); crackle = sfx.bandpass(np.random.default_rng(355).normal(0, 1, len(tt)), 800, 5000) * (np.random.default_rng(356).random(len(tt)) > 0.985)
    put(FX, crackle * np.minimum(1, tt / 0.5), T_WHOOMP + 0.6, 0.12)                                         # the fire keeps crackling
    put(FX, sfx.whoosh(0.4, 200, 900, 357), T_BTURN[0], 0.05)                                                 # the boss turns (cape)
    hiss(T_SIGH[0], 0.8, 200, 900, 0.05, 358, 0.15, 2.5)                                                      # the sigh
    put(FX, sfx.whoosh(0.5, 300, 1800, 359), T_BOX[0], 0.07); knock(T_BOX[1], 650, 0.08, 360)
    for j in range(5): clink(T_BOX[1] + 0.02 + 0.04 * j, 0.025, 361 + j, 1500 + 200 * j)                     # matches rattle in the box
    # dungeon life: drips, a squeak, bat flutters (corridor only)
    for k_ in range(16):
        td = 0.9 + k_ * 1.9
        if td < T_INROOM[0]: tone(td, 86 + (k_ * 5) % 9, 0.1, 0.014, dec=28)
    tone(4.4, 96, 0.08, 0.012, dec=30); tone(4.52, 98, 0.08, 0.01, dec=30)                                    # the rat
    # the dark room: a slow heartbeat + a low stone hum so the wordless beat is never dead air
    hb_ = T_INROOM[1] + 0.2
    while hb_ < T_WHOOMP - 0.3:
        k_ = 1.0 if hb_ < T0['08'] - 0.2 else 0.35; thud(hb_, 48, 0.16 * k_, 0.22); thud(hb_ + 0.24, 44, 0.11 * k_, 0.2); hb_ += 0.82
    tt = T_(T_WHOOMP - T_INROOM[0]); hum = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.5 * tt)) * np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt) / 0.2)
    put(FX, hum, T_INROOM[0], 0.012)
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    # music (Codex score, build seconds)
    sc_ = TM.score(cues(), DUR, sr); mus = (sc_['music'] + sc_['stings']).astype(float)
    mus = mus[:n] if len(mus) >= n else np.vstack([mus, np.zeros((n - len(mus), 2))])
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'tib', f'{k_}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        if k_ == '01': g_ *= 0.8                                          # whispered
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -12.0, 0.04, 0.3)
    fxx = FX * (0.5 + 0.5 * gd)
    mg = 0.12 + 0.26 * np.clip((gd - 0.25) / 0.75, 0, 1) ** 2              # music well under the voices, up in the gaps
    mL = mus[:, 0] * mg; mR = mus[:, 1] * mg
    L = fxx + mL; R_ = np.roll(fxx, 200) + mR
    pk0 = max(np.abs(L).max(), 1e-6)
    gv = pk0 * 1.1 / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, SCR['spk'][k_], 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.14, length=1.2, decay=2.6)                                # stone corridors
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'torches.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'tib')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
