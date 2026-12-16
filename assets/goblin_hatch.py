"""GOBLIN HATCH (Insert Disc 2, 16 Dec 2026; wrong_class_loot) - the backstage floor hatch behind the boss pedestal.
A riveted iron frame round a hole in the floor; one heavy door leaf hinged on the -z edge (opens away from a camera on the +z side); inside, a shaft lit TOXIC GREEN from
below (emissive walls, a ladder on the local -x wall), green seams glowing round the closed leaf, green light rays rising when open.
    from assets.goblin_hatch import hatch, hatch_light, HOLE
    Q = hatch(c, u, t, w=1.3, d=0.9)      # c = centre on the floor (axis-aligned), u = 0 closed .. 1 open (~106 deg)
    L = hatch_light(c, u, t)              # green light tuple (open: strong, closed: a faint seam glow)
The floor of the set must leave the hole (c +- w/2, c +- d/2) open (scenes/boss_vault does)."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
IRON = (58, 60, 66); IRON_D = (38, 40, 46); RIVET = (120, 124, 130); LEAF = (70, 66, 60); LEAF_D = (52, 48, 44)
GLOW = (90, 255, 100); GLOW_D = (34, 130, 46); SEAM = (120, 255, 110); RAY = (70, 210, 80); RUNG = (40, 44, 40)
HOLE = (1.3, 0.9); DEPTH = 1.9

def _q(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(map(float, p)) for p in pts], tuple(int(x) for x in col), emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = None if emit else mat; Q.append(f)
def _box(Q, c, half, col, emit=False, mat=None, R=None):
    b = hd.bx(np.asarray(c, float), np.eye(3) if R is None else R, half, col, emit=emit)
    for f in b: f['mat'] = None if emit else mat
    Q += b
def _mix(a, b, u): return tuple(int(x + (y - x) * max(0.0, min(1.0, u))) for x, y in zip(a, b))
def hatch(c, u, t, w=HOLE[0], d=HOLE[1]):
    c = np.asarray(c, float); Q = []; x0, x1 = c[0] - w / 2, c[0] + w / 2; z0, z1 = c[2] - d / 2, c[2] + d / 2
    ang = 1.85 * u                                                                 # leaf angle about the hinge (local +z edge)
    glow = 0.35 + 0.65 * min(1.0, u * 2.5)                                         # the shaft lights up as the leaf opens
    # ---- the shaft: emissive green walls, brighter at the bottom (backlit from below)
    nb = 5
    for i in range(nb):
        y1 = -DEPTH * i / nb; y0 = -DEPTH * (i + 1) / nb; col = _mix(GLOW_D, GLOW, (i + 1) / nb * glow)
        _q(Q, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], col, emit=True)
        _q(Q, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], col, emit=True)
        _q(Q, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], _mix(col, GLOW_D, 0.25), emit=True)
        _q(Q, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], col, emit=True)
    _q(Q, [(x0, -DEPTH, z0), (x1, -DEPTH, z0), (x1, -DEPTH, z1), (x0, -DEPTH, z1)], _mix(GLOW, (230, 255, 220), 0.3 * glow), emit=True)
    for k in range(7):                                                              # ladder rungs on the -x wall
        y = -0.15 - k * 0.26; _box(Q, (x0 + 0.05, y, c[2]), (0.03, 0.018, d * 0.32), RUNG, mat='metal')
    for sz in (-1, 1): _box(Q, (x0 + 0.05, -DEPTH / 2, c[2] + sz * d * 0.33), (0.025, DEPTH / 2, 0.025), RUNG, mat='metal')
    # ---- the riveted iron frame round the hole (raised 4 cm)
    fw = 0.09; h = 0.04
    _box(Q, (c[0], h / 2, z0 - fw / 2), (w / 2 + fw, h / 2, fw / 2), IRON, mat='metal'); _box(Q, (c[0], h / 2, z1 + fw / 2), (w / 2 + fw, h / 2, fw / 2), IRON, mat='metal')
    _box(Q, (x0 - fw / 2, h / 2, c[2]), (fw / 2, h / 2, d / 2), IRON, mat='metal'); _box(Q, (x1 + fw / 2, h / 2, c[2]), (fw / 2, h / 2, d / 2), IRON, mat='metal')
    for sx in (-1, 1):
        for sz in (-1, 1): _box(Q, (c[0] + sx * (w / 2 + fw / 2), h + 0.012, c[2] + sz * (d / 2 + fw / 2)), (0.022, 0.012, 0.022), RIVET, mat='metal')
    # ---- green seams round the closed leaf (fade as it opens)
    sk = 1.0 - min(1.0, u * 4.0)
    if sk > 0.05:
        sc = _mix(GLOW_D, SEAM, sk); e = 0.018; y = h + 0.004
        for a, b in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1))):
            _q(Q, [(a[0], y, a[1] - e), (b[0], y, b[1] - e), (b[0], y, b[1] + e), (a[0], y, a[1] + e)], sc, emit=True)
        for a, b in (((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))):
            _q(Q, [(a[0] - e, y, a[1]), (a[0] + e, y, a[1]), (b[0] + e, y, b[1]), (b[0] - e, y, b[1])], sc, emit=True)
    # ---- the door leaf (iron-banded planks), hinged at z0 (the far side from a camera behind the pedestal)
    hinge = np.array([c[0], h, z0]); R = hd.Rx(-ang)                               # local leaf: x across, +z from the hinge to the free edge
    def L(p): return hinge + R @ np.asarray(p, float)
    pl = 4; th = 0.05
    for i in range(pl):
        a = x0 + w * i / pl + 0.005; b = x0 + w * (i + 1) / pl - 0.005; xc = (a + b) / 2 - c[0]
        _box(Q, L((xc, th / 2, d / 2)), ((b - a) / 2, th / 2, d / 2), LEAF if i % 2 else LEAF_D, mat='wood', R=R)
    for zz in (0.18, d - 0.18):
        _box(Q, L((0.0, th + 0.01, zz)), (w / 2, 0.012, 0.045), IRON_D, mat='metal', R=R)
    _box(Q, L((0.0, th + 0.03, d - 0.1)), (0.12, 0.02, 0.02), RIVET, mat='metal', R=R)               # pull handle
    for sx in (-1, 1): _box(Q, (c[0] + sx * w * 0.32, h + 0.01, z0 - 0.02), (0.06, 0.03, 0.03), IRON_D, mat='metal')   # hinges
    # ---- light rays rising out of the open hatch
    if u > 0.3:
        k = min(1.0, (u - 0.3) / 0.5)
        for i in range(7):
            xx = x0 + w * (0.12 + 0.76 * ((i * 0.43) % 1.0)); zz = z0 + d * (0.2 + 0.6 * ((i * 0.71) % 1.0))
            hgt = (0.9 + 0.8 * ((i * 0.37) % 1.0)) * k * (0.85 + 0.15 * math.sin(t * 3 + i)); ww = 0.03 + 0.02 * (i % 2)
            a = t * 0.4 + i
            dv = np.array([math.cos(a), 0, math.sin(a)]) * ww
            _q(Q, [np.array([xx, 0.0, zz]) - dv, np.array([xx, 0.0, zz]) + dv, np.array([xx, hgt, zz]) + dv * 0.3, np.array([xx, hgt, zz]) - dv * 0.3], _mix(RAY, GLOW_D, 0.3 * (i % 3) / 2), emit=True)
    return Q
def hatch_light(c, u, t):
    c = np.asarray(c, float); k = 0.6 + 6.5 * min(1.0, u * 1.6)
    return ((float(c[0]), 0.9, float(c[2])), (110, 255, 120), float(k * (1.0 + 0.05 * math.sin(t * 7))))
def leaf_edge(c, u, w=HOLE[0], d=HOLE[1]):
    """world centre of the leaf's free edge (for camera / QA checks)"""
    c = np.asarray(c, float); hinge = np.array([c[0], 0.04, c[2] - d / 2]); return hinge + hd.Rx(-1.85 * u) @ np.array([0, 0.05, d])
