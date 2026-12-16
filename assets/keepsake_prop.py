"""KEEPSAKE - Punch's orange orangutan plush (Insert Disc 2, 16 Dec 2026; punch_true_ending). Generic shaggy orange plush ape, no brand.
Long floppy arms (they wrap round Punch's neck in a hug, drape over his shoulders on his back, or dangle), short legs, a tan face
with two black button eyes and a stitched smile. About Punch's own size, like the real one.

    from assets.keepsake_prop import plush
    Q, info = plush(c, R, arms=None, t=0.0, scale=1.0, sit=False)
        c = belly centre (world), R = 3x3 rotation (local +y = up to the head, +z = the plush's front / face)
        arms = None (dangle, gentle sway) or (left_target, right_target) world points the paws reach for
        sit = True: legs forward (the plush sitting on the ground / a rock)
    info: head (world), hands (l, r)"""
import math
import numpy as np
from nightkit import hd

PI = math.pi
OR = (224, 118, 46); OR_D = (184, 86, 32); OR_L = (244, 156, 76); FACE = (188, 128, 96); FACE_D = (150, 98, 74); BTN = (20, 14, 12)
PAD = (150, 92, 62)

def _ellip(c, R, rad, nu, nv, col, colfn=None, mat='fur'):
    Q = hd.ellip(np.asarray(c, float), R, rad, nu, nv, col, colfn=colfn)
    for f in Q: f['mat'] = mat
    return Q
def _limb(a, b, ra, rb, col, n=6, m=2, mat='fur'):
    Q = hd.limb(tuple(map(float, a)), tuple(map(float, b)), ra, rb, col, n=n, m=m)
    for f in Q: f['mat'] = mat
    return Q
def _shag(i, j, cl): return (OR, OR_D, OR_L)[(i * 3 + j) % 3] if j % 2 == 0 else OR
def plush(c, R, arms=None, t=0.0, scale=1.0, sit=False):
    c = np.asarray(c, float); s = scale; L = lambda p: c + R @ (np.asarray(p, float) * s)
    Q = []
    # body (pear shape) + shaggy chest
    Q += _ellip(L((0, 0.0, 0)), R, (0.068 * s, 0.085 * s, 0.058 * s), 9, 6, OR, colfn=_shag)
    Q += _ellip(L((0, -0.01, 0.035)), R, (0.04 * s, 0.05 * s, 0.03 * s), 7, 4, OR_L)
    # head: round, wide cheek pads (flanged orangutan look, kept soft), tan face, button eyes, stitched smile
    hc = L((0, 0.125, 0.005))
    Q += _ellip(hc, R, (0.058 * s, 0.054 * s, 0.052 * s), 10, 6, OR, colfn=_shag)
    Q += _ellip(L((0, 0.118, 0.036)), R, (0.04 * s, 0.042 * s, 0.024 * s), 8, 5, FACE, mat='cloth')
    Q += _ellip(L((0, 0.102, 0.054)), R, (0.024 * s, 0.016 * s, 0.014 * s), 7, 4, hd.mix(FACE, (230, 190, 160), 0.35), mat='cloth')
    fn = R @ np.array([0, 0.05, 1.0]); up = R @ np.array([0, 1.0, 0])
    for sx in (-1, 1):
        Q += hd.decal(L((sx * 0.016, 0.13, 0.0605)), fn, up, 0.009 * s, 0.009 * s, BTN)
        e = hd.decal(L((sx * 0.016 + 0.002, 0.1325, 0.0615)), fn, up, 0.003 * s, 0.003 * s, (240, 240, 230), emit=True); Q += e
    for k in range(5):                                                       # stitched smile
        x0 = -0.012 + 0.006 * k; y0 = 0.094 + 0.004 * ((x0 / 0.012) ** 2)
        Q += hd.decal(L((x0, y0, 0.0672)), R @ np.array([0, -0.3, 1.0]), up, 0.0035 * s, 0.0016 * s, FACE_D)
    for k, (dx, dy, dz) in enumerate(((0, 0.05, -0.005), (0.022, 0.044, -0.012), (-0.022, 0.044, -0.012))):   # messy hair tufts on top
        a = hc + R @ np.array([dx, dy, dz]) * s; tip = hc + R @ np.array([dx * 1.5, dy + 0.02, dz - 0.015]) * s
        Q += _limb(a, tip, 0.012 * s, 0.004 * s, OR_D, n=5, m=1)
    for sx in (-1, 1): Q += _ellip(L((sx * 0.056, 0.13, 0.0)), R, (0.01 * s, 0.014 * s, 0.01 * s), 6, 3, FACE_D, mat='cloth')   # tiny ears
    # long floppy arms (2 segments, soft) - to targets or dangling
    hands = {}
    for side, sx in (('l', -1), ('r', 1)):
        sh = L((sx * 0.062, 0.05, 0.0))
        if arms is not None:
            tgt = np.asarray(arms[0 if side == 'l' else 1], float)
            el, wr = hd.ik2(sh, tgt, 0.085 * s, 0.085 * s, R @ np.array([sx * 0.4, -1.0, -0.6]))
        else:
            sway = 0.012 * math.sin(t * 1.6 + sx)
            el = sh + R @ np.array([sx * 0.025, -0.075, 0.01]) * s + np.array([sway, 0, 0]); wr = el + np.array([sx * 0.005 * s + sway, -0.08 * s, 0.01 * s])
        Q += _limb(sh, el, 0.021 * s, 0.018 * s, OR); Q += _limb(el, wr, 0.018 * s, 0.017 * s, OR)
        d = hd.nz(wr - el); u_, v_ = hd.frame_for(d, R @ np.array([0, 0, 1.0]))
        Q += _ellip(wr + d * 0.012 * s, np.stack([u_, d, v_], 1), (0.02 * s, 0.02 * s, 0.016 * s), 7, 4, PAD, mat='cloth')
        for k in range(2):                                                    # shaggy tufts on the arm
            a = sh + (el - sh) * (0.3 + 0.4 * k); Q += _limb(a, a + R @ np.array([sx * 0.02, -0.012, -0.01]) * s, 0.009 * s, 0.002 * s, OR_D, n=4, m=1)
        hands[side] = wr
    # short legs
    for sx in (-1, 1):
        hp = L((sx * 0.035, -0.07, 0.01))
        ft = L((sx * 0.045, -0.085, 0.11)) if sit else L((sx * 0.04, -0.155, 0.02)) + np.array([0, 0, 0.004 * math.sin(t * 1.3 + sx)])
        Q += _limb(hp, ft, 0.022 * s, 0.019 * s, OR)
        Q += _ellip(ft, R, (0.019 * s, 0.017 * s, 0.022 * s), 7, 4, PAD, mat='cloth')
    return Q, dict(head=hc, hands=hands)
