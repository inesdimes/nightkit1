"""BIG RED BUTTON - the console button that sets the hero to 1 HP and starts the BEEP (Insert Disc 2, 10 Dec 2026;
scenes/hud_control_room). Yellow/black hazard base, glowing red dome, a plate: 1 HP BEEP.
    from assets.big_red_button import big_red_button, plate_corners, decal, LABEL, TOP_H
    big_red_button(c, yaw=0.0, press=0.0, t=0.0, s=1.0)   # c = the point on the desk top; press 0..1 pushes the dome down; plate on local +z
    decal(c, yaw, s)                                      # the plate text (2D decal)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
LABEL = ('1 HP', 'BEEP')
HAZ_Y = (236, 190, 30); HAZ_K = (30, 28, 26); RED = (230, 36, 30); RED_D = (150, 20, 18); RIM = (90, 92, 98); PLATE = (210, 210, 200)
TOP_H = 0.2
def big_red_button(c, yaw=0.0, press=0.0, t=0.0, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    for k in range(6):                                                                    # hazard stripes round the base (alternating panels)
        a0 = 2 * PI * k / 6; d0 = R @ np.array([math.sin(a0), 0, math.cos(a0)])
        Q += hd.bx(L((0, 0.05, 0)) + d0 * 0.17 * s, R @ hd.Ry(a0), (0.1 * s, 0.05 * s, 0.03 * s), HAZ_Y if k % 2 else HAZ_K)
    Q += hd.bx(L((0, 0.05, 0)), R, (0.16 * s, 0.05 * s, 0.16 * s), HAZ_K)
    Q += tag(hd.lathe(L((0, 0.1, 0)), R, [(0.15 * s, 0.0), (0.15 * s, 0.03 * s), (0.13 * s, 0.04 * s)], 12, RIM, cap0=False), 'metal')
    y = 0.14 - 0.06 * min(1.0, max(0.0, press)); glow = 0.75 + 0.25 * math.sin(t * 4.0)
    dome = hd.ellip(L((0, y, 0)), R, (0.11 * s, 0.07 * s, 0.11 * s), 10, 3, RED, colfn=lambda i, j, cl: RED if i < 2 else RED_D, v1=PI * 0.5)
    for f in dome:
        f['col'] = tuple(int(v * glow + 40 * (1 - glow)) for v in f['col']); f['emit'] = True
    Q += dome
    Q += tag(hd.bx(L((0, 0.05, 0.215)), R @ hd.Rx(-0.35), (0.13 * s, 0.045 * s, 0.006 * s), PLATE), 'metal')
    return Q
def plate_corners(c, yaw=0.0, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw) @ hd.Rx(-0.35); m = c + hd.Ry(yaw) @ (np.array([0, 0.05, 0.215]) * s) + R @ np.array([0, 0, 0.008 * s])
    up = R @ np.array([0, 1.0, 0]); r = R @ np.array([1.0, 0, 0]); w, h = 0.12 * s, 0.04 * s
    return [m + r * w + up * h, m - r * w + up * h, m - r * w - up * h, m + r * w - up * h]   # r = local +x = the reader's left
def decal(c, yaw=0.0, s=1.0):
    from scenes.kit import Decal
    return Decal(plate_corners(c, yaw, s), [('1 HP BEEP', (30, 28, 26), 2, 8)], (116, 30), bg=(214, 214, 204))
def light(c, t, s=1.0):
    return [(tuple(np.asarray(c, float) + np.array([0, 0.35 * s, 0])), (255, 50, 40), 0.9 * (0.75 + 0.25 * math.sin(t * 4.0)))]
