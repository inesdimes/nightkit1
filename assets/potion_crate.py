"""POTION CRATE - 'NEVER USED (x99)': an open wooden crate full of glowing elixirs (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 3,
an easter egg to Potion Hoarder: the same assets/mega_elixir bottles).
    from assets.potion_crate import potion_crate, label_corners
    potion_crate(c, yaw=0.0, t=0.0)      # c = floor centre; ~1.0 x 0.6 x 0.55 m; bottles glow (pulse with t)
    label_corners(c, yaw)                # world corners of the stencil on the front (+z) side, for a 2D text decal"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from assets.mega_elixir import mega_elixir, rot as erot
PI = math.pi
WOOD = ((150, 102, 60), (128, 86, 50), (168, 118, 72)); DARK = (60, 40, 26)
def _hs(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def potion_crate(c, yaw=0.0, t=0.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ np.asarray(p, float); Q = []
    Q += hd.bx(L((0, 0.03, 0)), R, (0.5, 0.03, 0.3), WOOD[0])
    for i in range(3):
        y = 0.1 + 0.16 * i
        for sd in (-1, 1):
            Q += hd.bx(L((0, y, sd * 0.29)), R, (0.5, 0.07, 0.02), WOOD[(i + (sd > 0)) % 3])
            Q += hd.bx(L((sd * 0.49, y, 0)), R, (0.02, 0.07, 0.29), WOOD[(i + 1) % 3])
    for x in (-0.47, 0.47):
        for z in (-0.27, 0.27): Q += hd.bx(L((x, 0.27, z)), R, (0.035, 0.27, 0.035), WOOD[2])
    Q += hd.bx(L((0, 0.42, 0)), R, (0.46, 0.01, 0.26), DARK)                          # the straw bed under the bottles
    tag(Q, 'wood')
    i = 0
    for row in range(3):
        for col in range(6):
            x = -0.38 + col * 0.152 + 0.02 * (_hs(i, 1) - 0.5); z = -0.17 + row * 0.17 + 0.02 * (_hs(i, 2) - 0.5)
            Q += mega_elixir(L((x, 0.56 + 0.015 * _hs(i, 3), z)), R @ erot(_hs(i, 4) * 2 * PI, 0.18 * (_hs(i, 5) - 0.5), 0.0), 0.95, glow=0.85 + 0.15 * math.sin(t * 2.5 + i))
            i += 1
    for j in range(5):                                                               # a few lie on top (the pile is overflowing)
        x = -0.3 + 0.15 * j; Q += mega_elixir(L((x, 0.68, -0.02 + 0.08 * (j % 2))), R @ erot(0.4 + j, PI / 2, j * 1.3), 0.95, glow=0.9)
    return Q
def label_corners(c, yaw=0.0, w=0.84, h=0.26):
    c = np.asarray(c, float); R = hd.Ry(yaw); n = R @ np.array([0, 0, 1.0]); up = np.array([0, 1.0, 0]); rt = np.cross(n, up)
    p = c + R @ np.array([0, 0.27, 0.315])
    return [p - rt * w / 2 + up * h / 2, p + rt * w / 2 + up * h / 2, p + rt * w / 2 - up * h / 2, p - rt * w / 2 - up * h / 2]
