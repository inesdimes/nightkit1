"""WHY CAN'T NPCS LEAVE THEIR VILLAGE? (Insert Disc 2, 1 Dec 2026) ~60 s final (x1.2 after), nightkit HD, 9:16. Brief: briefs/village_edge.md.
Third "Roblox like" story. ONE RULE drives every picture: the world only exists inside a LOADED ZONE (fx.render_zones):
the village patch (radius R around VC, ending at the MILLBROOK sign) and a ring around the hero. Anything outside is gone; the
band at the edge crumbles into rising glowing cubes. The cow, the bread, the chicken, the bakery and finally the hero's own road
all vanish the same way, so the viewer learns it once.
Beats: a cow walks past the sign and breaks into pixels -> bread, chickens, Uncle Bram's hat -> the guard (back to the sign) ->
the hero walks IN from the void, the world pops in around him -> he stops coming (DAYS SINCE LAST PLAYER), the sign moves in one
step a night, the bakery goes -> Mom pulls Tam inside, the sign at the door (wordless beat) -> NEW GAME: a new hero spawns ->
"stay close" -> Tam walks out inside his ring (his foot glitches at the edge, he stays) -> looks back: Mom waving on a shrinking
island -> QUIT GAME? YES: the hero greys + dissolves, his ring collapses, black -> a patch of grass flickers in under TAM: his own
ring -> he walks into the dark, flowers pop up, a sign pops in ahead (its back to us). Cut to frame 1. No "part 2" text (Enes).
Voices: tools/tts/ve.py (narrator Tam + Mom = Betul's clone, guard = Enes's clone).
Render:  python tools/render_seq.py examples/village_edge.py --prefix ve --seqs s1,s2,s3,s4,s5 / --master <out>
Stills:  TEST=seq python examples/village_edge.py -> test_ve.png  (TEST=1.0,2.0 = build seconds)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx
import dragon_taxes as dtx

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3 = dtx.hsh, dtx.lerp, dtx.lerp3
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def F(x): return round(x * 1.2, 4)
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'

# =====================================================================================================================
#                                                      TIMELINE (build seconds; the master is x1.2)
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 've', 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(0, 18)]
LEAD = {'00': 0.3, '03': 0.35, '06': 0.25, '08': 0.35, '10': 0.9, '12': 0.35, '15': 1.4, '16': 0.9}
GAP = {'00': 0.35, '01': 0.4, '02': 0.45, '03': 0.25, '04': 0.3, '05': 0.5, '06': 0.35, '07': 0.6, '08': 0.3, '09': 2.6, '10': 0.25,
       '11': 0.45, '12': 0.25, '13': 2.4, '14': 0.4, '15': 1.4, '16': 0.5, '17': 1.6}
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def wt(k, word, end=False):
    for a, b, w in SCR.get('words', {}).get(k, []):
        if word.lower() in w.lower(): return T0[k] + (b if end else a)
    return 0.5 * (T0[k] + tend(k))
DUR = round(_T_END, 3); N = int(round(DUR * FPS))
CUTS = [('cow', 0.0), ('gone', T0['01'] - 0.15), ('guard', T0['02'] - 0.2), ('hero', T0['03'] - 0.3), ('years', T0['06'] - 0.2),
        ('door', T0['08'] - 0.35), ('beat', tend('09') + 0.25), ('newgame', T0['10'] - 0.8), ('leave', T0['12'] - 0.3),
        ('back', tend('13') + 0.2), ('quit', T0['15'] - 1.3), ('ground', T0['16'] - 0.8), ('walk', T0['17'] - 0.4)]
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_t(nm): return dict(CUTS)[nm]
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(cut_t('hero'))), ('s2', fr(cut_t('hero')), fr(cut_t('door'))), ('s3', fr(cut_t('door')), fr(cut_t('leave'))),
        ('s4', fr(cut_t('leave')), fr(cut_t('quit'))), ('s5', fr(cut_t('quit')), N)]
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
# beats
T_COW = (0.0, 5.0)                                         # the cow plods out past the sign (crosses the edge ~2.4 s)
T_BREAD = (wt('01', 'Bread') - 0.55, wt('01', 'Bread') + 0.35)
T_CHICK = (wt('01', 'Chickens') - 0.7, wt('01', 'Chickens') + 0.5)
T_IN = (T0['03'] - 0.3, wt('05', "Where", end=False) + 0.4)  # hero 1 walks IN from the void
T_OUT = (T0['06'] - 0.2, tend('07') + 0.3)                # ... and later walks out for good
T_DAYS = (T0['06'] + 0.4, T0['07'] - 0.1)                  # DAYS SINCE LAST PLAYER 1 -> 2190
T_NIGHT = (T0['06'] + 0.8, T0['07'] + 0.6)
T_BAKERY = wt('07', 'closer') - 0.2                        # the edge eats the bakery
T_PULL = (T0['08'] - 0.1, T0['08'] + 1.0)
T_NEW = T0['10'] - 0.45                                    # NEW GAME: pillar + spawn
T_GO = (T0['12'] - 0.3, tend('13') + 0.2)                  # the new hero walks out, Tam beside him
T_GLITCH = wt('12', 'walked', end=False) - 0.1            # Tam's boot at the village edge
T_WAVE = (cut_t('back') + 0.3, cut_t('quit'))
T_QUITM = (T0['15'] - 1.2, T0['15'] - 0.35)               # QUIT GAME? > YES
T_FREEZE = T0['15'] - 0.3                                 # the hero greys + dissolves
T_COLLAPSE = (T0['15'] + 0.4, T0['15'] + 1.2)             # his ring shrinks to nothing
T_OWN = (T0['16'] - 0.5, T0['16'] + 0.6)                  # grass flickers in under Tam
T_STEP = (T0['17'] - 0.3, DUR - 0.1)                       # Tam walks into the dark
T_SIGN2 = T0['17'] + 0.6

# =====================================================================================================================
#                                                      WORLD LAYOUT
# =====================================================================================================================
VC = V((-1.2, 0.0, 0.2))                                    # the village zone centre (just in front of Mom's door)
ROAD_X = -0.5
def R_village(t):
    if t < T_NIGHT[0]: return 7.0
    if t < cut_t('door'):                                   # one step a night (three nights in this shot)
        u = seg01(t, T_NIGHT[0], T_BAKERY + 0.6); return 7.0 - 2.2 * (math.floor(u * 3 + 1e-6) / 3 + sm((u * 3) % 1.0) / 3 * 0.0) - 2.2 * sm(seg01(t, T_BAKERY - 0.3, T_BAKERY + 0.6)) * 0.0 - (0.0)
    if t < cut_t('newgame'): return lerp(2.9, 2.6, seg01(t, cut_t('door'), cut_t('newgame')))
    if t < cut_t('back'): return 2.6
    return lerp(2.6, 1.9, sm(seg01(t, cut_t('back'), cut_t('quit'))))
def R_v(t):
    """smooth stepping radius: 7.0 -> 4.8 in three nightly steps during 'years', then the door values"""
    if t < T_NIGHT[0]: return 7.0
    if t < cut_t('door'):
        u = seg01(t, T_NIGHT[0], T_BAKERY + 0.5); k = u * 3; n = math.floor(min(2.999, k)); f = sm(min(1.0, (k - n) / 0.5))
        return 7.0 - 0.75 * (n + f)
    return R_village(t)
def sign_pos(t):
    r = R_v(t); return VC + V((1.9, 0.0, math.sqrt(max(0.0, r * r - 1.9 ** 2))))
MOM_HOUSE = (-3.8, -0.6); DOOR = V((-2.3, 0.0, 0.24)); MOM_P = (-2.05, 0.0, 0.3)
BAKERY = (4.1, 3.6)
def village_static():
    Q = dtx.ground(-14, 14, -10, 9.5, 0.7, [(150, 138, 120), (136, 126, 110), (160, 146, 126), (128, 118, 104)], seed=11)
    Q += dtx.ground(-16, 16, 9.5, 34, 1.1, [(96, 124, 70), (104, 132, 74), (88, 116, 66)], seed=12)
    for j in range(34):                                                                         # the road out (+z)
        z0 = 2.0 + j * 1.0; z1 = z0 + 1.0
        Q.append(hd.face([(ROAD_X - 0.9, 0.012, z0), (ROAD_X - 0.9, 0.012, z1), (ROAD_X + 0.9, 0.012, z1), (ROAD_X + 0.9, 0.012, z0)], hd.shade((166, 146, 112), 0.9 + 0.12 * hsh(j, 2))))
    for (x, z, yaw, w, d, h, wl, rf) in ((MOM_HOUSE[0], MOM_HOUSE[1], -PI / 2, 3.8, 3.0, 2.7, (206, 192, 160), (150, 70, 52)),
                                         (3.9, -2.6, PI / 2, 3.6, 3.0, 2.8, (196, 184, 156), (120, 64, 50)),
                                         (-4.6, -6.0, 0.0, 3.6, 3.0, 2.6, (200, 186, 158), (126, 72, 54)),
                                         (1.4, -6.6, 0.0, 4.2, 3.2, 3.0, (204, 190, 162), (140, 66, 50))):
        Q += dtx.house(x, z, yaw, w, d, h, wl, rf)
    Q += hd.lathe((1.4, 0, 0.4), np.eye(3), [(0.6, 0), (0.6, 0.5), (0.48, 0.52)], 14, (150, 142, 130), cap1=True)        # the well
    for x in (-3.2, -2.6, -2.0, 0.6, 1.2, 1.8):                                                    # a low fence by the road end
        Q += hd.bx((x, 0.4, 5.9), np.eye(3), (0.05, 0.4, 0.05), (110, 80, 50))
    Q += hd.bx((-2.6, 0.72, 5.9), np.eye(3), (0.65, 0.04, 0.035), (130, 94, 60)) + hd.bx((1.2, 0.72, 5.9), np.eye(3), (0.65, 0.04, 0.035), (130, 94, 60))
    for i in range(26):                                                                            # trees out there (only seen in a ring)
        x = -15 + 30 * hsh(i, 3); z = 10 + 24 * hsh(i, 4)
        if abs(x - ROAD_X) < 2.2: continue
        Q += dtx.tree(x, z, 3.2 + 2.2 * hsh(i, 5), col=(60, 92, 56), trunk=(80, 60, 40), seed=i + 30)
    for i in range(8):                                                                              # lamps (warm, night)
        a = 2 * PI * i / 8 + 0.3; p = VC + V((4.6 * math.sin(a), 0, 4.6 * math.cos(a)))
        if abs(p[0] - ROAD_X) < 1.3 and p[2] > 0: continue
        Q += hd.bx((p[0], 1.0, p[2]), np.eye(3), (0.04, 1.0, 0.04), (60, 50, 40))
    return [q for q in Q if q]
def bakery_q():
    Q = dtx.house(BAKERY[0], BAKERY[1], PI / 2, 3.4, 3.0, 2.7, (214, 200, 170), (170, 90, 50))
    Q += hd.bx((BAKERY[0] - 0.4, 3.6, BAKERY[1] + 0.6), np.eye(3), (0.25, 0.6, 0.25), (130, 110, 100))
    return Q
LAMPS = []
for i in range(8):
    a = 2 * PI * i / 8 + 0.3; p = VC + V((4.6 * math.sin(a), 0, 4.6 * math.cos(a)))
    if abs(p[0] - ROAD_X) < 1.3 and p[2] > 0: continue
    LAMPS.append(V((p[0], 2.05, p[2])))
def lamp_q(night):
    Q = []
    for p in LAMPS: Q += hd.bx(tuple(p), np.eye(3), (0.11, 0.13, 0.11), (255, 210, 120) if night > 0.3 else (120, 100, 70), emit=night > 0.3)
    return Q
_SET = {}
def get_set(n):
    if n not in _SET: _SET[n] = village_static() if n == 'v' else bakery_q()
    return _SET[n]
def sign_q(p, back=False):
    """wooden sign post + board (the board faces -z = into the village; back=True: only the back of the board)"""
    p = V(p, float); Q = hd.bx(tuple(p + V((0, 0.75, 0))), np.eye(3), (0.06, 0.75, 0.06), (110, 80, 50))
    Q += hd.bx(tuple(p + V((-0.45, 1.3, 0))), np.eye(3), (0.62, 0.2, 0.04), (172, 132, 86))
    return Q

# =====================================================================================================================
#                                                      CAST
# =====================================================================================================================
TAM = dtx.KID
MOM = dtx.VIL2
GUARD = hd.spec(h=1.76, build=1.06, skin=(200, 154, 120), hair=(200, 198, 194), beard=(214, 212, 208), brow=(200, 198, 194), eye=(70, 70, 70),
                helmet=(124, 128, 138), tunic=(126, 38, 42), tunic2=(100, 30, 34), skirt=0.26, pants=(66, 56, 50), boots=(44, 34, 28))
BAKER = dtx.VIL3
HERO2 = hd.spec(**dict(dtx.KNIGHT, cloak=(176, 46, 40), hair=(196, 150, 70), tunic=(170, 160, 140), tunic2=(140, 132, 116)))
GUARD_P = (-2.55, 0.0, 6.45)
def cow_q(p, yaw, ph):
    """a box-ish cow walking along +z (white with black patches, pink nose, two horns)"""
    R = hd.Ry(yaw); c = V(p, float); WH = (236, 232, 224); BK = (40, 36, 36)
    def L(x, y, z): return c + R @ V((x, y, z))
    Q = hd.ellip(tuple(L(0, 0.95, 0)), R, (0.32, 0.3, 0.72), 12, 7, WH, colfn=lambda i, j, cl: BK if (math.sin(cl[0] * 9) + math.cos(cl[2] * 6)) > 1.1 else WH)
    hc = L(0, 1.15, 0.82 + 0.03 * math.sin(ph))
    Q += hd.ellip(tuple(hc), R, (0.16, 0.17, 0.24), 10, 6, WH) + hd.ellip(tuple(hc + R @ V((0, -0.07, 0.2))), R, (0.12, 0.09, 0.08), 8, 4, (232, 160, 160))
    for sd in (1, -1):
        Q += hd.limb(tuple(hc + R @ V((sd * 0.1, 0.13, -0.05))), tuple(hc + R @ V((sd * 0.2, 0.24, -0.04))), 0.025, 0.006, (230, 220, 190), n=5, m=1)
        Q += hd.ellip(tuple(hc + R @ V((sd * 0.07, 0.06, 0.17))), R, (0.022, 0.022, 0.01), 5, 3, (20, 20, 20))
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        sw = 0.18 * math.sin(ph + (0 if (sx * sz) > 0 else PI))
        top = L(sx * 0.2, 0.75, sz * 0.48); foot = top + R @ V((0, -0.72, sw))
        Q += hd.limb(tuple(top), tuple(foot), 0.07, 0.05, WH, n=6, m=1) + hd.limb(tuple(foot), tuple(foot + V((0, -0.04, 0))), 0.055, 0.055, BK, n=6, m=1)
    Q += hd.limb(tuple(L(0, 1.05, -0.72)), tuple(L(0.05, 0.6, -0.8)), 0.02, 0.015, WH, n=4, m=1)
    return [q for q in Q if q]
def chicken_q(p, yaw, ph):
    R = hd.Ry(yaw); c = V(p, float) + V((0, 0.04 * abs(math.sin(ph)), 0))
    Q = hd.ellip(tuple(c + V((0, 0.26, 0))), R, (0.13, 0.13, 0.18), 8, 5, (246, 242, 232)) + hd.ellip(tuple(c + R @ V((0, 0.42, 0.13))), R, (0.07, 0.08, 0.07), 7, 4, (246, 242, 232))
    Q += hd.ellip(tuple(c + R @ V((0, 0.42, 0.21))), R, (0.025, 0.02, 0.04), 5, 3, (240, 170, 40)) + hd.ellip(tuple(c + R @ V((0, 0.5, 0.13))), R, (0.015, 0.035, 0.04), 5, 3, (220, 40, 40))
    for sd in (1, -1): Q += hd.limb(tuple(c + R @ V((sd * 0.05, 0.15, 0))), tuple(c + R @ V((sd * 0.05, 0.0, 0.05 * math.sin(ph + (0 if sd > 0 else PI))))), 0.012, 0.012, (240, 170, 40), n=4, m=1)
    return [q for q in Q if q]
def hat_q(p):
    return hd.lathe(tuple(p), np.eye(3), [(0.0, 0.0), (0.26, 0.0), (0.27, 0.015), (0.15, 0.02), (0.14, 0.15), (0.0, 0.16)], 14, (90, 70, 50))
def bread_q(p, a):
    return hd.ellip(tuple(p), hd.Ry(a) @ hd.Rx(a * 0.7), (0.07, 0.06, 0.2), 8, 5, (198, 142, 74))
def flower_q(p, k, col):
    p = V(p, float); Q = hd.limb(tuple(p), tuple(p + V((0, 0.18 * k, 0))), 0.008, 0.006, (70, 140, 60), n=4, m=1)
    Q += emit_(hd.ellip(tuple(p + V((0, 0.2 * k, 0))), np.eye(3), (0.05 * k, 0.025 * k, 0.05 * k), 6, 3, col))
    return Q
def emit_(Q):
    for q in Q:
        if q: q['emit'] = True
    return [q for q in Q if q]

def walk(P, p0, p1, t, a, b, rate=7.0, stride=0.3):
    u = seg01(t, a, b); P['base'] = lerp3(p0, p1, u)
    if 0 < u < 1:
        ph = rate * math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / 1.5; ph = max(PI, round(ph / PI) * PI); f = 1 - sm(seg01(u, 0.9, 1.0))
        P['walk'] = u * ph; P['stride'] = stride * f; P['lift'] = 0.1 * f; P['yaw'] = ang_to(p0, p1)
    return u
def mouth_for(t, keys, base='neutral'):
    for k in keys:
        if talking(t, k) > 0: return 'open' if talking(t, k) > 0.5 else 'o'
    return base
TAM0 = (-1.0, 0.0, 5.45)
def tam_pose(t):
    sc = scene(t)
    P = dict(base=TAM0, yaw=0.15, eyes='open', mouth='neutral', brow=0.0, lean=0.04, head=(0.0, 0.05, 0.0), look=(0.2, 0.0))
    P['rh'] = (0.2, 0.74, 0.32); P['rgrip'] = 0.6; P['rpalm'] = (0.0, -1.0, 0.0); P['lh'] = (-0.2, 0.74, 0.32); P['lgrip'] = 0.6; P['lpalm'] = (0.0, -1.0, 0.0)
    if sc in ('cow', 'gone', 'guard', 'hero', 'years'):
        P['look'] = (0.35, 0.0) if t < 3.0 else (0.0, 0.0); P['head'] = (0.25 if t < 3.0 else 0.0, 0.05, 0.0)
        if sc == 'hero': P['eyes'] = 'wide'; P['brow'] = -0.5; P['mouth'] = 'o'
        return P
    if sc in ('door', 'beat'):
        P = dict(base=(-1.55, 0.0, 0.5), yaw=-1.9, eyes='open', mouth='neutral', brow=-0.3, lean=0.0, head=(0.0, 0.1, 0.0), look=(0.0, 0.2))
        P['rh'] = (0.2, 0.62, 0.1); P['lh'] = (-0.2, 0.62, 0.1)
        if sc == 'door':
            u = sm(seg01(t, *T_PULL)); P['base'] = lerp3((-0.2, 0.0, 1.4), (-1.55, 0.0, 0.5), u); P['yaw'] = lerp(-0.6, -1.9, u)
            if u < 1: P['walk'] = u * 2 * PI; P['stride'] = 0.2; P['lift'] = 0.06
        if sc == 'beat': P['yaw'] = 0.9; P['look'] = (0.0, 0.3); P['head'] = (0.0, 0.18, 0.0); P['brow'] = -0.2; P['eyes'] = 'open'
        return P
    if sc == 'newgame':
        P = dict(base=(-1.6, 0.0, 0.7), yaw=1.1, eyes='wide', mouth='o', brow=-0.3, lean=0.0, head=(0.0, 0.12, 0.0), look=(0.0, 0.1))
        return P
    if sc in ('leave', 'back', 'quit', 'ground', 'walk'):
        HP = hero2_pos(t); P = dict(base=tuple(V(HP) + V((-0.75, 0.0, -0.45))), yaw=0.0, eyes='open', mouth='neutral', brow=0.1, lean=0.05, head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
        if sc == 'leave':
            u = seg01(t, *T_GO)
            if 0 < u < 1: P['walk'] = u * 26 * PI; P['stride'] = 0.24; P['lift'] = 0.08
            if T_GLITCH <= t < T_GLITCH + 0.5: P['eyes'] = 'wide'; P['brow'] = -0.6; P['mouth'] = 'o'; P['look'] = (0.0, -0.6); P['head'] = (0.0, -0.2, 0.0)
        if sc == 'back':
            u = sm(seg01(t, cut_t('back'), cut_t('back') + 0.7)); P['yaw'] = lerp(0.0, PI - 0.25, u); P['look'] = (0.0, 0.05)
            P['eyes'] = 'open'; P['brow'] = 0.6; P['mouth'] = 'frown' if t > T_WAVE[0] + 1.0 else 'neutral'
        if sc == 'quit':
            P['yaw'] = 0.4; P['eyes'] = 'wide'; P['brow'] = -0.6; P['mouth'] = 'o'; P['look'] = (0.4, 0.1); P['head'] = (0.25, 0.05, 0.0)
        if sc == 'ground':
            P['yaw'] = 0.25; u = seg01(t, *T_OWN); P['head'] = (0.0, lerp(0.0, -0.55, sm(u)), 0.0); P['look'] = (0.0, -0.6 * sm(u)); P['eyes'] = 'wide' if u < 0.8 else 'open'
            P['brow'] = -0.3; P['mouth'] = 'o' if u < 0.6 else 'neutral'
        if sc == 'walk':
            u = seg01(t, *T_STEP); P['base'] = tuple(lerp3(TAM_LAST, V(TAM_LAST) + V((0.0, 0.0, 3.4)), u)); P['yaw'] = 0.0
            if 0 < u < 1: P['walk'] = u * 8 * PI; P['stride'] = 0.24; P['lift'] = 0.08
            P['head'] = (0.0, 0.15, 0.0); P['brow'] = 0.3; P['mouth'] = 'neutral'
        return P
    return P
def mom_pose(t):
    sc = scene(t)
    P = dict(base=MOM_P, yaw=PI / 2 + 0.4, eyes='open', mouth='neutral', brow=-0.3, lean=0.0, head=(0.0, 0.0, 0.0), look=(0.0, 0.0))
    P['rh'] = (0.25, 0.95, 0.15); P['lh'] = (-0.25, 0.95, 0.15)
    if sc == 'door':
        P['mouth'] = mouth_for(t, ('08',)); P['brow'] = -0.7
        u = win(t, T_PULL[0] - 0.3, T_PULL[1] + 0.3, 0.3); P['rh'] = lerp3(P['rh'], (0.3, 1.05, 0.55), u); P['rpalm'] = (0.0, -1.0, 0.3)
    if sc == 'beat':
        P['yaw'] = PI / 2 - 0.2; u = seg01(t, cut_t('beat'), cut_end('beat'))
        P['look'] = (0.35, -0.1) if u < 0.55 else (-0.2, -0.35); P['head'] = (0.3 if u < 0.55 else -0.1, -0.05 if u < 0.55 else -0.2, 0.0); P['brow'] = -0.6
    if sc == 'newgame':
        P['base'] = (-2.0, 0.0, 0.55); P['yaw'] = 1.2; P['mouth'] = mouth_for(t, ('11',)); P['brow'] = -0.5
        if t >= T0['11'] - 0.3: P['rh'] = (0.25, 1.15, 0.45); P['rpalm'] = (0.0, 0.0, 1.0)
    if sc in ('leave', 'back'):
        P['base'] = MOM_P; P['yaw'] = PI / 2 + 0.25
        if sc == 'back' and t >= T_WAVE[0]:
            s_ = math.sin((t - T_WAVE[0]) * 7); P['rh'] = (0.3 + 0.08 * s_, 1.6, 0.1); P['rpalm'] = (0, 0, 1.0); P['rgrip'] = 0.0
            P['mouth'] = 'smile'; P['brow'] = -0.6; P['eyes'] = 'open'
    return P
def guard_pose(t):
    P = dict(base=GUARD_P, yaw=PI, eyes='open', mouth=mouth_for(t, ('02',)), brow=0.5, lean=-0.03, head=(0.0, 0.18, 0.0), look=(0.0, 0.1))
    P['rh'] = (0.25, 1.05, 0.12); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0.0, 0.0); P['lh'] = (-0.25, 0.98, 0.1); P['lgrip'] = 0.3
    return P
def baker_pose(t):
    P = dict(base=(2.4, 0.0, 4.9), yaw=0.25, eyes='open', mouth='smile', brow=0.2, lean=0.0, head=(0.0, 0.1, 0.0), look=(0.0, 0.2))
    u = seg01(t, T_BREAD[0] - 0.4, T_BREAD[0]); v = seg01(t, T_BREAD[0], T_BREAD[0] + 0.25)
    P['rh'] = lerp3(lerp3((0.25, 1.0, 0.2), (0.3, 1.65, -0.25), sm(u)), (0.3, 1.7, 0.55), sm(v)); P['rpalm'] = (0, 0, 1.0); P['lh'] = (-0.25, 0.95, 0.15)
    return P
def hero1_pos(t):
    if t < T_IN[0]: return None
    if t < T_OUT[0]:
        u = seg01(t, *T_IN); return tuple(lerp3((ROAD_X, 0.0, 22.0), (ROAD_X, 0.0, 4.3), u))
    u = seg01(t, *T_OUT); return tuple(lerp3((ROAD_X, 0.0, 4.3), (ROAD_X, 0.0, 22.0), u))
def hero1_pose(t):
    p = hero1_pos(t)
    if p is None or t >= cut_t('door'): return None
    P = dict(base=p, yaw=PI if t < T_OUT[0] else 0.0, eyes='open', mouth='neutral', brow=0.2, lean=0.03, head=(0.0, 0.1, 0.0), look=(0.0, 0.0), cape_sway=0.1 * math.sin(t * 2))
    a, b = (T_IN if t < T_OUT[0] else T_OUT); u = seg01(t, a, b)
    if 0 < u < 1: P['walk'] = u * (b - a) * 5.0 * 2; P['stride'] = 0.3; P['lift'] = 0.1
    P['rh'] = (0.25, 1.0, 0.15); P['lh'] = (-0.25, 1.0, 0.15)
    return P
H2_SPAWN = V((ROAD_X + 0.1, 0.0, 1.6)); H2_END = V((ROAD_X, 0.0, 15.5))
def hero2_pos(t):
    if t < T_GO[0]: return tuple(H2_SPAWN)
    return tuple(lerp3(H2_SPAWN, H2_END, seg01(t, *T_GO)))
def hero2_pose(t):
    if t < T_NEW or t >= T_FREEZE + 2.0: return None
    p = hero2_pos(t); P = dict(base=p, yaw=0.0, eyes='open', mouth='neutral', brow=0.2, lean=0.03, head=(0.0, 0.1, 0.0), look=(0.0, 0.0), cape_sway=0.1 * math.sin(t * 2))
    if scene(t) == 'newgame': P['yaw'] = PI - 0.5
    u = seg01(t, *T_GO)
    if 0 < u < 1: P['walk'] = u * 26 * PI; P['stride'] = 0.3; P['lift'] = 0.1
    if t >= T_FREEZE - 0.05: P['walk'] = None
    P['rh'] = (0.25, 1.0, 0.15); P['lh'] = (-0.25, 1.0, 0.15)
    return P
TAM_LAST = None
def _init():
    global TAM_LAST
    TAM_LAST = tuple(V(hero2_pos(T_GO[1])) + V((-0.75, 0.0, -0.45)))
_init()

# =====================================================================================================================
#                                                      ZONES + CAMERA
# =====================================================================================================================
def hero_ring_r(t):
    """radius of the loaded ring around the active hero"""
    sc = scene(t)
    if sc in ('hero', 'years') and hero1_pos(t) is not None: return 3.4
    if t < T_NEW: return 0.0
    if t < T_NEW + 0.6: return 3.4 * sm(seg01(t, T_NEW, T_NEW + 0.6))
    if t < T_COLLAPSE[0]: return 3.4
    return 3.4 * (1 - sm(seg01(t, *T_COLLAPSE)))
def tam_ring_r(t):
    if t < T_OWN[0]: return 0.0
    u = seg01(t, *T_OWN); r = 1.35 * sm(u)
    if u < 1: r *= (0.55 + 0.45 * (int(t * 18) % 3 != 0))                                         # flickers on
    return r
def zones(t):
    Z = [(VC, R_v(t))] if scene(t) not in ('quit', 'ground', 'walk') else []
    hp = hero1_pos(t) if scene(t) in ('hero', 'years') else (hero2_pos(t) if t >= T_NEW else None)
    if hp is not None and hero_ring_r(t) > 0: Z.append((V(hp), hero_ring_r(t)))
    if tam_ring_r(t) > 0: Z.append((V(tam_pose(t)['base']), tam_ring_r(t)))
    return Z
def cam_shot(t):
    sc = scene(t); a = cut_t(sc); b = cut_end(sc); u = sm(seg01(t, a, b))
    if sc == 'cow': return lerp3((-0.4, 1.15, 9.2), (-0.45, 1.12, 8.9), u), V((-0.5, 1.0, 5.5)), 52.0
    if sc == 'gone': return lerp3((1.9, 1.45, 3.0), (1.8, 1.45, 3.3), u), V((0.0, 0.9, 7.8)), 52.0
    if sc == 'guard': return lerp3((-1.75, 1.5, 3.9), (-1.8, 1.5, 4.25), u), V((-2.45, 1.65, 7.2)), 42.0
    if sc == 'hero':
        hp = hero1_pos(t) or (ROAD_X, 0, 20)
        if t < T0['04']: return V((1.8, 6.5, 1.0)), V((ROAD_X, 0.8, 12.0)), 52.0                    # WIDE from high angle: something comes in
        return V((hp[0] + 2.2, 1.4, hp[2] - 3.4)), V((hp[0], 1.2, hp[2] + 1.0)), 50.0                # tracking him, the world popping in behind? no: ahead
    if sc == 'years': return lerp3((4.5, 9.5, -4.5), (4.0, 9.0, -3.8), u), V((-0.5, 0.0, 4.0)), 56.0
    if sc == 'door': return lerp3((0.6, 1.25, 2.3), (0.4, 1.25, 2.1), u), V((-1.8, 1.0, 0.3)), 48.0
    if sc == 'beat':
        k = seg01(t, a, b)
        if k < 0.4: return V((1.3, 1.15, 4.3)), V((-1.9, 1.1, 0.35)), 40.0                          # from the void: the sign post in front of their door
        if k < 0.7: return V((-0.55, 1.6, 1.0)), V((-2.05, 1.5, 0.3)), 34.0                       # Mom's face
        return V((-0.4, 1.0, 1.35)), V((-1.55, 0.95, 0.5)), 34.0                                    # Tam's face
    if sc == 'newgame': return lerp3((3.0, 2.2, 5.6), (2.8, 2.1, 5.2), u), V((-0.6, 1.2, 1.2)), 54.0
    if sc == 'leave':
        hp = V(hero2_pos(t)); return hp + V((1.6, 0.55, -1.7)), hp + V((-0.4, 0.4, 0.6)), 50.0
    if sc == 'back':
        tp = V(tam_pose(t)['base']); return tp + V((-0.55, 1.2, 1.2)) + V((-0.05, 0.0, 0.3)) * u, VC + V((-0.6, 0.9, 0)), 15.0
    if sc == 'quit':
        hp = V(hero2_pos(t)); return hp + V((2.3, 1.3, -2.4)), hp + V((-0.4, 1.0, 0.0)), 50.0
    if sc == 'ground':
        tp = V(tam_pose(t)['base']); return tp + V((0.9, 1.0, 1.4)) + V((-0.35, -0.1, -0.55)) * u, tp + V((0, 0.55, 0)), 44.0
    tp = V(tam_pose(t)['base']); return tp + V((0.35, 0.5, -1.8)), tp + V((0.0, 0.9, 2.5)), 50.0

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def night_k(t): return sm(seg01(t, *T_NIGHT))
def cow_state(t):
    if scene(t) != 'cow': return None
    u = seg01(t, *T_COW); p = (-0.15, 0.0, lerp(2.6, 9.4, u)); return p, 0.0, t * 6.0
def world(t, cam, fov):
    sc = scene(t); Z = zones(t); nk = night_k(t)
    def clip(Q): return fx.render_zones(Q, Z, band=1.1, voxel=0.13, t=t)
    layers = [clip(get_set('v'))]
    if t < T_BAKERY + 0.8: layers.append(clip(get_set('b')))
    layers.append(clip(lamp_q(nk)))
    if sc not in ('quit', 'ground', 'walk'): layers.append(sign_q(sign_pos(t)))
    if sc == 'cow':
        cs = cow_state(t); layers.append(clip(cow_q(*cs)))
    if sc == 'gone':
        b = seg01(t, *T_BREAD)
        if 0 < b < 1: p = lerp3((2.7, 1.7, 5.2), (2.2, 0.6, 8.6), b) + V((0, 0.9 * math.sin(PI * b), 0)); layers.append(clip(bread_q(p, b * 9)))
        c = seg01(t, *T_CHICK)
        if 0 < c < 1: layers.append(clip(chicken_q(lerp3((-0.2, 0, 5.6), (0.4, 0, 8.9), c), 0.1, t * 22)))
        layers.append(hd.human(BAKER, baker_pose(t)))
        if t >= wt('01', 'Uncle') - 0.2: layers.append(hat_q((-0.3, 0.02, 6.4)))
    if sc in ('cow', 'gone', 'guard', 'hero', 'years'):
        layers.append(hd.human(GUARD, guard_pose(t)))
        sp = guard_pose(t); layers.append(hd.limb((GUARD_P[0] - 0.25, 0.05, GUARD_P[2] - 0.12), (GUARD_P[0] - 0.25, 2.4, GUARD_P[2] - 0.12), 0.02, 0.02, (110, 80, 50), n=5, m=1))
        layers.append(hd.limb((GUARD_P[0] - 0.25, 2.4, GUARD_P[2] - 0.12), (GUARD_P[0] - 0.25, 2.62, GUARD_P[2] - 0.12), 0.04, 0.002, (190, 196, 206), n=5, m=1))
    TP = tam_pose(t); layers.append(hd.human(TAM, TP))
    if sc in ('door', 'beat', 'newgame', 'leave', 'back'): layers.append(hd.human(MOM, mom_pose(t)))
    h1 = hero1_pose(t)
    if h1 is not None: layers.append(dtx.knight(h1))
    h2 = hero2_pose(t)
    if h2 is not None:
        Q = hd.human(HERO2, h2)
        if t >= T_FREEZE:
            g = sm(seg01(t, T_FREEZE, T_FREEZE + 0.25)); Q = [dict(q, col=hd.mix(q['col'], (150, 150, 156), g)) for q in Q if q]
            Q = fx.dissolve(Q, t, T_FREEZE + 0.45, life=1.3, glow=(200, 210, 230))
        layers.append(Q)
    if sc == 'newgame': layers.append(fx.pillar(t, T_NEW, tuple(H2_SPAWN), life=1.6, r=0.55, h=8.0, col=(150, 220, 255)))
    if sc == 'leave' and T_GLITCH <= t < T_GLITCH + 0.45:
        ft = V(TP['base']) + V((0.1, 0.1, 0.15)); layers.append(fx.sparks(t, T_GLITCH, tuple(ft), life=0.4, n=10, r=0.3, hot=(200, 230, 255), cool=(80, 140, 255), seed=3))
    if sc in ('years', 'door', 'beat', 'newgame') and nk > 0.2: layers.append(fx.fireflies(t, tuple(VC + V((1.0, 0, 1.0))), box=(6, 2.0, 6), n=12, loop=DUR))
    if sc in ('ground', 'walk') and t >= T_OWN[0] + 0.3:                                          # flowers pop in where he steps
        TPb = V(TP['base']); Q = []
        for i in range(14):
            tf = T_OWN[0] + 0.3 + i * 0.32
            if t < tf: break
            k = sm(seg01(t, tf, tf + 0.18)); z_ = TAM_LAST[2] + (i - 1) * 0.28; x_ = TAM_LAST[0] + (0.35 if i % 2 else -0.3) + 0.15 * (hsh(i, 2) - 0.5)
            Q += flower_q((x_, 0.0, z_), k * (1.0 + 0.3 * hsh(i, 3)), [(255, 230, 120), (250, 160, 200), (180, 200, 255)][i % 3])
        layers.append(clip(Q))
    if sc == 'walk' and t >= T_SIGN2:
        k = sm(seg01(t, T_SIGN2, T_SIGN2 + 0.4)); sp_ = V(TAM_LAST) + V((0.6, 0.0, 4.6))
        Q = sign_q(sp_); Q = [dict(q, col=hd.mix((150, 200, 255), q['col'], k), emit=k < 0.6) for q in Q if q]
        if k > 0.05: layers.append(fx.dissolve(Q, -t, -T_SIGN2, life=0.4) if False else Q)
    # lights
    day = 1 - nk
    L = [((40, 16, -30), (255, 200, 150), 2.2 * day + 0.2), ((-20, 18, 10), (150, 160, 220), 0.6 + 0.4 * nk), ((-1.0, 3.0, 3.0), (255, 220, 180), 0.8 * day)]
    if nk > 0.05:
        for p in LAMPS: L.append((tuple(p), (255, 190, 110), 0.7 * nk))
        L.append(((-0.9, 2.3, 1.8), (255, 190, 130), 0.45 * nk))                                   # warm fill in front of Mom's door
    if sc in ('back',): L.append(((-1.2, 2.2, 1.4), (255, 190, 120), 2.0))
    if sc in ('leave', 'quit', 'back', 'ground', 'walk'):
        L.append((tuple(V(TP['base']) + V((0.6, 1.6, -0.6))), (190, 210, 255), 1.0))
    if sc == 'newgame': L.append((tuple(H2_SPAWN + V((0, 2.0, 0))), (160, 220, 255), 2.0 * win(t, T_NEW, T_NEW + 1.8, 0.2)))
    return layers, L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t, cam, fov); nk = night_k(t)
    R = Renderer(W, H, fog=(6, 6, 14))
    amb = lerp(0.42, 0.24, nk) if scene(t) not in ('quit', 'ground', 'walk') else 0.26
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=14, fog_end=60, ambient=amb, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.02, 1.0, 1.04]) - 90) * 1.15 + 96, 0, 255)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), (R, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(sign='MILLBROOK', days='GÜN: OYUNCUSUZ' if TRL else 'DAYS SINCE LAST PLAYER', new='YENİ OYUN' if TRL else 'NEW GAME',
          quit='OYUNDAN ÇIK?' if TRL else 'QUIT GAME?', yes='EVET' if TRL else 'YES', no='HAYIR' if TRL else 'NO',
          cov=("NPC'LER NEDEN", 'KÖYDEN', 'ÇIKAMAZ?') if TRL else ("WHY CAN'T NPCS", 'LEAVE THEIR', 'VILLAGE?'))
for _s in [TX['sign'], TX['days'] + ': 2190', TX['new'], TX['quit'], TX['yes'], TX['no'], *TX['cov']]: font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230); BLU = (120, 190, 255)
def cover(d, t):
    if not (0 <= t < 2.2): return
    sc = (9, 10, 11); y = 250; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[2] - 14, 540 + w / 2 + 30, ys[2] + 8 * sc[2] + 18], fill=(30, 60, 140))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, WHT, (255, 240, 120))): ctext(d, s, yy, c, col, o=6)
def overlays(d, t, cf):
    sc = scene(t); R, vi = cf
    def scr(p):
        q = R.project(tuple(p), vi); return None if q is None else (q[0] * S, q[1] * S, q[2])
    if sc not in ('quit', 'ground', 'walk'):                                                    # the sign's name, on the board
        sp = sign_pos(t); q = scr(sp + V((-0.45, 1.3, -0.05)))
        if q and q[2] < 16 and 0 < q[0] < 1080:
            s_ = max(2, min(9, int(round(9.0 * 3.0 / q[2])))); x = q[0] - tw(TX['sign'], s_) / 2; y = q[1] - 3.5 * s_
            look.draw_cells(d, look.text_cells(TX['sign'], int(x), int(y), s_, (60, 36, 20)), 0)
    if sc in ('hero', 'years'):
        h = hero1_pose(t)
        if h is not None:
            q = scr(V(h['base']) + V((0, 2.25, 0)))
            if q and 0 < q[0] < 1080 and q[2] < 22: d.rectangle([q[0] - 40, q[1] - 34, q[0] + 40, q[1] + 6], fill=(30, 60, 140)); ctext(d, 'P1', int(q[1] - 28), 4, WHT, o=0, x=int(q[0] - 22))
    if sc in ('newgame', 'leave', 'back', 'quit') and t < T_FREEZE + 0.3:
        h = hero2_pose(t)
        if h is not None:
            q = scr(V(h['base']) + V((0, 2.25, 0)))
            if q and 0 < q[0] < 1080 and q[2] < 30: d.rectangle([q[0] - 40, q[1] - 34, q[0] + 40, q[1] + 6], fill=(150, 40, 40)); ctext(d, 'P1', int(q[1] - 28), 4, WHT, o=0, x=int(q[0] - 22))
    if sc == 'years' and t >= T_DAYS[0]:
        u = seg01(t, *T_DAYS); n = int(round(1 + 2189 * u ** 2)); s = f"{TX['days']}: {n}"
        ctext(d, s, 300, 6, (255, 120, 110), o=5)
    if sc == 'newgame' and T_NEW - 0.1 <= t < T_NEW + 1.6:
        pop = 1 - sm(seg01(t, T_NEW - 0.1, T_NEW + 0.05)); s_ = 13 + int(3 * pop)
        if not (t > T_NEW + 1.3 and int(t * 16) % 2): ctext(d, TX['new'], 360, s_, GLD, o=8)
    if sc == 'quit' and T_QUITM[0] <= t < T_FREEZE + 0.15:
        x0, y0, w, h = 240, 520, 600, 330; op = sm(seg01(t, T_QUITM[0], T_QUITM[0] + 0.12))
        d.rectangle([x0 - 10, y0 - 10, x0 + w + 10, y0 + int(h * op) + 10], fill=(214, 190, 120)); d.rectangle([x0, y0, x0 + w, y0 + int(h * op)], fill=(16, 14, 34))
        if op >= 1:
            ctext(d, TX['quit'], y0 + 40, 9, WHT)
            sel = 1 if t < T_QUITM[1] - 0.25 else 0                                                 # the cursor moves NO -> YES
            for i, s in enumerate((TX['yes'], TX['no'])):
                y = y0 + 150 + i * 80; on = i == sel; fl = on and t >= T_QUITM[1]
                ctext(d, s, y, 8, (255, 120, 110) if fl else (WHT if on else (150, 146, 170)), x=x0 + 200)
                if on: cx, cy = x0 + 130, y; d.polygon([(cx, cy), (cx + 34, cy + 26), (cx, cy + 52)], fill=GLD)
    cover(d, t)
SUBS = look.WordPop(SCR, LINES, W, H, S, {'T': (244, 240, 58), 'M': (255, 200, 220), 'X': (255, 200, 220), 'G': (200, 220, 255)}, sub_y=0.64,
                    hil={'DISAPPEARS', 'HERO', "WASN'T", 'CLOSER', 'DOOR', 'NEW', 'BEHIND', 'LEAVE', 'QUIT', 'STAYED', 'WALKS', 'BRAM'}) if 'words' in SCR and not TRL else None
from nightkit import cta
CTA = cta.Achievement(t0=T_NEW + 1.9, lang=SUB_LANG, dur=F(0.5), y=560)
_VG = None
def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t, cf); arr = np.asarray(im).astype(np.float32)
    if sc == 'leave': arr = fx.glitch(arr, t, T_GLITCH, 0.4, k=0.8, seed=5)
    if sc == 'newgame': arr = fx.flash(arr, t, T_NEW, 0.12, (200, 235, 255), 0.6)
    if sc in ('door', 'beat'): arr = fx.vignette(arr, 0.45, (10, 14, 40))
    if sc == 'quit': arr = fx.flash(arr, t, T_QUITM[1], 0.06, (255, 255, 255), 0.25)
    if sc == 'walk' and t >= T_SIGN2: arr = fx.glitch(arr, t, T_SIGN2, 0.35, k=0.5, seed=9)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.2, 0.75)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_ve.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 9) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=81); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def mask(a, b, r=0.4): return np.clip(np.minimum((t - a) / r, (b - t) / r), 0, 1)
    nk = np.array([sm(seg01(x, *T_NIGHT)) for x in t[::480]]); nk = np.interp(t, t[::480], nk)
    alive = mask(-1, cut_t('quit') + 0.3, 0.3)
    # dusk: soft wind + a few birds; night: crickets; the edge drone grows; everything cuts at QUIT
    BED += s.filt(s.rng.normal(0, 1, n), lo=80, hi=600) * 0.014 * alive
    for k in range(int(cut_t('years') / 1.3)):
        x = 0.3 + k * 1.3 + 0.5 * hsh(k, 3); tone(x, 88 + int(5 * hsh(k, 4)), 0.08, 0.006, dec=30); tone(x + 0.09, 91 + int(4 * hsh(k, 5)), 0.07, 0.005, dec=30)
    cr = s.filt(s.rng.normal(0, 1, n), lo=3800, hi=5200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t) ** 2)
    BED += cr * 0.006 * nk * alive
    dr = (np.sin(2 * np.pi * 49 * t) + 0.5 * np.sin(2 * np.pi * 73.5 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * t))
    BED += dr * 0.012 * (0.4 + 0.6 * nk) * alive
    # music: a gentle music-box theme (loops with frame 0), Mom's motif, a hopeful pad at NEW GAME, silence after QUIT, last notes at the end
    def box_(a, b, notes, step=0.36, v=0.022):
        x = a; k = 0
        while x < b: tone(x, notes[k % len(notes)], 0.5, v, dec=4, harm=(1.0, 0.0, 0.25), buf=MUS); x += step; k += 1
    theme = [76, 79, 83, 81, 79, 76, 74, 76, 79, 76, 72, 74]
    box_(0.0, cut_t('years') - 0.2, theme); box_(cut_t('door') + 0.4, cut_t('newgame') - 0.4, [72, 76, 79, 74, 71, 72], step=0.48, v=0.02)
    pd = s.T(cut_t('back') - T_NEW); env = np.minimum(1, pd / 0.6) * np.minimum(1, (pd[-1] - pd) / 0.6)
    put(MUS, (np.sin(2 * np.pi * 261.6 * pd) + np.sin(2 * np.pi * 329.6 * pd) + np.sin(2 * np.pi * 392 * pd) + 0.5 * np.sin(2 * np.pi * 523.2 * pd)) * env * (0.8 + 0.2 * np.sin(2 * np.pi * 0.4 * pd)), T_NEW, 0.012)
    box_(T0['17'] - 0.2, DUR, theme[:6], step=0.42, v=0.016)
    # FX: every vanishing gets the same dissolve sound
    for x in (1.95, T_BREAD[1] - 0.3, T_CHICK[1] - 0.35, T_BAKERY): put(FX, sfx.dissolve(1.2, int(x * 10)), x, 0.22)
    for k in range(8): put(FX, sfx.impact(0.25, 70, 40, 60 + k, 0.3), 0.2 + k * 0.55, 0.05)                    # cow hooves
    put(FX, sfx.whoosh(0.4, 600, 2500, 3), T_BREAD[0] - 0.1, 0.12)
    for k in range(6): tone(T_CHICK[0] + 0.15 * k, 84 + (k % 2) * 3, 0.06, 0.008, dec=30)                    # clucks
    for k in range(int((T_IN[1] - T_IN[0]) / 0.25)): put(FX, sfx.sparkle(0.25, 2, 100 + k, 2500, 5000), T_IN[0] + k * 0.25, 0.06)   # pop-in ticks
    for k in range(int((T_DAYS[1] - T_DAYS[0]) / 0.06)): tone(T_DAYS[0] + k * 0.06, 96, 0.03, 0.006, dec=60)    # the counter
    put(FX, sfx.level_up(1.4, 5), T_NEW, 0.16); put(FX, sfx.riser(0.8, 6), T_NEW - 0.8, 0.12)
    put(FX, sfx.glitch(0.4, 7), T_GLITCH, 0.2)
    tone(T_QUITM[0], 84, 0.1, 0.02, dec=14); tone(T_QUITM[1] - 0.25, 90, 0.05, 0.015, dec=40); tone(T_QUITM[1], 79, 0.12, 0.025, dec=12)
    put(FX, sfx.scratch(0.3, 8), T_FREEZE, 0.12); put(FX, sfx.dissolve(1.5, 9), T_FREEZE + 0.45, 0.28)
    for k in range(10): put(FX, sfx.impact(0.2, 120, 70, 80 + k, 0.15), T_STEP[0] + 0.15 + k * 0.42, 0.04)   # Tam's footsteps
    for i in range(14): put(FX, sfx.sparkle(0.3, 3, 200 + i, 3000, 6000), T_OWN[0] + 0.3 + i * 0.32, 0.05)
    put(FX, sfx.glitch(0.3, 10), T_SIGN2, 0.12)
    a0, a1 = T_COLLAPSE[0], T0['17']; tt = s.T(a1 - a0); env = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.5)   # the black: a faint ringing + a slow heartbeat
    put(MUS, (np.sin(2 * np.pi * 1760 * tt) * 0.3 + np.sin(2 * np.pi * 220 * tt)) * env, a0, 0.006)
    put(FX, sfx.heartbeat(60, 3), a0 + 0.3, 0.12)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 've', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fxx = FX * (0.6 + 0.4 * gd)
    L = bed + fxx; R_ = np.roll(bed, 700) + np.roll(fxx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.2, length=1.8, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'village_edge.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 've')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
