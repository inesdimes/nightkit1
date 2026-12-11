"""ESCORT NPC - the arrogant noble you must PROTECT (Insert Disc 2, 11 Dec 2026).
A thin, nose-up low-poly noble: teal doublet with gold trim, a white ruff collar, a purple cape, a tall feathered hat, a gold wrist
stopwatch (left wrist), and the classic bright yellow PROTECT arrow floating + bobbing over his head (emissive, readable in the dark).
    from assets.escort_npc import NOBLE, escort_npc, arrow_tip, watch_pos
    Q = escort_npc(P, t, arrow=True, watch_open=0.0)    # P = pose dict (body.Performer.at + base / yaw) like hd.human
    arrow_tip(P, t) -> world point just above the arrow (for the 2D PROTECT label)
    watch_pos(P) -> (centre, normal) of the watch face (for a close-up decal)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest

PI = math.pi
NOBLE = hd.spec(h=1.8, build=0.86, skin=(232, 196, 170), hair=(196, 160, 90), hair_style='short', eye=(70, 100, 140), brow=(150, 120, 70),
                tunic=(40, 120, 120), tunic2=(30, 96, 98), sleeves='long', skirt=0.3, pants=(220, 214, 196), boots=(70, 40, 60),
                belt=(196, 160, 60), buckle=(240, 210, 110), cloak=(108, 48, 132), cloak_len=0.9, collar=(246, 244, 236))
REFS = [((40, 120, 120), 'cloth'), ((30, 96, 98), 'cloth'), ((220, 214, 196), 'cloth'), ((108, 48, 132), 'cloth'), ((70, 40, 60), 'leather')]
YEL = (255, 214, 40); YEL_D = (230, 170, 20); GOLD = (220, 180, 70); HAT = (92, 34, 110); FEATHER = (250, 246, 236)

def _hat(P):
    hc = np.asarray(P['_head'], float); RH = P['_RH']; Q = []
    top = hc + RH @ np.array([0, 0.13, -0.01])
    Q += hd.lathe(top, RH, [(0.0, 0.2), (0.07, 0.19), (0.1, 0.06), (0.115, 0.0)], 8, HAT, cap0=False, cap1=True)
    Q += hd.lathe(top, RH, [(0.115, 0.0), (0.2, -0.01), (0.2, -0.025)], 10, HAT, cap0=False, cap1=False)
    Q += hd.lathe(top + RH @ np.array([0, 0.03, 0]), RH, [(0.104, 0.0), (0.104, 0.035)], 8, GOLD, cap0=False, cap1=False)
    a = top + RH @ np.array([0.06, 0.08, -0.05]); b = a + RH @ np.array([0.06, 0.26, -0.18])            # the long white feather
    Q += hd.limb(tuple(a), tuple(b), 0.03, 0.008, FEATHER, n=4, m=2)
    return Q
def arrow_c(P, t):
    hc = np.asarray(P['_head'], float); return hc + np.array([0, 0.62 + 0.05 * math.sin(t * 4.0), 0])
def arrow_tip(P, t): return arrow_c(P, t) + np.array([0, 0.24, 0])
def _arrow(P, t):
    """a fat downward arrow (two quads + depth faces), spinning slowly so it never goes edge-on for long"""
    c = arrow_c(P, t); a = t * 1.6; R = hd.Ry(a); Q = []
    pts = [(-0.09, 0.2), (0.09, 0.2), (0.09, 0.05), (0.17, 0.05), (0.0, -0.13), (-0.17, 0.05), (-0.09, 0.05)]
    for dz, col in ((0.022, YEL), (-0.022, YEL)):
        W = [c + R @ np.array([x, y, dz]) for x, y in pts]
        f1 = hd.face([W[0], W[1], W[2], W[6]], col, emit=True); f2 = hd.face([W[3], W[4], W[5], W[2]], col, emit=True)
        f3 = hd.face([W[2], W[5], W[6], W[6]], col, emit=True)
        Q += [f for f in (f1, f2, f3) if f]
    for i in range(len(pts)):                                                     # the sides (a darker yellow rim)
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        f = hd.face([c + R @ np.array([p0[0], p0[1], 0.022]), c + R @ np.array([p1[0], p1[1], 0.022]),
                     c + R @ np.array([p1[0], p1[1], -0.022]), c + R @ np.array([p0[0], p0[1], -0.022])], YEL_D, emit=True)
        if f: Q.append(f)
    return Q
def watch_pos(P):
    """centre + outward normal of the stopwatch face on the left wrist (faces up/out of the back of the wrist)"""
    w = np.asarray(P['_lwrist'], float); d = np.asarray(P['_ldir'], float); palm = np.asarray(P['_lpalm'], float)
    n = -palm / (np.linalg.norm(palm) + 1e-9); return w - d * 0.05 + n * 0.04, n
def _watch(P, open_=0.0):
    c, n = watch_pos(P); up = np.cross(n, np.asarray(P['_ldir'], float)); up = up / (np.linalg.norm(up) + 1e-9)
    R = np.column_stack([np.cross(up, n), up, n])
    Q = hd.lathe(c - n * 0.012, R @ hd.Rx(PI / 2), [(0.0, 0.0), (0.056, 0.0), (0.062, 0.014), (0.054, 0.02), (0.0, 0.02)], 12, GOLD)
    Q += hd.decal(tuple(c + n * 0.009), tuple(n), tuple(up), 0.088, 0.088, (246, 244, 236), lift=0.0)
    Q += hd.limb(tuple(c + up * 0.06), tuple(c + up * 0.08), 0.01, 0.01, GOLD, n=4, m=1)
    return tag(Q, 'metal')
def escort_npc(P, t, arrow=True, watch=True):
    Q = hd.human(NOBLE, P); tag_nearest(Q, REFS, max_dist=26)
    Q += tag(_hat(P), 'cloth')
    if watch and '_lwrist' in P: Q += _watch(P)
    if arrow: Q += _arrow(P, t)
    return Q
