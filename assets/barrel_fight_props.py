"""BARREL FIGHT PROPS (Insert Disc 2, 26 Dec 2026; barrel_fight): a barrel that bursts into staves / hoops / apples and stays on the floor,
a loose apple, the snapped sword (hilt stump + flying blade), the giant splinter, and the shopkeeper's secret wall: a red curtain on a brass rail,
a rack of identical swords, the plan board, the price board and the CUSTOMER OF THE YEAR frame.
    from assets.barrel_fight_props import *
    burst(t, t0, c, dirs=[(a0, a1), ...], rmax=1.0, seed=0, apples=0)   # everything lands inside the allowed directions (a: 0 = +z, pi/2 = +x)
    apple(p, s=1.0, R=None)   blade_piece(p, d, up)   stump(g, d, up)   splinter(p, d)
    curtain(c, w, h, u)       sword_rack(c, w, n)     board(c, w, h)    portrait_frame(c, w, h)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from assets.wooden_barrel import STAVE, STAVE_D, STAVE_L, HOOP, LID, H, RAD
PI = math.pi
V = np.array
RED = (206, 38, 34); RED_D = (164, 26, 28); STEM = (86, 58, 30); LEAF = (84, 150, 60)
STEEL = (206, 214, 226); GOLD = (226, 178, 78); CLOTH = (150, 26, 38); CLOTH_D = (112, 16, 30)
def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _nz(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)

def apple(p, s=1.0, R=None):
    R = np.eye(3) if R is None else R; r = 0.058 * s; p = np.asarray(p, float)
    Q = hd.ellip(tuple(p), R, (r, r * 0.92, r), 8, 5, RED, colfn=lambda i, j, c: RED if (i + j) % 3 else RED_D)
    Q += hd.limb(tuple(p + R @ V([0, r * 0.8, 0])), tuple(p + R @ V([r * 0.15, r * 1.35, 0])), 0.007 * s, 0.005 * s, STEM, n=4, m=1)
    Q += hd.bx(tuple(p + R @ V([r * 0.45, r * 1.2, 0])), R @ hd.Rz(0.5), (0.02 * s, 0.003, 0.011 * s), LEAF)
    return [q for q in Q if q]
def _angle(dirs, u):
    """u in 0..1 spread over the allowed direction ranges"""
    L = [b - a for a, b in dirs]; x = u * sum(L)
    for (a, b), l in zip(dirs, L):
        if x <= l: return a + x
        x -= l
    return dirs[-1][1]
def _fly(a, b, u, up):
    p = a + (b - a) * u; p[1] = a[1] + (b[1] - a[1]) * u + up * 4 * u * (1 - u); return p
def burst(t, t0, c, dirs, rmax=1.0, seed=0, apples=0, s=1.0):
    """parabolas from the barrel to fixed landing points, then the pieces lie still (nothing lands outside `dirs`)"""
    if t < t0: return []
    c = np.asarray(c, float); Q = []
    for i in range(12):                                                                     # staves (some split in two)
        a = _angle(dirs, (i + 0.5 * _h(i, seed)) / 12); r1 = rmax * (0.45 + 0.55 * _h(i, seed + 1)); tf = 0.42 + 0.3 * _h(i, seed + 2)
        half = 0.42 if i % 3 else 0.2; A = c + V([0.25 * math.sin(a), 0.45, 0.25 * math.cos(a)]); B = c + V([r1 * math.sin(a), 0.016 + 0.014 * (i % 3) - c[1], r1 * math.cos(a)])
        u = min(1.0, (t - t0) / tf); p = _fly(A, B, u, 0.35 + 0.5 * _h(i, seed + 3)); ya = a + 2.6 * _h(i, seed + 4)
        R = hd.Ry(ya + (1 - u) * 5) @ hd.Rx(PI / 2 + (1 - u) * (6 + 5 * _h(i, seed + 5)))
        Q += tag(hd.bx(tuple(p), R, (0.052 * s, half * s, 0.012 * s), (STAVE, STAVE_D, STAVE_L)[i % 3]), 'wood')
    for i in range(2):                                                                      # hoops roll out and fall flat
        a = _angle(dirs, 0.25 + 0.5 * i); r1 = rmax * (0.62 + 0.2 * i); u = min(1.0, (t - t0) / (0.6 + 0.15 * i))
        p = _fly(c + V([0, 0.5, 0]), c + V([r1 * math.sin(a), 0.05 - c[1], r1 * math.cos(a)]), u, 0.4); R = hd.Ry(a) @ hd.Rx((1 - u) * 7)
        Q += tag(hd.lathe(p, R, [(RAD * s, -0.02), (RAD * s, 0.02)], 12, HOOP, cap0=False, cap1=False), 'metal')
    a = _angle(dirs, 0.5); u = min(1.0, (t - t0) / 0.7); p = _fly(c + V([0, H, 0]), c + V([0.4 * rmax * math.sin(a), 0.06 - c[1], 0.4 * rmax * math.cos(a)]), u, 0.9)
    Q += tag(hd.bx(tuple(p), hd.Ry(a + 0.4) @ hd.Rx((1 - u) * 9), (0.2 * s, 0.014, 0.12 * s), LID), 'wood')
    for i in range(apples):
        a = _angle(dirs, (i + _h(i, seed + 7)) / max(1, apples)); r1 = rmax * (0.5 + 0.6 * _h(i, seed + 8)); tf = 0.45 + 0.35 * _h(i, seed + 9); u = min(1.0, (t - t0) / tf)
        A = c + V([0, 0.3 + 0.5 * _h(i, seed + 10), 0]); B = c + V([r1 * math.sin(a), 0.055 - c[1], r1 * math.cos(a)])
        Q += apple(_fly(A, B, u, 0.5 + 0.4 * _h(i, seed + 11)), 1.0, hd.Ry(a) @ hd.Rx((1 - u) * 8 + i))
    return [q for q in Q if q]

def blade_piece(p, d, up=(0, 0, 1), L=0.56):
    """the snapped-off end of the sword; p = broken end, d = towards the tip"""
    d = _nz(d); up = np.asarray(up, float); up = _nz(up - d * float(up @ d)); sd = np.cross(d, up); p = np.asarray(p, float); R = np.column_stack([sd, d, up])
    Q = hd.bx(tuple(p + d * (L - 0.08) / 2), R, (0.03, (L - 0.08) / 2, 0.007), STEEL)
    Q += hd.bx(tuple(p + d * (L - 0.05)), R @ hd.Rz(PI / 4), (0.021, 0.021, 0.006), STEEL)
    Q += hd.bx(tuple(p + sd * 0.012), R @ hd.Rz(0.6), (0.02, 0.022, 0.0068), STEEL)            # jagged break
    return tag([q for q in Q if q], 'metal')
def stump(g, d, up):
    """hilt + a hand's width of jagged blade"""
    d = _nz(d); up = np.asarray(up, float); up = _nz(up - d * float(up @ d)); sd = np.cross(d, up); g = np.asarray(g, float); R = np.column_stack([sd, d, up])
    Q = hd.limb(tuple(g - d * 0.07), tuple(g + d * 0.05), 0.016, 0.016, (80, 50, 34), n=6, m=1, ref=up)
    Q += hd.ellip(tuple(g - d * 0.085), R, (0.022, 0.022, 0.022), 6, 4, (170, 140, 80)); Q += hd.bx(tuple(g + d * 0.05), R, (0.085, 0.013, 0.017), (170, 140, 80))
    Q += hd.bx(tuple(g + d * 0.12), R, (0.03, 0.07, 0.007), STEEL); Q += hd.bx(tuple(g + d * 0.19 + sd * 0.012), R @ hd.Rz(0.7), (0.016, 0.026, 0.0068), STEEL)
    return tag([q for q in Q if q], 'metal')
def splinter(p, d):
    d = _nz(d); p = np.asarray(p, float)
    return tag([q for q in hd.limb(tuple(p - d * 0.06), tuple(p + d * 0.2), 0.02, 0.003, STAVE_L, n=5, m=1) if q], 'wood')
def coin(p, n, r=0.07):
    n = _nz(n); ref = V([0, 1.0, 0]) if abs(n[1]) < 0.9 else V([1.0, 0, 0]); x = _nz(np.cross(ref, n)); R = np.column_stack([x, np.cross(n, x), n])
    return [q for q in hd.ellip(tuple(p), R, (r, r, r * 0.2), 10, 4, (252, 208, 74), colfn=lambda i, j, c: (190, 130, 30) if abs(c[2]) < 0.05 * r else (252, 208, 74)) if q]

def curtain(c, w, h, u, t=0.0):
    """two red halves on a brass rail, u 0 shut .. 1 bunched at both ends; c = floor-level centre, faces -z"""
    c = np.asarray(c, float); Q = tag(hd.limb(tuple(c + V([-w / 2 - 0.1, h, 0])), tuple(c + V([w / 2 + 0.1, h, 0])), 0.025, 0.025, GOLD, n=6, m=1), 'metal')
    hw = w / 2 * (1 - 0.86 * u); n = 9
    for sx in (-1, 1):
        for k in range(n):
            x = sx * (w / 2 - hw * (k + 0.5) / n); z = 0.05 * (k % 2) + 0.012 * math.sin(t * 2.2 + k) * (1 - u)
            Q += tag(hd.bx(tuple(c + V([x, h / 2, z])), np.eye(3), (hw / n / 2 + 0.006, h / 2 - 0.02, 0.022), CLOTH if k % 2 else CLOTH_D), 'cloth')
    return [q for q in Q if q]
def sword_rack(c, w, n=9, y=1.78):
    """n identical swords, points down, on a dark board; c = floor-level centre of the board (faces -z)"""
    c = np.asarray(c, float); Q = tag(hd.bx(tuple(c + V([0, 1.55, 0.03])), np.eye(3), (w / 2, 1.42, 0.02), (58, 36, 26)), 'wood')
    Q += tag(hd.bx(tuple(c + V([0, y + 0.02, -0.03])), np.eye(3), (w / 2 - 0.05, 0.025, 0.04), GOLD), 'metal')
    for k in range(n):
        x = -w / 2 + w * (k + 0.5) / n; Q += tag(hd.sword(c + V([x, y + 0.1, -0.1]), V([0, -1.0, 0]), V([0, 0, -1.0]), length=0.85), 'metal')
    return [q for q in Q if q]
def board(c, w, h, face=(26, 44, 38), edge=(150, 98, 58)):
    c = np.asarray(c, float)
    return tag(hd.bx(tuple(c), np.eye(3), (w / 2 + 0.05, h / 2 + 0.05, 0.02), edge), 'wood') + tag(hd.bx(tuple(c - V([0, 0, 0.012])), np.eye(3), (w / 2, h / 2, 0.018), face), 'wood')
def portrait_frame(c, w, h):
    c = np.asarray(c, float); Q = tag(hd.bx(tuple(c), np.eye(3), (w / 2 + 0.03, h / 2 + 0.03, 0.02), (40, 24, 18)), 'wood')
    for sx in (-1, 1): Q += tag(hd.bx(tuple(c + V([sx * (w / 2 + 0.06), 0, -0.02])), np.eye(3), (0.06, h / 2 + 0.12, 0.045), GOLD), 'metal')
    for sy in (-1, 1): Q += tag(hd.bx(tuple(c + V([0, sy * (h / 2 + 0.06), -0.02])), np.eye(3), (w / 2 + 0.12, 0.06, 0.045), GOLD), 'metal')
    return Q
