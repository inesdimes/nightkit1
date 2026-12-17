"""ps1_rainy_town_walk_1h - pass 4 cameo (30:00-40:00): the series Blue-Caped Knight and Goblin Bob sit on the bench under THE
SLEEPY SLIME INN's dry porch, both holding warm mugs, sipping now and then. Silent, calm, not a gag: as the walk passes, Bob lifts his
mug a few centimetres and the knight gives a small nod. The knight's helmet rests on the bench beside him.

Sitting rig (same recipe as monsters_level.sit): pelvis lowered with 'crouch' so the thighs rest ON the seat (thigh tube bottom =
seat top), feet forward on the deck (knight) / dangling (Bob, he is 1.12 m). The cape is draped: cape vertices that would go into the
seat slab are laid on the seat and pushed back, and never behind the wall."""
import math
import numpy as np
from nightkit import hd
import dragon_taxes as DT
import quest_egg_assets as QEA
import loading_tips as LT
from assets.ale_mug import ale_mug
from nightkit.textures import tag_nearest, KNIGHT_REFS

PI = math.pi
SEAT = 0.46                     # seat top above the porch deck (parts.bench)
SEAT_D = 0.22                   # half depth of the seat
KX, BX = 0.42, -0.5             # along the bench (local x): knight / Bob
TPASS = 383.4                   # loop second when the walk is level with the bench
CAPE_COLS = {(36, 78, 176), (28, 61, 137), hd.shade((36, 78, 176), 0.78)}

def _sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def _sip(t, period, ph, dur=3.6):
    """0..1 envelope of a sip (raise 1.1 s, hold, lower 1.1 s)"""
    u = (t + ph) % period
    if u > dur: return 0.0
    return _sm(u / 1.1) * (1 - _sm((u - (dur - 1.1)) / 1.1))

def frame(anchors):
    b = np.asarray(anchors['bench'], float); yaw = PI
    R = hd.Ry(yaw); ex = R @ np.array([1.0, 0, 0]); ez = R @ np.array([0, 0, 1.0])
    return b, yaw, R, ex, ez

def faces(Wd, tl, T, B):
    b, yaw, R, ex, ez = frame(Wd.anchors); deck = b[1]; Q = []
    cam, _, _, _ = Wd.cam(tl)
    near = math.exp(-((tl - TPASS) / 5.5) ** 2)                      # the walk passes the bench at loop second TPASS
    # ---------------- the knight
    kb = b + ex * KX - ez * 0.03
    k = DT.KNIGHT['h'] / 1.78; pel_y = 0.58; crouch = 0.93 * k - pel_y
    quiet = 1 - math.exp(-((tl - TPASS) / 4.5) ** 4)                  # no sipping while the walk passes (Bob toasts instead)
    s1 = _sip(T, 16.0, 3.0) * quiet
    P = dict(base=tuple(kb), yaw=yaw, crouch=crouch, lean=0.06 + 0.008 * math.sin(T * 1.25), cape_sway=0.0,
             rf=(0.15, 0.075, 0.5), lf=(-0.13, 0.075, 0.47), rkpole=(0.12, 0.3, 1.0), lkpole=(-0.12, 0.3, 1.0),
             eyes='half' if s1 > 0.6 else 'open', mouth='neutral', brow=0.15)
    look = cam - (kb + np.array([0, pel_y + 0.75, 0])); ly = math.atan2(look[0], look[2]) - yaw; ly = (ly + PI) % (2 * PI) - PI
    hy = 0.35 * near * max(-0.6, min(0.6, ly)); nod = 0.04 + 0.1 * s1 + 0.12 * near * max(0.0, math.sin((tl - (TPASS - 3.2)) * 1.6)) * (1 if TPASS - 3.2 < tl < TPASS - 1.2 else 0)
    P['head'] = (hy, nod, 0.0)
    # mug: rest in front of the belly, sip at the chin
    rest = kb + np.array([0, pel_y + 0.24, 0]) + ez * 0.3
    chin = kb + np.array([0, pel_y + 0.50, 0]) + ez * 0.24
    mc = rest + (chin - rest) * s1; tilt = 0.75 * s1
    Rm = R @ hd.Rx(-tilt)
    P['rh_w'] = tuple(mc + Rm @ np.array([0.085, 0.07, 0])); P['lh_w'] = tuple(mc + Rm @ np.array([-0.085, 0.06, 0.0]))
    P['rgrip'] = 0.8; P['lgrip'] = 0.8; P['rpalm'] = tuple(-ex); P['lpalm'] = tuple(ex); P['rpalm_local'] = False; P['lpalm_local'] = False
    P['rpole'] = (0.7, -1.0, -0.15); P['lpole'] = (-0.7, -1.0, -0.15)
    KQ = QEA.knight(P, helmet_on=False)
    _drape(KQ, b, R, deck)
    Q += KQ
    Q += ale_mug(mc - Rm @ np.array([0, 0.0, 0]), yaw, 0.78, foam=0.0, R=Rm)
    B.steam = getattr(B, 'steam', []) + [mc + Rm @ np.array([0, 0.15, 0])]
    # helmet resting on the bench beside him
    hp = b + ex * (KX + 0.62) + np.array([0, SEAT + 0.075 * k, 0]) - ez * 0.02
    Q += tag_nearest(DT.knight_helmet({'_head': hp, '_RH': R @ hd.Ry(0.5) @ hd.Rx(0.12), 'cape_sway': 0.0}), KNIGHT_REFS, max_dist=26, force=True)
    # ---------------- Goblin Bob
    S_ = LT.BOB; kg = S_['h'] / 1.78; pel_g = 0.585; crouch_g = 0.93 * kg - (pel_g - 0.075)
    gb = b + ex * BX - ez * 0.0 + np.array([0, 0.075, 0])
    s2 = _sip(T, 13.0, 7.5) * quiet
    toast = _sm((tl - (TPASS - 6.0)) / 1.6) * (1 - _sm((tl - (TPASS + 3.5)) / 1.6))
    G = dict(base=tuple(gb), yaw=yaw, crouch=crouch_g, lean=0.03 + 0.01 * math.sin(T * 1.6 + 1.0),
             rf=(0.08, 0.195, 0.33), lf=(-0.08, 0.185, 0.31), rkpole=(0.1, 0.5, 1.0), lkpole=(-0.1, 0.5, 1.0),
             eyes='half' if s2 > 0.6 else 'open', mouth='smile' if toast > 0.3 else 'neutral', brow=0.2)
    look = cam - (gb + np.array([0, 0.9, 0])); ly = math.atan2(look[0], look[2]) - yaw; ly = (ly + PI) % (2 * PI) - PI
    G['head'] = (0.55 * near * max(-0.7, min(0.7, ly)), 0.05 + 0.12 * s2, 0.0)
    G['head_scale'] = LT.HS
    restg = gb + np.array([0, pel_g - 0.075 + 0.13, 0]) + ez * 0.2
    ching = gb + np.array([0, pel_g - 0.075 + 0.29, 0]) + ez * 0.2
    lift = 0.12 * toast
    mg = restg + (ching - restg) * s2 + np.array([0, lift, 0]) + ez * 0.06 * toast; tg = 0.85 * s2
    Rg = R @ hd.Rx(-tg)
    G['rh_w'] = tuple(mg + Rg @ np.array([0.065, 0.05, 0])); G['lh_w'] = tuple(mg + Rg @ np.array([-0.065, 0.045, 0]))
    G['rgrip'] = 0.8; G['lgrip'] = 0.8; G['rpalm'] = tuple(-ex); G['lpalm'] = tuple(ex); G['rpalm_local'] = False; G['lpalm_local'] = False
    G['rpole'] = (0.7, -1.0, -0.15); G['lpole'] = (-0.7, -1.0, -0.15)
    GQ = hd.human(S_, G); GQ += LT.goblin_parts(S_, G, hat=LT.HAT_Y)
    Q += GQ
    Q += ale_mug(mg, yaw, 0.6, foam=0.0, R=Rg)
    B.steam = B.steam + [mg + Rg @ np.array([0, 0.11, 0])]
    for f in Q: f.setdefault('wind', None)
    return Q

def _drape(Q, b, R, deck):
    """lay the cape on the seat instead of through it, and keep it off the wall behind the bench"""
    Rt = R.T; top = deck + SEAT + 0.015
    for f in Q:
        if tuple(f['col']) not in CAPE_COLS: continue
        pts = []
        for p in f['p']:
            p = np.array(p, float); l = Rt @ (p - b)                    # bench-local: x along, z forward (south), y up
            if abs(l[0]) < 1.0 and -SEAT_D - 0.02 < l[2] < SEAT_D and p[1] < top:
                dz = top - p[1]; p[1] = top; l = Rt @ (p - b); l[2] = max(-SEAT_D - 0.02, l[2] - dz * 0.9)
                p = b + R @ l; p[1] = top
            l = Rt @ (p - b)
            if l[2] < -0.38: l[2] = -0.38; p = b + R @ l
            pts.append(tuple(p))
        f['p'] = pts
        a = np.subtract(pts[1], pts[0]); c = np.subtract(pts[2], pts[0]); n = np.cross(a, c); nn = np.linalg.norm(n)
        if nn > 1e-9: f['n'] = n / nn
        f['c'] = np.mean(pts, axis=0)
