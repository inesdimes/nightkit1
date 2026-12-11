"""TRASH PILE PROPS - the junk every RPG merchant buys: a broken bucket, a rusty spoon, a cheese wheel (Insert Disc 2, 10 Dec 2026;
scenes/item_shop). Each piece works alone (hand-sized spoon, lap-sized bucket) or as one pile.
    from assets.trash_pile_props import broken_bucket, rusty_spoon, cheese_wheel, trash_pile
    broken_bucket(c, yaw=0.0, s=1.0, tipped=False)   # 0.32 m tall, a missing stave + a bent handle
    rusty_spoon(c, yaw=0.0, s=1.0, R=None)           # 0.22 m, lying (or any rotation R; c = the bowl)
    cheese_wheel(c, yaw=0.0, s=1.0, bite=True)       # 0.44 m wide, a wedge missing
    trash_pile(c, yaw=0.0, s=1.0)                    # the three together + a couple of loose planks"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
WOOD = (120, 84, 50); WOOD_D = (92, 62, 36); HOOP = (86, 80, 74); RUST = (150, 82, 42); RUST_D = (112, 58, 30)
CHEESE = (240, 196, 70); CHEESE_D = (220, 166, 44); CHEESE_IN = (252, 226, 130)
def broken_bucket(c, yaw=0.0, s=1.0, tipped=False):
    c = np.asarray(c, float); R = hd.Ry(yaw)
    if tipped: R = R @ hd.Rz(PI / 2 - 0.25); c = c + hd.Ry(yaw) @ np.array([0.0, 0.14 * s, 0])
    def col(i, j): return (0, 0, 0) if (i == 1 and j == 3) else (WOOD if j % 2 else WOOD_D)
    Q = hd.lathe(c, R, [(0.0, 0.0), (0.13 * s, 0.0), (0.16 * s, 0.32 * s)], 10, WOOD, colfn=col, cap1=False)
    Q = [q for q in Q if tuple(q['col']) != (0, 0, 0)]                                    # one stave missing: you see inside
    tag(Q, 'wood')
    Q += tag(hd.lathe(c + R @ np.array([0, 0.22 * s, 0]), R, [(0.155 * s, 0.0), (0.155 * s, 0.03 * s)], 10, HOOP, cap0=False, cap1=False), 'metal')
    a = c + R @ np.array([-0.16 * s, 0.3 * s, 0]); b = c + R @ np.array([0.05 * s, 0.48 * s, 0.05 * s])
    Q += tag(hd.limb(tuple(a), tuple(b), 0.008 * s, 0.008 * s, HOOP, n=4, m=1), 'metal')                    # the bent handle (one side snapped)
    return Q
def rusty_spoon(c, yaw=0.0, s=1.0, R=None):
    c = np.asarray(c, float); R = hd.Ry(yaw) if R is None else np.asarray(R, float)
    Q = hd.ellip(c + R @ np.array([0, 0.012 * s, 0]), R, (0.03 * s, 0.012 * s, 0.045 * s), 8, 3, RUST)
    Q += hd.limb(tuple(c + R @ np.array([0, 0.016 * s, 0.04 * s])), tuple(c + R @ np.array([0, 0.03 * s, 0.2 * s])), 0.008 * s, 0.011 * s, RUST_D, n=5, m=2)
    return tag(Q, 'metal')
def cheese_wheel(c, yaw=0.0, s=1.0, bite=True):
    c = np.asarray(c, float); R = hd.Ry(yaw); n = 14; Q = []
    cut = range(0, 2) if bite else ()
    prof = [(0.0, 0.0), (0.2 * s, 0.0), (0.22 * s, 0.07 * s), (0.2 * s, 0.14 * s), (0.0, 0.14 * s)]
    full = hd.lathe(c, R, prof, n, CHEESE, colfn=lambda i, j: CHEESE_D if i in (1, 2) else CHEESE)
    # drop the faces of the bitten wedge (angles 0..2/n of the turn), close it with two light inner faces
    for f in full:
        P = np.asarray(f['p']); ctr = R.T @ (P.mean(0) - c); a = math.atan2(ctr[2], ctr[0]) % (2 * PI)
        if bite and a < 2 * PI * 2 / n and math.hypot(ctr[0], ctr[2]) > 0.02 * s: continue
        Q.append(f)
    if bite:
        for a in (0.0, 2 * PI * 2 / n):
            d = R @ np.array([math.cos(a), 0, math.sin(a)])
            f = hd.face([c, c + d * 0.21 * s, c + d * 0.21 * s + np.array([0, 0.14 * s, 0]), c + np.array([0, 0.14 * s, 0])], CHEESE_IN, closed=False)
            if f: Q.append(f)
    return tag(Q, None)
def trash_pile(c, yaw=0.0, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s)
    Q = cheese_wheel(L((-0.28, 0.0, 0.05)), yaw + 0.6, s)
    Q += broken_bucket(L((0.3, 0.0, -0.05)), yaw - 0.3, s, tipped=True)
    Q += rusty_spoon(L((0.05, 0.0, 0.3)), yaw + 1.1, s)
    for k, (x, z, a) in enumerate(((-0.05, -0.32, 0.3), (0.42, 0.28, -0.9))):
        Q += tag(hd.bx(L((x, 0.02, z)), R @ hd.Ry(a), (0.26 * s, 0.018 * s, 0.05 * s), WOOD_D if k else WOOD), 'wood')
    return Q
