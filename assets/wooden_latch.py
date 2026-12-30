"""WOODEN LATCH - one tiny flimsy turn-button on the OUTSIDE of a door (Insert Disc 2, 30 Dec 2026; npc_house_robbery).
    from assets.wooden_latch import latch, tip
    latch(p, k, face=+1)     # p = the nail (pivot) on the door post, k = 0 hangs down (open) .. 1 lies across the door's edge into its little hook (shut); face = outward z
    tip(p, k)                # the free end of the bar (where a finger flicks it)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
BAR = (226, 184, 120); BAR_D = (184, 142, 88); NAIL = (90, 100, 120); L = 0.21
def _dir(k): a = -math.pi / 2 - (math.pi / 2) * k; return np.array([math.cos(a), math.sin(a), 0.0])      # down -> towards -x
def tip(p, k): return np.asarray(p, float) + _dir(k) * L * 0.92
def latch(p, k, face=1.0):
    p = np.asarray(p, float); d = _dir(k); n = np.array([0, 0, 1.0]); R = np.column_stack([d, np.cross(n, d), n])
    Q = tag(hd.bx(p + d * (L / 2 - 0.02), R, (L / 2, 0.021, 0.011), BAR), 'wood') + tag(hd.bx(p + d * (L - 0.03), R, (0.012, 0.024, 0.013), BAR_D), 'wood')
    Q += tag(hd.ellip(p + n * 0.013 * face, np.eye(3), (0.013, 0.013, 0.007), 7, 4, NAIL), 'metal')
    h = p + np.array([-0.125, 0, 0]); z0 = -0.075 * face                       # the hook on the door: a peg under the bar + a small keeper
    Q += tag(hd.bx(h + np.array([0, -0.036, z0 / 2 + 0.01]), np.eye(3), (0.016, 0.012, abs(z0) / 2 + 0.016), BAR_D), 'wood') + tag(hd.bx(h + np.array([0, -0.022, 0.022 * face]), np.eye(3), (0.016, 0.026, 0.006), BAR_D), 'wood')
    return Q
