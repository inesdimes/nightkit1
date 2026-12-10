"""MEGA ELIXIR - glowing gold-red full-heal bottle (Insert Disc 2, 10 Dec 2026; first used by examples/potion_hoarder.py).
Low-poly (hexagonal, ~34 faces) so 99 of them can lie in a heap. Local frame: origin = the centre of the bottle, +y = towards the cork.
    from assets.mega_elixir import mega_elixir, HEIGHT, RADIUS
    faces = mega_elixir(centre, R, s=1.0, glow=1.0)      # R: 3x3 rotation (columns = local x, y, z in the world)
The body is emissive (it glows in the dark); the gold neck/cap is lit (textured as metal)."""
import math
import numpy as np
from nightkit.engine import quad

PI = math.pi
HEIGHT = 0.27; RADIUS = 0.072
LIQ = (255, 92, 34); LIQ_HI = (255, 240, 214); LIQ_D = (190, 36, 24); GOLD = (255, 214, 96); GOLD_D = (196, 140, 48); STAR = (255, 250, 230)
GLINT = (255, 255, 255)   # v2: white glass glints + bright necks so a heap reads as bottles, not embers
# profile (radius, y) from the bottom up
_PROF = [(0.0, -0.135), (0.062, -0.135), (0.072, -0.11), (0.074, -0.03), (0.064, 0.015), (0.036, 0.05), (0.03, 0.062),
         (0.03, 0.098), (0.044, 0.104), (0.044, 0.135), (0.0, 0.14)]
_NS = 6
def _ring(r, y, a0=0.0): return [np.array([r * math.cos(a0 + 2 * PI * k / _NS), y, r * math.sin(a0 + 2 * PI * k / _NS)]) for k in range(_NS)]
def _col(i, k, glow):
    if i <= 3:                                                         # glass body: liquid, a bright stripe facing one way, darker sides
        c = LIQ_HI if k == 0 else (LIQ_D if (i == 0 or k in (2, 3, 4)) else LIQ)
        return tuple(int(min(255, v * (0.55 + 0.45 * glow))) for v in c), True
    if i == 4: return (GLINT if k == 0 else (LIQ if k % 2 else LIQ_D)), True   # shoulder (a white glint on the lit side)
    return (GOLD if k % 2 else GOLD_D), True                           # neck + cap (v2: emissive gold, reads in the heap)
def mega_elixir(c, R=None, s=1.0, glow=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    rings = [_ring(r * s, y * s) for r, y in _PROF]
    W = lambda p: tuple(c + R @ p)
    Q = []
    for i in range(len(rings) - 1):
        for k in range(_NS):
            a, b = rings[i][k], rings[i][(k + 1) % _NS]; a2, b2 = rings[i + 1][k], rings[i + 1][(k + 1) % _NS]
            col, em = _col(i, k, glow)
            pts = [W(a), W(a2), W(b2), W(b)] if np.linalg.norm(a2 - b2) > 1e-9 else [W(a), W(a2), W(b)]
            if np.linalg.norm(a - b) < 1e-9: pts = [W(a), W(a2), W(b2)]
            q = quad(pts, col, em); q['wind'] = None
            if not em: q['mat'] = 'metal'
            Q.append(q)
    # a small star label on the front (reads as "special item" up close)
    f = W(np.array([0.0, -0.035, RADIUS * 1.04]) * s); d = R @ np.array([0, 0, 1.0])
    u = R @ np.array([0, 1.0, 0]) * 0.026 * s; r = R @ np.array([1.0, 0, 0]) * 0.026 * s
    q = quad([tuple(f + u + d * 0.004), tuple(f + r + d * 0.004), tuple(f - u + d * 0.004), tuple(f - r + d * 0.004)], STAR, True); q['wind'] = None; Q.append(q)
    return Q
def rot(yaw=0.0, tilt=0.0, roll=0.0):
    """rotation: lay the bottle over by tilt (about local z), then roll about its axis, then yaw about world y"""
    cy, sy = math.cos(yaw), math.sin(yaw); ct, st = math.cos(tilt), math.sin(tilt); cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[ct, -st, 0], [st, ct, 0], [0, 0, 1]])
    Rr = np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
    return Ry @ Rz @ Rr
