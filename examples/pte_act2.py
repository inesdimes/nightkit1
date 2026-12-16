"""PUNCH - TRUE ENDING, ACT 2 (global 50-115 s): WARM DAYS - small miracles and joy. Set: scenes/sunlit_sanctuary.
Four beats joined by soft 1.2 s dissolves (a montage of good days):
 a 50-68  out of the night hut into the sunlight, squinting; hops onto the perch, sets the plush down, a big bite of a red apple, swings his legs
 b 68-86  climbs the tree after two butterflies, a harmless wobble on the branch, catches himself, grins at the camera (plush waits at the roots)
 c 86-102 by the fence: keepers / visitors wave from the sunlight beyond (warm silhouettes); he waves both paws, holds up his plush to show them
 d 102-115 golden afternoon: on his back in the grass, plush on his chest, eyes half closed, dust motes floating overhead"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
import scenes.sunlit_sanctuary as SS
from nightkit import body
from assets.village_folk import folk

T0 = 50.0
BEATS = [('a', 0.0, 18.0), ('b', 18.0, 36.0), ('c', 36.0, 52.0), ('d', 52.0, 65.0)]
DISS = 0.6                                                    # half the dissolve length
PAL = dict(hi=(255, 250, 236))
def ry_to(a, b): return math.atan2(b[0] - a[0], b[2] - a[2])

# =============================== beat a: hut -> perch -> apple ===============================
WALK = Mover([(0.0, (-0.35, 0.0, -1.85)), (1.2, (-0.32, 0.0, -1.5), 'i'), (4.4, (-0.08, 0.0, 0.42), 'l'), (6.3, (0.36, 0.0, 1.0), 'o')])   # v2: round the bench's end, stops in front of it
YAW_FACE = math.atan2(0.95 - 0.36, 0.71 - 1.0)                    # turns to the seat before the hop
SEAT_A = np.array([0.95, SS.PERCH_TOP, 0.71]); YAW_A = 0.45; T_HOP = (6.9, 7.7)
PLUSH_A = dict(c=np.array([0.7, SS.PERCH_TOP + 0.07, 0.6]), R=hd.Ry(0.5), sit=True)
SIT_A = dict(POSES['sit_hug'], hp=0.0, brow=0.0, ear=0.0, smile=0.45, rf=(0.06, -0.13, 0.13), lf=(-0.06, -0.13, 0.13), rk=(0.3, 0.6, 1.0), lk=(-0.3, 0.6, 1.0))
SIT_A2 = dict(SIT_A, plush=None, rh=(0.1, 0.06, 0.08), lh=(-0.1, 0.06, 0.08), sp=0.05)
def apple_l(): return to_local(dict(base=tuple(SEAT_A), yaw=YAW_A), SS.APPLE)
REACH_A = dict(SIT_A2, rh=apple_l(), re=(1.0, -0.2, -0.4), hy=0.5, hp=0.15, smile=0.7)
EAT_A = dict(POSES['eat'], rf=SIT_A['rf'], lf=SIT_A['lf'], rk=SIT_A['rk'], lk=SIT_A['lk'], smile=0.6)
LAP_A = dict(SIT_A2, rh=(0.03, 0.1, 0.12), lh=(-0.03, 0.1, 0.12), re=(0.8, -0.6, 0.0), le=(-0.8, -0.6, 0.0), smile=0.9, hp=-0.05)
TR_A = Track([(-2, dict(POSES['stand_hug'], eye=0.4, shut='happy', smile=0.5, hp=-0.2), 0.5), (2.2, dict(POSES['stand_hug'], smile=0.5, hp=-0.05), 0.8),
              (5.6, dict(POSES['stand_hug'], smile=0.6, hp=-0.25, hy=0.2), 0.6), (T_HOP[0], dict(POSES['stand_hug'], hip=(0, 0.1, 0), sp=0.35, smile=0.6), 0.25),
              (T_HOP[0] + 0.3, dict(POSES['stand_hug'], hip=(0, 0.17, 0), sp=0.1), 0.2), (T_HOP[1], SIT_A, 0.5), (8.7, SIT_A2, 0.6),
              (9.9, REACH_A, 0.8), (10.8, EAT_A, 0.8), (11.6, dict(EAT_A, mouth=0.75), 0.35), (12.0, dict(EAT_A, mouth=0.0, smile=0.8), 0.15),
              (14.0, LAP_A, 0.9), (16.0, dict(EAT_A, smile=0.9), 0.7), (16.7, dict(EAT_A, mouth=0.7), 0.25), (17.0, dict(EAT_A, mouth=0.0, smile=1.0), 0.15)])
PL_A = PlushTrack([(-1, 'hug', 0.5), (8.7, PLUSH_A, 0.9)])
def pose_a(lt):
    P = alive(TR_A.at(lt), lt, seed=2)
    if lt < T_HOP[0]:
        p = WALK.pos(lt); v = WALK.vel(lt); sp = np.linalg.norm(v)
        yaw = ry_to((0, 0, 0), v) if sp > 0.05 else 0.25
        P = walk_legs(P, WALK.dist(lt) / 0.065 * PI, stride=0.06 * min(1.0, sp / 0.3), lift=0.028 * min(1.0, sp / 0.3)); P['base'] = tuple(p); P['yaw'] = yaw
        if lt > 6.1: P['yaw'] = angl_(ry_to(WALK.pos(5.6), WALK.pos(6.3)), YAW_FACE, sm(seg01(lt, 6.1, 6.85)))
    else:
        u = seg01(lt, *T_HOP); a = WALK.pos(T_HOP[0])                 # v2: up first, then across - the feet clear the plank edge
        hx = a + (SEAT_A - a) * sm(seg01(u, 0.22, 1.0)); y = SEAT_A[1] * sm(seg01(u, 0.0, 0.62)) + 0.12 * math.sin(PI * u)
        P['base'] = (hx[0], y, hx[2]); P['yaw'] = angl_(YAW_FACE, YAW_A, sm(seg01(lt, T_HOP[0] + 0.2, T_HOP[1] + 0.35)))
    if lt > 12.0:                                                    # happy leg swing
        k = sm(seg01(lt, 12.0, 12.6)); w = math.sin(lt * 2 * PI * 1.1)
        for side, sx in (('r', 1), ('l', -1)):
            fx, fy, fz = P[side + 'f']; P[side + 'f'] = (fx, fy + 0.025 * k * w * sx, fz + 0.045 * k * w * sx)
    if 12.0 < lt < 14.0 or 17.0 < lt: P['mouth'] = max(P.get('mouth', 0.0), 0.12 * abs(math.sin(lt * 9.0)))      # chewing
    P, pf = PL_A.apply(P, lt)
    return P, pf
def angl_(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def apple_a(lt, info):
    """apple: on the perch until the right hand takes it (10.6), then in the hands; one bite at 12.0, a second at 17.0"""
    if lt < 10.6: return SS.apple(SS.APPLE, 0.0)
    h = info['hands']; m = (h['r'] + h['l']) / 2 if lt > 11.2 else h['r']
    if lt > 10.6 and lt < 11.2: m = h['r'] + (((h['r'] + h['l']) / 2) - h['r']) * sm(seg01(lt, 10.6, 11.2))
    p = m + info['Rs'] @ np.array([0, 0.02, 0.025])
    return SS.apple(p, 1.0 if lt >= 12.0 else 0.0, R=info['Rs'] @ hd.Ry(-0.4))
CAM_A = CamPath([(0.0, 0.0, shot((1.55, 0.85, -0.25), (-0.32, 0.32, -1.45), 54, rate=0.004)),
                 (2.0, 5.2, shot((1.05, 0.82, 2.45), (-0.05, 0.3, -0.15), 58, rate=0.004)),      # v2: from the front, the bench never hides him
                 (5.8, 8.4, shot((2.2, 0.72, 2.05), (0.95, 0.4, 0.62), 50, rate=0.006, drift=0.02))])

# =============================== beat b: the tree ===============================
TRUNK = SS.TRUNK; BA, BB = SS.BRANCH_A, SS.BRANCH_B
def branch_pt(u): c = BA + (BB - BA) * u; r = 0.07 + (0.04 - 0.07) * u; return c + np.array([0, r - 0.005, 0])
B_YAW = ry_to(BA, BB)
CLIMB0 = TRUNK + np.array([0.06, 0.0, 0.27]); C_YAW = ry_to(CLIMB0, TRUNK)
PLUSH_B = dict(c=TRUNK + np.array([0.36, 0.07, 0.42]), R=hd.Ry(0.75), sit=True)
STAND_B = dict(POSES['stand'], hp=-0.45, smile=0.6, look=(0.2, 0.8))
REACH_B = dict(STAND_B, rh=(0.06, 0.47, 0.1), re=(1.0, -0.5, 0.0), hp=-0.6, smile=0.8, mouth=0.25)
WOB_B = dict(POSES['stand'], rh=(0.2, 0.27, 0.0), lh=(-0.2, 0.27, 0.0), re=(1.0, -0.3, 0.0), le=(-1.0, -0.3, 0.0), mouth=0.55, smile=0.0, brow=0.4, tail=(1.3, 0.0))
CROUCH_B = dict(POSES['sit'], hip=(0.0, 0.09, -0.02), rh=(0.04, 0.0, 0.1), lh=(-0.04, 0.0, 0.1), sp=0.35, smile=0.6, rf=(0.06, 0.0, 0.06), lf=(-0.06, 0.0, 0.06))
GRIN_B = dict(CROUCH_B, sp=0.2, smile=1.0, mouth=0.35, hp=-0.1, look=(0.0, 0.0))
TR_B = Track([(-2, dict(POSES['climb']), 0.4), (2.6, dict(POSES['climb'], hip=(0, 0.13, 0.03), sp=0.6), 0.5), (3.2, gallop(POSES['sit'], 0.0, 0.4), 0.5),
              (6.4, STAND_B, 0.9), (7.4, REACH_B, 0.8), (9.9, WOB_B, 0.25), (12.0, CROUCH_B, 0.5), (12.9, GRIN_B, 0.8)])
def pose_b(tb):
    P = alive(TR_B.at(tb), tb, seed=3)
    if tb < 2.6:                                                     # up the trunk, hand over hand
        u = sm(seg01(tb, 0.0, 2.6)); P['base'] = tuple(CLIMB0 + np.array([0, 0.48 * u, 0])); P['yaw'] = C_YAW
        ph = tb * 2 * PI * 1.4; a = 0.06 * math.sin(ph)
        P['rh'] = (0.07, 0.4 + a, 0.07); P['lh'] = (-0.07, 0.4 - a, 0.07); P['rf'] = (0.07, 0.06 - a, 0.08); P['lf'] = (-0.07, 0.06 + a, 0.08)
    elif tb < 3.4:                                                   # over onto the branch, turning along it
        u = sm(seg01(tb, 2.6, 3.4)); a = CLIMB0 + np.array([0, 0.48, 0]); b = branch_pt(0.12)
        P['base'] = tuple(a + (b - a) * u + np.array([0, 0.08 * math.sin(PI * u), 0])); P['yaw'] = angl_(C_YAW, B_YAW, u)
    else:
        u = 0.12 + (0.5 - 0.12) * sm(seg01(tb, 3.4, 6.4)); P['base'] = tuple(branch_pt(u)); P['yaw'] = B_YAW
        if tb < 6.4: P = gallop(dict(P), (tb - 3.4) * 2 * PI * 1.1, 0.45); P['base'] = tuple(branch_pt(u)); P['yaw'] = B_YAW
    if tb >= 6.4:
        P['yaw'] = angl_(B_YAW, B_YAW - 0.9, sm(seg01(tb, 6.4, 7.4)))
        w = seg01(tb, 9.9, 12.0)
        if 0 < w < 1: P['rr'] = 0.33 * math.sin(w * 2 * PI * 2.2) * (1 - w) ** 1.2; P['sr'] = P.get('sr', 0) - P['rr'] * 0.5
        if tb > 12.9:                                                # grin at the camera: head turns to the lens
            cam = np.asarray(CAM_B(tb)['cam'], float)
            want = ry_to(P['base'], cam); d = ((want - P['yaw'] + PI) % (2 * PI) - PI)
            P['hy'] = max(-1.1, min(1.1, d)) * sm(seg01(tb, 12.9, 13.7)); P['tail'] = (1.0, 0.5 * math.sin(tb * 7))
            if 14.6 < tb < 15.4: P['eye'] = 0.0; P['shut'] = 'happy'
    P, pf = PL_B.apply(P, tb)
    return P, pf
PL_B = PlushTrack([(-1, PLUSH_B, 0.1)])
CAM_B = CamPath([(0.0, 0.0, shot((-0.55, 0.62, 2.05), (-1.6, 0.42, 0.4), 58, rate=0.004)),
                 (2.2, 5.0, shot((-0.25, 1.15, 1.95), (-1.25, 0.95, 0.3), 54, rate=0.005)),
                 (12.2, 13.8, shot((-0.48, 1.12, 1.45), (-1.2, 0.98, 0.3), 50, rate=0.006, drift=0.01))])

# =============================== beat c: the fence ===============================
PC = np.array([0.4, 0.0, 2.2])
PLUSH_C = dict(c=PC + np.array([0.24, 0.07, -0.04]), R=hd.Ry(-0.25), sit=True)
SIT_C = dict(POSES['sit_hug'], brow=0.0, ear=0.0, hp=-0.15, smile=0.5)
STAND_C = dict(POSES['stand'], smile=0.8, hp=-0.15)
WAVE_C = dict(POSES['wave_both'])
SHOW_C = dict(POSES['stand'], smile=1.0, mouth=0.4, hp=-0.25, lh=(-0.13, 0.38, 0.05), le=(-1.0, -0.6, 0.0))
HUG_C = dict(POSES['stand_hug'], smile=1.0, hp=-0.1, eye=0.3, shut='happy')
CROUCH_C = dict(POSES['stand'], hip=(0.0, 0.1, 0.0), sp=0.55, hp=0.1, sy=-0.35, smile=0.8, rk=(0.3, 0.3, 1.0), lk=(-0.3, 0.3, 1.0),
                rh=(0.12, 0.05, 0.12), lh=(0.0, 0.05, 0.15))
HOLD_C = dict(POSES['stand_hug'], smile=1.0, mouth=0.4, hp=-0.2)
TR_C = Track([(-2, SIT_C, 0.5), (1.0, dict(SIT_C, ear=-0.2, hp=-0.3, smile=0.8), 0.6), (2.6, dict(POSES['sit_free'], smile=0.8, hp=-0.2), 0.5),
              (3.1, STAND_C, 0.4), (3.5, WAVE_C, 0.4), (12.4, CROUCH_C, 0.6), (13.6, HOLD_C, 0.7), (15.0, HUG_C, 0.8)])
PL_C = PlushTrack([(-1, 'hug', 0.2), (2.4, PLUSH_C, 0.7), (12.55, 'hug', 1.25)])         # v2: seated on the grass until he picks it up
def pose_c(tc):
    P = alive(TR_C.at(tc), tc, seed=4); P['base'] = tuple(PC); P['yaw'] = 0.0
    if 3.5 < tc < 12.5:                                             # excited two-paw wave + a little bounce (v2: 89.5-98.5)
        k = sm(seg01(tc, 3.5, 3.9)) * (1 - sm(seg01(tc, 12.0, 12.45))); w = math.sin(tc * 2 * PI * 2.6)
        P['rh'] = (P['rh'][0] + 0.05 * w * k, P['rh'][1], P['rh'][2]); P['lh'] = (P['lh'][0] + 0.05 * w * k, P['lh'][1], P['lh'][2])
        hx, hy, hz = P['hip']; P['hip'] = (hx, hy - 0.012 * k * abs(math.sin(tc * 2 * PI * 1.3)), hz)
    if 14.2 < tc:
        hx, hy, hz = P['hip']; P['hip'] = (hx, hy - 0.008 * abs(math.sin(tc * 2 * PI * 1.0)), hz)
    P, pf = PL_C.apply(P, tc)
    return P, pf
KEEPER = hd.spec(h=1.76, build=1.05, skin=(214, 172, 136), hair=(60, 44, 34), hair_style='short', tunic=(120, 130, 80), tunic2=(100, 110, 66),
                 sleeves='short', skirt=0.22, pants=(96, 90, 66), boots=(70, 52, 36), belt=(70, 52, 36), buckle=(190, 170, 110))
VISITOR = hd.spec(h=1.64, build=0.92, fem=1.0, skin=(236, 196, 164), hair=(90, 56, 36), hair_style='bun', tunic=(220, 150, 120), tunic2=(200, 130, 100),
                  sleeves='short', skirt=0.6, pants=(220, 150, 120), boots=(90, 64, 42), belt=(240, 236, 226), buckle=(240, 236, 226))
CHILD = hd.spec(h=1.12, build=0.9, skin=(232, 190, 158), hair=(40, 30, 26), hair_style='messy', tunic=(250, 210, 80), tunic2=(230, 190, 60),
                sleeves='short', skirt=0.22, pants=(70, 90, 140), boots=(200, 60, 60), belt=(70, 90, 140), buckle=(70, 90, 140))
PEOPLE = [(KEEPER, np.array([1.35, 0.0, 3.95]), PI + 0.15, 0.0, 1), (VISITOR, np.array([-0.85, 0.0, 4.05]), PI - 0.2, 0.7, 2), (CHILD, np.array([0.5, 0.0, 4.3]), PI - 0.1, 0.3, 3)]
PERFS = [body.Performer(S_, [(0.0, 'idle'), (0.3 + d, 'wave')], seed=sd) for i, (S_, p, y, d, sd) in enumerate(PEOPLE)]     # v2: one natural wave each
def people(tc, dark=0.42):
    Q = []
    for (S_, p, y, d, sd), pf in zip(PEOPLE, PERFS):
        P = pf.at(max(0.0, tc + 2.0)); P['base'] = tuple(p); P['yaw'] = y; P['crouch'] = 0.0
        F = folk(S_, P); lo = min(v[1] for f in F for v in f['p'])              # v2: feet planted on the path (lowest point at y = 0)
        for f in F: f['p'] = [(v[0], v[1] - lo + 0.004, v[2]) for v in f['p']]; f['c'] = np.mean(f['p'], axis=0)
        for f in F:
            if not f.get('emit'): f['col'] = tuple(int(c * dark + w * (1 - dark) * 0.18) for c, w in zip(f['col'], (255, 170, 90)))
        Q += F
    return Q
CAM_C1 = CamPath([(0.0, 0.0, shot((1.55, 0.78, 0.55), (0.15, 0.82, 3.95), 70, rate=0.006, drift=0.03))])
CAM_C2 = CamPath([(0.0, 0.0, shot((0.42, 1.22, 3.78), (0.4, 0.26, 2.2), 52, rate=0.004, drift=0.012))])
C_CUT = (1.95, 2.75)                                         # a soft camera dissolve (establishing -> the reverse from beyond the fence)
def CAM_C(bt): return CAM_C1(bt) if bt < (C_CUT[0] + C_CUT[1]) / 2 else CAM_C2(bt)

# =============================== beat d: the grass ===============================
PD = np.array([0.35, 0.068, 1.3])
LIE_D = dict(POSES['lie_back'], plush='hug', eye=0.5, shut='happy', smile=0.85, hp=-0.05, rf=(0.07, -0.02, 0.13), lf=(-0.08, 0.0, 0.12))
TR_D = Track([(-2, LIE_D, 0.3), (6.0, dict(LIE_D, eye=0.3, smile=1.0), 2.0), (10.5, dict(LIE_D, eye=0.15, smile=0.9), 2.5)])
DUST = FF.Swarm(26, PD + np.array([0.0, 0.55, 0.0]), spread=(0.7, 0.35, 0.6), seed=12, speed=0.5)
def pose_d(td):
    P = alive(TR_D.at(td), td, seed=5, blink=False, sway=0.5); P['base'] = tuple(PD); P['yaw'] = 0.0
    P['tail'] = (0.3, 0.6 * math.sin(td * 1.3)); return P, None
CAM_D = CamPath([(0.0, 0.0, shot((0.78, 0.95, 1.78), (0.35, 0.1, 1.24), 50, rate=0.003, drift=0.015)),
                 (0.5, 13.0, shot((-0.1, 0.82, 1.82), (0.35, 0.1, 1.24), 46, rate=0.003, drift=0.015), dict(orbit=(0.35, 1.3)))])

# =============================== render ===============================
STATIC = None
def beat_scene(name, bt, t):
    global STATIC
    if STATIC is None: STATIC = SS.static()
    extra = []; glows = []
    if name == 'a':
        P, pf = pose_a(bt); sh = CAM_A(bt); Q, info = punch_faces(P, plush_free=pf, t=bt, palette=PAL); extra += apple_a(bt, info)
    elif name == 'b':
        P, pf = pose_b(bt); sh = CAM_B(bt); Q, info = punch_faces(P, plush_free=pf, t=bt, palette=PAL)
    elif name == 'c':
        P, pf = pose_c(bt); sh = CAM_C(bt); Q, info = punch_faces(P, plush_free=pf, t=bt, palette=PAL); extra += people(bt)
    else:
        P, pf = pose_d(bt); sh = CAM_D(bt); Q, info = punch_faces(P, plush_free=pf, t=bt, palette=PAL)
        extra += DUST.faces(bt, 0.006); glows += [(p, (255, 230, 170), 0.03, 0.45 * b) for p, b in DUST.points(bt)]
    layers = [STATIC, SS.dynamic(t, bflies=(name == 'b' or name == 'a'), seeds=True), Q, extra]
    fr = render_set(sh, layers, SS.lights(t), SS.FOG, SS.FOG_RANGE, SS.AMBIENT)
    fr.P, fr.info, fr.glows, fr.name = P, info, glows, name; return fr
def frame(name, bt, t):
    if name == 'c' and C_CUT[0] < bt < C_CUT[1]:
        global CAM_C
        keep = CAM_C; u = sm(seg01(bt, *C_CUT))
        CAM_C = CAM_C1; a1, _ = frame('c_', bt, t); CAM_C = CAM_C2; a2, fr = frame('c_', bt, t); CAM_C = keep
        return a1 * (1 - u) + a2 * u, fr
    if name == 'c_': name = 'c'
    fr = beat_scene(name, bt, t); arr = to_full(fr, 0.45, 215)
    arr = shafts(arr, fr, SS.SUN * 1.6, k=0.12 if name != 'd' else 0.16, t=t)
    arr = glow(arr, fr, fr.glows + [(SS.SUN * 1.6, (255, 220, 150), 6.0, 0.5)])
    arr = grade(arr, (1.04, 1.0, 0.92), sat=1.0); arr = vignette(arr, 0.22, (60, 40, 20))
    return arr, fr
POEMS = [PoemBox('Still, he learned how to find the warm patches of sunlight.', 58.0, 66.0),
         PoemBox('Without ever knowing it, he healed thousands of people watching from afar.', 89.0, 98.0)]
def ui(t):
    cv = Canvas()
    for b in POEMS: b.draw(cv, t)
    return cv
def render(t):
    lt = t - T0
    for i, (nm, a, b) in enumerate(BEATS):
        if a <= lt < b or (i == len(BEATS) - 1 and lt >= b) or (i == 0 and lt < a):
            arr, _ = frame(nm, lt - a, t)
            if i > 0 and lt < a + DISS:
                pn, pa, pb = BEATS[i - 1]; w = sm(seg01(lt, a - DISS, a + DISS)); arr = frame(pn, lt - pa, t)[0] * (1 - w) + arr * w
            elif i < len(BEATS) - 1 and lt >= b - DISS:
                nn, na, nb = BEATS[i + 1]; w = sm(seg01(lt, b - DISS, b + DISS)); arr = arr * (1 - w) + frame(nn, lt - na, t)[0] * w
            return ui(t).apply(arr)
def qa(t):
    lt = t - T0; nm, a = [(n, a) for n, a, b in BEATS if a <= lt < b or n == 'd'][0]
    fr = beat_scene(nm, lt - a, t); cv = ui(t); info = fr.info
    heads = [('punch', info['head'] + info['Rh'] @ np.array([0, 0.0, 0.03]), 0.085)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('punch', punch(fr.P)[0])], near_min=0.25)
