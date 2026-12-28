"""SUNLIT CREAM-MARBLE & EMERALD-CRYSTAL TREASURE VAULT EXIT - modular set (Insert Disc 2, 28 Dec 2026; first used by overencumbered_401).
Palette: bright CREAM marble, EMERALD crystal pillars + clusters, thin gold trim, blue daylight. One side of the hall is an open arcade
(tall round arches onto a blue sky and green hills, sun patches on the floor); the far end is the big sunlit stone EXIT archway with a
MAX LOAD: 400 LB plate over it; behind the hero (z < 0) lies the vault: gold heaps, chests and a big emerald cluster.

World: floor y = 0, x in [-XW, XW], z in [ZB, EXIT_Z]; the emerald runner (|x| < 0.95) leads to EXIT_C.
    import scenes.crystal_vault_exit as CV
    CV.static() / CV.dynamic(t) / CV.lights(t) / CV.FOG / CV.FOG_RANGE / CV.AMBIENT / CV.DECALS / CV.CAMS['9x16'][...]
    CV.PILLARS = [(x, z)], CV.PILLAR_R, CV.crystal(base, d, h, r) reusable shard
Stills: python tools/scene_catalog.py crystal_vault_exit"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'crystal_vault_exit'
PALETTE = 'bright cream marble + emerald crystal, thin gold trim, blue daylight through tall arches'
FL_A = (214, 204, 184); FL_B = (184, 170, 146); WALL = (204, 193, 172); WALL_D = (194, 182, 160); PIER = (218, 208, 190); TRIM = (214, 170, 78)
RUN_A = (30, 112, 80); RUN_B = (24, 96, 68); EM = (30, 150, 100); EM_L = (96, 214, 158); EM_D = (18, 112, 76); GOLD = (244, 196, 70); GOLD_D = (196, 142, 40)
WOOD = (134, 86, 50); SKY = (120, 190, 244); SKY_H = (206, 232, 250); HILL = (112, 178, 96); HILL_D = (86, 152, 84); SUN = (255, 246, 214)
FOG = (232, 238, 236); FOG_RANGE = (16.0, 44.0); AMBIENT = 0.40
XW, ZB, EXIT_Z, HT = 3.3, -5.4, 12.0, 5.0
EXIT_C = np.array([0.0, 0.0, EXIT_Z]); EXIT_W, EXIT_H = 2.6, 2.5                    # opening width, height of the straight jamb (+ a half round)
ARCH_Z = [-3.6, -0.8, 2.0, 4.8, 7.6, 10.2]; ARCH_W, ARCH_H = 1.9, 2.5               # the arcade in the wall x = -XW
PILLAR_R = 0.27; PILLARS = [(x, z) for z in (-2.6, 0.55, 3.9, 7.2, 10.4) for x in (-2.15, 2.15)]
SIGN_C = (0.0, 4.34, EXIT_Z - 0.1)

def _arc(w, n=8): return [(w / 2 * math.cos(PI * k / n), w / 2 * math.sin(PI * k / n)) for k in range(n + 1)]
def crystal(base, d, h, r, col=EM, n=6, tip=0.28, emit_edge=True):
    """a faceted shard: hexagonal prism from base along d, pointed end, light and dark facets + one glowing facet"""
    b = np.asarray(base, float); d = hd.nz(np.asarray(d, float)); F = hd.frame_for(d, (0.3, 0.1, 1.0)); u, v = (np.asarray(F[0], float), np.cross(d, np.asarray(F[0], float)))
    tones = (hd.shade(col, 1.12), hd.shade(col, 0.72), col, hd.shade(col, 0.86), EM_L if col == EM else hd.shade(col, 1.4), hd.shade(col, 0.62)); Q = []
    ring = lambda s, rr: [b + d * s + (u * math.cos(2 * PI * k / n) + v * math.sin(2 * PI * k / n)) * rr for k in range(n)]
    lo, hi, tp = ring(0.0, r * 0.9), ring(h * (1 - tip), r), b + d * h
    for k in range(n):
        j = (k + 1) % n; c = tones[k % 6]; Q.append(q([lo[k], lo[j], hi[j], hi[k]], c, emit=emit_edge and k % 6 == 4)); Q.append(q([hi[k], hi[j], tp, tp], hd.shade(c, 1.12), emit=emit_edge and k % 6 == 4))
    return Q
def pillar(x, z):
    """an emerald crystal column between a marble plinth and a marble capital, gold rings"""
    Q = box(x - 0.33, x + 0.33, 0, 0.3, z - 0.33, z + 0.33, PIER, mat=None) + box(x - 0.3, x + 0.3, 0.3, 0.38, z - 0.3, z + 0.3, TRIM, mat='metal')
    tones = (hd.shade(EM, 1.1), hd.shade(EM, 0.74), EM, hd.shade(EM, 0.88), EM_L, hd.shade(EM, 0.66)); y0, y1 = 0.38, HT - 0.75
    for k in range(6):
        a0, a1 = PI * k / 3 + 0.26, PI * (k + 1) / 3 + 0.26; p, r = (math.cos(a0), math.sin(a0)), (math.cos(a1), math.sin(a1)); R_ = PILLAR_R
        ym = y0 + (y1 - y0) * (0.35 + 0.3 * ((k * 0.37 + z * 0.13) % 1.0))
        for ya, yb, kk in ((y0, ym, 1.0), (ym, y1, 1.16)):
            Q.append(q([(x + R_ * p[0], ya, z + R_ * p[1]), (x + R_ * r[0], ya, z + R_ * r[1]), (x + R_ * r[0], yb, z + R_ * r[1]), (x + R_ * p[0], yb, z + R_ * p[1])], hd.shade(tones[k], kk), emit=k == 4))
    return Q + box(x - 0.36, x + 0.36, y1, y1 + 0.08, z - 0.36, z + 0.36, TRIM, mat='metal') + box(x - 0.44, x + 0.44, y1 + 0.08, HT, z - 0.44, z + 0.44, PIER, mat=None)
def _arch_wall_x(x, z0, z1, wc, depth):
    """the wall x = const with round-arched openings at ARCH_Z (piers + spandrels + the inner reveal, depth to the outside)"""
    Q = []; edges = [z0]
    for c in ARCH_Z: edges += [c - ARCH_W / 2, c + ARCH_W / 2]
    edges.append(z1)
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a > 0.01: Q += kit.wall_x(x, a, b, 0, HT, 1.0, 1.0, wc, None)
    top = ARCH_H + ARCH_W / 2
    for c in ARCH_Z:
        Q += kit.wall_x(x, c - ARCH_W / 2, c + ARCH_W / 2, top, HT, 1.0, 1.0, wc, None); P = _arc(ARCH_W)
        for (az, ay), (bz, by) in zip(P, P[1:]):
            Q.append(q([(x, ARCH_H + ay, c + az), (x, ARCH_H + by, c + bz), (x, top, c + bz), (x, top, c + az)], WALL, mat=None))
            Q.append(q([(x, ARCH_H + ay, c + az), (x - depth, ARCH_H + ay, c + az), (x - depth, ARCH_H + by, c + bz), (x, ARCH_H + by, c + bz)], SUN if ay > 0.6 else PIER, mat=None))
            Q.append(q([(x + 0.03, ARCH_H + ay * 1.0, c + az), (x + 0.03, ARCH_H + by, c + bz), (x + 0.03, ARCH_H + by * 1.1, c + bz * 1.1), (x + 0.03, ARCH_H + ay * 1.1, c + az * 1.1)], TRIM, mat='metal'))
        for s in (-1, 1):
            zz = c + s * ARCH_W / 2; Q.append(q([(x, 0, zz), (x - depth, 0, zz), (x - depth, ARCH_H, zz), (x, ARCH_H, zz)], PIER, mat=None))
        Q += box(x - depth, x + 0.02, 0, 0.42, c - ARCH_W / 2, c + ARCH_W / 2, PIER, mat=None)                      # a low sill
        Q.append(q([(x + 0.35, 0.008, c - 0.75), (x + 0.35, 0.008, c + 0.85), (x + 2.0, 0.008, c + 1.35), (x + 2.0, 0.008, c - 0.25)], (255, 248, 224), emit=True))   # sun patch
    return Q
def _exit_wall(wc):
    Q = []; x0, x1 = -EXIT_W / 2, EXIT_W / 2; top = EXIT_H + EXIT_W / 2; z = EXIT_Z
    Q += kit.wall_z(z, -XW, x0, 0, HT, 1.0, 1.0, wc, None) + kit.wall_z(z, x1, XW, 0, HT, 1.0, 1.0, wc, None) + kit.wall_z(z, x0, x1, top, HT, 1.0, 1.0, wc, None)
    P = _arc(EXIT_W, 10)
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        Q.append(q([(ax, EXIT_H + ay, z), (bx, EXIT_H + by, z), (bx, top, z), (ax, top, z)], WALL, mat=None))
        Q.append(q([(ax, EXIT_H + ay, z - 0.12), (bx, EXIT_H + by, z - 0.12), (bx * 1.16, EXIT_H + by * 1.16, z - 0.12), (ax * 1.16, EXIT_H + ay * 1.16, z - 0.12)], PIER, mat=None))
    for s in (-1, 1): Q += box(s * EXIT_W / 2, s * (EXIT_W / 2 + 0.22), 0, EXIT_H, z - 0.16, z, PIER, mat=None)
    return Q
def _heap(c, r, h, seed):
    """a gold heap: a low cone of coins with jittered facets + loose coins and gems"""
    rng = np.random.default_rng(seed); c = np.asarray(c, float); Q = []; n = 10; rr = [1.0, 0.62, 0.25]; hh = [0.0, 0.55, 0.92]
    R = [[c + np.array([math.cos(2 * PI * k / n) * r * f * rng.uniform(0.86, 1.12), h * y, math.sin(2 * PI * k / n) * r * f * rng.uniform(0.86, 1.12)]) for k in range(n)] for f, y in zip(rr, hh)]
    for a, b in zip(R, R[1:]):
        for k in range(n): Q.append(q([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], GOLD if rng.random() < 0.6 else GOLD_D, mat='metal'))
    for k in range(n): Q.append(q([R[-1][k], R[-1][(k + 1) % n], c + (0, h, 0), c + (0, h, 0)], GOLD, mat='metal'))
    for k in range(7):
        a = rng.uniform(0, 2 * PI); u = rng.uniform(0.35, 0.9); p = c + np.array([math.cos(a) * r * u, h * (1 - u) + 0.05, math.sin(a) * r * u])
        Q += crystal(p, (rng.uniform(-0.5, 0.5), 1, rng.uniform(-0.5, 0.5)), 0.16, 0.05, col=EM if k % 3 else (224, 60, 84), n=4, emit_edge=False)
    return Q
def _chest(c, yaw):
    c = np.asarray(c, float); R = hd.Ry(yaw); Q = kit.obox(c + (0, 0.2, 0), yaw, (0.42, 0.2, 0.28), WOOD, mat='wood')
    for x in (-0.3, 0.3): Q += kit.obox(c + R @ np.array([x, 0.2, 0]), yaw, (0.04, 0.21, 0.29), TRIM, mat='metal')
    Q += kit.obox(c + (0, 0.42, 0), yaw, (0.38, 0.05, 0.24), GOLD, mat='metal') + kit.obox(c + R @ np.array([0, 0.62, -0.3]), yaw, (0.42, 0.2, 0.05), hd.shade(WOOD, 0.85), mat='wood')
    return Q
def cluster(c, s, seed=0):
    rng = np.random.default_rng(seed); c = np.asarray(c, float); Q = crystal(c, (0.05, 1, 0.02), 1.5 * s, 0.2 * s)
    for k in range(5):
        a = 2 * PI * k / 5 + rng.uniform(-0.2, 0.2); Q += crystal(c + np.array([math.cos(a), 0, math.sin(a)]) * 0.16 * s, (math.cos(a) * 0.6, 1, math.sin(a) * 0.6), s * rng.uniform(0.6, 1.05), 0.12 * s)
    return Q
def outside():
    """sky, hills and a sunlit path beyond the arches and the exit (emissive: no lights out there)"""
    Q = []
    def sky(p0, p1, ys):
        for (ya, ca), (yb, cb) in zip(ys, ys[1:]): Q.append(q([(p0[0], ya, p0[1]), (p1[0], ya, p1[1]), (p1[0], yb, p1[1]), (p0[0], yb, p0[1])], tuple((a + b) // 2 for a, b in zip(ca, cb)), emit=True))
    ys = [(-2, SKY_H), (1.5, SKY_H), (4, (170, 216, 248)), (8, SKY), (16, (92, 168, 236))]
    sky((-13, -14), (-13, 30), ys); sky((-13, 30), (13, 30), ys)
    for z0, h, c in ((-12, 1.5, HILL), (-6, 2.3, HILL_D), (0, 1.7, HILL), (6, 2.5, HILL_D), (12, 1.9, HILL), (19, 2.4, HILL_D)):
        P = [(z0 + 9 * (k / 6.0 - 0.5) * 1.3, h * math.sin(PI * k / 6.0)) for k in range(7)]
        for (a, ya), (b, yb) in zip(P, P[1:]): Q.append(q([(-12, -1, a), (-12, -1, b), (-12, yb, b), (-12, ya, a)], c, emit=True))
    for x0, h, c in ((-7, 2.0, HILL_D), (0, 1.5, HILL), (7, 2.3, HILL_D)):
        P = [(x0 + 11 * (k / 6.0 - 0.5), h * math.sin(PI * k / 6.0)) for k in range(7)]
        for (a, ya), (b, yb) in zip(P, P[1:]): Q.append(q([(a, -1, 28), (b, -1, 28), (b, yb, 28), (a, ya, 28)], c, emit=True))
    Q.append(q([(-13, -0.03, EXIT_Z), (13, -0.03, EXIT_Z), (13, -0.03, 29), (-13, -0.03, 29)], (136, 196, 108), emit=True))
    Q.append(q([(-0.9, -0.015, EXIT_Z), (0.9, -0.015, EXIT_Z), (0.5, -0.015, 27), (-0.5, -0.015, 27)], (238, 220, 170), emit=True))
    Q.append(q([(-13, -0.03, ZB), (-XW, -0.03, ZB), (-XW, -0.03, EXIT_Z), (-13, -0.03, EXIT_Z)], (136, 196, 108), emit=True))
    return Q
def veins():
    rng = np.random.default_rng(12); Q = []; c = (186, 166, 132)
    for k in range(46):
        x = rng.uniform(-XW + 0.2, XW - 0.2); z = rng.uniform(ZB + 0.3, EXIT_Z - 0.5)
        if abs(x) < 1.15: continue
        a = rng.uniform(0, PI); w = 0.012
        for j in range(3):
            L = rng.uniform(0.15, 0.4); x1, z1 = x + L * math.cos(a), z + L * math.sin(a)
            if abs(x1) < XW - 0.05 and abs(x1) > 0.98: Q.append(q([(x - w, 0.004, z), (x + w, 0.004, z + w), (x1 + w, 0.004, z1 + w), (x1 - w, 0.004, z1)], c))
            x, z = x1, z1; a += rng.uniform(-0.8, 0.8)
    for k in range(26):
        z = rng.uniform(ZB + 0.3, EXIT_Z - 0.5); y = rng.uniform(0.4, HT - 0.6); a = rng.uniform(0.3, 1.2); w = 0.014
        for j in range(3):
            L = rng.uniform(0.2, 0.5); z1, y1 = z + L * math.cos(a), y + L * math.sin(a)
            if y1 < HT - 0.3 and z1 < EXIT_Z: Q.append(q([(XW - 0.01, y - w, z), (XW - 0.01, y + w, z), (XW - 0.01, y1 + w, z1), (XW - 0.01, y1 - w, z1)], c))
            z, y = z1, y1; a += rng.uniform(-0.7, 0.7)
    return Q
def room():
    wc = lambda i, j: (WALL, WALL_D)[(i + j) % 2]
    Q = kit.tiles_floor(-XW, -0.95, ZB, EXIT_Z, 0.0, 0.8, lambda i, j: FL_A if (i + j) % 2 else FL_B, None) + kit.tiles_floor(0.95, XW, ZB, EXIT_Z, 0.0, 0.8, lambda i, j: FL_B if (i + j) % 2 else FL_A, None)
    Q += kit.tiles_floor(-0.87, 0.87, ZB, EXIT_Z, 0.0, 0.87, lambda i, j: RUN_A if (i + j) % 2 else RUN_B, None)
    for s in (-1, 1): Q += kit.tiles_floor(min(s * 0.95, s * 0.87), max(s * 0.95, s * 0.87), ZB, EXIT_Z, 0.0, 2.2, lambda i, j: TRIM, 'metal')
    Q += _arch_wall_x(-XW, ZB, EXIT_Z, wc, 0.45) + _exit_wall(wc) + kit.wall_x(XW, ZB, EXIT_Z, 0, HT, 1.0, 1.0, wc, None) + kit.wall_z(ZB, -XW, XW, 0, HT, 1.0, 1.0, wc, None)
    Q += kit.tiles_ceiling(-XW, XW, ZB, EXIT_Z, HT, 1.6, lambda i, j: (192, 182, 162) if (i + j) % 2 else (184, 173, 152), None)
    for z in np.arange(ZB + 1.2, EXIT_Z - 0.5, 2.8): Q += box(-XW, XW, HT - 0.22, HT - 0.02, z - 0.14, z + 0.14, PIER, mat=None)      # ceiling ribs
    for y in (0.0, HT - 0.4): Q += box(XW - 0.06, XW, y, y + 0.16, ZB, EXIT_Z, TRIM, mat='metal')
    for x, z in PILLARS: Q += pillar(x, z)
    Q += _heap((-2.2, 0, -4.4), 0.95, 0.85, 1) + _heap((1.5, 0, -4.6), 1.1, 1.05, 2) + _heap((2.75, 0, -1.2), 0.5, 0.4, 3) + _chest((0.1, 0, -4.7), 0.15) + _chest((2.75, 0, 2.2), -1.3) + _chest((2.8, 0, 6.0), -1.7)
    Q += cluster((-0.75, 0, -4.9), 1.7, 4) + cluster((2.85, 0, 9.0), 0.9, 5) + cluster((-2.85, 0, 6.2), 0.7, 6) + cluster((2.9, 0, -2.9), 0.8, 7)
    Q += box(-1.56, 1.56, SIGN_C[1] - 0.38, SIGN_C[1] + 0.38, EXIT_Z - 0.08, EXIT_Z, TRIM, mat='metal')
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = room() + veins() + outside()
    return list(_ST)
def dynamic(t):
    """floating dust in the sun, twinkles on the crystals, two slow birds outside"""
    Q = []
    for k in range(20):
        u = (t * 0.045 + k * 0.173) % 1.0; c = ARCH_Z[k % len(ARCH_Z)]; x = -XW + 0.4 + 2.2 * ((k * 0.391) % 1); y = 0.4 + 2.6 * ((k * 0.57 + 0.2 * u) % 1); z = c - 0.8 + 1.8 * u; s = 0.016
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 240, 190), emit=True))
    for k, (x, z) in enumerate(PILLARS[:8]):
        ph = (t * 0.55 + k * 0.31) % 1.0; s = 0.075 * math.sin(PI * ph) ** 2; y = 0.9 + 2.6 * ((k * 0.37 + math.floor(t * 0.55 + k * 0.31) * 0.23) % 1); sx = -1 if x > 0 else 1
        for zz in (z - 0.3, z + 0.3):
            if s > 0.008:
                c = np.array([x + sx * 0.12, y, zz]); Q += [q([c + (0, s * 2, 0), c + (s * 0.35, 0, 0), c + (0, -s * 2, 0), c + (-s * 0.35, 0, 0)], (240, 255, 246), emit=True),
                                                            q([c + (-s * 2, 0, 0), c + (0, s * 0.35, 0), c + (s * 2, 0, 0), c + (0, -s * 0.35, 0)], (240, 255, 246), emit=True)]
    for k in range(2):
        z = -8 + (t * 0.9 + k * 13) % 26; y = 5.2 + k * 0.9 + 0.2 * math.sin(t + k); w = 0.16 * math.sin(t * 9 + k)
        for s in (-1, 1): Q.append(q([(-11.5, y, z), (-11.5, y + w, z + s * 0.34), (-11.5, y + w - 0.05, z + s * 0.3), (-11.5, y - 0.07, z)], (70, 84, 110), emit=True))
    return Q
def lights(t):
    return [((-2.6, 2.6, -0.8), (255, 244, 224), 0.85), ((-2.6, 2.6, 4.6), (255, 244, 224), 0.85), ((0.0, 2.8, 10.0), (255, 246, 228), 1.0), ((1.6, 3.2, 2.2), (255, 240, 222), 0.4), ((0.6, 2.4, -3.2), (255, 226, 170), 0.6)]
DECALS = [Decal(kit.plate_z(-1.5, 1.5, SIGN_C[1] - 0.33, SIGN_C[1] + 0.33, EXIT_Z - 0.09, -1), rows_centered(['MAX LOAD: 400 LB'], (110, 24), (255, 232, 150), 1), (110, 24), bg=(22, 84, 60), border=(236, 196, 96))]
CAMS = {
    '9x16': dict(hook=shot((1.1, 1.6, 3.0), (-0.2, 1.7, -1.0), 58), exit=shot((-0.9, 1.7, -2.6), (0.2, 1.5, 6.0), 58), wide=shot((2.4, 2.4, -4.4), (-0.6, 1.5, 4.0), 66)),
    '16x9': dict(wide=shot((2.4, 2.3, -4.6), (-0.6, 1.5, 4.0), 78)),
}
