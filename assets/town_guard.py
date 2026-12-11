"""TOWN GUARD - the sleepy castle guard (Insert Disc 2, 11 Dec 2026).
A stocky guard in a blue-and-yellow tabard over mail, a round kettle helmet that has slid down over his eyes (only the nose and a
drooping moustache show), a tall spear held upright (or leaning on it), and an optional "Zzz" (three emissive Z letters drifting up).
    from assets.town_guard import GUARD, town_guard
    Q = town_guard(P, t, spear='hand' | 'lean' | None, zzz=True)   # P = pose dict (body.Performer.at + base / yaw), like hd.human
Note: the helmet over the eyes is this character's joke (the episodes keep every OTHER character's eyes visible)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest

PI = math.pi
GUARD = hd.spec(h=1.82, build=1.22, skin=(214, 168, 132), hair=(90, 66, 44), hair_style='short', beard=None, eye=(70, 60, 50),
                tunic=(52, 82, 150), tunic2=(230, 190, 60), sleeves='long', skirt=0.34, pants=(120, 120, 130), boots=(66, 52, 40),
                belt=(80, 56, 36), buckle=(200, 170, 90), gloves=(96, 76, 56), collar=(150, 154, 164))
REFS = [((52, 82, 150), 'cloth'), ((230, 190, 60), 'cloth'), ((120, 120, 130), 'metal'), ((66, 52, 40), 'leather'), ((96, 76, 56), 'leather')]
STEEL = (160, 166, 178); STEEL_D = (120, 126, 140); SHAFT = (120, 86, 52); MOUST = (96, 68, 44)

def _helmet(P):
    """a kettle helmet tipped forward over the eyes (brim at nose height)"""
    hc = np.asarray(P['_head'], float); RH = P['_RH']; R = RH @ hd.Rx(0.38)
    top = hc + RH @ np.array([0, 0.02, 0.03])
    Q = hd.lathe(top, R, [(0.0, 0.2), (0.1, 0.18), (0.155, 0.08), (0.165, 0.0)], 10, STEEL)
    Q += hd.lathe(top, R, [(0.165, 0.0), (0.25, -0.03), (0.25, -0.05), (0.16, -0.02)], 12, STEEL_D, cap0=False, cap1=False)
    Q += hd.limb(tuple(top + R @ np.array([0, 0.21, 0])), tuple(top + R @ np.array([0, 0.25, 0])), 0.02, 0.012, STEEL_D, n=4, m=1)
    nose = hc + RH @ np.array([0, -0.05, 0.13])
    for sx in (-1, 1):                                                          # the drooping moustache
        Q += hd.limb(tuple(nose + RH @ np.array([0, -0.03, 0.0])), tuple(nose + RH @ np.array([sx * 0.07, -0.1, -0.01])), 0.018, 0.008, MOUST, n=4, m=1)
    return tag(Q, 'metal')
def _spear(P, mode):
    if mode == 'hand':
        g = np.asarray(P['_rwrist'], float) + np.asarray(P['_rdir'], float) * 0.06
        a = g - np.array([0, 0.95, 0]); b = g + np.array([0, 1.25, 0])
    else:                                                                       # leaning: the spear rests on the shoulder, butt on the floor
        RW = P['_RW']; base = np.asarray(P['base'], float) + hd.Ry(P['yaw']) @ np.array([0.35, 0.0, 0.25])
        a = base; b = base + RW @ np.array([-0.25, 2.15, -0.1])
    d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
    Q = tag(hd.limb(tuple(a), tuple(b), 0.022, 0.022, SHAFT, n=5, m=1), 'wood')
    tip0 = b; tip1 = b + d * 0.32; side = np.cross(d, np.array([1.0, 0, 0])); side = side / (np.linalg.norm(side) + 1e-9)
    Q += tag([hd.face([tuple(tip0 + side * 0.06), tuple(tip1), tuple(tip0 - side * 0.06), tuple(tip0 - d * 0.04)], STEEL)], 'metal')
    Q += tag(hd.bx(tuple(b - d * 0.02), np.column_stack([side, d, np.cross(side, d)]), (0.07, 0.015, 0.02), STEEL_D), 'metal')
    return [f for f in Q if f]
def zzz(P, t):
    """three Z letters drifting up and fading from the helmet (emissive pale blue)"""
    hc = np.asarray(P['_head'], float); Q = []
    for k in range(3):
        u = ((t * 0.45 + k / 3.0) % 1.0); s = 0.05 + 0.06 * u; c = hc + np.array([0.18 + 0.15 * u, 0.3 + 0.55 * u, 0.0])
        pts = [c + np.array([-s, s, 0]), c + np.array([s, s, 0]), c + np.array([-s, -s, 0]), c + np.array([s, -s, 0])]
        col = tuple(int(v * (1 - 0.6 * u)) for v in (200, 220, 255))
        for a, b in ((0, 1), (1, 2), (2, 3)): Q += hd.limb(tuple(pts[a]), tuple(pts[b]), 0.012, 0.012, col, n=3, m=1)
    for f in Q: f['emit'] = True
    return Q
def town_guard(P, t=0.0, spear='hand', zzz_on=True):
    Q = hd.human(GUARD, P); tag_nearest(Q, REFS, max_dist=26)
    Q += _helmet(P)
    if spear: Q += _spear(P, spear)
    if zzz_on: Q += zzz(P, t)
    return Q
