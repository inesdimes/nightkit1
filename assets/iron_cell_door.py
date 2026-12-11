"""IRON CELL DOOR + BAR WALL - prison bars (Insert Disc 2, 10 Dec 2026; scenes/dungeon_prison).
    from assets.iron_cell_door import iron_cell_door, bar_wall, lock_point
    iron_cell_door(c, yaw=0.0, u=0.0, w=1.1, h=2.2)   # c = floor point of the HINGE side; the door spans local +x; faces local +z
                                                      # u = 0 shut .. 1 swung open 100 deg (towards local +z)
    bar_wall(p0, p1, h=2.6, step=0.2)                 # a straight run of bars between two floor points (cell fronts)
    lock_point(c, yaw, u, w)                          # world point of the lock box (a lockpick target)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
IRON = (72, 76, 80); IRON_D = (48, 50, 54); RUST = (98, 70, 56); LOCK = (90, 84, 70)
def _door_R(yaw, u): return hd.Ry(yaw - u * 1.75)
def iron_cell_door(c, yaw=0.0, u=0.0, w=1.1, h=2.2):
    c = np.asarray(c, float); R = _door_R(yaw, u); L = lambda p: c + R @ np.asarray(p, float); Q = []
    for x in (0.03, w - 0.03):                                                          # the frame stiles
        Q += hd.bx(L((x, h / 2, 0)), R, (0.035, h / 2, 0.035), IRON_D)
    for y in (0.08, h * 0.52, h - 0.06):                                                # three flat cross bars
        Q += hd.bx(L((w / 2, y, 0)), R, (w / 2, 0.035, 0.03), IRON_D)
    n = 5
    for k in range(n):                                                                  # the round bars
        x = 0.03 + (w - 0.06) * (k + 1) / (n + 1)
        Q += hd.limb(tuple(L((x, 0.05, 0))), tuple(L((x, h - 0.04, 0))), 0.022, 0.022, IRON if k % 2 else RUST, n=6, m=1)
    Q += hd.bx(L((w - 0.12, h * 0.52, 0.0)), R, (0.09, 0.12, 0.06), LOCK)                # the lock box
    Q += hd.bx(L((w - 0.12, h * 0.5, 0.062)), R, (0.012, 0.03, 0.004), (20, 18, 16))      # keyhole
    for y in (0.3, h - 0.35):                                                           # hinge knuckles
        Q += hd.limb(tuple(L((0.0, y - 0.07, 0))), tuple(L((0.0, y + 0.07, 0))), 0.04, 0.04, IRON_D, n=6, m=1)
    return tag(Q, 'metal')
def lock_point(c, yaw=0.0, u=0.0, w=1.1, h=2.2):
    return np.asarray(c, float) + _door_R(yaw, u) @ np.array([w - 0.12, h * 0.5, 0.07])
def bar_wall(p0, p1, h=2.6, step=0.2, top=True):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); n = max(1, int(L / step)); Q = []
    for k in range(n + 1):
        p = p0 + d * k / n; Q += hd.limb(tuple(p), tuple(p + np.array([0, h, 0])), 0.024, 0.024, IRON if k % 3 else RUST, n=6, m=1)
    yaw = math.atan2(d[0], d[2]); R = hd.Ry(yaw - PI / 2)
    for y in ((0.1, h * 0.55, h - 0.05) if top else (0.1, h * 0.55)):
        Q += hd.bx(p0 + d / 2 + np.array([0, y, 0]), R, (L / 2, 0.035, 0.035), IRON_D)
    return tag(Q, 'metal')
