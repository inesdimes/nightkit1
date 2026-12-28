"""DESPAWN WAREHOUSE - modular set (Insert Disc 2, 28 Dec 2026; unpicked_loot_story act 2). Palette: harsh fluorescent yellow-green, hazard yellow, rust.
DEPARTMENT OF UNPICKED LOOT: a long hall along x. Back wall z = ZD with the big department sign, two conveyor belts full of abandoned items moving to +x,
drop chutes from the ceiling, rusted bins (WHITE LOOT is the giant one at BIN_C), the inspection desk at DESK_C, and the corridor to ROOM 4B at x = X1.
    static()  dynamic(t)  belt(t, x0, x1) (items; only what is between x0 and x1)  lights(t)  DECALS / sign corners: SIGN, BIN_SIGN, DOOR_SIGN, STAMP_SIGNS"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot, Decal
from assets import loot_pile as LP
PI = math.pi; V = np.array
NAME = 'despawn_warehouse'; PALETTE = 'fluorescent yellow-green + hazard yellow + rust'
X0, X1, ZD, CEIL = -11.0, 21.0, 9.6, 8.0; ZF = -7.0
W1, W2, W3 = (128, 138, 84), (116, 126, 76), (138, 147, 92); FL1, FL2 = (108, 114, 84), (98, 104, 76); HAZ, BLK = (240, 200, 44), (34, 34, 30)
STEEL = (120, 126, 118); STEEL_D = (80, 86, 82); RUST = (158, 88, 48); RUST_D = (120, 64, 36); BELT = (46, 48, 50)
FOG = (44, 50, 24); FOG_RANGE = (14.0, 44.0); AMBIENT = 0.36
B1_Z, B1_Y, B2_Z, B2_Y, BW = 7.0, 1.0, 8.5, 2.35, 0.42; SPEED = 0.85
BIN_C = V((7.4, 0.0, 5.7)); BIN_W, BIN_D, BIN_H = 1.9, 1.2, 1.55
DESK_C = V((14.2, 0.0, 6.0)); DESK_H = 0.86; DBELT_X = (10.6, 13.3)                         # the inspection belt feeds the desk from the left
SIGN = kit.plate_z(-4.7, 3.1, 4.45, 7.4, ZD - 0.12, -1)
BIN_SIGN = kit.plate_z(BIN_C[0] - 1.3, BIN_C[0] + 1.3, 0.72, 1.22, BIN_C[2] - BIN_D - 0.05, -1)
DOOR_X, DOOR_Z, DOOR_W, DOOR_H = X1, 4.4, 2.3, 4.4
DOOR_SIGN = kit.plate_x(DOOR_Z - 1.05, DOOR_Z + 1.05, DOOR_H + 0.25, DOOR_H + 0.95, X1 - 0.08, -1)
def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def static():
    Q = []; wl = lambda i, j: (W1, W2, W3)[(i * 3 + j * 5) % 3]
    Q += kit.tiles_floor(X0, X1, 0, ZD, 0.0, 1.3, lambda i, j: FL1 if (i + j) % 2 else FL2, 'stone')
    for i, x in enumerate(np.arange(X0, X1, 0.5)): Q += [q([(x, 0.006, 3.0), (x + 0.25, 0.006, 3.0), (x + 0.4, 0.006, 3.18), (x + 0.15, 0.006, 3.18)][::-1], HAZ)]
    Q += kit.tiles_floor(X0, X1, ZF, 0, 0.0, 1.75, lambda i, j: FL1 if (i + j) % 2 else FL2, 'stone')
    Q += kit.tiles_ceiling(X0, X1, ZF, ZD, CEIL, 2.6, lambda i, j: (84, 90, 62), 'canvas')
    Q += kit.wall_z(ZD, X0, X1, 1.3, CEIL, 1.4, 0.8, wl, 'canvas') + kit.wall_z(ZD, X0, X1, 0, 1.3, 1.4, 1.3, lambda i, j: (96, 104, 62), 'canvas') + kit.wall_x(X0, ZF, ZD, 0, CEIL, 1.4, 0.8, wl, 'canvas')
    Q += kit.wall_z(ZF, X0, X1, 0, CEIL, 1.4, 0.8, wl, 'canvas')
    a, b = DOOR_Z - DOOR_W / 2, DOOR_Z + DOOR_W / 2
    for z0, z1, y0, y1 in ((ZF, a, 0, DOOR_H), (b, ZD, 0, DOOR_H), (ZF, ZD, DOOR_H, CEIL)): Q += kit.wall_x(X1, z0, z1, y0, y1, 1.4, 0.8, wl, 'canvas')
    Q += kit.wall_x(X1 + 3.2, a - 0.3, b + 0.3, 0, DOOR_H + 0.3, 0.9, 0.8, lambda i, j: (118, 76, 52), 'canvas') + kit.wall_z(a, X1, X1 + 3.2, 0, DOOR_H, 0.9, 0.8, lambda i, j: (104, 66, 46), 'canvas') + kit.wall_z(b, X1, X1 + 3.2, 0, DOOR_H, 0.9, 0.8, lambda i, j: (104, 66, 46), 'canvas')   # warm corridor
    Q += kit.tiles_floor(X1, X1 + 3.2, a, b, 0.0, 0.8, lambda i, j: (120, 84, 60), 'wood')
    for z in (a - 0.12, b + 0.02): Q += box(X1 - 0.12, X1 + 0.05, 0, DOOR_H + 0.1, z, z + 0.1, HAZ)
    for x in (-7.4, 5.2, 12.0, 18.6): Q += box(x - 0.18, x + 0.18, 0, CEIL, ZD - 0.4, ZD, STEEL_D, mat='metal') + box(x - 0.2, x + 0.2, CEIL - 0.5, CEIL, 0, ZD, STEEL_D, mat='metal')
    Q += box(-4.9, 3.3, 4.3, 7.55, ZD - 0.1, ZD - 0.02, BLK, mat='metal') + [q([tuple(p) for p in SIGN], (28, 58, 40))]
    for x in (-3.8, 2.2): Q += box(x - 0.03, x + 0.03, 7.55, CEIL, ZD - 0.08, ZD - 0.03, STEEL_D, mat='metal')
    for z, y, xa, xb in ((B1_Z, B1_Y, X0, 10.0), (B2_Z, B2_Y, X0, X1)):                       # two long belts
        Q += box(xa, xb, y - 0.12, y - 0.02, z - BW, z + BW, BELT, mat=None)
        for s in (-1, 1): Q += box(xa, xb, y - 0.2, y + 0.05, z + s * BW - 0.04, z + s * BW + 0.04, HAZ if y < 2 else STEEL, mat='metal')
        for x in np.arange(xa + 0.7, xb, 2.4): Q += box(x - 0.06, x + 0.06, 0, y - 0.12, z - BW, z - BW + 0.1, STEEL_D, mat='metal') + box(x - 0.06, x + 0.06, 0, y - 0.12, z + BW - 0.1, z + BW, STEEL_D, mat='metal')
    for x in (-8.6, 4.2, 11.4): Q += _chute(x)
    Q += _bin(BIN_C, BIN_W, BIN_D, BIN_H, RUST, RUST_D)
    for i, (x, w) in enumerate(((-9.6, 0.8), (-7.9, 0.7), (19.4, 0.8))): Q += _bin(V((x, 0, 5.5 if i < 2 else 7.0)), w, 0.55, 0.95, *(((110, 120, 90), (84, 92, 70)) if i % 2 else (RUST, RUST_D)))
    d = DESK_C; Q += box(d[0] - 1.0, d[0] + 1.0, DESK_H - 0.08, DESK_H, d[2] - 0.5, d[2] + 0.5, (156, 116, 72), mat='wood') + box(d[0] - 0.95, d[0] + 0.95, 0, DESK_H - 0.08, d[2] - 0.42, d[2] + 0.42, (112, 118, 92), mat='metal')
    Q += box(*DBELT_X, DESK_H - 0.14, DESK_H - 0.02, d[2] - 0.45, d[2] + 0.35, BELT)
    for s in (-0.47, 0.37): Q += box(*DBELT_X, DESK_H - 0.24, DESK_H + 0.02, d[2] + s - 0.03, d[2] + s + 0.03, HAZ, mat='metal')
    for x in (10.8, 13.0): Q += box(x - 0.06, x + 0.06, 0, DESK_H - 0.14, d[2] - 0.4, d[2] + 0.3, STEEL_D, mat='metal')
    return Q
def _bin(c, w, d, h, c1, c2):
    """an open rusted skip (walls lean out), rim + ribs; filled with an item heap by heap()"""
    c = np.asarray(c, float); Q = []; k = 0.86; T = [(-w, -d), (w, -d), (w, d), (-w, d)]
    for i in range(4):
        (x0, z0), (x1, z1) = T[i], T[(i + 1) % 4]
        Q.append(q([c + V((x0 * k, 0, z0 * k)), c + V((x1 * k, 0, z1 * k)), c + V((x1, h, z1)), c + V((x0, h, z0))], c1 if i % 2 == 0 else c2, mat='metal'))
        Q += tag(hd.limb(c + V((x0, h, z0)), c + V((x1, h, z1)), 0.05, 0.05, c2, n=4, m=1), 'metal')
    n = max(2, int(w * 2))
    for i in range(1, n): u = -w + 2 * w * i / n; Q += tag(hd.limb(c + V((u * k, 0, -d * k - 0.02)), c + V((u, h, -d - 0.02)), 0.035, 0.035, c2, n=4, m=1), 'metal')
    Q.append(q([c + V((-w * 0.95, h * 0.6, -d * 0.95)), c + V((w * 0.95, h * 0.6, -d * 0.95)), c + V((w * 0.95, h * 0.6, d * 0.95)), c + V((-w * 0.95, h * 0.6, d * 0.95))], (54, 40, 30))); return Q
def _chute(x):
    Q = tag(hd.limb((x, CEIL, B1_Z), (x, 4.6, B1_Z), 0.5, 0.5, STEEL, n=8, m=2, cap1=False), 'metal') + tag(hd.limb((x, 4.7, B1_Z), (x, 4.45, B1_Z), 0.58, 0.58, HAZ, n=8, m=1, cap1=False), 'metal'); return Q
_HEAP = None
def heap():
    """the overflowing WHITE LOOT bin: boots, boots, boots"""
    global _HEAP
    if _HEAP is None:
        r = np.random.default_rng(5); _HEAP = []
        for i in range(74):
            x, z = r.uniform(-0.93, 0.93), r.uniform(-0.9, 0.9); y = BIN_H * 0.62 + 0.72 * (1 - max(abs(x), abs(z)) ** 2.2) * r.uniform(0.75, 1.0)
            kind = 'boot' if i % 8 else ('shield', 'helm')[(i // 8) % 2]; R = hd.Ry(r.uniform(0, 6.28)) @ hd.Rx(r.uniform(-0.9, 0.9)) @ hd.Rz(r.uniform(-0.9, 0.9))
            c = ((150, 98, 60), (128, 84, 54), (168, 116, 74), (112, 78, 58))[i % 4]
            _HEAP += LP.place(LP.item_q(kind), R * 1.25, BIN_C + V((x * BIN_W, y, z * BIN_D)), c if kind == 'boot' else None, 0.4)
        for (x, z, yw) in ((-2.4, 0.5, 0.4), (-2.2, -1.3, 2.0), (2.5, -1.0, 4.0), (2.3, 0.4, 1.0)): _HEAP += LP.place(LP.item_q('boot'), hd.Ry(yw) @ hd.Rz(1.4), BIN_C + V((x, 0.08, z)))
    return _HEAP
KINDS = ('boot', 'sword', 'shield', 'boot', 'swordB', 'helm', 'boot', 'potion', 'swordR', 'shield', 'boot', 'helm', 'potionG', 'sword')
def belt(t, xa, xb):
    Q = []
    for b, (z, y, x0, x1, sp, off) in enumerate(((B1_Z, B1_Y, X0, 10.0, 0.62, 0), (B2_Z, B2_Y, X0, X1, 0.8, 5))):
        adv = t * SPEED * (1.0 if b == 0 else 0.7); k0 = int(math.floor((max(x0, xa) - adv - x0) / sp)); k1 = int(math.ceil((min(x1, xb) - adv - x0) / sp))
        for k in range(k0, k1 + 1):
            x = x0 + k * sp + adv
            if not (max(x0, xa) <= x <= min(x1 - 0.1, xb)): continue
            kind = KINDS[(k + off) % len(KINDS)]; R = hd.Ry(PI / 2 * (1 if kind.startswith('sword') else 2.2 * _h(k, b)) + 0.5 * (_h(k, 7 + b) - 0.5)); yy = 0.012 * abs(math.sin(t * 9 + k))
            Q += LP.place(LP.item_q(kind), R * (0.8 if kind.startswith('sword') else 1.0), (x - (0.35 if kind.startswith('sword') else 0), y + yy, z + 0.12 * (_h(k, 3) - 0.5)))
        for x in np.arange(max(x0, xa) + (adv % 0.6), min(x1, xb), 0.6): Q.append(q([(x, y - 0.016, z - BW), (x + 0.05, y - 0.016, z - BW), (x + 0.05, y - 0.016, z + BW), (x, y - 0.016, z + BW)], (70, 72, 74)))   # slats
    for i, x in enumerate((-8.6, 4.2)):                                                          # one item at a time falls out of each chute
        if not xa - 1 < x < xb + 1: continue
        u = (t * 0.8 + i * 0.5) % 1.0; k = int(t * 0.8 + i * 0.5)
        if u < 0.55: a = u / 0.55; Q += LP.place(LP.item_q(KINDS[(k * 5 + i) % 14]), hd.Rx(u * 7) @ hd.Rz(u * 4), (x, 4.6 - (4.6 - B1_Y - 0.1) * a * a, B1_Z))
    return Q
TUBES = [(x, z) for x in np.arange(-8.5, 20, 4.2) for z in (2.6, 6.6)]
def _fl(i, t): return (0.35 if (math.sin(t * 27) > 0.6) else 0.8) if (i == 4 and (t % 5.0) < 0.5) else 1.0
def dynamic(t, bins=True):
    Q = []
    for i, (x, z) in enumerate(TUBES):
        f = _fl(i, t); y = 7.55; Q += box(x - 1.0, x + 1.0, y, y + 0.1, z - 0.16, z + 0.16, STEEL_D, mat='metal') + [q([(x - 0.92, y - 0.01, z - 0.1), (x + 0.92, y - 0.01, z - 0.1), (x + 0.92, y - 0.01, z + 0.1), (x - 0.92, y - 0.01, z + 0.1)], tuple(int(c * f) for c in (244, 255, 176)), True)]
        for s in (-0.8, 0.8): Q += box(x + s - 0.01, x + s + 0.01, y + 0.1, CEIL, z - 0.01, z + 0.01, STEEL_D)
    if bins: Q += heap()
    Q += [q([tuple(p + V((0, 0, 0.012))) for p in BIN_SIGN], (242, 240, 226)), q([tuple(p + V((0.012, 0, 0))) for p in DOOR_SIGN], (236, 200, 40))]
    return Q
def lights(t, cx=None):
    L = [((x, 6.1, z), (232, 250, 150), 1.25 * _fl(i, t)) for i, (x, z) in enumerate(TUBES) if cx is None or abs(x - cx) < 8.6]
    if cx is None or cx > 8: L.append(((X1 + 1.2, 2.6, DOOR_Z), (255, 176, 96), 3.0))
    return L
SIGN_ROWS = [('DESPAWN & RECLAMATION DEPT.', (255, 226, 80), 3, 14), ('ITEMS ABANDONED TODAY: 14,892', (244, 250, 232), 3, 56), ('TOP REASON:', (170, 230, 150), 3, 98), ('"INVENTORY FULL (OF CHEESE)"', (255, 150, 90), 3, 134)]
DECALS = [Decal(SIGN, SIGN_ROWS, (540, 176)), Decal(BIN_SIGN, [('WHITE LOOT', (30, 30, 34), 3, 7)], (190, 36)), Decal(DOOR_SIGN, [('ROOM 4B', (24, 20, 20), 3, 8)], (130, 38))]
CAMS = {'16x9': dict(wide=shot((-3.2, 2.7, -0.0), (-0.9, 2.9, 9.0), 86), bin=shot((5.0, 2.2, 1.6), (7.4, 1.3, 5.8), 66), desk=shot((13.0, 1.7, 2.4), (14.3, 1.1, 6.2), 62), door=shot((13.6, 2.2, 2.6), (21.0, 2.4, 4.6), 62)), '9x16': dict(hook=shot((-0.8, 2.2, 0.4), (-0.8, 3.0, 9.0), 58))}
