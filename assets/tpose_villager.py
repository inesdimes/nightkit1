"""T-POSE VILLAGER - the quest giver nobody finished, stuck in a T-pose with a blinking yellow '!' (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift act 3).
    from assets.tpose_villager import tpose_villager, VILLAGER, mark
    Q, P = tpose_villager(base, yaw, t, talk=0.0)   # hd human in a rigid T-pose (only the jaw and eyes move); P = the solved pose (P['_head'])
    mark(c, t)                                      # the quest marker: a fat yellow '!' that bobs and blinks"""
import math
import numpy as np
from nightkit import hd
PI = math.pi
VILLAGER = hd.spec(h=1.74, build=1.0, skin=(222, 178, 140), hair=(170, 130, 70), hair_style='short', eye=(80, 110, 60), beard=(150, 112, 62),
                   tunic=(124, 150, 96), tunic2=(100, 124, 78), skirt=0.28, pants=(110, 86, 62), boots=(70, 50, 36), belt=(90, 64, 40), buckle=(200, 176, 96))
MARK = (255, 214, 40); MARK_D = (200, 150, 20)
def tpose_villager(base, yaw, t, talk=0.0):
    k = VILLAGER['h'] / 1.78
    P = dict(base=tuple(base), yaw=yaw, lean=0.0, eyes='open', mouth='neutral', brow=0.2, head=(0.0, 0.0, 0.0))
    for sd, key in ((1, 'r'), (-1, 'l')):
        P[key + 'h'] = (sd * 0.88 * k, 1.42 * k, 0.0); P[key + 'palm'] = (0, -1.0, 0); P[key + 'grip'] = 0.05
    P['rf'] = (0.13, 0.075, 0.0); P['lf'] = (-0.13, 0.075, 0.0)
    if talk > 0: P['mouth'] = 'open' if (int(t * 9) % 2 == 0) else 'neutral'
    Q = hd.human(VILLAGER, P)
    return Q, P
def mark(c, t, s=1.0):
    c = np.asarray(c, float) + np.array([0, 0.06 * math.sin(t * 3.0), 0])
    on = (int(t * 2.4) % 3) != 2
    col = MARK if on else MARK_D
    Q = hd.bx(c + np.array([0, 0.14 * s, 0]), hd.Ry(t * 1.5), (0.05 * s, 0.13 * s, 0.05 * s), col, emit=True)
    Q += hd.bx(c + np.array([0, -0.08 * s, 0]), hd.Ry(t * 1.5), (0.05 * s, 0.045 * s, 0.05 * s), col, emit=True)
    return Q
