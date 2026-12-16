"""VILLAGE FOLK - daytime villagers, the blacksmith and their hand props (Insert Disc 2, 13 Dec 2026; quicksave_impulse).
    from assets.village_folk import FARMER, MAID, BAKER, SMITH, folk, smith, hammer, round_shield, epic_sword
    Q = folk(SPEC, P)                 # any hd spec + pose dict (tags cloth / leather / canvas)
    Q = smith(P)                      # the blacksmith: bald, big black beard, leather apron, rolled sleeves
    Q += hammer(grip, d)              # a smithing hammer held at grip, handle along d (head at the far end)
    Q += round_shield(c, n, up, s)    # a round wooden village shield with an iron rim + boss, front facing n
    Q += epic_sword(grip, d, up, t)   # the knight's brand-new PURPLE-and-GOLD sword (emissive edge glow + sparkle star)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest

PI = math.pi

def _poly(Q, pts, col, emit=False, mat=None):
    """append one two-sided polygon (skips a degenerate one)"""
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
FARMER = hd.spec(h=1.72, build=1.05, skin=(230, 186, 150), hair=(150, 96, 50), hair_style='messy', beard=None, eye=(70, 100, 60),
                 tunic=(200, 168, 90), tunic2=(170, 140, 70), sleeves='long', skirt=0.26, pants=(110, 86, 62), boots=(90, 64, 42),
                 belt=(96, 66, 40), buckle=(200, 176, 96))
MAID = hd.spec(h=1.64, build=0.92, fem=1.0, skin=(236, 196, 164), hair=(120, 64, 36), hair_style='bun', eye=(70, 90, 130),
               tunic=(90, 130, 190), tunic2=(70, 110, 170), sleeves='short', skirt=0.62, pants=(90, 130, 190), boots=(90, 64, 42),
               belt=(240, 236, 226), buckle=(240, 236, 226), apron=(244, 240, 230))
BAKER = hd.spec(h=1.76, build=1.18, skin=(214, 166, 128), hair=(60, 44, 34), hair_style='short', beard=(60, 44, 34), eye=(60, 50, 40),
                tunic=(176, 70, 60), tunic2=(150, 56, 48), sleeves='long', skirt=0.24, pants=(80, 70, 66), boots=(70, 50, 36),
                belt=(70, 50, 36), buckle=(190, 160, 90))
ELDER = hd.spec(h=1.66, build=0.95, skin=(226, 184, 150), hair=(222, 222, 222), hair_style='short', beard=(232, 232, 232), eye=(80, 80, 90),
                tunic=(120, 90, 150), tunic2=(100, 74, 128), sleeves='long', skirt=0.5, pants=(90, 80, 100), boots=(70, 50, 36),
                belt=(70, 50, 36), buckle=(190, 160, 90))
SMITH = hd.spec(h=1.84, build=1.38, skin=(206, 150, 112), hair=(40, 30, 26), hair_style='bald', beard=(34, 26, 22), eye=(50, 40, 34),
                brow=(30, 22, 18), tunic=(110, 110, 116), tunic2=(90, 90, 96), sleeves='short', skirt=0.2, pants=(70, 62, 56),
                boots=(56, 40, 30), belt=(60, 40, 26), buckle=(170, 150, 100), apron=(120, 78, 46))
REFS = [((200, 168, 90), 'cloth'), ((170, 140, 70), 'cloth'), ((90, 130, 190), 'cloth'), ((176, 70, 60), 'cloth'), ((120, 90, 150), 'cloth'),
        ((110, 110, 116), 'cloth'), ((120, 78, 46), 'leather'), ((244, 240, 230), 'canvas'), ((110, 86, 62), 'cloth'), ((90, 64, 42), 'leather'),
        ((70, 50, 36), 'leather'), ((80, 70, 66), 'cloth')]
WOOD = (166, 116, 66); WOOD_D = (130, 88, 50); IRON = (110, 114, 124); IRON_L = (170, 174, 186)
PURPLE = (170, 80, 235); PURPLE_L = (230, 170, 255); GOLD = (250, 200, 60); GOLD_D = (200, 150, 40)

def folk(S, P):
    Q = hd.human(S, P); tag_nearest(Q, REFS, max_dist=26); return Q
def smith(P): return folk(SMITH, P)
def hammer(grip, d, s=1.0):
    g = np.asarray(grip, float); d = hd.nz(d); a = g - d * 0.08 * s; b = g + d * 0.3 * s
    Q = tag(hd.limb(tuple(a), tuple(b), 0.017 * s, 0.017 * s, WOOD, n=5, m=1), 'wood')
    side = hd.nz(np.cross(d, np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])))
    Q += tag(hd.limb(tuple(b - side * 0.07 * s), tuple(b + side * 0.07 * s), 0.04 * s, 0.04 * s, IRON, n=6, m=1), 'metal')
    return Q
def round_shield(c, n, up=(0, 1, 0), s=1.0):
    c = np.asarray(c, float); n = hd.nz(n); u, v = hd.frame_for(n, np.asarray(up, float)); Q = []
    pts = [c + (u * math.cos(a) + v * math.sin(a)) * 0.38 * s for a in np.linspace(0, 2 * PI, 13)[:-1]]
    for i in range(12):
        p0, p1 = pts[i], pts[(i + 1) % 12]
        col = WOOD if (i // 2) % 2 else WOOD_D
        _poly(Q, [c + n * 0.02 * s, p0, p1], col, mat='wood')
        Q += tag(hd.limb(tuple(p0), tuple(p1), 0.02 * s, 0.02 * s, IRON, n=4, m=1), 'metal')
    Q += tag(hd.ellip(c + n * 0.03 * s, np.column_stack([u, v, n]), (0.09 * s, 0.09 * s, 0.05 * s), 8, 4, IRON_L), 'metal')
    return Q
def epic_sword(grip, d, up, t=0.0, length=1.0, glow=1.0, w=0.075):
    """a broad purple blade (w = half width) with a glowing violet edge + fuller, a wide gold guard, a dark grip, a jade pommel gem and a
    rotating 4-point sparkle near the tip. up = the flat side's normal (turn it to the lens so the blade reads)."""
    g = np.asarray(grip, float); d = hd.nz(d); upn = hd.nz(np.asarray(up, float) - d * float(np.asarray(up, float) @ d)); sd = np.cross(d, upn)
    g0 = g + d * 0.07; tip = g0 + d * length; Q = []
    for sgn in (1, -1):                                                              # both faces of the blade (diamond section)
        n_ = upn * sgn * 0.012
        _poly(Q, [g0 + sd * w + n_ * 0.2, g0 + n_, tip, tip - d * 0.16 + sd * w * 0.85], PURPLE if sgn > 0 else hd.shade(PURPLE, 0.8), mat='metal')
        _poly(Q, [g0 - sd * w + n_ * 0.2, g0 + n_, tip, tip - d * 0.16 - sd * w * 0.85], hd.shade(PURPLE, 0.88), mat='metal')
        if glow > 0:
            for e in (1, -1):                                                        # glowing edges
                _poly(Q, [g0 + sd * w * e + n_ * 1.2, g0 + sd * w * 0.78 * e + n_ * 1.2, tip - d * 0.16 + sd * w * 0.66 * e + n_, tip + n_ * 0.5], PURPLE_L, emit=True)
            _poly(Q, [g0 + d * 0.06 + sd * 0.012 + n_ * 1.6, g0 + d * 0.06 - sd * 0.012 + n_ * 1.6, tip - d * 0.25 - sd * 0.008 + n_ * 1.6, tip - d * 0.25 + sd * 0.008 + n_ * 1.6], (255, 230, 255), emit=True)
    Rg = np.column_stack([sd, d, upn])
    Q += tag(hd.bx(g0, Rg, (0.17, 0.022, 0.03), GOLD), 'metal')                     # wide gold guard + curled tips
    for e in (1, -1): Q += tag(hd.bx(g0 + sd * 0.17 * e + d * 0.03, Rg, (0.022, 0.045, 0.026), GOLD_D), 'metal')
    Q += tag(hd.limb(tuple(g - d * 0.1), tuple(g0), 0.02, 0.02, (70, 40, 90), n=6, m=1), 'leather')
    Q += hd.ellip(g - d * 0.13, Rg, (0.035, 0.035, 0.035), 6, 4, (90, 255, 200))      # pommel gem
    if glow > 0:
        c = tip - d * 0.3 + upn * 0.03; a = t * 2.5; r = 0.1 + 0.04 * math.sin(t * 7)
        for k in range(4):
            aa = a + k * PI / 2; p = c + (sd * math.cos(aa) + d * math.sin(aa)) * r
            ww = (sd * -math.sin(aa) + d * math.cos(aa)) * 0.022
            _poly(Q, [c + ww, p, c - ww], (255, 250, 220), emit=True)
    return Q
