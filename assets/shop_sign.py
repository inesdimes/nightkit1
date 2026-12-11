"""SHOP SIGN - a hanging board on two short chains under an iron wall arm: NO REFUNDS (Insert Disc 2, 10 Dec 2026; scenes/item_shop).
The arm sticks out of the wall along local +x; the board hangs under it in the same plane and faces local +z. It swings a little (t);
the decal follows the board.
    from assets.shop_sign import shop_sign, sign_corners, decal, LABEL
    shop_sign(c, yaw=0.0, t=0.0, s=1.0, swing=1.0)   # c = where the arm meets the wall; e.g. right wall, readable from -z: yaw = PI
    decal(c, yaw, t, s, swing)                       # a ready scenes.kit.Decal"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
LABEL = ('NO', 'REFUNDS')
BOARD = (60, 30, 34); BOARD_E = (196, 150, 70); IRON = (52, 50, 50)
ARM, BW, BH, DROP, MID = 1.3, 1.0, 0.5, 0.28, 0.7
def _frame(c, yaw, t, swing):
    a = 0.05 * swing * math.sin(t * 1.6)
    c = np.asarray(c, float); Ry = hd.Ry(yaw); pivot = c + Ry @ np.array([MID, 0, 0])
    return c, Ry, pivot, Ry @ hd.Rx(a)
def shop_sign(c, yaw=0.0, t=0.0, s=1.0, swing=1.0):
    c, Ry, pv, R = _frame(c, yaw, t, swing); L = lambda p: pv + R @ (np.asarray(p, float) * s); Q = []
    Q += tag(hd.bx(c + Ry @ np.array([ARM / 2 * s, 0, 0]), Ry, (ARM / 2 * s, 0.025 * s, 0.025 * s), IRON), 'metal')
    Q += tag(hd.limb(tuple(c + Ry @ np.array([0, -0.4 * s, 0])), tuple(c + Ry @ np.array([0.5 * s, 0, 0])), 0.018 * s, 0.018 * s, IRON, n=4, m=1), 'metal')  # brace
    Q += tag(hd.bx(c + Ry @ np.array([0.02 * s, -0.15 * s, 0]), Ry, (0.02 * s, 0.22 * s, 0.07 * s), IRON), 'metal')                                       # wall plate
    for sx in (-1, 1):
        Q += tag(hd.limb(tuple(pv + Ry @ np.array([sx * 0.42 * s, 0, 0])), tuple(L((sx * 0.42, -DROP, 0))), 0.01 * s, 0.01 * s, IRON, n=4, m=2), 'metal')
    Q += tag(hd.bx(L((0, -DROP - BH / 2, 0)), R, ((BW / 2 + 0.03) * s, (BH / 2 + 0.03) * s, 0.025 * s), BOARD_E), 'wood')
    Q += tag(hd.bx(L((0, -DROP - BH / 2, 0.0)), R, (BW / 2 * s, BH / 2 * s, 0.03 * s), BOARD), 'wood')
    return Q
def sign_corners(c, yaw=0.0, t=0.0, s=1.0, swing=1.0):
    c, Ry, pv, R = _frame(c, yaw, t, swing); L = lambda p: pv + R @ (np.asarray(p, float) * s)
    w, h, y, z = BW / 2 - 0.02, BH / 2 - 0.02, -DROP - BH / 2, 0.034
    return [L((w, y + h, z)), L((-w, y + h, z)), L((-w, y - h, z)), L((w, y - h, z))]   # reader's left = local +x
def decal(c, yaw=0.0, t=0.0, s=1.0, swing=1.0):
    from scenes.kit import Decal, rows_centered
    return Decal(sign_corners(c, yaw, t, s, swing), rows_centered(LABEL, (120, 60), (240, 200, 90), 2), (120, 60), lit=False)
