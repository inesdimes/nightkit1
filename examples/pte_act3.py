"""PUNCH - TRUE ENDING, ACT 3 (global 115-165 s): QUIET SUNSET - end of Disc 1. Set: scenes/autumn_hill.
115-134 Punch walks slowly up the sunlit hill carrying his plush, footsteps softer; stops to look at the glowing horizon (we see him against it).
134-152 under the big autumn tree he sits on the moss, then curls up with the plush under his chin; fireflies rise round the tree like
        quiet stars; his eyes close slowly in a peaceful smile (serene sleep - never distress).
152-165 the camera rises to the starry twilight sky, everything dims to black; END OF DISC 1 / SAVING MEMORIES..."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
import scenes.autumn_hill as AH

T0 = 115.0
PAL = dict(hi=(255, 236, 200))
def ry_to(a, b): return math.atan2(b[0] - a[0], b[2] - a[2])
def angl_(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def dusk(lt): return sm(seg01(lt, 17.0, 37.5))
# ---- the walk: path u 0.12 -> 0.78 (12.6 s), pause looking at the sun, then on to the moss
U_PAUSE = 0.78; END = AH.MOSS + np.array([-0.18, 0.0, 0.02])
def gp(u): return AH.PATH(u)
MV = Mover([(0.0, gp(0.12)), (1.5, gp(0.18), 'i'), (12.6, gp(U_PAUSE), 'o'), (16.2, gp(U_PAUSE)), (19.4, END + np.array([0, 0, 0]), 'io')])
def ground(p): return np.array([p[0], AH.hill_y(p[0], p[2]), p[2]])
SUNWARD = ry_to(gp(U_PAUSE), AH.SUN)
WALK3 = dict(POSES['stand_hug'], smile=0.3, sp=0.24, hp=0.1, ear=0.2)
LOOK3 = dict(POSES['stand_hug'], smile=0.45, sp=0.14, hp=-0.12, ear=0.0, look=(0.0, 0.3))
SIT3 = dict(POSES['sit_hug'], brow=0.0, ear=0.1, smile=0.45, hp=-0.05)
CURL3 = dict(POSES['curl'], smile=0.45, rr=1.12, hr=-0.42, hp=0.32)
SLEEP3 = dict(CURL3, eye=0.0, shut='sleep', smile=0.6, ear=0.3)
TR = Track([(-2, WALK3, 0.5), (12.3, LOOK3, 1.4), (16.0, WALK3, 0.8), (19.2, dict(POSES['stand_hug'], smile=0.4), 0.4), (19.6, SIT3, 1.2),
            (23.0, CURL3, 2.4), (29.5, dict(CURL3, eye=0.55, smile=0.55), 1.8), (31.6, SLEEP3, 2.2)])
CURL_YAW = ry_to(AH.MOSS, AH.SUN) - 0.35
def pose(lt):
    P = alive(TR.at(lt), lt, seed=6, breath=1.0 - 0.45 * sm(seg01(lt, 33.0, 45.0)), blink=lt < 29.0, sway=0.6 * (1 - sm(seg01(lt, 30.0, 34.0))))
    if lt < 19.4:
        p = ground(MV.pos(lt)); v = MV.vel(lt); sp = np.linalg.norm(v[[0, 2]])
        if sp > 0.03: P = walk_legs(P, MV.dist(lt) / 0.055 * PI, stride=0.05 * min(1.0, sp / 0.25), lift=0.022 * min(1.0, sp / 0.25))
        yaw_walk = ry_to((0, 0, 0), v) if sp > 0.03 else None
        if 12.4 < lt < 16.3: yaw = angl_(ry_to(gp(0.7), gp(U_PAUSE)), SUNWARD, sm(seg01(lt, 12.4, 13.6)))
        elif yaw_walk is not None: yaw = yaw_walk
        else: yaw = SUNWARD
        P['base'] = tuple(p + np.array([0, 0.004, 0])); P['yaw'] = yaw
    else:
        a = ground(END); P['yaw'] = angl_(ry_to(MV.pos(19.0), END), CURL_YAW, sm(seg01(lt, 19.4, 21.0)))
        lift = 0.075 * sm(seg01(lt, 23.0, 25.4)); P['base'] = tuple(a + np.array([0, 0.035 + lift, 0]))
    P['plush'] = 'chin' if lt > 24.5 else 'hug'
    return P
FIRE = FF.Swarm(34, (AH.TREE + AH.MOSS) / 2 + np.array([0.0, 0.05, 0.0]), spread=(1.1, 0.5, 1.1), seed=21, mode='rise', speed=0.8, height=3.0)
def fire_k(lt): return sm(seg01(lt, 21.0, 25.0))
# ---- camera
def side_cam(lt):
    p = ground(MV.pos(min(lt, 12.6)))
    return dict(cam=tuple(p + np.array([1.05, 0.42, 1.85])), tgt=tuple(p + np.array([0.15, 0.27, 0.0])), fov=56.0)
HORIZON = shot(tuple(gp(U_PAUSE) + np.array([-1.35, 0.33, 0.72])), tuple(gp(U_PAUSE) + np.array([3.0, 0.38, -0.6])), 56, rate=0.004, drift=0.02)
def moss_head(): return ground(END) + np.array([0.0, 0.12, 0.0])
FACE_DIR = np.array([math.sin(CURL_YAW), 0.0, math.cos(CURL_YAW)])
MOSS_SH = shot(tuple(moss_head() + FACE_DIR * 1.25 + np.array([-0.2, 0.35, 0.3])), tuple(moss_head() + np.array([0, 0.06, 0])), 52, rate=0.006, drift=0.012)
MOSS_SH2 = shot(tuple(moss_head() + FACE_DIR * 1.0 + np.array([-0.05, 0.34, 0.3])), tuple(moss_head() + FACE_DIR * 0.08 + np.array([0, -0.05, 0])), 46, rate=0.006, drift=0.01)
SKY_SH = shot(tuple(moss_head() + np.array([0.7, 2.5, 1.7])), tuple(moss_head() + np.array([2.2, 8.5, 8.0])), 66, rate=0.0, drift=0.0)
CAM = CamPath([(0.0, 0.0, side_cam), (12.0, 14.4, HORIZON), (16.6, 21.0, MOSS_SH), (25.0, 29.0, MOSS_SH2), (36.6, 43.0, SKY_SH)])
STATIC = None
def scene(t):
    global STATIC
    if STATIC is None: STATIC = AH.static()
    lt = t - T0; dk = dusk(lt); sh = CAM(lt); P = pose(lt)
    Q, info = punch_faces(P, t=lt, palette=PAL)
    fk = fire_k(lt); FQ = FIRE.faces(lt, 0.014) if fk > 0.02 else []
    Ls = AH.lights(t, dk) + [(tuple(moss_head() + FACE_DIR * 0.5 + np.array([0, 0.35, 0.2])), (255, 196, 130), 0.45 * fk)]
    fr = render_set(sh, [STATIC, AH.dynamic(t, dk), Q, FQ], Ls, AH.FOG_AT(dk), AH.FOG_RANGE, AH.AMBIENT_AT(dk))
    fr.P, fr.info, fr.fk, fr.dk = P, info, fk, dk; return fr
POEMS = [PoemBox('Every good story eventually runs out of memory on Disc 1.', 122.0, 130.0),
         PoemBox('You did so well, little guy. You can rest now.', 143.0, 151.0)]
T_BLACK = (39.6, 42.0); T_TXT = (42.0, 49.0)
def ui(t):
    cv = Canvas()
    for b in POEMS: b.draw(cv, t)
    lt = t - T0
    if T_TXT[0] <= lt < T_TXT[1]:
        a = sm(seg01(lt, T_TXT[0], T_TXT[0] + 1.0)) * (1 - sm(seg01(lt, T_TXT[1] - 1.2, T_TXT[1])))
        card(cv, [('END OF DISC 1', (236, 236, 240), 3, 160)], a)
        dots = '.' * (1 + int((lt - T_TXT[0]) * 2.2) % 3)
        card(cv, [('SAVING MEMORIES' + dots + ' ' * (3 - len(dots)), (190, 196, 214), 2, 190)], a * sm(seg01(lt, T_TXT[0] + 0.9, T_TXT[0] + 1.7)))
    return cv
def render(t):
    lt = t - T0
    if lt >= T_BLACK[1]: return ui(t).apply(np.zeros((FH, FW, 3), np.float32))
    fr = scene(t); arr = to_full(fr, 0.5, 205)
    sunp = np.array([AH.SUN[0], AH.SUN[1] - 9.0 * fr.dk, AH.SUN[2]])
    items = [(sunp, (255, 170, 90), 9.0, 0.55 * max(0.0, 1 - 1.4 * fr.dk))]
    if fr.fk > 0.02: items += FIRE.glows(lt, 0.07, 0.9 * fr.fk)
    arr = glow(arr, fr, items)
    arr = grade(arr, (1.03, 0.98, 0.98), sat=1.0 - 0.15 * fr.dk); arr = vignette(arr, 0.3 + 0.2 * fr.dk, (20, 12, 30))
    arr = fade(arr, sm(seg01(lt, *T_BLACK)))
    return ui(t).apply(arr)
def qa(t):
    fr = scene(t); cv = ui(t); info = fr.info
    heads = [('punch', info['head'] + info['Rh'] @ np.array([0, 0.0, 0.03]), 0.085)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('punch', punch(fr.P)[0])], near_min=0.25)
