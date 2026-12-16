"""CUBE CHICKEN - the blocky village chicken (Insert Disc 2, 13 Dec 2026; quicksave_impulse).
A white box body with a little tail fan, a box head with a red comb + wattle, a yellow beak, two thin orange legs, box wings.
    from assets.cube_chicken import chicken
    Q = chicken(base, yaw, t, mode='peck' | 'walk' | 'panic' | 'held' | 'still', s=1.0, seed=0)
mode: peck = head bobs to the ground now and then; walk = legs step + body bob; panic = wings flap fast, body hops;
held = legs dangle (it is in someone's arms; base = its centre-bottom); still = frozen (the reset).
Returns faces tagged 'cloth' (feathers) / 'bone' (beak, legs). Head centre for QA: head_point(base, yaw, t, mode, s)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
WHITE = (240, 236, 226); WHITE_D = (206, 200, 188); RED = (220, 40, 40); BEAK = (250, 196, 50); LEG = (232, 150, 50); EYE = (20, 16, 16)

def _hop(t, mode, seed):
    if mode == 'panic': return 0.06 * abs(math.sin(t * 14 + seed))
    if mode == 'walk': return 0.015 * abs(math.sin(t * 9 + seed))
    return 0.0
def _peck(t, mode, seed):
    if mode != 'peck': return 0.0
    u = (t * 0.8 + seed * 0.37) % 1.0                                      # a peck every ~1.25 s
    return math.sin(min(1.0, u / 0.18) * PI) if u < 0.18 else 0.0
def chicken(base, yaw, t, mode='peck', s=1.0, seed=0):
    b = np.asarray(base, float); R = hd.Ry(yaw); h = _hop(t, mode, seed)
    L = lambda p: b + R @ (np.asarray(p, float) * s) + np.array([0, h, 0])
    Q = []
    tilt = 0.25 * math.sin(t * 9 + seed) if mode == 'walk' else (0.3 if mode == 'panic' else 0.0)
    Rb = R @ hd.Rx(-0.05 + 0.1 * math.sin(t * 2 + seed) * (mode == 'peck')) @ hd.Rz(0.08 * tilt)
    Q += hd.bx(L((0, 0.2, 0)), Rb, (0.1 * s, 0.09 * s, 0.13 * s), WHITE)                     # body
    Q += hd.bx(L((0, 0.29, -0.13)), Rb @ hd.Rx(-0.5), (0.07 * s, 0.07 * s, 0.03 * s), WHITE_D)   # tail fan
    flap = (0.9 * abs(math.sin(t * 22 + seed))) if mode == 'panic' else 0.05 * math.sin(t * 3 + seed)
    for sx in (-1, 1):                                                                           # wings (box, hinged at the back top)
        Rw = Rb @ hd.Rz(sx * flap)
        Q += hd.bx(L((sx * 0.105, 0.21, -0.01)) + Rw @ np.array([sx * 0.0, 0.0, 0]), Rw, (0.015 * s, 0.065 * s, 0.1 * s), WHITE_D)
    pk = _peck(t, mode, seed)
    Rh = Rb @ hd.Rx(1.1 * pk)
    hc = L((0, 0.36 - 0.12 * pk, 0.12 + 0.06 * pk))
    Q += hd.bx(hc, Rh, (0.055 * s, 0.065 * s, 0.055 * s), WHITE)                               # head
    Q += hd.bx(hc + Rh @ np.array([0, 0.08 * s, 0.0]), Rh, (0.015 * s, 0.025 * s, 0.04 * s), RED)     # comb
    Q += hd.bx(hc + Rh @ np.array([0, -0.045 * s, 0.06 * s]), Rh, (0.012 * s, 0.025 * s, 0.01 * s), RED)   # wattle
    Q += hd.bx(hc + Rh @ np.array([0, -0.005 * s, 0.075 * s]), Rh, (0.02 * s, 0.015 * s, 0.025 * s), BEAK)  # beak
    for sx in (-1, 1): Q += hd.bx(hc + Rh @ np.array([sx * 0.056 * s, 0.015 * s, 0.02 * s]), Rh, (0.003, 0.012 * s, 0.012 * s), EYE)
    for sx in (-1, 1):                                                                           # legs
        if mode == 'held': a = L((sx * 0.045, 0.12, 0.0)); f = a + R @ np.array([sx * 0.01, -0.12 * s, 0.03 * s])
        else:
            st = 0.05 * math.sin(t * 9 + seed + (0 if sx > 0 else PI)) if mode in ('walk', 'panic') else 0.0
            a = L((sx * 0.045, 0.12, 0.0)); f = b + R @ np.array([sx * 0.045 * s, 0.0, st * s])
        Q += hd.limb(tuple(a), tuple(f), 0.012 * s, 0.01 * s, LEG, n=4, m=1)
        Q += hd.bx(f + R @ np.array([0, 0.005, 0.025 * s]), R, (0.02 * s, 0.005, 0.03 * s), LEG)
    for f_ in Q:
        f_['mat'] = 'cloth' if tuple(f_['col']) in (WHITE, WHITE_D) else 'bone'
    return Q
def head_point(base, yaw, t, mode='peck', s=1.0, seed=0):
    b = np.asarray(base, float); return b + hd.Ry(yaw) @ np.array([0, 0.36 * s, 0.12 * s]) + np.array([0, _hop(t, mode, seed), 0])
