"""TUTORIAL RAT - the giant Level-1 basement rat with a tiny wooden helmet (Insert Disc 2, 11 Dec 2026).
Low-poly, silhouette-clean: a dog-sized grey-brown body, a pointed head with a pink nose, round pink ears, bead eyes (optionally glowing
red for dark shots), a long pink tail, four stubby legs with a walk cycle, and a tiny wooden helmet (a bowl + a chin strap) between the ears.
Poses: walk (phase), sit (0..1: rears up on the hind legs, front paws in front of the chest), a tiny stopwatch held in the front paws.
    from assets.tutorial_rat import tutorial_rat, rat_head
    Q = tutorial_rat(c, yaw, s=1.0, t=t, walk=None | phase, sit=0.0, stopwatch=False, glow_eyes=False, helmet=True)
    rat_head(c, yaw, s, sit) -> world centre of the head (for labels: LVL 1 RAT (2 HP))
c = the point on the floor under the body centre; local +z = nose direction (yaw like hd: Ry(yaw))."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
FUR = (118, 106, 98); FUR_D = (92, 82, 76); BELLY = (150, 138, 126); PINK = (214, 140, 140); PINK_D = (180, 108, 110)
EYE = (20, 16, 18); EYE_RED = (255, 40, 30); HELM = (150, 104, 56); HELM_D = (112, 76, 40); STRAP = (70, 48, 30)
WATCH = (210, 206, 196); WATCH_RIM = (180, 150, 60)

def _frame(c, yaw, s, sit):
    """body frame: the body pitches up around the hips when it sits"""
    R = hd.Ry(yaw) @ hd.Rx(-1.05 * sit)
    hip = np.asarray(c, float) + hd.Ry(yaw) @ np.array([0, 0.13 * s, -0.12 * s])
    return R, hip
def rat_head(c, yaw=0.0, s=1.0, sit=0.0):
    R, hip = _frame(c, yaw, s, sit)
    return hip + R @ np.array([0, 0.06 * s, 0.42 * s])
def tutorial_rat(c, yaw=0.0, s=1.0, t=0.0, walk=None, sit=0.0, stopwatch=False, glow_eyes=False, helmet=True, look=0.0, squash=0.0):
    c = np.asarray(c, float); R, hip = _frame(c, yaw, s, sit); Ry = hd.Ry(yaw); Q = []
    L = lambda p: hip + R @ (np.asarray(p, float) * s)
    br = 0.006 * math.sin(t * 7.0)                                                     # breathing
    # body + belly
    Q += hd.ellip(L((0, 0.0, 0.12)), R, (0.15 * s * (1 + squash * 0.3), (0.13 + br) * s * (1 - squash * 0.4), 0.27 * s), 8, 5, FUR)
    Q += hd.ellip(L((0, -0.05, 0.14)), R, (0.11 * s, 0.07 * s, 0.2 * s), 6, 3, BELLY)
    # head: a pointed ellipsoid + snout + nose, turned by `look`
    Rh = R @ hd.Ry(look) @ hd.Rx(0.12 * math.sin(t * 2.1) * (1 - sit))
    H = lambda p: L((0, 0.06, 0.38)) + Rh @ (np.asarray(p, float) * s)
    Q += hd.ellip(H((0, 0, 0.02)), Rh, (0.095 * s, 0.085 * s, 0.13 * s), 7, 4, FUR)
    Q += hd.ellip(H((0, -0.015, 0.13)), Rh, (0.045 * s, 0.04 * s, 0.07 * s), 6, 3, FUR_D)
    tw = 0.004 * math.sin(t * 23.0)
    Q += hd.ellip(H((0, -0.005 + tw, 0.2)), Rh, (0.022 * s, 0.02 * s, 0.018 * s), 5, 3, PINK)
    for sx in (-1, 1):
        Q += hd.ellip(H((sx * 0.085, 0.085, -0.02)), Rh @ hd.Rz(sx * 0.4), (0.055 * s, 0.06 * s, 0.012 * s), 6, 2, PINK)       # ears
        Q += hd.ellip(H((sx * 0.085, 0.085, -0.012)), Rh @ hd.Rz(sx * 0.4), (0.04 * s, 0.045 * s, 0.006 * s), 6, 2, PINK_D)
        e = hd.ellip(H((sx * 0.052, 0.03, 0.085)), Rh, (0.016 * s, 0.018 * s, 0.012 * s), 5, 3, EYE_RED if glow_eyes else EYE)
        if glow_eyes:
            for f in e: f['emit'] = True
        Q += e
        for k in (-1, 1):                                                              # whiskers
            a = H((sx * 0.03, -0.01, 0.17)); b = H((sx * 0.13, -0.01 + 0.02 * k, 0.15 + 0.02 * k))
            Q += hd.limb(tuple(a), tuple(b), 0.0025 * s, 0.0015 * s, (230, 226, 220), n=3, m=1)
    if helmet:                                                                          # the tiny wooden helmet: a bowl + rim + chin strap
        hc = H((0, 0.075, 0.0))
        Q += tag(hd.lathe(hc, Rh, [(0.0, 0.06 * s), (0.04 * s, 0.055 * s), (0.062 * s, 0.03 * s), (0.068 * s, 0.0)], 7, HELM, cap0=False, cap1=True), 'wood')
        Q += tag(hd.lathe(hc, Rh, [(0.068 * s, 0.0), (0.078 * s, -0.004 * s), (0.078 * s, -0.012 * s)], 7, HELM_D, cap0=False, cap1=False), 'wood')
        for sx in (-1, 1): Q += hd.limb(tuple(H((sx * 0.06, 0.06, 0.02))), tuple(H((sx * 0.05, -0.05, 0.06))), 0.005 * s, 0.005 * s, STRAP, n=3, m=1)
    # legs: hind (at the hips, always on the floor) + front (paws; up in front of the chest when it sits)
    ph = 0.0 if walk is None else walk
    for k, (sx, z, side_ph) in enumerate(((-1, -0.02, 0.0), (1, -0.02, PI), (-1, 0.26, PI), (1, 0.26, 0.0))):
        front = z > 0.1
        sw = 0.05 * math.sin(ph + side_ph) if walk is not None else 0.0; lift = max(0.0, math.cos(ph + side_ph)) * 0.04 if walk is not None else 0.0
        top = L((sx * 0.1, -0.04, z))
        if front and sit > 0.05:
            foot = L((sx * 0.07, -0.02 + 0.05 * sit, z + 0.1))
        else:
            foot = c + Ry @ np.array([sx * 0.11 * s, 0.0, (z - 0.12 + sw) * s]) + np.array([0, 0.015 * s + lift * s, 0])
        Q += hd.limb(tuple(top), tuple(foot), 0.04 * s, 0.025 * s, FUR_D, n=5, m=2)
        Q += hd.ellip(foot + Ry @ np.array([0, 0.0, 0.025 * s]), Ry, (0.03 * s, 0.014 * s, 0.04 * s), 5, 2, PINK)
    # tail: a long pink curve, swishing
    pts = []
    for i in range(9):
        u = i / 8.0; sw = math.sin(t * 3.0 + u * 3.0) * 0.12 * u
        pts.append(L((sw, -0.06 + 0.06 * u - 0.1 * u * u, -0.15 - 0.5 * u)) if sit < 0.5 else c + Ry @ np.array([sw * s, 0.01 * s, (-0.2 - 0.45 * u) * s]))
    for i in range(8): Q += hd.limb(tuple(pts[i]), tuple(pts[i + 1]), 0.022 * s * (1 - i / 9), 0.02 * s * (1 - (i + 1) / 9) + 0.003, PINK, n=4, m=1)
    if stopwatch:                                                                       # a tiny pocket stopwatch between the front paws
        wc = L((0, 0.02 + 0.06 * sit, 0.36)); Rw = Ry @ hd.Rx(-PI / 2 + 0.25)
        Q += hd.lathe(wc, Rw, [(0.0, 0.012 * s), (0.04 * s, 0.01 * s), (0.045 * s, 0.0), (0.04 * s, -0.01 * s), (0.0, -0.012 * s)], 10, WATCH_RIM)
        Q += hd.decal(tuple(wc + Ry @ np.array([0, 0, 0.0135 * s])), tuple(Ry @ np.array([0, 0.25, 1.0])), (0, 1, 0), 0.06 * s, 0.06 * s, WATCH, lift=0.0)
        hand = (t * 2 * PI / 1.0) % (2 * PI)                                            # the second hand ticks round
        a = wc + Ry @ np.array([0, 0, 0.016 * s]); b = a + Ry @ np.array([0.03 * s * math.sin(hand), 0.03 * s * math.cos(hand), 0])
        Q += hd.limb(tuple(a), tuple(b), 0.003 * s, 0.002 * s, (200, 40, 30), n=3, m=1)
        Q += hd.limb(tuple(wc + Ry @ np.array([0, 0.045 * s, 0])), tuple(wc + Ry @ np.array([0, 0.062 * s, 0])), 0.007 * s, 0.007 * s, WATCH_RIM, n=4, m=1)
    out = []
    for f in Q:
        if f.get('mat') is None and not f.get('emit'): f['mat'] = 'skin' if f['col'] in (PINK, PINK_D) else ('cloth' if f['col'] in (FUR, FUR_D, BELLY) else f.get('mat'))
        out.append(f)
    return out
