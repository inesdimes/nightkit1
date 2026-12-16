"""SAVE FLOPPY - the big glowing blue PS1-era save icon (a 3.5" floppy disk) that spins over a hero's head when he quicksaves
(Insert Disc 2, 13 Dec 2026; quicksave_impulse). Emissive (reads in daylight), a white label, a silver shutter, a glow ring.
    from assets.save_floppy import floppy
    Q = floppy(c, t, t0, s=1.0, k=1.0)     # c = centre; spins from t0 (pops in over 0.15 s); k = brightness/size multiplier 0..1"""
import math
import numpy as np
from nightkit import hd

PI = math.pi

def _poly(Q, pts, col, emit=False, mat=None):
    """append one two-sided polygon (skips a degenerate one)"""
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
BLUE = (60, 130, 255); BLUE_D = (30, 80, 210); LABEL = (246, 246, 250); SHUT = (200, 206, 220); SHUT_D = (130, 136, 150); GLOW = (150, 200, 255)

def floppy(c, t, t0, s=1.0, k=1.0):
    if t < t0 or k <= 0.01: return []
    u = min(1.0, (t - t0) / 0.15); pop = 1.0 + 0.35 * math.sin(PI * u) if u < 1 else 1.0
    sc = s * u * pop * k
    c = np.asarray(c, float) + np.array([0, 0.03 * math.sin((t - t0) * 5.0), 0])
    R = hd.Ry((t - t0) * 4.2) @ hd.Rx(0.12)
    L = lambda p: c + R @ (np.asarray(p, float) * sc)
    Q = []
    Q += hd.bx(L((0, 0, 0)), R, (0.14 * sc, 0.14 * sc, 0.012 * sc), BLUE, emit=True)
    for sz in (-1, 1):
        Q += hd.bx(L((0.0, 0.045, sz * 0.013)), R, (0.1 * sc, 0.08 * sc, 0.002), LABEL, emit=True)              # label (both faces)
        Q += hd.bx(L((0.02, -0.095, sz * 0.013)), R, (0.07 * sc, 0.045 * sc, 0.002), SHUT, emit=True)           # metal shutter
        Q += hd.bx(L((0.045, -0.095, sz * 0.0145)), R, (0.016 * sc, 0.03 * sc, 0.001), SHUT_D, emit=True)       # shutter window
        for j in range(3): Q += hd.bx(L((0.0, 0.085 - j * 0.03, sz * 0.0148)), R, (0.075 * sc, 0.003, 0.001), (150, 170, 220), emit=True)   # label lines
    # glow ring (flat star burst behind)
    g = (t - t0) * 3.0
    for i in range(8):
        a = i * PI / 4 + g; p0 = c + np.array([math.cos(a), math.sin(a), 0]) * 0.17 * sc; p1 = c + np.array([math.cos(a), math.sin(a), 0]) * 0.27 * sc
        w = np.array([-math.sin(a), math.cos(a), 0]) * 0.018 * sc
        _poly(Q, [p0 - w, p0 + w, p1], GLOW, emit=True)
    for f in Q: f['mat'] = None
    return Q
