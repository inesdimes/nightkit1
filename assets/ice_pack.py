"""ICE PACK - blue gel cold pack for an aching boss back (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 2).
    from assets.ice_pack import ice_pack
    ice_pack(c, R=None, s=1.0, frost=1.0)   # flat rounded bag (local x = long side, y = thin), a white screw cap, frost glints"""
import numpy as np
from nightkit import hd
from nightkit.textures import tag
GEL = (104, 176, 244); GEL_D = (62, 124, 210); CAP = (240, 244, 250)
def ice_pack(c, R=None, s=1.0, frost=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    Q = hd.ellip(c, R, (0.22 * s, 0.055 * s, 0.16 * s), 12, 5, GEL, colfn=lambda i, j, cl: GEL if i < 3 else GEL_D)
    for q in Q: q['emit'] = False
    Q += hd.limb(tuple(c + R @ np.array([0.2 * s, 0.0, 0])), tuple(c + R @ np.array([0.27 * s, 0.0, 0])), 0.035 * s, 0.035 * s, CAP, n=8, m=1, ref=tuple(R @ np.array([0, 1.0, 0])))
    if frost > 0:
        for k, (x, z) in enumerate(((-0.08, 0.05), (0.05, -0.06), (0.1, 0.07))):
            p = c + R @ np.array([x * s, 0.056 * s, z * s]); q = hd.face([p + R @ np.array([-0.012, 0, 0]), p + R @ np.array([0, 0, 0.012]), p + R @ np.array([0.012, 0, 0]), p + R @ np.array([0, 0, -0.012])], (236, 248, 255), emit=True)
            if q: q['wind'] = None; Q.append(q)
    tag([q for q in Q if not q['emit']], 'slime'); return Q
