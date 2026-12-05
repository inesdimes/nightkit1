"""WHY DO ENEMIES GIVE UP CHASING YOU? - "Not Past the Line" (Insert Disc 2, 4 Dec 2026). nightkit HD, 9:16, x1.0 master (v2, Enes 5 Dec).
Brief: briefs/gorm_line.md (story Claude + Enes, test short 1/6). Kit: examples/gorm_assets.py, gorm_environment.py, gorm_music.py,
gorm_sfx.py (Codex, handoff briefs/handoffs/GORM_HANDOFF.md). Voice: tools/tts/gorm.py (knight + Gorm = Enes clone, Mama = Betul clone).
Gorm the ogre chases the knight (HP 1) and stops dead at a painted daisy line: "So close!". A bracelet hand from behind the boulder
gives him soup; the knight pokes the air (no magic); taunts; Gorm charges and stops nose to nose. A shadow: Mama. The line is her rule
("Past the line, heroes come back. With friends."). She lifts the knight over to their side and tosses him -> the chase = frame 0.
ONE take. World: +Z = the knight's side, -Z = Gorm's side, the line at Z=0. Times are BUILD seconds = final seconds (v2: master x1.0).
Stills: TEST=seq python examples/gorm.py -> test_gorm.png"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, cta
import examples.gorm_assets as A
import examples.gorm_environment as E
import quest_egg_assets as QE
import quest_egg as QEG
import json

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.0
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
def crom(pts, u):
    """Catmull-Rom through pts, u 0..1 over the whole list"""
    pts = [V(p, float) for p in pts]; n = len(pts) - 1; x = min(max(u, 0.0), 1.0) * n; i = min(int(x), n - 1); f = x - i
    p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
def keys(pts, t):
    """piecewise-linear [(t, value...)]"""
    if t <= pts[0][0]: return V(pts[0][1:], float)
    for (ta, *a), (tb, *b) in zip(pts, pts[1:]):
        if t < tb: return lerp3(a, b, seg01(t, ta, tb))
    return V(pts[-1][1:], float)

OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'gorm', 'script.json')))

# =====================================================================================================================
#                                                      TIMELINE (build s)
# =====================================================================================================================
LINES_V1 = [('00', 0.1), ('01', 2.85), ('02', 5.3), ('03', 7.05), ('04', 8.95), ('05', 12.8), ('06', 15.25), ('07', 19.25), ('08', 22.25),
            ('09', 26.35), ('10', 29.15), ('11', 32.25), ('12', 36.4), ('13', 39.15), ('14', 42.55)]
# v2 (Enes 5 Dec: "the lines come back to back, no breathing room" + master at 1x): every v1 time x becomes RT(x). Between two lines
# with a gap under GAP_NEW (GAP_SAME for the same speaker) a pause is inserted at the middle of the gap. Not a freeze: every action
# that spans the gap just runs longer (the sulk walk, the stand-up, the carry...), the lines and the beats keyed to them stay in sync.
GAP_NEW, GAP_SAME = 0.55, 0.4
INS = []
for (_a, _ta), (_b, _tb) in zip(LINES_V1, LINES_V1[1:]):
    _g = _tb - _ta - SCR['dur'][_a]; _want = GAP_SAME if SCR['spk'][_a] == SCR['spk'][_b] else GAP_NEW
    if _g < _want: INS.append(((_ta + SCR['dur'][_a] + _tb) / 2, round(_want - _g, 3)))
def RT(x): return x + sum(e for p, e in INS if x > p)
def RTS(*xs): return tuple(RT(x) for x in xs)
DUR = RT(44.0); N = int(round(DUR * FPS))
LINES = [(k, RT(x)) for k, x in LINES_V1]
T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): return T0[k] + SCR['sent'][k][i][0]
def talking(t, k): return T0[k] <= t < tend(k)
T_SWING = RTS(1.25, 1.85)                   # Gorm's club swing at his back (the knight ducks)
T_DIVE = RTS(3.75, 4.35); T_ROLL = RTS(4.35, 4.85); T_FREEZE = RT(4.6)      # STATE CHANGE: Gorm freezes on the line
T_STAND = RTS(6.7, 7.4)                     # the knight gets up
T_TURN = RTS(6.75, 7.3); T_SULK = RTS(7.3, 11.6) # Gorm turns and sulks back to the boulder
T_ARM = RTS(11.7, 12.45); T_BOWL = RT(12.45) # the bracelet arm hands him the bowl
T_POKE = RTS(12.55, 14.95)                  # the knight crouches at the line and pokes the air
T_TAUNT = RTS(16.15, 17.45)                 # nyah nyah (back + butt over the line)
T_GIVE = RTS(16.85, 17.25)                  # Gorm hands the bowl back to the arm
T_CHARGE = RTS(17.25, 18.55); T_SKID = RTS(18.35, 18.75); T_BONK = RT(18.85)
T_SHADOW = RT(23.25); T_RISE = RTS(23.2, 24.0); T_MWALK = RTS(24.0, 26.6)
T_LOOKUP = RT(23.7); T_SWORD = RT(24.15); T_SHIELD = RT(24.6); T_REVEAL = RTS(24.75, 25.75); T_GLINT = RT(25.55)
T_GTURN = RTS(26.5, 27.1)                   # Gorm turns to his mother
T_KISS = RTS(30.85, 31.95); T_REFILL = RT(31.65)
T_LOOKBACK = RT(33.6)
T_LIKE = RT(35.55)
T_REACH = RTS(35.75, 36.55); T_LIFT = RTS(36.55, 37.2); T_CARRY = RTS(37.2, 40.15)
T_GRUN = RTS(39.45, 41.3)                   # Gorm runs back to his spawn spot and paws the ground
T_TOSS = RTS(40.15, 40.6); T_LAND = RT(41.35)  # release at T_TOSS[1]
T_KICK = RTS(41.45, 41.8); T_SW_LAND = RT(42.1); T_SH_LAND = RT(42.35)
T_GETUP = RTS(41.8, 42.55); T_GRAB_SW = RT(42.55); T_GRAB_SH = RT(42.75)
T_RUN = RT(43.3)                            # the chase restarts (= frame 0 at DUR)
T_MEXIT = (RT(41.9), DUR)
HP_GORM = ((T_BONK, 100, 95), (T_REFILL, 95, 100))

# =====================================================================================================================
#                                                      PLACES
# =====================================================================================================================
LX = 4.4                                                                  # the chase lane (right of the boulder)
K_LAND1 = V((LX + 0.1, 0.0, 1.55))                                        # after the dive
K_LINE = V((LX + 0.05, 0.0, 0.42))                                        # at the line (poke / nose to nose)
G_LINE = V((LX - 0.05, 0.0, -0.36))
G_REST = V((LX - 0.45, 0.0, -6.6))                                       # by the boulder's right edge (the soup)
G_PAW = V((LX - 0.4, 0.0, -9.05))
G_ASIDE = V((LX + 1.25, 0.0, -0.75))                                    # Gorm steps aside when Mama reaches over
T_ASIDE = RTS(34.9, 35.6)
K_LAND2 = V((LX + 0.2, 0.0, -7.2))                                        # where Mama's toss lands him
M_HIDE = V((2.5, 0.0, -11.3)); M_STAND = V((LX - 0.15, 0.0, -2.0))
PARTY = V((LX - 0.3, 0.0, 13.5))
SWORD_DROP = V((LX + 0.32, 0.0, 0.62)); SHIELD_DROP = V((LX - 0.25, 0.0, 0.78))
SWORD_LAND = K_LAND2 + V((0.55, 0.0, 0.45)); SHIELD_LAND = K_LAND2 + V((-0.5, 0.0, 0.55))

# the run at the loop: one function of tau (tau = t at the start, tau = t - DUR at the end), so the chase is continuous across the cut
K_RUN = [(RT(a), x, z) for a, x, z in [(-0.7, LX + 0.2, -7.2), (0.0, LX, -6.0), (1.25, LX, -3.85), (1.85, LX + 0.38, -3.45), (3.75, LX + 0.1, -0.55)]]
G_RUN = [(RT(a), x, z) for a, x, z in [(-0.7, LX - 0.4, -9.05), (0.0, LX - 0.55, -8.0), (1.25, LX - 0.6, -5.6), (1.85, LX - 0.45, -5.05), (3.75, LX - 0.2, -2.1),
         (4.6, LX - 0.05, -0.36)]]
def tau(t): return t - DUR if t >= T_RUN else t
def run_mode(t): return t >= T_RUN or t < T_DIVE[0]

# =====================================================================================================================
#                                                      GAIT
# =====================================================================================================================
def _plen(pts, a, b, n=40):
    """path length of keys(pts) between a and b"""
    if b <= a: return 0.0
    xs = np.linspace(a, b, n); ps = [keys(pts, x) for x in xs]
    return float(sum(np.linalg.norm((ps[i + 1] - ps[i])[[0, 1]]) for i in range(n - 1)))
def gphase(pts, tt, stride, ref=-0.7): return PI * _plen(pts, ref, tt, 30) / (2 * stride)
def xz(p2): return V((p2[0], 0.0, p2[1]))

# =====================================================================================================================
#                                                      KNIGHT
# =====================================================================================================================
def k_track(t):
    """(base, yaw, mode) mode: run | dive | ground | stand | walk | crouch | taunt | hang | fly | lie"""
    if run_mode(t):
        tt = tau(t); p = xz(keys(K_RUN, tt)); q = xz(keys(K_RUN, tt + 0.1))
        return p, ang_to(p, q) if np.linalg.norm(q - p) > 1e-3 else 0.0, 'run'
    if t < T_ROLL[0]:
        u = seg01(t, *T_DIVE); p0 = xz(keys(K_RUN, T_DIVE[0])); return arc(p0, K_LAND1, 0.55, u) * V((1, 0, 1)) + V((0, 0.55 * 4 * u * (1 - u), 0)), 0.0, 'dive'
    if t < T_STAND[0]: return K_LAND1 + V((0, 0, 0.35 * ss(t, *T_ROLL))), PI, 'ground'
    if t < T_STAND[1]: return K_LAND1 + V((0, 0, 0.35)), PI, 'stand'
    if t < T_POKE[0]:
        if t < RT(11.9): return K_LAND1 + V((0, 0, 0.35)), PI, 'stand'
        u = seg01(t, RT(11.9), T_POKE[0]); return lerp3(K_LAND1 + V((0, 0, 0.35)), K_LINE + V((0, 0, 0.12)), u), PI, 'walk'
    if t < T_POKE[1]: return K_LINE + V((0, 0, 0.12)), PI, 'crouch'
    if t < T_TAUNT[0]: return K_LINE + V((0, 0, 0.12 - 0.12 * ss(t, T_POKE[1], T_POKE[1] + 0.4))), alerp(PI, 0.0, ss(t, T_TAUNT[0] - 0.35, T_TAUNT[0] + 0.25)), 'rise'
    if t < T_TAUNT[1] + 0.35: return K_LINE + V((0, 0, 0.1)), alerp(PI, 0.0, ss(t, T_TAUNT[0] - 0.35, T_TAUNT[0] + 0.25) * (1 - ss(t, T_TAUNT[1], T_TAUNT[1] + 0.35))), 'taunt'
    if t < T_LIFT[0]: return K_LINE, PI, 'stand'
    if t < T_TOSS[1]: return None, PI, 'hang'
    if t < T_LAND: return None, PI, 'fly'
    if t < T_GETUP[1]: return K_LAND2, alerp(PI * 0.4, 0.0, ss(t, *T_GETUP)), 'lie'
    return K_LAND2, 0.0, 'stand'

def gear_state(t):
    """sword / shield: 'hand' | (pos, R) on the ground or flying"""
    def flat(p, yaw, roll=0.0): return p + V((0, 0.03, 0)), hd.Ry(yaw) @ hd.Rx(-PI / 2) @ hd.Rz(roll)
    if t < T_SWORD or t >= T_GRAB_SW: sw = 'hand'
    elif t < T_SWORD + 0.35:
        P = knight_cache(T_SWORD - 1e-3)[0]; g0 = hand_grip(P); u = seg01(t, T_SWORD, T_SWORD + 0.35)
        sw = (lerp3(g0, SWORD_DROP + V((0, 0.03, 0)), u * u), hd.Ry(0.7) @ hd.Rx(-PI / 2 * u))
    elif t < T_KICK[0] + 0.05: sw = flat(SWORD_DROP, 0.7)
    elif t < T_SW_LAND:
        u = seg01(t, T_KICK[0] + 0.05, T_SW_LAND); sw = (arc(SWORD_DROP, SWORD_LAND, 2.6, u) + V((0, 0.05, 0)), hd.Ry(0.7 + 9 * u) @ hd.Rx(-PI / 2 + 7 * u))
    else: sw = flat(SWORD_LAND, 2.0)
    if t < T_SHIELD or t >= T_GRAB_SH: sh = 'hand'
    elif t < T_SHIELD + 0.4:
        c, R = shield_state(T_SHIELD - 1e-3, knight_cache(T_SHIELD - 1e-3)[0]); u = seg01(t, T_SHIELD, T_SHIELD + 0.4)
        sh = (lerp3(c, SHIELD_DROP + V((0, 0.05, 0)), u * u), R @ hd.Rx(-1.2 * u))
    elif t < T_KICK[1]: sh = (SHIELD_DROP + V((0, 0.05, 0)), hd.Ry(-0.3) @ hd.Rx(-PI / 2))
    elif t < T_SH_LAND:
        u = seg01(t, T_KICK[1], T_SH_LAND); sh = (arc(SHIELD_DROP, SHIELD_LAND, 2.3, u) + V((0, 0.05, 0)), hd.Ry(-0.3 + 8 * u) @ hd.Rx(-PI / 2 + 6.3 * u))
    else: sh = (SHIELD_LAND + V((0, 0.05, 0)), hd.Ry(1.1) @ hd.Rx(-PI / 2))
    return sw, sh

def shield_frame(n):
    z = nz(n); x = nz(np.cross(V((0, 1.0, 0)), z)); y = np.cross(z, x); return np.column_stack((x, y, z))
def bonk_k(t): return win(t, T_BONK - 0.35, T_BONK + 0.4, 0.15)        # the shield shoved into Gorm's nose
def shield_state(t, P):
    """v2 (Enes 5 Dec: "the shield floats in every scene"): strapped to the LEFT FOREARM of the posed rig. The forearm lies flat
    on the shield's back, the face points out of the body (forward on the bonk), the shield stays upright around the arm."""
    el, wr = V(P['_lel'], float), V(P['_lwrist'], float); fa = nz(wr - el); Wk = hd.Ry(P['yaw'])
    mid = lerp3(el, wr, 0.72)
    side = nz(Wk @ V((-1.0, 0.0, 0.35)))
    hint = nz(lerp3(side, Wk @ V((0.0, 0.1, 1.0)), bonk_k(t)))
    n = nz(hint - np.dot(hint, fa) * fa)
    return mid + n * (0.13 if run_mode(t) else 0.1), shield_frame(n)
def hand_grip(P): return V(P['_rwrist']) + 0.07 * V(P['_rdir'])

def lip(t, keys_):
    for k in keys_:
        if talking(t, k): return 0.5 + 0.5 * math.sin(t * 17 + 1.3) > 0.45
    return False

def knight_pose(t, place=True):
    b, yaw, mode = k_track(t)
    P = dict(yaw=yaw, eyes='open', mouth='grit', brow=0.2, lean=0.06 + 0.012 * math.sin(t * 2.6), cape_t=t, cape_sway=0.2 * math.sin(t * 2.0),
             rpalm_local=False, lpalm_local=False, rgrip=0.85, lgrip=0.6, head=(0.08 * math.sin(t * 0.9), 0.04, 0.0))
    spk = lip(t, ('00', '01', '03', '05', '08', '14'))
    if mode == 'run':
        tt = tau(t); ph = gphase(K_RUN, tt, 0.42)
        P.update(walk=ph, stride=0.42, lift=0.15, lean=0.24, mouth='open' if spk else 'grit', eyes='wide', brow=0.6)
        s_ = math.sin(ph); P['rh'] = (0.27, 1.0 + 0.08 * s_, 0.12 + 0.24 * s_); P['rpole_c'] = (1.0, -0.4, -0.6)
        P['head'] = (0.0, 0.05, 0.0)
        if 0.3 < tt < 1.3 or RT(2.4) < tt < RT(3.2): P['head'] = (-0.9 * win(tt, 0.3, 1.3, 0.25) - 0.9 * win(tt, RT(2.4), RT(3.2), 0.25), 0.0, 0.0)   # glances back
        if T_SWING[0] <= tt < T_SWING[1] + 0.2:                           # ducks under the swing
            k = win(tt, T_SWING[0], T_SWING[1] + 0.2, 0.15); P['crouch'] = 0.32 * k; P['lean'] = 0.24 + 0.35 * k; P['side'] = -0.2 * k
            P['eyes'] = 'closed' if k > 0.5 else 'wide'; P['mouth'] = 'o'
        b = V(b)
    elif mode == 'dive':
        u = seg01(t, *T_DIVE); P.update(pitch=0.9 * math.sin(PI * u), crouch=0.1, mouth='open', eyes='wide', brow=0.8)
        P['rh'] = (0.3, 1.55, 0.45); P['lf'] = (-0.12, 0.35, -0.4); P['rf'] = (0.12, 0.3, -0.35)
        P['lh'] = (-0.48, 1.2, 0.3); P['lpole_c'] = (-1.0, -0.4, 0.0)
    elif mode == 'ground':                                                # rolled over, sits up, scoots back from the club
        k = ss(t, T_ROLL[1] - 0.1, T_ROLL[1] + 0.3)
        P.update(crouch=0.62, lean=lerp(-0.6, -0.25, k), mouth='o' if t < RT(6.0) else ('open' if spk else 'grit'), eyes='wide', brow=0.8)
        P['rf'] = (0.16, 0.08, 0.62); P['lf'] = (-0.16, 0.08, 0.5); P['lh'] = (-0.3, 0.62, 0.3); P['lpole_c'] = (-1.0, -0.5, 0.0)   # v2: shield up in front of him
        P['rh'] = (0.32, 0.55, 0.15)
        if t > T_FREEZE: P['head'] = (0.0, 0.2, 0.0)
        if T0['03'] - 0.3 < t: P.update(brow=-0.2, mouth='open' if spk else 'smile')
    elif mode == 'stand':
        P.update(crouch=0.03)
        if T_STAND[0] <= t < T_STAND[1]: P['crouch'] = 0.5 * (1 - ss(t, *T_STAND)); P['lean'] = 0.3 * (1 - ss(t, *T_STAND))
        P['mouth'] = 'open' if spk else 'smile'; P['brow'] = -0.2
    elif mode == 'rise':                                                  # gets up from the poke crouch, slowly
        k = ss(t, T_POKE[1], T_POKE[1] + 0.6); P.update(crouch=lerp(0.62, 0.03, k), lean=lerp(0.5, 0.06, k), mouth='smile', brow=-0.2)
        P['rh'] = tuple(lerp3((0.25, 0.9, 0.5), (0.3, 0.95, 0.15), k))
    elif mode == 'walk':
        P.update(walk=gphase([(RT(11.9), *K_LAND1[[0, 2]] + V((0, 0.35))), (T_POKE[0], *(K_LINE + V((0, 0, 0.12)))[[0, 2]])], t, 0.32, RT(11.9)), stride=0.32, lift=0.1)
        P['mouth'] = 'smile'
    elif mode == 'crouch':                                                # pokes the air above the line with the sword
        P.update(crouch=0.62, lean=0.5, mouth='open' if spk else 'o', eyes='open', brow=0.4)
        pk = 0.5 + 0.5 * math.sin((t - T_POKE[0]) * 7.5)
        P['rh'] = (0.25, 0.85 + 0.12 * pk, 0.42 + 0.2 * pk); P['rpalm'] = None
        P['lh'] = (-0.34, 0.72, 0.26); P['lpole_c'] = (-1.0, -0.4, 0.0)                    # v2: the shield held off the grass
        P['head'] = (0.15 * math.sin(t * 2.3), -0.15, 0.1 * math.sin(t * 1.7))
    elif mode == 'taunt':                                                 # back turned, wiggles his butt over the line, tongue out
        P.update(crouch=0.12, lean=0.35, mouth='open', eyes='closed', brow=-0.6)
        P['twist'] = 0.15 * math.sin(t * 16); P['side'] = 0.2 * math.sin(t * 16)
        P['rh'] = (0.16, 1.72, 0.06 + 0.04 * math.sin(t * 20)); P['lh'] = (-0.5, 1.12, 0.12 + 0.05 * math.sin(t * 20)); P['lpole_c'] = (-1.0, -0.4, -0.2);   # v2: shield out to the side, one hand at the ear
        P['head'] = (0.25 * math.sin(t * 8), 0.1, 0.0)
        if t > T_TAUNT[1] - 0.1: P.update(eyes='wide', mouth='o', brow=0.8)
    elif mode in ('hang', 'fly', 'lie'):
        P.update(mouth='o', eyes='wide', brow=0.9)
        sw_ = math.sin(t * 6.5)
        P['rf'] = (0.12 + 0.08 * sw_, 0.07, 0.08 * sw_); P['lf'] = (-0.12 - 0.08 * sw_, 0.07, -0.08 * sw_)
        P['rh'] = (0.45, 1.05 + 0.15 * sw_, 0.15); P['lh'] = (-0.45, 1.05 - 0.15 * sw_, 0.15)
        if mode == 'fly':
            u = seg01(t, T_TOSS[1], T_LAND); P['pitch'] = -2.2 * u; P['rh'] = (0.5, 1.7, 0.2); P['lh'] = (-0.5, 1.7, 0.2)
        if mode == 'lie':
            k = ss(t, *T_GETUP); P.update(crouch=lerp(0.62, 0.03, k), lean=lerp(-0.4, 0.1, k))
            P['rf'] = tuple(lerp3((0.16, 0.08, 0.55), (0.12, 0.08, 0.0), k)); P['lf'] = tuple(lerp3((-0.16, 0.08, 0.45), (-0.12, 0.08, 0.0), k))
            P['rh'] = tuple(lerp3((0.4, 0.3, 0.1), (0.27, 0.95, 0.12), k)); P['lh'] = tuple(lerp3((-0.4, 0.3, 0.0), (-0.3, 0.95, 0.1), k))
            P.update(mouth='open' if spk else 'o', eyes='wide', brow=0.9, head=(0.0, 0.3 * (1 - k), 0.0))
            if t < T_LAND + 0.3: P['pitch'] = -0.9 * (1 - seg01(t, T_LAND, T_LAND + 0.3))
    # the nose-to-nose
    if T_SKID[0] <= t < T_SHADOW:
        P.update(mouth='open' if spk else 'smile', brow=-0.5, eyes='open')
        if t < T0['08'] - 0.2: P.update(mouth='o' if t < T_BONK else ('open' if spk else 'grit'), brow=0.4)
        P['lean'] = 0.08 - 0.08 * win(t, T_SKID[0], T_SKID[1] + 0.3, 0.12)
        P['head'] = (0.0, 0.18, 0.0)                                    # looks up at Gorm
        P['lh'] = tuple(lerp3((-0.38, 0.98, 0.26), (0.04, 1.4, 0.64), bonk_k(t))); P['lpole_c'] = (-1.0, -0.3, 0.0)   # v2: the shield ON the arm into his nose
    # the shadow: the grin fades, the mouth drops open, he drops the sword and the shield
    if T_SHADOW <= t < T_LIFT[0]:
        k = ss(t, T_LOOKUP, T_LOOKUP + 0.4)
        P.update(mouth='smile' if t < T_LOOKUP + 0.1 else 'o', eyes='open' if k < 0.5 else 'wide', brow=lerp(-0.5, 0.95, k))
        P['head'] = (0.0, lerp(0.18, 0.55, k), 0.0); P['lean'] = lerp(0.06, -0.12, k)
        if t > T_GTURN[0]: P['head'] = (0.0, 0.55, 0.0)
        if t > T_LOOKBACK - 0.3 and t < T_REACH[0]:                      # looks back over his shoulder at his party
            k2 = win(t, T_LOOKBACK - 0.3, T_REACH[0], 0.4); P['head'] = (lerp(0.0, 1.2, k2), lerp(0.55, 0.0, k2), 0.0)
            P['twist'] = 0.6 * k2
            if t > T_LOOKBACK + 0.5: P['rh'] = (0.35, 1.5 + 0.08 * math.sin(t * 9), 0.1)   # waves back, weakly
        if t > T_REACH[0] - 0.2: P['head'] = (0.0, 0.6, 0.0)
    if place: b, yaw = k_place(t, b, P)
    else: b = V((0.0, 0.0, 0.0))
    P['base'] = tuple(b); P['yaw'] = yaw
    return P


# =====================================================================================================================
#                                                      SMOOTH POSE SWITCHES
# =====================================================================================================================
LIMBS = ('rh', 'lh', 'rf', 'lf', 'rh_w', 'lh_w', 'rf_w', 'lf_w', 'walk', 'pitch')
def pkey(P, mode): return (mode,) + tuple(k for k in LIMBS if P.get(k) is not None)
def smooth_switch(t, key_fn, pose_fn, build_fn, blend=0.2):
    """when the pose structure switches (mode or limb targets), hands + feet + spine glide from the old pose into the new one"""
    P = pose_fn(t); k0 = key_fn(t, P); ts = None
    for i in range(1, int(blend * 48) + 1):
        if key_fn(t - i / 48, pose_fn(t - i / 48)) != k0: ts = t - (i - 1) / 48; break
    if ts is None: return P, build_fn(P)
    w = sm(min(1.0, (t - ts) / blend)); live = hd.human; hd.human = getattr(live, '__wrapped__', live)
    try:
        Po = pose_fn(ts - 1 / 48); build_fn(Po)
        Pn = dict(P); build_fn(Pn)
    finally: hd.human = live
    def _xf(X, Pa, Pb):
        rel = hd.Ry(Pa['yaw']).T @ (V(X, float) - V(Pa['base'], float)); return V(Pb['base'], float) + hd.Ry(Pb['yaw']) @ rel
    for sd in 'rl':
        P[sd + 'h_w'] = tuple(lerp3(_xf(Po['_' + sd + 'wrist'], Po, P), Pn['_' + sd + 'wrist'], w)); P.pop(sd + 'h', None)
        if P.get('walk') is None or w < 1:
            P[sd + 'f_w'] = tuple(lerp3(_xf(Po['_' + sd + 'ankle'], Po, P), Pn['_' + sd + 'ankle'], w)); P.pop(sd + 'f', None)
    if P.get('walk') is not None: P['lift'] = P.get('lift', 0.1) * w
    for k_ in ('lean', 'crouch', 'side', 'twist', 'pitch', 'roll'):
        a_, b_ = Po.get(k_, 0.0), P.get(k_, 0.0)
        if isinstance(a_, (int, float)) and isinstance(b_, (int, float)): P[k_] = lerp(a_, b_, w)
    if Po.get('head') is not None and P.get('head') is not None: P['head'] = tuple(lerp3(Po['head'], P['head'], w))
    return P, build_fn(P)

_KO = {}
def collar_offset(yaw):
    """knight_collar - base for the hanging pose (base at the origin)"""
    key = round(yaw, 3)
    if key not in _KO:
        P = knight_pose(T_LIFT[1] + 0.5, place=False); P['base'] = (0.0, 0.0, 0.0); P['yaw'] = yaw
        live = hd.human; hd.human = getattr(live, '__wrapped__', live)    # (a reference solve, not a character in the frame)
        try: QE.knight(P)
        finally: hd.human = live
        _KO[key] = A.knight_collar(P)
    return _KO[key]
def k_place(t, b, P):
    """base for hang / fly (driven by Mama's pinch)"""
    mode = k_track(t)[2]; yaw = P['yaw']
    if mode == 'hang':
        pin = mama_cache(t)[0].get('_pinch'); return V(pin) - collar_offset(yaw) + V((0, -0.04, 0)), yaw
    if mode == 'fly':
        p0 = V(mama_cache(T_TOSS[1] - 1e-3)[0]['_pinch']) - collar_offset(yaw)
        u = seg01(t, T_TOSS[1], T_LAND); p = arc(p0, K_LAND2 + V((0, 0.3, 0)), 1.6, u)
        return p, yaw + 2 * PI * u
    return V(b), P['yaw']

_KP = {}
def knight_cache(t):
    if t not in _KP:
        if len(_KP) > 96: _KP.pop(next(iter(_KP)))
        _KP[t] = smooth_switch(t, lambda x, P_: pkey(P_, k_track(x)[2]), knight_pose, QE.knight) if k_track(t)[2] not in ('hang', 'fly') else (lambda P_: (P_, QE.knight(P_)))(knight_pose(t))
    return _KP[t]
def knight_layers(t):
    P, Qk = knight_cache(t); q = [Qk]
    sw, sh = gear_state(t)
    if sw == 'hand':
        g = hand_grip(P); d = nz(V(P['_rdir']) + V((0, 0.5, 0)))
        if k_track(t)[2] == 'crouch': d = nz(V(P['_rdir']) + V((0, 0.15, 0)))
        if k_track(t)[2] in ('hang', 'fly'): d = nz(V(P['_rdir']) - V((0, 0.4, 0)))
        q.append(hd.sword(tuple(g), d, P['_rpalm'], length=0.85))
    else: q.append(hd.sword(tuple(sw[0]), sw[1][:, 1], sw[1][:, 2], length=0.85))
    if sh == 'hand':
        c, R = shield_state(t, P); q.append(QEG.shield_full(c, R))
    else: q.append(QEG.shield_full(sh[0], sh[1]))
    if k_track(t)[2] not in ('hang', 'fly', 'dive'):
        q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.26, y=0.008, color=(84, 98, 62)))
    return q

# =====================================================================================================================
#                                                      GORM
# =====================================================================================================================
def g_track(t):
    """(base, yaw, mode) run | freeze | stand | sulk | slurp | charge | skid | line | shrink | scuff | runback | paw"""
    if run_mode(t):
        tt = tau(t); p = xz(keys(G_RUN, tt)); q = xz(keys(G_RUN, tt + 0.1))
        return p, ang_to(p, q) if np.linalg.norm(q - p) > 1e-3 else 0.0, 'run' if t < T_RUN or tt > -0.7 else 'paw'
    if t < T_DIVE[1] + 0.25 and t < T_FREEZE:
        p = xz(keys(G_RUN, t)); return p, ang_to(p, xz(keys(G_RUN, t + 0.1))), 'run'
    if t < T_TURN[0]: return G_LINE, 0.0, 'freeze'
    if t < T_TURN[1]: return G_LINE, alerp(0.0, PI, ss(t, *T_TURN)), 'stand'
    if t < T_SULK[1]:
        u = seg01(t, *T_SULK); p = lerp3(G_LINE, G_REST, u); return p, alerp(ang_to(G_LINE, G_REST), 0.35, ss(t, T_SULK[1] - 0.6, T_SULK[1] + 0.5)), 'sulk'
    if t < T_ARM[0]: return G_REST, alerp(ang_to(G_LINE, G_REST), 0.35, ss(t, T_SULK[1] - 0.6, T_SULK[1] + 0.5)), 'stand'
    if t < T_CHARGE[0]: return G_REST, alerp(alerp(ang_to(G_LINE, G_REST), 0.35, ss(t, T_SULK[1] - 0.6, T_SULK[1] + 0.5)), 0.0, ss(t, T_ARM[1] + 0.4, T_ARM[1] + 1.2)), 'slurp' if t < T_GIVE[1] else 'stand'
    if t < T_SKID[0]:
        u = seg01(t, T_CHARGE[0], T_SKID[0]); u = u * u * (1.6 - 0.6 * u)
        return lerp3(G_REST, G_LINE + V((0, 0, -0.45)), u), 0.0, 'charge'
    if t < T_SKID[1]: return lerp3(G_LINE + V((0, 0, -0.45)), G_LINE, ss(t, *T_SKID)), 0.0, 'skid'
    if t < T_GTURN[0]: return G_LINE, 0.0, 'line'
    if t < T_GRUN[0]:
        yaw = alerp(0.0, PI, ss(t, *T_GTURN))
        if t > RT(33.3): yaw = alerp(PI, 0.0, ss(t, RT(33.3), RT(33.9)))               # turns back to the knight during "Past the line..."
        if t > RT(37.6): yaw = alerp(0.0, PI * 0.85, ss(t, RT(37.6), RT(38.2)))
        p = lerp3(G_LINE, G_ASIDE, ss(t, *T_ASIDE))
        return p, yaw, 'shrink' if t < T_KISS[1] else 'line'
    u = seg01(t, *T_GRUN)
    if u < 1:
        pts = [G_ASIDE, V((LX + 1.35, 0, -3.2)), V((LX + 0.9, 0, -6.6)), G_PAW]; p = crom(pts, sm(u)); q = crom(pts, min(1.0, sm(u) + 0.02))
        return p, ang_to(p, q) if u < 0.85 else alerp(ang_to(p, q), 0.0, ss(u, 0.85, 1.0)), 'runback'
    return G_PAW, 0.0, 'paw'

def gorm_pose(t):
    b, yaw, mode = g_track(t)
    spk = any(talking(t, k) for k in ('02', '04', '06', '07', '10', '13'))
    mo = (0.15 + 0.4 * abs(math.sin(t * 15))) if spk else 0.0
    P = dict(base=tuple(b), yaw=yaw, rfingers='grip', lfingers='relaxed', head=(0.05 * math.sin(t * 1.1), 0.0, 0.0), lean=0.08 + 0.015 * math.sin(t * 2.2))
    if mode == 'run':
        tt = tau(t); ph = gphase(G_RUN, tt, 0.53)
        P.update(walk=ph, stride=0.53, lift=0.22, lean=0.3, rh=(0.47, 1.97, 0.29), lh=(-0.5, 1.19, 0.16 + 0.3 * math.sin(ph)), mouth=0.3, clench=0.5, brow=-0.3)
        if T_SWING[0] <= tt < T_SWING[1] + 0.25:                          # swing at the knight's back
            k = win(tt, T_SWING[0], T_SWING[1] + 0.25, 0.12); s = seg01(tt, *T_SWING)
            P['rh'] = tuple(lerp3((0.47, 1.97, 0.29), (0.2 + 0.4 * (1 - s), 1.8 - 0.1 * s, 0.7 - 0.2 * s), k)); P['mouth'] = 0.6; P['clench'] = 0.0
        if t >= T_RUN or tt < 0.0: P['mouth'] = 0.25
    elif mode == 'freeze':                                                # one foot over the line, wobbling, then the pout
        w = 0.5 + 0.5 * math.sin((t - T_FREEZE) * 11)
        P.update(rf=(0.26, 0.097, 0.32), lf=(-0.3, 0.32 + 0.05 * w, -0.4), rh=(0.55, 1.78, 0.55), lh=(-0.7, 1.55 + 0.12 * w, 0.2),
                 lean=0.12, roll=0.04 * math.sin((t - T_FREEZE) * 13) * (1 - ss(t, T_FREEZE + 0.6, T_FREEZE + 0.9)), mouth=0.35, brow=0.4)
        if t > T_FREEZE + 0.6:                                            # puts the foot down, lowers the club, pouts
            k = ss(t, T_FREEZE + 0.6, T_FREEZE + 1.0)
            P['lf'] = tuple(lerp3(P['lf'], (-0.26, 0.097, -0.12), k)); P['rh'] = tuple(lerp3(P['rh'], (0.45, 1.05, 0.2), k)); P['lh'] = tuple(lerp3(P['lh'], (-0.5, 1.07, 0.1), k))
            P.update(pout=0.85 * k, mouth=mo if spk else 0.1, lean=lerp(0.12, 0.2, k), head=(0.0, -0.15 * k, 0.0), brow=0.5)
    elif mode == 'stand':
        P.update(rh=(0.45, 1.05, 0.2), lh=(-0.5, 1.07, 0.1), pout=0.5, mouth=mo)
        if t > T_ARM[0] - 0.5 and t < T_CHARGE[0]: P.update(pout=0.0, grin=0.4 if t < T_GIVE[0] else 0.0, head=(0.2, 0.0, 0.0))
        if t >= T_GIVE[1]: P.update(clench=0.8, brow=-0.6, lean=0.25, crouch=0.1, rh=(0.47, 1.85, 0.3))
    elif mode == 'sulk':
        u = seg01(t, *T_SULK); ph = PI * 6.0 * u * 1.0 / (2 * 0.34) * 1.04
        P.update(walk=ph, stride=0.34, lift=0.1, lean=0.25, rh=(0.47, 1.0, 0.24), lh=(-0.52, 1.05, 0.09), head=(0.04, -0.29, 0.0), pout=0.85, mouth=mo)
    elif mode == 'slurp':                                                 # bowl in the left hand at his mouth, club on his right shoulder
        u = 0.5 + 0.5 * math.sin((t - T_BOWL) * 2.4)
        P.update(crouch=0.06, lean=0.12, head=(0.0, -0.12 - 0.12 * u, 0.0), mouth=0.25 + 0.2 * u if not spk else mo, grin=0.3,
                 rh=(0.5, 1.75, 0.14), lh=tuple(lerp3((-0.65, 1.6, 0.45), (-0.12, 1.92 - 0.05 * u, 0.5), ss(t, T_BOWL, T_BOWL + 0.45))), lfingers='open', lpalm=(0.6, 0.6, 0.1))
        if t < T_BOWL: P['lh'] = tuple(lerp3((-0.5, 1.07, 0.1), (-0.65, 1.6, 0.45), ss(t, T_ARM[0] + 0.2, T_BOWL)))
        if t > T_GIVE[0]: P['lh'] = tuple(lerp3(P['lh'], (-0.75, 1.55, -0.1), ss(t, *T_GIVE)))
    elif mode == 'charge':
        u = seg01(t, T_CHARGE[0], T_SKID[0]); ph = gphase([(T_CHARGE[0], *G_REST[[0, 2]]), (T_SKID[0], *(G_LINE + V((0, 0, -0.45)))[[0, 2]])], t, 0.6, T_CHARGE[0])
        P.update(walk=ph, stride=0.6, lift=0.26, lean=0.42, rh=(0.47, 1.97, 0.29), lh=(-0.5, 1.2, 0.3), clench=0.9, brow=-0.8, mouth=0.4)
    elif mode in ('skid', 'line'):
        k = win(t, T_SKID[0], T_SKID[1] + 0.25, 0.1) if mode == 'skid' else 0.0
        P.update(crouch=0.18 * k, lean=lerp(0.32, -0.27, k), rh=(0.57, 1.62, 0.38), lh=(-0.57, 1.44, 0.41), clench=0.88, brow=-0.7)
        if mode == 'skid': P.update(rf=(0.26, 0.097, 0.39), lf=(-0.28, 0.097, -0.17))
        if mode == 'line':
            P.update(lean=0.32, head=(0.0, -0.32, 0.0), crouch=0.08, rh=tuple(lerp3((0.57, 1.62, 0.38), (0.52, 1.0, 0.18), ss(t, T_SKID[1], T_SKID[1] + 0.4))))   # bends down: nose to nose
            if t >= T_BONK: P.update(head=(0.0, -0.28 + 0.12 * win(t, T_BONK, T_BONK + 0.5, 0.06), 0.0), mouth=mo if spk else 0.1, clench=0.0 if spk else 0.9)
            if talking(t, '07'): P.update(clench=0.95, mouth=0.12)
            if t > T_SHADOW + 0.3:                                        # the shadow: he shrinks
                k2 = ss(t, T_SHADOW + 0.3, T_SHADOW + 1.0); P.update(crouch=0.19 * k2, lean=lerp(0.32, 0.19, k2), head=(0.14 * k2, lerp(-0.3, -0.22, k2), 0.0),
                                                                     clench=0.0, pout=0.68 * k2, rshrug=(0.068 * k2, 0.028 * k2), lshrug=(0.068 * k2, 0.028 * k2))
                P['rh'] = tuple(lerp3(P['rh'], (0.42, 1.0, 0.12), k2)); P['lh'] = tuple(lerp3(P['lh'], (-0.42, 1.0, 0.1), k2))
            if t > RT(33.3):                                               # back to the knight: a little smug
                P.update(crouch=0.05, lean=0.1, head=(0.0, -0.1, 0.0), pout=0.0, grin=0.35, rshrug=(0, 0), lshrug=(0, 0))
            if t > RT(37.6): P.update(grin=0.9, brow=-0.3)
    elif mode == 'shrink':
        P.update(crouch=0.24, lean=0.19, head=(0.14, -0.22 + 0.3 * ss(t, RT(29.0), RT(29.4)), -0.09), pout=0.68, mouth=mo, rh=(0.34, 1.22, -0.31), lh=(-0.36, 1.23, -0.31),
                 rshrug=(0.068, 0.028), lshrug=(0.068, 0.028), rfingers='relaxed')
        if talking(t, '10'): P['rf'] = (0.29, 0.106 + 0.042 * math.sin(t * 7.0) ** 2, 0.14 + 0.22 * math.sin(t * 7.0))
        if T_KISS[0] <= t: k = win(t, T_KISS[0], T_KISS[1] + 0.4, 0.3); P.update(head=(0.0, 0.25 * k, 0.0), pout=0.68 * (1 - k), grin=0.8 * k, lean=0.19 - 0.1 * k)
    elif mode == 'runback':
        u = seg01(t, *T_GRUN); ph = PI * 9.3 * u / (2 * 0.55)
        P.update(walk=ph, stride=0.55, lift=0.24, lean=0.3, rh=(0.47, 1.97, 0.29), lh=(-0.5, 1.2, 0.2), grin=0.9, mouth=mo)
    elif mode == 'paw':
        P.update(crouch=0.17, lean=0.36, rf=(0.29, 0.12 + 0.068 * math.sin(t * 11) ** 2, 0.15 + 0.30 * math.sin(t * 11)), lf=(-0.3, 0.1, -0.15),
                 rh=(0.57, 1.71, 0.36), lh=(-0.5, 0.97, 0.16), grin=0.79, brow=-0.6)
    if 'mouth' not in P or P['mouth'] == 0.0: P['mouth'] = mo
    return P

_GP = {}
def gorm_cache(t):
    if t not in _GP:
        if len(_GP) > 96: _GP.pop(next(iter(_GP)))
        _GP[t] = smooth_switch(t, lambda x, P_: pkey(P_, g_track(x)[2]), gorm_pose, A.gorm)
    return _GP[t]
def club(P, t):
    mode = g_track(t)[2]; g = V(P['_rwrist']) + 0.09 * V(P['_rdir'])
    up = V((0, 1.0, 0)); out_ = hd.Ry(P['yaw']) @ V((1.0, 0, 0))
    if mode in ('run', 'charge', 'runback', 'paw', 'skid', 'line'): d = nz(V(P['_rdir']) * 0.3 + up + yfwd(P['yaw']) * -0.2 + out_ * 0.45)
    else: d = nz(V(P['_rdir']) * 0.6 + up * 0.2 + yfwd(P['yaw']) * 0.1 + out_ * 0.4)
    if mode == 'slurp': d = nz(up + yfwd(P['yaw']) * -0.9)              # resting on his shoulder
    if mode == 'run':
        tt = tau(t)
        if T_SWING[0] <= tt < T_SWING[1] + 0.25:
            s = seg01(tt, *T_SWING); d = nz(lerp3(d, yfwd(P['yaw']) * 1.0 + V((0, -0.3, 0)), sm(s) * win(tt, T_SWING[0], T_SWING[1] + 0.25, 0.12)))
    if mode == 'freeze':
        k = ss(t, T_FREEZE + 0.6, T_FREEZE + 1.0)
        d = nz(lerp3(yfwd(P['yaw']) * 1.0 + V((0, 0.15, 0)), V(P['_rdir']) * 0.6 + up * -0.6, k))
    if mode == 'line' and t >= T_SKID[1]: d = nz(up * -1.0 + yfwd(P['yaw']) * 0.35 + out_ * 0.4)   # the club hangs at his side (his face stays clear)
    if mode == 'shrink' or (mode == 'line' and t > T_SHADOW + 0.3 and t < RT(33.3)): d = nz(up * -1.0 + yfwd(P['yaw']) * 0.2 + out_ * 0.4)
    return A.ogre_club(tuple(g), A.club_rotation(d)), g + d * 1.25
def gorm_layers(t):
    P, Q = gorm_cache(t); q = [Q]
    cq, _ = club(P, t); q.append(cq)
    if T_BOWL <= t < T_GIVE[1]:
        q.append(A.soup_bowl(tuple(V(P['_lwrist']) + V((0, 0.08, 0)) + V(P['_RW']) @ V((0.08, 0.0, 0.12))), steam=t))
    q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.5, 0.4, y=0.009, color=(84, 98, 62)))
    return q

# =====================================================================================================================
#                                                      MAMA (+ her arm, + the party)
# =====================================================================================================================
def m_track(t):
    """(base, yaw, mode) hidden | rise | walk | hips | kiss | talk | reach | hold | toss | kick | exit"""
    if t < T_RISE[0] or t >= DUR - 0.01: return M_HIDE, 0.0, 'hidden'
    if t < T_RISE[1]: return M_HIDE, 0.25, 'rise'
    if t < T_MWALK[1]:
        pts = [M_HIDE, V((4.9, 0, -8.4)), V((4.9, 0, -5.0)), M_STAND]; u = ss(t, *T_MWALK) * 0.94 + 0.06 * seg01(t, *T_MWALK)
        p = crom(pts, u); q = crom(pts, min(1.0, u + 0.03)); return p, ang_to(p, q) if u < 0.97 else 0.0, 'walk'
    if t < T_KISS[0] - 0.2: return M_STAND, 0.0, 'hips'
    if t < T_KISS[1] + 0.3: return M_STAND, 0.0, 'kiss'
    if t < T_REACH[0]: return M_STAND, 0.0, 'talk'
    if t < T_LIFT[1]: return M_STAND, 0.0, 'reach'
    if t < T_TOSS[0]: return M_STAND, alerp(0.0, -0.5, ss(t, T_CARRY[1] - 0.6, T_CARRY[1])), 'hold'
    if t < T_KICK[0]: return M_STAND, alerp(-0.5, 0.3, ss(t, *T_TOSS)), 'toss'
    if t < T_MEXIT[0]: return M_STAND, alerp(0.3, PI * 0.9, ss(t, T_KICK[0], T_MEXIT[0])), 'kick'
    pts = [M_STAND, V((1.2, 0, -4.4)), V((-1.6, 0, -7.6)), V(E.CAVE_DOOR) + V((0, 0, 0.6))]; u = seg01(t, *T_MEXIT) * 0.55
    p = crom(pts, u); return p, ang_to(p, crom(pts, u + 0.03)), 'exit'

def mama_pose(t, pinch_fix=None):
    b, yaw, mode = m_track(t)
    spk = any(talking(t, k) for k in ('09', '11', '12'))
    mo = (0.12 + 0.3 * abs(math.sin(t * 13))) if spk else 0.0
    P = dict(base=tuple(b), yaw=yaw, head=(0.02, -0.04, 0.0), smile=0.47, lean=0.04 * math.sin(t * 1.3))
    if mode in ('hidden', 'rise'):
        u = ss(t, *T_RISE) if mode == 'rise' else 0.0
        P.update(A.mama_pose('rise', b, yaw, u=u)); P['head'] = (0.25 * u, 0.1, 0.0)
    elif mode == 'walk':
        u = seg01(t, *T_MWALK); ph = PI * 8.4 * u / (2 * 0.65)
        P.update(walk=ph, stride=0.65, lift=0.21, lean=0.13, head=(0.03, -0.12, 0.02), smile=0.0, frown=0.45, rh=(0.9, 2.4, 0.2), lh=(-0.9, 2.4, 0.2))
    elif mode == 'hips':
        P.update(A.mama_pose('hips', b, yaw)); P.update(frown=0.55, smile=0.0, mouth=mo, head=(0.0, -0.32, 0.0), lean=0.18)
        if t > T0['10'] + 0.5: P.update(frown=0.0, smile=0.5, head=(0.0, -0.4, 0.05))
    elif mode == 'kiss':
        u = win(t, T_KISS[0] - 0.2, T_KISS[1] + 0.3, 0.45); bk = V(b) + V((0, 0, -0.75 * u)); P.update(A.mama_pose('kiss', bk, yaw, u=u)); P['smile'] = 0.6 * (1 - u)
    elif mode == 'talk':
        P.update(A.mama_pose('hips', b, yaw)); P.update(frown=0.0, smile=0.25, mouth=mo, head=(0.0, -0.34, 0.0), lean=0.15)
    elif mode in ('reach', 'hold', 'toss'):
        P.update(A.mama_pose('hips', b, yaw)); P.update(smile=0.55, mouth=mo, head=(0.0, -0.3, 0.0), lean=0.18, rh=(0.93, 2.48, 0.11))
        kpos = K_LINE + V((0, 1.55, 0.05))                                # the knight's collar before the lift
        if mode == 'reach':
            u = ss(t, *T_REACH); P.update(lean=0.18 + 0.3 * u, crouch=0.35 * u, lfingers='pinch', lpalm=(0.34, 0.56, -0.24))
            tgt = kpos + V((0, 0.0, -0.2)) * (1 - u)
            if t >= T_LIFT[0]: tgt = kpos + V((-0.45, 1.8, 0.25)) * ss(t, *T_LIFT); P.update(lean=lerp(0.48, 0.3, ss(t, *T_LIFT)), crouch=lerp(0.35, 0.0, ss(t, *T_LIFT)))
            P['lh_w'] = tuple(tgt)
        elif mode == 'hold':                                              # holds him up at arm's length, then swings him back
            sw = ss(t, T_CARRY[1] - 0.6, T_CARRY[1])
            P.update(lfingers='pinch', lpalm=(0.34, 0.56, -0.24), lean=0.3 - 0.35 * sw, twist=-0.3 * sw)
            P['lh_w'] = tuple(kpos + V((-0.45 + 0.04 * math.sin(t * 3), 1.8, 0.25)) + V((-0.9, 0.5, -0.5)) * sw)
        else:
            u = ss(t, *T_TOSS); P.update(lfingers='pinch' if u < 0.95 else 'open', lpalm=(0.34, 0.56, -0.24), lean=lerp(-0.05, 0.25, u), twist=lerp(-0.3, 0.5, u))
            P['lh_w'] = tuple(lerp3(kpos + V((-1.35, 2.3, -0.25)), V(b) + V((-0.3, 4.6, -1.4)), u))
        if pinch_fix is not None and 'lh_w' in P: P['lh_w'] = tuple(V(P['lh_w']) - pinch_fix)
    elif mode == 'kick':
        u = win(t, *T_KICK, 0.12); P.update(A.mama_pose('kick', b, yaw, u=u)); P['smile'] = 0.6
    elif mode == 'exit':
        u = seg01(t, *T_MEXIT); P.update(A.mama_pose('walk', b, yaw, t=t)); P['smile'] = 0.5
    if mode not in ('hips', 'talk', 'reach', 'hold', 'toss'): P.setdefault('mouth', mo)
    return P

_MP = {}
def mama_cache(t):
    if t not in _MP:
        if len(_MP) > 96: _MP.pop(next(iter(_MP)))
        if m_track(t)[2] in ('reach', 'hold', 'toss'):
            P = mama_pose(t); Q = A.mama(P)                                # second solve: put the PINCH (not the wrist) on the target
            fix = V(P['_pinch']) - V(P['lh_w']); P = mama_pose(t, fix); Q = A.mama(P)
            _MP[t] = (P, Q)
        else: _MP[t] = smooth_switch(t, lambda x, P_: pkey(P_, m_track(x)[2]), mama_pose, A.mama)
    return _MP[t]
def mama_visible(t): return T_RISE[0] <= t < DUR - 0.01
def mama_layers(t):
    q = []
    if mama_visible(t):
        P, Q = mama_cache(t); q.append(Q)
        if T_GLINT - 0.05 <= t < T_GLINT + 0.3: q.append(A.bracelet_glint(P['_bracelet'], t, T_GLINT))
        if m_track(t)[2] not in ('hidden', 'rise'): q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.95, 0.75, y=0.01, color=(84, 98, 62)))
    if (T_ARM[0] <= t < T_BOWL + 0.7) or (T_GIVE[0] - 0.45 <= t < T_GIVE[1] + 0.55):   # the bracelet arm from behind the boulder
        q += arm_layers(t)
    return q
ARM_SH = V((2.9, 2.05, -7.0))                                             # behind the boulder's right edge (Gorm's chest height)
def arm_state(t):
    out = ss(t, T_ARM[0], T_ARM[0] + 0.45) * (1 - ss(t, T_BOWL + 0.15, T_BOWL + 0.7)) + ss(t, T_GIVE[0] - 0.45, T_GIVE[0]) * (1 - ss(t, T_GIVE[1] + 0.1, T_GIVE[1] + 0.55))
    rest = ARM_SH + V((-0.3, -0.4, -0.45))                               # hidden behind the boulder
    if t < T_GIVE[0] - 0.45:
        hand = lerp3(rest, V((3.55, 1.62, -5.95)), out)
    else:
        P = gorm_cache(min(max(t, T_GIVE[0]), T_GIVE[1] - 1e-3))[0]; hand = lerp3(rest, V(P['_lwrist']) + V((0.15, 0.0, -0.1)), out)
    return hand
def arm_layers(t):
    hand = arm_state(t)
    q, bowl, brace = A.mama_arm(ARM_SH, hand, palm=(0, 1, 0))
    out = [q]
    if t < T_BOWL or t >= T_GIVE[1]: out.append(A.soup_bowl(tuple(bowl), steam=t if t < T_BOWL else None))
    if T_ARM[0] + 0.3 <= t < T_ARM[0] + 0.6: out.append(A.bracelet_glint(brace, t, T_ARM[0] + 0.3))
    return out
def party_layers(t):
    if not (RT(31.5) <= t < T_LIFT[1] + 1.0): return []
    return [A.party(tuple(PARTY), PI, t=t)]

# =====================================================================================================================
#                                                      CAMERA (one take)
# =====================================================================================================================
CAM0 = (V((LX, 0.59, 3.19)), V((LX + 0.13 - 0.0, 1.18, -4.54)), 15.5)   # Codex's frame-1 tele (narrower)
def cam_open(tt):
    """the opening tele (tt = tau): a slow pull back + rise; the dive comes at the lens"""
    p, g, f = CAM0; k = ss(tt, RT(3.2), RT(4.4))
    p = p + V((0.0, 0.02 * math.sin(tt * 0.7), 0.35 * seg01(tt, -1.0, RT(3.5)))) + V((0.9, 1.0, 1.6)) * k
    g = lerp3(g, V((LX, 1.0, -1.2)), ss(tt, RT(2.6), RT(3.9)))
    return p, g, lerp(f, 30.0, k)
CK = {                                                                     # key cameras (pos, target, hfov)
    'over': (V((LX + 1.9, 1.75, 4.6)), V((LX - 0.2, 1.25, -1.0)), 34),     # over the knight's right shoulder at the line
    'deep': (V((LX + 0.75, 1.85, 4.7)), V((LX - 0.45, 1.3, -6.5)), 22),    # behind the knight: Gorm in depth by the boulder
    'soup': (V((LX + 1.3, 1.9, -1.6)), V((LX - 0.45, 1.55, -6.3)), 34),    # push in: the bracelet arm hands him the soup
    'side': (V((LX - 3.3, 1.6, 0.05)), V((LX, 1.85, 0.0)), 36),            # side profile across the line (the club on the far side)
    'face': (V((LX + 1.5, 2.5, -1.8)), V((LX + 0.05, 1.55, 0.42)), 36),    # over Gorm's right shoulder: the knight's face
    'reveal': (V((LX - 2.4, 1.1, 6.2)), V((LX + 0.2, 2.5, -2.6)), 32),     # back + left, tele: the knight, Gorm and Mama in depth (her size reads)
    'mama': (V((LX + 1.9, 1.25, 3.3)), V((LX - 0.3, 2.55, -2.2)), 44),
    'shoulder': (V((LX - 2.6, 3.4, -2.6)), V((LX + 0.25, 0.9, 4.5)), 44),  # beside Mama, high: the knight + the party far away
    'lift': (V((LX + 4.2, 2.3, 1.2)), V((LX - 0.2, 2.6, -2.0)), 48),
    'land': (V((LX + 2.9, 1.8, -2.4)), V((LX - 0.1, 1.0, -7.2)), 44),
}
CAMKEYS = [(RT(_t), _k) for _t, _k in [  # (t, key) the camera glides between consecutive keys (smooth step); 'open' = cam_open
    (0.0, 'open'), (4.35, 'open'), (5.2, 'over'), (9.6, 'over'), (11.9, 'soup'), (12.9, 'soup'), (14.4, 'deep'), (18.3, 'deep'), (19.0, 'side'), (22.95, 'side'),
    (23.9, 'face'), (24.8, 'face'), (25.75, 'reveal'), (26.9, 'reveal'), (27.6, 'mama'), (32.4, 'mama'), (33.2, 'shoulder'), (35.4, 'shoulder'),
    (36.2, 'lift'), (40.2, 'lift'), (41.1, 'land'), (42.2, 'land'), (43.3, 'loop')]]
def cam_key(nm, t):
    if nm == 'open': return cam_open(t)
    if nm == 'loop': return cam_open(t - DUR)
    p, g, f = CK[nm]; d = V((0.04 * math.sin(t * 0.5), 0.03 * math.sin(t * 0.7), 0.04 * math.cos(t * 0.45)))
    if nm == 'side': p = p + V((0.5 * ss(t, RT(19.0), RT(23.0)), 0, 0))            # slow push-in on the nose-to-nose
    if nm == 'mama': p = p + V((-0.25 * seg01(t, RT(27.6), RT(32.4)), 0.1 * seg01(t, RT(27.6), RT(32.4)), -0.3 * seg01(t, RT(27.6), RT(32.4))))
    if nm == 'lift': g = g + V((0, 0.5 * ss(t, T_LIFT[0], T_LIFT[1]), 0))
    if nm == 'deep': g = lerp3(g, V((LX - 0.3, 1.35, -3.0)), ss(t, RT(17.3), RT(18.2)))
    return p + d, g, f
def cam_shot(t):
    if t >= CAMKEYS[-1][0]: return cam_key('loop', t)
    for (ta, a), (tb, b) in zip(CAMKEYS, CAMKEYS[1:]):
        if ta <= t < tb:
            if a == b: return cam_key(a, t)
            w = ss(t, ta, tb); pa, ga, fa = cam_key(a, t); pb, gb, fb = cam_key(b, t)
            if a == 'lift' and b == 'land': w = sm(w)                    # the toss: a fast follow (the story's own whip)
            return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_key('open', t)

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def world_layers(t, cam=None):
    L = list(E.meadow_environment(t, door=0.0, scare_t=T_SHADOW + 0.15))
    if cam is not None:                                                   # no butterfly right at the lens
        L[-2] = [f for f in L[-2] if f and np.linalg.norm(V(f['p'], float).mean(0) - cam) > 4.0]
    L += knight_layers(t)
    L += gorm_layers(t)
    L += mama_layers(t)
    L += party_layers(t)
    if mama_visible(t) and m_track(t)[2] != 'hidden':
        k = ss(t, T_RISE[0], T_RISE[1] + 0.4)
        L.append(E.mama_shadow(mama_cache(t)[0], k))
    for t0, p in ((T_SKID[0], G_LINE + V((0, 0.05, -0.2))), (T_ROLL[0], K_LAND1)):
        if t0 <= t < t0 + 0.8: L.append(fx.puff(t, t0, tuple(p), life=0.7, n=10, r=0.6, col=(176, 156, 118), seed=3))
    if T_LAND <= t < T_LAND + 0.8: L.append(fx.puff(t, T_LAND, tuple(K_LAND2), life=0.7, n=12, r=0.7, col=(176, 156, 118), seed=5))
    if T_FREEZE <= t < T_FREEZE + 0.6: L.append(fx.puff(t, T_FREEZE, tuple(G_LINE + V((0, 0.05, 0.25))), life=0.5, n=6, r=0.3, col=(200, 190, 150), seed=4))
    if T_REFILL <= t < T_REFILL + 1.2: L.append(fx.heal(t, T_REFILL, tuple(V(gorm_cache(t)[0]['_nose']) + V((0, 0.1, 0))), life=1.1, n=10, r=0.35))
    if T_BONK <= t < T_BONK + 0.5: L.append(fx.sparks(t, T_BONK, tuple(V(gorm_cache(T_BONK)[0]['_nose']) + V((0, 0, 0.1))), life=0.4, n=10, r=0.35, seed=8))
    return [l for l in L if l]
def shade_k(t): return 0.42 * ss(t, T_SHADOW, T_SHADOW + 0.5) * (1 - ss(t, RT(26.2), RT(27.4)))   # Mama's shadow over the knight
def lights_for(t):
    (sp, sc, si), *rest = E.MEADOW_LIGHTS
    return [(sp, sc, si * (1 - shade_k(t)))] + list(rest)
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    if os.environ.get('TESTCAM'):
        c_ = [float(x) for x in os.environ['TESTCAM'].split(',')]; pos, tgt, fov = V(c_[:3]), V(c_[3:6]), c_[6]
    cam = Camera.look(tuple(pos), tuple(tgt))
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t, V(pos, float)), lights_for(t), fov=fov, fog_start=30, fog_end=90, ambient=E.AMBIENT * (1 - 0.5 * shade_k(t)), return_z=True)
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
TX = dict(q=('WHY DO ENEMIES', 'GIVE UP', 'CHASING YOU?'), hp='HP', gorm='GORM')
for _s in [*TX['q'], TX['hp'], TX['gorm'], '0123456789']: font.check(_s)
WHT = (246, 242, 230); GOLD = (255, 214, 90); RED = (232, 52, 46); GREEN = (110, 236, 120)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def question(d, t):
    a, b = T0['00'] - 0.05, tend('00') + 0.25
    if not (0 <= t < b): return
    k = pop(t, a) if t > a else 1.0; y = 640 - 3 * 50
    for s, c, col in zip(TX['q'], (12, 14, 13), (WHT, WHT, GOLD)):
        c = min(c, int(1020 / (len(s) * 6 - 1))); c = max(4, int(round(c * (0.6 + 0.4 * k)))); ctext(d, s, y, c, col, o=7); y += 8 * c + 30
def hp_hud(d, t):
    if not (t < T_LIFT[0] or t >= T_GETUP[0]): return                     # (hidden while he dangles / flies)
    x0, y0 = 46, 150; sc_ = 7; on = (int(t * 3.2) % 2 == 0)
    d.rectangle([x0 - 12, y0 - 12, x0 + 300, y0 + 100], fill=(18, 16, 26))
    ctext(d, TX['hp'], y0 + 6, sc_, WHT, o=3, x=x0)
    ctext(d, '1', y0 + 6, sc_, RED if on else (150, 40, 36), o=4, x=x0 + tw(TX['hp'], sc_) + 30)
    d.rectangle([x0, y0 + 68, x0 + 240, y0 + 86], fill=(60, 52, 60)); d.rectangle([x0, y0 + 68, x0 + 8, y0 + 86], fill=RED if on else (150, 40, 36))
def proj(cf, p):
    R_, vi = cf; q = R_.project(tuple(p), vi)
    return None if q is None else (q[0] * S, q[1] * S)
def gorm_hp(t):
    v = 100
    for t0, a, b in HP_GORM:
        if t >= t0: v = round(lerp(a, b, ss(t, t0, t0 + 0.35)))
    return v
def gorm_bar(d, t, cf):
    if not (T_BONK - 0.05 <= t < T_REFILL + 1.1): return
    k = pop(t, T_BONK - 0.05, 0.12) * (1 - seg01(t, T_REFILL + 0.8, T_REFILL + 1.1))
    if k <= 0: return
    P = gorm_cache(t)[0]; hp_ = proj(cf, V(P['_head']) + V((0, 0.55, 0)))
    if hp_ is None: return
    v = gorm_hp(t); wd = 300; x = int(min(max(hp_[0] - wd / 2, 20), 1060 - wd)); y = int(min(max(hp_[1] - 60, 260), 1300))
    flash = win(t, T_BONK, T_BONK + 0.5, 0.06) + win(t, T_REFILL, T_REFILL + 0.6, 0.08)
    d.rectangle([x - 8, y - 46, x + wd + 8, y + 30], fill=(18, 16, 26))
    ctext(d, TX['gorm'], y - 40, 4, WHT, o=2, x=x)
    ctext(d, str(v), y - 40, 4, GREEN if t >= T_REFILL else (RED if flash > 0.2 else WHT), o=2, x=x + wd - tw(str(v), 4))
    d.rectangle([x, y, x + wd, y + 20], fill=(60, 52, 60)); d.rectangle([x, y, x + int(wd * v / 100), y + 20], fill=(218, 60, 50) if t < T_REFILL else GREEN)
def overlays(d, t, cf):
    question(d, t); hp_hud(d, t); gorm_bar(d, t, cf)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'K': (244, 240, 58), 'G': (255, 168, 70), 'M': (255, 170, 205)},
                    sub_y=0.64, hil={'LINE', 'CLOSE', 'WORSE', 'MAMA', 'FRIENDS', 'SIDE', 'WHO', 'WINNING', 'MAGIC', 'CURSE'})
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t, cf); arr = np.asarray(im).astype(np.float32)
    if T_BONK <= t < T_BONK + 0.3: arr = fx.shake(arr, t, T_BONK, 0.25, 10)
    if T_LAND <= t < T_LAND + 0.3: arr = fx.shake(arr, t, T_LAND, 0.25, 10)
    for ts_ in (T_RISE[1] - 0.1, T_RISE[1] + 0.45):                        # Mama's two heavy steps
        if ts_ <= t < ts_ + 0.25: arr = fx.shake(arr, t, ts_, 0.22, 7)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

_SB = [int(round(RT(x) * FPS)) for x in (9.6, 17.9, 26.9, 35.4)]
SEQS = [('s1', 0, _SB[0]), ('s2', _SB[0], _SB[1]), ('s3', _SB[1], _SB[2]), ('s4', _SB[2], _SB[3]), ('s5', _SB[3], N)]
def scene(t):
    nm = 's1'
    for n_, a, b in SEQS:
        if a / FPS <= t: nm = n_
    return nm

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = [0.0, 1.5, 3.0, 4.2, 4.9, 6.0, 8.5, 11.0, 12.6, 13.8, 15.5, 16.6, 17.6, 18.9, 20.5, 23.2, 24.0, 24.7, 25.6, 26.8,
                            28.5, 31.3, 33.9, 35.0, 36.4, 37.5, 39.5, 40.8, 41.6, 42.7, 43.6, 43.95]; ts = [round(RT(x), 2) for x in ts]
    elif TEST == 'loop': ts = [round(DUR - 0.5, 2), round(DUR - 0.05, 2), 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_gorm.png')); print('test written', DUR, round(DUR / SPEED, 2)); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=n_, t0=a / FPS, t1=b / FPS, action=n_) for n_, a, b in SEQS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])
def world(t, cam=None, fov=None): return world_layers(t), None

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def cues():
    return [('chase', 0.0, T_FREEZE), ('record_stop', T_FREEZE, T_FREEZE + 0.47), ('sulk', T0['02'], T_SULK[1]), ('curiosity', T_SULK[1], T_TAUNT[0]),
            ('taunt', T_TAUNT[0], T_SKID[1]), ('tension', T_BONK, T_SHADOW), ('mama', RT(25.8), T_TOSS[0]), ('toss', T_TOSS[0], T_LAND),
            ('reprise', T_LAND, DUR)]
def sfx_cues():
    import examples.gorm_sfx as GS
    C = GS.Cue; c = []
    for i, ts in enumerate(np.arange(0.18, T_FREEZE, 0.42)): c.append(C('gorm_step_a' if i % 2 else 'gorm_step_b', ts, .24, .12 if i % 2 else -.12))
    for i, ts in enumerate(np.arange(T_RUN + 0.1, DUR, 0.42)): c.append(C('gorm_step_a' if i % 2 else 'gorm_step_b', ts, .22, .12 if i % 2 else -.12))
    for i, ts in enumerate(np.arange(T_SULK[0] + 0.2, T_SULK[1], 0.55)): c.append(C('gorm_step_a' if i % 2 else 'gorm_step_b', ts, .09, .1))
    for i, ts in enumerate(np.arange(T_CHARGE[0] + 0.1, T_SKID[0], 0.27)): c.append(C('gorm_step_a' if i % 2 else 'gorm_step_b', ts, .26 + 0.02 * i, -.1 if i % 2 else .1))
    for i, ts in enumerate(np.arange(T_GRUN[0] + 0.1, T_GRUN[1], 0.3)): c.append(C('gorm_step_a' if i % 2 else 'gorm_step_b', ts, .2, .1))
    for i, ts in enumerate(list(np.arange(RT(40.45), T_RUN, 0.3))): c.append(C('gorm_step_b', ts, .1, -.05))            # pawing
    c += [C('mama_step', T_RISE[1] - 0.1, .4, -.15), C('mama_step', T_RISE[1] + 0.45, .44, .12)]
    for i, ts in enumerate(np.arange(T_RISE[1] + 1.0, T_MWALK[1], 0.55)): c.append(C('mama_step', ts, .3, .1 if i % 2 else -.1))
    for i, ts in enumerate(np.arange(T_MEXIT[0] + 0.2, DUR - 0.3, 0.6)): c.append(C('mama_step', ts, .12, -.25))
    c += [C('skid_dust', T_FREEZE - 0.05, .27, .1), C('body_thump', T_ROLL[0], .25, .05), C('slurp', T_BOWL + 0.35, .32, -.1),
          C('slurp', RT(14.25), .2, -.1), C('slurp', RT(15.95), .28, -.1), C('taunt_raspberry', T_TAUNT[0] + 0.15, .31, .15),
          C('skid_dust', T_SKID[0], .37, -.1), C('nose_bonk', T_BONK, .47, .04), C('birds_flutter', T_SHADOW + 0.15, .21, -.16),
          C('sword_grass', T_SWORD + 0.33, .35, .14), C('shield_thud', T_SHIELD + 0.38, .42, .18), C('kiss_mwah', T_REFILL - 0.1, .31, .02),
          C('kiss_sparkle', T_REFILL, .21, .11), C('collar_grab', T_LIFT[0], .31, .1), C('toss_whoosh', T_TOSS[0] + 0.1, .36, -.02),
          C('body_thump', T_LAND, .44, .13), C('return_sword_clank', T_SW_LAND, .33, .11), C('return_shield_clank', T_SH_LAND, .33, -.12)]
    return [x for x in c if 0 <= x.time < DUR]
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.gorm_music as GM
    import examples.gorm_sfx as GS
    s = Sound(DUR, loop=False, seed=78); sr = s.sr; n = s.n; t = s.t
    FX = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def T_(d): return s.T(d)
    def thud(t0, f=60, v=0.1, d=0.3): tt = T_(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def clink(t0, v=0.02, seed=0, f=2600):
        tt = T_(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        put(FX, x + sfx.bandpass(r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5, 1500, 6000), t0, v)
    # the knight's feet + armour on the runs
    for i, ts in enumerate(list(np.arange(0.1, T_DIVE[0], 0.3)) + list(np.arange(T_RUN + 0.05, DUR, 0.3)) + list(np.arange(RT(11.95), T_POKE[0], 0.38))):
        thud(ts, 70, 0.045, 0.18); clink(ts + 0.01, 0.016, 100 + i)
    put(FX, sfx.whoosh(0.4, 400, 1800, 600), T_DIVE[0], 0.05)                                        # the dive
    for k_ in range(5): clink(T_POKE[0] + 0.4 + 0.42 * k_, 0.012, 610 + k_, 3300)                      # the sword tip swishing the air
    put(FX, sfx.whoosh(0.3, 600, 2000, 601), T_SWING[0], 0.06)                                        # the club over his head
    # meadow: wind + birds (they go quiet in Mama's shadow)
    wind = sfx.bandpass(np.random.default_rng(701).normal(0, 1, n), 150, 900) * (0.78 + 0.22 * np.sin(t * 0.7)); FX += wind * 0.05                       # v2: audible meadow air, the new pauses must never be dead silent
    for k_, tb in enumerate(np.arange(0.9, DUR, 1.43)):
        if T_SHADOW - 0.2 < tb < RT(27.5): continue
        f0 = 2600 + 500 * ((k_ * 7) % 5)
        for j in range(2 + k_ % 2):
            tt = T_(0.09); put(FX, np.sin(2 * np.pi * (f0 + 900 * tt / 0.09) * tt) * np.sin(np.pi * tt / 0.09), tb + 0.13 * j, 0.01)
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    st_ = GS.mix(sfx_cues(), DUR); cf = (st_['foley'] + st_['gags']).astype(float)
    cf = cf[:n] if len(cf) >= n else np.vstack([cf, np.zeros((n - len(cf), 2))])
    sc_ = GM.score(cues(), DUR, sr); mus = (sc_['music'] + sc_['stings']).astype(float)
    mus = mus[:n] if len(mus) >= n else np.vstack([mus, np.zeros((n - len(mus), 2))])
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'gorm', f'{k_}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_)
        act = np.abs(a_) > 0.02 * np.abs(a_).max(); g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -12.0, 0.04, 0.3)
    fxx = FX * (0.55 + 0.45 * gd)
    mg = 0.13 + 0.27 * np.clip((gd - 0.25) / 0.75, 0, 1) ** 2
    cg = 0.3 + 0.7 * gd
    L = fxx + mus[:, 0] * mg + cf[:, 0] * cg; R_ = np.roll(fxx, 200) + mus[:, 1] * mg + cf[:, 1] * cg
    xd = duck_envelope(n, sr, [w for (k_, _), w in zip(LINES, wins) if k_ in ('00', '01', '13', '14')], -8.0, 0.04, 0.3)   # the lines over the chase
    L = L * xd; R_ = R_ * xd
    pk0 = max(np.abs(L).max(), 1e-6); gv = pk0 * 1.1 / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, SCR['spk'][k_], 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.08, length=0.9, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'gorm.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'gorm')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
