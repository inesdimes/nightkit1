"""WHY CAN'T NPCs SAY ANYTHING NEW? (Insert Disc 2, 30 Nov 2026) ~63 s final (x1.2 after), nightkit HD, 9:16. Brief: briefs/npc_line.md.
Format test ("In this town, <rule>" Roblox-like story): every villager repeats one line; Tobin has no line and a grey "???" tag because he
is PLAYER 2 and nobody ever pressed START. Dragon lands, the hero falls, CONTINUE? counts down, Tobin presses START and REVIVES P1.
Voices: tools/tts/nl.py (Enes clone; Mom = Betul clone stopgap). Subtitles at 64 %.
Reuses dragon_taxes: dragon, knight (open helmet), woman (Mom, brown hair), kid colours (Tobin, teen size), villagers, soldier,
house(), sky_set(), ground(), tree(). New: bakery stall + stale loaves, spear, revive ring, name tags + dialogue boxes, CONTINUE? HUD.
Brief change: the hero is knocked down by a HEAD swipe (the dragon faces the camera; a tail swipe would happen behind its body).
Render in sequences:  python tools/render_seq.py examples/npc_line.py --prefix nl --seqs s1,s2,s3,s4,s5 / --master <out>
Stills: TEST=seq python examples/npc_line.py -> test_nl.png  (TEST=1.0,2.0 for build seconds)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font
import dragon_taxes as dtx

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3, mixc = dtx.hsh, dtx.lerp, dtx.lerp3, dtx.mixc
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def angl(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
def F(x): return round(x * 1.2, 4)
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'

# ======================= cast =======================
TOBIN = hd.spec(h=1.52, build=0.86, skin=(230, 186, 150), hair=(150, 96, 52), hair_style='messy', eye=(70, 100, 140),
                tunic=(132, 118, 92), tunic2=(112, 100, 78), skirt=0.2, pants=(96, 80, 60), boots=(80, 56, 40), belt=(80, 58, 40))
MOM = dict(dtx.WOMAN); MOM.update(hair=(112, 72, 44), brow=(96, 62, 40), tunic=(150, 84, 70), tunic2=(124, 68, 58), pants=(124, 68, 58),
                                  apron=(226, 216, 196), cloak=None)
BAKER = dtx.VIL3; GUARD = dtx.SOLDIER; VIL1 = dtx.VIL1; VIL2 = dtx.VIL2
ADV = [hd.spec(h=1.8, build=1.06, skin=(206, 160, 126), hair=(40, 32, 26), eye=(60, 60, 60), helmet=(120, 124, 134), tunic=(70, 120, 70), tunic2=(56, 96, 56),
               skirt=0.26, pants=(80, 70, 56), boots=(56, 44, 34), cloak=(40, 90, 50), cloak_len=0.9, detail=0.5),
       hd.spec(h=1.74, build=1.0, skin=(224, 180, 146), hair=(170, 120, 60), hair_style='long', fem=1.0, eye=(80, 110, 70), tunic=(150, 60, 50),
               tunic2=(120, 46, 40), skirt=0.4, pants=(90, 60, 50), boots=(60, 40, 30), cloak=(120, 40, 36), cloak_len=0.8, detail=0.5),
       hd.spec(h=1.86, build=1.14, skin=(190, 140, 108), hair=(30, 26, 24), beard=(36, 30, 26), eye=(60, 50, 40), helmet=(96, 98, 108), tunic=(84, 84, 140),
               tunic2=(66, 66, 116), skirt=0.28, pants=(70, 64, 60), boots=(44, 38, 34), cloak=(60, 60, 120), cloak_len=0.95, detail=0.5)]
def hero_q(P): return dtx.knight(P)

# ======================= props =======================
CRUST = (178, 128, 70); CRUST_D = (134, 92, 50); SCORE = (226, 196, 140)
def loaf(c, d, up=(0, 1.0, 0), L=0.36, r=0.07):
    d = nz(d); u, v = hd.frame_for(d, up); R = np.column_stack([u, d, v]); c = V(c, float)
    Q = hd.ellip(tuple(c), R, (r, L / 2, r * 0.85), 10, 6, CRUST, colfn=lambda i, j, cl: CRUST_D if i <= 1 else CRUST)
    for k in range(3): Q += hd.decal(tuple(c + d * ((k - 1) * 0.09) + u * r * 0.95), tuple(u), tuple(nz(d * 0.8 + v * 0.6)), 0.012, 0.045, SCORE, lift=0.004)
    return [q for q in Q if q]
STALL = V((3.3, 0.0, 3.2))
def stall():
    """the bakery stall against the right house: a table along z, posts, a striped awning, baskets of stale loaves"""
    c = STALL; WD = (120, 86, 56); WD2 = (96, 66, 42); Q = hd.bx(tuple(c + V((0, 0.82, 0))), np.eye(3), (0.36, 0.04, 0.85), WD)
    Q += hd.bx(tuple(c + V((0, 0.42, 0))), np.eye(3), (0.34, 0.38, 0.82), WD2)
    for sz in (-1, 1):
        Q += hd.bx(tuple(c + V((0.3, 1.25, sz * 0.82))), np.eye(3), (0.035, 1.25, 0.035), WD2)
        Q += hd.bx(tuple(c + V((-0.32, 0.95, sz * 0.82))), np.eye(3), (0.03, 0.12, 0.03), WD2)
    for i in range(6):                                                     # awning stripes, sloped down towards the square
        z0 = -0.95 + i * 0.317; col = (226, 214, 190) if i % 2 else (176, 54, 48)
        q = hd.face([tuple(c + V((0.35, 2.5, z0))), tuple(c + V((0.35, 2.5, z0 + 0.317))), tuple(c + V((-0.6, 2.15, z0 + 0.317))), tuple(c + V((-0.6, 2.15, z0)))], col)
        Q += [q] if q else []
    for k, sz in enumerate((-0.5, 0.05, 0.55)):                             # baskets
        b = c + V((0.0, 0.86, sz)); Q += hd.lathe(tuple(b), np.eye(3), [(0.17, 0), (0.2, 0.1)], 10, (150, 112, 64), cap1=False)
        for j in range(3): Q += loaf(b + V((0.06 * (j - 1), 0.11 + 0.02 * (j % 2), 0.03 * (j - 1))), (0.3 * (j - 1), 0.1, 1.0), L=0.26, r=0.055)
    Q += hd.bx(tuple(c + V((-0.37, 0.66, 0))), np.eye(3), (0.006, 0.1, 0.4), (60, 44, 32))                                 # sign board
    Q += hd.decal(tuple(c + V((-0.38, 0.66, 0))), (-1.0, 0, 0), (0, 1.0, 0), 0.7, 0.14, (226, 196, 120), lift=0.004)
    return [q for q in Q if q]
def spear(hand, d, up=(0, 0, 1.0), L=2.2):
    d = nz(d); h = V(hand, float); a = h - d * 0.9; b = h + d * (L - 0.9)
    Q = hd.limb(tuple(a), tuple(b), 0.018, 0.016, (110, 80, 52), n=6, m=1)
    u, v = hd.frame_for(d, up); tip = b + d * 0.26
    for s_ in (1, -1):
        q = hd.face([tuple(b + u * 0.05 * s_), tuple(tip), tuple(b - d * 0.02)], (186, 190, 200) if s_ > 0 else (150, 154, 166)); Q += [q] if q else []
        q = hd.face([tuple(b + v * 0.05 * s_), tuple(tip), tuple(b - d * 0.02)], (170, 174, 186)); Q += [q] if q else []
    return Q

# ======================= the set =======================
GATE_Z = dtx.GATE_Z
MOM_HOUSE = (-5.4, 2.0)
DOOR = V((-3.79, 0.0, 2.88))
def square_set():
    Q = dtx.ground(-12, 12, -8, GATE_Z + 0.4, 0.55, [(150, 138, 120), (136, 126, 110), (160, 146, 126), (128, 118, 104)], seed=11)
    Q += dtx.ground(-30, 30, GATE_Z + 0.4, 70, 2.0, [(96, 124, 70), (104, 132, 74), (88, 116, 66)], seed=12)
    for j in range(30):
        z0 = GATE_Z + 0.4 + j * 2.0; z1 = z0 + 2.0; xo = 2.0 * math.sin(z0 / 14)
        Q.append(hd.face([(xo - 1.3, 0.01, z0), (xo - 1.3, 0.01, z1), (2.0 * math.sin(z1 / 14) + 1.3, 0.01, z1), (xo + 1.3, 0.01, z0)], hd.shade((166, 146, 112), 0.92 + 0.1 * hsh(j, 2))))
    for (x, z, yaw, w, d, h, wl, rf) in ((MOM_HOUSE[0], MOM_HOUSE[1], -PI / 2, 4.0, 3.2, 2.8, (206, 192, 160), (150, 70, 52)),
                                         (-5.2, 6.2, -PI / 2 - 0.1, 3.4, 3.0, 2.6, (196, 184, 156), (120, 64, 50)),
                                         (5.6, 3.0, PI / 2, 4.4, 3.2, 3.0, (210, 196, 166), (136, 76, 56)), (5.3, 7.0, PI / 2 + 0.1, 3.2, 3.0, 2.6, (200, 188, 160), (110, 70, 56)),
                                         (-5.6, -2.6, -PI / 2, 3.6, 3.2, 2.7, (200, 186, 158), (126, 72, 54)), (5.7, -1.8, PI / 2, 3.6, 3.2, 2.8, (204, 190, 162), (140, 66, 50)),
                                         (-1.2, -7.0, 0.0, 5.0, 3.4, 3.2, (204, 190, 162), (140, 66, 50))):
        Q += dtx.house(x, z, yaw, w, d, h, wl, rf)
    Q += hd.decal(tuple(DOOR + V((-0.005, 0.97, 0))), (1.0, 0, 0), (0, 1, 0), 0.74, 1.86, (34, 24, 20), lift=0.004)            # Mom's open door (dark doorway)
    Q += hd.bx(tuple(DOOR + V((0.36, 0.97, 0.37 + 0.36))), hd.Ry(-1.2), (0.36, 0.95, 0.025), (96, 64, 40))                      # the door leaf, swung open
    SG = (140, 134, 126)
    for sx in (-1, 1):
        Q += hd.bx((sx * 1.7, 1.3, GATE_Z), np.eye(3), (0.3, 1.3, 0.3), SG) + hd.bx((sx * 1.7, 2.66, GATE_Z), np.eye(3), (0.36, 0.08, 0.36), hd.shade(SG, 0.9))
        Q += hd.bx((sx * 2.9, 0.55, GATE_Z), np.eye(3), (0.9, 0.55, 0.22), hd.shade(SG, 0.95))
    Q += hd.bx((0, 2.85, GATE_Z), np.eye(3), (2.1, 0.12, 0.15), (90, 64, 44)) + hd.bx((0, 2.5, GATE_Z - 0.05), np.eye(3), (0.75, 0.2, 0.03), (120, 86, 52))
    Q += stall()
    Q += hd.lathe((2.0, 0, -2.4), np.eye(3), [(0.62, 0), (0.62, 0.5), (0.5, 0.52)], 14, (150, 142, 130), cap1=True)                          # the well
    for i in range(14):
        x = -26 + 52 * hsh(i, 3); z = 22 + 40 * hsh(i, 4)
        if abs(x) < 4: continue
        Q += dtx.tree(x, z, 4 + 3 * hsh(i, 5), col=(60, 92, 56), trunk=(80, 60, 40), seed=i + 30)
    for i in range(5): Q += hd.ellip((-60 + 30 * i, -8, 110), np.eye(3), (26, 16 + 6 * hsh(i, 2), 8), 12, 5, (110, 120, 120), v1=PI * 0.5)
    return [q for q in Q if q]
_SET = {}
def get_set(n):
    if n not in _SET: _SET[n] = square_set() if n == 'sq' else dtx.sky_set()
    return _SET[n]

# =====================================================================================================================
#                                                      TIMELINE
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'nl', 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(0, 27)]                        # 27 (the closing question) dropped 30 Nov: Enes, no question, loop after "Player 2."
LEAD = {'00': 0.15, '08': 0.35, '13': 0.9, '18': 1.25, '20': 2.6, '23': 1.0, '25': 2.6}
GAP = {'00': 0.35, '01': 0.1, '02': 0.95, '03': 0.25, '04': 0.1, '05': 1.25, '06': 0.3, '07': 0.15, '08': 0.55, '09': 0.15, '10': 0.6,
       '11': 0.3, '12': 0.2, '13': 0.15, '14': 0.1, '15': 0.2, '16': 1.5, '17': 0.25, '18': 0.1, '19': 0.0, '20': 0.2, '21': 0.2,
       '22': 1.0, '23': 0.25, '24': 1.6, '25': 0.15, '26': 0.55, '27': 1.1}
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def we(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][1]
DUR = round(tend('26') + GAP['26'], 3); N = int(round(DUR * FPS))
def fr(x): return int(round(x * FPS))
# beats
T_SH0 = 2.9                                                     # the shadow sweeps over the square, only Tobin looks up
T_KNOCK = tend('02') + 0.1                                      # the adventurer raps the loaf: clonk, clonk
T_PASS = (tend('05') - 0.2, T0['06'] + 1.3)                     # three heroes walk past the guard
T_HWALK = (T0['09'] - 0.2, tend('11') - 0.2)                    # the hero walks past Tobin
T_LAND = (T0['12'] + 0.6, T0['13'] - 0.05)                      # the dragon comes down
T_CHARGE = (tend('16') + 0.05, tend('16') + 0.6)
T_SWIPE = tend('16') + 0.55                                     # head swipe
T_FALL = T_SWIPE + 0.55                                         # the hero is down; CONTINUE? 10 starts
T_RUN = (T0['18'] - 1.25, T0['18'] - 0.05)                      # Tobin runs to Mom
T_BEAT = (tend('19') + 0.05, T0['20'] - 0.1)                    # wordless beat: the countdown beep only, his eyes go up to the tag
T_GLITCH = ws('20', 0) + 0.9                                    # ??? glitches
T_P2 = ws('21', 0) + 0.15                                       # PLAYER 2 - PRESS START
T_JOIN = tend('22') + 0.05                                      # P2 JOINED
T_RISE = T_P2 + 0.35                                            # cut to the low hero angle: the ring charges while PRESS START blinks
T_PICK = T0['23'] + 0.2                                         # Tobin grabs the sword (after the run from the door)
T_REAR = ws('23', 0) + 0.9                                      # the dragon rears up, fire in the throat
T_DROP = ws('23', 1) + 0.2                                      # he drops it ...
T_SLIDE = (T_DROP + 0.15, T_DROP + 0.75)                        # ... and slides to the hero
T_RING = (tend('24') + 0.05, tend('24') + 1.5)                  # the revive ring fills
T_UP = (T_RING[1] + 0.05, T_RING[1] + 0.85)                      # the hero stands, glowing
T_SLASH = T_UP[1] + 0.35
T_FLEE = (T_SLASH + 0.25, T_SLASH + 1.6)
T_QUEST = T_SLASH + 0.5
T_MORN = DUR + 99.0                                             # (morning epilogue dropped 30 Nov: hard cut to frame 0 after "Player 2.")
T_SH1 = DUR + 99.0
T_Q = (DUR + 99.0, DUR + 99.0)
def countdown(t):
    """CONTINUE? value 10 -> 1 between the fall and the revive; None when hidden"""
    if not (T_FALL <= t < T_RING[1]): return None
    return max(1, 10 - int(9.999 * seg01(t, T_FALL, T_RING[1] - 0.15)))
CUTS = [('open', 0.0), ('baker', tend('00') + 0.2), ('guard', T0['04'] - 0.1), ('mom', T0['07'] - 0.1), ('ignored', T0['09'] - 0.1),
        ('tag', T0['11'] - 0.1), ('land', T0['12'] - 0.1), ('dragon', T0['13'] - 0.2), ('charge', T0['16'] - 0.15), ('down', T_FALL - 0.15),
        ('beg', T_RUN[0]), ('beat', T_BEAT[0]), ('glitch', T0['20'] - 0.05), ('rise', T_RISE), ('sword', tend('22') + 1.0), ('revive', T_SLIDE[0] + 0.1),
        ('win', T_UP[0] - 0.05), ('who', T0['25'] - 0.15)]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_t(nm): return dict(CUTS)[nm]
_CN = [n for n, _ in CUTS]
SEQS = [('s1', 0, fr(cut_t('mom'))), ('s2', fr(cut_t('mom')), fr(cut_t('charge'))), ('s3', fr(cut_t('charge')), fr(cut_t('glitch'))),
        ('s4', fr(cut_t('glitch')), fr(cut_t('win'))), ('s5', fr(cut_t('win')), N)]
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
def mouth(t, keys, rest='neutral'):
    for k in keys:
        v = talking(t, k)
        if v > 0: return 'open' if v > 0.5 else 'o'
    return rest
def per(t, cyc, ph=0.0): return math.sin(2 * PI * cyc * t / DUR + ph)

# =====================================================================================================================
#                                                      POSES
# =====================================================================================================================
TB0 = (0.0, 0.0, 1.0)                                  # Tobin, frame 0 (= the last shot)
TDOOR = (-2.62, 0.0, 2.82); RUN_MID = (-1.55, 0.0, 1.0); MOMP = (-3.42, 0.0, 2.9)                              # (faces +x, a little towards +z for the 'beg' camera)
TS5 = (-2.6, 0.0, -1.4)                                # Tobin when the hero ignores him (and when the dragon lands)
H_PATH = ((-0.9, 0.0, 2.8), (1.5, 0.0, -1.6))          # the hero walks past Tobin, stops facing the square
H_STOP = H_PATH[1]; H_HIT = (0.7, 0.0, 0.0)
H_DOWN = (-0.6, 0.12, -0.1)                            # his FEET after the swipe: he lies on his back along -x (across the frame)
BODY_C = (-1.1, 0.12, -0.1)
DR_P = (0.8, 0.0, 4.2); DR_YAW = PI
BAKER_P = (3.78, 0.0, 3.2); GUARD_P = (-1.95, 0.0, 6.95); ADV1_P = (2.45, 0.0, 3.0)
V1_P, V2_P = (-1.9, 0.0, 3.6), (-2.6, 0.0, 5.2)
SW_DROP = (0.15, 0.03, -0.55)                          # the hero's sword where it lands
KNEEL_P = (-1.15, 0.0, 0.5)                            # beside his chest, on the far side (faces the camera)
SLIDE_MID = (-0.35, 0.0, 0.62)
def idle(P, t, ph=0.0, amp=1.0):
    P['lean'] = P.get('lean', 0.0) + 0.012 * amp * math.sin(t * 1.7 + ph); P['head'] = P.get('head', (0.0, 0.0, 0.0)); return P
def wave(P, t, side='r', t0=0.0):
    k = side; s_ = 1 if side == 'r' else -1; P[k + 'h'] = (s_ * (0.32 + 0.07 * math.sin((t - t0) * 13)), 1.62, 0.12); P[k + 'palm'] = (0, 0, 1.0); P[k + 'grip'] = 0.0
    return P
def walk(P, p0, p1, t, a, b, rate=7.0, stride=0.3):
    """dtx.walk, but the phase ends on a multiple of pi and stride + lift fade out at the end (no snap into the standing pose)"""
    u = seg01(t, a, b); us = sm(u); P['base'] = lerp3(p0, p1, us)
    if 0 < u < 1:
        ph = rate * math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / 1.5; ph = max(PI, round(ph / PI) * PI); f = 1 - sm(seg01(u, 0.7, 1.0))
        P['walk'] = us * ph; P['stride'] = stride * f; P['lift'] = 0.1 * f; P['yaw'] = ang_to(p0, p1)
    return u
REST_T = (0.215, 0.74, 0.04); REST_TL = (-0.215, 0.74, 0.04)
def wl(P, loc): return tuple(V(P['base'], float) + hd.Ry(P.get('yaw', 0.0)) @ V(loc, float))
def kneel_blend(P, k, bw=0.86, drop=0.42):
    """dtx.kneel('r') blended with the standing feet (k 0 stand .. 1 kneel): no snap in and out of the kneel"""
    P['crouch'] = drop * k; P['rf'] = lerp3((0.11 * bw, 0.075, 0.02), (0.14, 0.07, 0.33), k); P['lf'] = lerp3((-0.11 * bw, 0.075, 0.02), (-0.13, 0.06, -0.52), k)
    P['lkpole'] = lerp3((-0.15, 0.0, 1.0), (0.0, -0.8, 1.0), k); return P
def tobin(t):
    sc = scene(t)
    P = dict(base=TB0, yaw=PI, eyes='open', mouth='neutral', brow=0.1, head=(0.0, 0.0, 0.0), look=(0.0, 0.0))
    if sc == 'open' or sc in ('baker', 'guard'):
        P['head'] = (0.35 * math.sin(t * 1.3), 0.05, 0.0); P['look'] = (0.4 * math.sin(t * 1.3), 0.0)                    # looking around
        u = win(t, T_SH0 - 0.05, T_SH0 + 1.0, 0.25)
        if u > 0: P['head'] = (0.1, -0.55 * u, 0.0); P['look'] = (0.0, 0.8 * u); P['eyes'] = 'wide'; P['brow'] = -0.6; P['mouth'] = 'o'
        return idle(P, t)
    if sc == 'mom':
        P.update(base=TDOOR, yaw=-PI / 2 - 0.45, mouth='neutral', brow=-0.1)
        if t >= T0['08'] + 0.6: P['mouth'] = 'smile'; P['eyes'] = 'half'; P['brow'] = -0.3                              # tiny flat smile
        return idle(P, t)
    if sc in ('ignored', 'tag', 'land', 'dragon', 'charge', 'down'):
        hp = H_POS(t); P.update(base=TS5, yaw=ang_to(TS5, hp) if sc in ('ignored', 'tag') else ang_to(TS5, (0.8, 0, 2.0)))
        if sc in ('ignored', 'tag'):
            w_ = win(t, T0['10'] - 0.5, tend('10') + 0.65, 0.42)
            if w_ > 0: Q_ = wave(dict(), t, 'r', T0['10']); P['rh'] = lerp3(REST_T, Q_['rh'], w_); P['rpalm'] = Q_['rpalm']; P['rgrip'] = 0.0
            if T0['10'] - 0.15 <= t < tend('10') + 0.35: P['mouth'] = mouth(t, ['10'], 'smile'); P['eyes'] = 'wide'; P['brow'] = 0.5
            if t >= tend('10') + 0.35: P['mouth'] = 'neutral'; P['brow'] = -0.2; P['head'] = (0.0, 0.18, 0.0)
            if sc == 'tag': P['head'] = (0.0, 0.1, 0.0); P['look'] = (0.0, -0.2); P['eyes'] = 'half'; P['yaw'] = ang_to(TS5, CAM_TAG_FROM)
        else:
            P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.6; P['head'] = (0.0, -0.25 if sc == 'land' else -0.1, 0.0); P['look'] = (0.0, 0.3)
            if sc == 'down': P['yaw'] = ang_to(TS5, H_DOWN); P['head'] = (0.0, 0.25, 0.0)
        return idle(P, t)
    if sc in ('beg', 'beat', 'glitch', 'rise'):
        if sc == 'beg':
            m_ = (T_RUN[0] + T_RUN[1]) / 2                                                         # runs round the camera side, to the door
            u = walk(P, TS5, RUN_MID, t, T_RUN[0], m_, rate=5.0, stride=0.42) if t < m_ else walk(P, RUN_MID, TDOOR, t, m_, T_RUN[1], rate=4.0, stride=0.42)
            if t >= T_RUN[1]: P['yaw'] = -PI / 2 - 0.3
            if t >= T_RUN[1] - 0.1:                                                                        # grabs Mom's hands (hands only, chest height)
                g_ = sm(seg01(t, T_RUN[1] - 0.1, T_RUN[1] + 0.2)); P['base'] = TDOOR; P['yaw'] = -PI / 2 - 0.3; P.pop('walk', None)
                P['rh_w'] = lerp3(wl(P, REST_T), MOM_HANDS[1], g_); P['lh_w'] = lerp3(wl(P, REST_TL), MOM_HANDS[0], g_); P['rgrip'] = 0.6; P['lgrip'] = 0.6
                P['rpalm'] = (1.0, 0, 0); P['lpalm'] = (1.0, 0, 0); P['rpalm_local'] = False; P['lpalm_local'] = False; P['rpole'] = (0.6, -0.4, -1.0); P['lpole'] = (-0.6, -0.4, -1.0)
                P['lean'] = 0.12; P['eyes'] = 'wide'; P['brow'] = -0.8; P['mouth'] = mouth(t, ['18'], 'frown')
            return P
        P.update(base=TDOOR, yaw=-PI / 2 - 0.3)
        tn = sm(seg01(t, T_BEAT[0], T_BEAT[0] + 0.6)); P['yaw'] = angl(-PI / 2 - 0.3, PI + 0.45, tn)                    # turns away from Mom, to us
        P['eyes'] = 'sad'; P['brow'] = -0.7; P['mouth'] = 'frown'; P['head'] = (0.0, -0.1, 0.0)
        up = sm(seg01(t, T_BEAT[0] + 1.0, T_BEAT[0] + 1.6))
        if up > 0: P['head'] = (0.0, -0.1 - 0.35 * up, 0.0); P['look'] = (0.0, 0.9 * up); P['eyes'] = 'wide' if up > 0.5 else 'sad'
        if sc in ('glitch', 'rise'):
            P['head'] = (0.0, -0.4, 0.0); P['look'] = (0.0, 0.9); P['eyes'] = 'wide'; P['brow'] = -0.2; P['mouth'] = 'o'
            if t >= T_P2 - 0.1: P['head'] = (0.0, lerp(-0.4, 0.05, sm(seg01(t, T_P2, T_P2 + 0.5))), 0.0); P['look'] = (0.0, 0.0); P['mouth'] = 'neutral'; P['brow'] = 0.3
            if talking(t, '22'): P['mouth'] = mouth(t, ['22']); P['brow'] = 0.6
            if t >= T_JOIN: P['mouth'] = 'grit'; P['brow'] = 0.7; P['eyes'] = 'open'
            if sc == 'rise':                                                                       # fists close, then the power stance at JOIN
                f_ = sm(seg01(t, T_RISE, T_RISE + 0.8)); P['rgrip'] = f_; P['lgrip'] = f_
                k_ = sm(seg01(t, T_JOIN - 0.05, T_JOIN + 0.2))
                P['rh'] = lerp3(REST_T, (0.3, 0.8, 0.1), k_); P['lh'] = lerp3(REST_TL, (-0.3, 0.8, 0.1), k_)
                P['crouch'] = 0.07 * k_ * (1 - 0.4 * sm(seg01(t, T_JOIN + 0.25, T_JOIN + 0.7)))
                P['rf'] = lerp3((0.11, 0.075, 0.02), (0.18, 0.075, 0.05), k_); P['lf'] = lerp3((-0.11, 0.075, 0.02), (-0.18, 0.075, -0.03), k_)
        return P
    if sc == 'sword':
        p0 = TDOOR; P['base'] = TDOOR; walk(P, TDOOR, TS_SW, t, cut_t('sword'), T_PICK - 0.05, rate=9.0, stride=0.42)
        if t >= T_PICK - 0.05:
            P['base'] = TS_SW; P['yaw'] = angl(ang_to(TDOOR, TS_SW), ang_to(TS_SW, (0.8, 0, 2.0)), sm(seg01(t, T_PICK - 0.05, T_PICK + 0.35))); P['eyes'] = 'open'; P['brow'] = -0.5; P['mouth'] = 'grit'
            g = sm(seg01(t, T_PICK - 0.05, T_PICK + 0.55))
            lo_ = sm(min(1.0, g * 2)); up_ = sm(max(0.0, g * 2 - 1))
            P['rh'] = lerp3(lerp3(REST_T, (0.2, 0.35, 0.35), lo_), (0.18, 1.08, 0.42), up_); P['lh'] = lerp3(lerp3(REST_TL, (-0.2, 0.7, 0.15), lo_), (0.06, 1.0, 0.42), up_)
            P['rgrip'] = 0.95; P['lgrip'] = 0.9; P['rpalm'] = (-1.0, 0, 0); P['lpalm'] = (1.0, 0, 0); P['crouch'] = 0.35 * lo_ * (1 - up_)
            if t >= T_REAR: P['eyes'] = 'wide'; P['brow'] = -0.8; P['mouth'] = 'o'; P['lean'] = -0.08
            dp = sm(seg01(t, T_DROP - 0.1, T_DROP + 0.15))
            if dp > 0: P['rh'] = lerp3(P['rh'], (0.26, 0.85, 0.2), dp); P['lh'] = lerp3(P['lh'], (-0.24, 0.85, 0.2), dp); P['rgrip'] = lerp(0.95, 0.1, dp); P['lgrip'] = 0.2
            if talking(t, '23'): P['mouth'] = mouth(t, ['23'], P['mouth'])
        return P
    if sc == 'revive':
        u = sm(seg01(t, *T_SLIDE)); P['base'] = lerp3(TS_SW, SLIDE_MID, min(1, u * 2)) if u < 0.5 else lerp3(SLIDE_MID, KNEEL_P, u * 2 - 1)
        P['yaw'] = angl(ang_to(TS_SW, SLIDE_MID), ang_to(SLIDE_MID, KNEEL_P), sm(seg01(u, 0.3, 0.7)))
        if 0 < u < 1: P['walk'] = u * 3 * PI; P['stride'] = 0.4 * (1 - sm(seg01(u, 0.7, 1.0))); P['lift'] = 0.1 * (1 - sm(seg01(u, 0.7, 1.0)))
        if u >= 1:
            k_ = sm(seg01(t, T_SLIDE[1], T_SLIDE[1] + 0.45)); P['base'] = KNEEL_P; P['yaw'] = angl(ang_to(SLIDE_MID, KNEEL_P), PI, k_); kneel_blend(P, k_)
            P['rh_w'] = lerp3(wl(P, REST_T), tuple(V(HERO_SHOULDER) + V((0.0, 0.14, 0.0))), k_); P['rpalm'] = (0, -1.0, 0); P['rpalm_local'] = False; P['rgrip'] = 0.1      # above his shoulder, not in the armour
            P['lh'] = (-0.2, 0.62, 0.25); P['lgrip'] = 0.4
            P['eyes'] = 'open'; P['brow'] = -0.6; P['mouth'] = mouth(t, ['24'], 'grit'); P['head'] = (0.0, 0.35, 0.0)
        return P
    # win / who / morning
    if sc == 'morning':
        P.update(base=TB0, yaw=PI, mouth='smile', brow=0.3, eyes='open')
        P['head'] = (0.25 * math.sin(t * 1.2), 0.05, 0.0)
        u = win(t, T_SH1 - 0.05, DUR + 1.0, 0.25)
        if u > 0: P['head'] = (0.1, -0.55 * u, 0.0); P['look'] = (0.0, 0.8 * u); P['eyes'] = 'wide'; P['brow'] = -0.6; P['mouth'] = 'o'
        return idle(P, t)
    P.update(base=KNEEL_P, yaw=PI)
    st = sm(seg01(t, T_UP[0], T_UP[1] + 0.3))
    kneel_blend(P, 1 - st)
    P['eyes'] = 'wide'; P['mouth'] = 'o'; P['head'] = (0.0, 0.3 * (1 - st), 0.0)
    if sc == 'who':
        P['yaw'] = ang_to(KNEEL_P, HERO_STAND); P['eyes'] = 'open'; P['brow'] = 0.4; P['mouth'] = mouth(t, ['26'], 'smile'); P['head'] = (0.0, 0.12, 0.0)
    return P
TS_SW = (0.0, 0.0, -0.85)                                        # where Tobin picks up the sword
CAM_TAG_FROM = (-1.75, 1.5, -0.7)

def H_POS(t):
    sc = scene(t)
    if t < T_HWALK[0]: return H_PATH[0]
    if t < T_CHARGE[0]: return lerp3(H_PATH[0], H_PATH[1], sm(seg01(t, *T_HWALK)))
    return H_STOP
HERO_STAND = None; HERO_SHOULDER = None
def hero(t):
    """P1: walks past Tobin, charges, is swiped, lies down; revive -> stands glowing, one slash, looks at Tobin"""
    sc = scene(t)
    P = dict(base=H_PATH[0], yaw=ang_to(H_PATH[0], H_PATH[1]), eyes='open', mouth='neutral', brow=0.3, cape_sway=0.15 * math.sin(t * 1.6), head=(0.0, 0.05, 0.0))
    P['rh'] = (0.2, 1.05, 0.3); P['rgrip'] = 0.9; P['rpalm'] = (-1.0, 0, 0)
    if sc == 'morning':
        P.update(base=(0.95, 0.0, 1.6), yaw=PI - 0.35, mouth='smile', brow=0.2); P['rh'] = (0.2, 1.05, 0.3); return idle(P, t, 1.0)
    if t < cut_t('ignored'): return None
    if t < T_CHARGE[0]:
        walk(P, H_PATH[0], H_PATH[1], t, *T_HWALK, rate=7.0, stride=0.34)
        if t >= T_HWALK[1]: P['yaw'] = angl(ang_to(H_PATH[0], H_PATH[1]), ang_to(H_STOP, DR_P), sm(seg01(t, T_HWALK[1], T_HWALK[1] + 0.5)))
        if sc in ('land', 'dragon'): P['eyes'] = 'wide'; P['brow'] = -0.4
        ru = sm(seg01(t, T0['16'] - 0.5, T0['16'] - 0.1))
        if ru > 0: P['rh'] = lerp3((0.2, 1.05, 0.3), (0.25, 1.6, 0.2), ru); P['mouth'] = mouth(t, ['16'], 'grit'); P['brow'] = 0.7
        return P
    if t < T_FALL:
        u = sm(seg01(t, *T_CHARGE)); P['base'] = lerp3(H_STOP, H_HIT, u); P['yaw'] = ang_to(H_STOP, DR_P)
        if 0 < u < 1: P['walk'] = u * 9; P['stride'] = 0.5
        P['rh'] = lerp3((0.25, 1.6, 0.2), (0.3, 1.85, 0.05), sm(seg01(t, T_CHARGE[0], T_CHARGE[0] + 0.2))); P['rpalm'] = (-1.0, 0, 0); P['mouth'] = 'grit'; P['lean'] = 0.18
        if t >= T_SWIPE:                                                                       # knocked back through the air
            f = sm(seg01(t, T_SWIPE, T_FALL)); p = V(lerp3(H_HIT, H_DOWN, f)) + V((0, 0.7 * math.sin(PI * f), 0))
            P['base'] = tuple(p); P['pitch'] = -PI / 2 * f; P['yaw'] = angl(ang_to(H_STOP, DR_P), ang_to(H_HIT, H_DOWN) + PI, f); P['eyes'] = 'closed'; P['mouth'] = 'o'; P['rh'] = (0.35, 1.3, -0.1); P['rgrip'] = 0.2; P['lean'] = 0.0
        return P
    # down / beg / beat / glitch / sword / revive: lying on his back
    P.update(base=H_DOWN, yaw=ang_to(H_HIT, H_DOWN) + PI, pitch=-PI / 2, eyes='closed', mouth='neutral', brow=-0.3)
    P['rh'] = (0.42, 1.0, 0.1); P['lh'] = (-0.4, 1.0, 0.05); P['rgrip'] = 0.3; P['lgrip'] = 0.3
    if t < T_UP[0]: return P
    st = sm(seg01(t, *T_UP)); P['pitch'] = -PI / 2 * (1 - st); P['base'] = lerp3(H_DOWN, (H_DOWN[0], 0.0, H_DOWN[2]), st)
    P['yaw'] = angl(P['yaw'], ang_to(H_DOWN, DR_P), st); P['eyes'] = 'open' if st > 0.4 else 'closed'; P['brow'] = 0.5
    P['rh'] = lerp3((0.42, 1.0, 0.1), (0.25, 1.15, 0.35), st); P['rgrip'] = 0.9
    if st >= 1:
        P['base'] = HERO_STAND
        sl0 = sm(seg01(t, T_SLASH - 0.3, T_SLASH - 0.05)); sl1 = sm(seg01(t, T_SLASH - 0.05, T_SLASH + 0.12)); rc = sm(seg01(t, T_SLASH + 0.4, T_SLASH + 0.9))
        P['rh'] = lerp3(P['rh'], (0.35, 1.9, -0.05), sl0); P['rh'] = lerp3(P['rh'], (-0.15, 0.95, 0.55), sl1); P['rh'] = lerp3(P['rh'], (0.25, 1.1, 0.3), rc)
        P['lean'] = 0.2 * sl1 * (1 - rc); P['mouth'] = 'grit' if sl0 > 0 and rc < 1 else 'neutral'
        if sc == 'who':
            P['yaw'] = ang_to(HERO_STAND, KNEEL_P); P['mouth'] = mouth(t, ['25'], 'neutral'); P['brow'] = -0.2; P['eyes'] = 'wide' if t < T0['25'] else 'open'
            P['head'] = (0.0, 0.3, 0.0)
    return P
def hero_sword(P, t):
    """(hilt, dir, up) of the hero's sword or of the dropped sword; None when Tobin holds it"""
    sc = scene(t)
    if P is None: return None
    if sc == 'morning' or t < T_SWIPE + 0.1 or t >= T_UP[1] - 0.1:
        g = grip_pt(P, 'r', 0.06, 0.0)
        if t < T_HWALK[1] and sc != 'morning': d = (0.1, -0.55, 0.85)
        elif t < T_UP[1] and sc != 'morning': d = (0.05, 0.9, 0.3)
        else: d = (0.1, 0.9, 0.3) if sc != 'who' and sc != 'morning' else (0.05, -0.6, 0.8)
        if T_SLASH - 0.3 <= t < T_SLASH + 0.9 and sc == 'win':
            sl1 = sm(seg01(t, T_SLASH - 0.05, T_SLASH + 0.12)); rc = sm(seg01(t, T_SLASH + 0.4, T_SLASH + 0.9)); d = nz(lerp3(lerp3((0.0, 0.6, -0.8), (0.1, -0.3, 1.0), sl1), (0.1, 0.9, 0.3), rc))
        return g, nz(hd.Ry(P['yaw']) @ V(d)), P['_rpalm']
    if t < T_FALL: f = seg01(t, T_SWIPE + 0.1, T_FALL); return V(lerp3(SW_AIR, SW_DROP, f)) + V((0, 0.5 * math.sin(PI * f), 0)), nz(V((math.cos(9 * f), math.sin(9 * f), 0.3))), V((0, 0, 1.0))
    if t < T_PICK - 0.05 or t >= T_DROP + 0.12:
        if t >= T_DROP + 0.12: return V(SW_DROP2), nz(V((-0.3, 0.0, 1.0))), V((0, 1.0, 0))
        return V(SW_DROP), nz(V((1.0, 0.0, 0.3))), V((0, 1.0, 0))
    return None
SW_AIR = None; SW_DROP2 = None
def tobin_sword(P, t):
    if scene(t) != 'sword' or not (T_PICK - 0.05 <= t < T_DROP + 0.12): return None
    g = sm(seg01(t, T_PICK - 0.05, T_PICK + 0.35)); gp = grip_pt(P, 'r', 0.06, 0.0)
    d = nz(lerp3((1.0, 0.0, 0.3), hd.Ry(P['yaw']) @ V((0.0, 0.75, 0.66)), g))
    if t >= T_DROP - 0.1: d = nz(lerp3(d, (0.2, -1.0, 0.1), sm(seg01(t, T_DROP - 0.1, T_DROP + 0.12))))
    return gp, d, P['_rpalm']

def dragon_p(t):
    """None before the landing; descends, talks, swipes, rears with fire, flees"""
    sc = scene(t)
    if t < T_LAND[0] - 0.8 or sc == 'morning': return None
    P = dict(base=DR_P, yaw=DR_YAW, head=(0.0, 1.6, 2.4), jaw=0.05, eye=1.0, tail=0.3 * math.sin(t * 0.9), wing=0.0, lie=0.0)
    if t < T_LAND[1]:                                                                                 # coming down out of the sky
        u = seg01(t, T_LAND[0] - 0.8, T_LAND[1]); us = 1 - (1 - u) ** 2.2; ph = t * 5.0
        P['base'] = lerp3((0.3, 11.0, 14.0), DR_P, us); P['fly'] = u < 0.85; P['wing'] = 1.0 - 0.6 * sm(seg01(u, 0.8, 1.0))
        P['flap'] = 0.55 * math.sin(ph) * (1 - sm(seg01(u, 0.75, 1.0))); P['pitch'] = 0.15 * (1 - u)
        P['head'] = (0.0, 1.55 + 0.3 * u, 3.2 - 0.8 * u); P['rpaw'] = (0.9, 0.12 + 0.5 * (1 - u), 1.4); P['lpaw'] = (-0.9, 0.12 + 0.5 * (1 - u), 1.4)
        return P
    fold = sm(seg01(t, T_LAND[1], T_LAND[1] + 0.7)); P['wing'] = 0.4 * (1 - fold)
    P['jaw'] = max(0.05, dtx.jaw_talk(t, '13') if False else (0.15 + 0.3 * abs(math.sin((t - T0['13']) * 9.0)) if talking(t, '13') else 0.05))
    P['hpitch'] = -0.1 + 0.05 * math.sin(t * 1.1)
    if sc in ('dragon',) and t >= T0['14'] - 0.2: P['hyaw'] = -0.35 * sm(seg01(t, T0['14'] - 0.2, T0['14'] + 0.3)) * (1 - sm(seg01(t, T0['15'] - 0.1, T0['15'] + 0.3)))   # eyes the loaf
    if T_CHARGE[0] - 0.1 <= t < T_FALL + 0.6:                                                         # the head swipe
        a = sm(seg01(t, T_SWIPE - 0.4, T_SWIPE - 0.12)); b = sm(seg01(t, T_SWIPE - 0.12, T_SWIPE + 0.1)); c = sm(seg01(t, T_SWIPE + 0.2, T_FALL + 0.6))
        P['hyaw'] = (0.55 * a - 1.1 * b) * (1 - c); P['jaw'] = 0.2 + 0.4 * a * (1 - b)
    if t >= T_REAR - 0.2 and t < T_FLEE[0]:                                                           # rears up, fire in the throat
        r = sm(seg01(t, T_REAR - 0.2, T_REAR + 0.4)); P['lie'] = 0.55 * r; P['head'] = lerp3((0.0, 1.6, 2.4), (0.0, 2.4, 2.25), r)
        P['jaw'] = 0.05 + 0.75 * r; P['hpitch'] = lerp(-0.1, 0.3, r); P['wing'] = 0.5 * r; P['_fire'] = r
    if T_SLASH <= t < T_FLEE[0] + 0.1: P['jaw'] = 0.9; P['hpitch'] = 0.5; P['eye'] = 0.3
    if t >= T_FLEE[0]:                                                                                # flees over the roofs
        u = seg01(t, *T_FLEE); ph = (t - T_FLEE[0]) * 7.0
        P['base'] = lerp3(DR_P, (2.0, 14.0, 26.0), u ** 1.6); P['fly'] = True; P['wing'] = 1.0; P['flap'] = 0.6 * math.sin(ph); P['yaw'] = DR_YAW + PI * sm(seg01(u, 0.0, 0.35))
        P['pitch'] = 0.25; P['head'] = (0.0, 1.55, 3.4); P['jaw'] = 0.4; P['lie'] = 0.0
        if u >= 1: return None
    return P
def mom(t):
    P = dict(base=MOMP, yaw=PI / 2 + (0.35 if scene(t) == 'mom' else -0.35), eyes='open', mouth='smile', brow=0.3, head=(0.0, 0.05, 0.0), lean=0.02)
    P['lh'] = (-0.16, 0.95, 0.24); P['rh'] = (0.16, 0.95, 0.24); P['lgrip'] = 0.4; P['rgrip'] = 0.4                       # hands folded, the same smile
    if talking(t, '08') or talking(t, '19'): P['mouth'] = mouth(t, ['08', '19'], 'smile'); P['brow'] = 0.5
    if scene(t) == 'mom' and t < T0['08']: P['head'] = (-0.5 * (1 - sm(seg01(t, cut_t('mom'), T0['08']))), 0.05, 0.0)
    if scene(t) in ('beg', 'beat', 'glitch') and t >= T_RUN[1] - 0.1 and t < T_BEAT[0] + 0.55:
        g_ = sm(seg01(t, T_RUN[1] - 0.1, T_RUN[1] + 0.2)) * (1 - sm(seg01(t, T_BEAT[0] + 0.2, T_BEAT[0] + 0.5)))
        P['rh_w'] = lerp3(wl(P, (0.16, 0.95, 0.24)), MOM_HANDS[0], g_); P['lh_w'] = lerp3(wl(P, (-0.16, 0.95, 0.24)), MOM_HANDS[1], g_); P['rpalm'] = (-1.0, 0, 0); P['lpalm'] = (-1.0, 0, 0); P['rpalm_local'] = False; P['lpalm_local'] = False
    return idle(P, t, 0.4)
MOM_HANDS = ((-3.0, 1.05, 2.7), (-3.0, 1.05, 3.1))
def baker(t):
    P = dict(base=BAKER_P, yaw=-PI / 2 - 0.4, eyes='open', mouth='smile', brow=0.6, head=(0.0, 0.05, 0.0))
    P['lh'] = (-0.18, 0.95, 0.25); P['lgrip'] = 0.4; P['rh'] = (0.22, 1.55, 0.3); P['rgrip'] = 0.85; P['rpalm'] = (-1.0, 0, 0)                 # holds a loaf up
    if talking(t, '02') or talking(t, '14'): P['mouth'] = mouth(t, ['02', '14'], 'smile')
    if scene(t) in ('dragon',) and t >= T0['14'] - 0.4: P['yaw'] = angl(-PI / 2 - 0.4, ang_to(BAKER_P, DR_P) + 0.4, sm(seg01(t, T0['14'] - 0.4, T0['14'])))  # holds it up to the dragon
    return idle(P, t, 1.3)
def baker_loaf(P, t):
    g = grip_pt(P, 'r', 0.04, 0.0); return loaf(g + hd.Ry(P['yaw']) @ V((0.0, 0.05, 0.08)), hd.Ry(P['yaw']) @ V((1.0, 0.15, 0.2)), L=0.36, r=0.07)
def guard(t):
    P = dict(base=GUARD_P, yaw=PI + 0.25, eyes='open', mouth='frown', brow=-0.7, head=(0.0, 0.05, 0.0))
    P['rh'] = (0.24, 1.15, 0.22); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0, 0); P['lh'] = (-0.2, 0.95, 0.15); P['lgrip'] = 0.4
    x = win(t, T0['05'] - 0.25, T_PASS[1] + 0.3, 0.2) if scene(t) == 'guard' else 0.0                 # crosses the spear across the gate path
    if scene(t) == 'dragon': x = win(t, T0['15'] - 0.25, tend('15') + 0.3, 0.2)
    if x > 0: P['rh'] = lerp3(P['rh'], (0.25, 1.25, 0.38), x); P['lh'] = lerp3(P['lh'], (0.05, 1.15, 0.42), x); P['lgrip'] = 0.9 * x + 0.4 * (1 - x)
    if talking(t, '05') or talking(t, '15'): P['mouth'] = mouth(t, ['05', '15'], 'frown')
    return idle(P, t, 2.1)
def guard_spear(P, t):
    x = win(t, T0['05'] - 0.25, T_PASS[1] + 0.3, 0.2) if scene(t) == 'guard' else (win(t, T0['15'] - 0.25, tend('15') + 0.3, 0.2) if scene(t) == 'dragon' else 0.0)
    d = nz(lerp3((0.0, 1.0, 0.05), hd.Ry(P['yaw']) @ V((-0.95, 0.75, 0.3)), x)); return spear(grip_pt(P, 'r', 0.05, 0.0), d)
ADV_PATHS = [((-0.6, 0.0, 3.9), (-0.55, 0.0, 10.5), 0.0), ((-0.1, 0.0, 3.4), (-0.15, 0.0, 10.3), 0.45), ((-0.85, 0.0, 3.0), (-0.75, 0.0, 10.0), 0.9)]
def adv(i, t):
    sc = scene(t); P = dict(eyes='open', mouth='neutral', brow=0.2, head=(0.0, 0.0, 0.0), cape_sway=0.12 * math.sin(t * 1.5 + i))
    P['rh'] = (0.22, 1.0, 0.25); P['rgrip'] = 0.5
    if sc in ('open', 'baker') and i == 0:
        P.update(base=ADV1_P, yaw=PI / 2 + 0.5)
        k = seg01(t, T_KNOCK - 0.25, T_KNOCK + 0.75)
        w_ = win(t, T_KNOCK - 0.85, T_KNOCK + 1.35, 0.6)
        if w_ > 0:                                                                                        # raps the loaf twice
            kp = V(KNOCK_PT) + V((-0.1 + 0.08 * abs(math.sin(k * 2 * PI * 2)), 0.06 * abs(math.sin(k * 2 * PI * 2)), 0.0)) if 0 < k < 1 else V(KNOCK_PT) + V((-0.1, 0, 0))
            P['rh_w'] = lerp3(wl(P, (0.22, 1.0, 0.25)), tuple(kp), w_); P['rgrip'] = 0.9; P['rpalm'] = (1.0, 0, 0); P['rpalm_local'] = False
        if t >= T_KNOCK + 0.3: P['brow'] = -0.6; P['mouth'] = 'frown'; P['head'] = (0.0, -0.15, 0.0)
        return P
    if sc in ('guard',):
        a, b, dl = ADV_PATHS[i]; walk(P, a, b, t, T_PASS[0] + dl, T_PASS[1] + dl, rate=7.0, stride=0.34); return P
    return None
def villager(i, t):
    sp, p, y = (VIL1, V1_P, PI - 0.5) if i == 0 else (VIL2, V2_P, PI + 0.4)
    P = dict(base=p, yaw=y, eyes='open', mouth='smile', brow=0.4, head=(0.1 * math.sin(t * 0.8 + i), 0.05, 0.0))
    if box_on(i, t): P['mouth'] = 'open' if int(t * 8) % 2 else 'smile'
    return sp, idle(P, t, 3.0 + i)
def box_on(i, t, per_=2.6): return ((t + i * 1.3) % per_) < 1.2
KNOCK_PT = None

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
O_POS = V((0.1, 1.42, -0.75)); O_TGT = V((0.0, 1.2, 1.6)); O_FOV = 46.0
O_PUSH = V((-0.02, -0.01, 0.22))
def cam_shot(t):
    sc = scene(t)
    i = _CN.index(sc); a = CUTS[i][1]; b = CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR; u = sm(seg01(t, a, b))
    if sc == 'open': return O_POS + O_PUSH * u, O_TGT, O_FOV
    if sc == 'baker': return lerp3((3.0, 1.5, 0.75), (3.02, 1.48, 1.1), u), (3.15, 1.3, 3.2), 46.0
    if sc == 'guard': return lerp3((1.4, 0.6, 4.3), (1.3, 0.62, 4.5), u), (-1.6, 1.6, 6.95), 48.0
    if sc == 'mom': return lerp3((-2.9, 1.5, 0.95), (-2.95, 1.48, 1.35), u), (-3.0, 1.38, 2.86), 42.0
    if sc == 'ignored': return lerp3((-3.25, 1.62, -2.3), (-3.15, 1.62, -2.15), u), (-0.1, 1.2, 1.2), 46.0
    if sc == 'tag':
        hc = V(TS5) + V((0, 1.4, 0)); return lerp3(CAM_TAG_FROM, tuple(V(CAM_TAG_FROM) + (hc - V(CAM_TAG_FROM)) * 0.25), u), tuple(hc + V((0, -0.12, 0))), 40.0
    if sc == 'land': return lerp3((-2.2, 6.6, -5.6), (-2.0, 6.2, -5.2), u), (0.6, 1.0, 3.6), 58.0
    if sc == 'dragon': return lerp3((-0.7, 0.55, -1.4), (-0.55, 0.55, -1.1), u), (0.8, 2.1, 3.0), 54.0
    if sc == 'charge': return lerp3((3.4, 1.35, -1.9), (2.9, 1.35, -0.5), u), lerp3((1.3, 1.3, -1.0), (0.5, 1.4, 1.2), u), 50.0
    if sc == 'down': return lerp3((-0.75, 2.3, -1.95), (-0.8, 2.15, -1.8), u), (-1.1, 0.2, 0.0), 50.0
    if sc == 'beg': return lerp3((-2.75, 1.5, 1.05), (-2.85, 1.48, 1.45), u), (-3.0, 1.35, 2.85), 44.0
    if sc in ('beat', 'glitch'):
        hc = V(TDOOR) + V((0, 1.5, 0)); f = V((math.sin(PI + 0.45), 0, math.cos(PI + 0.45)))
        if sc == 'beat': return tuple(hc + f * lerp(1.15, 0.95, u) + V((0, -0.05, 0))), tuple(hc + V((0, -0.32, 0))), 40.0
        z = sm(seg01(t, T0['20'], T_P2 + 0.3)); bk = sm(seg01(t, T_P2 + 0.3, T0['22']))                   # close on the tag, then pull back to Tobin
        p = hc + f * lerp(lerp(0.95, 0.75, z), 1.45, bk) + V((0, lerp(0.15, 0.05, bk), 0)); return tuple(p), tuple(hc + V((0, lerp(0.05, -0.32, bk), 0))), 40.0
    if sc == 'rise':                                                                               # low hero angle, slow push-in; JOIN kicks it back + shakes
        f = V((math.sin(PI + 0.45), 0, math.cos(PI + 0.45))); rt = V((f[2], 0, -f[0])); b0 = V(TDOOR)
        kick = sm(seg01(t, T_JOIN, T_JOIN + 0.18)) * (1 - 0.5 * sm(seg01(t, T_JOIN + 0.3, b)))
        dist = lerp(1.95, 1.55, sm(seg01(t, a, T_JOIN))) + 0.45 * kick; ang = lerp(-0.4, -0.2, u)
        sh = 0.035 * max(0.0, 1 - (t - T_JOIN) / 0.45) if t >= T_JOIN else 0.0
        p = b0 + (f * math.cos(ang) + rt * math.sin(ang)) * dist + V((sh * math.sin(t * 91), 0.42 + sh * math.cos(t * 77), 0))
        return tuple(p), tuple(b0 + V((0, 1.22, 0))), 52.0
    if sc == 'sword':
        ang = lerp(2.45, 2.75, u); c = V(TS_SW); return tuple(c + V((2.0 * math.sin(ang), 0.55, 2.0 * math.cos(ang)))), tuple(c + V((0.3, 1.5, 1.4))), 54.0
    if sc == 'revive': return lerp3((-0.85, 1.3, -2.55), (-0.9, 1.25, -2.3), u), (-1.1, 0.6, 0.25), 48.0
    if sc == 'win':
        if t < T_QUEST - 0.1: return lerp3((-3.2, 1.05, -1.2), (-3.1, 1.05, -1.05), seg01(t, a, T_QUEST)), (0.1, 1.8, 2.0), 56.0
        v = sm(seg01(t, T_QUEST - 0.1, b)); return (-3.1, 1.05, -1.05), lerp3((0.1, 2.4, 3.0), (1.6, 7.0, 14.0), v), 58.0
    if sc == 'who': return lerp3((-3.1, 1.45, -1.3), (-3.0, 1.45, -1.15), u), (-0.85, 1.35, 0.2), 46.0
    # morning: the frame-0 framing, gliding back to exactly frame 0's start
    v = sm(seg01(t, T_MORN, DUR)); return O_POS + O_PUSH * (1 - v) * 0.6, O_TGT, O_FOV

# =====================================================================================================================
#                                                      WORLD
# =====================================================================================================================
def visible(cam, fov, p, m=0.35):
    x, y = look._screen(cam, fov, W, H, V([p], float)); cx, cy, cz, yaw, pitch = cam
    d = V(p, float) - V((cx, cy, cz)); f = Camera.direction(yaw, pitch)
    return float(d @ f) > -0.5 and -m * W < x[0] < (1 + m) * W and -m * H < y[0] < (1 + m) * H + H
_PC = {}
def cast(t):
    if t in _PC: return _PC[t]
    if len(_PC) > 4: _PC.clear()
    out = {}
    out['tobin'] = tobin(t); out['hero'] = hero(t); out['mom'] = mom(t); out['baker'] = baker(t); out['guard'] = guard(t)
    out['adv'] = [adv(i, t) for i in range(3)]; out['vil'] = [villager(i, t) for i in range(2)]; out['dragon'] = dragon_p(t)
    _PC[t] = out; return out
def ring(c, r, frac, col, n=28):
    Q = []
    for i in range(n):
        if i / n >= frac: break
        a0 = 2 * PI * i / n; a1 = 2 * PI * (i + 0.8) / n; c_ = V(c, float)
        q = hd.face([tuple(c_ + V((r * math.sin(a0), 0.03, r * math.cos(a0)))), tuple(c_ + V((r * math.sin(a1), 0.03, r * math.cos(a1)))),
                     tuple(c_ + V(((r + 0.09) * math.sin(a1), 0.03, (r + 0.09) * math.cos(a1)))), tuple(c_ + V(((r + 0.09) * math.sin(a0), 0.03, (r + 0.09) * math.cos(a0))))], col, emit=True)
        Q += [q] if q else []
    return Q
def dust(t, t0, c, life=1.2, n=22, r0=1.2, r1=4.2):
    if not (t0 <= t < t0 + life): return []
    u = seg01(t, t0, t0 + life); Q = []; c = V(c, float)
    for i in range(n):
        a = 2 * PI * (i + 0.5 * hsh(i, 7)) / n; r = lerp(r0, r1, 1 - (1 - u) ** 2) * (0.85 + 0.3 * hsh(i, 8)); s_ = 0.35 * (1 - u) + 0.08
        p = c + V((r * math.sin(a), 0.2 + 0.5 * u * hsh(i, 9), r * math.cos(a)))
        Q += hd.bx(tuple(p), hd.Ry(a), (s_, s_ * 0.7, s_), mixc((196, 176, 140), (226, 210, 180), u))
    return Q
def smoke(t, D):
    if D is None or D.get('fly'): return []
    hc = V(D['base']) + hd.Ry(D['yaw']) @ V(D['head']); Q = []
    nose = hc + hd.Ry(D['yaw']) @ V((0, 0.1, 0.9))
    for i in range(5):
        u = ((t * 0.7 + i / 5) % 1.0); p = nose + V((0.15 * math.sin(i * 2 + t), 0.2 + 1.1 * u, 0.1 * u)); s_ = 0.05 + 0.12 * u
        Q += hd.ellip(tuple(p), np.eye(3), (s_, s_, s_), 6, 4, mixc((150, 146, 140), (200, 196, 190), u))
    return Q
def fire_glow(D):
    if D is None or D.get('_fire', 0) <= 0.05: return [], None
    R = hd.Ry(D['yaw']) @ hd.Rx(-D.get('pitch', 0.0)); by = 1.15 + 0.5 * D.get('lie', 0.0)
    hc = V(D['base']) + R @ V(D['head']); RH = R @ hd.Rx(-D.get('hpitch', 0.0)); p = hc + RH @ V((0, -0.08, 0.55))
    f = D['_fire']; Q = hd.ellip(tuple(p), RH, (0.16 * f, 0.08 * f, 0.3 * f), 8, 4, (255, 170, 60))
    for q in Q: q['emit'] = True
    return Q, (tuple(p + V((0, 0, -0.4))), (255, 150, 60), 1.8 * f)
P2C = (120, 200, 255)
def p2_power(t):
    """0 before PRESS START, charges to ~0.6 while it blinks, 1.0 spike at JOIN, settles at 0.35 until the sword cut"""
    if t < T_P2 or t >= cut_t('sword'): return 0.0
    if t < T_JOIN: return 0.6 * sm(seg01(t, T_P2, T_JOIN))
    return 0.35 + 0.65 * math.exp(-(t - T_JOIN) / 0.25)
def p2_fx(t):
    """the Player 2 transformation: charging ring + rising sparks, then the JOIN shockwave + dust (30 Nov, Enes: make it epic)"""
    if scene(t) != 'rise': return []
    Q = []; c = V(TDOOR, float); pw = p2_power(t)
    Q += ring(tuple(c), 0.55, seg01(t, T_RISE, T0['22'] + 0.3) if t < T_JOIN else 1.0, P2C, n=32)
    if t >= T_JOIN:
        u = seg01(t, T_JOIN, T_JOIN + 0.55)
        if u < 1: Q += ring(tuple(c), lerp(0.6, 4.2, 1 - (1 - u) ** 2), 1.0, mixc((235, 248, 255), P2C, u), n=48)
    n_ = int(6 + 22 * min(1.0, pw * 1.4)); spd = 0.9 + 1.6 * max(0.0, pw - 0.5)
    for i in range(n_):
        a_ = 2 * PI * hsh(i, 41); r_ = 0.3 + 0.3 * hsh(i, 42) + (0.15 * seg01(t, T_JOIN, T_JOIN + 0.4) if t >= T_JOIN else 0.0)
        h_ = ((t * spd * (0.6 + 0.5 * hsh(i, 43)) + hsh(i, 44)) % 1.0); sz = 0.022 * (1 - h_) + 0.008
        q = hd.bx((c[0] + r_ * math.sin(a_), 0.05 + 2.1 * h_, c[2] + r_ * math.cos(a_)), hd.Ry(a_), (sz, sz, sz), mixc((200, 235, 255), P2C, h_))
        for q_ in q: q_['emit'] = True
        Q += q
    return Q
def world(t, cam, fov):
    C = cast(t); sc = scene(t)
    layers = [get_set('sq'), get_set('sky'), dtx.birds(t)]
    def add(spec, P, fn=None):
        if P is None: return
        if not visible(cam, fov, V(P['base']) + V((0, 1.0, 0))): fn(P) if fn else hd.human(spec, P); return
        layers.append(fn(P) if fn else hd.human(spec, P))
    add(TOBIN, C['tobin']); add(None, C['hero'], hero_q); add(MOM, C['mom']); add(BAKER, C['baker']); add(GUARD, C['guard'])
    for i, P in enumerate(C['adv']): add(ADV[i], P)
    for sp, P in C['vil']:
        if sc != 'rise': add(sp, P)                                                                # (the low hero angle: no villager glued behind Tobin)
    # props held
    layers.append(baker_loaf(C['baker'], t))
    if '_rwrist' in C['guard']: layers.append(guard_spear(C['guard'], t))
    hs = hero_sword(C['hero'], t)
    if hs is not None and '_rwrist' in C['hero']: layers.append(hd.sword(tuple(hs[0]), tuple(hs[1]), tuple(hs[2]), length=0.85))
    ts = tobin_sword(C['tobin'], t)
    if ts is not None: layers.append(hd.sword(tuple(ts[0]), tuple(ts[1]), tuple(ts[2]), length=0.85))
    D = C['dragon']
    if D is not None: layers.append(dtx.dragon(D))
    layers.append(dust(t, T_LAND[1] - 0.05, DR_P)); layers.append(smoke(t, D))
    fq, fl = fire_glow(D); layers.append(fq)
    if T_RING[0] - 0.05 <= t < T_UP[1] + 0.2: layers.append(ring((BODY_C[0], 0.0, BODY_C[2] + 0.25), 1.05, seg01(t, *T_RING) if t < T_RING[1] else 1.0, (120, 255, 150)))
    layers.append(p2_fx(t))
    for t0 in (T_SH0, T_SH1):                                                                      # the dragon's shadow sweeps over the square
        sw = seg01(t, t0 - 0.1, t0 + 0.75)
        if 0 < sw < 1:
            c = V((7.0 - 15.0 * sw, 0.02, 4.5 - 4.0 * sw)); R = hd.Ry(math.atan2(-15.0, -4.0))
            shp = [(0, 2.2), (0.5, 0.8), (4.2, 0.2), (0.6, -0.4), (0.25, -2.6), (-0.25, -2.6), (-0.6, -0.4), (-4.2, 0.2), (-0.5, 0.8)]
            q = hd.face([tuple(c + R @ V((x * 1.2, 0, z * 1.2))) for x, z in shp], (92, 80, 72)); layers.append([q] if q else [])
    L = [((40, 14, 50), (255, 222, 180), 2.5), ((-20, 18, -10), (176, 186, 226), 1.0), ((-2.0, 3.0, -3.0), (255, 236, 210), 0.5)]
    if fl: L.append(fl)
    if p2_power(t) > 0: L.append((tuple(V(TDOOR) + V((0, 1.1, 0)) + V((math.sin(PI + 0.45), 0, math.cos(PI + 0.45))) * 0.7), P2C, 2.2 * p2_power(t)))
    if T_UP[0] <= t < T_SLASH + 1.0: L.append((tuple(V(HERO_STAND) + V((0, 1.4, -0.6))), (170, 255, 190), 0.6 * win(t, T_UP[0], T_SLASH + 1.0, 0.2)))
    if T_RING[0] <= t < T_UP[1]: L.append(((BODY_C[0], 0.7, BODY_C[2]), (120, 255, 150), 0.8 * seg01(t, *T_RING)))
    return layers, L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t, cam, fov)
    R = Renderer(W, H, fog=(226, 196, 170))
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=40, fog_end=420, ambient=0.5, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.04, 1.0, 0.95]) - 128) * 1.28 + 124, 0, 255)
    for t0 in (T_SH0, T_SH1):                                                                      # the square darkens under the shadow
        k = win(t, t0 + 0.05, t0 + 0.6, 0.15)
        if k > 0: a = a * (1 - 0.22 * k)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), (cam, fov)

# ======================= overlays (1080 x 1920) =======================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else int(x)
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(cov=('NPC\'LER NEDEN', 'YENI BIR SEY', 'SOYLEYEMEZ?') if TRL else ('WHY CAN\'T NPCS', 'SAY ANYTHING', 'NEW?'),
          q=('BIRINCI OYUNCU MU', 'IKINCI MI?') if TRL else ('PLAYER 1 OR', 'PLAYER 2?'),
          bread='TAZE EKMEK!' if TRL else 'FRESH BREAD!', guard='KIMSE GECEMEZ!' if TRL else 'NOBODY PASSES!', mom='HOS GELDIN, YOLCU!' if TRL else 'WELCOME, TRAVELER!',
          v1='GUZEL HAVA!' if TRL else 'NICE WEATHER!', v2='NE GUZEL GUN!' if TRL else 'WHAT A DAY!', gold='ALTINLARI GETIRIN!' if TRL else 'BRING ME YOUR GOLD!',
          cont='DEVAM?' if TRL else 'CONTINUE?', p2='2. OYUNCU' if TRL else 'PLAYER 2', start='START\'A BAS' if TRL else 'PRESS START', joined='2. OYUNCU KATILDI' if TRL else 'P2 JOINED',
          revive='X BASILI TUT: DIRILT' if TRL else 'HOLD X: REVIVE', quest='GOREV TAMAM' if TRL else 'QUEST COMPLETE',
          baker='FIRINCI' if TRL else 'BAKER', guardn='MUHAFIZ' if TRL else 'GUARD', momn='ANNE' if TRL else 'MOM', dr='EJDERHA' if TRL else 'DRAGON',
          hp='CAN' if TRL else 'HP', villn=('KOYLU', 'KOYLU') if TRL else ('VILLAGER', 'VILLAGER'), advn='KAHRAMAN' if TRL else 'HERO')
for _v in TX.values():
    for _s in (_v if isinstance(_v, tuple) else (_v,)): font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230); GRY = (150, 150, 150); BLU = (70, 130, 255); GRN = (96, 236, 110)
def scr_pt(cf, p):
    cam, fov = cf; cx, cy, cz, yaw, pitch = cam; d = V(p, float) - V((cx, cy, cz))
    if float(d @ Camera.direction(yaw, pitch)) < 0.3: return None
    x, y = look._screen(cam, fov, W, H, V([p], float)); return x[0] * S, y[0] * S
def tag(d, cf, head, text, bg, fg=(20, 20, 24), sc=4, lift=0.36, box=None, boxcol=WHT, pop=1.0, maxd=7.5):
    if np.linalg.norm(V(head) - V(cf[0][:3])) > maxd: return None
    p = scr_pt(cf, V(head) + V((0, lift, 0)))
    if p is None or not (-200 < p[0] < 1280 and 0 < p[1] < 1900): return None
    x, y = p; w = tw(text, sc) + 24; h = 7 * sc + 18
    d.rectangle([x - w / 2 - 4, y - h - 4, x + w / 2 + 4, y + 4], fill=(0, 0, 0)); d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=bg)
    look.draw_cells(d, look.text_cells(text, int(x - tw(text, sc) / 2), int(y - h + 9), sc, fg), 0)
    if box:
        bs = 5 if pop >= 1 else 4; bw_ = tw(box, bs) + 40; bh = 7 * bs + 30; by = y - h - 22
        d.rectangle([x - bw_ / 2 - 5, by - bh - 5, x + bw_ / 2 + 5, by + 5], fill=(0, 0, 0)); d.rectangle([x - bw_ / 2, by - bh, x + bw_ / 2, by], fill=(250, 248, 240))
        d.polygon([(x - 14, by), (x + 14, by), (x, by + 18)], fill=(250, 248, 240))
        look.draw_cells(d, look.text_cells(box, int(x - tw(box, bs) / 2), int(by - bh + 15), bs, (24, 22, 30)), 0)
    return x, y
def tobin_tag(t):
    """(text, bg, fg) of Tobin's tag"""
    if scene(t) == 'morning': return 'P2', BLU, WHT
    if t < T_GLITCH: return '???', GRY, (40, 40, 44)
    if t < T_P2: return ('???' if int(t * 20) % 3 else 'P?2', (120, 120, 140) if int(t * 30) % 2 else GRY, WHT)
    if t < T_JOIN: return (TX['p2'] + ' - ' + TX['start'] if int(t * 3) % 2 == 0 else TX['p2'], BLU, WHT)
    return 'P2', BLU, WHT
def overlays(d, t, cf):
    C = cast(t); sc = scene(t)
    # name tags + dialogue boxes
    for i, (sp, P) in enumerate(C['vil']):
        if '_head' in P and sc in ('open', 'morning'): tag(d, cf, P['_head'], TX['villn'][i], WHT, sc=3, box=(TX['v1'] if i == 0 else TX['v2']) if box_on(i, t) else None)
    B = C['baker']
    if '_head' in B and sc in ('open', 'baker', 'dragon', 'morning'): tag(d, cf, B['_head'], TX['baker'], WHT, box=TX['bread'] if (talking(t, '02') or talking(t, '14') or (sc == 'open' and box_on(2, t, 3.0))) else None)
    G = C['guard']
    if '_head' in G and sc in ('guard', 'dragon'): tag(d, cf, G['_head'], TX['guardn'], WHT, box=TX['guard'] if (talking(t, '05') or talking(t, '15') or (sc == 'guard' and T_PASS[0] <= t)) else None)
    M = C['mom']
    if '_head' in M and sc in ('mom', 'beg'): tag(d, cf, M['_head'], TX['momn'], WHT, box=TX['mom'] if (talking(t, '08') or talking(t, '19') or (sc == 'mom' and t >= T0['08'])) else None)
    for i, P in enumerate(C['adv']):
        if P is not None and '_head' in P and sc in ('baker', 'guard'): tag(d, cf, P['_head'], TX['advn'], (230, 200, 120), sc=3)
    Hh = C['hero']
    if Hh is not None and '_head' in Hh and (sc not in ('down', 'beg', 'beat', 'glitch', 'rise', 'sword', 'revive') or t >= T_UP[1]): tag(d, cf, Hh['_head'], 'P1', BLU, WHT, sc=5, maxd=12)
    D = C['dragon']
    if D is not None and talking(t, '13'):
        hc = V(D['base']) + hd.Ry(D['yaw']) @ V(D['head']); tag(d, cf, tuple(hc), TX['dr'], (255, 140, 120), lift=0.7, box=TX['gold'])
    T = C['tobin']
    if '_head' in T:
        txt, bg, fg = tobin_tag(t); empty = sc in ('tag',) or (sc == 'ignored' and t >= tend('10') + 0.35)
        r = tag(d, cf, T['_head'], txt, bg, fg, sc=(5 if t < T_JOIN or t >= T_JOIN + 0.12 else 7) if sc in ('tag', 'glitch', 'beat', 'rise') else 4, box='...' if empty else None)
        if r is not None and T_JOIN <= t and sc != 'morning':                                       # small P2 HP bar under the tag
            x, y = r; d.rectangle([x - 70, y + 12, x + 70, y + 30], fill=(0, 0, 0)); d.rectangle([x - 64, y + 16, x - 64 + 128 * sm(seg01(t, T_JOIN, T_JOIN + 0.4)), y + 26], fill=GRN)
    # HUD
    if T0['16'] - 0.2 <= t < T_FALL + 1.2:                                                             # P1 HP drains at the swipe
        f = 1.0 - sm(seg01(t, T_SWIPE, T_SWIPE + 0.35))
        ctext(d, 'P1 ' + TX['hp'], 92, 5, (200, 220, 255), x=64); x0, x1, y0, y1 = 64, 620, 140, 170
        d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(0, 0, 0)); d.rectangle([x0, y0, x1, y1], fill=(50, 20, 24))
        if f > 0: d.rectangle([x0, y0, x0 + (x1 - x0) * f, y1], fill=(214, 40, 44) if f < 0.5 else (70, 200, 90))
    v = countdown(t)
    if v is not None:
        blink = (t - T_FALL) % 1.0 < 0.12
        if sc in ('glitch', 'rise'):                                                               # out of Tobin's way: small, top-left corner
            ctext(d, TX['cont'], 92, 5, (255, 236, 120), o=4, x=56); ctext(d, str(v), 140, 12 if not blink else 13, (255, 90, 70) if v <= 3 else WHT, o=5, x=56)
        else:
            ctext(d, TX['cont'], 300, 11, (255, 236, 120), o=7); ctext(d, str(v), 420, 26 if not blink else 28, (255, 90, 70) if v <= 3 else WHT, o=9)
    if sc == 'rise' and t < T_JOIN:                                                                # arcade PRESS START prompt; frantic blink while he says it
        on = (t - T_RISE) % 0.6 < 0.4 if t < T0['22'] else int(t * 14) % 2 == 0
        if on: ctext(d, TX['start'], 1480, 9, WHT, o=7)
    if T_JOIN <= t < T_JOIN + 1.3 and sc == 'rise':
        u = seg01(t, T_JOIN, T_JOIN + 0.15); ctext(d, TX['joined'], int(390 - 30 * (1 - u)), 13 if u < 1 else 10, (120, 200, 255), o=7)
    if T_RING[0] - 0.6 <= t < T_RING[1]:
        ctext(d, TX['revive'], 1500, 7, GRN, o=5)
        f = seg01(t, *T_RING); d.rectangle([300, 1590, 780, 1620], fill=(0, 0, 0)); d.rectangle([306, 1596, 306 + 468 * f, 1614], fill=GRN)
    if T_QUEST <= t < T_QUEST + 2.4 and sc in ('win', 'who'):
        pp = 1 - sm(seg01(t, T_QUEST, T_QUEST + 0.2)); s2 = 10 + int(round(3 * pp)); w = tw(TX['quest'], s2)
        d.rectangle([540 - w / 2 - 40, 330, 540 + w / 2 + 40, 330 + 8 * s2 + 50], fill=(20, 16, 40)); d.rectangle([540 - w / 2 - 40, 330, 540 + w / 2 + 40, 330 + 8 * s2 + 50], outline=GLD, width=8)
        ctext(d, TX['quest'], 355, s2, GLD, o=6)
    if T_SLASH <= t < T_SLASH + 0.5:
        u = seg01(t, T_SLASH, T_SLASH + 0.5); ctext(d, 'POW!', int(820 - 60 * u), 16, (255, 236, 120), o=9)
    cover(d, t); question(d, t)
def cover(d, t):
    if not (0 <= t < cut_t('baker') - 0.15): return
    sc = (9, 9, 12); y = 250; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[2] - 14, 540 + w / 2 + 30, ys[2] + 8 * sc[2] + 18], fill=(110, 16, 24))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, WHT, (255, 222, 40))): ctext(d, s, yy, c, col, o=6)
def question(d, t):
    if not (T_Q[0] <= t): return
    pop = sm(seg01(t, T_Q[0], T_Q[0] + 0.15)); sc1, sc2 = (9, 11) if pop >= 1 else (7, 9); y = 300
    w = max(tw(TX['q'][0], sc1), tw(TX['q'][1], sc2))
    d.rectangle([540 - w / 2 - 34, y - 26, 540 + w / 2 + 34, y + 8 * sc1 + 8 * sc2 + 56], fill=(14, 12, 26)); d.rectangle([540 - w / 2 - 34, y - 26, 540 + w / 2 + 34, y + 8 * sc1 + 8 * sc2 + 56], outline=GLD, width=6)
    ctext(d, TX['q'][0], y, sc1, WHT, o=5); ctext(d, TX['q'][1], y + 8 * sc1 + 26, sc2, (120, 200, 255), o=6)
COL = {'N': (242, 238, 226), 'T': (150, 210, 255), 'H': (170, 200, 255), 'A': (255, 214, 150), 'G': (220, 200, 200), 'D': (255, 150, 120), 'M': (255, 180, 200)}
def _sub_scr():
    if not TRL: return SCR
    import importlib.util as _iu
    sp_ = _iu.spec_from_file_location('nl_tts', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'tts', 'nl.py'))
    m_ = _iu.module_from_spec(sp_); sp_.loader.exec_module(m_); TRS = m_.TR_SUB
    out = dict(SCR); sent = {}
    for k, v in SCR['sent'].items():
        if len(v) == len(TRS[k]): sent[k] = [[a, b, tx] for (a, b, _), tx in zip(v, TRS[k])]
        else: sent[k] = [[v[0][0], v[-1][1], ' '.join(TRS[k])]]
    out['sent'] = sent
    return out
if TRL: SUBS = look.Subtitles(_sub_scr(), LINES, W, H, S, COL, title_key='none', n=17, sub_y=0.64, hil={'TOBIN.', 'OYUNCUYMUŞUM.'})
else:    # 30 Nov (Enes): one-word pop captions like the Roblox-story TikToks, no black box; Tobin + narrator yellow, others white
    _WHT = (250, 248, 240)
    SUBS = look.WordPop(SCR, LINES, W, H, S, {'A': _WHT, 'G': _WHT, 'M': _WHT, 'H': _WHT, 'D': (255, 150, 110)}, sub_y=0.64,
                        hil={'SAME', 'PLAYER', 'START', 'ZERO', 'NPC'})
from nightkit import cta
CTA = cta.Achievement(t0=T_QUEST + 2.5, lang=SUB_LANG, dur=F(0.5), y=330)
_yy, _xx = np.mgrid[0:H * S, 0:W * S]; _VIG = (1 - 0.5 * np.clip(((_xx / (W * S) - 0.5) / 0.62) ** 2 + ((_yy / (H * S) - 0.45) / 0.62) ** 2, 0, 1)).astype(np.float32)
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    overlays(d, t, cf)
    arr = np.asarray(im).astype(np.float32)
    arr = SUBS.apply(arr, t); arr = CTA.apply(arr, t)
    if T_GLITCH <= t < T_P2 and int(t * 24) % 3 == 0: arr = np.roll(arr, 12, axis=1)                                 # tag glitch jitter
    if scene(t) == 'rise':                                                                         # focus: dark edges while he powers up
        k = win(t, T_RISE, cut_t('sword') + 0.3, 0.3); arr = arr * (1 - (1 - _VIG) * k)[..., None]
    if T_JOIN - 0.02 <= t < T_JOIN + 0.25: arr = arr + (V((215, 235, 255)) - arr) * 0.65 * (1 - seg01(t, T_JOIN, T_JOIN + 0.25))   # blue-white JOIN flash
    if T_JOIN <= t < T_JOIN + 0.4:                                                                 # screen shake
        a_ = 22 * (1 - seg01(t, T_JOIN, T_JOIN + 0.4)); arr = np.roll(arr, (int(a_ * math.sin(t * 97)), int(a_ * math.cos(t * 71))), axis=(0, 1))
    if T_UP[0] <= t < T_UP[0] + 0.2: arr = arr + (V((170, 255, 190)) - arr) * 0.45 * (1 - seg01(t, T_UP[0], T_UP[0] + 0.2))
    if T_SLASH <= t < T_SLASH + 0.1: arr = arr + (255 - arr) * 0.6
    if T_SWIPE <= t < T_SWIPE + 0.08: arr = arr + (255 - arr) * 0.3
    return arr

# derived points
def _init():
    global KNOCK_PT, HERO_STAND, HERO_SHOULDER, SW_AIR, SW_DROP2
    HERO_STAND = (H_DOWN[0], 0.0, H_DOWN[2])
    Bp = baker(T_KNOCK); hd.human(BAKER, Bp); g = grip_pt(Bp, 'r', 0.04, 0.0); KNOCK_PT = tuple(g + hd.Ry(Bp['yaw']) @ V((-0.12, 0.05, 0.08)) + V((-0.06, 0.04, 0)))
    Hp = hero(T_FALL + 0.5); hero_q(Hp); HERO_SHOULDER = tuple(Hp['_rsh'])
    Hs = hero(T_SWIPE); hero_q(Hs); SW_AIR = tuple(grip_pt(Hs, 'r', 0.06, 0.0))
    SW_DROP2 = (TS_SW[0] + 0.35, 0.03, TS_SW[2] + 0.3)
_init()

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (b - a) * f, 2) for i, (n_, a) in enumerate(CUTS) for b in [CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR] for f in (0.15, 0.6)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_nl_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_nl.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=(CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR), action=nm) for i, (nm, a) in enumerate(CUTS)],
          texts=lambda: [('hud', s, 9) for s in TX['cov']])

# ======================= AUDIO =======================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=67); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, glide=0.0, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); fr_ = f * (1 + glide * tt / d); ph = np.cumsum(fr_) / sr
        x = sum(a * np.sin(2 * np.pi * ph * (k + 1)) for k, a in enumerate(harm)); put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def nb(t0, d, lo, hi, v, seed, shape=2, buf=None): put(FX if buf is None else buf, s.filt_short(s.noise(d, seed), lo=lo, hi=hi) * np.sin(np.pi * s.T(d) / d) ** shape, t0, v)
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    # village bed: market murmur + birds; it does NOT react to the dragon (the NPCs don't); stops for the wordless beat
    live = np.ones(n) - np.clip(np.minimum((t - T_BEAT[0]) / 0.25, (T_JOIN + 0.4 - t) / 0.5), 0, 1)
    BED += s.filt(s.rng.normal(0, 1, n), lo=250, hi=1400) * 0.012 * (0.7 + 0.3 * np.sin(t * 2.1) * np.sin(t * 0.7)) * live
    k = 0; x = 0.3
    while x < DUR:
        if not (T_BEAT[0] - 0.1 < x < T_JOIN + 0.3):
            m0 = 88 + 6 * hsh(k, 3)
            for j in range(2 + int(3 * hsh(k, 4))): tone(x + 0.09 * j, m0 + 3 * hsh(j, k), 0.07, 0.006, dec=30, glide=0.25 * (1 if j % 2 else -1), buf=BED)
        x += 0.5 + 1.3 * hsh(k, 5); k += 1
    # cheerful village tune (from 0 to the landing, back in the morning), a co-op theme after P2 JOINED
    def tune(a, b, mel, step=0.24, v=0.016, base=0):
        x = a; k = 0
        while x < b:
            tone(x, mel[k % len(mel)] + base, step * 0.9, v, dec=6, harm=(1.0, 0.0, 0.3), buf=MUS)
            if k % 2 == 0: tone(x, mel[k % len(mel)] - 24 + base, step * 1.8, v * 0.7, dec=3, harm=(1.0, 0.5), buf=MUS)
            x += step; k += 1
    VILL = [72, 76, 79, 76, 77, 74, 71, 74, 72, 76, 79, 84, 83, 79, 77, 74]
    tune(0.0, T_LAND[0], VILL)
    tune(T_JOIN + 0.1, T_QUEST, [69, 72, 76, 79, 77, 76, 72, 74, 76, 79, 81, 84], step=0.2, v=0.02)
    # danger: low drone + drum under the dragon until the wordless beat; back under the sword / revive
    def drone(a, b, v=0.03):
        d_ = b - a
        if d_ <= 0: return
        tt = s.T(d_); env = np.minimum(1, tt / 0.4) * np.minimum(1, (d_ - tt) / 0.3)
        put(MUS, (np.sin(2 * np.pi * 49 * tt) + 0.5 * np.sin(2 * np.pi * 73.4 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 2.0 * tt)) * env, a, v)
    drone(T_LAND[0], T_BEAT[0]); drone(T_PICK - 0.3, T_UP[0], 0.035)
    x = T0['13']
    while x < T_BEAT[0] - 0.3: thud(x, 50, 0.09, 0.3, buf=MUS); x += 0.5
    # shadow whooshes
    for t0 in (T_SH0, T_SH1): nb(t0 - 0.2, 1.0, 80, 900, 0.09, 11 + int(t0)); tone(t0 - 0.1, 31, 0.9, 0.05, dec=2, harm=(1.0, 0.5))
    # rock bread
    for j in range(2): thud(T_KNOCK + 0.25 * j, 220, 0.09, 0.08); nb(T_KNOCK + 0.25 * j, 0.05, 1500, 5000, 0.05, 20 + j, 0.5)
    # footsteps of the heroes passing the guard
    for j in range(12): thud(T_PASS[0] + 0.25 + 0.21 * j, 90, 0.03, 0.08)
    # the landing: wing beats, thud + dust, the roar under line 13
    for j in range(5): nb(T_LAND[0] - 0.7 + 0.32 * j, 0.3, 100, 700, 0.06, 30 + j)
    thud(T_LAND[1] - 0.02, 38, 0.3, 0.9); nb(T_LAND[1], 0.9, 200, 3000, 0.07, 36)
    nb(T0['13'] - 0.05, SCR['dur']['13'] + 0.3, 60, 500, 0.05, 37, 1.0)
    # charge, swipe, fall
    for j in range(4): thud(T_CHARGE[0] + 0.15 * j, 110, 0.05, 0.08)
    nb(T_SWIPE - 0.15, 0.3, 300, 3000, 0.08, 40); thud(T_SWIPE, 70, 0.2, 0.4); thud(T_FALL - 0.05, 55, 0.18, 0.4)
    tone(T_FALL + 0.1, 67, 0.3, 0.03, dec=4, harm=(1.0, 0.5)); tone(T_FALL + 0.4, 63, 0.3, 0.03, dec=4, harm=(1.0, 0.5)); tone(T_FALL + 0.7, 58, 0.6, 0.03, dec=3, harm=(1.0, 0.5))
    # the countdown beeps (one per number)
    last = None; x = T_FALL
    while x < T_RING[1]:
        v = countdown(x)
        if v != last: tone(x, 81 if v > 3 else 86, 0.12, 0.028, dec=12); last = v
        x += 0.01
    # the wordless beat: no bed, only the countdown beeps + a low heartbeat (no dead silence)
    x = T_BEAT[0] + 0.1
    while x < T0['20'] + 0.6: thud(x, 48, 0.16, 0.25); thud(x + 0.22, 44, 0.11, 0.25); x += 0.85
    tt = s.T(T0['20'] + 0.8 - T_BEAT[0]); put(MUS, np.sin(2 * np.pi * 110 * tt) * np.minimum(1, tt / 0.8) * 0.5 * (1 + np.sin(2 * np.pi * 0.4 * tt)), T_BEAT[0], 0.012)
    # glitch + PRESS START chime + join
    nb(T_GLITCH, T_P2 - T_GLITCH, 2000, 9000, 0.03, 50, 0.3)
    tone(T_P2, 76, 0.14, 0.03, dec=10); tone(T_P2 + 0.14, 83, 0.3, 0.03, dec=6)
    tone(T_JOIN, 79, 0.12, 0.03, dec=10); tone(T_JOIN + 0.1, 84, 0.12, 0.03, dec=10); tone(T_JOIN + 0.2, 88, 0.4, 0.03, dec=5)
    # 30 Nov: the power-up -> riser (sweep + rising noise) from PRESS START to JOIN, then a boom + burst + shimmer
    d_ = T_JOIN - T_RISE; tt = s.T(d_); fq = 110 * 2 ** (2.0 * tt / d_); env = (tt / d_) ** 1.5
    put(FX, (np.sin(2 * np.pi * np.cumsum(fq) / sr) + 0.4 * np.sin(4 * np.pi * np.cumsum(fq) / sr)) * env, T_RISE, 0.035)
    for j in range(6): nb(T_RISE + d_ * j / 6, d_ / 6 + 0.05, 300 + 500 * j, 1500 + 1500 * j, 0.012 + 0.007 * j, 80 + j, 1.0)
    thud(T_JOIN, 38, 0.38, 1.3); thud(T_JOIN + 0.02, 70, 0.16, 0.4); nb(T_JOIN, 0.8, 150, 6000, 0.12, 90, 0.5)
    for j, m in enumerate((88, 91, 95, 100)): tone(T_JOIN + 0.3 + 0.07 * j, m, 0.5, 0.012, dec=5)
    # sword pick + drop, the dragon rears (fire build-up), slide
    nb(T_PICK, 0.15, 2000, 8000, 0.04, 60); nb(T_REAR - 0.2, T_DROP - T_REAR + 1.5, 80, 900, 0.07, 61, 0.6)
    tone(T_DROP + 0.15, 96, 0.4, 0.03, dec=8, harm=(1.0, 0.6)); nb(T_SLIDE[0], 0.5, 300, 2500, 0.05, 62)
    # revive hum + chime
    d_ = T_RING[1] - T_RING[0]; tt = s.T(d_); put(FX, np.sin(2 * np.pi * (220 + 220 * tt / d_) * tt) * np.minimum(1, tt / 0.2), T_RING[0], 0.025)
    for j, m in enumerate((84, 88, 91, 96)): tone(T_RING[1] + 0.06 * j, m, 0.3, 0.025, dec=6)
    # slash + POW + flee wings + quest fanfare
    nb(T_SLASH - 0.12, 0.2, 1500, 9000, 0.1, 70); thud(T_SLASH, 60, 0.22, 0.4)
    for j in range(5): nb(T_FLEE[0] + 0.28 * j, 0.25, 100, 700, 0.06 * (1 - j / 6), 72 + j)
    for j, m in enumerate((72, 76, 79, 84)): tone(T_QUEST + 0.12 * j, m, 0.35 if j < 3 else 0.8, 0.03, dec=4, harm=(1.0, 0.0, 0.3))
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'nl', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fx = FX * (0.6 + 0.4 * gd)
    L = bed + fx; R_ = np.roll(bed, 700) + np.roll(fx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.16, length=1.6, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'npc_line.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'nl')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
