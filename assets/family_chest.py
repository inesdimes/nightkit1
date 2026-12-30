"""FAMILY CHEST - a villager's small wooden savings chest with a hinged lid and countable gold coins (Insert Disc 2, 30 Dec 2026; npc_house_robbery).
    from assets.family_chest import chest, coin, coin_spots, HW, HD, HB, lip
    chest(c, lid=0..1, n=12)      # c = floor point under its centre, the front faces -z; lid 1 = wide open (hinge at the back); n = coins left inside
    coin(p, R, r)                 # one gold coin (axis = R's y)
    coin_spots(c)                 # the 12 resting places (world) on the cloth inside, in the order they are taken
    lip(c, lid)                   # world point in the middle of the lid's front lip (what a boot kicks up)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
WOOD = (150, 112, 82); WOOD_D = (118, 86, 64); WOOD_IN = (84, 62, 50); BAND = (104, 116, 138); BAND_L = (150, 164, 186); GOLD = (252, 206, 66); CLOTH = (120, 70, 90)
HW, HD, HB, HL = 0.40, 0.25, 0.42, 0.15; T = 0.03; BED_Y = 0.25                # half width, half depth, body height, lid height, wall, cloth height
def coin(p, R=None, r=0.042):
    p = np.asarray(p, float); a = (np.eye(3) if R is None else R) @ np.array([0, 1.0, 0]); return [dict(q, mat='metal') for q in hd.limb(p - a * 0.007, p + a * 0.007, r, r, GOLD, n=9, m=1)]
def _b(x0, x1, y0, y1, z0, z1, col, c, mat='wood', R=None, piv=None):
    m = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); h = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    if R is None: return tag(hd.bx(c + m, np.eye(3), h, col), mat)
    return tag(hd.bx(c + piv + R @ (m - piv), R, h, col), mat)
def coin_spots(c):
    c = np.asarray(c, float); S = []
    for k in range(12): i, j = k % 4, k // 4; S.append(c + np.array([-0.24 + 0.16 * i + 0.03 * (j % 2), BED_Y + 0.022 + 0.012 * ((i + j) % 2), -0.13 + 0.12 * j]))
    return [S[k] for k in (9, 4, 6, 1, 11, 3, 8, 0, 5, 10, 2, 7)]
def chest(c, lid=0.0, n=12):
    c = np.asarray(c, float); Q = []
    for x0, x1, z0, z1 in ((-HW, HW, -HD, -HD + T), (-HW, HW, HD - T, HD), (-HW, -HW + T, -HD + T, HD - T), (HW - T, HW, -HD + T, HD - T)):
        for k in range(3): Q += _b(x0, x1, 0.03 + k * 0.13, 0.03 + (k + 1) * 0.13 - 0.006, z0, z1, WOOD if k % 2 else WOOD_D, c)
    Q += _b(-HW + T, HW - T, 0.03, BED_Y, -HD + T, HD - T, CLOTH, c, 'cloth')
    for x in (-HW - 0.008, HW - 0.052):                                       # iron corner bands
        Q += _b(x, x + 0.06, 0.0, HB, -HD - 0.01, -HD, BAND, c, 'metal'); Q += _b(x, x + 0.06, 0.0, HB, HD, HD + 0.01, BAND, c, 'metal')
    Q += _b(-0.05, 0.05, HB - 0.13, HB - 0.02, -HD - 0.018, -HD, BAND_L, c, 'metal') + _b(-0.012, 0.012, HB - 0.10, HB - 0.05, -HD - 0.022, -HD - 0.018, (30, 34, 46), c, 'metal')
    piv = np.array([0, HB, HD]); R = hd.Rx(1.85 * lid)                          # the lid turns about its back edge
    for z0, z1, h in ((-HD, -HD + 0.17, HL * 0.72), (-HD + 0.17, HD - 0.17, HL), (HD - 0.17, HD, HL * 0.72)): Q += _b(-HW, HW, HB + 0.03, HB + h, z0, z1, WOOD, c, 'wood', R, piv)
    Q += _b(-HW, HW, HB, HB + 0.035, -HD - 0.012, HD, WOOD_D, c, 'wood', R, piv) + _b(-HW + 0.03, HW - 0.03, HB - 0.004, HB, -HD + 0.03, HD - 0.03, WOOD_IN, c, 'wood', R, piv)
    for x in (-HW - 0.008, HW - 0.052): Q += _b(x, x + 0.06, HB, HB + HL * 0.72 + 0.012, -HD - 0.02, -HD + 0.17, BAND, c, 'metal', R, piv) + _b(x, x + 0.06, HB, HB + HL + 0.012, -HD + 0.16, HD - 0.16, BAND, c, 'metal', R, piv)
    for k, p in enumerate(coin_spots(c)):
        if k >= 12 - n: Q += coin(p, hd.Rx(0.12 * math.sin(k * 2.0)) @ hd.Rz(0.12 * math.cos(k * 1.7)))
    return Q
def lip(c, lid=0.0):
    piv = np.array([0, HB, HD]); return np.asarray(c, float) + piv + hd.Rx(1.85 * lid) @ (np.array([-0.18, HB + 0.02, -HD - 0.012]) - piv)
