"""GOBLIN BOB, MAP EDGE SECURITY - the series' version of Bob (Insert Disc 2, 2 Jan 2027; first in void_ep03_gatekeeper): the same goblin as always
(loading_tips.BOB, yellow hard hat) in an ORANGE HIGH-VIS VEST with reflective bands, a bright yellow clipboard and a chipped coffee mug.
    from assets.void_series.goblin_bob_guard import BOB, bob, clipboard, coffee, gold_pouch
    Q = bob(P)                          # P = body.Performer(BOB, ...) pose
    clipboard(c, nrm, up, k=1)          # yellow board + paper, facing nrm
    coffee(grip, R, t, s)               # the mug with its handle at `grip` (R: local +x = from the mug to the hand, +y = up)
    gold_pouch(c, R, k=1)               # the knight's shiny gold coin pouch (also hugged by Barnaby)"""
import os, sys, math
import numpy as np
_EX = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'examples'))
if _EX not in sys.path: sys.path.insert(0, _EX)
import loading_tips as LT
from nightkit import hd
from nightkit.textures import tag
import assets.coffee_mug_boss as CM
PI = math.pi; V = np.array; BOB = LT.BOB
REFL = (236, 250, 190); REFL_B = (250, 250, 240); YEL = (255, 220, 40); PAPER = (244, 240, 224); GOLD = (255, 208, 64); GOLD_D = (226, 158, 40)
def bob(P, hat=LT.HAT_Y):
    P['head_scale'] = LT.HS; Q = hd.human(BOB, P); Q += LT.goblin_parts(BOB, P, hat=hat); T = P['_torso']
    def ring(i, u, h, col, grow=0.010):                                                     # a reflective band round the torso between two sections
        (a, R, rx, rz), (b, R2, rx2, rz2) = T[i], T[i + 1]; c = np.asarray(a) + (np.asarray(b) - np.asarray(a)) * u; x = rx + (rx2 - rx) * u + grow; z = rz + (rz2 - rz) * u + grow; d = R2 @ V((0, h, 0)); return [dict(f, mat=None) for f in hd.limb(tuple(c - d), tuple(c + d), x, x, col, n=16, m=1, ref=R2 @ V((0, 0, 1.0)), flat=z / x, cap0=False, cap1=False)]
    Q += ring(2, 0.25, 0.022, YEL, 0.007) + ring(2, 0.25, 0.012, REFL_B, 0.010) + ring(3, 0.25, 0.022, YEL, 0.007) + ring(3, 0.25, 0.012, REFL_B, 0.010)
    ch, RW = np.asarray(P['_chest'], float), P['_RW']; k = BOB['h'] / 1.78
    for s in (-1, 1): Q += [dict(f, mat=None) for f in hd.bx(ch + RW @ V((s * 0.085, 0.045, 0.118 * 1.0 * BOB['build'])) * V((1, 1, 1)), RW @ hd.Rx(-0.16), (0.017, 0.085 * k * 1.5, 0.006), REFL)]
    return [q for q in Q if q]
def clipboard(c, nrm, up, k=1.0):
    n = hd.nz(V(nrm, float)); u = V(up, float); u = hd.nz(u - n * float(u @ n)); r = hd.nz(np.cross(u, n)); R = np.column_stack([r, u, n]); c = V(c, float); Q = tag(hd.bx(c, R, (0.105 * k, 0.140 * k, 0.007), YEL), None) + tag(hd.bx(c + n * 0.008, R, (0.088 * k, 0.118 * k, 0.003), PAPER), None)
    for j in range(5): Q += tag(hd.bx(c + n * 0.0125 + u * (0.070 - 0.036 * j) * k - r * 0.008 * (j % 2) * k, R, ((0.066 - 0.012 * (j % 2)) * k, 0.005 * k, 0.001), (110, 116, 134)), None)
    return Q + tag(hd.bx(c + u * 0.135 * k + n * 0.012, R, (0.040 * k, 0.014 * k, 0.010), (150, 156, 170)), 'metal')
def coffee(grip, R, t=None, s=0.40): R = np.asarray(R, float); c = V(grip, float) - R @ V(((CM.RADIUS + 0.055) * s, 0.17 * s, 0)); return CM.mug(c, R, s, steam_t=t), c
def gold_pouch(c, R=None, k=1.0):
    R = np.eye(3) if R is None else R; c = V(c, float); P = lambda x, y, z: tuple(c + R @ (V((x, y, z), float) * k)); Q = [dict(f, mat='leather') for f in hd.ellip(c, R, (0.072 * k, 0.078 * k, 0.060 * k), 10, 6, GOLD, colfn=lambda i, j, cl: GOLD if (i + j) % 3 else GOLD_D)] + tag(hd.limb(P(0, 0.055, 0), P(0, 0.100, 0), 0.034 * k, 0.052 * k, GOLD_D, n=8, m=1, cap1=False), 'leather') + tag(hd.limb(P(0, 0.060, 0), P(0, 0.073, 0), 0.040 * k, 0.040 * k, (150, 40, 50), n=8, m=1), None)
    for i in range(5): a = 2.4 * i; r = 0.014 * math.sqrt(i); Q += [dict(f, mat=None) for f in hd.ellip(P(r * math.cos(a), 0.098 + 0.007 * (i % 3), r * math.sin(a)), R @ hd.Rx(0.5 * (i % 3) - 0.4), (0.018 * k, 0.006 * k, 0.018 * k), 7, 3, (255, 236, 130))]
    return Q + [dict(f, mat=None) for f in hd.bx(P(0, -0.005, 0.060), R, (0.016 * k, 0.018 * k, 0.003 * k), (255, 246, 190))]
