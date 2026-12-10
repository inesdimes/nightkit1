"""COFFEE MUG (BOSS SIZE) - 'PHASE 3 SURVIVOR' (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 2).
    from assets.coffee_mug_boss import mug, label_corners, LABEL
    mug(c, R=None, s=1.0, steam_t=None)    # c = bottom centre, local +z = the printed side, handle on local +x
    label_corners(c, R, s)                 # world corners (TL, TR, BR, BL) of the print, for a 2D text decal
The text is drawn as a decal by the scene (3D text is unreadable at 320x180)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
WHITE = (236, 232, 222); WHITE_D = (196, 190, 180); RED = (196, 52, 40); COFFEE = (70, 40, 24)
LABEL = ('PHASE 3', 'SURVIVOR')
HEIGHT = 0.34; RADIUS = 0.15
def mug(c, R=None, s=1.0, steam_t=None):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    prof = [(0.0, 0.0), (RADIUS * s, 0.0), (RADIUS * s, 0.03 * s), (RADIUS * 1.02 * s, HEIGHT * s)]
    Q = hd.lathe(c, R, prof, 12, WHITE, colfn=lambda i, j: RED if (i == 2 and False) else (WHITE if j % 3 else WHITE_D), cap1=False)
    Q += hd.lathe(c + R @ np.array([0, 0.27 * s, 0]), R, [(RADIUS * 1.025 * s, 0.0), (RADIUS * 1.025 * s, 0.03 * s)], 12, RED, cap0=False, cap1=False)
    Q += hd.ellip(c + R @ np.array([0, HEIGHT * s - 0.03 * s, 0]), R, (RADIUS * 0.95 * s, 0.006, RADIUS * 0.95 * s), 10, 2, COFFEE)
    a = c + R @ np.array([RADIUS * s, 0.27 * s, 0]); b = c + R @ np.array([RADIUS * s, 0.08 * s, 0]); m = c + R @ np.array([RADIUS * s + 0.1 * s, 0.175 * s, 0])
    Q += hd.limb(tuple(a), tuple(a + (m - a) * 0.7 + R @ np.array([0, 0.03 * s, 0])), 0.028 * s, 0.028 * s, WHITE, n=6, m=1)
    Q += hd.limb(tuple(a + (m - a) * 0.7 + R @ np.array([0, 0.03 * s, 0])), tuple(b + (m - b) * 0.7 - R @ np.array([0, 0.03 * s, 0])), 0.028 * s, 0.028 * s, WHITE, n=6, m=1)
    Q += hd.limb(tuple(b + (m - b) * 0.7 - R @ np.array([0, 0.03 * s, 0])), tuple(b), 0.028 * s, 0.028 * s, WHITE, n=6, m=1)
    tag(Q, None)
    if steam_t is not None:
        from assets.wall_chicken import steam
        Q += steam(steam_t, c + R @ np.array([0, HEIGHT * s - 0.05, 0]), k=0.8 * s)
    return Q
def label_corners(c, R, s=1.0):
    c = np.asarray(c, float); R = np.asarray(R, float); n = R @ np.array([0, 0, 1.0]); up = R @ np.array([0, 1.0, 0])
    p = c + R @ np.array([0, 0.155 * s, RADIUS * 1.03 * s]); from math import sqrt
    rt = np.cross(n, up); w, h = 0.2 * s, 0.13 * s
    return [p - rt * w / 2 + up * h / 2, p + rt * w / 2 + up * h / 2, p + rt * w / 2 - up * h / 2, p - rt * w / 2 - up * h / 2]
