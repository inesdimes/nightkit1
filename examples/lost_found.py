"""WHY DO GAMES HIDE LOOT BEHIND WATERFALLS? - "Lost and Found" (Insert Disc 2, 3 Dec 2026), Waterfall v2. nightkit HD, 9:16, x1.2 master.
Brief: briefs/waterfall_lost_found.md (story Claude + Enes). Assets/sets/score: examples/lostfound_assets.py, lostfound_environment.py,
lostfound_music.py (Codex). Voice: tools/tts/lof.py (narrator = Betul clone, knight = Enes clone; Enes will replace the screams).
A vain, clumsy knight kills a boss, wins a LV 99 sword, drops it in the river showing off, chases it over the falls, belly-flops,
follows it behind the curtain: the secret area is everything anyone ever dropped - mostly his. Loop: he drops it again.
Three coordinate spaces: 'upper' (river above the falls, +Z upriver), 'basin' (pool below), 'cave' (behind the curtain).
Build seconds below (master x1.2). Silent picture: SILENT=1 (no audio track).
Stills: TEST=seq python examples/lost_found.py -> test_lf2.png"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, cta
import lostfound_assets as LA
import lostfound_environment as LE
import quest_egg_assets as QE
import quest_egg as QEG
import boss_wanted as BW

W, H, S = 270, 480, 4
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
def yright(yaw): return V((math.cos(yaw), 0.0, -math.sin(yaw)))
def arc(p0, p1, h, u): return lerp3(p0, p1, u) + V((0, 4 * h * u * (1 - u), 0))
def frame_y(d, hint=(0, 0, 1)):
    y = nz(d); x = np.cross(V(hint, float), y)
    if np.linalg.norm(x) < 1e-6: x = np.cross(V((1.0, 0, 0)), y)
    x = nz(x); z = np.cross(x, y); return np.column_stack((x, y, z))
def poly(pts, t):
    """position along a polyline [(t, p), ...] with smooth segments"""
    if t <= pts[0][0]: return V(pts[0][1], float)
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        if t < b: return lerp3(pa, pb, sm((t - a) / (b - a)))
    return V(pts[-1][1], float)
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'lof', 'script.json'), encoding='utf-8'))

# =====================================================================================================================
#                                                      TIMELINE (build seconds)
# =====================================================================================================================
def _lines():
    order = [('00', 0.12), ('01', 2.95), ('02', 5.75), ('03', 8.7), ('04', 12.15), ('05', 14.7), ('06', 18.25), ('07', 21.55),
             ('08', 25.45), ('09', 28.05), ('10', 30.55), ('11', 33.65), ('12', 35.0), ('13', 38.15), ('15', None),
             ('18', None), ('16', None)]
    GAP = {'15': 1.25, '18': 2.55, '16': 0.3}                                     # ending A (Enes 3 Dec): the choice, then he keeps the stick                                       # take the sword / wordless beat / back to the log
    out = {}; prev_end = -1
    for k, t0 in order:
        t0 = prev_end + GAP[k] if t0 is None else max(t0, prev_end + 0.12); out[k] = round(t0, 3); prev_end = t0 + SCR['dur'][k]
    return out
T0 = _lines(); KEYS = sorted(T0); LINES = [(k, T0[k]) for k in KEYS]
def tend(k): return T0[k] + SCR['dur'][k]
def wt(k, word, n=0):
    hits = [a for a, b, w in SCR.get('words', {}).get(k, []) if word.lower() in w.lower()]
    return T0[k] + hits[min(n, len(hits) - 1)] if hits else 0.5 * (T0[k] + tend(k))
T_HIT = 0.45                                   # the final blow
T_SHATTER = T_HIT + 0.05
T_BEAM = (0.95, 2.75)                          # loot beam, the sword floats down in it
T_TOSS = 1.75                                  # old sword over the shoulder (into the river)
T_GRAB = 2.35; T_RAISE = (2.4, 2.85)
T_LOG = (5.9, 8.4)                             # walks onto the log
T_SPIN = (wt('03', 'ha') - 0.15, tend('03') + 0.05)
T_SLIP = tend('03') + 0.02; T_SPLASH = T_SLIP + 0.42
T_LOST = (T_SPLASH + 0.05, T0['05'] - 0.05)
T_LEAP_OFF = tend('05') - 1.2                  # jumps off the log to the bank
T_DIVE = tend('06') + 0.15; T_UP = T_DIVE + 0.75
T_LIP_ARRIVE = T0['08'] - 0.35
T_OVER = T_LIP_ARRIVE - 0.25                   # the sword goes over the edge
T_AWAY = (tend('08') + 0.05, tend('08') + 0.85)
T_BACK = (tend('09') - 0.2, tend('09') + 0.35)
T_JUMP = tend('09') + 0.4
T_FLOP = T_JUMP + 2.0
T_HEAD_UP = T_FLOP + 1.0
T_SWIM = (tend('11') + 0.1, T0['12'] + 2.6)
T_CURTAIN = T0['12'] + 2.75
T_CAVE = T_CURTAIN + 0.2
T_SECRET = T_CAVE + 0.2
T_DANCE = (tend('13') + 0.05, tend('13') + 0.05)                               # (monkey dance removed, Enes 3 Dec)
T_TAKE = (tend('13') + 0.15, tend('13') + 0.9)
T_PICK = {'shield': wt('15', 'shield') - 0.35, 'helmet': wt('15', 'helmet') - 0.3, 'stick': wt('15', 'stick') - 0.45}
T_WORDLESS = (tend('15') + 0.05, tend('15') + 1.45)            # looks at the LV 99 sword ... at the stick ...
T_PUTBACK = (T_WORDLESS[1], T_WORDLESS[1] + 0.8)               # ... lays the LV 99 back on top of the heap
T_HUG = (T_PUTBACK[1] - 0.1, T_PUTBACK[1] + 0.4)               # hugs the stick: "Never letting you go again."
T_LEAVE = tend('18') + 0.15                                    # turns and walks off with the stick on his shoulder
T_TAIL = tend('16') + 0.2                       # cut to the boss clearing: he charges the boss and leaps ... = frame 0 (seamless loop)
TAIL = 2.4                                      # tail length; it is rendered as t - DUR (negative time before frame 0)
T_LOOPSHOT = T_TAIL
T_RAISE2 = (1e9, 1e9); T_SPIN2 = (1e9, 1e9)
DUR = round(T_TAIL + TAIL, 3); N = int(round(DUR * FPS))
T_LIKE = T_TAKE[1] - 0.2
CUTS = [('boss', 0.0), ('glory', 2.85), ('log', 5.75), ('drift', T_LOST[1] + 0.05), ('chase', T0['06'] - 0.1), ('edge', T_LIP_ARRIVE - 0.45),
        ('flop', T_FLOP), ('vortex', T0['12'] - 0.2), ('cave', T_CAVE), ('pile', T0['15'] - 0.15),
        ('tail', T_TAIL)]
_CT = dict(CUTS)
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(_CT['drift'])), ('s2', fr(_CT['drift']), fr(_CT['flop'])), ('s3', fr(_CT['flop']), fr(_CT['cave'])),
        ('s4', fr(_CT['cave']), fr(_CT['pile'])), ('s5', fr(_CT['pile']), N)]
_CN = [n for n, _ in CUTS]
def scene(t):
    if t < 0: return 'boss'
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def space(t):
    sc = scene(t)
    return 'basin' if sc in ('flop', 'vortex') else ('cave' if sc in ('cave', 'pile') else 'upper')

# =====================================================================================================================
#                                                      PLACES
# =====================================================================================================================
KF = V(LE.KNIGHT_FIGHT_SPOT); BS = V(LE.BOSS_SPOT)
LOG_E = V((3.0, 0.68, 21.25)); LOG_W = V((-3.0, 0.68, 21.25))
LOG_MID = V((0.45, 0.68, 21.25))
BANK = [V(p) for p in LE.BANK_PATH]
LIP = V(LE.LIP_EDGE); JUMPF = V(LE.JUMP_FROM); DIVE = V(LE.DIVE_SPOT)
AWAY = LIP + V((0.15, 0.0, 1.25))
RP = [V(p) for p in LE.RIVER_PATH]
def river_point(s):
    """point at distance s (m) along RIVER_PATH"""
    acc = 0.0
    for a, b in zip(RP, RP[1:]):
        L = np.linalg.norm(b - a)
        if s <= acc + L: return lerp3(a, b, (s - acc) / L)
        acc += L
    return RP[-1] + nz(RP[-1] - RP[-2]) * (s - acc)
RIVER_LEN = sum(np.linalg.norm(b - a) for a, b in zip(RP, RP[1:]))
def lip_s():
    best = (1e9, 0.0); acc = 0.0
    for a, b in zip(RP, RP[1:]):
        L = np.linalg.norm(b - a)
        for u in np.linspace(0, 1, 20):
            p = lerp3(a, b, u); d = abs(p[2] - LIP[2])
            if d < best[0]: best = (d, acc + u * L)
        acc += L
    return best[1]
S_LIP = lip_s()
# basin + cave
POOL_Y = LE.POOL_Y; IMPACT = V(LE.POOL_IMPACT); VORTEX = [V(p) for p in LE.VORTEX_PATH]
CAVE_ENTRY = V(LE.CAVE_ENTRY); PILE_TOP = V(LE.PILE_TOP); PICKS = {k: V(v) for k, v in LE.PILE_PICKS.items()}
K_PILE = V((0.05, 0.0, -1.05))                 # where he stands at the pile
DIVE_TO = V(LE.DIVE_SPOT) + V((-0.55, -0.38, -0.35))          # belly in the shallows, arms at the passing sword
DIVE_FROM = DIVE_TO + V((1.45, 0.38, 1.05))                      # the bank rock he launches from

# =====================================================================================================================
#                                                      THE SWORDS
# =====================================================================================================================
def legend_state(t):
    """(space, grip point, rotation, glow) of the LV 99 sword; grip None -> drawn in the knight's hand"""
    if t < T_GRAB:                                                                   # floating down the loot beam
        u = seg01(t, T_BEAM[0], T_GRAB); p = BS + V((0, lerp(2.4, 1.15, sm(u)) + 0.05 * math.sin(t * 3), 0))
        return ('upper', p, hd.Ry(t * 2.2) @ hd.Rz(0.05), 0.8) if t >= T_BEAM[0] else None
    if t < T_SLIP: return ('upper', None, None, 1.0 if t < T_RAISE[1] + 1.2 else 0.5)
    if t < T_SPLASH:                                                                 # flies out of his hand into the river
        u = seg01(t, T_SLIP, T_SPLASH); p0 = HAND_AT_SLIP[0]; p1 = river_point(0.0) + V((0, 0.05, 0))
        return ('upper', arc(p0, p1, 0.6, u), hd.Rx(9 * u) @ hd.Rz(4 * u), 0.6)
    if space(t) == 'upper' and t < T_OVER + 0.9:
        s = river_s(t)
        if s < S_LIP:
            p = river_point(s) + V((0, 0.06 + 0.03 * math.sin(t * 5), 0)); d = nz(river_point(s + 0.1) - river_point(s))
            R = frame_y(d) @ hd.Ry(1.2 * t) if False else frame_y(V((d[2], 0.15, -d[0]))) @ hd.Ry(0.6 * math.sin(t * 2))
            return ('upper', p, R, 0.35)
        u = seg01(t, T_OVER, T_OVER + 0.9); p = river_point(S_LIP) + V((0, -6.8 * u * u, -1.2 * u))
        return ('upper', p, hd.Rx(6 * u), 0.35)
    if space(t) == 'basin':
        if t > T_CURTAIN - 0.6: return None
        u = seg01(t, T_FLOP - 0.3, T_CURTAIN - 0.6); k = u * (len(VORTEX) - 1); i = min(len(VORTEX) - 2, int(k))
        p = lerp3(VORTEX[i], VORTEX[i + 1], k - i) + V((0, 0.03, 0))
        return ('basin', p, hd.Ry(t * 4.0) @ hd.Rx(PI / 2) @ hd.Rz(0.1), 0.4)       # flat, spinning on the water
    if space(t) == 'cave':
        if t < T_TAKE[0] + 0.35 or t >= T_PUTBACK[1] - 0.05: return ('cave', PILE_TOP + V((0, 0.05, 0)), hd.Rz(1.25) @ hd.Ry(0.3), 0.6)
        return ('cave', None, None, 0.5)
    return ('upper', None, None, 1.0)
# river distance of the floating sword (it lingers in eddies so the chase can catch up: dive at DIVE, over the lip at T_OVER)
S_DIVE = None
def _s_dive():
    best = (1e9, 0.0); acc = 0.0
    for a, b in zip(RP, RP[1:]):
        L = np.linalg.norm(b - a)
        for u in np.linspace(0, 1, 30):
            p = lerp3(a, b, u); d = np.linalg.norm((p - DIVE)[[0, 2]])
            if d < best[0]: best = (d, acc + u * L)
        acc += L
    return best[1]
S_DIVE = _s_dive()
def river_s(t):
    return float(np.interp(t, [T_SPLASH, T0['06'], T_DIVE, T_DIVE + 0.3, T_OVER], [0.0, S_DIVE * 0.45, S_DIVE - 0.15, S_DIVE + 0.9, S_LIP]))
def old_sword_state(t):
    """the knight's plain sword: in his hand, then tossed over his shoulder into the river"""
    if t < T_TOSS: return None
    u = seg01(t, T_TOSS, T_TOSS + 0.75)
    if u >= 1: return None
    p0 = HAND_AT_TOSS[0]; p1 = V((1.4, 0.05, 20.0))
    return arc(p0, p1, 1.4, u), hd.Rx(10 * u) @ hd.Rz(3 * u)

# =====================================================================================================================
#                                                      THE BOSS
# =====================================================================================================================
BYAW = ang_to(BS, KF)
def boss_layer(t):
    if t >= T_SHATTER + 0.7: return []
    st = win(t, -1, T_HIT + 0.5, 0.2)
    rr = ss(t, -TAIL, -0.8) if t < 0.3 else 1.0
    P = dict(base=tuple(BS), yaw=BYAW, eyes='wide' if t > T_HIT else 'half', mouth='o' if (t > T_HIT or -1.4 < t < -0.6) else 'grit', brow=-0.6,
             lean=-0.25 * ss(t, T_HIT, T_HIT + 0.1), cape_sway=0.12 * math.sin(t * 1.1), head=(0.0, 0.25 * ss(t, T_HIT, T_HIT + 0.1), 0.0),
             rh=tuple(lerp3((0.35, 1.0, 0.3), (0.35, 1.5, 0.5), rr)), lh=tuple(lerp3((-0.4, 1.0, 0.3), (-0.4, 1.45, 0.4), rr)), rgrip=0.9, lgrip=0.9)
    q = BW.boss(P)
    return LA.boss_shatter(q, t, T_SHATTER, tuple(BS + V((0, 1.3, 0))))

# =====================================================================================================================
#                                                      KNIGHT
# =====================================================================================================================
def k_track(t):
    """(space, base, yaw, mode, phase)"""
    sc = scene(t)
    if t < 0:                                                                       # the tail: charge across the clearing, leap (frame 0 continues it)
        d = nz(KF - BS); start = KF + d * 3.2; launch = KF + d * 0.9
        if t < -0.62:
            u = seg01(t, -TAIL, -0.62); return 'upper', lerp3(start, launch, u), ang_to(KF, BS), 'run', 0.0
        u = seg01(t, -0.62, 0.0); y0 = 0.6 * (1 - ss(0.0, -0.2, T_HIT))
        b = lerp3(launch, KF, u) + V((0, 0.95 * math.sin(PI * min(1.0, u * 0.78)) * (1 - u) + y0 * u, 0))
        return 'upper', b, ang_to(KF, BS), 'jump', 0.0
    if sc in ('boss', 'glory'):
        y = 0.6 * (1 - ss(t, -0.2, T_HIT)) if t < T_HIT else 0.0                    # coming down from the jump
        b = lerp3(KF, BS + nz(KF - BS) * 1.05, ss(t, T_HIT + 0.9, T_GRAB - 0.15)) + V((0, y, 0))
        yaw = ang_to(KF, BS)
        mode = 'walk' if T_HIT + 0.9 < t < T_GRAB - 0.15 else 'stand'
        return 'upper', b, yaw, mode, (t - T_HIT) * 7
    if sc in ('log', 'drift') and t < T_LEAP_OFF:
        start = BS + nz(KF - BS) * 1.05
        pts = [(T_LOG[0] - 0.2, start), (T_LOG[0] + 0.7, LOG_E + V((0.25, -0.44, 0.4))), (T_LOG[0] + 1.0, LOG_E + V((-0.1, 0, 0))), (T_LOG[1], LOG_MID)]
        b = poly(pts, t); mode = 'walk' if T_LOG[0] - 0.2 < t < T_LOG[1] else 'stand'
        yaw = ang_to(LOG_E, LOG_W) if t < T_LOG[1] + 0.3 else ang_to(LOG_MID, LOG_MID + V((-0.3, 0, -1.0)))
        if t < T_LOG[0] + 0.7: yaw = ang_to(start, LOG_E)
        if T_SPIN[0] < t < T_SPIN[1] + 0.2: yaw = yaw - 2 * PI * ss(t, *T_SPIN)
        return 'upper', b, yaw, mode, t * 6.5
    if sc in ('drift',) or (sc == 'chase' and t < T_DIVE) or (sc == 'log'):
        # leaps off the log to the east bank, runs down the bank to the dive spot
        p_land = BANK[1]
        if t < T_LEAP_OFF + 0.6:
            u = seg01(t, T_LEAP_OFF, T_LEAP_OFF + 0.6); b = arc(LOG_MID, p_land, 0.6, u)
            return 'upper', b, ang_to(LOG_MID, p_land), 'jump', 0.0
        pts = [(T_LEAP_OFF + 0.6, p_land)] + [(lerp(T_LEAP_OFF + 0.6, T_DIVE - 0.3, i / 4), BANK[1 + i]) for i in range(1, 4)] + [(T_DIVE, DIVE_FROM)]
        b = poly(pts, t) if False else _lin_path(pts, t)
        return 'upper', b, ang_to(b, b + V((0, 0, -1))) + 0.15, 'run', t * 10
    if sc == 'chase':
        dyaw = ang_to(DIVE_FROM, DIVE_TO)
        if t < T_DIVE + 0.45: u = seg01(t, T_DIVE, T_DIVE + 0.45); return 'upper', arc(DIVE_FROM, DIVE_TO, 0.45, u), dyaw, 'dive', u
        if t < T_UP + 0.7: return 'upper', DIVE_TO + V((0, 0.35 * ss(t, T_UP, T_UP + 0.7), 0)), dyaw, 'stand', 0.0
        pts = [(T_UP + 0.7, DIVE_TO + V((0, 0.35, 0))), (lerp(T_UP + 0.7, T_LIP_ARRIVE, 0.45), BANK[-2] if len(BANK) > 2 else DIVE), (T_LIP_ARRIVE, LIP)]
        return 'upper', _lin_path(pts, t), PI + 0.1, 'run', t * 10
    if sc == 'edge' and t >= T_JUMP:
        u = seg01(t, T_JUMP, T_FLOP); p1 = V((0.9, -6.5, -2.2))
        return 'upper', arc(JUMPF, p1, 0.9, u), PI, 'fall', u
    if sc == 'edge':
        if t < T_LIP_ARRIVE: return 'upper', _lin_path([(T_LIP_ARRIVE - 0.6, LIP + V((0.1, 0, 1.6))), (T_LIP_ARRIVE, LIP)], t), PI, 'run', t * 10
        if t < T_AWAY[0]: return 'upper', LIP, PI, 'stand', 0.0
        if t < T_BACK[0]: return 'upper', lerp3(LIP, AWAY, ss(t, *T_AWAY)), alerp(PI, 0.0, ss(t, T_AWAY[0], T_AWAY[0] + 0.3)), 'walk' if t < T_AWAY[1] else 'stand', t * 7
        if t < T_JUMP: return 'upper', lerp3(AWAY, JUMPF, ss(t, T_BACK[1], T_JUMP)), alerp(0.0, PI, ss(t, *T_BACK)), 'run' if t > T_BACK[1] else 'stand', t * 11
    if sc == 'fall':
        u = seg01(t, T_JUMP, T_FLOP); p1 = V((0.9, -6.5, -2.2))
        return 'upper', arc(JUMPF, p1, 0.9, u) + V((0, -0.0, 0)), PI, 'fall', u
    if sc == 'flop':
        if t < T_FLOP: u = seg01(t, T_FLOP - 0.3, T_FLOP); return 'basin', IMPACT + V((0, 1.6 * (1 - u), 0.3 * (1 - u))), PI * 0 + 0.3, 'fall', 1.0
        return 'basin', IMPACT + V((0, -0.02 + 0.03 * math.sin(t * 2), 0)), 0.3, 'float', 0.0
    if sc == 'vortex':
        u = seg01(t, *T_SWIM); k = u * (len(VORTEX) - 1); i = min(len(VORTEX) - 2, int(k)); p = lerp3(VORTEX[i], VORTEX[i + 1], k - i) + V((0.15, -0.02, 0.6))
        b = lerp3(IMPACT, p, ss(t, T_SWIM[0], T_SWIM[0] + 0.6)) + V((0, -0.07, 0)); return 'basin', b, ang_to(VORTEX[i], VORTEX[i + 1]), 'swim', t * 6
    if sc == 'cave':
        u = seg01(t, T_CAVE, T_SECRET + 0.9); b = lerp3(CAVE_ENTRY + V((0, 0, -0.9)), K_PILE + V((0, 0, 1.6)), sm(u))
        if t > T_DANCE[0]: b = K_PILE + V((0, 0, 1.6)) + V((0.25 * math.sin((t - T_DANCE[0]) * 4.0), 0.0, 0.0))
        if t > T_TAKE[0]: b = lerp3(b, K_PILE + V((-0.05, 0.42, -0.45)), ss(t, T_TAKE[0], T_TAKE[0] + 0.45))     # climbs onto the heap's foot
        yaw = PI + (0.6 * math.sin((t - T_DANCE[0]) * 5.0) * win(t, T_DANCE[0], T_DANCE[1], 0.2) if t > T_DANCE[0] else 0.0)
        yaw = alerp(yaw, PI / 2 + 0.35, ss(t, T_SECRET + 0.4, T_SECRET + 0.9) * (1 - ss(t, T_DANCE[1] - 0.2, T_TAKE[0] + 0.2)))   # turns to us: 'I'm rich!'
        return 'cave', b, yaw, 'walk' if u < 1 else 'stand', t * 6
    if sc == 'pile':
        if t < T_LEAVE: return 'cave', K_PILE + V((0, 0, -0.05)), PI + 0.05, 'stand', 0.0
        u = seg01(t, T_LEAVE + 0.4, T_TAIL + 0.6); b = lerp3(K_PILE + V((0, 0, -0.05)), K_PILE + V((0.35, 0, 1.6)), u)    # walks off with the stick
        return 'cave', b, alerp(PI + 0.05, 0.25, ss(t, T_LEAVE, T_LEAVE + 0.4)), 'walk' if u > 0 else 'stand', 0.0
    # loop: back on the log
    b = LOG_MID.copy(); yaw = ang_to(LOG_MID, LOG_MID + V((-0.3, 0, -1.0)))
    if t > T_SPIN2[0]: yaw = yaw - 2 * PI * ss(t, *T_SPIN2)
    return 'upper', b, yaw, 'stand', 0.0
def _lin_path(pts, t):
    if t <= pts[0][0]: return V(pts[0][1], float)
    for (a, pa), (b, pb) in zip(pts, pts[1:]):
        if t < b: return lerp3(pa, pb, (t - a) / (b - a))
    return V(pts[-1][1], float)

_GP = {}
def gait_phase(t, stride):
    """walk phase from the ground distance covered since this walk/run began (feet do not slide: 2*stride per half cycle)"""
    key = (round(t, 4), stride)
    if key in _GP: return _GP[key]
    m = k_track(t)[3]; d = 0.0; tt = t; prev = V(k_track(t)[1])
    for _ in range(240):
        t2 = tt - 1 / 48
        if t2 < 0: break
        tr = k_track(t2)
        if tr[3] != m or tr[0] != k_track(t)[0]: break
        b2 = V(tr[1]); d += float(np.linalg.norm((prev - b2)[[0, 2]])); prev = b2; tt = t2
    if len(_GP) > 4000: _GP.clear()
    _GP[key] = PI * d / (2 * stride); return _GP[key]
def knight_pose(t):
    sp, b, yaw, mode, ph = k_track(t); sc = scene(t); Wk = hd.Ry(yaw); fw = yfwd(yaw)
    P = dict(base=tuple(b), yaw=yaw, eyes='open', mouth='smile', brow=-0.2, lean=0.04 + 0.012 * math.sin(t * 2.7), cape_t=t,
             cape_sway=0.25 * math.sin(t * 2.0), rpalm_local=False, lpalm_local=False, rgrip=0.85, lgrip=0.4)
    if mode == 'walk': P.update(walk=gait_phase(t, 0.3), stride=0.3, lift=0.11)
    if mode == 'run': P.update(walk=gait_phase(t, 0.45), stride=0.45, lift=0.17, lean=0.2, mouth='grit', eyes='wide', brow=0.6)
    hold = None                                                                    # (hand target, blade dir) for whatever is in his right hand
    rest_r = b + Wk @ V((0.28, 0.9, 0.12)); rest_l = b + Wk @ V((-0.28, 0.9, 0.12))
    P['lh_w'] = tuple(rest_l + V((0, 0.02 * math.sin(t * 2.3), 0))); P['lpalm'] = tuple(Wk @ V((1.0, 0, 0.2)))
    if t < 0:
        over = ss(t, -0.62, -0.25)
        hand = lerp3(b + Wk @ V((0.3, 1.25, 0.45)), b + Wk @ V((0.1, 2.05, 0.15)), over)
        hold = (hand, nz(lerp3(Wk @ V((0.15, 0.6, 0.8)), Wk @ V((0.0, 0.3, -1.0)), over)))
        P['lh_w'] = tuple(lerp3(rest_l, hand + Wk @ V((-0.08, -0.05, 0)), over)); P['lpalm'] = tuple(Wk @ V((1, 0, 0)))
        P.update(mouth='grit', eyes='wide', brow=0.9, lean=0.22 if t < -0.62 else 0.25)
        if hold is not None:
            P['rh_w'] = tuple(hold[0]); P['rpalm'] = tuple(nz(np.cross(hold[1], fw))); P['_blade'] = hold[1]
        P['rpole_c'] = (1.0, -0.4, -0.3); P['lpole_c'] = (-1.0, -0.4, -0.3)
        return P
    if sc == 'boss':                                                               # overhead strike coming down from the jump
        u = ss(t, -0.2, T_HIT)
        hand = lerp3(b + Wk @ V((0.1, 2.05, 0.15)), b + Wk @ V((0.15, 1.15, 0.65)), u)
        hold = (hand, nz(lerp3(Wk @ V((0.0, 0.3, -1.0)), Wk @ V((0.0, -0.35, 1.0)), u)))
        P['lh_w'] = tuple(hand + Wk @ V((-0.08, -0.05, 0))); P['lpalm'] = tuple(Wk @ V((1, 0, 0)))
        P.update(crouch=0.12 * ss(t, T_HIT - 0.1, T_HIT + 0.1), lean=0.25, mouth='open', eyes='wide', brow=0.8)
        if t > T_HIT + 0.2:
            hold = (rest_r + Wk @ V((0.05, 0.05, 0.25)), nz(Wk @ V((0.2, 0.8, 0.6))))
        if t > T_TOSS - 0.35 and t < T_TOSS:                                        # winds up to toss the old sword over the shoulder
            u2 = ss(t, T_TOSS - 0.35, T_TOSS); hold = (lerp3(hold[0], b + Wk @ V((0.25, 1.7, -0.15)), u2), nz(Wk @ V((0.2, 0.5, -1.0))))
        if t >= T_TOSS: hold = None
        P['head'] = (0.0, 0.2 * ss(t, T_BEAM[0], T_BEAM[0] + 0.4), 0.0)
        if t > T_HIT + 0.3: P.update(mouth='smile', eyes='wide', brow=-0.4)
    if sc in ('boss', 'glory') and t >= T_GRAB - 0.25:                              # grabs the LV 99 sword, raises it to the sky
        r = ss(t, *T_RAISE)
        hand = lerp3(BS + V((0, 1.15, 0)) + nz(KF - BS) * 0.05, b + Wk @ V((0.15, 2.05, 0.2)), r)
        hold = (hand, nz(lerp3(Wk @ V((0.3, 0.6, 0.7)), V((0.05, 1.0, 0.05)), r)))
        P.update(mouth='open' if T0['01'] < t < tend('01') and int(t * 7) % 2 else 'smile', eyes='open', brow=-0.5, head=(0.0, 0.35 * r, 0.0), lean=-0.05 * r)
        P['lh_w'] = tuple(b + Wk @ V((-0.35, 1.15 + 0.3 * r, 0.25))); P['lpalm'] = tuple(Wk @ V((0.6, 0.6, 0.4)))
    if sc in ('log',) or (sc == 'drift' and t < T_LEAP_OFF):
        cradle = (b + Wk @ V((0.15, 1.2, 0.3)), nz(Wk @ V((-0.4, 0.85, 0.2))))
        hold = cradle; P['lh_w'] = tuple(b + Wk @ V((-0.05, 1.32, 0.33))); P['lpalm'] = tuple(Wk @ V((1, 0.2, 0)))      # pets the blade
        if T_SPIN[0] - 0.4 < t < T_SLIP:                                            # shows it off, then the spin
            u = ss(t, T_SPIN[0] - 0.4, T_SPIN[0]); hold = (lerp3(cradle[0], b + Wk @ V((0.45, 1.55, 0.35)), u), nz(lerp3(cradle[1], Wk @ V((0.6, 0.8, 0.2)), u)))
            P['lh_w'] = tuple(b + Wk @ V((-0.5, 1.4, 0.1))); P['mouth'] = 'open' if int(t * 8) % 2 else 'smile'
        if t >= T_SLIP:
            hold = None; P.update(eyes='wide', mouth='o', brow=0.9)
            P['rh_w'] = tuple(b + Wk @ V((0.35, 1.7, 0.5))); P['lh_w'] = tuple(b + Wk @ V((-0.35, 1.7, 0.5)))      # hands up in horror
            P['head'] = (0.0, -0.45, 0.0); P['lean'] = 0.25
        P['lf'] = (-0.13, 0.08, 0.05); P['rf'] = (0.13, 0.08, -0.05)
    if mode == 'jump': P.update(lean=0.3, crouch=0.1, eyes='wide', mouth='grit')
    if sc == 'chase' and T_DIVE <= t < T_UP + 0.7:                                   # forward belly dive, arms out at the sword ... misses
        pt = 1.45 * ss(t, T_DIVE, T_DIVE + 0.25) * (1 - ss(t, T_UP, T_UP + 0.7))
        P.update(pitch=pt, eyes='wide', mouth='o', brow=0.7); P.pop('walk', None)
        P['rh'] = (0.22, 2.05, 0.15); P['lh'] = (-0.22, 2.05, 0.15)                   # arms stretched past the head (body-local)
        P['rf'] = (0.12, 0.2, -0.15); P['lf'] = (-0.12, 0.25, -0.1)
    if sc in ('chase', 'edge') and t > T_UP: P['_weed'] = True
    if sc == 'edge':
        if T_LIP_ARRIVE <= t < T_LIP_ARRIVE + 1.0:                                  # windmills on the edge
            w = win(t, T_LIP_ARRIVE, T_LIP_ARRIVE + 1.0, 0.15); a = (t - T_LIP_ARRIVE) * 16
            P['rh_w'] = tuple(b + Wk @ V((0.55, 1.4 + 0.35 * math.sin(a), 0.15 + 0.3 * math.cos(a)))); P['lh_w'] = tuple(b + Wk @ V((-0.55, 1.4 + 0.35 * math.sin(a + 1), 0.15 + 0.3 * math.cos(a + 1))))
            P.update(lean=0.18 * w * math.sin(a * 0.5), eyes='wide', mouth='o')
        elif t < T_AWAY[0]:
            P.update(head=(0.0, -0.5, 0.0), mouth='frown', brow=0.6)
        elif t < T_BACK[0]: P.update(mouth='neutral', brow=0.3, head=(0.25 * math.sin(t * 2), 0.0, 0.0))
        else: P.update(mouth='grit', brow=0.8, eyes='wide')
    if sc == 'edge' and t >= T_JUMP:
        u = seg01(t, T_JUMP, T_FLOP)
        P.update(pitch=lerp(0.2, 1.45, ss(u, 0.0, 0.6)), eyes='wide', mouth='open', brow=0.7, crouch=0.0)
        P['rh_w'] = tuple(b + Wk @ V((0.7, 1.45, 0.1))); P['lh_w'] = tuple(b + Wk @ V((-0.7, 1.45, 0.1)))        # arms spread
    if sc == 'flop':
        P.update(pitch=PI / 2, eyes='closed' if t < T_HEAD_UP else 'half', mouth='o' if t < T_HEAD_UP else 'grit', brow=0.4)
        P['rh_w'] = tuple(b + Wk @ V((0.65, 1.3, 0.05))); P['lh_w'] = tuple(b + Wk @ V((-0.65, 1.3, 0.05)))
        if t > T_HEAD_UP: P['head'] = (0.0, 0.7 * ss(t, T_HEAD_UP, T_HEAD_UP + 0.3), 0.0)
        P['_weed'] = True
    if sc == 'vortex':                                                              # front crawl: arms windmill over the head, flutter kick
        a = (t - T_SWIM[0]) * 7.0; P.pop('walk', None)
        P.update(pitch=PI / 2 - 0.08, eyes='open', mouth='grit', brow=0.6, head=(0.35 * math.sin(a * 0.5), 0.75, 0.0), twist=0.18 * math.sin(a))
        for sd, key, ph in ((1, 'r', 0.0), (-1, 'l', PI)):
            c_ = a + ph
            P[key + 'h'] = (sd * 0.24, 1.45 + 0.62 * math.cos(c_), 0.42 * math.sin(c_))          # body-local: +Y = ahead, +Z = down into the water
            P[key + 'f'] = (sd * 0.12, 0.1, 0.12 * math.sin(a * 2.2 + ph))
        P.pop('rh_w', None); P.pop('lh_w', None)
        P['_weed'] = True
    if sc == 'cave':
        P['_weed'] = True; P.update(mouth='open', eyes='wide', brow=-0.6)
        if T_SECRET <= t < T_DANCE[0]:                                               # arms up: "I'm rich!"
            j = abs(math.sin((t - T_SECRET) * 7)); P['base'] = tuple(V(P['base']) + V((0, 0.12 * j, 0)))
            P['rh_w'] = tuple(b + Wk @ V((0.4, 2.05, 0.1))); P['lh_w'] = tuple(b + Wk @ V((-0.4, 2.05, 0.1)))
        if T_DANCE[0] <= t < T_DANCE[1]:                                             # the monkey dance: hops, hands on the head, one-foot spin
            a = (t - T_DANCE[0]); j = abs(math.sin(a * 8)); P['base'] = tuple(V(P['base']) + V((0, 0.15 * j, 0)))
            P['rh_w'] = tuple(b + Wk @ V((0.18, 1.95 + 0.1 * math.sin(a * 16), 0.05))); P['lh_w'] = tuple(b + Wk @ V((-0.4, 1.2 + 0.45 * abs(math.sin(a * 8)), 0.2)))
            P['rf'] = (0.13, 0.08 + 0.25 * abs(math.sin(a * 8)), 0.1); P['side'] = 0.12 * math.sin(a * 8); P['mouth'] = 'open' if int(a * 10) % 2 else 'o'
        if t >= T_TAKE[0]:
            g = ss(t, *T_TAKE); P['rh_w'] = tuple(lerp3(b + Wk @ V((0.3, 1.3, 0.4)), PILE_TOP + V((0, 0.1, 0)), g if t < T_TAKE[1] else 1.0))
            if t >= T_TAKE[1] - 0.1:
                hold = (b + Wk @ V((0.15, 1.3, 0.35)), nz(Wk @ V((-0.4, 0.85, 0.2)))); P['lh_w'] = tuple(b + Wk @ V((-0.05, 1.32, 0.35)))   # hugs it
                P.pop('rh_w', None)
    if sc == 'pile':
        P['_weed'] = True
        hold = (b + Wk @ V((0.3, 0.95, 0.25)), nz(Wk @ V((0.2, -0.3, 1.0))))          # the sword held low in the right hand
        reach = None
        for nm, tp in T_PICK.items():
            if tp - 0.35 <= t < tp + 0.25: reach = (nm, ss(t, tp - 0.35, tp))
        P.update(mouth='smile' if t < T_PICK['shield'] + 0.3 else ('frown' if t < T_WORDLESS[0] else 'soft'), eyes='open', brow=0.3 if t > T_PICK['helmet'] else -0.3)
        # left hand: reaches for the pick, then holds it up to look at it
        cur = held_pick(t)
        if reach is not None:
            P['lh_w'] = tuple(lerp3(b + Wk @ V((-0.3, 1.0, 0.2)), PICKS['stick' if reach[0] == 'stick' else reach[0]], reach[1])); P['lpalm'] = tuple(nz(PICKS[reach[0]] - b - V((0, 1.0, 0))))
        elif cur is not None:
            P['lh_w'] = tuple(b + Wk @ V((-0.2, 1.35, 0.45))); P['lpalm'] = tuple(Wk @ V((0.3, 0.8, -0.5)) if cur == 'stick' else Wk @ V((1, 0, 0)))
            P['head'] = (-0.25, -0.15, 0.0)
        if T_WORDLESS[0] <= t < T_PUTBACK[0]:                                       # looks at the stick (left), then at the LV 99 sword (right)
            lk = ss(t, T_WORDLESS[0] + 0.55, T_WORDLESS[0] + 0.9); P.update(mouth='soft', eyes='half', head=(lerp(-0.3, 0.35, lk), -0.3, 0.0))
            hold = (b + Wk @ V((0.3, 1.25, 0.4)), nz(Wk @ V((0.1, 0.9, 0.4))))          # the sword lifted a little to look at it
        if T_PUTBACK[0] <= t < T_PUTBACK[1]:                                         # lays it back on top of the heap
            u_ = ss(t, *T_PUTBACK); hold = (lerp3(b + Wk @ V((0.3, 1.25, 0.4)), PILE_TOP + V((0, 0.12, 0.1)), u_), nz(Wk @ V((0.2, 0.3, 1.0))))
            P.update(lean=0.2 * u_, mouth='soft')
        if t >= T_PUTBACK[1] - 0.05:
            hold = None; hg = ss(t, *T_HUG)
            P['lh_w'] = tuple(lerp3(b + Wk @ V((-0.2, 1.35, 0.45)), b + Wk @ V((-0.08, 1.38, 0.28)), hg)); P['lpalm'] = tuple(Wk @ V((0.6, 0.0, -0.8)))
            P['rh_w'] = tuple(lerp3(b + Wk @ V((0.3, 0.95, 0.2)), b + Wk @ V((0.06, 1.3, 0.3)), hg)); P['rpalm'] = tuple(Wk @ V((-0.6, 0.0, -0.8)))
            P.update(mouth='smile', eyes='closed' if T_HUG[0] + 0.3 < t < tend('18') - 0.2 else 'open', brow=-0.4, head=(0.0, -0.15, 0.2), lean=0.05)
    if sc == 'loop':
        r = ss(t, *T_RAISE2)
        hold = (lerp3(b + Wk @ V((0.15, 1.2, 0.3)), b + Wk @ V((0.15, 2.05, 0.2)), r), nz(lerp3(Wk @ V((-0.4, 0.85, 0.2)), V((0.05, 1.0, 0.05)), r)))
        P.update(head=(0.0, 0.35 * r, 0.0), mouth='smile', brow=-0.5)
        if t > T_SPIN2[0]: hold = (b + Wk @ V((0.45, 1.55, 0.35)), nz(Wk @ V((0.6, 0.8, 0.2))))
        if t > T_SPIN2[1] - 0.2: hold = None; P.update(eyes='wide', mouth='o')
        P['lf'] = (-0.13, 0.08, 0.05); P['rf'] = (0.13, 0.08, -0.05)
    if hold is not None:
        P['rh_w'] = tuple(hold[0]); P['rpalm'] = tuple(nz(np.cross(hold[1], fw)) if np.linalg.norm(np.cross(hold[1], fw)) > 0.2 else Wk @ V((-1, 0, 0)))
        P['_blade'] = hold[1]
    P['rpole_c'] = (1.0, -0.4, -0.3); P['lpole_c'] = (-1.0, -0.4, -0.3)
    return P
PICK_ORDER = ['shield', 'helmet', 'stick']
def held_pick(t):
    cur = None
    for nm in PICK_ORDER:
        if t >= T_PICK[nm]: cur = nm
    return cur
def taken(t): return tuple(nm for nm in PICK_ORDER if t >= T_PICK[nm])
_KP = {}
def knight_pose_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        P = knight_pose(t); QE.knight(P); _KP[t] = P
    return _KP[t]
def hand_grip(P): return V(P['_rwrist']) + 0.07 * V(P['_rdir'])
HAND_AT_SLIP = None; HAND_AT_TOSS = None
def _prime():
    global HAND_AT_SLIP, HAND_AT_TOSS
    P = knight_pose(T_SLIP - 1e-3); QE.knight(P); HAND_AT_SLIP = (hand_grip(P),)
    P = knight_pose(T_TOSS - 1e-3); QE.knight(P); HAND_AT_TOSS = (hand_grip(P),)
_prime()
def knight_layers(t):
    P = knight_pose_cache(t); q = [QE.knight(P), QEG.shield_back(P)]
    if P.get('_weed'): q.append(LA.helmet_weed(P, t=t))
    if '_blade' in P:
        g = hand_grip(P); R = frame_y(P['_blade'], hint=yfwd(P['yaw']))
        if (scene(t) == 'boss' or t < 0) and t < T_TOSS: q.append(LA.tutorial_stick(tuple(g), R))
        else:
            ls = legend_state(t); glow = ls[3] if ls else 0.5
            q.append(LA.legend_sword(tuple(g), R, glow=glow, t=t))
    if scene(t) == 'pile':
        cur = held_pick(t)
        if cur is not None:
            lw = V(P['_lwrist']) + 0.06 * V(P['_ldir']); Wk = hd.Ry(P['yaw'])
            if cur == 'stick':
                if t >= T_HUG[0]: q.append(LA.tutorial_stick(tuple(lw), frame_y(V((0, 1.0, 0)) * 0.7 + Wk @ V((0.25, 0, -0.35)), hint=Wk @ V((0, 0, 1.0)))))   # hugged upright to his chest
                else: q.append(LA.tutorial_stick(tuple(lw + V((0, 0.03, 0))), Wk @ hd.Rz(PI / 2 - 0.2) @ hd.Rx(0.3)))
            elif cur == 'helmet': q.append(LA.loose_helmet(tuple(lw + V((0, 0.08, 0)) + Wk @ V((0, 0, 0.06))), Wk @ hd.Ry(PI)))
            else: q.append(LA.pile_shield(tuple(lw + Wk @ V((0.0, 0.05, 0.12))), Wk @ hd.Ry(PI) @ hd.Rx(-0.2)))
    if space(t) != 'basin' and scene(t) != 'chase' or (scene(t) == 'chase' and t < T_DIVE): q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.26, y=V(P['base'])[1] + 0.005))
    return q

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
GLIDE = {'glory': (0.35, 0.9), 'log': (0.4, 1.0), 'drift': (0.3, 1.0), 'chase': (0.3, 1.0), 'edge': (0.3, 1.0), 'vortex': (0.3, 1.0), 'pile': (0.4, 1.2)}
def cam_shot(t):
    """Enes 3 Dec: no cuts - one continuous camera. Inside a place every scene change is a camera glide; the three changes of place
    (pool impact, through the curtain into the cave, out of it to the boss) hide behind a full-frame splash / water wipe."""
    if t >= 0:
        sc = scene(t); i = _CN.index(sc); tc = _CT[sc]
        if sc in GLIDE and i > 0:
            pre, post_ = GLIDE[sc]
            if t < tc + post_:
                prev = _CN[i - 1]
                pa, ga, fa = cam_raw(min(t, cut_end(prev) - 1e-3) if False else t, prev); pb, gb, fb = cam_raw(t, sc)
                w = ss(t, tc - 0.0, tc + post_)
                pos = lerp3(pa, pb, w) + V((0, 0.7 * math.sin(PI * w), 0))           # glides arc up a little ...
                kc = V(k_track(t)[1]) + V((0, 1.1, 0)); d = pos - kc
                if np.linalg.norm(d) < 1.9: pos = kc + nz(d if np.linalg.norm(d) > 1e-6 else V((0, 1.0, 0))) * 1.9   # ... and never pass through him
                return pos, lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_raw(t, scene(t) if t >= 0 else 'boss')
def cam_raw(t, sc):
    a, b_ = _CT[sc], cut_end(sc); u = ss(t, a, b_)
    kb = V(knight_pose_cache(t)['base'])
    if t < 0:
        u_ = ss(t, -TAIL, 0.0); p0, g0, f0 = cam_shot(0.0); kb_ = V(k_track(t)[1])
        g = lerp3(lerp3(kb_ + V((0.6, 1.1, 1.0)), V((4.0, 1.3, 21.8)), ss(t, -TAIL, -1.2)), g0, ss(t, -1.0, 0.0))   # on him charging in, then the frame-0 aim
        return lerp3((0.2, 1.3, 23.6), p0, u_), g, lerp(64, f0, u_)
    if sc == 'boss': return lerp3((2.25, 0.85, 23.35), (2.4, 0.9, 23.15), u), lerp3((4.15, 1.45, 21.65), (4.2, 1.4, 21.75), u), lerp(56, 52, u)    # low, side-on: both big
    if sc == 'glory':
        f = nz(BS - KF); r_ = V((f[2], 0, -f[0]))
        p = kb + f * 2.3 + r_ * 0.6 + V((0, 0.75, 0)); g = kb + V((0, 1.55, 0))
        return lerp3(p, p + V((0, -0.2, 0)) + f * -0.3, u), g + V((0, 0.25 * u, 0)), 52
    if sc == 'log':                                                                # follows him from the bank onto the log, from downstream
        x = lerp(kb[0], 0.45, 0.0) if t < T_LOG[1] else 0.45
        p = V((x - 0.9, 1.45, 18.85)); g = V((x + 0.15, 1.3, 21.2))
        return p, g, 56
    if sc == 'drift':                                                              # from the bank downstream: the sword drifts at us, he leaps off the log
        return lerp3((1.7, 1.35, 17.6), (2.2, 1.35, 16.9), u), lerp3((0.6, 0.9, 20.4), (1.8, 0.8, 18.6), ss(t, T_LEAP_OFF, b_)), 58
    if sc == 'chase':                                                              # alongside him from the river
        return kb + V((-1.9, 1.0, -1.7)), kb + V((-0.1, 0.85, 0.2)), 58
    if sc == 'edge':
        pA, gA, fA = V((2.79, 2.62, 1.91)), lerp3((0.53, -3.31, -4.64), (1.2, -1.2, -1.5), ss(t, a, T_LIP_ARRIVE + 0.3)), 66   # look down: the sword goes over
        wB = ss(t, T_LIP_ARRIVE + 0.1, T_LIP_ARRIVE + 1.0)
        if wB <= 0: return pA, gA, fA
        p = LIP + V((-0.35, 1.35, -1.9)); g = LIP + V((0.1, 1.3, 0.2))           # floating over the drop, facing him
        if t >= T_BACK[1]:                                                         # he runs at us, jumps: the lens follows him all the way down (no cut)
            P_ = V(knight_pose_cache(t)['base']); w = ss(t, T_BACK[1], T_JUMP + 0.45)
            p = lerp3(p, P_ + V((-1.1, 1.5, -2.6)), w); g = lerp3(g, P_ + V((0.0, 0.6, 0.0)), w)
        return lerp3(pA, p, wB), lerp3(gA, g, wB), lerp(fA, 58, wB)
    if sc == 'flop': return lerp3((1.9, 1.15, 6.1), (1.75, 1.05, 5.8), u), IMPACT + V((0.0, 0.35, -0.2)), 56
    if sc == 'vortex':                                                              # side-on: the crawl, the sword spinning ahead of him
        c_ = kb + V((1.45, 0.85, 0.55)); c_[2] = max(c_[2], 1.25); return c_, kb + V((-0.3, 0.3, -0.75)), 58     # never inside the spray rocks
    if sc == 'cave':
        w_ = ss(t, T_SECRET + 0.2, T_SECRET + 1.0)
        return lerp3(lerp3((1.85, 1.6, 3.4), (1.55, 1.55, 2.6), u), V((2.35, 1.45, 0.65)), w_), lerp3(lerp3((-0.1, 1.05, -0.9), (-0.05, 1.1, -1.0), u), V((-0.3, 1.2, -0.3)), w_), lerp(lerp(62, 58, u), 56, w_)   # he walks in; then side-on for 'I'm rich!' + the dance
    if sc == 'pile':
        p_ = lerp3((1.4, 1.5, -2.0), (1.25, 1.48, -1.85), ss(t, a, T_LEAVE)); g_ = lerp3((0.0, 1.25, -1.0), (-0.05, 1.22, -1.05), ss(t, a, T_LEAVE))
        w_ = ss(t, T_LEAVE, T_LEAVE + 1.4)                                         # he walks off; the lens rises to the LV 99 sword left on top of the heap
        return lerp3(p_, V((1.2, 1.9, -0.6)), w_), lerp3(g_, PILE_TOP + V((0, 0.05, 0)), w_), lerp(lerp(52, 46, ss(t, a, T_LEAVE)), 44, w_)
    p = lerp3((-0.6, 1.5, 19.2), (-0.45, 1.5, 19.5), u); return p, V((0.7, 1.4, 21.25)), 56

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def loot_beam(t):
    """thin golden light lines + rising motes around the floating sword (fx.pillar's bars read as fat planks this close)"""
    a, b = T_BEAM[0], T_GRAB + 0.4; u = seg01(t, a, b); fade = ss(t, a, a + 0.2) * (1 - ss(t, b - 0.3, b)); q = []
    for i in range(10):
        ang = i * 2 * PI / 10 + t * 1.5; r = 0.28 + 0.05 * math.sin(i * 1.7)
        p0 = BS + V((r * math.sin(ang), 0.05, r * math.cos(ang))); top = p0 + V((0, 3.2 * fade, 0))
        q += fx.rod(tuple(p0), tuple(top), 0.006 + 0.004 * (i % 2), hd.mix((255, 245, 210), (255, 214, 120), (i % 3) / 2))
    for i in range(14):
        ph = (t * 0.8 + i * 0.13) % 1.0; ang = i * 2.4
        q += fx.cube(tuple(BS + V((0.25 * math.sin(ang), 0.1 + 2.6 * ph, 0.25 * math.cos(ang)))), 0.02 * fade, (255, 236, 170))
    return q
def world_layers(t):
    sp = space(t); sc = scene(t); L = []; X = []
    if sp == 'upper':
        L += list(LE.upper_river_environment(max(t, 0.0) if t >= 0 else t + 100.0, valley=sc == 'edge'))
        if sc == 'boss':
            L.append(boss_layer(t))
            if T_BEAM[0] <= t < T_GRAB + 0.4: X.append(loot_beam(t))
            if T_HIT <= t < T_HIT + 0.4: X.append(fx.sparks(t, T_HIT, tuple(BS + V((0, 1.4, 0))), life=0.35, n=18, r=0.8, seed=4))
        os_ = old_sword_state(t)
        if os_ is not None: L.append(LA.tutorial_stick(tuple(os_[0]), os_[1]))
        if T_TOSS + 0.75 <= t < T_TOSS + 1.3: X.append(fx.puff(t, T_TOSS + 0.75, (1.4, 0.1, 20.0), life=0.5, n=8, r=0.35, col=(225, 242, 245), seed=5))
    elif sp == 'basin':
        L += list(LE.basin_environment(t))
        if T_FLOP <= t < T_FLOP + 0.8: X.append(fx.puff(t, T_FLOP, tuple(IMPACT + V((0, 0.1, 0))), life=0.8, n=18, r=1.2, col=(230, 245, 248), seed=6))
        if T_FLOP <= t < T_FLOP + 0.7: X.append(fx.shock_ring(t, T_FLOP, tuple(IMPACT + V((0, 0.02, 0))), life=0.7, r0=0.3, r1=2.2, col=(220, 240, 245)))
        if T_CURTAIN - 0.2 <= t < T_CURTAIN + 0.5: X.append(fx.puff(t, T_CURTAIN - 0.2, (0.6, 0.9, -1.0), life=0.5, n=10, r=0.5, col=(230, 245, 248), seed=7))
    else:
        L += list(LE.loot_cave_environment(t, taken=taken(t)))
        if T_SECRET <= t < T_SECRET + 0.9: X.append(fx.sparks(t, T_SECRET, tuple(PILE_TOP), life=0.8, n=20, r=1.2, hot=(255, 250, 200), cool=(255, 210, 90), gravity=0.0, seed=8))
    ls = legend_state(t)
    if ls is not None and ls[0] == sp and ls[1] is not None:
        L.append(LA.legend_sword(tuple(ls[1]), ls[2], glow=ls[3], t=t))
    if sp == 'upper' and T_SPLASH <= t < T_SPLASH + 0.6: X.append(fx.puff(t, T_SPLASH, tuple(river_point(0.0) + V((0, 0.1, 0))), life=0.55, n=10, r=0.45, col=(225, 242, 245), seed=9))
    if sp == 'upper' and T_DIVE + 0.3 <= t < T_DIVE + 0.9: X.append(fx.puff(t, T_DIVE + 0.3, tuple(DIVE + V((0, 0.1, 0))), life=0.6, n=12, r=0.6, col=(225, 242, 245), seed=10))
    L += knight_layers(t)
    L += X
    return [l for l in L if l]
def world(t, cam=None, fov=None): return world_layers(t), None
SKY_TOP = V((124, 176, 222)); SKY_LOW = V(LE.SKY)
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt)); sp = space(t)
    if sp == 'upper': lights, fog, amb, fs, fe = LE.UPPER_LIGHTS, LE.SKY, 0.66, 12, 60
    elif sp == 'basin': lights, fog, amb, fs, fe = LE.BASIN_LIGHTS, LE.SKY, 0.66, 10, 48
    else: lights, fog, amb, fs, fe = tuple((p, c, k * 0.55) for p, c, k in LE.cave_lights(t)), LE.CAVE_FOG, 0.3, 8, 22
    lights = list(lights)
    ls = legend_state(t)
    if ls is not None and ls[3] > 0.7:                                               # the sword's own glow lights his face
        P = knight_pose_cache(t); lights.append((tuple(V(P['_rwrist']) + V((0, 0.4, 0))), (200, 150, 255), 1.4 * ls[3]))
    R_ = Renderer(W, H, fog=fog)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights, fov=fov, fog_start=fs, fog_end=fe, ambient=amb, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.22, tint=(29, 35, 43))
    if sp != 'cave':
        y = np.arange(H)[:, None, None] / H; sky = SKY_TOP * (1 - y) + SKY_LOW * y + np.zeros((1, W, 1)); arr[zb == 0] = sky[zb == 0]
    else: arr[zb == 0] = V(fog, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(q=('WHY DO GAMES', 'HIDE LOOT BEHIND', 'WATERFALLS?'), card=('SWORD OF LEGENDS', 'LV 99', 'ATK 9999', 'CRIT 100%', '+50 CHARISMA'),
          lost=('LEGENDARY', 'SWORD LOST'), atk='ATK 9999 -> 12', dmg='-999', hp='HP', sec=('SECRET AREA', 'FOUND'))
for _s in [*TX['q'], *TX['card'], *TX['lost'], TX['atk'], TX['dmg'], TX['hp'], *TX['sec']]: font.check(_s)
WHT = (246, 242, 230); GOLD = (255, 214, 90); RED = (232, 52, 46); PURP = (196, 150, 255)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def question(d, t):
    a, b = T0['02'] - 0.05, tend('02') + 0.25
    if not (a <= t < b): return
    k = pop(t, a); y = 760 - 3 * 50
    for s, c, col in zip(TX['q'], (13, 11, 14), (WHT, WHT, (130, 230, 240))):
        c = min(c, int(1020 / (len(s) * 6 - 1))); c = max(4, int(round(c * (0.6 + 0.4 * k)))); ctext(d, s, y, c, col, o=7); y += 8 * c + 30
def card(d, t, t0, t1):
    if not (t0 <= t < t1): return
    k = pop(t, t0, 0.2); w, h = 720, 430; x0, y0 = 540 - w // 2, 1010
    hh = int(h * k)
    if hh > 4: d.rectangle([x0, y0 + (h - hh) // 2, x0 + w, y0 + (h + hh) // 2], fill=(26, 18, 40), outline=GOLD, width=6)
    if k < 1: return
    for i in range(6): d.rectangle([x0 + i, y0 + i, x0 + w - i, y0 + h - i], outline=GOLD)
    ys = [y0 + 34, y0 + 120, y0 + 210, y0 + 285, y0 + 350]
    for s, y, sc, col in zip(TX['card'], ys, (7, 10, 8, 6, 6), (PURP, GOLD, WHT, WHT, (140, 240, 140))): ctext(d, s, y, sc, col, o=4)
def lost(arr, d, t):
    a, b = T_LOST
    if not (a <= t < b): return arr
    return arr
def lost_text(d, t):
    a, b = T_LOST
    if not (a <= t < b): return
    k = pop(t, a, 0.12); y = 700
    for s in TX['lost']: c = int(round(15 * (1.4 - 0.4 * k))); c = min(c, int(1020 / (len(s) * 6 - 1))); ctext(d, s, y, c, RED, o=8); y += 8 * c + 30
    ctext(d, TX['atk'], y + 30, 7, WHT, o=4)
def hp_bar(d, t):
    if not (T_FLOP - 0.05 <= t < T_LOOPSHOT): return
    x0, y0 = 50, 150; frac = 1.0 if t < T_FLOP else max(0.012, 1 - ss(t, T_FLOP, T_FLOP + 0.35))
    d.rectangle([x0 - 10, y0 - 10, x0 + 470, y0 + 70], fill=(20, 16, 24)); ctext(d, TX['hp'], y0 + 6, 6, WHT, o=3, x=x0)
    d.rectangle([x0 + 90, y0 + 10, x0 + 450, y0 + 48], fill=(60, 20, 24)); d.rectangle([x0 + 90, y0 + 10, x0 + 90 + int(360 * frac), y0 + 48], fill=RED if frac < 0.3 else (90, 220, 90))
    if t >= T_FLOP + 0.35: ctext(d, '1', y0 + 6, 6, WHT, o=3, x=x0 + 470 - 50)
def damage(d, t):
    if not (T_FLOP <= t < T_FLOP + 1.1): return
    u = (t - T_FLOP) / 1.1; c = int(round(22 * (1.3 - 0.3 * min(1, u * 4)))); y = int(640 - 160 * u)
    ctext(d, TX['dmg'], y, c, RED, o=9)
def secret(d, t):
    if not (T_SECRET <= t < T_SECRET + 2.0): return
    k = pop(t, T_SECRET, 0.15); y = 640
    for s in TX['sec']: c = int(round(13 * (0.7 + 0.3 * k))); c = min(c, int(1020 / (len(s) * 6 - 1))); ctext(d, s, y, c, GOLD, o=7); y += 8 * c + 30
def overlays(d, t):
    question(d, t); card(d, t, T_RAISE[1] - 0.05, T0['02'] - 0.1); card(d, t, T_RAISE2[1], T_RAISE2[1] + 2.2)
    lost_text(d, t); hp_bar(d, t); damage(d, t); secret(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '02'], W, H, S, {'K': (244, 240, 58), 'N': (236, 236, 246)}, sub_y=0.78,
                    hil={'STAY', 'NINETY-NINE', 'MINE', 'SHINY', 'NOOOOOOOO', 'GONE', 'WATERFALL', 'NOPE', 'THOUGH', 'WORTH', 'DAMN', 'EVERYTHING',
                         'RICH', 'SHIELD', 'HELMET', 'STICK', 'HIS', 'LOST', 'FOUND'}) if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def water_wipe(arr, t, t0, d):
    k = 1 - abs(t - t0) / d; k = k * k * (3 - 2 * k)
    Hh, Ww = arr.shape[:2]; x = np.arange(Ww)[None, :, None]; y = np.arange(Hh)[:, None, None]
    streak = 0.5 + 0.5 * np.sin(x * 0.045 + 3 * np.sin(y * 0.004 + t * 9))                 # falling-water bands
    col = V((150, 215, 225), np.float32) * (0.85 + 0.25 * streak)
    return arr * (1 - 0.94 * k) + col * 0.94 * k
def frame_final(t):
    if t >= DUR: t = t - DUR
    if t >= T_TAIL: t = t - DUR                                                     # the tail IS the moment before frame 0
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    if T_LOST[0] <= t < T_LOST[1]: arr = arr * (0.35 + 0.65 * (1 - min(1.0, (t - T_LOST[0]) / 0.12))) * V((1.0, 0.75, 0.75), np.float32)   # dark, red-tinted
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t); arr = np.asarray(im).astype(np.float32)
    if T_HIT <= t < T_HIT + 0.35: arr = fx.shake(arr, t, T_HIT, 0.3, 16); arr = fx.flash(arr, t, T_HIT, 0.06, (255, 245, 220), 0.45)
    if T_RAISE[1] - 0.1 <= t < T_RAISE[1] + 0.3: arr = fx.flash(arr, t, T_RAISE[1] - 0.1, 0.2, (230, 200, 255), 0.35)
    if T_FLOP <= t < T_FLOP + 0.4: arr = fx.shake(arr, t, T_FLOP, 0.35, 24)
    for t0_, d_ in ((T_FLOP, 0.16), (T_CAVE, 0.22), (T_TAIL, 0.22)):                  # one-take illusion: the frame fills with water at each change of place
        if abs(t - t0_) < d_: arr = water_wipe(arr, t, t0_, d_)
    if sc == 'flop': arr = fx.zoom_punch(arr, t, T_FLOP, 0.35, 0.1, 0.5, 0.5)
    if T_SLIP <= t < T_SLIP + 0.3: arr = fx.zoom_punch(arr, t, T_SLIP, 0.3, 0.06, 0.5, 0.45)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.05, 0.4, 0.75, 0.97)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_lf2.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def cues():
    return {'boss_hit': (0.0, T_RAISE[0]), 'sword_glory': (T_RAISE[0], T0['02']), 'walk': (T0['02'], T_SLIP), 'drop': (T_SLIP, T_LOST[1]),
            'chase': (T_LOST[1], T_LIP_ARRIVE), 'edge': (T_LIP_ARRIVE, T_JUMP), 'jump': (T_JUMP, T_FLOP), 'after_flop': (T_FLOP, T_CURTAIN),
            'secret': (T_SECRET, T_TAKE[1] + 0.4), 'realisation': (T_TAKE[1] + 0.4, tend('16')), 'outro': (tend('16'), DUR)}
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import lostfound_music as LM
    s = Sound(DUR, loop=False, seed=73); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX, x * np.minimum(1, tt / 0.005) * np.exp(-tt * dec), t0, v)
    def thud(t0, f=60, v=0.1, d=0.3): tt = s.T(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def knock(t0, f=420, v=0.2, seed=0):
        tt = s.T(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        put(FX, x + sfx.bandpass(r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5, 1500, 6000), t0, v)
    def clink(t0, v=0.03, seed=0, f=2600): knock(t0, f, v, seed)
    def splash(t0, v=0.08, seed=0, d=0.7):
        tt = s.T(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), 300, 6000) * np.minimum(1, tt / 0.008) * np.exp(-tt * 5.5), t0, v)
    def steps(a, b, rate, v=0.05, heavy=False, seed=0):
        x = a; k = 0
        while x < b:
            thud(x, 70 if not heavy else 50, v, 0.18); clink(x + 0.01, v * 0.35, seed + k); x += rate; k += 1
    def cue_mask(a, b, fade=0.05): return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    up = np.zeros(n)
    for nm in ('boss', 'glory', 'log', 'drift', 'chase', 'edge'): up = np.maximum(up, cue_mask(_CT[nm], cut_end(nm)))
    up = np.maximum(up, cue_mask(T_TAIL, DUR + 1))
    pool = np.maximum(cue_mask(_CT['flop'], cut_end('flop')), cue_mask(_CT['vortex'], cut_end('vortex')))
    cave = np.maximum(cue_mask(_CT['cave'], cut_end('cave')), cue_mask(_CT['pile'], cut_end('pile')))
    near_falls = cue_mask(_CT['edge'], cut_end('edge'))
    # beds: river + wind + birds above, the falls roar at the edge and in the pool, muffled roar + drips in the cave
    BED *= 0.0  # (Enes 3 Dec: the ambience beds read as static -> removed)
    for k_ in range(14):
        tb_ = 0.6 + k_ * 2.7
        if up[min(n - 1, int(tb_ * sr))] > 0.5:
            for j in range(3): tone(tb_ + j * 0.08, 95 + (j * 4 + k_) % 6, 0.06, 0.008, dec=30)
    for k_ in range(10):
        td = _CT['cave'] + 0.3 + k_ * (cut_end('pile') - _CT['cave']) / 10
        tone(td, 88 + (k_ * 5) % 9, 0.12, 0.018, dec=25)
    # FX
    put(FX, sfx.whoosh(0.4, 300, 2000, 1), -0.25, 0.06); put(FX, sfx.impact(0.9, 95, 38, 2, 1.0), T_HIT, 0.3); knock(T_HIT, 520, 0.22, 3)   # a WOODEN thwack (the tutorial stick)   # the final blow
    put(FX, sfx.dissolve(1.1, 11), T_SHATTER, 0.12); put(FX, sfx.magic(2.0, 10), T_BEAM[0], 0.08); put(FX, sfx.sparkle(1.4, 12, 5), T_BEAM[0] + 0.3, 0.06)
    steps(T_HIT + 0.9, T_GRAB - 0.15, 0.36, 0.05, seed=10)
    put(FX, sfx.whoosh(0.5, 400, 1600, 4), T_TOSS, 0.08); splash(T_TOSS + 0.75, 0.06, 5)
    put(FX, sfx.level_up(1.6, 9), T_RAISE[1] - 0.1, 0.09); put(FX, sfx.sparkle(1.2, 14, 6), T_RAISE[1], 0.07)     # LV 99 shine + item card
    steps(T_LOG[0], T_LOG[1], 0.42, 0.045, seed=20)
    put(FX, sfx.whoosh(0.6, 300, 2200, 7), T_SPIN[0], 0.08); put(FX, sfx.whoosh(0.4, 500, 2500, 8), T_SLIP, 0.1); splash(T_SPLASH, 0.07, 9)
    thud(T_LOST[0], 45, 0.15, 0.8)                                                  # the LOST card's dead drop
    thud(T_LEAP_OFF + 0.6, 60, 0.1); steps(T_LEAP_OFF + 0.7, T_DIVE, 0.26, 0.05, seed=30)
    put(FX, sfx.whoosh(0.4, 300, 1500, 12), T_DIVE, 0.09); splash(T_DIVE + 0.42, 0.16, 13, 0.9); splash(T_UP, 0.05, 14, 0.4)
    steps(T_UP + 0.7, T_LIP_ARRIVE, 0.26, 0.05, seed=40)
    for k_ in range(6): clink(T_LIP_ARRIVE + 0.12 * k_, 0.03, 50 + k_, 2000 + 200 * k_)  # windmilling armour
    steps(T_AWAY[0], T_AWAY[1], 0.4, 0.04, seed=60); steps(T_BACK[1], T_JUMP, 0.24, 0.05, seed=70)
    tt = s.T(T_FLOP - T_JUMP); dd = T_FLOP - T_JUMP                                # the fall: wind whistle + rush
    whistle = np.sin(2 * np.pi * np.cumsum(1400 - 600 * tt / dd) / sr) * (0.4 + 0.6 * tt / dd)
    rush = s.filt(np.random.default_rng(80).normal(0, 1, len(tt)), lo=300, hi=3000) * (0.3 + 0.7 * tt / dd)
    put(FX, (0.6 * whistle + 0.25 * rush) * np.minimum(1, tt / 0.1), T_JUMP, 0.02)    # mostly the whistle (no hiss)
    put(FX, sfx.impact(1.2, 80, 30, 21, 1.2), T_FLOP, 0.55); splash(T_FLOP, 0.3, 22, 1.4); thud(T_FLOP, 40, 0.3, 0.6)   # BAM
    tone(T_FLOP + 0.08, 52, 0.25, 0.05, dec=8, harm=(1.0, 0.5, 0.3)); tone(T_FLOP + 0.2, 45, 0.4, 0.05, dec=6, harm=(1.0, 0.5, 0.3))   # -999 damage blips
    x = T_SWIM[0]; k_ = 0
    while x < T_SWIM[1]: splash(x, 0.03, 90 + k_, 0.25); x += 0.45; k_ += 1               # crawl strokes
    splash(T_CURTAIN, 0.12, 92, 0.8)
    for k_, m in enumerate((72, 76, 79, 84, 88)): tone(T_SECRET + k_ * 0.08, m, 0.5, 0.04, dec=5, harm=(1.0, 0.4, 0.2))   # secret-area jingle
    steps(T_CAVE, T_SECRET + 0.9, 0.4, 0.04, seed=100)
    clink(T_TAKE[1] - 0.1, 0.05, 110, 3000); put(FX, sfx.sparkle(0.6, 8, 7), T_TAKE[1], 0.05)
    for k_ in range(10): clink(tend('13') + 0.05 + 0.11 * k_, 0.02, 140 + k_, 3200 + 300 * (k_ % 3))   # coins tinkle as he climbs the heap
    clink(T_PICK['shield'], 0.06, 120, 1700); knock(T_PICK['shield'] + 0.05, 300, 0.05, 121)
    clink(T_PICK['helmet'], 0.07, 122, 2400); clink(T_PICK['helmet'] + 0.06, 0.04, 123, 3200)
    knock(T_PICK['stick'], 700, 0.06, 124)                                          # wood
    for k_ in range(5): clink(T_SPIN[0] + 0.2 + 0.17 * k_, 0.025, 150 + k_, 2200 + 250 * k_)      # armour jingles through the spin
    put(FX, sfx.sparkle(1.2, 10, 15), T_WORDLESS[0] + 0.5, 0.035)                    # the LV 99 blade glints while he looks at it
    for k_ in range(3): clink(T_WORDLESS[0] + 0.1 + 0.4 * k_, 0.015, 160 + k_, 1800)
    clink(T_PUTBACK[1] - 0.1, 0.05, 125, 2800); put(FX, sfx.sparkle(0.8, 8, 13), T_PUTBACK[1], 0.04)   # the LV 99 sword laid back on the heap
    steps(T_LEAVE + 0.4, T_TAIL, 0.45, 0.035, seed=126)
    steps(T_TAIL, DUR - 0.62, 0.24, 0.05, seed=130)                                 # the tail: charge ...
    tt = s.T(1.2); put(FX, sfx.bandpass(np.random.default_rng(131).normal(0, 1, len(tt)), 60, 400) * np.minimum(1, tt / 0.2) * np.exp(-tt * 1.8), DUR - 1.6, 0.14)   # the boss roars
    put(FX, sfx.whoosh(0.5, 300, 2000, 132), DUR - 0.62, 0.08)                       # ... leap (frame 0's blow follows)
    # a very soft tonal floor (no noise: Enes heard the noise beds as static), so no half-second goes dead
    floor_ = sum(np.sin(2 * np.pi * 440 * 2 ** ((m_ - 69) / 12) * t + m_) for m_ in (50, 57, 62, 66)) / 4 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t))
    FX += floor_ * 0.035 * (1 - np.clip((t - (T_TAIL - 0.3)) / 0.3, 0, 1) * 0.0)
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    # music (Codex score, build seconds)
    sc_ = LM.score(cues(), DUR, sr); mus = (sc_['music'] + sc_['stings']).astype(float)
    mus = mus[:n] if len(mus) >= n else np.vstack([mus, np.zeros((n - len(mus), 2))])
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'lof', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        if k_ in ('04', '10'): g_ *= 0.8                                              # the screams are loud by nature
        if k_ == '10':                                                                # the belly flop cuts his scream off (BAM)
            cut = int((T_FLOP + 0.04 - t0) * sr)
            if 0 < cut < len(a_): a_ = a_[:cut].copy(); a_[-int(0.03 * sr):] *= np.linspace(1, 0, int(0.03 * sr))
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -12.0, 0.04, 0.3) if wins else np.ones(n)
    fxx = FX * (0.45 + 0.55 * gd); bed = BED * 0.5 * (0.45 + 0.55 * gd)                 # Enes 3 Dec (twice): the ambience was still too loud -> beds -6 dB
    xd = np.ones(n)                                                                 # the shouted lines sit on the loudest cues (boss fanfare, jump swell)
    for k_ in ('00', '04', '10', '11'):
        a_, b_ = T0[k_] - 0.05, tend(k_) + 0.1; xd = np.minimum(xd, 1 - 0.75 * np.clip((t - a_) / 0.06, 0, 1) * np.clip((b_ - t) / 0.12, 0, 1))
    pk0 = max(np.abs(BED * (0.35 + 0.65 * gd) + fxx + mus[:, 0] * (0.3 + 0.7 * gd) * 0.5).max(), 1e-6)       # voice level is set before the extra ducking below
    fxx = fxx * (0.4 + 0.6 * xd); bed = bed * (0.4 + 0.6 * xd)
    mg = 0.1 + 0.22 * np.clip((gd - 0.25) / 0.75, 0, 1) ** 2                       # Enes 3 Dec: music WAY down under the voices; a little up in the gaps (no dead air)
    mL = mus[:, 0] * mg * xd; mR = mus[:, 1] * mg * xd      # Enes 3 Dec: the voices must sit clearly on top
    L = bed + fxx + mL; R_ = np.roll(bed, 700) + np.roll(fxx, 200) + mR
    gv = (pk0 * 2.4 * 0.45 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0   # voice ~+20 dB over the (now very quiet) rest
    if os.environ.get('MIXREPORT'):                                                # voice vs everything else, per line
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_], T_FLOP if k_ == '10' else 1e9) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, SCR['spk'][k_], 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.1, length=1.0, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'lost_found.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'lf2')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
