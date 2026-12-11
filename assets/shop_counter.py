"""SHOP COUNTER + TRAPDOOR - the merchant's counter with a burgundy front panel, and the hidden trapdoor in the floor
behind it (Insert Disc 2, 10 Dec 2026; scenes/item_shop). Where does all the junk you sell go? Down the trapdoor.
    from assets.shop_counter import shop_counter, trapdoor, TOP_Y
    shop_counter(c, yaw=0.0, w=2.6, s=1.0)    # c = floor centre of the counter; the customer side is local +z; top at TOP_Y
    trapdoor(c, yaw=0.0, u=0.0, s=1.0)        # c = floor centre of the hatch (0.9 x 0.7 m); u 0 shut .. 1 open (hinged at local -z)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
WOOD = (112, 66, 40); WOOD_D = (82, 46, 28); TOPC = (150, 98, 58); PANEL = (110, 30, 40); PANEL_D = (84, 20, 30); BRASS = (214, 170, 80)
HATCH = (96, 60, 36); HATCH_D = (60, 36, 22); IRON = (58, 56, 56)
TOP_Y, DEPTH = 1.05, 0.7
def shop_counter(c, yaw=0.0, w=2.6, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    Q += tag(hd.bx(L((0, TOP_Y / 2 - 0.02, 0)), R, (w / 2 * s, (TOP_Y / 2 - 0.02) * s, DEPTH / 2 * s), WOOD), 'wood')
    Q += tag(hd.bx(L((0, TOP_Y - 0.03, 0.03)), R, ((w / 2 + 0.08) * s, 0.035 * s, (DEPTH / 2 + 0.07) * s), TOPC), 'wood')
    n = 3
    for k in range(n):                                                                    # three sunken burgundy panels with brass studs
        x = -w / 2 + w * (k + 0.5) / n
        Q += tag(hd.bx(L((x, TOP_Y * 0.48, DEPTH / 2 + 0.005)), R, (w / n / 2 * 0.8 * s, TOP_Y * 0.34 * s, 0.012 * s), PANEL), 'cloth')
        Q += tag(hd.bx(L((x, TOP_Y * 0.48, DEPTH / 2 + 0.019)), R, (w / n / 2 * 0.62 * s, TOP_Y * 0.24 * s, 0.004 * s), PANEL_D), 'cloth')
        for sx in (-1, 1):
            for sy in (-1, 1): Q += tag(hd.bx(L((x + sx * w / n * 0.33, TOP_Y * 0.48 + sy * TOP_Y * 0.3, DEPTH / 2 + 0.02)), R, (0.018 * s, 0.018 * s, 0.008 * s), BRASS), 'metal')
    Q += tag(hd.bx(L((0, 0.05, DEPTH / 2 + 0.02)), R, ((w / 2 + 0.02) * s, 0.05 * s, 0.03 * s), WOOD_D), 'wood')          # kick plate
    return Q
def trapdoor(c, yaw=0.0, u=0.0, s=1.0):
    """the hatch: shut it is a plank square with iron bands + a ring; open it swings up on its back edge and shows the dark hole"""
    c = np.asarray(c, float); R = hd.Ry(yaw); hw, hd_ = 0.45 * s, 0.35 * s; Q = []
    hole = [c + R @ np.array(p) for p in ((-hw, 0.002, -hd_), (hw, 0.002, -hd_), (hw, 0.002, hd_), (-hw, 0.002, hd_))]
    f = hd.face(hole, (8, 6, 6), closed=False); Q += [f] if f else []
    for q_ in Q: q_['mat'] = None
    hinge = c + R @ np.array([0, 0.004, -hd_]); Rd = R @ hd.Rx(-u * 1.8)
    L = lambda p: hinge + Rd @ np.asarray(p, float)
    Q += tag(hd.bx(L((0, 0.02 * s, hd_)), Rd, (hw, 0.02 * s, hd_), HATCH), 'wood')
    for z in (0.18, 0.52):
        Q += tag(hd.bx(L((0, 0.043 * s, z * s)), Rd, (hw, 0.004 * s, 0.035 * s), IRON), 'metal')
    ring = L((0, 0.05 * s, 2 * hd_ - 0.1 * s))
    for k in range(6):
        a0, a1 = 2 * PI * k / 6, 2 * PI * (k + 1) / 6
        Q += tag(hd.limb(tuple(ring + Rd @ np.array([0.05 * s * math.cos(a0), 0, 0.05 * s * math.sin(a0)])),
                         tuple(ring + Rd @ np.array([0.05 * s * math.cos(a1), 0, 0.05 * s * math.sin(a1)])), 0.008 * s, 0.008 * s, IRON, n=4, m=1), 'metal')
    return Q
