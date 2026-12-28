"""GIANT JUNK BACKPACK + the 401 lb props (Insert Disc 2, 28 Dec 2026; first used by overencumbered_401).
Everything the hero refuses to drop: a patched leather sack with a tower of junk strapped on top (cauldron, crate, chair, bedroll, pots,
brooms, dozens of wooden spoons).

    giant_junk_pack(c, R, t, wob=(side, back), squash=0..1)  -> faces. c = the wearer's chest point, R = chest rotation (P['_chest'], P['_RW']).
        Pack frame: x = the wearer's right, y = up, z = forward. The sack's front plane is z = PACK_Z (behind the cape), its bottom PACK_Y0,
        the tower ends at ~PACK_TOP. wob bends the tower (metres at the top); squash presses it together (dodge-roll landings).
    pack_straps(P)                      two leather straps over the shoulders + a chest strap (drawn on the solved pose)
    spoon_bundle(c, R)                  a tied bundle of wooden spoons (hugged on the chest)
    wooden_spoon(a, d, n, L)            one spoon: handle from a along d, bowl facing n
    burnt_broom(a, b)                   broom from handle end a to brush end b (charred bristles)
    godslayer(hilt, d, up, t)           the abandoned golden Legendary sword, glowing
    white_feather(c, yaw, tilt, t)      the +1 LB feather (glow + quill), long side ~0.34 m so it reads on a phone"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
PACK_Z, PACK_Y0, PACK_TOP = -0.30, -0.58, 1.62
LEATHER = (150, 96, 56); LEATHER_D = (116, 72, 42); PATCH = (188, 134, 78); PATCH2 = (92, 116, 132); STRAP = (92, 58, 36); BUCKLE = (224, 188, 92)
WOOD = (178, 124, 70); WOOD_L = (214, 164, 102); WOOD_D = (132, 88, 50); IRON = (72, 76, 88); IRON_L = (112, 118, 132); CHAR = (52, 44, 42); EMBER = (120, 70, 44)
ROLL = (176, 62, 58); ROLL_L = (222, 196, 150); GOLD = (255, 206, 72); GOLD_D = (222, 150, 40); GOLD_L = (255, 240, 170)

def _f(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit=emit)
    if f: f['wind'] = None; f['mat'] = None if emit else mat; Q.append(f)
def wooden_spoon(a, d, n, L=0.42, col=WOOD_L):
    """handle from a along d (length L incl. the bowl), bowl facing n"""
    a = np.asarray(a, float); d = hd.nz(np.asarray(d, float)); n = np.asarray(n, float); n = hd.nz(n - d * float(n @ d)); s = np.cross(d, n); Q = []
    b = a + d * L * 0.7; w = 0.011
    for u, v in ((s, n), (n, s)): _f(Q, [a - u * w, a + u * w, b + u * w, b - u * w], col, mat='wood')
    c = a + d * L * 0.84; P = [c + d * math.cos(k * PI / 3) * L * 0.17 + s * math.sin(k * PI / 3) * L * 0.11 for k in range(6)]
    for k in range(6): _f(Q, [P[k], P[(k + 1) % 6], c - n * 0.018, c - n * 0.018], hd.shade(col, 1.0 if k % 2 else 0.86), mat='wood')
    return Q
def spoon_bundle(c, R, n=9, L=0.44):
    """a tied fan of spoons, handles down, bowls up; c = the tie, R = holder rotation (faces +z)"""
    c = np.asarray(c, float); Q = []
    for k in range(n):
        u = (k - (n - 1) / 2) / ((n - 1) / 2); z = 0.018 * ((k * 7) % 3 - 1)
        d = R @ hd.nz(np.array([0.52 * u, 1.0, 0.1 * ((k * 5) % 3 - 1)])); a = c + R @ np.array([-0.045 * u, 0.0, z]) - d * L * 0.3
        Q += wooden_spoon(a, d, R @ np.array([0.0, 0.0, 1.0]), L * (0.92 + 0.08 * ((k * 3) % 3)), (WOOD_L, WOOD, (232, 186, 122))[k % 3])
    Q += tag(hd.bx(c, R, (0.075, 0.022, 0.04), (170, 60, 52)), 'cloth')
    return Q
def burnt_broom(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); d = hd.nz(b - a); m = b - d * 0.27; F = hd.frame_for(d, (0.2, 0.4, 1.0)); u = np.asarray(F[0]); v = np.cross(d, u)
    Q = tag(hd.limb(tuple(a), tuple(m), 0.016, 0.016, WOOD_D, n=5, m=1), 'wood') + tag(hd.limb(tuple(m - d * 0.03), tuple(m + d * 0.04), 0.036, 0.042, (150, 60, 48), n=6, m=1), 'cloth')
    r0, r1 = 0.04, 0.105
    for k in range(6):
        p0, p1 = 2 * PI * k / 6, 2 * PI * (k + 1) / 6; tipk = 0.03 * ((k * 5) % 3)
        A = [m + d * 0.03 + (u * math.cos(p) * r0 + v * math.sin(p) * r0 * 0.6) for p in (p0, p1)]; B = [b - d * tipk + (u * math.cos(p) * r1 + v * math.sin(p) * r1 * 0.5) for p in (p0, p1)]
        _f(Q, [A[0], A[1], (A[1] + B[1]) / 2, (A[0] + B[0]) / 2], (164, 122, 62) if k % 2 else (146, 104, 52)); _f(Q, [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, B[1], B[0]], CHAR if k % 2 else EMBER)
        _f(Q, [B[0], B[1], b - d * 0.05, b - d * 0.05], CHAR)
    return Q
def _pot(Q, P, Rl, c, r, h, col=IRON):
    """iron pot, opening up in the pack frame: P = local -> world map"""
    n = 9; pr = [(r * 0.55, 0.0), (r * 0.95, h * 0.28), (r, h * 0.7), (r * 0.86, h * 0.92), (r * 1.06, h)]
    G = [[P((c[0] + rr * math.cos(2 * PI * k / n), c[1] + y, c[2] + rr * math.sin(2 * PI * k / n))) for k in range(n)] for rr, y in pr]
    for i in range(len(G) - 1):
        for k in range(n): _f(Q, [G[i][k], G[i][(k + 1) % n], G[i + 1][(k + 1) % n], G[i + 1][k]], IRON_L if (i == 3 or k == 2) else (col if k % 2 else hd.shade(col, 0.86)), mat='metal')
    b, tp = P((c[0], c[1], c[2])), P((c[0], c[1] + h * 0.72, c[2]))
    for k in range(n): _f(Q, [G[0][k], G[0][(k + 1) % n], b, b], hd.shade(col, 0.6), mat='metal'); _f(Q, [G[3][k], G[3][(k + 1) % n], tp, tp], (34, 34, 42))
def giant_junk_pack(c, R, t=0.0, wob=(0.0, 0.0), squash=0.0):
    c = np.asarray(c, float); R = np.asarray(R, float); Q = []; ws, wb = wob
    def B(p):                                                                 # pack frame -> world, the tower bends and squashes above the sack
        x, y, z = p; h = max(0.0, y - 0.05); u = h / (PACK_TOP - 0.05); y = y - 0.34 * squash * h
        return c + R @ np.array([x + ws * u ** 1.4 + 0.012 * math.sin(t * 17 + y * 5) * u, y, z - wb * u ** 1.4])
    def V_(d0, p): return hd.nz(B(np.asarray(p) + np.asarray(d0) * 0.05) - B(p))
    def bx(p, h, col, mat='wood', yaw=0.0, roll=0.0):
        Rl = hd.Ry(yaw) @ hd.Rz(roll); P = [B(np.asarray(p) + Rl @ np.array([sx * h[0], sy * h[1], sz * h[2]])) for sx, sy, sz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for i, f in enumerate(((0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0))): _f(Q, [P[k] for k in f], hd.shade(col, (0.92, 1.0, 0.86, 0.9, 1.08, 0.7)[i]), mat=mat)
    # ---- the sack: a bulging rounded box (rings bottom -> top), front plane at PACK_Z
    rows = [(-0.58, 0.30, 0.20), (-0.50, 0.44, 0.31), (-0.22, 0.52, 0.37), (0.06, 0.51, 0.36), (0.26, 0.45, 0.31), (0.34, 0.32, 0.2)]; n = 14; G = []
    for y, rx, rz in rows:
        ring = []
        for k in range(n):
            a = 2 * PI * k / n; cs, sn = math.cos(a), math.sin(a); f = (abs(cs) ** 3.2 + abs(sn) ** 3.2) ** (-1 / 3.2)
            ring.append(B((rx * cs * f, y, min(PACK_Z, PACK_Z - 0.36 + rz * sn * f))))
        G.append(ring)
    for i in range(len(G) - 1):
        for k in range(n): _f(Q, [G[i][k], G[i][(k + 1) % n], G[i + 1][(k + 1) % n], G[i + 1][k]], LEATHER if (k + i) % 3 else LEATHER_D, mat='leather')
    for ring, y in ((G[0], rows[0][0]), (G[-1], rows[-1][0])):
        m = B((0, y, PACK_Z - 0.36))
        for k in range(n): _f(Q, [ring[k], ring[(k + 1) % n], m, m], LEATHER_D, mat='leather')
    for sx, y, col in ((1, -0.18, PATCH), (-1, -0.02, PATCH2)):                # side patches with stitches, side pockets full of spoons
        bx((sx * 0.525, y, -0.62), (0.012, 0.11, 0.12), col, 'cloth')
        bx((sx * 0.55, -0.36, -0.60), (0.06, 0.13, 0.19), LEATHER_D, 'leather')
        for k in range(5):
            p = (sx * (0.55 + 0.012 * (k % 2)), -0.28, -0.74 + 0.07 * k); d = (sx * (0.16 + 0.05 * (k % 3)), 1.0, 0.24 * (k - 2) / 2); Q += wooden_spoon(B(p), V_(d, p), R @ np.array([sx, 0.2, 0.3]), 0.46, (WOOD_L, WOOD, (232, 186, 122))[k % 3])
    # ---- the tower: crate, big cauldron, bedroll, chair, small pots, spoon jar
    bx((-0.05, 0.47, -0.64), (0.37, 0.14, 0.26), WOOD, yaw=0.08)
    for y in (0.40, 0.54): bx((-0.05, y, -0.64), (0.385, 0.025, 0.275), WOOD_D, yaw=0.08)
    _pot(Q, B, R, (0.14, 0.62, -0.62), 0.27, 0.36)
    bx((-0.29, 0.70, -0.62), (0.13, 0.09, 0.25), ROLL, 'cloth'); bx((-0.29, 0.70, -0.62), (0.135, 0.095, 0.05), ROLL_L, 'cloth')
    bx((-0.27, 0.90, -0.62), (0.15, 0.10, 0.15), (206, 178, 122), 'canvas', yaw=0.4)                  # flour bag
    bx((0.05, 1.03, -0.62), (0.26, 0.025, 0.22), WOOD_D, roll=0.1)                                     # a shelf board on the cauldron
    _pot(Q, B, R, (-0.12, 1.06, -0.6), 0.16, 0.2, (150, 84, 50)); _pot(Q, B, R, (0.2, 1.08, -0.66), 0.13, 0.17)
    bx((0.02, 1.33, -0.62), (0.2, 0.05, 0.16), PATCH2, 'cloth', yaw=-0.3)
    _pot(Q, B, R, (0.0, 1.37, -0.62), 0.11, 0.14, (150, 84, 50))
    for k in range(9):                                                        # the spoon bouquet on top
        a = 2 * PI * k / 9; p = (0.03 * math.cos(a), 1.40, -0.62 + 0.03 * math.sin(a)); d = (0.55 * math.cos(a), 1.0, 0.55 * math.sin(a)); d = (d[0] * (0.4 if k % 3 == 0 else 1), 1.0, d[2] * (0.4 if k % 3 == 0 else 1))
        Q += wooden_spoon(B(p), V_(d, p), R @ np.array([0.2, 0.1, 1.0]), 0.36, (WOOD_L, WOOD, (232, 186, 122))[k % 3])
    for k in range(7):                                                        # spoons out of the big cauldron
        a = 2 * PI * k / 7 + 0.3; p = (0.14 + 0.13 * math.cos(a), 0.80, -0.62 + 0.13 * math.sin(a)); d = (0.75 * math.cos(a) + 0.25, 1.0, 0.75 * math.sin(a)); Q += wooden_spoon(B(p), V_(d, p), R @ np.array([0.1, 0.1, 1.0]), 0.42)
    for a, b in (((-0.18, -0.1, -0.985), (-0.60, 1.28, -0.90)), ((0.16, -0.15, -1.0), (0.62, 1.12, -0.94)), ((0.0, 0.05, -1.01), (0.08, 1.5, -0.98)), ((-0.42, 0.40, -0.93), (0.60, 0.62, -0.99))):
        Q += burnt_broom(B(a), B(b))
    for y in (-0.05, 0.47): bx((0, y, -0.66), (0.53 if y < 0 else 0.42, 0.022, 0.385 if y < 0 else 0.30), STRAP, 'leather')      # ropes round the load
    # the hanging frying pan that swings on the left side
    sw = 0.25 * math.sin(t * 6.0) + ws * 1.2; h = np.array([-0.56, 0.22, -0.42]); d = np.array([-abs(math.sin(sw)) - 0.12, -1.0, 0.25 * math.sin(t * 5)]); d = d / np.linalg.norm(d)
    p0 = B(h); p1 = p0 + R @ d * 0.2; Q += tag(hd.limb(tuple(p0), tuple(p1), 0.012, 0.014, IRON_L, n=5, m=1), 'metal'); ctr = p1 + R @ d * 0.11; sd = R @ np.array([0, 0, 1.0]); dn = R @ d; nn = np.cross(dn, sd)
    ring = [ctr + (dn * math.cos(2 * PI * k / 10) + sd * math.sin(2 * PI * k / 10)) * 0.115 for k in range(10)]
    for k in range(10): _f(Q, [ring[k], ring[(k + 1) % 10], ctr + nn * 0.02, ctr + nn * 0.02], IRON if k % 2 else hd.shade(IRON, 0.85), mat='metal')
    return Q
def pack_straps(P):
    """straps from the sack over both shoulders to the ribs, plus a chest strap; on the solved pose (after hd.human)"""
    c, R = P['_chest'], P['_RW']; Q = []
    for sx in (-1, 1):
        pts = [np.array(p, float) for p in ((sx * 0.13, 0.12, PACK_Z), (sx * 0.125, 0.175, -0.06), (sx * 0.125, 0.10, 0.125), (sx * 0.135, -0.05, 0.150), (sx * 0.165, -0.17, 0.125), (sx * 0.215, -0.24, -0.02))]
        W = np.array([0.034, 0, 0])
        for a, b in zip(pts, pts[1:]): _f(Q, [c + R @ (a - W), c + R @ (a + W), c + R @ (b + W), c + R @ (b - W)], STRAP, mat='leather')
        Q += hd.bx(c + R @ np.array([sx * 0.13, 0.02, 0.150]), R, (0.026, 0.02, 0.008), BUCKLE)
    return [f for f in Q if f]
def godslayer(hilt, d, up, t, L=1.55):
    """the abandoned Legendary: a broad golden blade with a white-hot fuller, winged guard, ruby pommel; lies flat when up = +y"""
    h = np.asarray(hilt, float); d = hd.nz(np.asarray(d, float)); up = np.asarray(up, float); s = hd.nz(np.cross(d, up)); n = hd.nz(np.cross(s, d)); Q = []; tip = h + d * L; pul = 0.82 + 0.18 * math.sin(t * 5)
    for z in (0.02, -0.02):
        _f(Q, [h + s * 0.12 + n * z, h + d * L * 0.8 + s * 0.095 + n * z, tip, h + d * L * 0.8 - s * 0.095 + n * z], tuple(c * pul for c in GOLD), emit=True); _f(Q, [h - s * 0.12 + n * z, h + s * 0.12 + n * z, h + d * L * 0.8 - s * 0.095 + n * z, h + d * L * 0.8 - s * 0.095 + n * z], tuple(c * pul for c in GOLD_D), emit=True)
        _f(Q, [h + d * 0.05 + s * 0.032 + n * z * 1.3, h + d * L * 0.86 + s * 0.02 + n * z * 1.3, h + d * L * 0.86 - s * 0.02 + n * z * 1.3, h + d * 0.05 - s * 0.032 + n * z * 1.3], (255, 252, 226), emit=True)
    M = np.column_stack([s, d, n]); Q += tag(hd.bx(h - d * 0.03, M, (0.25, 0.035, 0.035), (236, 178, 60)), 'metal')
    for sg in (-1, 1): Q += tag(hd.bx(h + s * sg * 0.27 + d * 0.05, M, (0.035, 0.09, 0.03), GOLD_D), 'metal')
    Q += tag(hd.limb(tuple(h - d * 0.05), tuple(h - d * 0.32), 0.03, 0.03, (120, 34, 40), n=6, m=1), 'leather') + hd.ellip(h - d * 0.36, np.eye(3), (0.045,) * 3, 6, 4, (236, 50, 70))
    for k in range(6):                                                        # rising glints
        u = (t * 0.6 + k * 0.173) % 1.0; p = h + d * L * ((k * 0.37 + 0.1) % 1.0) + n * (0.05 + 0.55 * u); r = 0.05 * math.sin(PI * u)
        if r > 0.006: _f(Q, [p + n * r * 1.7, p + s * r * 0.45, p - n * r * 1.7, p - s * r * 0.45], GOLD_L, emit=True); _f(Q, [p + d * r * 1.7, p + n * r * 0.45, p - d * r * 1.7, p - n * r * 0.45], GOLD_L, emit=True)
    return [f for f in Q if f]
def white_feather(c, yaw=0.0, tilt=0.0, t=0.0, L=0.34):
    """a curved white feather: two vanes with a pale-blue shade, golden quill, tiny sparkles"""
    c = np.asarray(c, float); R = hd.Ry(yaw) @ hd.Rz(tilt); Q = []; N = 9
    ax = [c + R @ np.array([(u - 0.5) * L, 0.10 * L * math.sin(PI * u), 0.0]) for u in np.linspace(0, 1, N + 1)]; w = [0.02, 0.06, 0.045, 0.085, 0.06, 0.095, 0.065, 0.08, 0.05, 0.0]
    for i in range(N):
        for sg, col in ((1, (255, 255, 255)), (-1, (222, 232, 246))):
            a = ax[i] + R @ np.array([-0.03 * L, sg * w[i] * L / 0.34, 0.02]); b = ax[i + 1] + R @ np.array([(0.05 if i % 2 else -0.05) * L, sg * w[i + 1] * L / 0.34, 0.02]); _f(Q, [ax[i], ax[i + 1], b, a], col, emit=True)
    q0 = c + R @ np.array([-0.66 * L, -0.05 * L, 0.0]); s = R @ np.array([0, 0.008, 0])
    _f(Q, [q0 - s, q0 + s, ax[0] + s, ax[0] - s], (236, 200, 110), emit=True)
    for i in range(N): _f(Q, [ax[i] - s + R @ np.array([0, 0, 0.012]), ax[i] + s + R @ np.array([0, 0, 0.012]), ax[i + 1] + s + R @ np.array([0, 0, 0.012]), ax[i + 1] - s + R @ np.array([0, 0, 0.012])], (236, 200, 110), emit=True)
    for k in range(4):
        u = (t * 0.9 + k * 0.25) % 1.0; a = k * 1.7 + t; p = c + np.array([math.cos(a) * 0.24, 0.12 * math.sin(a * 1.3) + 0.1 * u, math.sin(a) * 0.1]); r = 0.03 * math.sin(PI * u)
        if r > 0.004: _f(Q, [p + (0, r * 2, 0), p + (r * 0.5, 0, 0), p - (0, r * 2, 0), p - (r * 0.5, 0, 0)], (255, 246, 190), emit=True); _f(Q, [p + (r * 2, 0, 0), p + (0, r * 0.5, 0), p - (r * 2, 0, 0), p - (0, r * 0.5, 0)], (255, 246, 190), emit=True)
    return Q
