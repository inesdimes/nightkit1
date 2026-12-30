"""VILLAGER TOM - a stressed, fed-up peasant in a grey-brown wool tunic + his wooden soup ladle, and the robber-hero's bits (Insert Disc 2, 30 Dec 2026; npc_house_robbery).
    from assets.villager_tom import TOM, tom, ladle, halo, badge
    Q = tom(P)                        # hd.human with the spec TOM (bald spot + messy fringe, stubble, darned elbow patch)
    ladle(grip, d, up)                # held at grip, the bowl at the far end along d
    halo(c, R, spin, r)               # golden PIXEL halo: a ring of glowing cubes in R's xz plane
    badge(c, n, up, s)                # shiny gold hero badge (5-point star on a shield), its front faces n"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest
PI = math.pi
TOM = hd.spec(h=1.70, build=0.98, skin=(228, 184, 154), hair=(104, 84, 68), hair_style='messy', beard=(126, 106, 88), eye=(84, 74, 60), brow=(78, 60, 48), tunic=(142, 126, 112), tunic2=(114, 100, 90),
              sleeves='long', skirt=0.30, pants=(84, 78, 84), boots=(80, 60, 46), belt=(76, 54, 40), buckle=(150, 140, 120))
_REFS = [((142, 126, 112), 'cloth'), ((114, 100, 90), 'cloth'), ((84, 78, 84), 'cloth'), ((80, 60, 46), 'leather'), ((76, 54, 40), 'leather')]
WOOD = (186, 136, 82); WOOD_D = (140, 98, 58); GOLD = (255, 214, 74); GOLD_L = (255, 244, 170); GOLD_D = (206, 150, 40)
def tom(P):
    Q = hd.human(TOM, P); tag_nearest(Q, _REFS, max_dist=26); c, R = P['_chest'], P['_RW']
    for x, y, col in ((0.075, -0.13, (164, 120, 96)), (-0.06, -0.24, (110, 120, 134))):                     # two darned patches
        f = hd.decal(c + R @ np.array([x, y, 0.118]), R @ np.array([0, 0, 1.0]), R @ np.array([0.1, 1.0, 0]), 0.075, 0.07, col); Q += tag(list(f), 'cloth')
    return Q
def ladle(grip, d, up=(0, 1, 0)):
    g = np.asarray(grip, float); d = hd.nz(d); u = np.asarray(up, float); u = hd.nz(u - d * float(u @ d)); Q = tag(hd.limb(tuple(g - d * 0.09), tuple(g + d * 0.27), 0.013, 0.011, WOOD, n=6, m=1), 'wood')
    c = g + d * 0.32; R = np.column_stack([np.cross(u, d), u, d]); Q += tag(hd.ellip(c, R, (0.062, 0.05, 0.062), 9, 5, WOOD), 'wood') + tag(hd.ellip(c + u * 0.032, R, (0.05, 0.022, 0.05), 9, 3, WOOD_D), 'wood')
    return Q
def halo(c, R=None, spin=0.0, r=0.155, n=14):
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; Q = []
    for k in range(n):
        a = spin + 2 * PI * k / n; p = c + R @ np.array([r * math.cos(a), 0, r * math.sin(a)]); q = hd.bx(p, R @ hd.Ry(-a), (0.019, 0.014, 0.030), GOLD_L if k % 7 == 0 else GOLD)
        for f in q: f['emit'] = True; f['mat'] = None
        Q += q
    return Q
def badge(c, n, up=(0, 1, 0), s=1.0):
    c = np.asarray(c, float); n = hd.nz(n); up = np.asarray(up, float); v = hd.nz(up - n * float(up @ n)); u = np.cross(v, n); Q = []
    def poly(P, col, lift, em=False):
        f = hd.face([tuple(c + n * lift + (u * x + v * y) * s) for x, y in P], col, emit=em)
        if f is not None: f['wind'] = None; f['mat'] = None if em else 'metal'; Q.append(f)
    sh = [(-0.075, 0.075), (0.075, 0.075), (0.075, -0.02), (0.0, -0.095), (-0.075, -0.02)]
    for lift, k, col in ((0.0, 1.0, GOLD_D), (0.006, 0.86, GOLD)):
        P = [(x * k, y * k) for x, y in sh]; poly(P[:4], col, lift); poly([P[0], P[3], P[4]], col, lift)
    for k in range(5):
        a = PI / 2 + 2 * PI * k / 5; poly([(0, -0.005), (0.022 * math.cos(a - 0.63), -0.005 + 0.022 * math.sin(a - 0.63)), (0.056 * math.cos(a), -0.005 + 0.056 * math.sin(a)), (0.022 * math.cos(a + 0.63), -0.005 + 0.022 * math.sin(a + 0.63))], GOLD_L, 0.011, True)
    return Q
