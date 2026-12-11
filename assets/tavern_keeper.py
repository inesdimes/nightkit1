"""TAVERN KEEPER - the innkeeper (Insert Disc 2, 11 Dec 2026): stocky, bald with a big brown beard, rolled-up sleeves,
a long white apron, a rag over the shoulder. An hd.human spec (any body.Performer pose) + the rag + an optional coffee mug.
    from assets.tavern_keeper import KEEPER, keeper, coffee_mug
    Q = keeper(P)                         # P = pose dict (base, yaw, ...) like hd.human
    Q += coffee_mug(grip_point, R)        # a steaming coffee mug in his hand (steam = small pale quads, animated by t)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest

PI = math.pi
APRON = (232, 226, 212); RAG = (176, 70, 60); MUG = (226, 220, 206); COFFEE = (60, 36, 22)
KEEPER = hd.spec(h=1.78, build=1.32, skin=(226, 178, 140), hair=(110, 70, 40), hair_style='bald', beard=(118, 74, 42), eye=(80, 60, 40),
                 brow=(96, 60, 34), tunic=(126, 150, 120), tunic2=(104, 126, 98), sleeves='short', skirt=0.18, pants=(84, 66, 52),
                 boots=(62, 44, 32), belt=(70, 48, 30), buckle=(190, 160, 90), apron=APRON)
REFS = [((126, 150, 120), 'cloth'), ((104, 126, 98), 'cloth'), ((84, 66, 52), 'cloth'), (APRON, 'canvas'), ((62, 44, 32), 'leather'), ((70, 48, 30), 'leather')]

def keeper(P, rag=True):
    Q = hd.human(KEEPER, P)
    tag_nearest(Q, REFS, max_dist=26)
    if rag and '_chest' in P:                                         # a red rag over the left shoulder
        RW = P['_RW']; c = np.asarray(P['_chest'], float) + RW @ np.array([-0.17, 0.2, 0.0])
        Q += tag(hd.bx(c + RW @ np.array([0, -0.06, 0.09]), RW @ hd.Rx(0.2), (0.06, 0.11, 0.012), RAG), 'cloth')
        Q += tag(hd.bx(c + RW @ np.array([0, -0.08, -0.1]), RW @ hd.Rx(-0.2), (0.06, 0.13, 0.012), RAG), 'cloth')
    return Q
def coffee_mug(g, R, t=0.0, steam=True, s=1.0):
    """a coffee mug centred just above the grip point g (R = hand/world rotation, mug axis = R's y)"""
    g = np.asarray(g, float); up = R @ np.array([0, 1.0, 0]); c = g + up * 0.02 * s
    Q = hd.lathe(c, R, [(0.0, -0.05 * s), (0.042 * s, -0.05 * s), (0.045 * s, 0.05 * s), (0.04 * s, 0.05 * s)], 10, MUG, cap0=True, cap1=False)
    Q += hd.lathe(c + up * 0.044 * s, R, [(0.0, 0.0), (0.039 * s, 0.0)], 10, COFFEE, cap0=False, cap1=False)
    side = R @ np.array([1.0, 0, 0])
    for k in range(4):
        a0, a1 = -PI / 2 + PI * k / 4, -PI / 2 + PI * (k + 1) / 4
        p0 = c + side * (0.045 + 0.025 * math.cos(a0)) * s + up * 0.025 * math.sin(a0) * s
        p1 = c + side * (0.045 + 0.025 * math.cos(a1)) * s + up * 0.025 * math.sin(a1) * s
        Q += hd.limb(tuple(p0), tuple(p1), 0.006 * s, 0.006 * s, MUG, n=4, m=1)
    tag(Q, 'bone')
    if steam:
        for k in range(3):
            u = ((t * 0.7 + k / 3.0) % 1.0); p = c + up * (0.07 + 0.16 * u) * s + side * 0.02 * math.sin(t * 3 + k) * s
            sz = (0.012 + 0.02 * u) * s; col = (236, 232, 226)
            Q.append(dict(hd.face([tuple(p + np.array([-sz, 0, 0])), tuple(p + np.array([0, sz, 0])), tuple(p + np.array([sz, 0, 0])),
                                   tuple(p + np.array([0, -sz, 0]))], col, emit=True), wind=None)) if u < 0.85 else None
    return [q for q in Q if q]
