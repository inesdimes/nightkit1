"""ALE MUG - wooden tankard with iron hoops and a foam head (Insert Disc 2, 10 Dec 2026; scenes/tavern_inn).
Hand-sized: 0.17 m tall, 0.07 m radius (fits the HD figure's grip; for a hand use grip_point()).
    from assets.ale_mug import ale_mug, grip_point
    ale_mug(c, yaw=0.0, s=1.0, foam=1.0, R=None)   # c = bottom centre; handle on local +x; foam 0 = empty (drunk)
    grip_point(c, yaw=0.0, s=1.0)                    # world point of the handle middle"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
STAVE = (138, 88, 48); STAVE_D = (112, 70, 38); HOOP = (78, 74, 72); FOAM = (244, 236, 210); FOAM_D = (222, 208, 172); ALE = (196, 128, 40)
H, RAD = 0.17, 0.07
def ale_mug(c, yaw=0.0, s=1.0, foam=1.0, R=None):
    c = np.asarray(c, float); R = hd.Ry(yaw) if R is None else np.asarray(R, float)
    prof = [(0.0, 0.0), (RAD * s, 0.0), (RAD * 1.06 * s, H * 0.5 * s), (RAD * 1.02 * s, H * s)]
    Q = tag(hd.lathe(c, R, prof, 10, STAVE, colfn=lambda i, j: STAVE if j % 2 else STAVE_D, cap1=False), 'wood')
    for y in (0.03, 0.14):                                                             # two iron hoops
        Q += tag(hd.lathe(c + R @ np.array([0, y * s, 0]), R, [(RAD * 1.09 * s, 0.0), (RAD * 1.09 * s, 0.016 * s)], 10, HOOP, cap0=False, cap1=False), 'metal')
    if foam > 0.01:
        top = c + R @ np.array([0, H * s - 0.01 * s, 0])
        Q += tag(hd.ellip(top + R @ np.array([0, 0.012 * s * foam, 0]), R, (RAD * 1.08 * s, 0.03 * s * foam, RAD * 1.08 * s), 10, 3, FOAM,
                          colfn=lambda i, j, cl: FOAM if (i + j) % 3 else FOAM_D, v1=PI * 0.55), None)
    else:
        Q += tag(hd.ellip(c + R @ np.array([0, 0.03 * s, 0]), R, (RAD * 0.95 * s, 0.004, RAD * 0.95 * s), 8, 2, ALE), None)
    a = c + R @ np.array([RAD * s, 0.14 * s, 0]); b = c + R @ np.array([RAD * s, 0.045 * s, 0]); o = R @ np.array([0.055 * s, 0, 0])
    for p, q_ in ((a, a + o), (a + o, b + o), (b + o, b)):
        Q += tag(hd.limb(tuple(p), tuple(q_), 0.013 * s, 0.013 * s, STAVE_D, n=5, m=1), 'wood')
    return Q
def grip_point(c, yaw=0.0, s=1.0):
    return np.asarray(c, float) + hd.Ry(yaw) @ np.array([(RAD + 0.055) * s, 0.095 * s, 0])
