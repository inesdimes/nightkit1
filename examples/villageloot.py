"""WHY DO VILLAGERS LET YOU LOOT THEIR HOUSES? - "Help Yourself" (Insert Disc 2, 4 Dec 2026). nightkit HD, 9:16, x1.2 master.
Brief: briefs/village_loot.md v2 (story Claude + Enes). Kit: examples/villageloot_assets.py, villageloot_environment.py, villageloot_music.py,
villageloot_sfx.py (Codex, handoffs briefs/handoffs/HELP_YOURSELF_HANDOFF.md + HELP_YOURSELF_SFX_HANDOFF.md).
Voice: tools/tts/hy.py (narrator + old woman = Betul clone, knight = Enes clone).
Cursed items can't be thrown away, but they can be stolen: every door in the village is open and the sick villagers are glad to be looted.
Each loot cures a villager and drains the knight (STR 99 -> 1). He can't drop the doll either. The cured villagers were heroes once: they
march out in rusty gear, the old woman hands him her knitting ("Your turn, dear."), and he ends in her rocking chair. Mirror loop.
ONE take, world = Codex's street (the cottage is placed in it: E.to_street). Build seconds below (master x1.2).
Stills: TEST=seq python examples/villageloot.py -> test_hy.png"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, cta
import examples.villageloot_assets as A
import examples.villageloot_environment as E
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
def crom(pts, u):
    """Catmull-Rom through key points (u = 0..1 over the whole list)"""
    P_ = [V(p, float) for p in pts]; n = len(P_) - 1; x = min(max(u, 0.0), 1.0) * n; i = min(int(x), n - 1); f = x - i
    p0 = P_[max(i - 1, 0)]; p1 = P_[i]; p2 = P_[i + 1]; p3 = P_[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR0 = json.load(open(os.path.join(TTS_DIR, 'hy', 'script.json'), encoding='utf-8'))
def CW(p): return E.to_street(V(p, float))                             # cottage local -> world
CYAW = E.COTTAGE_YAW
def house(role, p): base, yaw, _ = E.HOUSES[role]; return V(base, float) + hd.Ry(yaw) @ V(p, float)

# =====================================================================================================================
#                                                      TIMELINE (build seconds)
# =====================================================================================================================
# S1-S2 cottage: the knight (already inside) has the pot; it shatters, the ring flies to his hand, the cloud glides over
T_GRAB = -0.55; T_TURN = (-0.45, 0.0)
T_RATTLE = (0.95, 2.15); T_PEEK = (2.25, 3.05); T_WSNEEZE = 2.6
T_LIFT = (3.55, 3.98); T_THROW = (3.98, 4.16); T_SMASH = 4.28; T_CATCH = 4.85; T_X1 = 4.9       # STATE CHANGE 1: ring, STR 75, the woman CURED
T_CLOUD = (5.3, 6.9); T_BLANKET = 6.15
T_KSNEEZE = 8.65; T_LEAVE = 8.95; T_DOOR = 9.95
# S3 street, S4 loot run
T_THRESH = 13.5; T_RUB = (13.6, 14.6); T_X2 = 15.35                    # amulet (man)
T_NECK = (15.45, 15.8); T_MAN_UP = (15.4, 16.2)
T_LEAVE2 = 16.0; T_X3 = 19.1                                           # cheese (farmer)
T_CHICK = (19.35, 20.25); T_STRETCH = (19.35, 20.35)
T_LEAVE3 = 21.0; T_ZAP = 23.0; T_ZAP_STOP = (23.0, 23.65)
T_X4 = 27.2; T_DTURN = (29.2, 29.95)                                   # doll (child)
T_GIGGLE = (27.55, 29.3)
T_PUT = (30.25, 30.75); T_DROP = 30.75; T_REBOUND = (30.8, 31.3)           # S6 (in the child's room): he tries to give the doll back
T_SILENT = (31.4, 33.05)
# S7 twist, S8 loop
T_WOMAN_IN = 35.2; T_SHAWL = (35.25, 35.6); T_TAP = (35.65, 36.0); T_KNIT = (35.95, 36.4)
T_GROUP = 33.0; T_MARCH = 38.0; T_WIPE = (40.7, 41.5); WM = 41.1; T_SW = WM - 0.1     # WM: the cloud fully covers the lens (the set change)
DUR = 45.0; N = int(round(DUR * FPS))
T_RED = DUR - 1.5                                                      # the red newcomer bursts in (mirror of the opening)
T_LIKE = T_ZAP + 1.5                                                   # like toast 1.5 s after the lightning gag
X_TIMES = (T_X1, T_X2, T_X3, T_X4)
STRS = (99, 75, 50, 25, 1)
def strength(t):
    n = sum(1 for x in X_TIMES if t >= x)
    if t >= T_WIPE[1]: n = 4
    return STRS[n]
def weak(t):
    if t >= T_SW: return 1.0
    w = 0.0
    for i, x in enumerate(X_TIMES): w += 0.25 * ss(t, x, x + 0.7)
    return w

# --- the voice: line 04 is split into its three sentences ("Mine." amulet / "Mine." cheese / "Also mine!" the chicken)
SPLIT = {'04': ('04a', '04b', '04c')}
CUT04 = (0.0, 0.955, 1.69, None)
def _script():
    scr = {k: dict(v) for k, v in SCR0.items()}
    for key in ('dur', 'sent', 'spk', 'words', 'text'): scr[key] = dict(SCR0[key])
    ss_ = SCR0['sent']['04']; tot = SCR0['dur']['04']
    words = ([[0.0, 0.82, 'Mine.']], [[0.0, 0.55, 'Mine.']], [[0.0, 0.42, 'Also'], [0.42, 1.25, 'mine!']])
    for i, k in enumerate(SPLIT['04']):
        a = CUT04[i]; b = CUT04[i + 1] if CUT04[i + 1] is not None else tot
        scr['dur'][k] = round(b - a, 3); scr['spk'][k] = 'K'; scr['text'][k] = ' '.join(w[2] for w in words[i])
        st = ss_[i]; scr['sent'][k] = [[round(st[0] - a, 3), round(st[1] - a, 3), st[2]]]
        w0 = st[0] - a; scr['words'][k] = [[round(w0 + x, 3), round(w0 + y, 3), s] for x, y, s in words[i]]
    return scr
SCR = _script()
LINES = [('00', 0.15), ('01', 3.35), ('02', 5.95), ('03', 9.35), ('04a', T_X2 - 0.12), ('04b', T_X3 - 0.12), ('04c', 20.35),
         ('05', 23.75), ('06', T_X4 + 0.15), ('07', 33.15), ('08', 36.25), ('09', 38.1), ('10', DUR - 1.62)]
T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): return T0[k] + SCR['sent'][k][i][0]

# =====================================================================================================================
#                                                      PLACES (world)
# =====================================================================================================================
K_SHELF_L = V((-0.80, 0.0, -1.80)); K_ACT_L = V((-0.77, 0.0, -1.42))  # cottage local
DOOR_L = V((-2.02, 0.0, -2.65)); OUTSIDE_L = V((-2.02, 0.0, -3.45))   # (the shelf stands in the right half of the doorway)
K_SHELF = CW(K_SHELF_L); K_ACT = CW(K_ACT_L); DOOR_W = CW(DOOR_L); OUTSIDE_W = CW(OUTSIDE_L)
Y_SHELF = PI + CYAW; Y_ACT = -0.63 + CYAW
SMASH_P = CW((-0.62, 0.0, -1.0))
TH = {r: E.house_threshold(r) for r in ('man', 'farmer', 'child')}
K_MAN = house('man', (-0.52, 0.0, -0.62)); Y_MAN = E.HOUSES['man'][1]
K_FARM = house('farmer', (-0.58, 0.0, -0.55)); Y_FARM = E.HOUSES['farmer'][1]
K_CHILD = house('child', (0.62, 0.0, -0.48)); Y_CHILD = E.HOUSES['child'][1]
C_ROOM = house('child', (-0.55, 1.5, 1.1))                              # the child's room, back wall: looks out at the door
ZAP_P = V((0.2, 0.0, 2.55))

# =====================================================================================================================
#                                                      KNIGHT TRACK
# =====================================================================================================================
def _walkpath(pts, t):
    """constant-speed walk along a polyline [(t0, p0), (t1, p1), ...] (no easing between points)"""
    return path(pts, t, smooth=False)
P_RUN1 = [(T_DOOR, DOOR_W), (T_DOOR + 0.5, OUTSIDE_W + V((-0.2, 0, 0.15))), (T_THRESH, TH['man'] + V((0.35, 0, 0.0)))]
P_RUN2 = [(T_LEAVE2, K_MAN), (T_LEAVE2 + 0.55, TH['man'] + V((0.2, 0, 0.1))), (T_X3 - 0.75, TH['farmer'] + V((-0.15, 0, 0.25))),
          (T_X3 - 0.3, K_FARM)]
P_RUN3a = [(T_LEAVE3, K_FARM), (T_LEAVE3 + 0.9, TH['farmer'] + V((-0.3, 0, 0.3))), (T_ZAP, ZAP_P)]
P_RUN3b = [(T_ZAP_STOP[1], ZAP_P), (T_X4 - 0.95, TH['child'] + V((0.25, 0, 0.0))), (T_X4 - 0.35, K_CHILD)]
CH_DST = K_FARM + V((-0.75, 0.0, -0.1))                                 # where the chicken stops (he looks down at it)
def k_track(t):
    """(base, yaw, mode)  mode: stand | walk | run | trudge | seat | hidden"""
    if t < T_LEAVE:                                                       # the cottage
        if t < T_TURN[0]:                                                 # (negative time = the dash in: replayed by the red newcomer)
            p = path([(-1.5, OUTSIDE_L), (-1.0, DOOR_L + V((0.05, 0, 0.35))), (-0.7, K_SHELF_L)], t, smooth=False)
            yaw = alerp(ang_to(OUTSIDE_L, DOOR_L), PI, ss(t, -1.15, -0.75))
            return CW(p), yaw + CYAW, 'run' if t < -0.72 else 'stand'
        u = ss(t, *T_TURN)
        return CW(lerp3(K_SHELF_L, K_ACT_L, u)), alerp(Y_SHELF, Y_ACT, u), 'stand'
    if t < T_DOOR:
        u = seg01(t, T_LEAVE, T_DOOR); p = lerp3(K_ACT, DOOR_W, u)
        return p, ang_to(K_ACT, DOOR_W), 'walk'
    if t < T_THRESH:
        p = _walkpath(P_RUN1, t); return p, ang_to(p, _walkpath(P_RUN1, t + 0.15)) if t < T_THRESH - 0.15 else Y_MAN, 'walk'
    if t < T_LEAVE2:
        if t < T_RUB[1]: return TH['man'] + V((0.35, 0, 0)), alerp(ang_to(OUTSIDE_W, TH['man']), Y_MAN, ss(t, T_THRESH - 0.2, T_THRESH + 0.3)), 'stand'
        u = seg01(t, T_RUB[1], T_X2 - 0.3)
        p = lerp3(TH['man'] + V((0.35, 0, 0)), K_MAN, u)
        return p, Y_MAN, 'run' if u < 1 else 'stand'
    if t < T_X3:
        if t < T_X3 - 0.3:
            p = _walkpath(P_RUN2, t); return p, ang_to(p, _walkpath(P_RUN2, t + 0.12)), 'run'
        return K_FARM, Y_FARM, 'stand'
    if t < T_LEAVE3: return K_FARM, alerp(Y_FARM, ang_to(K_FARM, CH_DST), ss(t, T_CHICK[1] - 0.5, T_CHICK[1] + 0.1)), 'stand'
    if t < T_ZAP:
        p = _walkpath(P_RUN3a, t); return p, ang_to(p, _walkpath(P_RUN3a, t + 0.12)), 'trudge'
    if t < T_ZAP_STOP[1]: return ZAP_P, ang_to(ZAP_P, TH['child']), 'stand'
    if t < T_X4:
        if t < T_X4 - 0.35:
            p = _walkpath(P_RUN3b, t); return p, ang_to(p, _walkpath(P_RUN3b, t + 0.12)), 'trudge'
        return K_CHILD, Y_CHILD, 'stand'
    if t < T_SW:
        yaw = Y_CHILD
        if t > T_TAP[0]: yaw = alerp(yaw, ang_to(K_CHILD, W_STOP), 0.55 * ss(t, T_TAP[0] + 0.1, T_TAP[1] + 0.2) * (1 - ss(t, T_MARCH + 0.3, T_MARCH + 1.0)))
        return K_CHILD, yaw, 'stand'
    return CW(E.CHAIR), E.CHAIR_YAW + CYAW, 'seat'

_GP = {}
def gait_phase(t, stride, track=None):
    track = track or k_track
    key = (id(track), round(t, 4), stride)
    if key in _GP: return _GP[key]
    m = track(t)[2]; d = 0.0; tt = t; prev = V(track(t)[0])
    for _ in range(240):
        t2 = tt - 1 / 48
        if t2 < -2.0: break
        tr = track(t2)
        if tr[2] != m: break
        b2 = V(tr[0]); d += float(np.linalg.norm((prev - b2)[[0, 2]])); prev = b2; tt = t2
    if len(_GP) > 6000: _GP.clear()
    _GP[key] = PI * d / (2 * stride); return _GP[key]

HIC = [x for x in np.arange(T_X2 + 0.55, DUR, 1.65)]                   # the knight's hiccups (10 cm hops)
def hiccup(t):
    for h_ in HIC:
        if h_ <= t < h_ + 0.32: return seg01(t, h_, h_ + 0.32)
    return 0.0
def hic_at(t): return A.hiccup_hop(hiccup(t)) if t >= T_X2 else 0.0

def pot_hold(b, Wk, t):
    """pot centre while he holds it (S1-S2)"""
    c = b + Wk @ V((0.0, 1.08, 0.36))
    if T_RATTLE[0] < t < T_RATTLE[1]:                                     # shakes it by his ear
        k = win(t, *T_RATTLE, r=0.3); c = lerp3(c, b + Wk @ V((0.22, 1.62, 0.2)) + V((0, 0.03 * math.sin(t * 38), 0)), k)
    if T_PEEK[0] < t < T_PEEK[1]:                                         # peeks inside
        k = win(t, *T_PEEK, r=0.25); c = lerp3(c, b + Wk @ V((0.0, 1.38, 0.42)), k)
    if t >= T_LIFT[0]:
        c = lerp3(c, b + Wk @ V((0.0, 1.98, 0.12)), ss(t, *T_LIFT))
    rel = b + Wk @ V((0.0, 0.95, 0.5))                                    # thrown down: released at the waist ...
    if t >= T_THROW[0]: c = lerp3(b + Wk @ V((0.0, 1.98, 0.12)), rel, seg01(t, *T_THROW) ** 1.5)
    if t >= T_THROW[1]: c = lerp3(rel, SMASH_P + V((0, 0.15, 0)), seg01(t, T_THROW[1], T_SMASH) ** 2)   # ... and falls to the floor
    return c

def knight_pose(t):
    b, yaw, mode = k_track(t); w = weak(t); Wk = hd.Ry(yaw); fw = yfwd(yaw)
    P = dict(base=tuple(b + V((0, hic_at(t), 0))), yaw=yaw, eyes='open', mouth='smile', brow=-0.2,
             lean=0.05 + 0.3 * w + 0.012 * math.sin(t * 2.7), crouch=0.01 + 0.1 * w, cape_t=t, cape_sway=0.2 * math.sin(t * 2.0),
             rpalm_local=False, lpalm_local=False, rgrip=0.85, lgrip=0.6, head=(0.1 * math.sin(t * 0.9), 0.05 - 0.12 * w, 0.08 * w * math.sin(t * 1.3)))
    if w > 0.5: P.update(mouth='o' if w < 0.9 else 'frown', eyes='half', brow=0.5)
    if mode == 'walk': P.update(walk=gait_phase(t, 0.34), stride=0.34, lift=0.11)
    if mode == 'run': P.update(walk=gait_phase(t, 0.45), stride=0.45, lift=0.15, lean=0.18 + 0.2 * w, mouth='open', eyes='wide', brow=-0.4)
    if mode == 'trudge': P.update(walk=gait_phase(t, 0.3 - 0.08 * w), stride=0.3 - 0.08 * w, lift=0.09 - 0.04 * w)
    sw = math.sin(P['walk']) if 'walk' in P else 0.0
    rest_r = b + Wk @ V((0.28, 0.86 - 0.12 * w, 0.1 + 0.18 * sw * (1 - w)))
    rest_l = b + Wk @ V((-0.28, 0.86 - 0.12 * w, 0.1 - 0.18 * sw * (1 - w)))
    P['rh_w'] = tuple(rest_r + V((0, 0.015 * math.sin(t * 2.1), 0))); P['lh_w'] = tuple(rest_l + V((0, 0.015 * math.sin(t * 2.3), 0)))
    P['rpalm'] = tuple(Wk @ V((-1.0, 0, 0.2))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0.2)))
    if t < T_SMASH + 0.05 and t >= T_GRAB:                                # holding the pot in both hands (let go at T_THROW[1])
        c = pot_hold(b, Wk, min(t, T_THROW[1]))
        P['rh_w'] = tuple(c + Wk @ V((0.17, 0.03, 0.0))); P['lh_w'] = tuple(c + Wk @ V((-0.17, 0.03, 0.0)))
        P['rpalm'] = tuple(Wk @ V((-1.0, 0, 0))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0))); P['rgrip'] = 0.6; P['lgrip'] = 0.6
        P.update(mouth='smile', brow=-0.4, eyes='open')
        if T_RATTLE[0] < t < T_RATTLE[1]: P['head'] = (0.25 * win(t, *T_RATTLE, r=0.3), 0.0, -0.2 * win(t, *T_RATTLE, r=0.3)); P['eyes'] = 'half'
        if T_PEEK[0] < t < T_PEEK[1]: P['head'] = (0.0, -0.35 * win(t, *T_PEEK, r=0.25), 0.0); P['mouth'] = 'o'
        if T_WSNEEZE < t < T_WSNEEZE + 0.6: P['head'] = (0.45 * win(t, T_WSNEEZE, T_WSNEEZE + 0.6, 0.15), 0.0, 0.0)   # glances at her
        if t > T_LIFT[0]: P.update(mouth='grit', brow=-0.6, eyes='wide', lean=-0.08 * ss(t, *T_LIFT) + 0.28 * ss(t, *T_THROW))
    elif t < T_GRAB:                                                      # (the dash in) reaching for the shelf
        if t > T_GRAB - 0.25:
            pot = CW(E.RING_POT) + V((0, 0.15, 0))
            P['rh_w'] = tuple(lerp3(rest_r, pot + Wk @ V((0.17, 0, 0)), ss(t, T_GRAB - 0.25, T_GRAB)))
            P['lh_w'] = tuple(lerp3(rest_l, pot + Wk @ V((-0.17, 0, 0)), ss(t, T_GRAB - 0.25, T_GRAB)))
        P.update(mouth='open', eyes='wide', brow=-0.5)
    elif t < T_LEAVE:                                                     # the ring: caught, admired, "Best village ever!"
        P.update(mouth='open' if (T0['02'] < t < tend('02') and int(t * 7) % 2) else 'smile', eyes='wide', brow=-0.6)
        up = b + Wk @ V((0.18, 1.5, 0.38))
        rel_r = pot_hold(b, Wk, T_THROW[1]) + Wk @ V((0.17, 0.03, 0.0))
        if t < T_CATCH: P['rh_w'] = tuple(lerp3(rel_r, up, ss(t, T_THROW[1], T_CATCH)))
        else: P['rh_w'] = tuple(up + V((0, 0.03 * math.sin(t * 3), 0)))
        if t < T_CATCH + 0.3: P['lh_w'] = tuple(lerp3(pot_hold(b, Wk, T_THROW[1]) + Wk @ V((-0.17, 0.03, 0.0)), rest_l, ss(t, T_THROW[1], T_CATCH + 0.3)))
        P['rpalm'] = tuple(Wk @ V((0, 0, 1.0))); P['rgrip'] = 0.9
        best = win(t, ws('02', 1) - 0.15, tend('02') + 0.3, 0.3)
        if best > 0:
            P['rh_w'] = tuple(lerp3(P['rh_w'], b + Wk @ V((0.5, 1.72, 0.18)), best)); P['lh_w'] = tuple(lerp3(rest_l, b + Wk @ V((-0.5, 1.72, 0.18)), best))
            P['head'] = (0.0, 0.25 * best, 0.0)
        sn = win(t, T_KSNEEZE - 0.15, T_KSNEEZE + 0.3, 0.12)
        if sn > 0: P.update(eyes='closed', mouth='o', lean=P['lean'] + 0.25 * sn, head=(0.0, -0.3 * sn, 0.0))
    else:
        P.update(mouth='smile' if w < 0.6 else P['mouth'], eyes='open' if w < 0.6 else P['eyes'])
        if t < T_LEAVE + 0.45:                                            # lowers the ring hand as he sets off
            P['rh_w'] = tuple(lerp3(b + Wk @ V((0.18, 1.5, 0.38)), V(P['rh_w']), ss(t, T_LEAVE, T_LEAVE + 0.45)))
    # beats outside the cottage
    if T_RUB[0] <= t < T_RUB[1] + 0.1:                                    # rubs his hands at the man's door
        k = win(t, T_RUB[0], T_RUB[1] + 0.1, 0.2); rb = 0.04 * math.sin(t * 16)
        P['rh_w'] = tuple(lerp3(P['rh_w'], b + Wk @ V((0.05 + rb, 1.12, 0.32)), k)); P['lh_w'] = tuple(lerp3(P['lh_w'], b + Wk @ V((-0.05 + rb, 1.12, 0.32)), k))
        P['rpalm'] = tuple(Wk @ V((-1.0, 0, 0))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0)))
        P.update(mouth='smile', eyes='half', brow=-0.7, head=(0.0, 0.1, 0.0))
    for (tx, item) in ((T_X2, 'amulet'), (T_X3, 'cheese'), (T_X4, 'doll')):
        k = win(t, tx - 0.45, tx + 0.35, 0.25)                            # the reach + grab
        if k > 0:
            tgt = item_rest(item) + V((0, 0.03, 0))
            P['rh_w'] = tuple(lerp3(P['rh_w'], tgt + Wk @ V((0.05, 0.0, -0.05)), k)); P['rgrip'] = 0.9
            P.update(eyes='wide', mouth='open', brow=-0.5)
    if T_NECK[0] <= t < T_NECK[1] + 0.1:                                  # puts the amulet over his head
        k = win(t, T_NECK[0] - 0.1, T_NECK[1] + 0.15, 0.3)
        P['rh_w'] = tuple(lerp3(P['rh_w'], b + Wk @ V((0.14, 1.88, 0.12)), k)); P['lh_w'] = tuple(lerp3(P['lh_w'], b + Wk @ V((-0.14, 1.88, 0.12)), k))
    if t >= T_X3 + 0.1:                                                   # the cheese hangs from his left hand (heavy)
        P['lh_w'] = tuple(b + Wk @ V((-0.33, 0.78 - 0.06 * w, 0.06 + 0.06 * sw))); P['lpalm'] = tuple(Wk @ V((0.3, -1.0, 0))); P['lgrip'] = 0.9
    if T_CHICK[1] - 0.1 <= t < tend('04c') + 0.2:                         # "Also mine!" - points at the chicken
        k = win(t, T_CHICK[1] - 0.1, tend('04c') + 0.2, 0.2)
        P['rh_w'] = tuple(lerp3(P['rh_w'], b + Wk @ V((0.22, 0.95, 0.5)), k)); P['rpalm'] = tuple(Wk @ V((0, -1.0, 0.2)))
        P.update(mouth='open', eyes='open', brow=-0.4, head=(0.0, -0.3 * k, 0.0))
    if T_ZAP <= t < T_ZAP_STOP[1] + 0.2:                                  # ZAP: stiff, eyes wide
        k = win(t, T_ZAP, T_ZAP_STOP[1] + 0.2, 0.06)
        P.update(eyes='wide', mouth='o', brow=0.9, lean=lerp(P['lean'], -0.05, k), crouch=0.0)
        P['rh_w'] = tuple(lerp3(P['rh_w'], b + Wk @ V((0.42, 0.95 + 0.04 * math.sin(t * 50), 0.05)), k))
    if T0['05'] <= t < tend('05'): P.update(mouth='smile' if int(t * 6) % 2 else 'o', eyes='half', brow=0.6)
    if t >= T_X4 - 0.1 and t < T_SW:                         # the doll in his right arm
        hold = doll_hold_hand(b, Wk, t)
        if t >= T_X4 + 0.2: P['rh_w'] = tuple(lerp3(P['rh_w'], hold, ss(t, T_X4 + 0.2, T_X4 + 0.5))); P['rpalm'] = tuple(Wk @ V((0, 1.0, 0))); P['rgrip'] = 0.5
        if T0['06'] < t < tend('06'): P.update(mouth='smile', eyes='half', brow=-0.6, head=(0.0, -0.2, 0.15))
        if t >= T_DTURN[0]: P.update(mouth='o', eyes='wide', brow=0.7)
    if T_PUT[0] - 0.1 <= t < T_REBOUND[1] + 0.2:                          # puts the doll back on the table (it bounces back)
        k = win(t, T_PUT[0] - 0.1, T_REBOUND[1] + 0.2, 0.25)
        P.update(lean=lerp(P['lean'], 0.5, k))
        P['rh_w'] = tuple(lerp3(P['rh_w'], item_rest('doll') + V((0.0, 0.12, 0.0)) + Wk @ V((0.05, 0, -0.1)), k * (1 - ss(t, T_DROP, T_REBOUND[0] + 0.1))))
    if T_SILENT[0] <= t < tend('07') + 0.4: P.update(eyes='wide', mouth='frown', brow=0.9, head=(0.0, -0.3, 0.0))
    if T_TAP[0] <= t < T_MARCH:                                           # turns to her; takes the knitting with his left hand
        P.update(mouth='o', eyes='open', brow=0.5)
        if t > T_KNIT[0]: P['lh_w'] = tuple(lerp3(P['lh_w'], b + Wk @ V((-0.1, 1.0, 0.4)), ss(t, *T_KNIT))); P['lgrip'] = 0.8
    if t >= T_MARCH and t < T_SW: P['lh_w'] = tuple(b + Wk @ V((-0.12, 0.98, 0.38))); P['lgrip'] = 0.8
    if mode == 'seat': return seat_pose(t)
    for k_ in ('rh_w', 'lh_w'):
        if P.get(k_) is None: P.pop(k_, None)
    P.setdefault('rpole_c', (1.0, -0.4, -0.3)); P.setdefault('lpole_c', (-1.0, -0.4, -0.3))
    return P

def item_rest(item):
    if item == 'amulet': return E.house_point('man', 'item')
    if item == 'cheese': return E.house_point('farmer', 'item') + V((0, 0.07, 0))
    return E.house_point('child', 'item') + V((0, 0.15, 0))

def doll_hold_hand(b, Wk, t):
    return b + Wk @ V((0.34, 1.02, 0.26))

def seat_pose(t, who='knight'):
    """the rocking chair (cottage local -> world)"""
    h = 1.84 if who == 'knight' else 1.60
    sick = 1.0 if who == 'knight' else 1.0 - cure(t, 'woman')
    P = A.seated_pose(E.CHAIR, E.CHAIR_YAW, t=t, h=h, sick=sick)
    P['base'] = tuple(CW(P['base'])); P['yaw'] = P['yaw'] + CYAW
    P['rf_w'] = tuple(CW(P['rf_w'])); P['lf_w'] = tuple(CW(P['lf_w']))
    if who == 'knight':
        P.update(mouth='smile' if T0['10'] < t < tend('10') + 0.3 else 'frown', eyes='half', brow=0.5, cape_t=t, cape_sway=0.1 * math.sin(t))
        hc = hiccup(t)
        if hc > 0: P['base'] = tuple(V(P['base']) + V((0, A.hiccup_hop(hc) * 0.5, 0)))
        if t > T_RED - 0.2: P['head'] = (0.35 * ss(t, T_RED - 0.2, T_RED + 0.3), -0.2, 0.0)   # looks at the newcomer
    return P

def smooth_switch(t, key_fn, pose_fn, build_fn, blend=0.16):
    """when the motion mode switches, hands + feet + spine glide from the old pose into the new one (no snaps, body_qa 'pop')"""
    P = pose_fn(t); k0 = key_fn(t); ts = None
    for i in range(1, int(blend * 48) + 1):
        if key_fn(t - i / 48) != k0: ts = t - (i - 1) / 48; break
    if ts is None: return P, build_fn(P)
    w = sm(min(1.0, (t - ts) / blend)); live = hd.human; hd.human = getattr(live, '__wrapped__', live)
    try:
        Po = pose_fn(ts - 1 / 48); build_fn(Po)
        P['yaw'] = alerp(Po['yaw'], P['yaw'], w); Pn = dict(P); build_fn(Pn)
    finally: hd.human = live
    def _xf(X, Pa, Pb):
        rel = hd.Ry(Pa['yaw']).T @ (V(X, float) - V(Pa['base'], float)); return V(Pb['base'], float) + hd.Ry(Pb['yaw']) @ rel
    for sd in 'rl':
        P[sd + 'h_w'] = tuple(lerp3(_xf(Po['_' + sd + 'wrist'], Po, P), Pn['_' + sd + 'wrist'], w))
        P[sd + 'f_w'] = tuple(lerp3(_xf(Po['_' + sd + 'ankle'], Po, P), Pn['_' + sd + 'ankle'], w))
    for k_ in ('lean', 'crouch', 'side', 'twist'):
        if isinstance(Po.get(k_, 0.0), (int, float)) and isinstance(P.get(k_, 0.0), (int, float)): P[k_] = lerp(Po.get(k_, 0.0), P.get(k_, 0.0), w)
    if Po.get('head') is not None and P.get('head') is not None: P['head'] = tuple(lerp3(Po['head'], P['head'], w))
    return P, build_fn(P)

def k_build(P, t, red=False):
    if P.get('_seat'): return A.knight(P, weak=1.0, apron=True, blanket=True, red=red)
    return A.knight(P, weak=weak(t) if not red else 0.0, red=red)
_KP = {}
def knight_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        def pose(x):
            P = knight_pose(x)
            if k_track(x)[2] == 'seat': P['_seat'] = True
            return P
        _KP[t] = smooth_switch(t, lambda x: k_track(x)[2], pose, lambda P_: k_build(P_, t))
    return _KP[t]
def hip_sword(P, w):
    """his sword on the left hip; the tip drags on the ground as he weakens"""
    RW = P['_RP']; pel = V(P['_pel']); hilt = pel + RW @ V((-0.2, 0.02, 0.06))
    ang = lerp(0.95, 1.45, w); back = RW @ V((0.0, 0.0, -1.0)); d = nz(back * math.cos(ang) + V((0, -1.0, 0)) * math.sin(ang) + RW @ V((-0.12, 0, 0)))
    L = 0.85
    if hilt[1] + d[1] * L < 0.02:                                         # touches the ground: slide back along it
        dy = (0.02 - hilt[1]) / L; hz = nz(V((d[0], 0, d[2]))); d = nz(hz * math.sqrt(max(0.0, 1 - dy * dy)) + V((0, dy, 0)))
    return hd.sword(tuple(hilt), d, nz(np.cross(d, RW @ V((1.0, 0, 0)))), length=L)
def knight_layers(t):
    P, Qk = knight_cache(t); w = weak(t); q = [Qk]
    seat = P.get('_seat', False)
    if not seat:
        sb = QEG.shield_back(P)
        if w > 0.01:                                                      # the shield sags as he weakens
            piv = V(P['_chest']); Rsg = hd.Ry(P['yaw']) @ hd.Rx(0.35 * w) @ hd.Ry(-P['yaw'])
            def _mv(v): return tuple(piv + Rsg @ (V(v, float) - piv) + V((0, -0.12 * w, 0)))
            sb = [dict(f, p=[_mv(v) for v in f['p']], **({'c': _mv(f['c'])} if 'c' in f else {})) for f in sb]
        q.append(sb); q.append(hip_sword(P, w))
        q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.26, y=0.006, color=(96, 92, 80)))
    q += knight_items(t, P)
    return q

# =====================================================================================================================
#                                                      ITEMS ON / AROUND THE KNIGHT
# =====================================================================================================================
def ring_pos(t, P=None):
    if t < T_SMASH: return None
    if t < T_CATCH:                                                       # flies out of the shards into his hand
        p1 = A._hand(knight_cache(T_CATCH)[0], 'r'); return arc(SMASH_P + V((0, 0.08, 0)), p1, 0.55, seg01(t, T_SMASH, T_CATCH))
    P = P or knight_cache(t)[0]; return V(A._hand(P, 'r')) + V((0, 0.02, 0))
def knight_items(t, P):
    L = []; Wk = hd.Ry(P['yaw']); seat = P.get('_seat', False)
    if T_GRAB <= t < T_SMASH and not seat: L.append(A.breakable_pot(pot_hold(V(k_track(t)[0]), Wk, t) - V((0, 0.15, 0)), Wk, t=t))
    rp = ring_pos(t, P)
    if rp is not None and t >= T_CATCH:
        if t >= T_X4 + 0.3 and not seat: rp = V(P['_rwrist']) + V((0, 0.01, 0))    # (round his wrist while the doll sits on his palm)
        L.append(A.cursed_ring(rp, Wk @ hd.Rx(-0.3), t=t))
    if t >= T_NECK[0] + 0.25 or seat:                                     # amulet on his chest
        ch = V(P['_chest']); RW = P['_RW']
        if t < T_NECK[1] and not seat: c = lerp3(A._hand(P, 'r') + V((0, -0.1, 0)), ch + RW @ V((0.0, 0.02, 0.19)), ss(t, T_NECK[0] + 0.25, T_NECK[1]))
        else: c = ch + RW @ V((0.0, -0.06, 0.18))
        L.append(A.cursed_amulet(c, RW, t=t))
    elif T_X2 <= t:
        L.append(A.cursed_amulet(V(A._hand(P, 'r')) + V((0, -0.08, 0)), Wk, t=t))
    if T_X3 <= t:                                                         # cheese
        if seat: L.append(A.cursed_cheese(CW((1.55, 0.2, -0.75)), hd.Rx(1.3) @ hd.Ry(0.4), t=t))
        elif t < T_X3 + 0.15: L.append(A.cursed_cheese(A._hand(P, 'r') + V((0, -0.05, 0)), Wk, t=t))
        else: L.append(A.cursed_cheese(V(A._hand(P, 'l')) + V((0, -0.2, 0)) + Wk @ V((-0.04, 0, 0)), Wk @ hd.Rz(PI / 2), t=t))
    if T_X4 <= t:                                                         # doll
        d = doll_state(t, P)
        if d is not None: L.append(A.cursed_doll(d[0], d[1], turn=d[2], t=t))
    if t >= T_KNIT[0] and not seat and t < T_SW:               # the knitting (handed over in S7)
        c = lerp3(woman_hand_knit(t), V(A._hand(P, 'l')) + Wk @ V((0, 0.02, 0.06)), ss(t, *T_KNIT)) if t < T_KNIT[1] else V(A._hand(P, 'l')) + Wk @ V((0, 0.02, 0.06))
        L.append(A.knitting(c, Wk, t=t))
    if seat:
        an = A.anchors(P); Wc = hd.Ry(P['yaw'])
        L.append(A.knitting(0.5 * (an['right_grip'] + an['left_grip']) + Wc @ V((0, -0.008, 0.042)), Wc, t=t))
    return L

def doll_state(t, P):
    """(base, rotation, head turn)"""
    Wk = hd.Ry(P['yaw'])
    if P.get('_seat'):
        lap = A.anchors(P)['lap']; return lap + Wk @ V((0.12, 0.0, 0.05)), Wk, 0.92
    if t < T_X4 + 0.2: return V(A._hand(P, 'r')) + V((0, -0.06, 0)), Wk, 0.0
    hand = V(A._hand(P, 'r')); arm = hand + Wk @ V((0.0, 0.03, 0.02))      # sits on his palm, at his side
    turn = ss(t, *T_DTURN)
    g = E.house_point('child', 'item')
    if T_PUT[0] <= t < T_REBOUND[1]:
        if t < T_DROP: return lerp3(arm, g, ss(t, T_PUT[0], T_DROP)), Wk, turn
        if t < T_REBOUND[0]: return g, Wk, turn
        u = seg01(t, *T_REBOUND)
        return arc(g, arm, 0.45, u), Wk @ hd.Rx(u * 2 * PI), turn
    return arm, Wk, turn

def chicken_state(t):
    """(base, yaw, peck, speed) - pecks the farmer, then follows the knight"""
    fp = farmer_base(t); home = V(E.house_point('farmer', 'chicken')); home = home + nz((home - V(fp)) * V((1, 0, 1))) * 0.16   # (pecks at his toes, not his shins)
    if t < T_CHICK[0]:
        return home + V((0.06 * math.sin(t * 1.3), 0, 0.05 * math.cos(t * 0.9))), ang_to(home, fp), 0.5 + 0.5 * math.cos(t * 8.3), 0.15
    kb = V(k_track(t)[0])
    if t < T_CHICK[1]:
        u = sm(seg01(t, *T_CHICK)); return lerp3(home, CH_DST, u), ang_to(home, CH_DST), 0.0, 1.2
    if t < T_LEAVE3 + 0.45: return CH_DST, ang_to(CH_DST, kb), 0.5 + 0.5 * math.cos(t * 7.5), 0.15
    if t >= T_SW:                                             # S8: by the rocking chair
        c = CW((0.55, 0.0, -0.45)); return c, ang_to(c, CW(E.CHAIR)) + 0.4 * math.sin(t * 0.7), 0.5 + 0.5 * math.cos(t * 7), 0.15
    if t >= T_X4 + 0.4:                                                   # the child's room: it pecks round the rug, out of her way
        spot = house('child', (-0.35, 0.0, -0.15)); a0 = chicken_follow(T_X4 + 0.4)
        u = ss(t, T_X4 + 0.4, T_X4 + 1.4); c = lerp3(a0, spot, u)
        return c, ang_to(c, K_CHILD) + 0.5 * math.sin(t * 0.8) * u, (0.5 + 0.5 * math.cos(t * 7.5)) * u, 1.0 - 0.85 * u
    c = chicken_follow(t); kb2 = V(k_track(t - 0.45)[0]); yk = k_track(t - 0.45)[1]
    moving = np.linalg.norm((V(k_track(t)[0]) - kb2)[[0, 2]]) > 0.05
    return c, ang_to(c, kb) if not moving else yk, 0.0 if moving else 0.5 + 0.5 * math.cos(t * 7.5), 1.0 if moving else 0.15

def chicken_follow(t):
    lag = 0.45; kb2 = V(k_track(t - lag)[0]); yk = k_track(t - lag)[1]
    return kb2 + hd.Ry(yk) @ V((-0.62, 0, -0.5))
def cloud_state(t):
    """(centre, zap, target)"""
    wh = woman_head(t)
    if t < T_CLOUD[0]: return wh + V((0, 0.5, 0)), 0.0, None
    kh = V(knight_cache(t)[0]['_head'])
    if t < T_CLOUD[1]: return A.cloud_glide(wh, kh, seg01(t, *T_CLOUD)), 0.0, None
    zap = max(0.0, 1 - abs(t - T_ZAP - 0.05) * 7) if abs(t - T_ZAP) < 0.25 else 0.0
    return kh + V((0, 0.5, 0)), zap, kh + V((0, 0.1, 0))

# =====================================================================================================================
#                                                      VILLAGERS
# =====================================================================================================================
def cure(t, role):
    tx = {'woman': T_X1, 'man': T_X2, 'farmer': T_X3, 'child': T_X4}[role]
    c = ss(t, tx, tx + 1.2)
    if role == 'woman' and t >= T_SW: return 0.0               # (S8: the knight's chair: the cottage is sick again)
    return c
def woman_head(t):
    P = woman_cache(t)
    return V(P[0]['_head']) if P is not None else CW(E.CHAIR) + V((0, 1.3, 0))
_WC = {}
def woman_key(t):
    if t < 28.3 or t >= T_SW: return 'chair'
    return 'walk' if t < T_WOMAN_IN else ('stop' if t < T_MARCH else 'march')
def woman_cache(t):
    if t not in _WC:
        if len(_WC) > 64: _WC.pop(next(iter(_WC)))
        if woman_key(t) in ('stop', 'march') and woman_key(t - 0.17) != woman_key(t):
            def pf(x):                                                    # (a dry solve: body_qa sees one woman)
                lv = hd.human; hd.human = getattr(lv, '__wrapped__', lv)
                try: return woman_build(x)[0]
                finally: hd.human = lv
            st = smooth_switch(t, woman_key, pf, lambda P__: woman_mesh(P__, x_t=t))
        else: st = woman_build(t)
        _WC[t] = st
    return _WC[t]
W_STOP = house('child', (0.1, 0.0, -1.15))
W_PATH = [(28.3, CW((-1.6, 0.0, -2.1))), (28.9, DOOR_W), (29.4, OUTSIDE_W), (34.2, TH['child'] + V((0.3, 0, 0.35))), (T_WOMAN_IN - 0.05, W_STOP)]
W_OUT = [(T_MARCH, W_STOP), (T_MARCH + 0.9, TH['child'] + V((0.6, 0, 0.3))), (T_MARCH + 4.0, V((0.4, 0, 8.5)))]
def woman_build(t):
    if t < 28.3 or t >= T_SW:                                   # in the rocking chair (t<0: not used)
        if t >= T_SW: return None
        heal = cure(t, 'woman'); P = seat_pose(t, 'woman')
        P.update(mouth='smile' if heal > 0.63 else 'o', head=(0.16 * heal, -0.27 + 0.24 * heal, 0.085 * (1 - heal)))
        if heal > 0.5: P.update(lean=0.15 - 0.1 * heal)
        sn = win(t, T_WSNEEZE - 0.1, T_WSNEEZE + 0.35, 0.1)
        if sn > 0: P.update(eyes='closed', head=(0.0, -0.1 - 0.25 * sn, 0.0), mouth='o')
        if T0['01'] < t < tend('01'): P['mouth'] = 'smile' if int(t * 7) % 2 else 'o'
        q = A.villager('woman', P, sick=1 - heal, shawl=True, blanket=t < T_BLANKET, t=t)
        an = A.anchors(P); Wc = hd.Ry(P['yaw'])
        q += A.knitting(0.5 * (an['right_grip'] + an['left_grip']) + Wc @ V((0, -0.008, 0.042)), Wc, t=t)
        return P, q
    if t < T_WOMAN_IN:
        b = path(W_PATH, t, smooth=False); walking = True
        d_ = path(W_PATH, min(t + 0.05, T_WOMAN_IN - 0.06), smooth=False) - path(W_PATH, t - 0.05, smooth=False)
        yaw = math.atan2(d_[0], d_[2]) if np.linalg.norm(d_) > 1e-4 else ang_to(W_PATH[-2][1], W_STOP)
    elif t < T_MARCH:
        b = W_STOP; walking = False; y_in = ang_to(W_PATH[-2][1], W_STOP)
        yaw = alerp(y_in, ang_to(b, V(k_track(t)[0])), ss(t, T_WOMAN_IN - 0.05, T_WOMAN_IN + 0.45))
    else:
        b = path(W_OUT, t, smooth=False); walking = True
        yaw = alerp(ang_to(W_STOP, V(k_track(T_MARCH)[0])), ang_to(b, path(W_OUT, t + 0.1, smooth=False)), ss(t, T_MARCH, T_MARCH + 0.45))
    P = dict(base=tuple(b), yaw=yaw, eyes='open', mouth='smile', head=(0.0, 0.05, 0.0), lean=0.02, rpole=(1, -.44, -.22), lpole=(-1, -.44, -.22))
    if walking: P.update(walk=(t - 28.0) * 7.5, stride=0.3, lift=0.08)
    Wy = hd.Ry(yaw)
    P['rh'] = (0.3, 0.98, 0.25); P['lh'] = (-0.3, 0.92, 0.12)
    rest_l = V(b) + Wy @ V((-0.3, 0.92, 0.12))
    if T_TAP[0] - 0.25 <= t < T_KNIT[1] + 0.3:                           # pats his shoulder, then holds out the knitting
        tap = V(knight_cache(t)[0]['_chest']) + hd.Ry(k_track(t)[1]) @ V((-0.22, 0.12, 0.0))
        h_ = lerp3(rest_l, tap, ss(t, T_TAP[0] - 0.25, T_TAP[0] + 0.05))
        h_ = lerp3(h_, woman_hand_knit(t), ss(t, T_TAP[1] - 0.05, T_KNIT[0] + 0.25))
        h_ = lerp3(h_, rest_l, ss(t, T_KNIT[1], T_KNIT[1] + 0.3)); P['lh_w'] = tuple(h_)
    if T0['08'] < t < tend('08'): P['mouth'] = 'smile' if int(t * 6) % 2 else 'open'
    return P, woman_mesh(P, x_t=t)
def woman_mesh(P, x_t):
    t = x_t; Wy = hd.Ry(P['yaw'])
    q = A.villager('woman', P, sick=0.0, shawl=t < T_SHAWL[0] + 0.15, armor=True, t=t)
    q += A.old_sword(A._hand(P, 'r'), Wy @ hd.Rz(-0.3) if t >= T_MARCH else Wy @ hd.Rz(-2.6))
    return q
def woman_hand_knit(t):
    return W_STOP + hd.Ry(ang_to(W_STOP, K_CHILD)) @ V((-0.15, 1.05, 0.42))
def woman_layers(t):
    st = woman_cache(t)
    if st is None: return []
    P, q = st; L = [q]
    if t >= 28.3: L.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.26, 0.2, y=0.006, color=(96, 92, 80)))
    if T_SHAWL[0] <= t < T_SHAWL[0] + 0.6: L.append(fx.puff(t, T_SHAWL[0] + 0.1, tuple(V(P['_chest']) + V((0, 0.1, 0))), life=0.5, n=8, r=0.35, col=(156, 128, 146), seed=5))
    return L

def farmer_base(t):
    return E.house_point('farmer', 'actor')
def villager_pose(role, t):
    """(pose, mesh-kwargs) or None"""
    origin, yaw, _ = E.HOUSES[role]; r = hd.Ry(yaw)
    def place(v): return V(origin) + r @ V(v, float)
    c = cure(t, role)
    P = dict(base=tuple(E.house_point(role, 'actor')), yaw=yaw + PI, eyes='open', head=(0.04, -0.12, 0), lean=0.17, mouth='o',
             rpole=(1, -.42, -.22), lpole=(-1, -.42, -.22))
    kw = dict(sick=1 - c, t=t)
    if t >= T_GROUP:                                                      # S7: the old heroes march north to the gate
        st = {'man': (V((-0.4, 0, -1.0)), T_GROUP), 'farmer': (V((0.4, 0, -1.9)), T_GROUP + 0.2), 'child': (V((0.0, 0, -2.6)), T_GROUP + 0.4)}[role]
        b = st[0] + V((0, 0, 1.3 * (t - st[1])))
        if t < st[1]: return None
        P = dict(base=tuple(b), yaw=0.0, walk=(t - st[1]) * 8.5, stride=0.32 if role != 'child' else 0.24, lift=0.09, eyes='open', mouth='smile',
                 rh=(0.3, 0.71 if role == 'child' else 1.02, 0.31), lh=(-0.34, 0.76 if role == 'child' else 1.01, 0.17),
                 rpole=(1, -.44, -.22), lpole=(-1, -.44, -.22), head=(0.0, 0.1, 0.0))
        return P, dict(sick=0.0, armor=True, t=t), 'hero'
    if role == 'man':
        hop = A.hiccup_hop((t * 1.11) % 1) * (1 - c) * V((0, 1, 0))
        up = ss(t, *T_MAN_UP)                                             # sits up in bed: the spine curls up, the legs stay on the mattress
        P.update(base=tuple(place((.51, .578, -.32)) + hop), pitch=-1.38, lean=.10 + 1.05 * up, head=(.05, .12 + 0.35 * up, .02),
                 rf_w=tuple(place((.33, .648, -.23)) + hop), lf_w=tuple(place((.70, .648, -.28)) + hop), rh=(.30, .91, .20), lh=(-.32, .87, .21))
        if c > 0.0:
            wv = math.sin((t - T_X2) * 9) * c; P.update(mouth='smile' if c > 0.3 else 'o', eyes='open', rh=tuple(lerp3((.30, .91, .20), (0.36, 1.45 + 0.05 * wv, 0.15 + 0.1 * wv), c)))
        return P, kw, 'man'
    if role == 'farmer':
        P.update(head=(-.27, -.35, .07), crouch=.065, rh=(.34, .74, .25), lh=(-.34, .87, .14), roll=.028 * math.sin(t * 9) * (1 - c))
        if t >= T_STRETCH[0]:                                             # stretches, then walks to his door and stands in the sun
            k = win(t, T_STRETCH[0], T_STRETCH[1] + 0.3, 0.3)
            P.update(head=tuple(lerp3((-.27, -.35, .07), (0.0, 0.3, 0.0), ss(t, T_STRETCH[0], T_STRETCH[0] + 0.4))), crouch=0.065 * (1 - k), lean=lerp(0.17, -0.1, k),
                     mouth='smile', eyes='closed' if k > 0.5 else 'open', roll=0.0,
                     rh=tuple(lerp3((.34, .74, .25), (0.25, 1.94, 0.1), k)), lh=tuple(lerp3((-.34, .87, .14), (-0.25, 1.97, 0.1), k)))
            if t >= T_STRETCH[1]:
                u = seg01(t, T_STRETCH[1], T_STRETCH[1] + 1.4); a_ = V(E.house_point('farmer', 'actor')); b_ = TH['farmer'] + V((-0.2, 0, -0.5))
                P['base'] = tuple(lerp3(a_, b_, u)); P['yaw'] = ang_to(a_, b_) if u < 1 else -PI / 2 - 0.4
                if u < 1: P.update(walk=(t - T_STRETCH[1]) * 8, stride=0.3, lift=0.08)
        return P, kw, 'farmer'
    # child: stares at the doll; cured -> giggles and runs out (south, out of shot)
    P.update(yaw=yaw + 1.18, head=(-.18, .01, .12), rh=(.26, .65, .20), lh=(-.25, .63, .23))
    if t >= T_GIGGLE[0]:
        a_ = V(E.house_point('child', 'actor')); m_ = TH['child'] + V((0.6, 0, -0.6)); e_ = V((-1.0, 0, -1.5))
        b = path([(T_GIGGLE[0], a_), (T_GIGGLE[0] + 0.9, m_), (T_GIGGLE[1] + 0.8, e_)], t, smooth=False)
        if t > T_GIGGLE[1] + 0.8: return None
        P.update(base=tuple(b), yaw=ang_to(b, path([(T_GIGGLE[0], a_), (T_GIGGLE[0] + 0.9, m_), (T_GIGGLE[1] + 0.8, e_)], t + 0.1, smooth=False)),
                 walk=(t - T_GIGGLE[0]) * 13, stride=0.3, lift=0.12, mouth='open', eyes='closed', head=(0, 0.2, 0), lean=0.15,
                 rh=(0.3, 1.0, 0.3), lh=(-0.3, 1.0, 0.3))
    return P, kw, 'child'
def v_key(role, t):
    if t >= T_GROUP: return 'hero'
    if role == 'man': return 'sick' if t < T_X2 else 'up'
    if role == 'farmer':
        if t < T_STRETCH[1]: return 'idle'
        return 'walk' if t < T_STRETCH[1] + 1.4 else 'sun'
    return 'idle' if t < T_GIGGLE[0] else 'run'
_VC = {}
def villager_layers(t):
    out = []
    for role in ('man', 'farmer', 'child'):
        key = (role, t)
        if key not in _VC:
            if len(_VC) > 200: _VC.clear()
            st = villager_pose(role, t)
            if st is None: _VC[key] = []
            else:
                P, kw, mode = st
                if villager_pose(role, t - 0.17) is not None and v_key(role, t - 0.17) != v_key(role, t) and v_key(role, t) != 'hero':
                    P, q = smooth_switch(t, lambda x: v_key(role, x), lambda x: villager_pose(role, x)[0], lambda P_: A.villager(role, P_, **kw))
                else: q = A.villager(role, P, **kw)
                L = [q]
                if mode == 'hero':
                    g = A._hand(P, 'r'); Wy = hd.Ry(P['yaw'])
                    if role == 'man': L.append(A.retired_bow(g, (0.1, 0.95, 0.15)))
                    if role == 'child': L.append(A.wooden_sword(g, Wy @ hd.Rz(-0.64)))
                if mode != 'man': L.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.25, 0.2, y=0.006, color=(96, 92, 80)))
                _VC[key] = L
        out += _VC[key]
    return out

# =====================================================================================================================
#                                                      THE RED NEWCOMER (S8, mirror of the opening)
# =====================================================================================================================
def red_layers(t):
    if t < T_RED - 0.05: return []
    tt = t - DUR                                                          # the opening dash, replayed
    P, Qr = smooth_switch(tt, lambda x: k_track(x)[2], knight_pose, lambda P_: A.knight(P_, red=True)); q = [Qr, QEG.shield_back(P)]
    if tt >= T_GRAB: q.append(A.breakable_pot(pot_hold(V(k_track(tt)[0]), hd.Ry(k_track(tt)[1]), tt) - V((0, 0.15, 0)), hd.Ry(P['yaw']), t=t))
    return q

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
CAM_L = (V(E.COTTAGE_CAMERA[0]), V(E.COTTAGE_CAMERA[1]), E.COTTAGE_CAMERA[2])
def cam_cottage(tr):
    """tr = time relative to the loop point (negative = the end of the video)"""
    p, g, f = CAM_L; d = V((0.03 * math.sin(tr * 0.6), 0.02 * math.sin(tr * 0.8), 0.0))
    k = ss(tr, 3.4, 8.4)                                                  # S2 push-in on the pair
    p = lerp3(p, V((0.16, 1.22, 0.85)), k) + d; g = lerp3(g, V((0.12, 1.25, -1.55)), k)
    return CW(p), CW(g), lerp(f, 60, k)
CUTS = [('open', 0.0), ('exit', 8.85), ('street', 11.85), ('man', 12.95), ('run1', T_LEAVE2), ('farm', T_X3 - 0.9), ('trudge', T_LEAVE3),
        ('room', T_DTURN[1] + 0.3), ('twist', tend('07') + 0.3), ('wipe', T_WIPE[0]), ('end', WM)]
_CT = dict(CUTS); _CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(_CT['street'])), ('s2', fr(_CT['street']), fr(_CT['trudge'])), ('s3', fr(_CT['trudge']), fr(_CT['room'])),
        ('s4', fr(_CT['room']), fr(_CT['wipe'])), ('s5', fr(_CT['wipe']), N)]
GLIDE = {'exit': 0.0, 'street': 0.0, 'man': 0.9, 'run1': 0.0, 'farm': 0.7, 'trudge': 0.0, 'room': 0.0, 'twist': 0.0, 'wipe': 0.0, 'end': 0.0}
def kpos(t): return V(k_track(t)[0])
def khead(t): return kpos(t) + V((0, 1.55 - 0.2 * weak(t), 0))
def room_cam(role):
    origin, yaw, _ = E.HOUSES[role]; r = hd.Ry(yaw)
    return V(origin) + r @ V((-.81, 1.3, -3.82)), V(origin) + r @ V((.09, .88, .28))
STREET_P0 = V((2.55, 2.2, -3.95)); STREET_G0 = V((-2.4, 1.1, 0.3))
FARM_CAM = (house('farmer', (-1.2, 1.35, -3.7)), house('farmer', (0.1, 0.85, 0.0)))
ROOM_G = house('child', (0.35, 1.1, -0.9))
def seg_time(pts, t):
    """0..1 over a [(t, p)] key list, evenly per key (for crom)"""
    if t <= pts[0][0]: return 0.0
    n = len(pts) - 1
    for i in range(n):
        if t < pts[i + 1][0]: return (i + sm(seg01(t, pts[i][0], pts[i + 1][0])) if i in (0, n - 1) else i + seg01(t, pts[i][0], pts[i + 1][0])) / n
    return 1.0
TR_PTS = [K_FARM, TH['farmer'] + V((-0.3, 0, 0.3)), ZAP_P, TH['child'] + V((0.25, 0, 0.0)), K_CHILD, C_ROOM * V((1, 0, 1))]
TR_LEN = np.cumsum([0.0] + [float(np.linalg.norm(V(b) - V(a))) for a, b in zip(TR_PTS, TR_PTS[1:])])
def trudge_at(sv):
    sv = min(max(sv, 0.0), TR_LEN[-1] - 1e-6); i = int(np.searchsorted(TR_LEN, sv, side='right') - 1)
    return lerp3(TR_PTS[i], TR_PTS[i + 1], (sv - TR_LEN[i]) / (TR_LEN[i + 1] - TR_LEN[i]))
def trudge_s(t):
    """his arc length along TR_PTS"""
    p = kpos(t); best = (1e9, 0.0)
    for i in range(len(TR_PTS) - 1):
        a, b = V(TR_PTS[i]), V(TR_PTS[i + 1]); d = b - a; u = min(1.0, max(0.0, float(np.dot(p - a, d) / np.dot(d, d))))
        e = float(np.linalg.norm(p - (a + d * u)))
        if e < best[0]: best = (e, TR_LEN[i] + u * (TR_LEN[i + 1] - TR_LEN[i]))
    return best[1]
def cam_shot(t):
    sc = scene(t); i = _CN.index(sc); tc = _CT[sc]
    if GLIDE.get(sc) and i > 0 and t < tc + GLIDE[sc]:
        pa, ga, fa = cam_raw(t, _CN[i - 1]); pb, gb, fb = cam_raw(t, sc); w = ss(t, tc, tc + GLIDE[sc])
        return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_raw(t, sc)
def cam_raw(t, sc):
    a, b_ = _CT[sc], cut_end(sc); u = ss(t, a, b_)
    if sc == 'open': return cam_cottage(t)
    if sc == 'exit':                                                      # he walks out of the door; the lens follows him through it
        p0, g0, f0 = cam_cottage(a)
        pts = [(a, p0), (9.9, CW((-1.0, 1.42, -0.8))), (10.9, CW((-2.02, 1.5, -2.35))), (11.35, CW((-2.02, 1.7, -3.3))), (b_, STREET_P0)]
        pos = crom([p for _, p in pts], seg_time(pts, t))
        g = lerp3(g0, khead(t) + yfwd(k_track(t)[1]) * 0.8, ss(t, a + 0.2, a + 0.9))
        g = lerp3(g, STREET_G0, ss(t, b_ - 0.7, b_))
        return pos, g, lerp(f0, 62, ss(t, a, b_))
    if sc == 'street':                                                    # geography: the street, every door open
        return lerp3(STREET_P0, (2.1, 2.05, -3.3), u), lerp3(STREET_G0, (-3.2, 1.05, -0.5), u), 62
    if sc == 'man':
        p, g = room_cam('man'); return p + V((0.25 * (1 - u), 0, 0)), g, 60
    if sc == 'run1':                                                      # swings up and across the street with him
        pm, gm = room_cam('man'); pf, gf = FARM_CAM; w = ss(t, a, b_)
        pos = crom([pm, V((-0.8, 2.1, -2.9)), V((0.4, 2.2, -3.0)), V((1.3, 2.1, -2.4))], w)
        g = lerp3(gm, khead(t), ss(t, a, a + 0.5))
        return pos, g, 60
    if sc == 'farm':
        p, g = FARM_CAM; return p + V((0, 0, 0.12 * u)), g, 60
    if sc == 'trudge':                                                    # always ~2 m ahead on his path: ends in the child's room
        sk = trudge_s(t); pa = trudge_at(sk + 2.0 - 0.45 * win(t, T_ZAP - 0.1, T_ZAP_STOP[1] + 0.3, 0.2)) + V((0.0, 1.5, 0.0))
        kh = khead(t); g = kh + V((0, -0.05, 0))
        pf, gf = FARM_CAM; k = ss(t, a, a + 1.0)
        pos = lerp3(pf, pa, k); g = lerp3(gf, g, k)
        if t > T_X4 - 0.4:                                                # in the room: settle, then push in on the doll
            dl = doll_state(t, knight_cache(t)[0])[0] + V((0, 0.24, 0)) if t >= T_X4 else kh
            push = ss(t, T_DTURN[0] - 0.2, T_DTURN[1] + 0.2); g = lerp3(g, dl, 0.5 * ss(t, T_X4 - 0.4, T_X4 + 0.3) + 0.5 * push)
            pos = lerp3(pos, dl + nz(pos - dl) * 1.05 + V((0, 0.08, 0)), push)
            return pos, g, lerp(60, 50, push)
        return pos, g, 60
    if sc == 'room':                                                      # pulls back: the doll back on the table, the silent look, the door behind him
        p0, g0, f0 = cam_raw(a, 'trudge'); w = ss(t, a, a + 0.7)
        pos = lerp3(p0, C_ROOM + V((0, 0, 0)), w) + V((0, 0, 0.15 * u)); g = lerp3(g0, ROOM_G, w)
        return pos, g, lerp(f0, 60, w)
    if sc == 'twist':                                                     # drifts to see the doorway: she comes in, the old heroes march past outside
        p1 = C_ROOM + V((0, 0, 0.15)); p2 = house('child', (-0.75, 1.5, 0.95)); w = ss(t, T_MARCH - 0.3, T_WIPE[0])
        return lerp3(p1, p2, w), lerp3(ROOM_G, house('child', (0.1, 1.15, -2.6)), w), 60
    if sc == 'wipe':                                                      # up into his rain cloud
        cc = cloud_state(t)[0]; p2 = house('child', (-0.75, 1.5, 0.95)); w = ss(t, a, b_)
        return lerp3(p2, cc + V((0, -0.05, 0)), w), lerp3(house('child', (0.1, 1.15, -2.6)), cc + V((0, 0.5, 0)) + (cc - p2) * 2.0, w), lerp(60, 74, w)
    return cam_cottage(t - DUR)                                           # 'end': the opening frame (mirror loop)

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def kin(pos):
    """1 = the camera is inside the cottage"""
    l = E.to_cottage(V(pos, float)); return ss(l[2], -2.95, -2.35) * (1.0 if abs(l[0]) < 2.7 else 0.0)
def sick_map(t): return {'woman': 1 - cure(t, 'woman'), 'man': 1 - cure(t, 'man'), 'farmer': 1 - cure(t, 'farmer'), 'child': 1 - cure(t, 'child')}
def env_items(t): return tuple(n for n, tx in (('amulet', T_X2), ('cheese', T_X3), ('doll', T_X4)) if t < tx)
_SB = {}
def street_env(t, **kw):
    """Codex's street minus Millbrook's well (it stands right in front of the cottage door)"""
    L = list(E.street_environment(t, **kw))
    if 'base' not in _SB:
        def well(f):
            ps = V(f['p'], float); c = ps.mean(0)
            return 1.5 < c[0] < 2.9 and -3.5 < c[2] < -2.1 and ps[:, 1].max() > 0.05
        _SB['base'] = [f for f in L[0] if not well(f)]
    L[0] = _SB['base']; return L
LAYER_NAMES = []
def world_layers(t, pos=None):
    L = []; NM = []
    def add(nm, xs):
        for x in xs: L.append(x); NM.append(nm)
    pot_on = T_WIPE[1] <= t < DUR + T_GRAB                                # (a new pot on the shelf for the newcomer)
    sword_on = t < 28.3
    add('env', street_env(t, sick=sick_map(t), items=env_items(t), pot=pot_on, sword=sword_on))
    for i, n_ in enumerate(('base', 'life', 'room_man', 'room_farmer', 'room_child', 'cot_floor', 'cot_props', 'cot_fire')):
        if i < len(NM): NM[i] = n_
    if T_SMASH <= t < T_SMASH + 3.0: add('shards', [A.breakable_pot(SMASH_P, hd.Ry(0.4), broken=t - T_SMASH, t=t)])
    add('woman', woman_layers(t))
    add('villagers', villager_layers(t))
    add('knight', knight_layers(t))
    add('red', red_layers(t))
    cs = chicken_state(t); add('chicken', [A.chicken(cs[0], cs[1], t=t, peck=cs[2], speed=cs[3])])
    cc, zap, tg = cloud_state(t); add('cloud', [A.rain_cloud(cc, t=t, zap=zap, target=tg)])
    if T_ZAP <= t < T_ZAP + 0.7: add('fx', [fx.sparks(t, T_ZAP, tuple(khead(T_ZAP) + V((0, 0.12, 0))), life=0.6, n=14, r=0.45, seed=7)])
    if T_BLANKET <= t < T_BLANKET + 0.6: add('fx', [fx.puff(t, T_BLANKET, tuple(CW(E.CHAIR) + V((0, 0.7, 0.2))), life=0.55, n=8, r=0.4, col=(111, 135, 119), seed=3)])
    if T_SMASH <= t < T_SMASH + 0.5: add('fx', [fx.puff(t, T_SMASH, tuple(SMASH_P + V((0, 0.1, 0))), life=0.45, n=9, r=0.35, col=(190, 140, 110), seed=4)])
    for tx, who in ((T_X1, 'woman'), (T_X2, 'man'), (T_X3, 'farmer'), (T_X4, 'child')):   # green cure sparkles
        if tx <= t < tx + 1.4:
            c = woman_head(t) if who == 'woman' else (V(villager_pose(who, tx)[0]['base']) + V((0, 1.0, 0)))
            add('fx', [fx.heal(t, tx, tuple(c), life=1.3, n=10, r=0.4)])
    keep = [i for i, l in enumerate(L) if l]
    LAYER_NAMES[:] = [NM[i] for i in keep]
    return [L[i] for i in keep]
def world(t, cam=None, fov=None): return world_layers(t), None
def lights_for(t, k_in):
    sk = sick_map(t)
    inner = [(tuple(CW(p)), c, k) for p, c, k in E.cottage_lights(t, sk['woman'])]
    street = list(E.STREET_LIGHTS) + [l for r in ('man', 'farmer', 'child') for l in E.house_lights(r, t, sk[r])]
    out = [(p, c, k * (1.0 - 0.75 * k_in)) for p, c, k in street] + inner
    if T_ZAP <= t < T_ZAP + 0.25: out.append((tuple(khead(T_ZAP) + V((0, 0.4, 0))), (230, 230, 255), 3.0 * (1 - seg01(t, T_ZAP, T_ZAP + 0.25))))
    return out
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    if os.environ.get('TESTCAM'):                                         # debug: a fixed camera "x,y,z,tx,ty,tz,fov"
        c_ = [float(x) for x in os.environ['TESTCAM'].split(',')]; pos, tgt, fov = V(c_[:3]), V(c_[3:6]), c_[6]
    cam = Camera.look(tuple(pos), tuple(tgt)); k_in = kin(pos)
    amb = lerp(0.61, 0.33, k_in); fs, fe = lerp(10, 7, k_in), lerp(36, 25, k_in)
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights_for(t, k_in), fov=fov, fog_start=fs, fog_end=fe, ambient=amb, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.16, dark=0.4, tint=(26, 39, 53))
    arr[zb == 0] = V(E.SKY, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=9), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(q=('WHY DO VILLAGERS', 'LET YOU LOOT', 'THEIR HOUSES?'), str='STR', cured='CURED!', drop=('CANNOT DROP', 'CURSED ITEM'),
          items=('+1 CURSED RING', '+1 CURSED AMULET', '+1 CURSED CHEESE', '+1 CURSED DOLL'))
for _s in [*TX['q'], TX['str'], TX['cured'], *TX['drop'], *TX['items'], '0123456789']: font.check(_s)
WHT = (246, 242, 230); GOLD = (255, 214, 90); RED = (232, 52, 46); GREEN = (110, 236, 120); PURPLE = (214, 130, 246)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def question(d, t):
    a, b = T0['00'] - 0.05, tend('00') + 0.25
    if not (0 <= t < b): return
    k = pop(t, a) if t > a else 1.0; y = 640 - 3 * 50
    for s, c, col in zip(TX['q'], (12, 13, 14), (WHT, WHT, GOLD)):
        c = min(c, int(1020 / (len(s) * 6 - 1))); c = max(4, int(round(c * (0.6 + 0.4 * k)))); ctext(d, s, y, c, col, o=7); y += 8 * c + 30
def str_hud(d, t):
    if not (T_X1 - 0.05 <= t < T_SW): return                    # (hidden again in the cottage: STR 99 is a new round)
    n = strength(t)
    flash = max([win(t, x, x + 0.7, 0.08) for x in X_TIMES] + [0.0])
    x0, y0 = 46, 150; sc_ = 6
    shake = int(6 * math.sin(t * 40)) if n == 1 else 0
    d.rectangle([x0 - 12, y0 - 12, x0 + 470, y0 + 96], fill=(18, 16, 26))
    ctext(d, TX['str'], y0 + 6, sc_, WHT, o=3, x=x0)
    col = RED if n <= 25 or flash > 0.3 else WHT
    big = int(round(sc_ * (1 + 0.5 * flash))); ctext(d, str(n), y0 + 6 - 4 * (big - sc_), big, col, o=4, x=x0 + tw(TX['str'], sc_) + 30 + shake)
    bw = int(400 * n / 99); d.rectangle([x0, y0 + 62, x0 + 400, y0 + 80], fill=(60, 52, 60)); d.rectangle([x0, y0 + 62, x0 + max(4, bw), y0 + 80], fill=col)
def proj(cf, p):
    R_, vi = cf; q = R_.project(tuple(p), vi)
    return None if q is None else (q[0] * S, q[1] * S)
def pops(d, t, cf):
    for i, tx in enumerate(X_TIMES):
        if not (tx <= t < tx + 1.1): continue
        k = pop(t, tx, 0.12); fade = 1 - seg01(t, tx + 0.85, tx + 1.1); rise = 60 * seg01(t, tx, tx + 1.1)
        if fade <= 0: continue
        kp = proj(cf, khead(t) + V((0, -0.45, 0)))
        s = TX['items'][i]; sc_ = max(4, int(round(7 * (0.7 + 0.3 * k))))
        if kp is not None:
            x = int(min(max(kp[0] - tw(s, sc_) / 2, 20), 1060 - tw(s, sc_))); y = int(min(max(kp[1] - rise, 380), 1100))
            ctext(d, s, y, sc_, RED, o=4, x=x)
        who = ('woman', 'man', 'farmer', 'child')[i]
        vs = None if who == 'woman' else villager_pose(who, t)
        hp = woman_head(t) if who == 'woman' else (V(vs[0]['base']) + V((0, 1.7, 0)) if vs else None)
        if hp is not None:
            vp = proj(cf, V(hp) + V((0, 0.35, 0)))
            if vp is not None:
                s2 = TX['cured']; sc2 = max(5, int(round(9 * (0.7 + 0.3 * k))))
                x = int(min(max(vp[0] - tw(s2, sc2) / 2, 20), 1060 - tw(s2, sc2))); y = int(min(max(vp[1] - 60 - rise, 300), 900))
                ctext(d, s2, y, sc2, GREEN, o=4, x=x)
def cannot_drop(d, t):
    if not (T_DROP <= t < T_DROP + 1.5): return
    k = pop(t, T_DROP, 0.1); y = 560
    for s in TX['drop']:
        c = max(4, int(round(9 * (0.7 + 0.3 * k)))); ctext(d, s, y, c, RED, o=6); y += 8 * c + 24
def overlays(d, t, cf):
    question(d, t); str_hud(d, t); pops(d, t, cf); cannot_drop(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'K': (244, 240, 58), 'N': (236, 236, 246), 'W': (150, 210, 255)},
                    sub_y=0.64, hil={'CURSED', 'STOLEN', 'MINE', 'GREAT', 'CUTE', 'HERO', 'TURN', 'FREE', 'BEST'})
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
CLOUD = (128, 132, 176)
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t, cf); arr = np.asarray(im).astype(np.float32)
    if T_ZAP <= t < T_ZAP + 0.3: arr = fx.flash(arr, t, T_ZAP, 0.06, (235, 235, 255), 0.3); arr = fx.shake(arr, t, T_ZAP, 0.3, 14)
    if T_SMASH <= t < T_SMASH + 0.3: arr = fx.shake(arr, t, T_SMASH, 0.25, 8)
    if T_DROP <= t < T_DROP + 0.25: arr = fx.flash(arr, t, T_DROP, 0.08, (255, 60, 60), 0.35)
    wm = WM                                                               # the rain-cloud wipe (a 0.3 s full plateau hides the set change)
    if WM - 0.45 <= t < WM + 0.45:
        k = 1 - min(1.0, max(0.0, abs(t - wm) - 0.15) / 0.3); k = k * k * (3 - 2 * k)
        arr = arr * (1 - k) + V(CLOUD, np.float32) * k
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.1, 0.5, 0.9)]))
    elif TEST == 'loop': ts = [round(DUR - 0.5, 2), round(DUR - 0.05, 2), 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_hy.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def cues():
    return [('sick_cottage', 0.0, T_X1), ('first_cure', T_X1, 9.3), ('open_doors', 9.3, T_X2), ('second_cure', T_X2, T_X3),
            ('third_cure', T_X3, T_X4 - 0.1), ('doll', T_X4 - 0.1, T_DROP - 0.05), ('former_heroes', tend('07') + 0.1, T_WIPE[1]),
            ('mirror', T_WIPE[1], DUR)]
def sfx_cues():
    import examples.villageloot_sfx as VS
    C = VS.Cue
    c = [C('sneeze_elder', T_WSNEEZE, .26, -.28), C('pot_break', T_SMASH, .42, .06), C('exchange_ring', T_X1, .25, .01),
         C('cloud_pass', 0.5 * (T_CLOUD[0] + T_CLOUD[1]) - 0.35, .17, -.12), C('sneeze_knight', T_KSNEEZE - 0.1, .34, .11),
         C('exchange_amulet', T_X2, .26), C('exchange_cheese', T_X3, .25), C('chicken_cluck', T_CHICK[0] + 0.05, .34, -.23),
         C('chicken_cluck', T_CHICK[1] + 0.3, .2, -.1), C('helmet_zap', T_ZAP, .46, .07), C('exchange_doll', T_X4, .28),
         C('doll_turn', T_DTURN[0] + 0.05, .28, .07), C('child_giggle', T_GIGGLE[0] + 0.1, .22, -.30), C('child_giggle', T_GIGGLE[0] + 0.9, .14, .2),
         C('porcelain_tap', T_DROP - 0.04, .33, .05), C('cannot_drop', T_DROP, .48), C('doll_rebound', T_REBOUND[0] + 0.05, .41, .05),
         C('cloud_drizzle', T_SILENT[0], .073, .03), C('knitting_ticks', 0.6, .14, -.25), C('knitting_ticks', 2.0, .12, -.25),
         C('knitting_ticks', T_KNIT[1] - 0.1, .25, -.10), C('cloud_pass', T_WIPE[0] + 0.2, .105), C('knitting_ticks', T_WIPE[1] + 0.4, .18, -.21),
         C('knitting_ticks', T_WIPE[1] + 1.7, .14, -.21), C('cloud_pass', T_BLANKET - 0.1, .08, -.3)]
    for k_ in np.arange(12.95, T_X2, 1 / 1.11):                            # the man's hiccups (his bed hop: t * 1.11 cycles)
        h0 = math.ceil(k_ * 1.11) / 1.11
        if h0 < T_X2: c.append(C('hiccup_man', h0 + 0.05, .16, -.3))
    for i, h_ in enumerate(HIC):
        if h_ < DUR - 0.3 and not (T_WIPE[0] - 0.2 < h_ < T_WIPE[1] + 0.2): c.append(C('hiccup_knight', h_ + 0.02, .36 if i < 2 or T_SILENT[0] < h_ < T_SILENT[1] else .24, .08))
    pk = []                                                               # chicken pecks: on every peck-down
    for f in range(int(T_CHICK[0] * FPS), N):
        t = f / FPS; t2 = (f + 1) / FPS
        if chicken_state(t)[2] < 0.15 <= chicken_state(t2)[2] and (not pk or t - pk[-1] > 0.4): pk.append(t)
    for t in pk: c.append(C('chicken_peck', t, .16 if not (T_SILENT[0] < t < T_SILENT[1]) else .26, -.15))
    for t in np.arange(0.2, T_CHICK[0], 0.9):                             # (pecking the farmer before)
        if 17.0 < t: c.append(C('chicken_peck', t, .1, .2))
    return [x for x in c if 0 <= x.time < DUR]
def step_times(track, a, b, stride_fn):
    out = []; prev = None
    for f in range(int(a * 48), int(b * 48)):
        t = f / 48; m = track(t)[2]
        if m not in ('walk', 'run', 'trudge'): prev = None; continue
        ph = gait_phase(t, stride_fn(t, m), track); k = int(ph / PI)
        if prev is not None and k != prev: out.append((t, m))
        prev = k
    return out
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.villageloot_music as VM
    import examples.villageloot_sfx as VS
    s = Sound(DUR, loop=False, seed=77); sr = s.sr; n = s.n; t = s.t
    FX = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def T_(d): return s.T(d)
    def thud(t0, f=60, v=0.1, d=0.3): tt = T_(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def knock(t0, f=420, v=0.2, seed=0):
        tt = T_(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        put(FX, x + sfx.bandpass(r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5, 1500, 6000), t0, v)
    def clink(t0, v=0.03, seed=0, f=2600): knock(t0, f, v, seed)
    def hiss(t0, d, lo, hi, v, seed, att=0.01, dec=8.0):
        tt = T_(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), lo, hi) * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    # knight feet (heavier and slower as he weakens) + the sword tip scraping once he is weak
    st = step_times(k_track, 0.0, T_WIPE[0], lambda tt, m: 0.45 if m == 'run' else (0.34 if m == 'walk' else 0.3 - 0.08 * weak(tt)))
    for i, (ts, m) in enumerate(st):
        w = weak(ts); thud(ts, 70 - 15 * w, 0.05 + 0.03 * w, 0.18 + 0.1 * w); clink(ts + 0.01, 0.018, 100 + i)
        if w > 0.6: hiss(ts + 0.02, 0.22, 1800, 5500, 0.012, 300 + i, 0.02, 9)
    for i, ts in enumerate(np.arange(T_RED + 0.1, DUR - 0.7, 0.23)): thud(ts, 70, 0.05, 0.18); clink(ts + 0.01, 0.018, 400 + i)   # the newcomer's dash
    # villagers' feet in S7, the woman's walk, the child running out
    for k_, (a_, b_, rate) in enumerate(((T_GROUP + 2.2, T_WIPE[0], 0.4), (T_GROUP + 2.4, T_WIPE[0], 0.42), (T_GROUP + 2.6, T_WIPE[0], 0.33),
                                          (T_WOMAN_IN - 1.6, T_WOMAN_IN, 0.4), (T_MARCH, T_MARCH + 2.0, 0.4), (T_GIGGLE[0], T_GIGGLE[0] + 1.6, 0.17))):
        x = a_
        while x < b_: knock(x, 300 + 40 * k_, 0.022, 500 + int(x * 10)); x += rate
    # props + gags
    put(FX, sfx.whoosh(0.35, 400, 1800, 600), T_LIFT[1] - 0.05, 0.05)                                         # the pot swung down
    put(FX, sfx.whoosh(0.5, 900, 2600, 601), T_SMASH + 0.05, 0.03); clink(T_CATCH, 0.06, 602, 3300)          # the ring flies, caught
    clink(T_NECK[1] - 0.05, 0.05, 603, 2400); put(FX, sfx.whoosh(0.3, 500, 1500, 604), T_NECK[0], 0.03)      # amulet on
    thud(T_X3 + 0.1, 90, 0.05, 0.2)                                                                           # the cheese is heavy
    put(FX, sfx.whoosh(0.35, 300, 1200, 605), T_SHAWL[0], 0.05); clink(T_TAP[0] + 0.1, 0.05, 606, 1800)      # shawl off, a tap on the pauldron
    for k_ in range(6): tt_ = T_RATTLE[0] + 0.15 + 0.17 * k_; clink(tt_, 0.03, 610 + k_, 2900 + 200 * (k_ % 3))   # the ring rattles in the pot
    put(FX, sfx.whoosh(0.4, 300, 1400, 620), T_RED - 0.1, 0.05); thud(DUR - 0.75, 70, 0.06, 0.2)            # the newcomer bursts in
    # ambience: the fire inside, birds + breeze outside (by where the lens is)
    kin_e = np.interp(t, np.arange(0, DUR + 0.1, 0.1), [kin(cam_shot(min(x, DUR - 1e-3))[0]) for x in np.arange(0, DUR + 0.1, 0.1)])
    r = np.random.default_rng(700); crackle = sfx.bandpass(r.normal(0, 1, n), 800, 5000) * (r.random(n) > 0.988)
    FX += crackle * 0.05 * kin_e
    wind = sfx.bandpass(np.random.default_rng(701).normal(0, 1, n), 150, 900) * (0.6 + 0.4 * np.sin(t * 0.7)); FX += wind * 0.012 * (1 - kin_e)
    for k_, tb in enumerate(np.arange(9.8, T_X4 - 0.5, 1.37)):            # birds
        f0 = 2600 + 500 * ((k_ * 7) % 5)
        for j in range(2 + k_ % 2):
            tt = T_(0.09); put(FX, np.sin(2 * np.pi * (f0 + 900 * tt / 0.09) * tt) * np.sin(np.pi * tt / 0.09), tb + 0.13 * j, 0.012 * (1 - 0.5 * float(kin(cam_shot(tb)[0]))))
    rain = sfx.rain_bed(DUR, seed=40, drops_per_s=30); rain = rain[:n] if len(rain) >= n else np.concatenate([rain, np.zeros(n - len(rain))])
    FX += rain * 0.02 * (1 + 1.5 * np.clip((t - T_SILENT[0]) / 0.3, 0, 1) * np.clip((T_SILENT[1] - t) / 0.3, 0, 1))
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    # Codex's comedy + foley one-shots, placed on our picture
    st_ = VS.mix(sfx_cues(), DUR); cf = (st_['comedy'] + st_['foley']).astype(float)
    cf = cf[:n] if len(cf) >= n else np.vstack([cf, np.zeros((n - len(cf), 2))])
    # music (Codex score, build seconds)
    sc_ = VM.score(cues(), DUR, sr); mus = (sc_['music'] + sc_['stings']).astype(float)
    mus = mus[:n] if len(mus) >= n else np.vstack([mus, np.zeros((n - len(mus), 2))])
    # voice (line 04 is cut into its three sentences)
    NB = np.zeros(n); wins = []
    raw04 = None
    for k_, t0 in LINES:
        src = '04' if k_ in SPLIT['04'] else k_
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'hy', f'{src}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_)
        if src == '04':
            i_ = SPLIT['04'].index(k_); c0 = int(CUT04[i_] * sr); c1 = int(CUT04[i_ + 1] * sr) if CUT04[i_ + 1] is not None else len(a_)
            a_ = a_[c0:c1].copy(); fl = int(0.01 * sr); a_[:fl] *= np.linspace(0, 1, fl); a_[-fl:] *= np.linspace(1, 0, fl)
        act = np.abs(a_) > 0.02 * np.abs(a_).max(); g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -12.0, 0.04, 0.3)
    fxx = FX * (0.55 + 0.45 * gd)
    mg = 0.13 + 0.27 * np.clip((gd - 0.25) / 0.75, 0, 1) ** 2
    cg = 0.3 + 0.7 * gd                                                    # the one-shots dip a little under the voice too
    L = fxx + mus[:, 0] * mg + cf[:, 0] * cg; R_ = np.roll(fxx, 200) + mus[:, 1] * mg + cf[:, 1] * cg
    pk0 = max(np.abs(L).max(), 1e-6); gv = pk0 * 1.1 / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, SCR['spk'][k_], 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.08, length=0.9, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'villageloot.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'hy')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
