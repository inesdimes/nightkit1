"""WHY DO INVISIBLE WALLS EXIST? - "Marcel", Part 1 (Insert Disc 2, 6 Dec 2026). nightkit HD, 9:16, ONE take.
Brief: briefs/invisible_wall.md (story Claude + Enes, test short 4/6, CODEX_RULES s.8: NARRATOR ONLY = Enes clone, A/B card -> Part 2).
Kit: examples/invisiblewall_assets.py, invisiblewall_environment.py, invisiblewall_music.py, invisiblewall_sfx.py (Codex, handoff
briefs/handoffs/INVISIBLEWALL_HANDOFF.md). Voice: tools/tts/iw.py.
The knight runs for the castle and bonks into the air: the wall is Marcel the mime. Behind him the map is unfinished (grid void,
TODO tree) and the castle is a cardboard flat. Gap search, jump spam, a forum glitch, a bomb (boxed): 212 bonks, the knight gives up.
Marcel finally relaxes - he leans on his own (mime) wall, falls and topples the castle -> A/B card (walk into the void / help Marcel up).
Times are BUILD seconds (1x); master SPEED 1.1x. Stills: TEST=seq python examples/invisible_wall.py -> test_iw.png"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, motion, font, fx, cta
import examples.invisiblewall_assets as A
import examples.invisiblewall_environment as E

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.1
sm = motion.smooth
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def ss(t, a, b): return sm(seg01(t, a, b))
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def pulse(t, c, w): return max(0.0, 1.0 - abs(t - c) / w)
def frac(x): return x - math.floor(x)

OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'iw', 'script.json')))

# =====================================================================================================================
#                                                      TIMELINE (build s)
# =====================================================================================================================
LINES = [('00', 0.15), ('01', 3.7), ('02', 7.6), ('03', 13.9), ('04', 17.9), ('05', 21.8), ('06', 25.4), ('07', 30.1), ('08', 34.6), ('09', 36.7)]
T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
B1, B2 = 0.45, 3.3                             # bonk 1 (frame-1 action), bonk 2 = STATE CHANGE (Marcel flickers in for 6 frames)
FLICK = (B2 + 0.02, B2 + 0.27)
REV = (5.75, 6.35)                             # "That's MARCEL": stepped full reveal
CROSS = (6.8, 8.9)                             # the camera glides THROUGH the wall
CYC = [6.4 + 1.25 * i for i in range(6)]       # run + bonk cycles while the map is revealed (BONKS 3..8)
SHUF = (13.7, 17.8); LEAN1 = (15.55, 16.35)    # gap search; Marcel's short lean (the plant) while the knight looks away
JUMP = (17.8, 21.7); JP = 0.43                 # jump spam
GLIT = (21.7, 25.2); GP = 0.70                 # forum glitch
THROW = (26.0, 26.6); REL_U = 0.72           # bomb throw; the bomb leaves the hand at u = .72
FLIGHT = (THROW[0] + REL_U * 0.6, 26.95)        # bomb arc into Marcel's box
BOXU = (26.85, 27.45); BURST = 27.6            # the box closes, the blast inside it
SOOT = (BURST + 0.5, 30.6)
T_LIKE = 28.95                                 # like toast, after the boxed-bomb payoff
LAST = 31.55                                   # the 212th bonk
SIT = (32.1, 33.0)                             # the knight sits down, back to the wall
RELX = 32.8                                    # Marcel's hands come down
# v2 ending (Enes, 6 Dec night: "b güzel"): Marcel takes a break, the knight runs through, the castle falls on him
CHAIR = (33.1, 33.7)                           # Marcel sits on an invisible chair (mime classic): ON BREAK
NOTICE = 33.95                                 # the knight looks back over his shoulder: no wall?
UP = (34.25, 34.6)                             # he springs up
RUN = (34.6, 36.0)                             # ... and sprints through to the castle (curves round Marcel)
REACH = (36.0, 36.4)                           # arms wide: "You finally reach the castle."
TIP = (37.0, 38.05); HIT = 37.92               # the flat comes down on him ("The castle reaches you...")
RISE = (38.8, 39.4)                            # Marcel stands up and looks
T_CARD = 39.6                                  # A/B card
HANG = TIP[1]
DUR = round(max(T_CARD + 3.6, tend('09') + 2.5), 2); N = int(round(DUR * FPS))

KX = E.KNIGHT_SPOT[0] - 0.08                   # the knight's contact x (bonk pose head at the wall)
KZ = E.KNIGHT_SPOT[2]
RUN_PTS = (V((KX - 0.35, 0., KZ)), V((0.45, 0., -1.25)), V((1.35, 0., -0.05)))      # quadratic path round Marcel to the flat
BOOTS = V((1.32, E.VOID_Y, -0.42))                                                     # where his boots stick out from under the flat
def run_pos(u):
    a, b, c = RUN_PTS; p = (1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * c; d = 2 * (1 - u) * (b - a) + 2 * u * (c - b)
    p[1] = E.VOID_Y * ss(p[0], -0.05, 0.25); return p, math.atan2(d[0], d[2])
BONK_TIMES = [B1, B2] + [c + 0.5 for c in CYC] + [LAST]

def bonks_at(t):
    """BONKS counter (HUD)"""
    if t < 3.0 and t < B1: return 0
    n = sum(1 for b in [B1, B2] + [c + 0.5 for c in CYC] if t >= b)
    if t < SHUF[0]: return n
    pts = [(SHUF[0], 9), (SHUF[1], 15), (JUMP[1], 55), (GLIT[1], 118), (LAST - 0.01, 211), (LAST, 212)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b: return int(va + (vb - va) * seg01(t, a, b))
    return 212
def wall_at(t):
    """Marcel's WALL bar %"""
    pts = [(REV[1], 100), (SHUF[0], 82), (JUMP[0], 58), (GLIT[0], 34), (THROW[0], 17), (LAST, 5), (RELX, 2)]
    if t < REV[1]: return 100.0
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b: return va + (vb - va) * seg01(t, a, b)
    return 2.0
def hit(t, w=0.35):
    """impact strength on Marcel's palms (sag), from every bonk"""
    k = 0.0
    for b in BONK_TIMES:
        if b <= t < b + w: k = max(k, 1 - (t - b) / w)
    return k

# =====================================================================================================================
#                                                      CAST
# =====================================================================================================================
def knight_state(t):
    """(mode, base, yaw, u, stars)"""
    yaw = PI / 2; z = KZ; stars = 0.0
    def run_to(a, b, x0, x1):
        u = seg01(t, a, b); return 'run', V((lerp(x0, x1, u), 0., z)), yaw, 0.0
    def bonk(b, back, dur=0.38):
        u = seg01(t, b, b + dur); return 'bonk', V((KX - back * fx.ease_out(u), 0., z)), yaw, u
    if t < B1: m, b_, y_, u = run_to(-0.45, B1, KX - 0.75, KX); return m, b_, y_, u, 0.
    if t < B1 + 0.38: m, b_, y_, u = bonk(B1, 0.35); return m, b_, y_, u, 1.
    if t < 2.25:
        sw = 0.04 * math.sin(t * 5.0); return 'bounce', V((KX - 0.35, 0., z + sw)), yaw, 0.6 + 0.3 * math.sin(t * 3), 1. - seg01(t, 1.7, 2.25)
    if t < B2: m, b_, y_, u = run_to(2.25, B2, KX - 0.35, KX); return m, b_, y_, u, 0.
    if t < B2 + 0.4: m, b_, y_, u = bonk(B2, 0.45, 0.4); return m, b_, y_, u, 1.3
    if t < CYC[0]:
        sw = 0.05 * math.sin(t * 4.0); return 'bounce', V((KX - 0.45, 0., z + sw)), yaw, 0.5 + 0.3 * math.sin(t * 2.6), 1.3 * (1 - seg01(t, 5.2, 5.9))
    for c in CYC:                                                         # back off, run, bonk ... (1.25 s cycles)
        if c <= t < c + 1.25:
            if t < c + 0.5: m, b_, y_, u = run_to(c, c + 0.5, KX - 0.55, KX); return m, b_, y_, u, 0.
            if t < c + 0.85: m, b_, y_, u = bonk(c + 0.5, 0.55, 0.35); return m, b_, y_, u, 0.8
            return 'bounce', V((KX - 0.55, 0., z)), yaw, 0.5, 0.8 * (1 - seg01(t, c + 0.85, c + 1.25))
    if t < SHUF[0]:
        return 'run', V((lerp(KX - 0.55, KX + 0.02, ss(t, CYC[-1] + 1.25, SHUF[0])), 0., z)), yaw, 0., 0.
    if t < SHUF[1]:
        mz = marcel_z(t); return 'shuffle', V((KX + 0.02, 0., KZ + mz)), yaw, 0., 0.
    if t < JUMP[1]:
        u = frac((t - JUMP[0]) / JP); return 'jump', V((KX + 0.02, 0., z)), yaw, u, 0.
    if t < GLIT[1]:
        u = frac((t - GLIT[0]) / GP); return 'glitch', V((KX - 0.05, 0., z)), yaw, u, 0.
    if t < THROW[0]: return 'shuffle', V((KX - 0.15, 0., z)), yaw, 0., 0.
    if t < THROW[1] + 0.2: return 'throw', V((KX - 0.15, 0., z)), yaw, seg01(t, *THROW), 0.
    if t < BURST + 0.6: return 'bounce', V((KX - 0.15 - 0.12 * ss(t, BURST, BURST + 0.3), 0., z)), yaw, 0.4, 0.
    if t < LAST - 0.5: return 'shuffle', V((KX - 0.3, 0., z)), yaw, 0., 0.
    if t < LAST: m, b_, y_, u = run_to(LAST - 0.5, LAST, KX - 0.3, KX); return m, b_, y_, u, 0.
    if t < LAST + 0.38: m, b_, y_, u = bonk(LAST, 0.35); return m, b_, y_, u, 0.5
    if t < SIT[0]: return 'bounce', V((KX - 0.35, 0., z)), yaw, 0.3, 0.5 * (1 - seg01(t, LAST + 0.38, SIT[0]))
    if t < UP[0]:
        u = ss(t, *SIT); return 'sit', V((KX - 0.35, 0., z)), lerp(PI / 2 + 0.3, PI + 0.6, u) if t < SIT[1] else PI + 0.6, 0.25 + 0.1 * math.sin(t * 1.7), 0.
    if t < RUN[0]: return 'jump', V((KX - 0.35, 0., z)), lerp(PI + 0.6, run_pos(0.02)[1], ss(t, *UP)), 0.15, 0.
    if t < RUN[1]:
        p_, y_ = run_pos(seg01(t, *RUN) ** 0.9); return 'run', p_, y_, 0., 0.
    p_, y_ = run_pos(1.0); return 'reach', p_, PI / 2, ss(t, *REACH), 0.
def marcel_z(t):
    """the side-step along the wall (the knight mirrors it)"""
    return 0.42 * math.sin((t - SHUF[0]) * 1.55) * ss(t, SHUF[0], SHUF[0] + 0.5) * (1 - ss(t, SHUF[1] - 0.5, SHUF[1]))
def marcel_state(t):
    """(mode, base, yaw, u, sag, vis, extra)"""
    base = V(E.MARCEL_SPOT, float); yaw = A.MARCEL_YAW; ex = {}
    vis = 0.0
    if FLICK[0] <= t < FLICK[1]: vis = 1.0
    if t >= REV[0]: vis = min(1.0, seg01(t, *REV) * 1.02)
    sag = 0.12 + 0.75 * hit(t)
    if t < SHUF[0]:
        mode = 'strain' if t < REV[1] else 'sweat'
        return mode, base, yaw, 1.0, sag, vis, ex
    if t < SHUF[1]:
        b_ = base + V((0., 0., marcel_z(t)))
        if LEAN1[0] <= t < LEAN1[1]: return 'lean', b_, yaw, win(t, *LEAN1, r=0.3), 0.1, 1., ex
        return 'shuffle', b_, yaw, 1.0, 0.12, 1., ex
    if t < JUMP[1]:
        u = frac((t - JUMP[0]) / JP); return 'ceiling', base, yaw, 1.0, 0.2 + 0.65 * math.sin(PI * u) ** 2, 1., ex
    if t < GLIT[1]: return 'vibrate', base, yaw, 1.0, 0.3, 1., ex
    if t < BOXU[0]: return 'sweat', base, yaw, 1.0, 0.15, 1., ex
    if t < SOOT[0]: return 'box', base, yaw, ss(t, *BOXU), 0.2, 1., ex
    if t < LAST - 0.6:
        ex['blink'] = max(pulse(t, SOOT[0] + 0.5, 0.09), pulse(t, SOOT[0] + 0.75, 0.09), pulse(t, SOOT[0] + 1.9, 0.09))
        return 'soot', base, yaw, 1.0, 0.1, 1., ex
    if t < RELX: return 'strain', base, yaw, 1.0, sag, 1., ex
    ex['soot'] = 0.6 * (1 - ss(t, RELX, CHAIR[1]))
    ex['chair'] = ss(t, *CHAIR) * (1 - ss(t, *RISE))                   # sits on an invisible chair, gets up after the crash
    ex['look'] = ss(t, RUN[0], RUN[0] + 0.4)                           # watches the knight run past
    return 'release', base, yaw, 1.0, 0.1, 1., ex

# smooth pose switches (as in boss_shop.py / gorm.py): when the pose structure changes, hands + feet + spine glide
hd = A.hd
LIMBS = ('rh', 'lh', 'rf', 'lf', 'rh_w', 'lh_w', 'rf_w', 'lf_w', 'walk', 'pitch')
def pkey(t, P): return (P.get('mode'),) + tuple(k for k in LIMBS if P.get(k) is not None)
def smooth_switch(t, key_fn, pose_fn, build_fn, blend=0.16):
    P = pose_fn(t); k0 = key_fn(t, P); ts = None
    for i in range(1, int(blend * 48) + 1):
        Pi = pose_fn(t - i / 48)
        if Pi is None or key_fn(t - i / 48, Pi) != k0:
            if Pi is not None: ts = t - (i - 1) / 48
            break
    if ts is None: return P, build_fn(P)
    w = sm(min(1.0, (t - ts) / blend)); live = hd.human; hd.human = getattr(live, '__wrapped__', live)
    try:
        Po = pose_fn(ts - 1 / 48); build_fn(Po)
        Pn = dict(P); build_fn(Pn)
    finally: hd.human = live
    if np.linalg.norm(V(Po['base'], float) - V(P['base'], float)) > 0.6: return P, build_fn(P)
    def _xf(X, Pa, Pb):
        rel = hd.Ry(Pa['yaw']).T @ (V(X, float) - V(Pa['base'], float)); return V(Pb['base'], float) + hd.Ry(Pb['yaw']) @ rel
    for sd in 'rl':
        P[sd + 'h_w'] = tuple(lerp3(_xf(Po['_' + sd + 'wrist'], Po, P), Pn['_' + sd + 'wrist'], w)); P.pop(sd + 'h', None)
        if P.get('walk') is None or w < 1:
            P[sd + 'f_w'] = tuple(lerp3(_xf(Po['_' + sd + 'ankle'], Po, P), Pn['_' + sd + 'ankle'], w)); P.pop(sd + 'f', None)
    if P.get('walk') is not None: P['lift'] = P.get('lift', 0.1) * w
    for k_ in ('lean', 'crouch', 'side', 'twist', 'pitch', 'roll', 'helmet', 'yelp', 'strain', 'sweat', 'soot'):
        a_, b_ = Po.get(k_, 0.0), P.get(k_, 0.0)
        if isinstance(a_, (int, float)) and isinstance(b_, (int, float)): P[k_] = lerp(a_, b_, w)
    if Po.get('head') is not None and P.get('head') is not None: P['head'] = tuple(lerp3(Po['head'], P['head'], w))
    return P, build_fn(P)
def knight_p(t):
    km, kb, ky, ku, stars = knight_state(t)
    kp = A.knight_pose(km if km != 'reach' else 'run', kb, ky, t=t, u=ku)
    if km == 'shuffle' and LEAN1[0] - 0.15 <= t < LEAN1[1] + 0.1:         # the knight looks away: Marcel takes his short lean
        k = win(t, LEAN1[0] - 0.15, LEAN1[1] + 0.1, 0.2); kp['head'] = (0.34 - 1.1 * k, -0.04, 0.08)
    if km == 'sit':
        k = ss(t, NOTICE, NOTICE + 0.25); kp['head'] = (0.15 + 0.9 * k, 0.3 * (1 - k) + 0.08 * math.sin(t * 1.7), 0.0)
    if km == 'reach':                                                      # arms wide: he has reached the castle
        u = ku; kp = A.knight_pose('run', kb, ky, t=RUN[1], u=0.)
        kp.update(walk=None, lean=0.05 - 0.12 * u, rh=(.55, 1.45 + .15 * u, .25), lh=(-.55, 1.45 + .15 * u, .25),
                  rfingers='spread', lfingers='spread', head=(0., -.25 * u, 0.), yelp=.5 * u, mode='reach')
        kp.pop('stride', None); kp.pop('lift', None)
    kp['_stars'] = stars
    return kp
def marcel_p(t):
    mm, mb, my, mu, sag, vis, ex = marcel_state(t)
    mp = A.marcel_pose(mm, mb, my, t=t, u=mu, sag=sag, box_center=E.BOX_CENTER)
    if 'walk' in ex:
        w_ = ex['walk']; mp.update(walk=w_, stride=.22, lift=.07,
                                  rf=(.15 + .07 * math.cos(w_), .075 + .06 * max(0., math.sin(w_)), -.10),
                                  lf=(-.15 + .07 * math.cos(w_ + PI), .075 + .06 * max(0., -math.sin(w_)), .13))
    if ex.get('chair'):
        c_ = ex['chair']; mp.update(crouch=.04 + .42 * c_, lean=.045 - .16 * c_,
                                   rf=(.17, .075, -.10 + .34 * c_), lf=(-.17, .075, .13 + .21 * c_),
                                   rh=(.24, .78 + .02 * c_, .21 + .22 * c_), lh=(-.24, .78 + .02 * c_, .21 + .22 * c_))
    if ex.get('look') is not None and t >= RELX: mp['head'] = (.25 + .5 * ex['look'], -.13 + .1 * ex['look'], .15)
    if ex.get('soot') is not None: mp['soot'] = ex['soot']
    if ex.get('blink') is not None: mp['blink'] = ex['blink']
    mp['_vis'] = vis
    return mp
def _marcel_build(P): return A.marcel(P, vis=P.get('_vis', 1.0))
_CACHE = {}
def cast(t):
    key = round(t, 4)
    if key in _CACHE: return _CACHE[key]
    kp, kq = smooth_switch(t, pkey, knight_p, A.knight)
    mp, mq = smooth_switch(t, pkey, marcel_p, _marcel_build)
    R = dict(kp=kp, kq=kq, stars=kp['_stars'], mp=mp, mq=mq, vis=mp['_vis'], kmode=kp['mode'], mmode=mp['mode'])
    if len(_CACHE) > 64: _CACHE.clear()
    _CACHE[key] = R
    return R
def bomb_pos(t):
    c = cast(t); kp = c['kp']
    if t < FLIGHT[0]: return A.bomb_grip(kp) if c['kmode'] == 'throw' else None
    if t < FLIGHT[1]:
        u = seg01(t, *FLIGHT); a = V(A.bomb_grip(cast(FLIGHT[0] - 1e-3)['kp'])); b = V(E.BOX_CENTER)
        return a + (b - a) * u + V((0., 0.55 * math.sin(PI * u), 0.))
    if t < BURST: return V(E.BOX_CENTER)
    return None
def boots(t):
    """the knight's two boots sticking out from under the fallen castle, toes up, twitching"""
    q = []
    for i, dx in enumerate((-0.11, 0.11)):
        tw_ = 0.25 * max(0.0, math.sin((t - HIT) * 9 + i * 2.1)) * (1 - ss(t, HIT + 2.2, HIT + 3.0)) + 0.06 * math.sin(t * 2.3 + i)
        R_ = hd.Rx(-0.25 - tw_) @ hd.Rz(0.12 * (1 - 2 * i))
        c = BOOTS + V((dx, 0.10, 0.0))
        q += hd.bx(c, R_, (.072, .072, .17), (176, 180, 192))                    # silver greave
        q += hd.bx(c + R_ @ V((0, .09, -.17)), R_, (.078, .11, .065), (70, 72, 86))    # boot, toes up
        q += hd.bx(c + R_ @ V((0, .09, -.24)), R_, (.08, .115, .01), (38, 36, 46))     # sole
    wv = 0.04 * math.sin(t * 3.1)                                                      # a corner of his blue cape, flapping
    q += hd.bx(BOOTS + V((0.0, 0.03, -0.02)), hd.Ry(0.5 + wv), (.2, .012, .14), (46, 86, 206))
    return q
def world_layers(t):
    c = cast(t)
    tip = ss(t, *TIP)
    L = [E.map_environment(t, castle_tip=tip)]
    kb = c['kp']['base']; squashed = t >= HIT
    sh = [] if squashed else A.quest.contact_shadow(kb[0], kb[2], .32, .25, y=(E.FLOOR_Y if kb[0] < 0.1 else E.VOID_Y) + .013,
                                                     color=(93, 121, 77) if kb[0] < 0.1 else (67, 61, 86))
    if c['vis'] > 0.5 and c['mmode'] not in ('fall',):
        mb = c['mp']['base']; sh += A.quest.contact_shadow(mb[0] + .04, mb[2], .32, .25, y=E.VOID_Y + .012, color=(67, 61, 86))
    L += [sh, c['mq']]
    if not squashed: L.append(c['kq'])
    else:
        L.append(boots(t))
        for i, dz in enumerate((-0.2, 0.9, 2.0, 3.1)):                  # the slam: dust from under the flat's edges
            L.append(fx.dust(t, HIT + 0.02, (1.3 - 0.25 * i, E.VOID_Y + 0.05, dz), life=1.1, n=10, r0=0.3, r1=1.2, size=0.09,
                             col0=(150, 140, 160), col1=(200, 195, 210), seed=40 + i))
        L.append(A.impact_stars(V((1.25, 0.05, -0.55)), t, 0.9 * (1 - ss(t, T_CARD + 1.5, T_CARD + 2.5)) + 0.4))
    for b in (B1, B2):                                                    # the glove prints while Marcel is still invisible
        L.append(A.glove_prints(E.WALL_CONTACT, t, b - 0.02, duration=.45))
    if c['stars'] > 0.02: L.append(A.impact_stars(c['kp']['_head'], t, c['stars']))
    bp = bomb_pos(t)
    if bp is not None: L.append(A.bomb(bp, t))
    L.append(A.boxed_smoke(E.BOX_CENTER, t, BURST, duration=1.31 * SPEED))
    return [l for l in L if l]

# =====================================================================================================================
#                                                      CAMERA (one take)
# =====================================================================================================================
OPEN = ((-1.75, .36, -2.3), (.1, 1.6, .6), 48)
CK = {
    'open': OPEN,
    'blink': ((-1.45, .40, -1.75), (-.05, 1.55, .45), 46),
    'mime': E.MIME_CLOSE,
    'reveal': E.REVEAL,
    'profile': E.PROFILE,
    'jump': ((.54, 1.62, -2.45), (-.12, 1.36, .12), 55),
    'box': E.BOX_CAMERA,
    'giveup': ((-3.0, 1.1, -3.0), (.8, .9, -.6), 55),
    'run': ((-.2, 1.5, -4.2), (1.1, .8, .3), 52),
    'end': ((0.1, 1.35, -2.4), (1.25, -.05, -.2), 46),
}
CAMKEYS = [(0.0, 'open'), (5.6, 'open'), (CROSS[0], 'mime'), ('X', CROSS), (CROSS[1], 'reveal'),
           (13.0, 'reveal'), (14.0, 'profile'), (17.6, 'profile'), (18.3, 'jump'), (21.5, 'jump'), (22.2, 'profile'), (24.9, 'profile'),
           (26.2, 'box'), (30.4, 'box'), (31.3, 'giveup'), (34.3, 'giveup'), (35.3, 'run'), (38.7, 'run'), (39.5, 'end'), (DUR + 1, 'end')]
def cam_key(nm, t):
    p, g, f = CK[nm]; p = V(p, float); g = V(g, float)
    d = V((0.03 * math.sin(t * 0.5), 0.02 * math.sin(t * 0.7), 0.03 * math.cos(t * 0.45)))
    if nm == 'open':
        tt = t if t < 20 else t - DUR
        p = p + V((0.12, 0.03, 0.18)) * seg01(tt, -3.5, B2)
    if nm == 'blink': p = p + (g - p) * 0.12 * ss(t, B2, 5.5)
    if nm == 'reveal': p = p + V((-0.25, 0.0, 0.2)) * ss(t, CROSS[1], 13.0)
    if nm == 'run': p = p + (g - p) * 0.10 * ss(t, 35.3, 38.7)
    if nm == 'end': p = p + V((0.04, 0.0, 0.06)) * ss(t, 39.5, DUR)
    return p + d, g, f
def cam_shot(t):
    keys = CAMKEYS
    for i in range(len(keys) - 1):
        ta, a = keys[i]; tb, b = keys[i + 1]
        if ta == 'X': continue
        if tb == 'X':
            if ta <= t < b[0]: return cam_key(a, t)
            continue
        if ta <= t < tb:
            if a == b: return cam_key(a, t)
            w = ss(t, ta, tb); pa, ga, fa = cam_key(a, t); pb, gb, fb = cam_key(b, t)
            return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
        if a == 'mime' and tb == 'X': pass
    if CROSS[0] <= t < CROSS[1]:
        pos, tgt, fov = E.crossing_camera(seg01(t, *CROSS)); d = V((0.03 * math.sin(t * 0.5), 0.02 * math.sin(t * 0.7), 0.03 * math.cos(t * 0.45)))
        return V(pos) + d, V(tgt), fov
    return cam_key('end', t)

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    if os.environ.get('TESTCAM'):
        c_ = [float(x) for x in os.environ['TESTCAM'].split(',')]; pos, tgt, fov = V(c_[:3]), V(c_[3:6]), c_[6]
    cam = Camera.look(tuple(pos), tuple(tgt))
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t), E.map_lights(), fov=fov, fog_start=5.0, fog_end=23.0, ambient=E.AMBIENT, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.16, dark=0.4, tint=(22, 20, 34))
    arr[zb == 0] = V(E.SKY, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=9), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(q=('WHY DO', 'INVISIBLE WALLS', 'EXIST?'), bonks='BONKS', wall='WALL', tag='MARCEL - PART 1',
          todo='TODO: TREE', prop='PROP', gap='LOOKING FOR A GAP', jump='JUMP SPAM X40', glitch='GLITCH FROM A FORUM', bomb='BOMB',
          gave='GAVE UP', a='A  LIFT THE CASTLE', b='B  LET MARCEL FIX IT', brk='MARCEL: ON BREAK', com='COMMENT A OR B', maj='THE MAJORITY DECIDES PART 2')
for _v in TX.values():
    for _s in ((_v,) if isinstance(_v, str) else _v): font.check(_s)
WHT = (246, 242, 230); YEL = (255, 214, 90); RED = (232, 52, 46); GREEN = (110, 236, 120); PUR = (176, 132, 255); WHITE = (255, 255, 255)
PANEL = (18, 16, 30)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def proj(cf, p):
    R_, vi = cf; q = R_.project(tuple(p), vi)
    return None if q is None else (q[0] * S, q[1] * S)
def box(im, xy, fill=PANEL, alpha=0.82, edge=None, ew=4):
    x0, y0, x1, y1 = [int(v) for v in xy]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([x0, y0, x1, y1], fill=fill + (int(255 * alpha),))
    if edge: d.rectangle([x0, y0, x1, y1], outline=edge + (255,), width=ew)
    im.alpha_composite(ov)
def question(d, t):
    if not (0 <= t < 2.95): return
    y = 150
    for s, col in zip(TX['q'], (WHT, YEL, WHT)):
        c = min(12, int(1000 / (len(s) * 6 - 1))); ctext(d, s, y, c, col, o=7); y += 8 * c + 26
def counter(im, t):
    if t < B1: return
    n = bonks_at(t); txt = f"{TX['bonks']} {n}"
    last = max([b for b in BONK_TIMES if b <= t] + [-9])
    big = 1.0 + 0.45 * (1 - pop(t, last, 0.3)) if (t < SHUF[0] or t >= LAST) else 1.0
    if t >= LAST: big = 1.0 + 0.8 * (1 - pop(t, LAST, 0.6))
    sc = int(round(6 * big)); w_ = tw(txt, sc); x = 1080 - 40 - w_; y = 70
    box(im, (x - 16, y - 14, 1080 - 26, y + 7 * sc + 14), alpha=0.75)
    d = ImageDraw.Draw(im)
    col = YEL if (t >= LAST and int(t * 8) % 2 == 0 and t < LAST + 1.2) else WHT
    ctext(d, txt, y, sc, col, o=3, x=x)
def series_tag(d, t):
    if t >= 3.0: ctext(d, TX['tag'], 82, 4, (200, 196, 220), o=2, x=40)
def wall_bar(im, t, cf):
    if t < REV[1] or t >= CHAIR[0]: return
    c = cast(t); q = proj(cf, A.anchors(c['mp'])['wall_bar'])
    if q is None: return
    g = wall_at(t); k = pop(t, REV[1], 0.2) * (1 - ss(t, CHAIR[0] - 0.3, CHAIR[0]))
    bw, bh = 230, 30; x = int(q[0] - bw / 2); y = int(q[1] - 70)
    x = max(30, min(1080 - bw - 30, x)); y = max(250, min(1150, y))
    box(im, (x - 10, y - 50, x + bw + 10, y + bh + 10), alpha=0.75 * k)
    d = ImageDraw.Draw(im)
    col = GREEN if g > 50 else (YEL if g > 15 else RED)
    blink = g < 8 and int(t * 6) % 2 == 0
    ctext(d, f"{TX['wall']} {int(round(g))}%", y - 42, 4, RED if blink else WHT, o=2, x=x)
    d.rectangle([x, y, x + bw, y + bh], fill=(50, 46, 60)); d.rectangle([x, y, x + int(bw * g / 100), y + bh], fill=WHITE if blink else col)
def label(im, t, t0, t1, text, xy, col=YEL, sc=6, target=None, cf=None):
    """a boxed joke label; optional arrow to a world point"""
    if not (t0 <= t < t1): return
    k = pop(t, t0, 0.18) * (1 - ss(t, t1 - 0.2, t1)); w_ = tw(text, sc); x, y = xy
    if x is None: x = 540 - w_ // 2
    x = max(40, min(1040 - w_, x))
    box(im, (x - 20, y - 18, x + w_ + 20, y + 7 * sc + 18), fill=(30, 26, 14), alpha=0.88 * k, edge=col)
    d = ImageDraw.Draw(im); ctext(d, text, y + int(10 * (1 - min(1, k * 2))), sc, col, o=3, x=x)
    if target is not None and cf is not None and k > 0.5:
        q = proj(cf, target)
        if q is not None and 0 <= q[0] < 1080 and 0 <= q[1] < 1920:
            sx, sy = x + w_ // 2, (y + 7 * sc + 18) if q[1] > y else (y - 18)
            d.line([sx, sy, q[0], q[1]], fill=col, width=6); d.ellipse([q[0] - 14, q[1] - 14, q[0] + 14, q[1] + 14], outline=col, width=5)
def stamp(im, t, cf, t0, t1, text, world, rot=10, col=RED, sc=8):
    if not (t0 <= t < t1): return
    q = proj(cf, world)
    if q is None: return
    k = pop(t, t0, 0.12); a = 1 - ss(t, t1 - 0.3, t1)
    w_ = tw(text, sc) + 60; h_ = 7 * sc + 50
    lay = Image.new('RGBA', (w_ + 20, h_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([10, 10, 10 + w_, 10 + h_], outline=col + (255,), width=10)
    look.draw_cells(d, look.text_cells(text, 40, 35, sc, col + (255,)), 0)
    z = 1.0 + 0.7 * (1 - k); lay = lay.resize((int(lay.size[0] * z), int(lay.size[1] * z)), Image.NEAREST).rotate(rot, expand=True, resample=Image.NEAREST)
    al = lay.split()[3].point(lambda v: int(v * a)); lay.putalpha(al)
    x = int(q[0] - lay.size[0] / 2); y = int(q[1] - lay.size[1] / 2)
    im.alpha_composite(lay, (max(0, min(1080 - lay.size[0], x)), max(0, min(1900 - lay.size[1], y))))
def card(im, t):
    if t < T_CARD: return
    k = sm(seg01(t, T_CARD, T_CARD + 0.35)); yoff = int(520 * (1 - k))
    x0, y0, x1 = 90, 1350 + yoff, 990
    box(im, (x0, y0, x1, y0 + 150), fill=(40, 22, 70), alpha=0.92, edge=PUR, ew=6)
    box(im, (x0, y0 + 180, x1, y0 + 330), fill=(60, 58, 70), alpha=0.92, edge=WHITE, ew=6)
    d = ImageDraw.Draw(im)
    ctext(d, TX['a'], y0 + 52, 6, WHT, o=4, x=x0 + 30)
    ctext(d, TX['b'], y0 + 232, 6, WHT, o=4, x=x0 + 30)
    ix = x1 - 82; iy = y0 + 40
    d.polygon([(ix, iy), (ix + 64, iy + 36), (ix, iy + 72)], fill=PUR)                       # play icon
    gx, gy = ix + 30, iy + 216                                                                 # white glove icon
    d.ellipse([gx - 26, gy - 18, gx + 26, gy + 34], fill=WHITE, outline=(20, 18, 28), width=3)
    for i, dx in enumerate((-20, -7, 6, 19)):
        d.rounded_rectangle([gx + dx - 6, gy - 46 + abs(dx) // 2, gx + dx + 6, gy - 6], 5, fill=WHITE, outline=(20, 18, 28), width=3)
    if t >= T_CARD + 0.5:
        ctext(d, TX['com'], y0 + 370, 7, YEL, o=4)
        ctext(d, TX['maj'], y0 + 450, 4, WHT, o=3)
def overlays(im, t, cf):
    d = ImageDraw.Draw(im); question(d, t); series_tag(d, t)
    counter(im, t); wall_bar(im, t, cf)
    label(im, t, 9.4, 13.0, TX['todo'], (80, 1000), target=A.todo_anchors()['sign'], cf=cf)
    stamp(im, t, cf, 10.1, 13.0, TX['prop'], A.castle_anchors(E.CASTLE)['prop'], rot=-8, col=RED, sc=9)
    label(im, t, SHUF[0] + 0.2, SHUF[1], TX['gap'], (None, 1480))
    label(im, t, JUMP[0] + 0.1, JUMP[1], TX['jump'], (None, 1480))
    label(im, t, GLIT[0] + 0.1, GLIT[1], TX['glitch'], (None, 1480))
    label(im, t, THROW[0] - 0.5, BURST + 0.9, TX['bomb'], (None, 1480), col=RED)
    if SIT[0] + 0.3 <= t < NOTICE:
        c = cast(t); q = proj(cf, c['kp']['_head'] + V((0, .45, 0)))
        if q is not None: label(im, t, SIT[0] + 0.3, NOTICE, TX['gave'], (int(q[0] - tw(TX['gave'], 6) / 2), int(max(300, q[1] - 60))), col=WHT, sc=6)
    if CHAIR[0] + 0.2 <= t < HIT + 0.6:
        q = proj(cf, cast(t)['mp']['_head'] + V((0, .5, 0)))
        if q is not None: label(im, t, CHAIR[0] + 0.2, HIT + 0.6, TX['brk'], (int(q[0] - tw(TX['brk'], 6) / 2), int(max(300, q[1] - 60))), col=WHT, sc=6)
    card(im, t)
SUBS = look.WordPop(SCR, LINES, W, H, S, {'N': (244, 240, 58)}, sub_y=0.64,
                    hil={'CASTLE', 'MARCEL', 'MARCEL.', 'FINISHED', 'GAP', 'CEILING', 'GLITCH', 'BOMB', 'BOXES', 'TWELVE', 'FINALLY', 'CASTLE.', 'FIRST.', 'REACHES'}) \
    if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=1.5 * SPEED, y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    for b in (B1, B2):
        if b <= t < b + 0.2: arr = fx.shake(arr, t, b, 0.18, 8 if b == B2 else 5)
    if BURST <= t < BURST + 0.25: arr = fx.flash(arr, t, BURST, 0.2, (255, 220, 160), 0.35)
    if HIT <= t < HIT + 0.3: arr = fx.shake(arr, t, HIT, 0.3, 10)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA'); overlays(im, t, cf)
    arr = np.asarray(im.convert('RGB')).astype(np.float32)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

SB = [int(round(x * FPS)) for x in (8.9, 17.6, 25.8, 33.0)]                 # 5 sequences (render_seq rule)
SEQS = [('s1', 0, SB[0]), ('s2', SB[0], SB[1]), ('s3', SB[1], SB[2]), ('s4', SB[2], SB[3]), ('s5', SB[3], N)]

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = [0.0, 0.45, 1.2, 2.8, 3.32, 3.9, 5.0, 6.0, 6.5, 7.5, 8.3, 9.2, 10.4, 11.9, 13.5, 14.6, 15.9, 18.3, 20.0, 22.3, 23.6,
                            26.2, 26.7, 27.2, 27.8, 28.6, 30.0, 31.6, 32.6, 33.5, 34.1, 34.5, 35.0, 35.6, 36.1, 36.5, 36.75, 36.9, 37.3, 38.0, 38.6, 39.5, round(DUR - 0.05, 2)]
    elif TEST == 'loop': ts = [round(DUR - 0.5, 2), round(DUR - 0.05, 2), 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_
    shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)):
        shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_iw.png')); print('test written', DUR, round(DUR / SPEED, 2)); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=n_, t0=a / FPS, t1=b / FPS, action=n_) for n_, a, b in SEQS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])
def world(t, cam=None, fov=None): return world_layers(t), None

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def music_cues():
    return [('meadow', 0.0, CROSS[0]), ('behind_wall', CROSS[0], SHUF[0]), ('gap', SHUF[0], JUMP[0]), ('jump', JUMP[0], GLIT[0]),
            ('glitch', GLIT[0], THROW[0]), ('box', THROW[0], LAST), ('exhausted', LAST, UP[0]), ('meadow', UP[0], HIT), ('choice', T_CARD, DUR)]
def sfx_cues():
    import examples.invisiblewall_sfx as IS
    C = IS.Cue
    c = [C('grass_step', 0.02, .32, -.35), C('grass_step', 0.24, .30, -.32)]
    for b in BONK_TIMES:
        c.append(C('helmet_bonk', b, .57 if b in (B1, B2, LAST) else .40, -.12))
    c += [C('glove_shimmer', B1 + 0.03, .36, 0.), C('glove_shimmer', B2 + 0.03, .33, 0.), C('mime_hmph', B2 + 0.15, .24, .18),
          C('grass_step', 2.4, .3, -.33), C('grass_step', 2.75, .26, -.3), C('grass_step', 3.05, .3, -.33), C('mime_breath', 7.4, .22, .22)]
    for cy in CYC: c += [C('grass_step', cy + 0.1, .22, -.3), C('grass_step', cy + 0.32, .22, -.3)]
    for i in range(int((SHUF[1] - SHUF[0]) / 0.42)): c.append(C('side_scuff', SHUF[0] + 0.2 + i * 0.42, .28, (-.2, .18)[i % 2]))
    c.append(C('mime_breath', LEAN1[0] + 0.1, .22, .18))
    for i in range(int((JUMP[1] - JUMP[0]) / JP)):
        c.append(C('jump_boing', JUMP[0] + i * JP + 0.05, .30 if i % 2 else .24, -.22))
        if i % 3 == 1: c.append(C('mime_hmph', JUMP[0] + i * JP + 0.25, .2, .17))
    for i in range(int((GLIT[1] - GLIT[0]) / GP)): c.append(C('forum_glitch', GLIT[0] + i * GP + 0.1, .26 if i % 2 == 0 else .18, .05))
    c += [C('fuse', THROW[0] - 0.2, .36, -.12), C('boxed_blast', BURST, .59, .14), C('mime_cough', BURST + 0.75, .25, .22),
          C('mime_cough', BURST + 1.5, .18, .22), C('mime_breath', SOOT[0] + 1.6, .16, .2),
          C('knight_sigh', LAST + 0.9, .39, -.23), C('armour_sit', SIT[0] + 0.6, .37, -.22), C('mime_sigh', RELX + 0.2, .26, .14)]
    c += [C('mime_breath', CHAIR[0] + 0.3, .26, .14), C('mime_hmph', CHAIR[1] + 0.2, .2, .14)]
    for i in range(int((RUN[1] - RUN[0]) / 0.2)): c.append(C('grass_step', RUN[0] + i * 0.2, .3, -.1 + 0.03 * i))
    c += [C('helmet_bonk', HIT - 0.02, .3, .05), C('cardboard_fall', HIT - 0.12, .4, .1), C('armour_sit', HIT + 0.05, .24, .05),
          C('mime_cough', HIT + 0.7, .2, .2), C('jump_boing', HIT + 0.45, .14, .05), C('mime_sigh', RISE[0] + 0.1, .24, .16),
          C('card_pop', T_CARD, .48, 0.)]
    return [x for x in c if 0 <= x.time < DUR]
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.invisiblewall_music as IM
    import examples.invisiblewall_sfx as IS
    s = Sound(DUR, loop=False, seed=94); sr = s.sr; n = s.n; t = s.t
    def fit(x):
        x = x.astype(float); return x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2))])
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    # meadow air (wind + birds) on the game side, it drops when the camera is behind the wall
    rng = np.random.default_rng(704)
    wind = sfx.bandpass(rng.normal(0, 1, n), 200, 1400) * 0.03 * (0.7 + 0.3 * np.sin(t * 0.9))
    side = np.clip(1 - np.clip((t - CROSS[0]) / (CROSS[1] - CROSS[0]), 0, 1) + np.clip((t - 38.6) / 0.6, 0, 1), 0.35, 1.0)
    FX = wind * side
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    drone = (IS.Drone(CROSS[0], HANG, .085, .14), IS.Drone(HANG, DUR, .11, .11))
    cf = fit(IS.mix(sfx_cues(), DUR, drone=drone))
    sc_ = IM.score(music_cues(), DUR, sr); mus = fit(sc_['music'] + sc_['stings'])
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'iw', f'{k_}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_)
        act = np.abs(a_) > 0.02 * np.abs(a_).max(); g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -14.0, 0.04, 0.3)
    mg = 0.08 + 0.34 * np.clip((gd - 0.2) / 0.8, 0, 1) ** 2
    cg = 0.12 + 0.88 * gd
    L = FX + mus[:, 0] * mg + cf[:, 0] * cg; R_ = np.roll(FX, 200) + mus[:, 1] * mg + cf[:, 1] * cg
    pk0 = max(np.abs(L).max(), 1e-6); gv = pk0 * float(os.environ.get('VGAIN', '2.1')) / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.08, length=1.0, decay=2.6)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'invisible_wall.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'iw')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
