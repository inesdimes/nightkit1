"""WHY DO DUNGEONS HAVE A SHOP BEFORE THE BOSS? - "Ten Potions" (Insert Disc 2, 5 Dec 2026). nightkit HD, 9:16, ONE take.
Brief: briefs/boss_shop.md (story Claude + Enes, test short 2/6). Kit: examples/bossshop_assets.py, bossshop_environment.py,
bossshop_music.py, bossshop_sfx.py (Codex, handoff briefs/handoffs/BOSSSHOP_HANDOFF.md). Voice: tools/tts/bs.py
(knight = Enes clone K, merchant = clone B +5 st, boss = clone B -4 st: the merchant IS the boss).
The knight (HP 12) buys a potion at the counter right before the boss door. The merchant's red tail wags under his cloak. Throne:
EMPTY. The boss bursts in from the side door, still wearing the fake moustache: "Nice mustache." One tail swipe: YOU DIED. The boss
sticks the moustache back on and runs the tunnel back to the counter; the knight respawns at the crystal and buys again.
Whisper: "Every hero dies here ten times. That's ten potions." Montage x8, the chest overflows, GOLD 0: "Hey! That's MY gold!"
-> "Only one hundred gold!" -> frame 0.
World (Codex set): +Z = the shop, -Z = the throne room, the boss door at Z=0.4. Times are BUILD seconds (1x); master SPEED 1.1x (Enes 5 Dec).
Stills: TEST=seq python examples/boss_shop.py -> test_bs.png"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, cta, face
import examples.bossshop_assets as A
import examples.bossshop_environment as E
import quest_egg_assets as QE

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.1                 # Enes 5 Dec: master at 1.1x
sm = motion.smooth
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def ss(t, a, b): return sm(seg01(t, a, b))
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def alerp(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def arc(p0, p1, h, u): return lerp3(p0, p1, u) + V((0, 4 * h * u * (1 - u), 0))
def keys(pts, t):
    """piecewise-linear [(t, value...)]"""
    if t <= pts[0][0]: return V(pts[0][1:], float)
    for (ta, *a), (tb, *b) in zip(pts, pts[1:]):
        if t < tb: return lerp3(a, b, seg01(t, ta, tb))
    return V(pts[-1][1:], float)

OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'bs', 'script.json')))

# =====================================================================================================================
#                                                      PATHS (arc length)
# =====================================================================================================================
class Path:
    def __init__(self, pts):
        self.p = [V(p, float) for p in pts]; seg = [np.linalg.norm(b - a) for a, b in zip(self.p, self.p[1:])]
        self.c = np.concatenate([[0.0], np.cumsum(seg)]); self.L = float(self.c[-1])
    def at(self, s):
        s = min(max(s, 0.0), self.L); i = min(int(np.searchsorted(self.c, s, 'right')) - 1, len(self.p) - 2)
        u = (s - self.c[i]) / max(1e-9, self.c[i + 1] - self.c[i]); return lerp3(self.p[i], self.p[i + 1], u)
    def yaw(self, s):
        a, b = self.at(s - 0.12), self.at(s + 0.12); return ang_to(a, b)
def rounded(pts, r=0.35, n=4):
    """polyline with rounded corners (quadratic fillets), so walks never snap their heading"""
    P_ = [V(p, float) for p in pts]; out = [P_[0]]
    for a, b, c in zip(P_, P_[1:], P_[2:]):
        da, dc = nz(b - a), nz(c - b); ra = min(r, 0.45 * np.linalg.norm(b - a)); rc = min(r, 0.45 * np.linalg.norm(c - b))
        p0, p2 = b - da * ra, b + dc * rc
        for i in range(n + 1):
            u = i / n; out.append((1 - u) ** 2 * p0 + 2 * u * (1 - u) * b + u * u * p2)
    out.append(P_[-1]); return out

# =====================================================================================================================
#                                                      PLACES
# =====================================================================================================================
K_START = V((1.25, 0.0, 5.55))                    # frame 0: staggering in (and where S10 leaves him)
K_SHOP = V((0.72, 0.0, 4.36))                      # in front of the counter, facing -Z
K_DOOR = V((-0.77, 0.0, 1.08))                    # in front of the boss door
K_THRONE = V((-0.72, 0.0, -3.45))                 # facing the throne
K_DEAD = V((-0.6, 0.0, -1.35))
K_SPAWN = V((-1.5, 0.0, 3.75))                    # next to the crystal
M_SHOP = V((1.54, 0.0, 2.66))                     # the merchant behind the counter, facing +Z
B_SEAT = V(E.THRONE_ACTOR)
B_STAND = V((-0.78, 0.0, -5.3))
COIN_SPOT = V((0.5, E.COUNTER_TOP + 0.012, 3.62))
HAND_OFF = V((0.95, 1.36, 3.72))                  # potion handoff over the counter's front edge
CHEST = V(E.CHEST)
JAR0 = V((2.17, E.COUNTER_TOP, 3.42)); JAR_FLOOR = V((2.75, 0.0, 3.95))       # v1: on the counter's end (the shelf is out of frame)
JAR_TOUCH = JAR0 + V((0.02, 0.24, -0.06))
TUN = list(E.TUNNEL_PATH)                         # throne side -> counter
PATH_IN = Path(rounded([M_SHOP] + TUN[::-1][1:]))                         # counter -> tunnel -> side door -> throne room
PATH_OUT = Path(rounded([B_STAND] + TUN[:-1] + [M_SHOP]))                 # throne -> side door -> tunnel -> counter
K_TO_DOOR = Path(rounded([K_SHOP, (-0.45, 0.0, 4.15), (-0.72, 0.0, 2.45), K_DOOR], 0.5, 6))   # v1 QA: round the counter's -X end
K_IN = Path([K_DOOR, (-0.75, 0.0, -0.6), K_THRONE])
K_SP_SHOP = Path(rounded([K_SPAWN, (0.2, 0.0, 4.6), K_SHOP], 0.6, 6))
K_M_DOOR = Path(rounded([K_SHOP, (-0.45, 0.0, 4.15), (-0.72, 0.0, 2.45), K_DOOR, (-0.77, 0.0, -0.25)], 0.45, 5))   # montage: into the doorway
M_TO_MOUTH = Path(rounded([M_SHOP] + TUN[::-1][1:4], 0.35))                # counter -> the tunnel mouth (+ 1 m inside)
MOUTH_TO_M = Path(rounded(TUN[-5:-1] + [M_SHOP], 0.35))

# =====================================================================================================================
#                                                      TIMELINE (build s)
# =====================================================================================================================
LINES = [('00', 0.1), ('01', 3.5), ('02', 8.45), ('03', 13.45), ('04', 16.85), ('05', 23.05), ('06', 28.05), ('07', 35.35),
         ('08', 38.45), ('09', 41.95), ('10', 44.25)]
T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def talking(t, k): return T0[k] <= t < tend(k)
def mouth_open(t, ks):
    """0..1 syllable flap from the word timings (no flap in the gaps between words)"""
    for k in ks:
        if talking(t, k):
            tt = t - T0[k]
            for a, b, _w in SCR.get('words', {}).get(k, [[0, SCR['dur'][k], '']]):
                if a - 0.02 <= tt < b: return 0.35 + 0.65 * abs(math.sin((tt - a) * 11.0 + 0.4))
            return 0.08
    return 0.0
DUR = 47.0; N = int(round(DUR * FPS))
T_ARRIVE = 2.85                                   # the knight reaches the counter
T_BELL = 2.62
# purchases: coin = the coin hits the counter (GOLD -100); take = potion into his hand; d0..d1 = drink (HP 100 at d1); toss = bottle over
# his shoulder; offer = the potion appears in the merchant's hand; grab = the merchant's left hand takes the coin; flick = coin into the chest
BUY1 = dict(offer=5.05, coin=5.95, take=6.3, d0=6.45, d1=7.05, toss=7.75, grab=7.55, flick=7.9, land=8.3)
BUY2 = dict(offer=25.9, coin=26.6, take=26.4, d0=26.85, d1=27.45, toss=27.95, grab=27.0, flick=27.25, land=27.6)
T_JOY = (7.05, 7.9); T_JAR_HIT = 7.42; T_JAR_LAND = 7.86
T_WALK1 = (8.9, 10.55); T_PUSH = (10.55, 11.3); T_DOOR_OPEN = (10.85, 11.3); T_WALK2 = (11.3, 12.85)
T_DUCK = 9.65; T_RUN1 = (9.75, 12.55); T_LEAP = (12.55, 13.2)
T_RIP = (18.75, 19.15); T_ROAR = (19.15, 19.55); T_SWIPE = (19.55, 19.9); T_HIT = 19.78
T_FLY = (19.78, 20.35); T_DIED = 19.85; T_FADE = (20.9, 21.25)
T_LOOK = (20.35, 20.75); T_STICK = (20.75, 21.15); T_RUN2 = (21.15, 23.0); T_SLIDE = (23.0, 23.3); T_SWAP2 = 23.18
T_DOOR_SHUT = (21.6, 22.2)
T_SPAWN1 = 22.25; T_WALK3 = (22.55, 24.6)
T_LEAN_W = (28.0, 28.4); T_WHISPER = (28.05, 34.0)
T_LIKE = 34.15
MT0 = 34.35; ML = [1.25, 1.05, 0.9, 0.8, 0.7, 0.62, 0.56, 0.52]; ML_LAST = 0.72
MCYC = []                                                                  # (start, length, buy number or None)
_c = MT0
for _i, _l in enumerate(ML): MCYC.append((_c, _l, _i + 3)); _c += _l
MCYC.append((_c, ML_LAST, None)); MT1 = _c + ML_LAST
T_SPAWN10 = MCYC[-1][0] + 0.48 * ML_LAST
T_WALK4 = (T_SPAWN10 + 0.2, 41.55); T_LEAN = (41.55, 41.95); T_STRAIGHT = (43.9, 44.25); T_BACK = (44.4, DUR)
T_FIX = (43.3, 43.75)                                                      # the merchant straightens his moustache
T_OFFER_END = 44.0
T_LID_SHUT = 45.3                                                          # the tail slams the chest lid (loop: frame 0 lid shut)
def mcyc(t):
    """(index, start, length, frac, buy) of the montage cycle at t, or None"""
    for i, (c0, L, b) in enumerate(MCYC):
        if c0 <= t < c0 + L: return i, c0, L, (t - c0) / L, b
    return None

# ---------------------------------------------------------------------------------------------------- the counts
def deaths_at(t):
    if t < T_DIED: return 0
    d = 1
    for i, (c0, L, b) in enumerate(MCYC):
        if t >= c0 + 0.36 * L: d = i + 2
    return d
def buys_at(t):
    n = 0
    if t >= BUY1['coin']: n = 1
    if t >= BUY2['coin']: n = 2
    for c0, L, b in MCYC:
        if b and t >= c0 + 0.84 * L: n = b
    return n
def gold_at(t): return 1000 - 100 * buys_at(t)
def hp_at(t):
    """HP in the HUD"""
    ev = [(0.0, 12), (BUY1['d1'], 100), (T_HIT, 0), (T_SPAWN1, 12), (BUY2['d1'], 100)]
    for c0, L, b in MCYC:
        ev += [(c0 + 0.36 * L, 0), (c0 + 0.48 * L, 12)]
        if b: ev.append((c0 + 0.96 * L, 100))
    v = 12
    for t0, x in ev:
        if t >= t0: v = x
    return v
def chest_fill(t):
    n = 0
    if t >= BUY1['land']: n = 1
    if t >= BUY2['land']: n = 2
    for c0, L, b in MCYC:
        if b and t >= c0 + 0.99 * L: n = b
    if t >= T_LEAN[0] - 0.01: n = 10
    return n / 10.0

# =====================================================================================================================
#                                                      KNIGHT
# =====================================================================================================================
def k_track(t):
    """(base, yaw, mode, phase) mode: stagger | stand | walk | push | fly | dead | gone | lean | back | run"""
    if t < T_ARRIVE:
        u = seg01(t, 0.0, T_ARRIVE); L = np.linalg.norm(K_SHOP - K_START); y = ang_to(K_START, K_SHOP)
        return lerp3(K_START, K_SHOP, u * (1.6 - 0.6 * u)), alerp(y, PI, ss(t, T_ARRIVE - 0.6, T_ARRIVE)), 'stagger', PI * L * u / (2 * 0.3)
    if t < T_WALK1[0]: return K_SHOP, PI, 'stand', 0.0
    if t < T_WALK1[1]:
        s = K_TO_DOOR.L * ss(t, *T_WALK1); return K_TO_DOOR.at(s), alerp(K_TO_DOOR.yaw(s), PI, 0.0), 'walk', PI * s / (2 * 0.36)
    if t < T_PUSH[1]: return K_DOOR, PI, 'push', 0.0
    if t < T_WALK2[1]:
        s = K_IN.L * ss(t, *T_WALK2); return K_IN.at(s), PI, 'walk', PI * s / (2 * 0.36)
    if t < T_FLY[0]: return K_THRONE, PI, 'stand', 0.0
    if t < T_FLY[1]:
        u = seg01(t, *T_FLY); return arc(K_THRONE, K_DEAD, 0.75, u), PI, 'fly', u
    if t < T_FADE[1]: return K_DEAD, PI, 'dead', 0.0
    if t < T_SPAWN1: return None, PI, 'gone', 0.0
    if t < T_WALK3[0]: return K_SPAWN, ang_to(K_SPAWN, K_SHOP), 'stand', 0.0
    if t < T_WALK3[1]:
        s = K_SP_SHOP.L * ss(t, *T_WALK3); y = K_SP_SHOP.yaw(s) if s < K_SP_SHOP.L - 0.3 else alerp(K_SP_SHOP.yaw(s), PI, seg01(s, K_SP_SHOP.L - 0.3, K_SP_SHOP.L))
        return K_SP_SHOP.at(s), y, 'stagger', PI * s / (2 * 0.3)
    if t < MT0: return K_SHOP, PI, 'stand', 0.0
    c = mcyc(t)
    if c:
        i, c0, L, f, b = c
        if f < 0.33: s = K_M_DOOR.L * sm(seg01(f, 0.0, 0.33)); return K_M_DOOR.at(s), K_M_DOOR.yaw(s), 'run', PI * s / (2 * 0.55)
        if f < 0.48: return None, PI, 'gone', 0.0
        if b is None or f < 0.5: return K_SPAWN, ang_to(K_SPAWN, K_SHOP), 'stand', 0.0
        if f < 0.8:
            s = K_SP_SHOP.L * sm(seg01(f, 0.5, 0.8)); return K_SP_SHOP.at(s), K_SP_SHOP.yaw(s), 'run', PI * s / (2 * 0.55)
        return K_SHOP, PI, 'stand', 0.0
    if t < T_WALK4[1]:
        s = K_SP_SHOP.L * ss(t, *T_WALK4); y = K_SP_SHOP.yaw(s) if s < K_SP_SHOP.L - 0.3 else alerp(K_SP_SHOP.yaw(s), PI, seg01(s, K_SP_SHOP.L - 0.3, K_SP_SHOP.L))
        if t < T_WALK4[0]: return K_SPAWN, ang_to(K_SPAWN, K_SHOP), 'stand', 0.0
        return K_SP_SHOP.at(s), y, 'stagger', PI * s / (2 * 0.3)
    if t < T_STRAIGHT[1]: return K_SHOP, PI, 'lean', 0.0
    if t < T_BACK[0]: return K_SHOP, PI, 'stand', 0.0
    u = ss(t, T_BACK[0], DUR); L = np.linalg.norm(K_START - K_SHOP)
    return lerp3(K_SHOP, K_START, u), alerp(PI, ang_to(K_START, K_SHOP), ss(t, DUR - 0.9, DUR)), 'back', -PI * L * u / (2 * 0.3)

def buy_list():
    """every purchase as one dict (montage purchases are short)"""
    out = [dict(BUY1, n=1, quick=False), dict(BUY2, n=2, quick=False)]
    for c0, L, b in MCYC:
        if b: out.append(dict(offer=c0 + 0.74 * L, coin=c0 + 0.84 * L, take=c0 + 0.86 * L, d0=c0 + 0.88 * L, d1=c0 + 0.96 * L, toss=c0 + 0.999 * L,
                              grab=None, flick=None, land=c0 + 0.99 * L, n=b, quick=True))
    return out
BUYS = buy_list()
def buy_at(t, pad=0.6):
    for B in BUYS:
        if B['offer'] - 0.1 <= t < B['toss'] + pad: return B
    return None

def stagger_mix(P, ph, k=1.0):
    """HP 12: hunched, the shield sagging, a lurching sway"""
    P['crouch'] = P.get('crouch', 0.0) + 0.1 * k; P['lean'] = P.get('lean', 0.06) + 0.2 * k
    P['side'] = 0.09 * k * math.sin(ph); P['twist'] = 0.08 * k * math.sin(ph)
    P['head'] = (0.08 * math.sin(ph * 0.5), -0.14 * k + 0.05 * math.sin(ph), 0.1 * k * math.sin(ph))
    P['brow'] = 0.7; P['eyes'] = 'half' if k > 0.5 else 'open'

def knight_pose(t):
    b, yaw, mode, ph = k_track(t)
    if b is None: return None
    hp = hp_at(t)
    P = dict(base=tuple(b), yaw=yaw, eyes='open', mouth='grit', brow=0.1, lean=0.05 + 0.012 * math.sin(t * 2.6), cape_t=t,
             cape_sway=0.2 * math.sin(t * 2.0), rpalm_local=False, lpalm_local=False, rgrip=0.8, lgrip=0.6,
             head=(0.06 * math.sin(t * 0.9), 0.03, 0.0), lh=(-0.3, 0.98, 0.16), lpole_c=(-1.0, -0.4, -0.1))
    weak = hp < 50
    spk = mouth_open(t, ('00', '02', '04', '09')) > 0.4
    if mode in ('stagger', 'back'):
        P.update(walk=ph, stride=0.3, lift=0.07); stagger_mix(P, ph)
    elif mode == 'walk':
        P.update(walk=ph, stride=0.36, lift=0.11, lean=0.1, mouth='smile', brow=-0.3)
        if weak: stagger_mix(P, ph, 0.6)
    elif mode == 'run':
        P.update(walk=ph, stride=0.55, lift=0.16, lean=0.25, mouth='grit' if weak else 'smile', brow=-0.2)
        P['rh'] = (0.28, 1.0 + 0.1 * math.sin(ph), 0.15 + 0.25 * math.sin(ph))
    elif mode == 'stand':
        P['crouch'] = 0.02
        if weak: stagger_mix(P, t * 3.0, 0.8)
        else: P.update(mouth='smile', brow=-0.35, lean=-0.02, head=(0.06 * math.sin(t * 0.9), 0.08, 0.0))
    elif mode == 'push':
        u = ss(t, T_PUSH[0], T_DOOR_OPEN[0] + 0.1); k2 = ss(t, T_DOOR_OPEN[0], T_DOOR_OPEN[1])
        P.update(lean=0.12 + 0.25 * u - 0.15 * k2, mouth='grit', brow=-0.2)
        _, g = E.door_leaves(0.0)
        P['rh_w'] = tuple(lerp3(lerp3(V((-1.05, 1.0, 1.0)), V(g['left']) + V((0, 0, 0.06)), u), V((-1.12, 1.35, 0.55)), k2))   # his right = world -X
        P['lh_w'] = tuple(lerp3(lerp3(V((-0.45, 1.0, 1.0)), V(g['right']) + V((0, 0, 0.06)), u), V((-0.42, 1.35, 0.55)), k2))
        P.pop('lh', None)
    elif mode == 'fly':
        u = ph; P.update(pitch=-1.3 * math.sin(PI * 0.5 * u), mouth='o', eyes='closed', brow=0.9, crouch=0.15)
        P['rh'] = (0.5, 1.6, 0.3); P['lh'] = (-0.5, 1.6, 0.3); P['rf'] = (0.15, 0.4, 0.3); P['lf'] = (-0.15, 0.3, 0.4)
    elif mode == 'dead':
        P.update(pitch=-1.45, mouth='o', eyes='closed', brow=0.0, crouch=0.0)
        P['base'] = tuple(V(b) + V((0, 0.16, 0))); P['rh'] = (0.45, 1.3, 0.05); P['lh'] = (-0.45, 1.3, 0.05)
    elif mode == 'lean':                                              # leans over the counter: his own purse on the gold
        k = ss(t, *T_LEAN) * (1 - ss(t, *T_STRAIGHT))
        P.update(crouch=0.08 * k, lean=0.05 + 0.55 * k, head=(0.0, -0.3 * k, 0.0), eyes='wide', brow=0.9, mouth='o')
        P['rh_w'] = tuple(lerp3(kl(P, 0.3, 1.0, 0.1), V((K_SHOP[0] - 0.28, E.COUNTER_TOP + 0.05, 3.72)), k))
        P['lh_w'] = tuple(lerp3(kl(P, -0.3, 1.0, 0.1), V((K_SHOP[0] + 0.3, E.COUNTER_TOP + 0.05, 3.72)), k)); P.pop('lh', None)
        if t > T0['09'] - 0.1: P.update(mouth='open' if spk else 'grit', brow=1.0, eyes='wide')
        if t > tend('09'): P.update(head=(0.0, 0.1 * k, 0.0), brow=1.0, mouth='grit')
    # the purchase (right hand): coin -> potion -> drink -> toss
    B = buy_at(t) if mode == 'stand' and np.linalg.norm(V(b) - K_SHOP) < 0.05 else None
    if B is not None:
        P = buy_hands(t, B, P)
    if mode in ('stand', 'stagger', 'walk', 'lean', 'back') and not P.get('_drink'):
        if spk: P['mouth'] = 'open'
    if T0['04'] - 0.6 < t < T_HIT and mode == 'stand':                # squints at the moustache
        P.update(eyes='half', brow=-0.6, mouth='open' if spk else 'grit', head=(0.0, 0.18, 0.12))
    if T0['03'] - 0.2 < t < T0['04'] - 0.6 and mode == 'stand': P.update(head=(0.0, 0.2, 0.0), eyes='wide', brow=0.7, mouth='o')
    return P

def kl(P, x, y, z):
    """knight-local point (local +X = his right, +Z = forward)"""
    return V(P['base'], float) * V((1, 0, 1)) + hd.Ry(P['yaw']) @ V((x, y, z))
def mouth_of(P):
    """approx. mouth (world) of the solved knight"""
    return V(P['_head']) + V(P['_RH']) @ V((0.0, -0.075, 0.1))

def buy_hands(t, B, P):
    """the right hand in a purchase; P['_drink'] marks the drink"""
    q = 0.25 if B['quick'] else 1.0
    if t < B['coin']:
        u = ss(t, B['coin'] - 0.5 * q, B['coin'] - 0.05 * q)
        P['rh_w'] = tuple(lerp3(kl(P, 0.28, 1.0, 0.12), COIN_SPOT + V((0, 0.06, 0.02)), u))
    elif t < B['take'] or B['take'] < B['coin']:
        pass
    if B['take'] - 0.35 * q <= t < B['d0'] and t >= B['coin'] - 0.05:
        u = ss(t, B['take'] - 0.35 * q, B['take']); P['rh_w'] = tuple(lerp3(COIN_SPOT + V((0, 0.12, 0.1)), HAND_OFF + V((0, -0.04, 0.05)), u))
        if t < B['coin']: P['rh_w'] = tuple(COIN_SPOT + V((0, 0.06, 0.02)))
    if B['d0'] <= t < B['d1'] + 0.25 * q:
        k = ss(t, B['d0'], B['d0'] + 0.25 * q) * (1 - ss(t, B['d1'], B['d1'] + 0.25 * q))
        fwd = V((math.sin(P['yaw']), 0.0, math.cos(P['yaw'])))
        P['head'] = (0.0, 0.42 * k, 0.0); P['lean'] = P.get('lean', 0.05) - 0.12 * k; P['crouch'] = 0.0
        P['_drink'] = k; P['eyes'] = 'closed' if k > 0.6 else P['eyes']; P['mouth'] = 'o' if k > 0.4 else P['mouth']
        mth = V(P['base']) + V((0, 1.62, 0)) + fwd * 0.12
        P['rh_w'] = tuple(lerp3(HAND_OFF + V((0, -0.04, 0.05)), mth + fwd * 0.17 + V((0, 0.1, 0)), k))
    if B['d1'] + 0.25 * q <= t < B['toss']:
        u = ss(t, B['d1'] + 0.25 * q, B['toss']); P['rh_w'] = tuple(lerp3(kl(P, 0.22, 1.35, 0.32), kl(P, 0.38, 1.8, -0.12), u))   # wind-up by his right shoulder
    if t >= B['d1']: P.update(mouth='smile', brow=-0.4)
    return P

_KP = {}
def knight_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        P = knight_pose(t)
        if P is None: _KP[t] = (None, [])
        else:
            P, Q = smooth_switch(t, lambda x, P_: pkey(P_, k_track(x)[2]) if P_ else None, knight_pose, A.knight)
            _KP[t] = (P, Q)
    return _KP[t]
def sword_back(P):
    """sheathed at his left hip (both hands are busy: shield arm + coins / potions)"""
    RW = V(P['_RW']); pel = V(P['_pel']); g = pel + RW @ V((-0.2, 0.08, 0.1)); d = RW @ nz(V((-0.15, -1.0, -0.55)))
    return hd.sword(tuple(g), d, RW @ V((1.0, 0, 0)), length=0.85)
def knight_layers(t, cam=None):
    P, Qk = knight_cache(t)
    if P is None: return []
    q = [Qk, sword_back(P)]
    left = hd.Ry(P['yaw']) @ V((-1.0, 0.0, 0.2))                         # the star faces out to his left, turned a little to the lens
    tocam = nz((V(cam) - V(P['_chest'])) * V((1, 0, 1))) if cam is not None else V((0, 0, 0))
    q.append(A.knight_shield(P, facing=nz(left + 0.7 * tocam)))
    if k_track(t)[2] not in ('fly', 'dead'):
        q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.26, y=0.006, color=(40, 42, 56)))
    return q

# =====================================================================================================================
#                                                      SMOOTH POSE SWITCHES (as in gorm.py)
# =====================================================================================================================
LIMBS = ('rh', 'lh', 'rf', 'lf', 'rh_w', 'lh_w', 'rf_w', 'lf_w', 'walk', 'pitch')
def pkey(P, mode): return (mode,) + tuple(k for k in LIMBS if P.get(k) is not None)
def smooth_switch(t, key_fn, pose_fn, build_fn, blend=0.2):
    """when the pose structure switches (mode or limb targets), hands + feet + spine glide from the old pose into the new one"""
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
    if np.linalg.norm(V(Po['base'], float) - V(P['base'], float)) > 0.6: return P, build_fn(P)       # a teleport (spawn), no glide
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

# =====================================================================================================================
#                                                      GRIMBOLD (merchant + boss)
# =====================================================================================================================
def m_runs(t):
    """the boss's runs: (path, s01, mode) or None"""
    if T_RUN1[0] <= t < T_RUN1[1]: return PATH_IN, ss(t, *T_RUN1), 'crawl' if t < 10.6 else 'run'
    if T_RUN2[0] <= t < T_RUN2[1]: return PATH_OUT, seg01(t, *T_RUN2) ** 1.1, 'run'
    c = mcyc(t)
    if c:
        i, c0, L, f, b = c
        if 0.16 <= f < 0.32: return M_TO_MOUTH, sm(seg01(f, 0.16, 0.32)), 'crawl'
        if 0.5 <= f < 0.68: return MOUTH_TO_M, sm(seg01(f, 0.5, 0.68)), 'run'
    return None
def m_away(t):
    """True while the merchant is out of the shop (the cloak hangs on its peg)"""
    if T_DUCK + 0.1 <= t < T_SWAP2: return True
    c = mcyc(t)
    return bool(c and 0.14 <= c[3] < 0.70)
def m_disguise(t):
    if T_DUCK + 0.1 <= t < T_SWAP2: return 0.0
    c = mcyc(t)
    if c and 0.14 <= c[3] < 0.70: return 0.0
    return 1.0
def m_mustache_tilt(t):
    if t < T_STICK[1]: return 0.0
    if t >= T_FIX[0]: return 0.55 * (1 - ss(t, T_FIX[0] + 0.15, T_FIX[1]))
    return 0.55
def wag(t):
    """tail_wag phase: lazy, wild with joy after each sale"""
    joy = win(t, T_JOY[0], T_JOY[1], 0.15) + win(t, BUY2['d1'], BUY2['d1'] + 0.7, 0.15)
    for B in BUYS[2:]: joy += win(t, B['d1'], B['d1'] + 0.25, 0.05)
    return t * 2.2 + 9.0 * integ_joy(t), min(1.0, joy)
_JOY = None
def integ_joy(t):
    """integral of the joy window so the wag speeds up without jumping"""
    global _JOY
    if _JOY is None:
        ts = np.arange(-1.0, DUR + 1.0, 1 / 96.0); j = np.zeros_like(ts)
        for i, x in enumerate(ts):
            v = win(x, T_JOY[0], T_JOY[1], 0.15) + win(x, BUY2['d1'], BUY2['d1'] + 0.7, 0.15)
            for B in BUYS[2:]: v += win(x, B['d1'], B['d1'] + 0.25, 0.05)
            j[i] = min(1.0, v)
        _JOY = (ts, np.cumsum(j) / 96.0)
    return float(np.interp(t, *_JOY))

_BP_RAW = A.boss_pose
def _named_pose(mode, *a, **k):
    P = _BP_RAW(mode, *a, **k); P['mode_'] = mode; return P
A.boss_pose = _named_pose
def boss_pose(t):
    """(P, kw for A.boss) or None while he is hidden in the tunnel / throne room off camera"""
    d = m_disguise(t); tilt = m_mustache_tilt(t); ph, joy = wag(t)
    kw = dict(disguise=d, mustache=1.0, mustache_tilt=tilt, cloak_scrap=0.0, tail_wag=ph, tail_swipe=0.0, tail_target=None)
    run = m_runs(t)
    spk = mouth_open(t, ('01', '03', '05', '06', '07', '08', '10'))
    if run:
        path, u, mode = run; s = path.L * u; b = path.at(s); yaw = path.yaw(s)
        P = A.boss_pose(mode, tuple(b), yaw, t=t * (1.3 if mode == 'run' else 1.0), u=0, disguise=d)
        if d < 0.5: kw['cloak_scrap'] = 1.0
        expr = 'pant'
    elif T_LEAP[0] <= t < T_LEAP[1]:
        u = seg01(t, *T_LEAP); p0 = PATH_IN.at(PATH_IN.L); b = arc(p0, B_SEAT, 0.7, sm(u))
        P = A.boss_pose('leap', tuple(b), alerp(PATH_IN.yaw(PATH_IN.L), 0.0, sm(u)), t=t, u=u); kw['cloak_scrap'] = 1.0; expr = 'pant'
    elif T_LEAP[1] <= t < T_RIP[0]:
        P = A.boss_pose('pant', tuple(B_SEAT), 0.0, t=t); kw['cloak_scrap'] = 1.0; expr = 'pant'
        if t < T_LEAP[1] + 0.25: P['crouch'] = P['crouch'] - 0.15 * (1 - seg01(t, T_LEAP[1], T_LEAP[1] + 0.25))
    elif T_RIP[0] <= t < T_ROAR[0]:
        u = seg01(t, *T_RIP); P = A.boss_pose('rip', tuple(B_SEAT), 0.0, t=t, u=u); kw['cloak_scrap'] = 1.0; expr = 'pant'
        if u > 0.45: kw['mustache'] = 0.0
    elif T_ROAR[0] <= t < T_SWIPE[1] + 0.5:
        k = ss(t, T_ROAR[0], T_ROAR[1]); b = lerp3(B_SEAT, B_STAND, k)
        if t < T_SWIPE[0]: P = A.boss_pose('roar', tuple(b), 0.0, t=t)
        else:
            u = seg01(t, *T_SWIPE); P = A.boss_pose('swipe', tuple(b), -0.5 * sm(u), t=t, u=u)
            kw['tail_swipe'] = sm(min(1.0, u * 1.25)) * (1 - ss(t, T_SWIPE[1] + 0.1, T_SWIPE[1] + 0.5))
            hit = V(K_THRONE) + V((0.0, 1.25, 0.0))
            kw['tail_target'] = tuple(hit) if u > 0.4 and t < T_SWIPE[1] + 0.1 else None
        kw['mustache'] = 0.0; kw['cloak_scrap'] = 1.0; P['rfingers'] = 'pinch'; expr = 'roar'
    elif T_SWIPE[1] + 0.5 <= t < T_RUN2[0]:
        P = A.boss_pose('idle', tuple(B_STAND), 0.0, t=t); kw['cloak_scrap'] = 1.0; expr = 'pant'
        P['head'] = (0.6 * math.sin(PI * seg01(t, *T_LOOK) * 2), 0.0, 0.0)          # looks left, right
        if t < T_STICK[0] + 0.25: kw['mustache'] = 0.0
        k = win(t, T_STICK[0] - 0.1, T_STICK[1], 0.2)
        P['rh'] = tuple(lerp3((0.45, 1.25, 0.35), (0.12, 2.1, 0.32), k)); P['rfingers'] = 'pinch'
    elif T_SLIDE[0] <= t < T_SLIDE[1] + 0.2 and t < T_SWAP2 + 0.15:
        u = seg01(t, *T_SLIDE); P = A.boss_pose('slide', tuple(M_SHOP), 0.0, t=t, u=u); expr = 'pant'
    elif m_away(t):
        return None
    else:
        P, expr = merchant_pose(t, d)
        k = win(t, T_JAR_HIT - 0.32, T_JAR_HIT + 0.22, 0.12)
        if k > 0: kw['tail_target'] = tuple(lerp3(V((2.95, 0.9, 3.05)), JAR_TOUCH, k))
        if T_LID_SHUT - 0.35 <= t < T_LID_SHUT + 0.3:                        # the tail slams the lid
            k2 = win(t, T_LID_SHUT - 0.35, T_LID_SHUT + 0.3, 0.15); kw['tail_target'] = tuple(lerp3(V((1.0, 0.95, 2.4)), CHEST + V((0.1, 1.05, -0.1)), k2))
    if d >= 0.5 and m_away(t) is False and not run: pass
    kw_expr = expr
    P['expression'] = kw_expr
    pre, ov = {'grin': ('smug', dict(open=.16, smR=.77, smL=.55)), 'roar': ('angry', dict(open=.94, jaw=.65)),
               'pant': ('neutral', dict(open=.48, round=.65, eyesR=.7, eyesL=.7, cheekR=.44, cheekL=.44)),
               'whisper': ('smug', dict(open=.21, round=.47)), 'neutral': ('neutral', dict(open=.04))}[kw_expr]
    ov = dict(ov)
    if spk > 0: ov['open'] = max(0.1, 0.12 + 0.6 * spk) if kw_expr != 'roar' else ov['open']
    elif kw_expr == 'pant': ov['open'] = 0.3 + 0.25 * abs(math.sin(t * 9))
    P['face'] = face.expr(pre, **ov)
    P['kw'] = kw
    return P

def merchant_pose(t, d):
    """behind the counter: wave, bell, rub, offer, grab, flick, whisper, the montage idle"""
    b = tuple(M_SHOP); expr = 'grin'
    pant_k = 1.0 if T_SWAP2 <= t < T_FIX[0] else 0.0
    if t < 0.75:                                                      # the loop: the potion offer of S10 lowers, then the wave
        P = A.boss_pose('offer', b, 0.0, t=t, u=1.0 - ss(t, 0.25, 0.75), disguise=d)
        if t > 0.5: P = A.boss_pose('wave', b, 0.0, t=t, disguise=d)
    elif t < T_BELL - 0.45: P = A.boss_pose('wave', b, 0.0, t=t, disguise=d)
    elif t < T_BELL + 0.35:
        u = ss(t, T_BELL - 0.45, T_BELL) * (1 - ss(t, T_BELL + 0.05, T_BELL + 0.35)); P = A.boss_pose('bell', b, 0.0, t=t, u=1 - u, disguise=d)
        P['rh_w'] = tuple(lerp3(V(E.SHOP_BELL) + V((0.05, 0.42, 0.0)), V(E.SHOP_BELL) + V((0, 0.17, 0)), u)); P.pop('rh', None)
    elif t < BUY1['offer'] - 0.3: P = A.boss_pose('rub', b, 0.0, t=t, disguise=d)
    elif t < T_JOY[0]:
        u = ss(t, BUY1['offer'] - 0.3, BUY1['offer'] + 0.2) * (1 - ss(t, BUY1['take'], BUY1['take'] + 0.35))
        P = A.boss_pose('offer', b, 0.0, t=t, u=u, disguise=d)
        P['rh_w'] = tuple(lerp3(V((1.95, 0.95, 3.0)), HAND_OFF + V((0.08, -0.02, -0.02)), u)); P.pop('rh', None)
    elif t < T_DUCK:
        P = A.boss_pose('rub', b, 0.0, t=t, disguise=d)
        if t < T_JOY[1]: P['head'] = (0.25 * math.sin(t * 9), 0.12, 0.1 * math.sin(t * 7))   # giddy
        if T_JAR_HIT + 0.35 < t < T_JAR_HIT + 0.9: P['head'] = (0.7, 0.05, 0.0); expr = 'neutral'   # looks at the smashed jar
        P = coin_hands(t, BUY1, P)
        if t > T_WALK1[0] + 0.1: P = A.boss_pose('wave', b, 0.0, t=t, disguise=d)
    elif t < T_SWAP2 + 0.15 or (T_DUCK <= t < T_DUCK + 0.1):
        P = A.boss_pose('slide', b, 0.0, t=t, u=1.0, disguise=d); P['crouch'] = 0.75
    elif t < BUY2['offer'] - 0.3:
        P = A.boss_pose('rub', b, 0.0, t=t, disguise=d); expr = 'pant'
        if t < T_SWAP2 + 0.5: P['crouch'] = lerp(0.75, P['crouch'], ss(t, T_SWAP2 + 0.15, T_SWAP2 + 0.5))
    elif t < T_LEAN_W[0]:
        u = ss(t, BUY2['offer'] - 0.3, BUY2['offer']) * (1 - ss(t, BUY2['take'], BUY2['take'] + 0.3))
        P = A.boss_pose('offer', b, 0.0, t=t, u=u, disguise=d); expr = 'pant'
        P['rh_w'] = tuple(lerp3(V((1.95, 0.95, 3.0)), HAND_OFF + V((0.08, -0.02, -0.02)), u)); P.pop('rh', None)
        P = coin_hands(t, BUY2, P)
    elif t < MT0:                                                     # the whisper: leans to the lens, hand at his mouth
        u = ss(t, *T_LEAN_W) * (1 - ss(t, T_WHISPER[1] - 0.2, MT0))
        P = A.boss_pose('whisper', b, 0.0, t=t, disguise=d) if u > 0.02 else A.boss_pose('rub', b, 0.0, t=t, disguise=d)
        if u > 0.02:
            P['crouch'] = lerp(0.47, P['crouch'], u); P['lean'] = lerp(0.35, P['lean'], u)
        expr = 'whisper' if talking(t, '06') else 'grin'
    elif t < MT1:
        c = mcyc(t); f = c[3] if c else 0.0
        if f < 0.12 or f >= 0.72:
            if c[4] and 0.74 <= f < 0.88: P = A.boss_pose('offer', b, 0.0, t=t, u=ss(f, 0.74, 0.8), disguise=d)
            else: P = A.boss_pose('rub', b, 0.0, t=t * 1.6, disguise=d)
        else: P = A.boss_pose('slide', b, 0.0, t=t, u=1.0, disguise=d); P['crouch'] = 0.75
        expr = 'pant'
    elif t < T_SPAWN10 + 0.3:
        P = A.boss_pose('rub', b, 0.0, t=t, disguise=d); expr = 'pant'
    elif t < T_FIX[0]:
        P = A.boss_pose('rub', b, 0.0, t=t, disguise=d); expr = 'grin'
        if T0['09'] < t: P['head'] = (0.0, 0.05, 0.08)
    elif t < T_OFFER_END:
        k = win(t, T_FIX[0], T_FIX[1] + 0.1, 0.18); P = A.boss_pose('rub', b, 0.0, t=t, disguise=d)
        P['rh'] = tuple(lerp3(P['rh'], (0.12, 1.98, 0.38), k)); P['rfingers'] = 'pinch' if k > 0.5 else P.get('rfingers', 'relaxed')
    else:
        P = A.boss_pose('offer', b, 0.0, t=t, u=ss(t, T_OFFER_END, T_OFFER_END + 0.5), disguise=d)
    if pant_k and expr == 'grin' and t < MT0: expr = 'pant'
    return P, expr

def coin_hands(t, B, P):
    """left hand: grab the coin off the counter, flick it back over the shoulder into the chest"""
    if B.get('grab') is None: return P
    a, f = B['grab'], B['flick']
    if a - 0.35 <= t < f + 0.3:
        k1 = ss(t, a - 0.35, a); k2 = ss(t, a + 0.05, f); k3 = ss(t, f, f + 0.3)
        p = lerp3(V((1.0, 1.15, 3.0)), COIN_SPOT + V((0.02, 0.04, -0.03)), k1)
        p = lerp3(p, V((1.15, 1.75, 2.75)), k2); p = lerp3(p, V((1.05, 1.15, 2.85)), k3)
        P['lh_w'] = tuple(p); P.pop('lh', None); P['lfingers'] = 'pinch' if k1 > 0.5 and k3 < 0.5 else 'relaxed'
    return P

def boss_key(t, P):
    if P is None: return None
    run = m_runs(t)
    return pkey(P, (run[2] if run else P.get('mode_', 'x')) + str(round(P['kw']['disguise'])) + ('f' if T_FIX[0] <= t < T_OFFER_END else ''))
_BP = {}
def boss_cache(t):
    if t not in _BP:
        if len(_BP) > 64: _BP.pop(next(iter(_BP)))
        P = boss_pose(t)
        if P is None: _BP[t] = (None, [])
        else:
            def build(P_): return A.boss(P_, **P_['kw'])
            P, Q = smooth_switch(t, boss_key, boss_pose, build)
            _BP[t] = (P, Q)
    return _BP[t]
def boss_layers(t):
    P, Q = boss_cache(t)
    if P is None: return []
    q = [Q]
    if P['kw']['mustache'] == 0.0 and T_RIP[0] + 0.1 < t < T_STICK[0] + 0.25:          # the ripped moustache, pinched in his hand
        q.append(A.mustache(P['mustache_in_hand'], P['_RH'], tilt=0.4))
    if T_STICK[0] <= t < T_STICK[0] + 0.25 and P['kw']['mustache'] == 0.0:
        q.append(A.mustache(P['mustache_in_hand'], P['_RH'], tilt=0.55))
    if not m_runs(t) and not (T_LEAP[0] <= t < T_RIP[0] + 0.4):
        q.append(QE.contact_shadow(P['base'][0], P['base'][2], 0.5, 0.4, y=0.006, color=(40, 42, 56)))
    return q

# =====================================================================================================================
#                                                      PROPS
# =====================================================================================================================
def potion_layers(t):
    q = []
    B = buy_at(t, pad=1.4)
    if B is None: return q
    Pk = knight_cache(t)[0]; Pm = boss_cache(t)[0]
    if t < B['take']:
        if Pm is not None and t >= B['offer'] and Pm.get('_rgrip') is not None and not m_away(t):
            q.append(A.potion(Pm['_rgrip'], hd.Ry(0.4), 1.0))
    elif t < B['toss'] and Pk is not None:
        fill = 1.0 - seg01(t, B['d0'] + 0.1 * (0.25 if B['quick'] else 1), B['d1'])
        k = Pk.get('_drink', 0.0)
        fwd = V((math.sin(Pk['yaw']), 0.0, math.cos(Pk['yaw'])))
        ax = nz(lerp3(V((0, 1.0, 0)), nz(-fwd * 0.8 + V((0, -0.75, 0))), k))
        x_ = nz(np.cross(ax, fwd)) if np.linalg.norm(np.cross(ax, fwd)) > 1e-3 else V((1.0, 0, 0)); R = np.column_stack((x_, ax, np.cross(x_, ax)))
        q.append(A.potion(Pk['_rgrip'], R, fill))
    elif not B['quick'] and t < B['toss'] + 0.9:                              # the empty bottle over his shoulder -> smash
        P0 = knight_cache(B['toss'] - 1e-3)[0]
        if P0 is None: return q
        u = seg01(t, B['toss'], B['toss'] + 0.55); land = kl(P0, 0.55, 0.04, -1.15)
        if u < 1: q.append(A.potion(arc(V(P0['_rgrip']), land, 0.6, u), hd.Rx(7 * u) @ hd.Rz(3 * u), 0.0))
        else: q.append(fx.puff(t, B['toss'] + 0.55, tuple(land), life=0.35, n=8, r=0.25, col=(170, 230, 190), seed=11))
    return q

def coin_layers(t):
    q = []
    for B in BUYS:
        if B['quick']:
            if B['coin'] - 0.05 <= t < B['coin'] + 0.12: q.append(A.coin_stack(COIN_SPOT, 2))
            continue
        Pk = knight_cache(t)[0]
        if B['coin'] - 0.5 <= t < B['coin'] and Pk is not None:           # in the knight's right hand
            q.append(A.coin(V(Pk['_rgrip']) + V((0, -0.02, 0)), hd.Rx(0.4)))
        elif B['coin'] <= t < B['grab']:
            q.append(A.coin_stack(COIN_SPOT, 3) if t > B['coin'] + 0.05 else A.coin_stack(COIN_SPOT + V((0, 0.1 * (1 - seg01(t, B['coin'], B['coin'] + 0.05)), 0)), 3))
        elif B['grab'] <= t < B['flick']:
            Pm = boss_cache(t)[0]
            if Pm is not None: q.append(A.coin_stack(V(Pm['_lgrip']), 3))
        elif B['flick'] <= t < B['land']:
            Pm = boss_cache(B['flick'])[0]
            if Pm is None: continue
            u = seg01(t, B['flick'], B['land']); q.append(A.coin_stack(arc(V(Pm['_lgrip']), CHEST + V((0, 0.55, 0)), 0.45, u), 3, hd.Rx(9 * u)))
    return q

def jar_state(t):
    """(pos, R, broken)"""
    if t < T_JAR_HIT or t >= DUR - 0.3: return JAR0, np.eye(3), 0.0
    if t >= 12.0: return JAR0, np.eye(3), 0.0 if t >= 22.0 else None   # (swept up off camera; back for the second visit)
    if t < T_JAR_LAND:
        u = seg01(t, T_JAR_HIT, T_JAR_LAND); p = lerp3(JAR0, JAR_FLOOR, u) + V((0, 0.12 * math.sin(PI * u) - 0.0, 0)); p[1] = lerp(JAR0[1], 0.0, u * u)
        return p, hd.Rz(2.2 * u) @ hd.Rx(-0.8 * u), 0.0
    return JAR_FLOOR, np.eye(3), seg01(t, T_JAR_LAND, T_JAR_LAND + 0.5)
def jar_layers(t):
    s = jar_state(t)
    if s[2] is None: return []
    p, R, br = s
    if br >= 1.0: return [A.jar(p, 1.0, rotation=R)]
    return [A.jar(p, br, rotation=R)]

def lid_amt(t):
    """the chest lid: open for each coin flick, open for the whole montage + reveal; the tail slams it shut before the loop"""
    k = max(win(t, BUY1['grab'], BUY1['land'] + 0.5, 0.2), win(t, BUY2['grab'] - 0.1, BUY2['land'] + 0.5, 0.2))
    if MT0 - 0.3 <= t: k = max(k, ss(t, MT0 - 0.3, MT0) * (1 - ss(t, T_LID_SHUT, T_LID_SHUT + 0.18)))
    return k
def door_amt(t):
    a = ss(t, *T_DOOR_OPEN) * (1 - ss(t, *T_DOOR_SHUT))
    c = mcyc(t)
    if c: a = max(a, ss(c[3], 0.2, 0.3) * (1 - ss(c[3], 0.42, 0.5)))
    return a
def crystal_amt(t):
    k = win(t, T_SPAWN1 - 0.25, T_SPAWN1 + 0.6, 0.15)
    for c0, L, b in MCYC: k = max(k, win(t, c0 + 0.44 * L, c0 + 0.56 * L, 0.04))
    return k

# =====================================================================================================================
#                                                      CAMERA (one take)
# =====================================================================================================================
CK = {                                                                     # key cameras (pos, target, hfov)
    'open': (V((2.62, 1.58, 7.22)), V((1.3, 1.35, 3.4)), 50),           # Codex's frame 1: the knight right foreground, the tail left
    'counter': (V((2.45, 1.78, 6.55)), V((1.25, 1.42, 3.3)), 46),         # push in on the purchase (the tail + shelf in frame)
    'door': (V((1.55, 2.05, 5.4)), V((-0.6, 1.45, 0.6)), 48),             # behind the knight on his way to the door; the counter left
    'thr_in': (V((-0.3, 1.95, 1.9)), V((-0.78, 1.25, -5.6)), 44),         # over his shoulder through the door: the EMPTY throne
    'throne': (V((0.35, 1.55, -1.75)), V((-0.85, 1.75, -5.5)), 46),       # the knight foreground, the boss big
    'respawn': (V((0.1, 2.35, 8.6)), V((-0.15, 1.15, 3.0)), 50),          # crystal + counter
    'whisper': (V((1.95, 1.75, 6.0)), V((1.42, 1.72, 2.8)), 38),        # the merchant leans into the lens
    'montage': (V(E.MONTAGE_CAMERA[0]), V(E.MONTAGE_CAMERA[1]), E.MONTAGE_CAMERA[2]),
    'chest': (V((0.0, 2.75, 5.05)), V((0.62, 0.6, 2.45)), 46),            # over the knight's shoulder into the overflowing chest
}
CAMKEYS = [(0.0, 'open'), (5.0, 'open'), (5.8, 'counter'), (8.5, 'counter'), (9.6, 'door'), (10.6, 'door'), (11.6, 'thr_in'), (12.9, 'thr_in'),
           (13.5, 'throne'), (20.4, 'throne'), (T_RUN2[0], 'run'), (22.75, 'run'), (23.5, 'respawn'), (24.3, 'respawn'), (25.2, 'counter'), (27.7, 'counter'),
           (28.4, 'whisper'), (33.8, 'whisper'), (34.45, 'montage'), (MT1, 'montage'), (41.2, 'chest'), (43.6, 'chest'), (45.1, 'open'), (DUR, 'open')]
S_SD = float(PATH_OUT.c[2])                                                  # arc length at the side door
def cam_run(t):
    """the tunnel follow: the throne camera pans after him, then chases him through the side door, 2 m behind + above"""
    tt = min(max(t, T_RUN2[0]), T_RUN2[1] - 1e-3); u = seg01(tt, *T_RUN2) ** 1.1; s = PATH_OUT.L * u
    b = PATH_OUT.at(s); ahead = PATH_OUT.at(min(PATH_OUT.L, s + 1.6)); lag = 2.0
    if s - lag < S_SD:
        vant = cam_key('throne', T_RUN2[0])[0]; w = sm(seg01(s, 0.0, S_SD + lag)); pos = lerp3(vant, PATH_OUT.at(S_SD) + V((0, 2.0, 0)), w)
    else: pos = PATH_OUT.at(s - lag) + V((0, 2.0, 0))
    return pos, ahead * 0.4 + b * 0.6 + V((0, 1.15, 0)), lerp(46, 58, sm(seg01(s, 0.0, S_SD + lag)))
def cam_key(nm, t):
    if nm == 'run': return cam_run(t)
    p, g, f = CK[nm]; d = V((0.04 * math.sin(t * 0.5), 0.03 * math.sin(t * 0.7), 0.04 * math.cos(t * 0.45)))
    if nm == 'open':
        tt = t if t < 20 else t - DUR                                    # slow push-in (continuous through the loop)
        p = p + V((-0.05, 0.0, -0.28)) * seg01(tt, -3.0, 5.0)
    if nm == 'throne': p = p + V((-0.25, 0.05, -0.3)) * ss(t, 13.5, 18.7) + V((0.15, 0.0, 0.45)) * ss(t, T_SWIPE[0], T_FLY[1])
    if nm == 'whisper': p = p + V((-0.05, 0.05, -0.7)) * ss(t, 28.4, 33.0)
    if nm == 'montage': p = p + V((0.25 * math.sin(t * 0.9), 0.05 * math.sin(t * 1.3), 0.0))
    if nm == 'chest': p = p + V((0, -0.1, -0.2)) * ss(t, 41.2, 43.4)
    return p + d, g, f
def cam_shot(t):
    for (ta, a), (tb, b) in zip(CAMKEYS, CAMKEYS[1:]):
        if ta <= t < tb:
            if a == b: return cam_key(a, t)
            w = ss(t, ta, tb); pa, ga, fa = cam_key(a, t); pb, gb, fb = cam_key(b, t)
            return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_key('open', t)

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def world_layers(t, cam=None):
    L = [E.dungeon_environment(t, door=door_amt(t), crystal=crystal_amt(t), fill=chest_fill(t), lid=lid_amt(t),
                               bell=win(t, T_BELL - 0.05, T_BELL + 0.25, 0.08), jar_present=False, hanging_cloak=m_away(t))]
    L += knight_layers(t, cam) + boss_layers(t) + potion_layers(t) + coin_layers(t) + jar_layers(t)
    if BUY1['d1'] <= t < BUY1['d1'] + 1.2: L.append(fx.heal(t, BUY1['d1'], tuple(K_SHOP + V((0, 1.1, 0))), life=1.1, n=12, r=0.5))
    if BUY2['d1'] <= t < BUY2['d1'] + 1.2: L.append(fx.heal(t, BUY2['d1'], tuple(K_SHOP + V((0, 1.1, 0))), life=1.1, n=12, r=0.5))
    for B in BUYS[2:]:
        if B['d1'] <= t < B['d1'] + 0.45: L.append(fx.heal(t, B['d1'], tuple(K_SHOP + V((0, 1.1, 0))), life=0.45, n=8, r=0.4))
    if T_HIT <= t < T_HIT + 0.4: L.append(fx.sparks(t, T_HIT, tuple(K_THRONE + V((0, 1.25, 0))), life=0.35, n=14, r=0.5, seed=8))
    if T_FADE[0] <= t < T_FADE[1] + 0.6: L.append(fx.puff(t, T_FADE[0], tuple(K_DEAD + V((0, 0.3, 0))), life=0.8, n=14, r=0.6, col=(220, 60, 60), seed=3))
    if T_SPAWN1 - 0.1 <= t < T_SPAWN1 + 0.7: L.append(fx.puff(t, T_SPAWN1 - 0.1, tuple(K_SPAWN + V((0, 0.9, 0))), life=0.7, n=14, r=0.6, col=(150, 220, 255), seed=4))
    for tp, p in ((T_DUCK + 0.05, M_SHOP + V((0, 0.9, 0.2))), (T_SWAP2 - 0.05, M_SHOP + V((0, 0.9, 0.2))), (T_LEAP[1], B_SEAT + V((0, 0.3, 0.3)))):
        if tp <= t < tp + 0.55: L.append(fx.puff(t, tp, tuple(p), life=0.5, n=12, r=0.55, col=(200, 190, 170), seed=5))
    for c0, Lc, b in MCYC:
        for tp, p, col in ((c0 + 0.14 * Lc, M_SHOP + V((0, 0.9, 0.2)), (200, 190, 170)), (c0 + 0.70 * Lc, M_SHOP + V((0, 0.9, 0.2)), (200, 190, 170)),
                           (c0 + 0.47 * Lc, K_SPAWN + V((0, 0.9, 0)), (150, 220, 255))):
            if tp <= t < tp + 0.3: L.append(fx.puff(t, tp, tuple(p), life=0.3, n=8, r=0.45, col=col, seed=6))
    return [l for l in L if l]
def red_flash(t):
    """the death inside the throne room, seen through the door"""
    k = 0.0
    if T_HIT - 0.02 <= t < T_HIT + 0.5: k = 1 - seg01(t, T_HIT, T_HIT + 0.5)
    for c0, L, b in MCYC: k = max(k, win(t, c0 + 0.33 * L, c0 + 0.45 * L, 0.03))
    return k
def lights_for(t):
    ex = []
    rf = red_flash(t)
    if rf > 0: ex.append(((-0.78, 2.2, -2.5), (255, 40, 40), 3.5 * rf))
    if t < BUY1['d1'] + 1.0 and t >= BUY1['d1']: ex.append((tuple(K_SHOP + V((0, 1.3, 0.4))), (120, 255, 140), 2.0 * (1 - seg01(t, BUY1['d1'], BUY1['d1'] + 1.0))))
    return list(E.dungeon_lights(t, crystal=crystal_amt(t), extra=tuple(ex)))
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    if os.environ.get('TESTCAM'):
        c_ = [float(x) for x in os.environ['TESTCAM'].split(',')]; pos, tgt, fov = V(c_[:3]), V(c_[3:6]), c_[6]
    cam = Camera.look(tuple(pos), tuple(tgt))
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t, pos), lights_for(t), fov=fov, fog_start=14, fog_end=40, ambient=E.AMBIENT, return_z=True)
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
TX = dict(q=('WHY DO DUNGEONS', 'HAVE A SHOP', 'BEFORE THE BOSS?'), hp='HP', gold='GOLD', deaths='DEATHS', died='YOU DIED')
for _s in [*TX['q'], TX['hp'], TX['gold'], TX['deaths'], TX['died'], '0123456789X']: font.check(_s)
WHT = (246, 242, 230); GOLD_C = (255, 214, 90); RED = (232, 52, 46); GREEN = (110, 236, 120)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def question(d, t):
    b = tend('00') + 0.3
    if not (0 <= t < b): return
    y = 640 - 3 * 50
    for s, c, col in zip(TX['q'], (12, 14, 12), (WHT, WHT, GOLD_C)):
        c = min(c, int(1020 / (len(s) * 6 - 1))); ctext(d, s, y, c, col, o=7); y += 8 * c + 30
def last_change(t, fn, look_back=1.0):
    """time of the last change of fn within look_back s (for the HUD flash)"""
    v = fn(t)
    for i in range(1, int(look_back * 24) + 1):
        if fn(t - i / 24) != v: return t - (i - 1) / 24
    return None
def hud(d, t):
    hp = hp_at(t); x0, y0 = 46, 150; sc_ = 7
    fade = 1 - seg01(t, DUR - 0.45, DUR - 0.1)                         # GOLD / DEATHS are not in frame 0 (the new round)
    d.rectangle([x0 - 12, y0 - 12, x0 + 330, y0 + (190 if t >= BUY1['coin'] and fade > 0.5 else 100)], fill=(18, 16, 26))
    ch = last_change(t, hp_at, 0.4); fl = ch is not None and int((t - ch) * 16) % 2 == 0
    col = GREEN if hp >= 100 else (RED if hp > 0 else (120, 120, 120))
    ctext(d, TX['hp'], y0 + 6, sc_, WHT, o=3, x=x0)
    ctext(d, str(hp), y0 + 6, sc_ + (1 if fl else 0), WHT if fl else col, o=4, x=x0 + tw(TX['hp'], sc_) + 30)
    d.rectangle([x0, y0 + 68, x0 + 280, y0 + 86], fill=(60, 52, 60)); d.rectangle([x0, y0 + 68, x0 + int(280 * hp / 100), y0 + 86], fill=col)
    if t >= BUY1['coin'] and fade > 0.5:
        g = gold_at(t); chg = last_change(t, gold_at, 0.35); s_ = str(g)
        ctext(d, TX['gold'], y0 + 110, 6, GOLD_C, o=3, x=x0)
        ctext(d, s_, y0 + 110 - (6 if chg is not None else 0), 6 + (1 if chg is not None else 0), RED if g == 0 else WHT, o=3, x=x0 + tw(TX['gold'], 6) + 24)
    dn = deaths_at(t)
    if dn > 0 and fade > 0.5:
        s_ = f"{TX['deaths']} {dn}"; sc2 = 6; w_ = tw(s_, sc2); x1 = 1080 - 46 - w_
        chg = last_change(t, deaths_at, 0.3)
        d.rectangle([x1 - 12, y0 - 12, 1080 - 34, y0 + 66], fill=(18, 16, 26))
        ctext(d, s_, y0 + 4 - (4 if chg is not None else 0), sc2, RED if chg is not None else WHT, o=3, x=x1)
def you_died(d, t):
    if T_DIED <= t < T_DIED + 1.25:
        k = pop(t, T_DIED, 0.2); sc_ = int(16 + 4 * (1 - k))
        a = 1 - seg01(t, T_DIED + 1.0, T_DIED + 1.25)
        if a > 0.05:
            d.rectangle([0, 820, 1080, 1010], fill=(12, 4, 6)); ctext(d, TX['died'], 880, sc_, RED, o=8)
    for c0, L, b in MCYC:
        a, e = c0 + 0.36 * L, c0 + 0.36 * L + max(0.35, 0.3 * L)
        if a <= t < e: ctext(d, TX['died'], 900, 9, RED, o=5)
def ff(d, t):
    """the montage is fast-forward: a VHS >> x2 / x4 / x8 badge"""
    if not (MT0 <= t < MT1): return
    c = mcyc(t); i = c[0] if c else 0; x = 2 if i < 2 else (4 if i < 5 else 8)
    if int(t * 3) % 2 == 0 or True:
        x0, y0 = 60, 1500
        for j in range(2): d.polygon([(x0 + 44 * j, y0), (x0 + 44 * j + 40, y0 + 30), (x0 + 44 * j, y0 + 60)], fill=WHT)
        ctext(d, f'X{x}', y0 + 6, 6, WHT, o=3, x=x0 + 110)
def proj(cf, p):
    R_, vi = cf; q = R_.project(tuple(p), vi)
    return None if q is None else (q[0] * S, q[1] * S)
def overlays(d, t, cf):
    question(d, t); hud(d, t); you_died(d, t); ff(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'K': (244, 240, 58), 'M': (200, 170, 255), 'B': (255, 86, 70)},
                    sub_y=0.64, hil={'POTION', 'MUSTACHE', 'TEN', 'POTIONS', 'MY', 'GOLD', 'DIES', 'BACK'}) if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=1.5 * SPEED, y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t, cf); arr = np.asarray(im).astype(np.float32)
    if T_HIT <= t < T_HIT + 0.3: arr = fx.shake(arr, t, T_HIT, 0.25, 12)
    if T_LEAP[1] <= t < T_LEAP[1] + 0.25: arr = fx.shake(arr, t, T_LEAP[1], 0.22, 8)
    if T_HIT <= t < T_HIT + 0.12: arr = fx.flash(arr, t, T_HIT, 0.1, (255, 60, 60), 0.5)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

SB = [int(round(x * FPS)) for x in (9.6, 19.2, 28.0, MT0, 41.2)]
SEQS = [('s1', 0, SB[0]), ('s2', SB[0], SB[1]), ('s3', SB[1], SB[2]), ('s4', SB[2], SB[3]), ('s5', SB[3], SB[4]), ('s6', SB[4], N)]
def scene(t):
    nm = 's1'
    for n_, a, b in SEQS:
        if a / FPS <= t: nm = n_
    return nm

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = [0.0, 1.5, 2.65, 4.2, 5.9, 6.6, 7.2, 7.6, 8.3, 9.3, 10.4, 11.0, 12.0, 12.8, 13.9, 17.5, 18.95, 19.7, 19.85, 20.6, 21.0,
                            21.6, 22.3, 23.2, 24.0, 26.5, 27.2, 29.5, 32.0, 34.6, 35.3, 36.5, 38.0, 39.5, 41.0, 42.5, 44.5, 46.6]
    elif TEST == 'loop': ts = [round(DUR - 0.5, 2), round(DUR - 0.05, 2), 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_bs.png')); print('test written', DUR, round(DUR / SPEED, 2)); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=n_, t0=a / FPS, t1=b / FPS, action=n_) for n_, a, b in SEQS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])
def world(t, cam=None, fov=None): return world_layers(t), None

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def cues():
    c = [('shop', 0.0, 10.7), ('empty_throne', 11.0, 13.2), ('boss', 13.2, T_DIED), ('you_died', T_DIED, T_DIED + 0.9),
         ('shop', T_SWAP2, 28.0), ('whisper', 28.0, MT0), ('montage', MT0, MT1), ('record_stop', T0['09'], T0['09'] + 0.45),
         ('outro', T0['10'] - 0.3, DUR)]
    return c
def sfx_cues():
    import examples.bossshop_sfx as BS
    C = BS.Cue; c = [C('shop_bell', T_BELL, .62, .1)]
    for B in BUYS[:2]:
        c += [C('coin_clink', B['coin'], .62, -.05), C('potion_gulp', B['d0'] + 0.15, .5), C('heal_fwoosh', B['d1'], .5),
              C('coin_clink', B['flick'], .3, .05), C('coin_pour', B['land'] - 0.05, .45, .05)]
    c += [C('tail_swish', T_JAR_HIT - 0.22, .32, .24), C('jar_smash', T_JAR_LAND, .6, .25), C('door_creak', T_DOOR_OPEN[0], .66, -.1)]
    for i, ts in enumerate(np.arange(11.9, 12.6, 0.2)): c.append(C('claw_step', ts, .3 + 0.05 * i, .3))      # the rumble behind the side door
    c += [C('throne_land', T_LEAP[1], .64), C('pant', T_LEAP[1] + 0.05, .42), C('mustache_rip', T_RIP[0] + 0.15, .66),
          C('roar', T_ROAR[0], .69), C('tail_swish', T_SWIPE[0], .5), C('tail_wham', T_HIT, .78), C('pant', T_LOOK[0], .35)]
    for i, ts in enumerate(np.arange(T_RUN2[0] + 0.05, T_RUN2[1], 0.2)): c.append(C('claw_step', ts, .48, (-.2, .2)[i % 2]))
    c += [C('pant', T_RUN2[0] + 0.9, .3), C('counter_slide', T_SLIDE[0], .5, .15), C('door_creak', T_DOOR_SHUT[0], .35, -.25),
          C('respawn_chime', T_SPAWN1 - 0.1, .55, -.2), C('pant', T_SWAP2 + 0.2, .33)]
    for c0, L, b in MCYC:
        c += [C('tail_wham', c0 + 0.36 * L, .32, -.1), C('respawn_chime', c0 + 0.46 * L, .25, -.2), C('counter_slide', c0 + 0.66 * L, .22, .15)]
        if b: c += [C('coin_clink', c0 + 0.84 * L, .35), C('heal_fwoosh', c0 + 0.96 * L, .2)]
    c += [C('tail_swish', T_LID_SHUT - 0.3, .3, .1), C('throne_land', T_LID_SHUT, .35, -.05), C('tail_swish', DUR - 0.6, .2, .22)]
    return [x for x in c if 0 <= x.time < DUR]
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.bossshop_music as BM
    import examples.bossshop_sfx as BS
    s = Sound(DUR, loop=False, seed=91); sr = s.sr; n = s.n; t = s.t
    FX = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def T_(d): return s.T(d)
    def thud(t0, f=70, v=0.04, d=0.18): tt = T_(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def clink(t0, v=0.014, seed=0, f=2600):
        tt = T_(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        put(FX, x + sfx.bandpass(r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5, 1500, 6000), t0, v)
    # the knight's armoured steps (sampled from his walk phase)
    last = None
    for i, ts in enumerate(np.arange(0, DUR, 1 / 96)):
        b, yaw, mode, ph = k_track(ts)
        if mode not in ('stagger', 'walk', 'run', 'back'): last = None; continue
        stp = int(math.floor(ph / PI))
        if last is not None and stp != last: thud(ts, 70, 0.04 if mode != 'run' else 0.025); clink(ts + 0.01, 0.012, 300 + i)
        last = stp
    # the dungeon: low air, torch crackle, drips
    air = sfx.bandpass(np.random.default_rng(702).normal(0, 1, n), 80, 500) * (0.8 + 0.2 * np.sin(t * 0.5)); FX += air * 0.035
    crack = np.random.default_rng(703).normal(0, 1, n) * (np.random.default_rng(704).random(n) > 0.9993); FX += sfx.bandpass(crack, 800, 5000) * 0.05
    for k_, tb in enumerate(np.arange(0.7, DUR, 2.3)):
        tt = T_(0.15); put(FX, np.sin(2 * np.pi * (1300 + 300 * (k_ % 3)) * tt * (1 + 0.6 * tt)) * np.exp(-tt * 40), tb, 0.012)
    # the tail: a soft swish texture whenever he is the merchant at the counter, faster with joy
    sw = BS.tail_swish_loop(2.0, rate=2.0).astype(float); sw = np.interp(np.arange(int(len(sw) * sr / BS.SR)) * BS.SR / sr, np.arange(len(sw)), sw)
    tail = np.resize(sw, n) * np.array([0.0 if m_away(x) or (T_LEAP[0] <= x < T_RUN2[1]) else 1.0 for x in t[::480]]).repeat(480)[:n]
    FX += tail * 0.08
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    cf = BS.mix(sfx_cues(), DUR).astype(float); cf = cf[:n] if len(cf) >= n else np.vstack([cf, np.zeros((n - len(cf), 2))])
    sc_ = BM.score(cues(), DUR, sr); mus = (sc_['music'] + sc_['stings']).astype(float)
    mus = mus[:n] if len(mus) >= n else np.vstack([mus, np.zeros((n - len(mus), 2))])
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'bs', f'{k_}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_)
        act = np.abs(a_) > 0.02 * np.abs(a_).max(); g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        if k_ == '06': g_ *= 0.9                                                       # the whisper
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -14.0, 0.04, 0.3)
    fxx = FX * (0.5 + 0.5 * gd)
    mg = 0.11 + 0.29 * np.clip((gd - 0.2) / 0.8, 0, 1) ** 2
    cg = 0.3 + 0.7 * gd
    L = fxx + mus[:, 0] * mg + cf[:, 0] * cg; R_ = np.roll(fxx, 200) + mus[:, 1] * mg + cf[:, 1] * cg
    xd = duck_envelope(n, sr, [w for (k_, _), w in zip(LINES, wins) if k_ in ('05', '07', '08')], -9.0, 0.04, 0.25)   # the lines over the montage
    L = L * xd; R_ = R_ * xd
    pk0 = max(np.abs(L).max(), 1e-6); gv = pk0 * 1.15 / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, SCR['spk'][k_], 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.1, length=1.1, decay=2.6)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'boss_shop.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'bs')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
