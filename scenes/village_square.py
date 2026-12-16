"""VILLAGE SQUARE - modular set (Insert Disc 2, 13 Dec 2026; first used by quicksave_impulse).
Palette: bright DAYTIME - lush green grass, a pale grey stone fountain with turquoise water, white plaster + dark timber cottages with
red / orange / teal roofs, a deep blue sky with a sun and puffy low-poly clouds. The opposite of every dark set in the catalog.

World: floor y = 0. Fountain in the middle at FC; a round cobbled plaza (radius PLAZA_R) on grass; cottages in a ring round it
(each faces the fountain), a tavern (hanging TAVERN sign, a barrel by the door for the cat), an open blacksmith stall (forge glow + anvil),
trees, a fence + hay bales. Cottage windows can be BOARDED (planks nailed over them, 0..1 per window, for the lockdown beat).
    import scenes.village_square as VS
    VS.static()  VS.dynamic(t, boards=None)  VS.lights(t)  VS.DECALS  VS.CAMS[...]
    VS.FC  VS.WINDOWS (list of window centres + normals)  VS.BARREL_TOP  VS.ANVIL_TOP  VS.FORGE_C
Stills: python tools/scene_catalog.py village_square"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'village_square'
PALETTE = 'bright daytime green grass + white/timber cottages + blue sky'
GRASS_A = (96, 170, 72); GRASS_B = (84, 156, 64); GRASS_C = (108, 182, 80)
COB_A = (176, 170, 158); COB_B = (160, 154, 144); COB_C = (190, 184, 170)
STONE = (196, 192, 182); STONE_D = (150, 146, 138); WATER = (90, 200, 220); WATER_L = (170, 236, 246)
PLASTER = (236, 228, 208); PLASTER_D = (214, 204, 182); TIMBER = (96, 64, 40); TIMBER_D = (70, 46, 30)
ROOFS = [(196, 70, 52), (220, 130, 50), (60, 150, 150), (176, 60, 60), (210, 110, 60)]
DOOR = (120, 78, 44); WIN = (60, 80, 110); SHUTTER = (70, 130, 90); PLANK = (176, 128, 76)
BARK = (110, 76, 48); LEAF = (70, 150, 60); LEAF_D = (54, 124, 48); LEAF_L = (100, 180, 76)
SKY = (120, 184, 250); FOG = (150, 204, 252); FOG_RANGE = (16.0, 70.0); AMBIENT = 0.5
FC = np.array([0.0, 0.0, 6.0]); PLAZA_R = 6.0; FOUNTAIN_R = 1.35

# cottages: (centre x, z, yaw facing the fountain, width, depth, wall height, roof colour index, kind)
def _ring():
    out = []
    for k, (ang, r, w, d, h, kind) in enumerate([(-50, 10.5, 4.2, 3.6, 2.8, 'house'), (-12, 11.5, 4.6, 3.8, 3.1, 'house'), (22, 11.0, 4.0, 3.4, 2.7, 'house'),
                                                (58, 10.0, 4.4, 3.6, 2.9, 'house'), (102, 9.5, 5.0, 3.6, 2.9, 'tavern'), (150, 10.0, 4.0, 3.4, 2.7, 'house'),
                                                (200, 10.5, 4.4, 3.6, 3.0, 'house'), (250, 9.8, 4.6, 3.6, 2.8, 'house'), (292, 10.2, 4.0, 3.4, 2.8, 'house')]):
        a = math.radians(ang); c = FC + np.array([r * math.sin(a), 0, r * math.cos(a)])
        out.append((c, a + PI, w, d, h, k % len(ROOFS), kind))
    return out
COTTAGES = _ring()
TAVERN = next(c for c in COTTAGES if c[6] == 'tavern')
FORGE_C = FC + np.array([-4.6, 0, -1.2])             # the blacksmith's stall (front left of the fountain, seen from the hook side)
ANVIL_C = FC + np.array([-2.7, 0, -1.4]); ANVIL_TOP = ANVIL_C + np.array([0, 0.62, 0])
def _local(c, yaw, p): return np.asarray(c, float) + hd.Ry(yaw) @ np.asarray(p, float)
BARREL_C = _local(TAVERN[0], TAVERN[1], (1.55, 0, TAVERN[3] / 2 + 0.5)); BARREL_TOP = BARREL_C + np.array([0, 0.92, 0])
# windows: (centre, outward normal) - the cottage fronts (two windows each, either side of the door)
def _windows():
    W_ = []
    for c, yaw, w, d, h, ri, kind in COTTAGES:
        n = hd.Ry(yaw) @ np.array([0, 0, 1.0])
        for sx in (-1, 1): W_.append((_local(c, yaw, (sx * w * 0.3, 1.55, d / 2 + 0.01)), n, yaw))
    return W_
WINDOWS = _windows()

def cottage(c, yaw, w, d, h, roof, kind='house'):
    """white plaster walls with dark timber framing, a door + two shuttered windows on the front (+z local = towards the fountain), pitched roof"""
    R = hd.Ry(yaw); c = np.asarray(c, float); Q = []
    L = lambda p: tuple(c + R @ np.asarray(p, float))
    def lb(x0, x1, y0, y1, z0, z1, col, mat=None, emit=False):
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        P = [L(p) for p in P]
        F = [((0, 3, 2, 1), col), ((4, 5, 6, 7), col), ((0, 4, 7, 3), col), ((1, 2, 6, 5), col), ((3, 7, 6, 2), col), ((0, 1, 5, 4), hd.shade(col, 0.7))]
        return [q([P[i] for i in f], cc, emit, mat) for f, cc in F]
    Q += lb(-w / 2, w / 2, 0, h, -d / 2, d / 2, PLASTER, 'canvas')
    Q += lb(-w / 2 - 0.05, w / 2 + 0.05, 0, 0.35, -d / 2 - 0.05, d / 2 + 0.05, STONE_D, 'stone')                  # stone footing
    for x in (-w / 2, -w / 6, w / 6, w / 2): Q += lb(x - 0.08, x + 0.08, 0.3, h, d / 2, d / 2 + 0.05, TIMBER, 'wood')   # front posts
    Q += lb(-w / 2, w / 2, h - 0.14, h, d / 2, d / 2 + 0.05, TIMBER, 'wood'); Q += lb(-w / 2, w / 2, 1.0, 1.1, d / 2, d / 2 + 0.04, TIMBER, 'wood')
    for sx in (-1, 1):                                                        # diagonal brace (as two thin boxes would cost more: one quad strip)
        a = L((sx * w * 0.42, 1.1, d / 2 + 0.045)); b = L((sx * w * 0.2, h - 0.14, d / 2 + 0.045)); e = np.cross(np.subtract(b, a), R @ np.array([0, 0, 1.0])); e = e / (np.linalg.norm(e) + 1e-9) * 0.06
        Q.append(q([np.add(a, -e), np.add(a, e), np.add(b, e), np.add(b, -e)], TIMBER_D, mat='wood'))
    Q += lb(-0.45, 0.45, 0.0, 1.9, d / 2 + 0.01, d / 2 + 0.06, DOOR, 'wood')                                      # door
    Q += lb(-0.12 + 0.3, -0.04 + 0.3, 0.95, 1.03, d / 2 + 0.06, d / 2 + 0.09, (200, 170, 80), 'metal')               # knob
    for sx in (-1, 1):
        x = sx * w * 0.3
        Q += lb(x - 0.36, x + 0.36, 1.25, 1.85, d / 2 + 0.005, d / 2 + 0.02, WIN)                                    # glass (dark blue)
        Q += lb(x - 0.4, x + 0.4, 1.2, 1.25, d / 2, d / 2 + 0.08, TIMBER, 'wood'); Q += lb(x - 0.03, x + 0.03, 1.25, 1.85, d / 2, d / 2 + 0.03, TIMBER, 'wood')
        for s2 in (-1, 1): Q += lb(x + s2 * 0.4, x + s2 * 0.62, 1.22, 1.88, d / 2 + 0.01, d / 2 + 0.05, SHUTTER, 'wood')   # open shutters
        Q += lb(x - 0.38, x + 0.38, 1.05, 1.2, d / 2, d / 2 + 0.22, (150, 96, 60), 'wood')                          # flower box
        for k in range(4): Q += lb(x - 0.3 + k * 0.2, x - 0.22 + k * 0.2, 1.2, 1.3, d / 2 + 0.08, d / 2 + 0.16, ((230, 70, 90), (250, 210, 60), (230, 70, 90), (250, 250, 250))[k])
    # roof: two slopes + gables
    rh = h + 1.5; ov = 0.35
    for sz in (-1, 1):
        P = [L((-w / 2 - ov, h - 0.05, sz * (d / 2 + ov))), L((w / 2 + ov, h - 0.05, sz * (d / 2 + ov))), L((w / 2 + ov, rh, 0)), L((-w / 2 - ov, rh, 0))]
        Q.append(q(P if sz > 0 else P[::-1], roof if sz > 0 else hd.shade(roof, 0.85), mat='wood'))
        for k in range(1, 4):                                                    # shingle lines
            u = k / 4; y = h - 0.05 + (rh - h + 0.05) * u; z = sz * (d / 2 + ov) * (1 - u)
            Q.append(q([L((-w / 2 - ov, y, z)), L((w / 2 + ov, y, z)), L((w / 2 + ov, y + 0.04, z - sz * 0.03)), L((-w / 2 - ov, y + 0.04, z - sz * 0.03))], hd.shade(roof, 0.72)))
    for sx in (-1, 1): Q.append(q([L((sx * w / 2, h, -d / 2)), L((sx * w / 2, h, d / 2)), L((sx * w / 2, rh - 0.05, 0)), L((sx * w / 2, rh - 0.05, 0))], PLASTER_D, mat='canvas'))
    Q += lb(w * 0.22, w * 0.22 + 0.45, rh - 0.6, rh + 0.6, -0.3, 0.15, STONE_D, 'stone')                            # chimney
    if kind == 'tavern':
        Q += lb(w / 2 - 0.1, w / 2 + 0.9, 2.45, 2.52, d / 2 - 0.05, d / 2 + 0.03, TIMBER, 'wood')                  # sign arm
        Q += lb(w / 2 + 0.2, w / 2 + 0.85, 1.85, 2.42, d / 2 - 0.03, d / 2 + 0.01, (120, 78, 40), 'wood')           # sign board
    return Q
def fountain():
    Q = kit.cyl(FC, FOUNTAIN_R, 0.0, 0.55, 12, STONE, top=STONE, mat='stone')
    Q += kit.cyl(FC, FOUNTAIN_R + 0.12, 0.5, 0.62, 12, STONE_D, top=STONE_D, mat='stone')
    Q += kit.disc(FC + np.array([0, 0.5, 0]), FOUNTAIN_R - 0.05, 12, WATER, 'y', emit=False)
    Q += kit.cyl(FC, 0.22, 0.5, 1.5, 8, STONE, top=STONE, mat='stone')
    Q += kit.cyl(FC, 0.62, 1.5, 1.66, 10, STONE_D, top=STONE, mat='stone')
    Q += kit.disc(FC + np.array([0, 1.62, 0]), 0.55, 10, WATER, 'y', emit=False)
    Q += kit.cyl(FC, 0.09, 1.62, 2.05, 6, STONE, top=STONE, mat='stone')
    for f in Q:
        if tuple(f['col']) == WATER: f['mat'] = None
    return Q
def tree(c, s=1.0, seed=0):
    r = np.random.default_rng(seed); c = np.asarray(c, float)
    Q = kit.cyl(c, 0.18 * s, 0.0, 1.6 * s, 6, BARK, mat='bark')
    for k in range(3):
        o = c + np.array([r.uniform(-0.4, 0.4) * s, (1.9 + 0.55 * k) * s, r.uniform(-0.4, 0.4) * s])
        Q += hd.ellip(o, hd.Ry(r.uniform(0, PI)), ((1.15 - 0.25 * k) * s, (0.75 - 0.1 * k) * s, (1.05 - 0.2 * k) * s), 8, 5, LEAF,
                      colfn=lambda i, j, cl: LEAF_L if i < 2 else (LEAF_D if i > 3 else LEAF))
    for f in Q:
        if f.get('mat') is None and tuple(f['col']) in (LEAF, LEAF_D, LEAF_L): f['mat'] = 'grass'
    return Q
def forge_stall():
    """open stall: 4 posts, a sloped plank roof, a stone forge with glowing coals at the back; the anvil stands in front of it"""
    c = FORGE_C; Q = []
    for sx in (-1, 1):
        for sz in (-1, 1): Q += box(c[0] + sx * 1.1 - 0.07, c[0] + sx * 1.1 + 0.07, 0, 2.4 + 0.25 * sz, c[2] + sz * 0.9 - 0.07, c[2] + sz * 0.9 + 0.07, TIMBER, mat='wood')
    P = [(c[0] - 1.35, 2.2, c[2] - 1.15), (c[0] + 1.35, 2.2, c[2] - 1.15), (c[0] + 1.35, 2.75, c[2] + 1.15), (c[0] - 1.35, 2.75, c[2] + 1.15)]
    Q.append(q(P, (150, 104, 62), mat='wood')); Q.append(q(P[::-1], (120, 84, 50), mat='wood'))
    Q += box(c[0] - 0.75, c[0] + 0.25, 0, 0.95, c[2] + 0.2, c[2] + 0.85, STONE_D, top=(110, 104, 98), mat='stone')       # forge block
    Q += box(c[0] - 0.65, c[0] + 0.15, 0.95, 0.99, c[2] + 0.3, c[2] + 0.75, (255, 120, 40), emit=True)                 # coals
    Q += box(c[0] - 0.45, c[0] - 0.05, 0.95, 2.5, c[2] + 0.45, c[2] + 0.75, STONE_D, mat='stone')                     # chimney
    for k in range(4): Q += box(c[0] + 0.5 + k * 0.12, c[0] + 0.55 + k * 0.12, 1.2, 1.75, c[2] + 0.84, c[2] + 0.86, (150, 154, 164), mat='metal')   # hanging tools
    a = ANVIL_C                                                                                                       # the anvil + stump
    Q += kit.cyl(a, 0.24, 0.0, 0.4, 7, BARK, top=(150, 110, 70), mat='bark')
    Q += box(a[0] - 0.12, a[0] + 0.12, 0.4, 0.52, a[2] - 0.08, a[2] + 0.08, (70, 72, 80), mat='metal')
    Q += box(a[0] - 0.26, a[0] + 0.2, 0.52, 0.62, a[2] - 0.11, a[2] + 0.11, (86, 88, 98), top=(120, 124, 134), mat='metal')
    Q.append(q([(a[0] + 0.2, 0.62, a[2] - 0.1), (a[0] + 0.2, 0.62, a[2] + 0.1), (a[0] + 0.38, 0.6, a[2]), (a[0] + 0.38, 0.6, a[2])], (120, 124, 134), mat='metal'))
    return Q
def static():
    Q = []
    def ground(i, j):
        x = -24 + (i + 0.5) * 1.5; z = -14 + (j + 0.5) * 1.5; r = math.hypot(x - FC[0], z - FC[2])
        if r < PLAZA_R: return (COB_A, COB_B, COB_C)[(i * 3 + j * 7) % 3]
        return (GRASS_A, GRASS_B, GRASS_C)[(i * 5 + j * 3) % 3]
    G = kit.tiles_floor(-24, 24, -14, 30, 0.0, 1.5, ground)
    for f in G: f['mat'] = 'stone' if tuple(f['col']) in (COB_A, COB_B, COB_C) else 'grass'
    Q += G
    Q += fountain()
    for c, yaw, w, d, h, ri, kind in COTTAGES: Q += cottage(c, yaw, w, d, h, ROOFS[ri], kind)
    Q += forge_stall()
    bc = BARREL_C                                                               # the tavern barrel (the cat sits on it)
    Q += kit.retag(hd.lathe(bc, np.eye(3), [(0.0, 0.0), (0.33, 0.0), (0.38, 0.45), (0.33, 0.9), (0.0, 0.9)], 10, (140, 96, 58)), {}, 'wood')
    for y in (0.15, 0.75): Q += kit.retag(hd.lathe(bc + np.array([0, y, 0]), np.eye(3), [(0.36, 0.0), (0.36, 0.05)], 10, (70, 70, 76), cap0=False, cap1=False), {}, 'metal')
    for i, (x, z, s) in enumerate([(-9.0, 1.0, 1.1), (8.5, 2.0, 1.0), (-12.0, 9.0, 1.3), (12.5, 8.0, 1.2), (-6.0, 18.0, 1.2), (7.0, 18.5, 1.3), (0.5, -6.5, 1.1), (-11.0, -3.5, 1.0)]):
        Q += tree((x, 0, z), s, seed=i)
    for x in np.arange(6.2, 9.6, 0.8): Q += box(x, x + 0.08, 0, 0.8, -1.2, -1.12, TIMBER, mat='wood')                  # fence + hay (right front)
    Q += box(6.2, 9.6, 0.55, 0.62, -1.2, -1.14, TIMBER, mat='wood'); Q += box(6.2, 9.6, 0.25, 0.32, -1.2, -1.14, TIMBER, mat='wood')
    for x, z in ((7.0, 0.2), (8.1, 0.5)): Q += box(x - 0.45, x + 0.45, 0, 0.6, z - 0.3, z + 0.3, (230, 196, 90), mat='canvas')
    return Q
def sky():
    Q = kit.disc(np.array([-18.0, 30.0, 60.0]), 4.0, 14, (255, 250, 210), 'z') + kit.disc(np.array([-18.0, 30.0, 60.5]), 6.5, 16, (210, 232, 255), 'z')
    r = np.random.default_rng(5)
    for k in range(9):                                                             # puffy low-poly clouds (flat discs facing the plaza)
        a = r.uniform(-PI, PI); d = r.uniform(45, 60); c = FC + np.array([d * math.sin(a), r.uniform(14, 26), d * math.cos(a)])
        n = hd.nz(FC + np.array([0, 8, 0]) - c)
        for j in range(3):
            o = c + np.cross(n, [0, 1, 0]) * (j - 1) * 3.0 + np.array([0, (j == 1) * 1.2, 0]); rr = 2.6 + 0.8 * (j == 1)
            pts = []
            uu, vv = hd.frame_for(n, np.array([0, 1.0, 0]))
            for i in range(10):
                aa = 2 * PI * i / 10; pts.append(o + vv * rr * 1.5 * math.cos(aa) + uu * rr * math.sin(aa))
            for i in range(10): Q.append(q([o, pts[i], pts[(i + 1) % 10], o], (250, 252, 255), emit=True))
    return Q
_SKY = None
def board_planks(wc, n, yaw, u):
    """two planks nailed in an X over a window: u 0..1 = how far they have swung in (0 = none)"""
    if u <= 0.01: return []
    Q = []; R = hd.Ry(yaw)
    for k, a in enumerate((0.55, -0.55)):
        uu = min(1.0, max(0.0, u * 2 - k))
        if uu <= 0: continue
        c = np.asarray(wc, float) + n * (0.09 + 0.25 * (1 - uu)) + np.array([0, 0.6 * (1 - uu), 0])
        Rp = R @ hd.Rz(a)
        Q += hd.bx(c, Rp, (0.5, 0.07, 0.02), PLANK if k == 0 else hd.shade(PLANK, 0.9))
    for f in Q: f['mat'] = 'wood'
    return Q
def dynamic(t, boards=None):
    """boards = list of 0..1 per WINDOWS entry (or None); water sparkle + spout"""
    global _SKY
    if _SKY is None: _SKY = sky()
    Q = list(_SKY)
    for k in range(6):                                                         # the spout: water arcs from the top bowl
        a = 2 * PI * k / 6 + 0.3
        for j in range(4):
            u = ((t * 1.4 + j / 4 + k * 0.13) % 1.0); r_ = 0.1 + 0.5 * u; y = 2.0 + 0.4 * u - 0.75 * u * u
            c = FC + np.array([r_ * math.sin(a), y, r_ * math.cos(a)]); s = 0.04
            Q.append(q([c + (-s, 0, 0), c + (0, s, 0), c + (s, 0, 0), c + (0, -s, 0)], WATER_L, emit=True))
    for k in range(10):                                                        # sparkles on the basin water
        a = 2 * PI * k / 10 + t * 0.4; r_ = 0.5 + 0.7 * ((k * 0.37) % 1); on = (int(t * 6 + k * 3) % 4) == 0
        if on:
            c = FC + np.array([r_ * math.sin(a), 0.52, r_ * math.cos(a)]); s = 0.05
            Q.append(q([c + (-s, 0, 0), c + (0, 0, s), c + (s, 0, 0), c + (0, 0, -s)], (255, 255, 255), emit=True))
    Q += fx.flames(t, FORGE_C + np.array([-0.25, 0.98, 0.52]), w=0.35, k=0.5, n=4, h=0.3, seed=3)
    if boards is not None:
        for (wc, n, yaw), u in zip(WINDOWS, boards): Q += board_planks(wc, n, yaw, u)
    return Q
def lights(t):
    L = [((-14.0, 26.0, 30.0), (255, 248, 230), 40.0), ((10.0, 14.0, -8.0), (220, 236, 255), 14.0), ((0.0, 8.0, 6.0), (255, 250, 240), 6.0)]
    L.append(((FORGE_C[0] - 0.2, 1.3, FORGE_C[2] + 0.5), (255, 140, 60), 0.9 + 0.15 * math.sin(t * 11)))
    return L

TSIGN = _local(TAVERN[0], TAVERN[1], (TAVERN[2] / 2 + 0.525, 2.135, TAVERN[3] / 2 + 0.015))
DECALS = [Decal(kit.plate(TSIGN, hd.Ry(TAVERN[1]) @ np.array([0, 0, 1.0]), 0.62, 0.5), rows_centered(('TAVERN',), (120, 100), (255, 226, 150), 3), (120, 100))]
CAMS = {
    '9x16': dict(hook=shot((1.2, 1.6, 0.2), (-0.3, 1.4, 4.0), 58),
                 fountain=shot((2.6, 1.8, -0.8), (0.0, 1.1, 6.0), 60),
                 tavern=shot((3.0, 1.7, 3.0), tuple(BARREL_C + np.array([0, 0.8, 0])), 56)),
    '16x9': dict(wide=shot((0.0, 3.0, -4.0), (0.0, 1.5, 8.0), 74),
                 forge=shot((-1.0, 1.6, -3.0), tuple(FORGE_C + np.array([0, 1.0, 0])), 66),
                 tavern=shot((4.0, 2.0, 1.0), tuple(TAVERN[0] + np.array([0, 1.5, 0])), 70)),
}
