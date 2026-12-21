"""GIANT CHEESE WHEEL + HIP POUCH (Insert Disc 2, 21 Dec 2026; first used by examples/cheese_pause_dialogue.py).
The RPG pause-menu heal: a big low-poly yellow cheese wheel (orange wax rind band, darker holes on the flat faces) that can be eaten
down wedge by wedge, crumbs, and the knight's tiny leather hip pouch that somehow holds 48 wheels (and a horse).
    from assets.cheese_wheel import cheese_wheel, crumbs, hip_pouch, axis_R
    Q = cheese_wheel(c, R, r=0.26, h=0.15, eaten=0.0)     # R columns = (x, AXIS y, z): the wheel's flat faces point along R[:, 1]
    Q = crumbs(t, t0, c)                                   # a burst of yellow crumbs (emissive bits, gravity)
    Q = hip_pouch(P, k=1.0, open_=0.0)                     # on the knight's right hip (pose dict after hd.human)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
CHEESE = (255, 206, 60); CHEESE_D = (236, 172, 40); CHEESE_IN = (255, 232, 140); HOLE = (206, 148, 30); RIND = (226, 112, 34)
POUCH = (112, 72, 42); POUCH_D = (84, 52, 30); BUCKLE = (220, 190, 90)

def axis_R(axis, up=(0, 1.0, 0)):
    """a 3x3 whose y column = axis (the wheel's flat faces point along it)"""
    y = np.asarray(axis, float); y = y / (np.linalg.norm(y) + 1e-9); u = np.asarray(up, float)
    if abs(float(u @ y)) > 0.95: u = np.array([1.0, 0, 0])
    x = np.cross(u, y); x /= np.linalg.norm(x) + 1e-9; z = np.cross(x, y); return np.column_stack([x, y, z])
def cheese_wheel(c, R=None, r=0.26, h=0.15, eaten=0.0, n=14):
    """eaten 0..1: that share of the wheel (wedges from angle 0) is gone; the cut faces show the pale inside"""
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float); Q = []
    keep0 = int(round(n * min(1.0, max(0.0, eaten))))
    if keep0 >= n: return []
    def P(a, rr, y): return c + R @ np.array([rr * math.cos(a), y, rr * math.sin(a)])
    for j in range(keep0, n):
        a0, a1 = 2 * PI * j / n, 2 * PI * (j + 1) / n
        for y0, y1, rr0, rr1, col in ((-h / 2, -h * 0.18, r * 0.97, r, RIND), (-h * 0.18, h * 0.18, r, r, CHEESE_D), (h * 0.18, h / 2, r, r * 0.97, RIND)):
            f = hd.face([tuple(P(a0, rr0, y0)), tuple(P(a1, rr0, y0)), tuple(P(a1, rr1, y1)), tuple(P(a0, rr1, y1))], col)
            if f: Q.append(f)
        for y, s in ((h / 2, 1), (-h / 2, -1)):                                         # flat faces (fan), holes on every 3rd wedge
            pts = [tuple(c + R @ np.array([0, y, 0])), tuple(P(a0, r * 0.97, y)), tuple(P(a1, r * 0.97, y))]
            f = hd.face(pts if s > 0 else pts[::-1], CHEESE if j % 2 else hd.shade(CHEESE, 0.95))
            if f: Q.append(f)
            if j % 3 == 1:
                am = (a0 + a1) / 2; hc = P(am, r * 0.58, y + s * 0.004); hr = r * 0.12
                hole = [tuple(hc + R @ np.array([hr * math.cos(b), 0, hr * math.sin(b)])) for b in np.linspace(0, 2 * PI, 6, endpoint=False)]
                f = hd.face(hole if s > 0 else hole[::-1], HOLE)
                if f: Q.append(f)
    if keep0 > 0:                                                                        # the two cut faces
        for a in (2 * PI * keep0 / n, 0.0 if keep0 < n else None):
            if a is None: continue
            f = hd.face([tuple(c + R @ np.array([0, -h / 2, 0])), tuple(P(a, r, -h / 2)), tuple(P(a, r, h / 2)), tuple(c + R @ np.array([0, h / 2, 0]))], CHEESE_IN, closed=False)
            if f: Q.append(f)
    return tag(Q, None)
def crumbs(t, t0, c, life=0.55, n=12, r=0.35, seed=0):
    if not (t0 <= t < t0 + life): return []
    u = (t - t0) / life; Q = []; rng = np.random.default_rng(seed); c = np.asarray(c, float)
    for k in range(n):
        v = rng.normal(0, 1, 3); v[1] = abs(v[1]) * 0.8 + 0.3; v = v / (np.linalg.norm(v) + 1e-9)
        p = c + v * r * u + np.array([0, -1.4 * u * u, 0]); s = 0.022 * (1 - 0.5 * u)
        col = CHEESE if k % 3 else CHEESE_IN
        Q.append(dict(hd.face([tuple(p + np.array([-s, 0, 0])), tuple(p + np.array([0, s, 0])), tuple(p + np.array([s, 0, 0])), tuple(p + np.array([0, -s, 0]))], col), emit=True))
    return [q for q in Q if q]
def pouch_pt(P):
    """the pouch centre on the right hip (world)"""
    return np.asarray(P['_pel'], float) + hd.Ry(P['yaw']) @ np.array([0.2, -0.05, 0.05])
def hip_pouch(P, k=1.0, open_=0.0):
    c = pouch_pt(P); R = hd.Ry(P['yaw'])
    Q = hd.bx(tuple(c), R, (0.06 * k, 0.075 * k, 0.05 * k), POUCH)
    fl = c + R @ np.array([0.0, 0.07 * k, 0.0])                                         # the flap (lifts when open_)
    Q += hd.bx(tuple(fl + R @ np.array([0, 0.01 + 0.05 * open_, 0.02 * open_])), R @ hd.Rx(-1.2 * open_), (0.065 * k, 0.012 * k, 0.055 * k), POUCH_D)
    Q += hd.bx(tuple(c + R @ np.array([0.0, 0.02, 0.052 * k])), R, (0.012, 0.012, 0.004), BUCKLE)
    return tag([q for q in Q if q], 'leather')
