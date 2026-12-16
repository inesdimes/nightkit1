"""PUNCH - TRUE ENDING, ACT 5 + OUTRO (global 182-235 s): FOREVER MEADOW. Set: scenes/true_ending_meadow.
182-194 he wakes curled in the flowers exactly as he fell asleep (plush under his chin), blinks, stands up light as anything, looks round in joy.
194-208 three little monkeys come over the green crest waving; his eyes light up, he runs to them, they tumble in the wildflowers together.
208-219 they run up to the sunlit ridge; he stops on top for 3 s, turns back to us and gives one bright, unmistakable wave (plush in the other arm).
219-225 he turns and hops over the crest after his friends; golden fireflies drift across the lens.
225-235 the camera tilts up into the warm sky and blocky clouds: FOR PUNCH. / YOUR SAVE FILE IS SAFE FOREVER. / a pixel heart; fade to black.
He never lets go of the plush: in Disc 2 he keeps his comfort AND gets the friends."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
from nightkit.engine import quad
import scenes.true_ending_meadow as TM

T0 = 182.0
PAL = dict(hi=(255, 252, 240))
def ry_to(a, b): return math.atan2(b[0] - a[0], b[2] - a[2])
def angl_(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def G(x, z, lift=0.0): return np.array([x, TM.ground_y(x, z) + lift, z])

# ======================= Punch =======================
WAKE_C = (0.0, 0.0)
CURL5 = dict(POSES['curl'], plush='chin', rr=1.45, hr=-0.62, hp=0.3, eye=0.0, shut='sleep', smile=0.6, ear=0.3)
OPEN5 = dict(CURL5, eye=1.0, smile=0.4, brow=0.0, look=(0.0, 0.2))
UPHEAD = dict(CURL5, eye=1.0, rr=0.75, hr=-0.1, hp=0.0, smile=0.6, look=(0.3, 0.4))
STAND5 = dict(POSES['stand_hug'], smile=0.9, hp=-0.15, brow=0.0, ear=-0.1)
JOY5 = dict(STAND5, smile=1.0, mouth=0.35, hp=-0.3, look=(0.0, 0.5))
RUN5 = dict(POSES['stand_hug'], sp=0.38, hp=-0.25, smile=1.0, mouth=0.3)
TUMB5 = dict(POSES['lie_back'], plush='hug', eye=0.2, shut='happy', smile=1.0, mouth=0.5)
WAVE5 = dict(POSES['stand_hug'], rh=(0.12, 0.4, 0.05), rfree=1.0, re=(1.0, -0.6, 0.0), smile=1.0, mouth=0.45, hp=-0.12, eye=1.0)
SIT5 = dict(POSES['sit_hug'], brow=0.0, ear=0.0, smile=0.7, hp=-0.1, look=(0.2, 0.3))
PLAY5 = dict(RUN5, sp=0.2, hp=-0.15, smile=1.0, mouth=0.4)
TR = Track([(-2, CURL5, 0.3), (2.4, OPEN5, 0.25), (3.6, UPHEAD, 1.0), (4.5, SIT5, 1.0), (6.2, dict(STAND5, hip=(0, 0.1, 0), sp=0.4), 0.5), (6.7, STAND5, 0.6),
            (8.0, JOY5, 0.8), (11.0, STAND5, 0.6), (13.2, JOY5, 0.4), (15.6, RUN5, 0.4), (19.3, PLAY5, 0.6), (25.6, RUN5, 0.6),
            (30.4, dict(STAND5, smile=1.0), 0.5), (31.8, WAVE5, 0.5), (35.0, dict(STAND5, smile=1.0), 0.4), (36.4, RUN5, 0.3)])
PM = Mover([(0.0, (0.0, 0, 0.0)), (15.6, (0.0, 0, 0.0)), (19.0, (0.0, 0, 2.55), 'io'), (25.6, (0.0, 0, 2.55)), (30.2, (0.0, 0, 8.25), 'io'),
            (36.4, (0.0, 0, 8.25)), (38.4, (0.15, 0, 10.4), 'i')])
T_LEAP = (36.6, 37.6)
def punch_pose(lt):
    P = alive(TR.at(lt), lt, seed=7, blink=(lt > 4.0 and not (19.3 < lt < 25.6)))
    if 2.4 < lt < 3.4:                                                         # two soft waking blinks
        b = (lt - 2.4) % 0.5
        if b < 0.12: P['eye'] = 0.0
    p = PM.pos(lt); v = PM.vel(lt); sp = float(np.linalg.norm(v[[0, 2]]))
    if lt < 6.2:                                                              # v2: curled in the grass (mesh grounded), pushes up to sit by 5.5
        P['base'] = tuple(G(p[0], p[2])); P['yaw'] = PI - 0.3; P = grounded(P, lt)
    else:
        b = G(p[0], p[2]); P['base'] = tuple(b)
        if lt < 11.0: P['yaw'] = PI - 0.3 + 0.55 * math.sin((lt - 8.0) * 1.4) * sm(seg01(lt, 8.0, 8.8))      # looking round, wide-eyed
        elif lt < 13.0: P['yaw'] = angl_(PI - 0.3, 0.0, sm(seg01(lt, 11.0, 12.4)))                         # turns to the crest
        elif 19.3 <= lt < 25.6: P['yaw'] = 0.0
        elif 30.2 <= lt < 36.4: P['yaw'] = angl_(0.0, PI + 0.15, sm(seg01(lt, 30.8, 31.8)))               # turns back to us on the ridge
        else: P['yaw'] = 0.0 if lt < 36.4 else angl_(PI + 0.15, 0.05, sm(seg01(lt, 36.0, 36.6)))
        if sp > 0.05 and not (19.3 <= lt < 25.6):
            P = walk_legs(P, PM.dist(lt) / 0.085 * PI, stride=0.085 * min(1.0, sp / 0.6), lift=0.04 * min(1.0, sp / 0.6))
        if 19.3 <= lt < 25.6: P = play(P, 0, lt, b, P['yaw'])                 # v2: hopping round the flowers with the friends (no lying on the back)
        if T_LEAP[0] <= lt:                                                    # v2: a low forward skip (0.28 -> 0.1 m), leaning into it
            u = seg01(lt, *T_LEAP); P['base'] = tuple(np.asarray(P['base']) + np.array([0, 0.1 * math.sin(PI * u), 0]))
            P['sp'] = P.get('sp', 0.0) + 0.25 * math.sin(PI * u)
        if 31.8 < lt < 35.0:                                                   # one bright wave
            k = sm(seg01(lt, 31.8, 32.3)) * (1 - sm(seg01(lt, 34.5, 35.0))); w = math.sin((lt - 31.8) * 2 * PI * 1.6)
            x, y, z = P['rh']; P['rh'] = (x + 0.06 * w * k, y, z)
    return P
# ======================= friends =======================
FR_START = [(-0.8, 11.0), (0.3, 11.6), (1.1, 11.2)]; FR_MEET = [(-0.55, 3.3), (0.3, 3.62), (0.78, 3.15)]
FR_TUMB = [(-0.5, 3.2), (0.28, 3.55), (0.66, 3.0)]; FR_TOP = [(-0.7, 9.6), (0.45, 10.0), (1.0, 9.4)]; FR_GONE = [(-0.8, 12.5), (0.4, 12.8), (1.1, 12.3)]
FR_SCALE = [0.95, 1.06, 0.9]
FMV = [Mover([(0.0, (*s_[0:1], 0, s_[1])), (12.4 + 0.3 * i, (s_[0], 0, s_[1])), (17.6 + 0.35 * i, (m[0], 0, m[1]), 'io'),
              (19.3, (tb[0], 0, tb[1]), 'io'), (25.8, (tb[0], 0, tb[1])), (30.0 + 0.2 * i, (tp[0], 0, tp[1]), 'io'), (36.6, (tp[0], 0, tp[1])),
              (39.0 + 0.2 * i, (g_[0], 0, g_[1]), 'i')]) for i, (s_, m, tb, tp, g_) in enumerate(zip(FR_START, FR_MEET, FR_TUMB, FR_TOP, FR_GONE))]
WAVEF = dict(POSES['wave_r'], smile=1.0, mouth=0.4)
PLAYF = dict(POSES['stand'], smile=1.0, mouth=0.4, hp=-0.15)
FTR = [Track([(-2, POSES['stand'], 0.3), (17.6 + 0.35 * i, WAVEF, 0.4), (19.3, PLAYF, 0.6), (25.8, POSES['stand'], 0.4), (36.0, WAVEF, 0.4), (37.4, POSES['stand'], 0.3)]) for i in range(3)]
def friend_pose(i, lt):
    mv = FMV[i]; p = mv.pos(lt); v = mv.vel(lt); sp = float(np.linalg.norm(v[[0, 2]]))
    P = alive(FTR[i].at(lt), lt + i * 1.7, seed=10 + i); b = G(p[0], p[2])
    if sp > 0.05:                                                             # v2: gallop blends in with speed (no pose snap)
        P = blend(P, gallop(P, mv.dist(lt) / 0.32 * 2 * PI, min(1.0, sp / 0.9)), min(1.0, (sp - 0.05) / 0.35)); yaw = ry_to((0, 0, 0), v)
    else:
        target = punch_pose(lt)['base']; yaw = ry_to(b, target) if lt < 30 else ry_to(b, (0.0, 0, 3.0))
    if 19.3 <= lt < 25.8:
        P['base'] = tuple(b); P = play(P, i + 1, lt, b, yaw); return P
    if 17.6 + 0.35 * i < lt < 19.3 or 36.0 < lt < 37.4:
        w = math.sin(lt * 2 * PI * 1.8 + i); x, y, z = P['rh']; P['rh'] = (x + 0.06 * w, y, z)
    P['base'] = tuple(b); P['yaw'] = yaw; return P

# ======================= v2 helpers: grounding, play circle, contact shadows =======================
def grounded(P, lt):
    """drop / lift the whole body so its lowest point (plush included) rests on the grass"""
    Q, _ = punch(dict(P, plush=None), palette=PAL); lo = min(v[1] for f in Q for v in f['p'])          # his own body rests on the grass (the plush's feet may dip in)
    b = np.asarray(P['base'], float); P['base'] = (b[0], b[1] + (TM.ground_y(b[0], b[2]) + 0.004 - lo), b[2]); return P
PLAY_C = np.array([0.15, 0.0, 3.05]); PLAY_R = 0.62; PLAY_W = 0.85
PLAY_A0 = [math.atan2(0.0 - 0.15, 2.55 - 3.05)] + [math.atan2(x - 0.15, z - 3.05) for x, z in FR_TUMB]
def play(P, i, lt, b_path, yaw_path):
    """four monkeys hop round a flower patch (chasing, counter-clockwise), turning in to wave now and then; blends in / out smoothly"""
    k = sm(seg01(lt, 19.3, 20.2)) * (1 - sm(seg01(lt, 24.7, 25.6)))
    a = PLAY_A0[i] + PLAY_W * max(0.0, lt - 19.3) * k ** 0.5
    c = PLAY_C + np.array([PLAY_R * math.sin(a), 0.0, PLAY_R * math.cos(a)])
    p = np.asarray(b_path, float) + (G(c[0], c[2]) - np.asarray(b_path, float)) * k
    hop = 0.05 * abs(math.sin(PI * 2.1 * (lt - 19.3) + i * 0.8)) * k
    wv = max(0.0, math.sin(2 * PI * 0.22 * (lt - 19.3) + i * 1.6)) ** 2 * k
    tang = math.atan2(math.cos(a), -math.sin(a)); centre = math.atan2(PLAY_C[0] - p[0], PLAY_C[2] - p[2])
    P = walk_legs(P, PLAY_R * PLAY_W * (lt - 19.3) / 0.07 * PI, stride=0.06 * k, lift=0.035 * k)
    P['base'] = (p[0], G(p[0], p[2])[1] + hop, p[2]); P['yaw'] = angl_(angl_(yaw_path, tang, k), centre, 0.65 * wv)
    if wv > 0.02:                                                             # a little wave (the right paw; Punch keeps the plush in the left arm)
        w = math.sin(lt * 2 * PI * 2.0 + i); P['rfree'] = max(P.get('rfree', 0.0), wv) if i == 0 else P.get('rfree', 0.0)
        tgt = (0.12 + 0.05 * w, 0.4, 0.05); x0 = P.get('rh', POSES['stand']['rh'])
        P['rh'] = tuple(np.asarray(x0) + (np.asarray(tgt) - np.asarray(x0)) * wv); P['re'] = (1.0, -0.6, 0.0)
    return P
SH_COL = (44, 118, 50)
def shadow(P, scale=1.0, lying=0.0):
    b = np.asarray(P['base'], float); gy = TM.ground_y(b[0], b[2]); h = max(0.0, b[1] - gy); k = max(0.35, 1.0 - 2.5 * h)
    rx, rz = (0.13 + 0.08 * lying) * scale * k, (0.11 + 0.03 * lying) * scale * k; Q = []
    pts = [np.array([b[0] + rx * math.cos(2 * PI * j / 10), 0, b[2] + rz * math.sin(2 * PI * j / 10)]) for j in range(10)]
    for j in range(10):
        p0, p1 = pts[j], pts[(j + 1) % 10]; c = np.array([b[0], gy + 0.006, b[2]])
        p0 = np.array([p0[0], TM.ground_y(p0[0], p0[2]) + 0.006, p0[2]]); p1 = np.array([p1[0], TM.ground_y(p1[0], p1[2]) + 0.006, p1[2]])
        f = quad([tuple(c), tuple(p0), tuple(p1)], SH_COL); f['wind'] = None; f['mat'] = None; Q.append(f)
    return Q
# ======================= fireflies (warm, even in daylight) =======================
SWARM = FF.Swarm(22, (0.0, 0.6, 3.0), spread=(2.6, 0.5, 3.0), seed=31, speed=0.6)
LENS = FF.Swarm(9, (0.0, 0.0, 0.0), spread=(0.5, 0.25, 0.1), seed=33, speed=0.8)
# ======================= camera =======================
def follow(lt, off, toff, fov):
    p = G(*PM.pos(lt)[[0, 2]]); return dict(cam=tuple(p + np.array(off)), tgt=tuple(p + np.array(toff)), fov=fov)
WAKE1 = shot((0.42, 0.33, -0.88), (0.0, 0.13, 0.0), 50, rate=0.004, drift=0.01)
WAKE2 = shot((0.5, 0.55, -1.3), (0.0, 0.34, 0.0), 54, rate=0.004, drift=0.015)
CREST = shot((0.38, 0.45, -1.15), (0.1, 0.75, 6.0), 62, rate=0.003, drift=0.01)
TUMBLE = shot((1.45, 1.25, 1.55), (0.15, 0.12, 3.05), 58, rate=0.003, drift=0.02)
TUMBLE2 = shot((-0.9, 1.15, 1.7), (0.15, 0.12, 3.05), 56, rate=0.003, drift=0.02)
RIDGE = shot(tuple(G(0.4, 6.55, 0.44)), tuple(G(0.0, 8.3, 0.3)), 48, rate=0.004, drift=0.01)
SKYW = shot(tuple(G(0.4, 6.55, 0.6)), tuple(G(0.0, 8.3, 0.3) + np.array([0, 9.0, 14.0])), 64, rate=0.0, drift=0.0)
CAM = CamPath([(0.0, 0.0, WAKE1), (3.8, 6.4, WAKE2), (10.8, 12.6, CREST), (15.4, 18.8, shot((0.7, 0.62, 0.9), (0.0, 0.4, 3.0), 58, rate=0.004)),
               (19.2, 21.0, TUMBLE, dict(orbit=(0.15, 3.05))), (21.2, 25.6, TUMBLE2, dict(orbit=(0.15, 3.05))),
               (25.6, 27.4, shot(tuple(G(0.7, 2.0, 0.9)), (0.0, 0.85, 8.0), 56, rate=0.003)), (28.9, 31.0, RIDGE), (37.8, 44.5, SKYW)])
STATIC = None
def scene(t):
    global STATIC
    if STATIC is None: STATIC = TM.static()
    lt = t - T0; sh = CAM(lt); P = punch_pose(lt); Q, info = punch_faces(P, t=lt, palette=PAL)
    fq = shadow(P, 1.0, 1.0 - sm(seg01(lt, 3.6, 5.4)))
    for i in range(3):
        if lt < 12.0: continue
        FP = friend_pose(i, lt); FQ, _ = punch(FP, scale=FR_SCALE[i], palette=FRIENDS[i]); fq += FQ + shadow(FP, FR_SCALE[i])
    fq += SWARM.faces(lt, 0.012)
    fr = render_set(sh, [STATIC, TM.dynamic(t), Q, fq], TM.lights(t), TM.FOG, TM.FOG_RANGE, TM.AMBIENT)
    fr.P, fr.info, fr.lt = P, info, lt; return fr
POEMS = [PoemBox('No more rain. No more cold floors. No more goodbye.', 187.0, 194.0),
         PoemBox('Just endless summer, warm sun, and friends who never leave.', 209.0, 217.0)]
HEART = ["..XX.XX..", ".XhhXhhX.", "XhwhhhhhX", "XhhhhhhhX", "XhhhhhhhX", ".XhhhhhX.", "..XhhhX..", "...XhX...", "....X...."]
_H = None
def heart_img(k=10):
    global _H
    if _H is None:
        im = Image.new('RGBA', (9, 9), (0, 0, 0, 0)); px = im.load(); cols = {'X': (120, 30, 40), 'h': (240, 80, 90), 'w': (255, 220, 220)}
        for y, r in enumerate(HEART):
            for x, c in enumerate(r):
                if c in cols: px[x, y] = cols[c] + (255,)
        _H = im.resize((9 * k, 9 * k), Image.NEAREST)
    return _H
T_CARD = 44.0
def ui(t):
    cv = Canvas()
    for b in POEMS: b.draw(cv, t)
    lt = t - T0
    if lt >= T_CARD:
        a = sm(seg01(lt, T_CARD, T_CARD + 1.4)); a2 = sm(seg01(lt, T_CARD + 1.2, T_CARD + 2.6))
        card(cv, [('FOR PUNCH.', (255, 250, 240), 4, 132)], a)
        card(cv, [('YOUR SAVE FILE IS SAFE FOREVER.', (255, 226, 170), 2, 178)], a2)
    return cv
def render(t):
    lt = t - T0; fr = scene(t); arr = to_full(fr, 0.35, 225)
    items = [(p, (255, 196, 110), 0.032, 0.32 * b) for p, b in SWARM.points(lt)]
    arr = glow(arr, fr, items)
    if 37.6 < lt < 44.5:                                                      # fireflies drifting right across the lens
        k = sm(seg01(lt, 37.6, 38.6)) * (1 - sm(seg01(lt, 43.5, 44.5)))
        for i, (p, b) in enumerate(LENS.points(lt)):
            x = (FW * (-0.1 + ((lt - 37.6) * 0.12 + i * 0.13) % 1.25)); y = FH * (0.3 + 0.45 * ((i * 0.37) % 1) + 0.04 * math.sin(lt + i))
            r = 18 + 26 * ((i * 0.53) % 1)
            from pte_2d import _halo
            arr = _halo(arr, x, y, r, (255, 210, 120), 0.9 * b * k); arr = _halo(arr, x, y, 4, (255, 250, 220), 1.2 * b * k)
    arr = grade(arr, (1.03, 1.02, 0.97), sat=1.05)
    tw = sm(seg01(lt, 43.0, 50.0))                                            # warm twilight blue vignette for the card
    arr = vignette(arr, 0.22 + 0.45 * tw, (30, 40, 90)); arr = arr * (1 - 0.35 * tw) + np.asarray((40, 50, 110), np.float32) * 0.35 * tw
    cv = ui(t); arr = cv.apply(arr)
    if lt >= T_CARD + 2.4:
        a = sm(seg01(lt, T_CARD + 2.4, T_CARD + 3.6)); pulse = 0.9 + 0.1 * math.sin(lt * 2.4)
        from pte_2d import paste, _halo
        arr = _halo(arr, FW / 2, FH * 0.665, 46, (255, 120, 120), 0.5 * a * pulse); arr = paste(arr, heart_img(), FW / 2, FH * 0.665, a, pulse)
    arr = fade(arr, sm(seg01(t, DUR - 2.0, DUR - 0.08)))
    return arr
def qa(t):
    fr = scene(t); cv = ui(t); info = fr.info
    heads = [('punch', info['head'] + info['Rh'] @ np.array([0, 0.0, 0.03]), 0.085)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('punch', punch(fr.P)[0])], near_min=0.25)
