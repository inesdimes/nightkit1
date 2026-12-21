"""CASTLE GUARD (stealth edition) - Insert Disc 2, 21 Dec 2026; first used by examples/stealth_crouch_18s.py.
The town_guard's stocky build and moustache, but awake: a shiny steel breastplate + steel leggings over a blue tabard, a kettle helmet
worn HIGH (his squinting eyes show - he has to stare straight at the hero and see nothing), optional spear. armor=False is the punchline:
the armour is gone, he patrols on in a white undershirt and red-and-white polka-dot boxers (bare shins, boots).
    from assets.castle_guard import castle_guard, armor_bundle, forehead_arrow, GUARD_ARMOR
    Q = castle_guard(P, armor=True, spear=None, arrow=None)   # arrow = (wobble angle) -> an arrow stuck in the helmet's forehead
    Q = armor_bundle(c, R)                                    # the yoinked breastplate + leggings as one bundle (in the hero's hands)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest
from assets.town_guard import _spear

PI = math.pi
STEEL = (150, 160, 182); STEEL_D = (110, 118, 140); STEEL_L = (190, 198, 216); MOUST = (96, 68, 44); SKIN = (214, 168, 132)
BOX_R = (222, 40, 52); BOX_W = (246, 242, 236); SENT = (201, 2, 3)
BASE = dict(h=1.82, build=1.22, skin=SKIN, hair=(90, 66, 44), hair_style='short', beard=None, eye=(70, 60, 50), boots=(66, 52, 40),
            belt=(80, 56, 36), buckle=(200, 170, 90), gloves=(96, 76, 56))
GUARD_ARMOR = hd.spec(**BASE, tunic=STEEL, tunic2=(52, 82, 150), sleeves='long', skirt=0.3, pants=STEEL_D, collar=STEEL_D)
GUARD_UNDIES = hd.spec(**dict(BASE, belt=SENT, buckle=SENT), tunic=(240, 236, 226), tunic2=(240, 236, 226), sleeves='short', skirt=0.0, pants=SENT, collar=None)
REFS = [(STEEL, 'metal'), (STEEL_D, 'metal'), ((52, 82, 150), 'cloth'), ((240, 236, 226), 'cloth'), ((66, 52, 40), 'leather'), ((96, 76, 56), 'leather'),
        (BOX_R, 'cloth'), (BOX_W, 'cloth')]

def _helmet(P):
    """kettle helmet sitting high (brim above the brows), a plume knob on top, the moustache"""
    hc = np.asarray(P['_head'], float); RH = P['_RH']; R = RH @ hd.Rx(-0.08)
    top = hc + RH @ np.array([0, 0.085, -0.01])
    Q = hd.lathe(top, R, [(0.0, 0.17), (0.1, 0.15), (0.15, 0.07), (0.158, 0.0)], 10, STEEL_L)
    Q += hd.lathe(top, R, [(0.158, 0.0), (0.24, -0.025), (0.24, -0.045), (0.155, -0.02)], 12, STEEL_D, cap0=False, cap1=False)
    Q += hd.limb(tuple(top + R @ np.array([0, 0.17, 0])), tuple(top + R @ np.array([0, 0.24, 0])), 0.025, 0.015, (200, 40, 40), n=4, m=1)
    nose = hc + RH @ np.array([0, -0.05, 0.13])
    for sx in (-1, 1):
        Q += hd.limb(tuple(nose + RH @ np.array([0, -0.03, 0.0])), tuple(nose + RH @ np.array([sx * 0.07, -0.1, -0.01])), 0.018, 0.008, MOUST, n=4, m=1)
    return tag(Q, 'metal')
def forehead_pt(P):
    hc = np.asarray(P['_head'], float); RH = P['_RH']; return hc + RH @ np.array([0, 0.1, 0.16]), RH @ np.array([0, 0.05, 1.0])
def forehead_arrow(P, wob=0.0, length=0.62):
    """an arrow stuck in the helmet's forehead, pointing out forward (wob = wobble angle, radians)"""
    p, d = forehead_pt(P); RH = P['_RH']; d = hd.Ry(0) @ (hd.Rx(wob) @ np.array([0, 0.05, 1.0])); d = RH @ d; d /= np.linalg.norm(d)
    return arrow_q(p - d * 0.04, d, length)
def arrow_q(tip, d, length=0.62):
    tip = np.asarray(tip, float); d = np.asarray(d, float) / (np.linalg.norm(d) + 1e-9); tail = tip + d * length
    Q = tag(hd.limb(tuple(tip), tuple(tail), 0.011, 0.011, (196, 150, 90), n=4, m=1), 'wood')
    side = np.cross(d, np.array([0, 1.0, 0])); side = side / (np.linalg.norm(side) + 1e-9); up = np.cross(side, d)
    for v in (side, up):                                                                  # red + white fletching
        f = hd.face([tuple(tail - d * 0.02), tuple(tail - d * 0.14 + v * 0.05), tuple(tail - d * 0.16), tuple(tail - d * 0.14 - v * 0.05)], (230, 60, 50))
        if f: Q.append(f)
    return [f for f in Q if f]
def castle_guard(P, armor=True, spear=None, arrow=None):
    S = GUARD_ARMOR if armor else GUARD_UNDIES
    Q = hd.human(S, P)
    if armor:
        pel = np.asarray(P['_pel'], float); ch = np.asarray(P['_chest'], float); RW = P['_RW']
        Q += hd.ellip(ch + RW @ np.array([0, -0.02, 0.05]), RW, (0.2, 0.2, 0.15), 10, 5, STEEL_L)          # breastplate dome
        Q += hd.ellip(ch + RW @ np.array([0, -0.2, 0.07]), RW, (0.17, 0.08, 0.12), 8, 3, STEEL)            # fauld
        for sx in (-1, 1): Q += hd.ellip(ch + RW @ np.array([sx * 0.2, 0.08, 0.0]), RW, (0.09, 0.06, 0.09), 8, 3, STEEL_L)   # pauldrons
    else:
        pel_y = float(P['_pel'][1]); k = S['h'] / 1.78
        for i, f in enumerate(Q):
            if tuple(f['col']) != SENT: continue
            cy = float(np.mean(np.asarray(f['p'], float)[:, 1]))
            if cy > pel_y - 0.27 * k: f['col'] = BOX_W if (i * 7) % 5 == 0 else BOX_R          # boxers: red, white polka dots
            elif cy > pel_y - 0.33 * k: f['col'] = BOX_R
            else: f['col'] = SKIN                                                         # bare shins
        dots = []
        for f in Q:                                                                       # white polka dots on the red boxer faces
            if tuple(f['col']) != BOX_R: continue
            P_ = np.asarray(f['p'], float); c = P_.mean(0); nrm = np.cross(P_[1] - P_[0], P_[2] - P_[0]); ln = np.linalg.norm(nrm)
            if ln < 1e-9: continue
            nrm = nrm / ln; o = c - np.asarray(P['_pel'], float); o[1] = 0
            if float(nrm @ o) < 0: nrm = -nrm
            u = P_[1] - P_[0]; u = u / (np.linalg.norm(u) + 1e-9); v = np.cross(nrm, u); r_ = 0.022; c = c + nrm * 0.006
            d_ = hd.face([tuple(c + u * r_), tuple(c + v * r_), tuple(c - u * r_), tuple(c - v * r_)], BOX_W)
            if d_: dots.append(d_)
        Q += dots
    tag_nearest(Q, REFS, max_dist=26)
    Q += _helmet(P)
    if spear: Q += _spear(P, spear)
    if arrow is not None: Q += forehead_arrow(P, arrow)
    return Q
def armor_bundle(c, R=None, s=1.0):
    """the yoinked steel breastplate + leggings, clutched as one shiny bundle"""
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    Q = hd.ellip(c + R @ np.array([0, 0.08 * s, 0]), R, (0.2 * s, 0.2 * s, 0.13 * s), 10, 5, STEEL_L)
    for sx in (-1, 1):
        a = c + R @ np.array([sx * 0.09 * s, -0.05 * s, 0.02]); b = a + R @ np.array([sx * 0.12 * s, -0.5 * s, 0.1 * s])
        Q += hd.limb(tuple(a), tuple(b), 0.07 * s, 0.055 * s, STEEL, n=6, m=2)
    Q += hd.ellip(c + R @ np.array([0, -0.08 * s, 0.03]), R, (0.15 * s, 0.07 * s, 0.1 * s), 8, 3, (52, 82, 150))      # the tabard dangling
    return tag([f for f in Q if f], 'metal')
