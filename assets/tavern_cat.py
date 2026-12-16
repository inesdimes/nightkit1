"""TAVERN CAT - the orange tavern cat that sits on a barrel and, when the alarm goes, pulls a tiny dagger (13 Dec 2026; quicksave_impulse).
Blocky low-poly cat: box body, box head with two triangle ears, a curling tail (segments), four short legs; right front paw can hold a dagger.
    from assets.tavern_cat import cat
    Q, head = cat(base, yaw, t, dagger=0.0, s=1.0)    # base = seat point (on the barrel top); dagger 0 = paws down, 1 = paw up with the dagger
"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi

def _poly(Q, pts, col, emit=False, mat=None):
    """append one two-sided polygon (skips a degenerate one)"""
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
FUR = (226, 136, 52); FUR_D = (180, 98, 34); FUR_L = (246, 200, 140); EYE = (120, 210, 80); PUPIL = (16, 16, 16); NOSE = (230, 120, 130)
STEEL = (210, 216, 226); HILT = (90, 60, 36)

def cat(base, yaw, t, dagger=0.0, s=1.0, angry=None):
    b = np.asarray(base, float); R = hd.Ry(yaw); L = lambda p: b + R @ (np.asarray(p, float) * s)
    angry = dagger if angry is None else angry
    breath = 0.004 * math.sin(t * 3.0)
    Q = []
    Q += hd.bx(L((0, 0.11 + breath, -0.04)), R @ hd.Rx(-0.35), (0.075 * s, 0.1 * s, 0.085 * s), FUR)          # sitting body (leans back)
    Q += hd.bx(L((0, 0.1, 0.035)), R @ hd.Rx(-0.35), (0.05 * s, 0.07 * s, 0.02 * s), FUR_L)                     # chest patch
    hc = L((0, 0.255 + breath, 0.02)); Rh = R @ hd.Ry(0.25 * math.sin(t * 0.9)) @ hd.Rx(-0.15 * angry)
    Q += hd.bx(hc, Rh, (0.07 * s, 0.06 * s, 0.06 * s), FUR)
    Q += hd.bx(hc + Rh @ np.array([0, -0.025 * s, 0.055 * s]), Rh, (0.035 * s, 0.022 * s, 0.015 * s), FUR_L)    # muzzle
    Q += hd.bx(hc + Rh @ np.array([0, -0.01 * s, 0.072 * s]), Rh, (0.01 * s, 0.007 * s, 0.004 * s), NOSE)
    for sx in (-1, 1):
        e = hc + Rh @ np.array([sx * 0.032 * s, 0.012 * s, 0.061 * s])
        sq = 0.4 + 0.6 * (1 - angry)
        Q += hd.bx(e, Rh, (0.014 * s, 0.011 * s * sq, 0.002), EYE); Q += hd.bx(e + Rh @ np.array([0, 0, 0.002]), Rh, (0.004 * s, 0.01 * s * sq, 0.002), PUPIL)
        if angry > 0.3: Q += hd.bx(e + Rh @ np.array([-sx * 0.004 * s, 0.017 * s, 0.003]), Rh @ hd.Rz(sx * 0.5), (0.016 * s, 0.003, 0.002), FUR_D)   # angry brow
        ear = [hc + Rh @ np.array([sx * 0.025 * s, 0.055 * s, 0.01 * s]), hc + Rh @ np.array([sx * 0.065 * s, 0.055 * s, 0.0]),
               hc + Rh @ np.array([sx * 0.055 * s, 0.11 * s - 0.02 * s * angry, -0.01 * s])]
        _poly(Q, ear, FUR_D, mat='cloth')
    for sx in (-1, 1): Q += hd.bx(L((sx * 0.05, 0.03, -0.1)), R, (0.035 * s, 0.03 * s, 0.05 * s), FUR)            # haunches
    Q += hd.limb(tuple(L((-0.035, 0.12, 0.04))), tuple(L((-0.035, 0.0, 0.07))), 0.018 * s, 0.016 * s, FUR, n=5, m=1)  # left front leg
    # right front leg: down, or raised with the dagger
    sh = L((0.035, 0.13, 0.04)); paw_dn = L((0.035, 0.0, 0.07)); paw_up = L((0.07, 0.26, 0.1))
    paw = np.asarray(paw_dn) + (np.asarray(paw_up) - np.asarray(paw_dn)) * dagger
    Q += hd.limb(tuple(sh), tuple(paw), 0.018 * s, 0.016 * s, FUR, n=5, m=1)
    if dagger > 0.05:
        d = hd.nz(np.array([0.15, 1.0, 0.25])); d = R @ d
        Q += tag(hd.limb(tuple(paw - d * 0.03 * s), tuple(paw + d * 0.02 * s), 0.008 * s, 0.008 * s, HILT, n=4, m=1), 'wood')
        cr = R @ np.array([1.0, 0, 0])
        Q += tag(hd.limb(tuple(paw + d * 0.02 * s - cr * 0.025 * s), tuple(paw + d * 0.02 * s + cr * 0.025 * s), 0.006 * s, 0.006 * s, (200, 170, 80), n=4, m=1), 'metal')
        bl = [paw + d * 0.025 * s - cr * 0.012 * s, paw + d * 0.025 * s + cr * 0.012 * s, paw + d * 0.13 * s]
        _poly(Q, bl, STEEL, mat='metal')
    # tail curls round the side, swishing (faster when angry)
    pts = []
    for k in range(7):
        u = k / 6; a = 1.2 * u * PI * 0.5 + 0.35 * math.sin(t * (2.0 + 6 * angry) + u * 2)
        pts.append(L((0.09 * math.sin(a) + 0.02, 0.02 + 0.12 * u * (0.4 + angry), -0.14 + 0.1 * math.cos(a) * u)))
    for p0, p1 in zip(pts, pts[1:]): Q += hd.limb(tuple(p0), tuple(p1), 0.016 * s, 0.014 * s, FUR_D, n=4, m=1)
    for f in Q:
        if f.get('mat') is None: f['mat'] = 'cloth'
    return Q, hc
