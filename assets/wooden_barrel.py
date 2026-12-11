"""WOODEN BARREL - bulging stave barrel with iron hoops, optional brass tap (Insert Disc 2, 10 Dec 2026; scenes/tavern_inn).
    from assets.wooden_barrel import wooden_barrel
    wooden_barrel(c, yaw=0.0, s=1.0, tap=False, lying=False)   # c = floor centre; 0.9 m tall, 0.32 m radius (lying: along local x)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
STAVE = (132, 84, 46); STAVE_D = (108, 66, 36); STAVE_L = (150, 98, 56); HOOP = (70, 66, 64); LID = (96, 60, 34); BRASS = (206, 160, 70)
H, RAD = 0.9, 0.32
def wooden_barrel(c, yaw=0.0, s=1.0, tap=False, lying=False):
    c = np.asarray(c, float); R = hd.Ry(yaw)
    if lying: R = R @ hd.Rz(PI / 2); c = c + hd.Ry(yaw) @ np.array([H / 2 * s, RAD * s, 0])
    prof = [(RAD * 0.84 * s, 0.0), (RAD * 0.95 * s, 0.15 * H * s), (RAD * s, 0.5 * H * s), (RAD * 0.95 * s, 0.85 * H * s), (RAD * 0.84 * s, H * s)]
    Q = tag(hd.lathe(c, R, prof, 12, STAVE, colfn=lambda i, j: (STAVE, STAVE_D, STAVE_L)[j % 3], cap0=False, cap1=False), 'wood')
    for y0 in (0.08, 0.3, 0.66, 0.88):                                                    # four hoops sit on the bulge
        r = RAD * s * (0.88 + 0.12 * math.sin(PI * y0)) * 1.025
        Q += tag(hd.lathe(c + R @ np.array([0, (y0 - 0.025) * H * s, 0]), R, [(r, 0.0), (r, 0.045 * s)], 12, HOOP, cap0=False, cap1=False), 'metal')
    for y, rr in ((0.0, RAD * 0.84), (H, RAD * 0.84)):
        Q += tag(hd.lathe(c + R @ np.array([0, y * s - 0.01 * s, 0]), R, [(0.0, 0.0), (rr * 0.98 * s, 0.0), (rr * 0.98 * s, 0.02 * s), (0.0, 0.02 * s)], 12, LID), 'wood')
    if tap:
        a = c + R @ np.array([0, 0.22 * H * s, RAD * 0.95 * s])
        Q += tag(hd.limb(tuple(a), tuple(a + R @ np.array([0, 0, 0.1 * s])), 0.02 * s, 0.018 * s, BRASS, n=6, m=1), 'metal')
        Q += tag(hd.limb(tuple(a + R @ np.array([0, 0, 0.09 * s])), tuple(a + R @ np.array([0, -0.06 * s, 0.1 * s])), 0.014 * s, 0.012 * s, BRASS, n=6, m=1), 'metal')
    return Q
