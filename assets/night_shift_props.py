"""Small hand props for Dungeon Night Shift (Insert Disc 2, 10 Dec 2026): broom, hammer (Loading Tips), cheese wheel, whistle,
flashlight, wooden crate planks. Each returns zraster faces with material tags."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
import loading_tips as LT
PI = math.pi
def broom(grip, d, up=(0, 0, 1.0), L=1.25):
    """grip = the upper hand; d = along the handle towards the bristles"""
    g = np.asarray(grip, float); d = hd.nz(d); up = hd.nz(np.asarray(up, float) - d * float(np.dot(up, d))); sd = np.cross(d, up)
    Q = tag(hd.limb(tuple(g - d * 0.25), tuple(g + d * L), 0.016, 0.016, (150, 108, 64), n=6, m=1), 'wood')
    e = g + d * L; R = np.column_stack([sd, d, up])
    Q += tag(hd.bx(e + d * 0.03, R, (0.13, 0.035, 0.04), (120, 80, 50)), 'wood')
    Q += tag(hd.bx(e + d * 0.14, R, (0.16, 0.08, 0.035), (214, 180, 100)), 'canvas')
    return Q
def hammer(grip, d, up=(0, 0, -1.0)):
    Q, head = LT.hammer(grip, d, np.asarray(up, float)); tag(Q[:len(Q) // 2], 'wood'); tag(Q[len(Q) // 2:], 'metal'); return Q, head
def cheese_wheel(c, R=None, s=1.0, bite=0.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    Q = hd.lathe(c - R @ np.array([0, 0.06 * s, 0]), R, [(0.0, 0.0), (0.2 * s, 0.0), (0.22 * s, 0.06 * s), (0.2 * s, 0.12 * s), (0.0, 0.12 * s)], 12, (240, 196, 60),
                 colfn=lambda i, j: (226, 170, 40) if i in (1, 2) else (250, 214, 90))
    if bite > 0:                                                            # a dark wedge where it has been bitten
        Q += hd.bx(c + R @ np.array([0.14 * s, 0.0, 0.0]), R, (0.07 * s * bite, 0.062 * s, 0.05 * s), (250, 230, 150))
    tag(Q, None); return Q
def whistle(c, R=None):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    Q = hd.bx(c, R, (0.025, 0.02, 0.04), (230, 200, 60)); Q += hd.limb(tuple(c + R @ np.array([0, 0, 0.04])), tuple(c + R @ np.array([0, 0, 0.08])), 0.012, 0.012, (230, 200, 60), n=6, m=1)
    return tag(Q, 'metal')
def flashlight(grip, d):
    g = np.asarray(grip, float); d = hd.nz(d)
    Q = tag(hd.limb(tuple(g - d * 0.08), tuple(g + d * 0.07), 0.022, 0.022, (60, 62, 70), n=8, m=1), 'metal')
    Q += tag(hd.limb(tuple(g + d * 0.07), tuple(g + d * 0.12), 0.03, 0.034, (80, 82, 92), n=8, m=1), 'metal')
    Q += hd.ellip(tuple(g + d * 0.123), np.column_stack([hd.frame_for(d, (0, 1, 0))[0], d, hd.frame_for(d, (0, 1, 0))[1]]), (0.03, 0.004, 0.03), 8, 2, (255, 250, 200))
    for q in Q[-16:]: q['emit'] = True
    return Q
def plank(c, R, L=0.95, col=(150, 102, 60)):
    return tag(hd.bx(c, R, (L / 2, 0.045, 0.02), col), 'wood')
