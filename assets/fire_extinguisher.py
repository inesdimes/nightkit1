"""CHUNKY RED PS1 FIRE EXTINGUISHER + clean white foam (Insert Disc 2, 29 Dec 2026; inn_sleep_cure).
    extinguisher(c, R, horn, aim)      # c = centre of the tank, R = its rotation (local y = up); horn = world point of the nozzle hand, aim = spray direction
    foam_jet(t, t0, t1, src, dst)      # src(t) / dst(t) -> world points; chunky white puffs fly the arc and swell
    foam_blobs(P, k, seed)             # foam left on things: P = [(x, y, z)] world points, k = 0..1 size
Foam = soft white low-poly balls and cubes (no noise, no transparency)."""
import math
import numpy as np
from nightkit import hd
from nightkit.fx import hsh
from scenes import kit

PI = math.pi
RED = (214, 36, 34); RED_D = (160, 24, 26); BLACK = (36, 34, 40); STEEL = (176, 180, 188); LABEL = (248, 240, 220); YEL = (250, 206, 60); WHITE = (250, 252, 255); WHITE_D = (222, 232, 244)
def extinguisher(c, R, horn, aim, s=1.0):
    c = np.asarray(c, float); Rs = R * s; W = lambda x, y, z: c + Rs @ np.array([x, y, z]); Q = []
    Q += kit.retag(hd.lathe(W(0, -0.19, 0), R, [(0.082 * s, 0.0), (0.09 * s, 0.02 * s), (0.09 * s, 0.29 * s), (0.06 * s, 0.35 * s), (0.03 * s, 0.37 * s)], 12, RED, colfn=lambda i, j: RED_D if i < 1 or j % 6 == 0 else RED), {}, 'metal')
    Q += kit.retag(hd.lathe(W(0, -0.09, 0), R, [(0.092 * s, 0.0), (0.092 * s, 0.12 * s)], 12, LABEL, colfn=lambda i, j: YEL if j % 6 in (0, 1) else LABEL, cap0=False, cap1=False), {}, None)
    Q += kit.retag(hd.bx(W(0, 0.20, 0), R, (0.03 * s, 0.025 * s, 0.03 * s), STEEL) + hd.bx(W(0, 0.25, 0.03), R @ hd.Rx(-0.2), (0.016 * s, 0.01 * s, 0.075 * s), BLACK) + hd.bx(W(0, 0.225, 0.03), R @ hd.Rx(0.15), (0.016 * s, 0.01 * s, 0.07 * s), BLACK), {}, 'metal')
    horn = np.asarray(horn, float); aim = hd.nz(np.asarray(aim, float)); a = W(0, 0.2, 0.03); b = horn - aim * 0.07; mid = (a + b) / 2 + np.array([0, -0.10, 0]) + (R @ np.array([0, 0, 0.12])); pts = [(1 - u) ** 2 * a + 2 * u * (1 - u) * mid + u * u * b for u in np.linspace(0, 1, 7)]
    for p, r in zip(pts, pts[1:]): Q += hd.limb(p, r, 0.016 * s, 0.016 * s, BLACK, n=6, m=1)
    Q += hd.limb(b, horn + aim * 0.02, 0.018 * s, 0.022 * s, BLACK, n=8, m=1) + hd.limb(horn + aim * 0.02, horn + aim * 0.15, 0.024 * s, 0.055 * s, BLACK, n=10, m=1)
    return Q
def foam_jet(t, t0, t1, src, dst, rate=44, fly=0.26, seed=0):
    Q = []; n = int((t1 - t0) * rate)
    k0 = max(0, int((t - t0 - fly) * rate)); k1 = min(n, int((t - t0) * rate) + 1)
    for k in range(k0, k1):
        tb = t0 + k / rate; u = (t - tb) / fly
        if not 0 <= u < 1: continue
        a = np.asarray(src(tb), float); b = np.asarray(dst(tb), float) + np.array([hsh(k, seed) - 0.5, hsh(k, seed + 1) - 0.5, hsh(k, seed + 2) - 0.5]) * np.array([0.5, 0.2, 0.4]); p = a + (b - a) * u + np.array([0, 0.12 * math.sin(PI * u), 0]); r = 0.022 + 0.062 * u
        if k % 3 == 0: Q += hd.bx(p, hd.Ry(k * 1.3 + 5 * u) @ hd.Rx(k + 4 * u), (r * 0.8, r * 0.8, r * 0.8), WHITE if k % 2 else WHITE_D, emit=True)
        else: Q += hd.ellip(p, np.eye(3), (r, r, r), 7, 4, WHITE if k % 2 else WHITE_D, colfn=lambda i, j, cl: WHITE if cl[1] > -0.2 * r else WHITE_D)
    return Q
def foam_puffs(t, t0, t1, dst, rate=26, life=0.55, seed=5, r1=0.17):
    """the cloud where the jet lands: balls that swell, drift up a little and shrink"""
    Q = []; n = int((t1 - t0) * rate)
    for k in range(max(0, int((t - t0 - life) * rate)), min(n, int((t - t0) * rate) + 1)):
        u = (t - t0 - k / rate) / life
        if not 0 <= u < 1: continue
        p = np.asarray(dst(t0 + k / rate), float) + np.array([(hsh(k, seed) - 0.5) * 0.9, 0.05 + 0.3 * hsh(k, seed + 1) + 0.25 * u, (hsh(k, seed + 2) - 0.5) * 0.6]); r = r1 * (0.55 + 0.45 * hsh(k, seed + 3)) * math.sin(PI * (0.18 + 0.82 * u))
        Q += hd.ellip(p, np.eye(3), (r, r * 0.9, r), 7, 5, WHITE, colfn=lambda i, j, cl: WHITE if cl[1] > -0.1 * r else WHITE_D)
    return Q
def foam_blobs(P, k=1.0, seed=3):
    Q = []
    if k <= 0.02: return Q
    for i, p in enumerate(P):
        r = (0.035 + 0.03 * hsh(i, seed)) * k; Q += hd.ellip(p, hd.Ry(i), (r * 1.25, r * 0.8, r * 1.1), 7, 4, WHITE, colfn=lambda i_, j, cl: WHITE if cl[1] > 0 else WHITE_D)
    return Q
