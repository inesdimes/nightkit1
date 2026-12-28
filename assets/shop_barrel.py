"""SHOP BARREL + CRATE with a separate lid (Insert Disc 2, 28 Dec 2026; unpicked_loot_story): where the smashable barrels really get their loot.
    shop_barrel(c, yaw=0, s=1.0, lid=0..1 | None)   lid 0 = shut, 1 = lifted 0.7 m + tilted, None = no lid (open, dark inside)
    crate(c, yaw, s)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from assets.wooden_barrel import STAVE, STAVE_D, STAVE_L, HOOP, LID, H, RAD
PI = math.pi; V = np.array
def shop_barrel(c, yaw=0.0, s=1.0, lid=0.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); rs = RAD * s * 1.12; h = H * s
    Q = tag(hd.lathe(c, R, [(rs * 0.84, 0.0), (rs * 0.96, 0.15 * h), (rs, 0.5 * h), (rs * 0.96, 0.85 * h), (rs * 0.86, h)], 12, STAVE, colfn=lambda i, j: (STAVE, STAVE_D, STAVE_L)[j % 3], cap0=False, cap1=False), 'wood')
    for q in Q: q['wind'] = None
    for y0 in (0.08, 0.3, 0.68, 0.9): r = rs * (0.88 + 0.12 * math.sin(PI * y0)) * 1.025; Q += tag(hd.lathe(c + V((0, (y0 - 0.025) * h, 0)), R, [(r, 0.0), (r, 0.045 * s)], 12, HOOP, cap0=False, cap1=False), 'metal')
    if lid is None or lid > 0.02: Q += tag(hd.lathe(c + V((0, h * 0.8, 0)), R, [(0.0, 0.0), (rs * 0.93, 0.0)], 12, (36, 22, 16), cap0=False, cap1=False), None)
    if lid is not None: Q += tag(hd.lathe(c + V((0.25 * lid * s, h - 0.01 + 0.75 * lid * s, 0)), R @ hd.Rz(-0.5 * lid), [(0.0, 0.0), (rs * 0.9, 0.0), (rs * 0.9, 0.035 * s), (0.0, 0.035 * s)], 12, LID), 'wood')
    return Q
def crate(c, yaw=0.0, s=1.0, col=(150, 102, 60)):
    c = np.asarray(c, float); R = hd.Ry(yaw); h = 0.4 * s; m = c + V((0, h, 0)); Q = tag(hd.bx(m, R, (h, h, h), hd.shade(col, 0.82)), 'wood')
    for sx in (-1, 1):
        for sz in (-1, 1): Q += tag(hd.bx(m + R @ V((sx * h, 0, sz * h)), R, (0.05 * s, h * 1.03, 0.05 * s), col), 'wood')
        for sy in (-1, 1): Q += tag(hd.bx(m + R @ V((0, sy * h, sx * h)), R, (h, 0.05 * s, 0.04 * s), col), 'wood') + tag(hd.bx(m + R @ V((sx * h, sy * h, 0)), R, (0.04 * s, 0.05 * s, h), col), 'wood')
    return Q
