"""PUNCH - TRUE ENDING, ACT 1 (global 10-50 s): RAINY START - loneliness and holding on. Set: scenes/rainy_courtyard.
10-24 wide slow dolly-in: tiny Punch under the shelter hugging his plush, ears down, watching the drops hit the puddle.
24-38 close-up: the lantern glints in his eyes; he shivers once, pulls the plush closer, puts one small hand on the cold floor.
38-50 a single golden firefly drifts out of the rain and stops near his nose; he blinks in wonder and reaches out timidly."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
import scenes.rainy_courtyard as RC

T0 = 10.0
BASE = tuple(RC.SEAT); YAW = 0.0
PAL = dict(hi=(255, 216, 160))
def L(t): return t - T0
# ---- Punch's acting (local seconds)
DOWN = dict(POSES['sit_hug'], hp=0.3, hy=0.12)
UP = dict(POSES['sit_hug'], hp=0.06, hy=-0.05, ear=0.4)
TIGHT = dict(POSES['sit_hug'], sp=0.27, hp=0.32, ear=0.75, brow=0.7, hy=0.1)
HAND = dict(TIGHT, rh=(0.12, 0.012, 0.13), rfree=1.0, hp=0.42, hy=0.32, re=(1.0, 0.4, 0.0))
BACK = dict(TIGHT, sp=0.22, hp=0.2, hy=0.05)
NOTICE = dict(POSES['sit_hug'], sp=0.12, hp=-0.02, hy=-0.32, brow=0.15, ear=0.15, look=(-0.6, 0.3))
WONDER = dict(NOTICE, hp=-0.12, hy=-0.1, brow=0.0, ear=0.0, look=(0.0, 0.6), smile=0.25, mouth=0.12)
REACH = dict(WONDER, rh=(0.06, 0.36, 0.24), rfree=0.9, re=(1.0, -0.6, 0.2), smile=0.35, mouth=0.0)
TRACK = Track([(-3.0, DOWN, 1.0), (5.6, UP, 1.6), (9.8, DOWN, 1.8), (16.9, TIGHT, 0.5), (18.4, HAND, 1.3), (21.2, BACK, 1.2),
               (27.6, NOTICE, 0.9), (31.0, WONDER, 1.4), (35.6, REACH, 2.4)])
T_SHIVER = 16.4; T_BLINK = 34.6
def punch_pose(t):
    lt = L(t); P = alive(TRACK.at(lt), lt, seed=1, sway=0.7)
    u = seg01(lt, T_SHIVER, T_SHIVER + 0.55)
    if 0 < u < 1:                                                         # one shiver: quick roll jitter, eyes squeezed
        a = math.sin(u * PI) * 0.06 * math.sin(lt * 2 * PI * 17); P['sr'] = P.get('sr', 0.0) + a; P['hr'] = P.get('hr', 0.0) - a * 0.6
        P['eye'] = min(P.get('eye', 1.0), 0.55 + 0.45 * abs(math.cos(u * PI)))
    b = seg01(lt, T_BLINK, T_BLINK + 0.32)
    if 0 < b < 1: P['eye'] = 0.0 if 0.2 < b < 0.8 else P['eye']          # the slow wondering blink
    P['base'] = BASE; P['yaw'] = YAW; return P
# ---- the firefly: out of the rain, a lazy S-curve, stops near his nose, bobs; drifts up a little as his hand comes
NOSE_OFF = np.array([-0.02, 0.385, 0.29])
def firefly(t):
    lt = L(t); tgt = np.asarray(BASE) + NOSE_OFF
    if lt < 27.5: return None
    u = seg01(lt, 27.5, 34.0); start = np.array([-1.3, 1.25, 2.6])
    if u < 1:
        e = 1 - (1 - u) ** 2.2; p = start + (tgt - start) * e + np.array([0.25 * math.sin(u * PI * 2.2), 0.12 * math.sin(u * PI * 3.1), 0.0]) * (1 - e)
    else:
        p = tgt + np.array([0.012 * math.sin(lt * 2.1), 0.015 * math.sin(lt * 1.6) + 0.05 * sm(seg01(lt, 37.0, 40.0)), 0.0])
    return p
# ---- camera
W0 = shot((0.95, 1.35, 4.5), (0.0, 0.6, 0.0), 64, rate=0.004, drift=0.03)
W1 = shot((0.6, 0.78, 2.35), (0.05, 0.44, 0.15), 54, rate=0.004, drift=0.02)
C1 = shot((0.44, 0.6, 0.86), (0.06, 0.4, 0.17), 48, rate=0.006, drift=0.012)
C1D = shot((0.46, 0.64, 0.84), (0.08, 0.3, 0.2), 50, rate=0.004, drift=0.01)
C1U = shot((0.66, 0.74, 1.2), (0.06, 0.31, 0.17), 50, rate=0.006, drift=0.012)
C2 = shot((0.78, 0.6, 1.15), (-0.1, 0.45, 0.4), 56, rate=0.008, drift=0.015)
CAM = CamPath([(0.0, 0.0, W0), (10.6, 23.4, W1), (23.6, 26.0, C1), (27.8, 29.0, C1D), (29.6, 30.8, C1U), (37.4, 40.0, C2)])
POEMS = [PoemBox('Some players start the game on the hardest difficulty.', 16.0, 23.0),
         PoemBox('No tutorial. No shield. Just a very small heart in a very big world.', 31.0, 38.0)]
STATIC = None
def scene(t):
    global STATIC
    if STATIC is None: STATIC = RC.static()
    sh = CAM(t); P = punch_pose(t); Q, info = punch_faces(P, t=t, palette=PAL)
    ff = firefly(t); FQ = FF.one(ff, 0.8 + 0.2 * math.sin(t * 3.0), 0.01) if ff is not None else []
    L_ = RC.lights(t)
    if ff is not None: L_ = L_ + [(tuple(ff), (255, 210, 110), 0.18)]
    fr = render_set(sh, [STATIC, RC.dynamic(t), Q, FQ], L_, RC.FOG, RC.FOG_RANGE, RC.AMBIENT)
    fr.P, fr.info, fr.ff = P, info, ff; return fr
def ui(t):
    cv = Canvas()
    for b in POEMS: b.draw(cv, t)
    return cv
def render(t):
    fr = scene(t); arr = to_full(fr, 0.6, 200)
    arr = rain(arr, fr, t, (-3.4, 3.4, 0.0, 3.4, -0.7, 7.4), n=460, skip=RC.under_roof, seed=3)
    items = [(RC.LANTERN + np.array([0.012 * math.sin(t * 1.1), 0, 0]), (255, 170, 90), 0.28, 0.55 + 0.05 * math.sin(t * 9.1))]
    if fr.ff is not None: items.append((fr.ff, FF.GLOW, 0.07, 0.9 + 0.25 * math.sin(t * 3.0)))
    arr = glow(arr, fr, items)
    arr = grade(arr, (0.94, 0.98, 1.06), sat=0.92); arr = vignette(arr, 0.3, (6, 8, 20))
    arr = ui(t).apply(arr)
    return arr
def qa(t):
    fr = scene(t); cv = ui(t); info = fr.info
    heads = [('punch', info['head'] + info['Rh'] @ np.array([0, 0.0, 0.03]), 0.085)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('punch', punch(fr.P)[0])], near_min=0.25)
POEM_LIST = POEMS
