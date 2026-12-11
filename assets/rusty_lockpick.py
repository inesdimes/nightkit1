"""RUSTY LOCKPICK - a bent iron pick with a ring handle (Insert Disc 2, 10 Dec 2026; scenes/dungeon_prison).
Hand-sized (0.14 m). Held: pass the HD hand's grip point and the pointing direction; lying: lockpick_floor().
    from assets.rusty_lockpick import lockpick, lockpick_floor
    lockpick(grip, d, up=(0, 1, 0), s=1.0, glint=0.0)   # grip = ring centre, d = along the shaft to the hook
    lockpick_floor(c, yaw=0.0, s=1.0, glint=0.0)        # lying flat on the floor at c (glint 0..1 = a little star of light)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
RUST = (150, 86, 48); RUST_D = (110, 60, 36); STEEL = (170, 170, 176); GLINT = (255, 250, 210)
def lockpick(grip, d, up=(0, 1, 0), s=1.0, glint=0.0):
    g = np.asarray(grip, float); d = hd.nz(d); up = hd.nz(np.asarray(up, float) - d * float(np.dot(up, d))); Q = []
    sd = np.cross(d, up); r = 0.022 * s
    for k in range(8):                                                                  # the ring handle
        a0, a1 = 2 * PI * k / 8, 2 * PI * (k + 1) / 8
        Q += hd.limb(tuple(g + (sd * math.cos(a0) - d * math.sin(a0)) * r), tuple(g + (sd * math.cos(a1) - d * math.sin(a1)) * r), 0.005 * s, 0.005 * s, RUST_D, n=4, m=1)
    a = g + d * r; b = a + d * 0.1 * s
    Q += hd.limb(tuple(a), tuple(b), 0.0045 * s, 0.0035 * s, RUST, n=4, m=1)
    Q += hd.limb(tuple(b), tuple(b + d * 0.012 * s + up * 0.014 * s), 0.0035 * s, 0.003 * s, STEEL, n=4, m=1)   # the hook
    tag(Q, 'metal')
    if glint > 0.01:
        c = b + up * 0.03 * s; e = 0.03 * s * glint
        for ax in (up, sd):
            f = hd.face([c - ax * e, c + np.cross(ax, d) * e * 0.25, c + ax * e, c - np.cross(ax, d) * e * 0.25], GLINT, emit=True, closed=False)
            if f: Q.append(f)
    return Q
def lockpick_floor(c, yaw=0.0, s=1.0, glint=0.0):
    c = np.asarray(c, float); R = hd.Ry(yaw)
    return lockpick(c + np.array([0, 0.006, 0]), R @ np.array([1.0, 0, 0]), R @ np.array([0, 0, 1.0]), s, glint)
