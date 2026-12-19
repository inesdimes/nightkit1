"""RUSTY BUCKET HELM (Insert Disc 2, 18 Dec 2026; character_helmet): an absurdly ugly, dented, crooked rusty grey tin bucket worn
upside-down over the whole head - two eye-slits (the LEFT one ~2 cm higher), rust blotches, a rivet seam, a bent wire handle that
swings, a dent on the crown. +2 DEF.
    from assets.rusty_bucket_helm import bucket_on_head, bucket_free, BUCKET_H
    bucket_on_head(P, t, wobble=0.0, lift=0.0)   # after the hero's hd.human / knight (needs P['_head'], P['_RH']); lift = metres it is raised off
    bucket_free(c, R, t)                          # the same bucket anywhere: c = centre of the closed end (top when worn), R: local y = up when worn
Local frame (worn): y up (the closed bottom of the bucket is the top of the helm), z = forward (the eye-slits), x = the hero's right."""
import math
import numpy as np
from nightkit import hd
from nightkit.engine import quad

PI = math.pi
TIN = (132, 134, 130); TIN_D = (100, 102, 100); TIN_L = (158, 160, 154); RUST = (150, 84, 46); RUST_D = (112, 60, 34); SLIT = (12, 10, 10)
BUCKET_H = 0.34; R_TOP = 0.128; R_BOT = 0.158; NSEG = 12
def _q(pts, col, emit=False, mat='metal'):
    f = quad([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit); f['wind'] = None; f['mat'] = None if emit else mat; return f
def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _shape():
    """local vertices: rings from the open rim (y = -BUCKET_H + top) to the closed top; dents baked in"""
    rings = []
    for j, (y, r) in enumerate(((-BUCKET_H + 0.04, R_BOT), (-BUCKET_H * 0.66 + 0.04, R_BOT * 0.93 + R_TOP * 0.07), (-BUCKET_H * 0.33 + 0.04, R_TOP * 0.55 + R_BOT * 0.45),
                                 (0.04, R_TOP))):
        ring = []
        for i in range(NSEG):
            a = 2 * PI * i / NSEG; dent = 1.0 - 0.07 * (_h(i * 7 + j, 2) > 0.7) - 0.05 * (i == 3 and j in (1, 2))
            ring.append(np.array([r * dent * math.sin(a), y + 0.008 * (_h(i, j) - 0.5), r * dent * math.cos(a)]))
        rings.append(ring)
    return rings
RINGS = _shape()
def _faces(L, swing=0.0):
    """L(local point) -> world; returns the faces"""
    Q = []; n = NSEG
    for j in range(len(RINGS) - 1):
        for i in range(n):
            a, b = RINGS[j][i], RINGS[j][(i + 1) % n]; c, d = RINGS[j + 1][(i + 1) % n], RINGS[j + 1][i]
            col = RUST if (_h(i * 3 + j, 5) > 0.72) else (TIN if (i + j) % 2 else TIN_D)
            if j == 0 and i in (5, 6, 7): col = RUST_D
            Q.append(_q([L(a), L(b), L(c), L(d)], col))
            Q.append(_q([L(d), L(c), L(b), L(a)], hd.shade(TIN_D, 0.5)))                          # inside
    top = RINGS[-1]; cen = np.array([0.0, 0.04 + 0.012, 0.0])
    for i in range(n):
        Q.append(_q([L(top[i]), L(top[(i + 1) % n]), L(cen + np.array([0.0, -0.022 * (i in (1, 2)), 0.0]))], TIN_L if i % 3 else RUST))   # dented crown
    rim = RINGS[0]                                                                                  # rolled rim
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]; o = 1.06
        Q.append(_q([L(a * [o, 1, o] + [0, 0.012, 0]), L(b * [o, 1, o] + [0, 0.012, 0]), L(b * [o, 1, o] - [0, 0.008, 0]), L(a * [o, 1, o] - [0, 0.008, 0])], TIN_L))
    # eye-slits on the front (z+): the hero's LEFT slit (x < 0) ~2 cm higher -> crooked stare
    for sd, dy in ((1, 0.0), (-1, 0.021)):
        cx = sd * 0.046; cy = -0.155 + dy; w, h = 0.036, 0.011; z = R_BOT * 0.93 * 0.985 + 0.003
        tilt = 0.12 * sd
        pts = [np.array([cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt), 0.0]) for x, y in ((-w, h), (w, h), (w, -h), (-w, -h))]
        Q.append(_q([L(p + [0, 0, z - 0.25 * (p[0] ** 2) / 0.15]) for p in pts], SLIT, mat=None))
    for k in range(5):                                                                              # rivet seam down the back
        y = -BUCKET_H + 0.08 + 0.055 * k; p = np.array([0.0, y, -(R_TOP + (R_BOT - R_TOP) * (0.04 - y) / BUCKET_H) - 0.003]); s = 0.009
        Q.append(_q([L(p + [-s, s, 0]), L(p + [s, s, 0]), L(p + [s, -s, 0]), L(p + [-s, -s, 0])][::-1], TIN_L))
    # bent wire handle: lugs at the sides near the rim, hangs down + swings
    for sd in (1, -1):
        p = np.array([sd * R_BOT * 0.99, -BUCKET_H + 0.1, 0.0]); s = 0.012
        Q.append(_q([L(p + [0, s, -s]), L(p + [0, s, s]), L(p + [0, -s, s]), L(p + [0, -s, -s])][::sd], TIN_D))
    pts = []
    for k in range(9):
        u = k / 8; a = PI * u; r = R_BOT * 1.02
        y = -BUCKET_H + 0.1 - 0.17 * math.sin(a) * math.cos(swing) - 0.02 * (u > 0.6)
        pts.append(np.array([r * math.cos(a), y, 0.17 * math.sin(a) * math.sin(swing) + 0.01]))
    for a, b in zip(pts, pts[1:]):
        d = b - a; sd_ = np.array([0, 0, 0.006]) if abs(d[2]) < abs(d[1]) else np.array([0, 0.006, 0])
        Q.append(_q([L(a - sd_), L(b - sd_), L(b + sd_), L(a + sd_)], (90, 92, 92)))
        Q.append(_q([L(a + sd_), L(b + sd_), L(b - sd_), L(a - sd_)], (90, 92, 92)))
    return Q
CROOK = (0.13, 0.08)                                     # (roll, yaw) of the crooked fit
def bucket_on_head(P, t, wobble=0.0, lift=0.0):
    """worn: the closed end sits 4 cm above the skull top, crooked; wobble 0..1 = a clanky shake (nods)"""
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); k = 1.84 / 1.78
    roll = CROOK[0] + 0.12 * wobble * math.sin(t * 22); yaw = CROOK[1] + 0.06 * wobble * math.sin(t * 17 + 1)
    R = RH @ hd.Ry(yaw) @ hd.Rz(roll); top = hc + RH @ np.array([0.0, 0.118 * k + 0.015, -0.004]) + np.array([0, lift, 0])
    def L(p): return top + R @ np.asarray(p, float)
    return _faces(L, swing=0.35 * math.sin(t * 3.1) + 0.6 * wobble * math.sin(t * 9))
def bucket_free(c, R, t, swing=None):
    c = np.asarray(c, float); R = np.asarray(R, float)
    def L(p): return c + R @ np.asarray(p, float)
    return _faces(L, swing=0.4 * math.sin(t * 4) if swing is None else swing)
