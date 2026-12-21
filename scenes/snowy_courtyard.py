"""SNOWY NIGHT CASTLE COURTYARD - modular set (Insert Disc 2, 21 Dec 2026; first used by examples/stealth_crouch_18s.py).
Palette: cold ICE-BLUE stone + white snow + deep navy night sky, and exactly ONE bright warm wall torch (orange glow + a soft warm pool on
the snow) - the stealth joke needs the hero to glow. A low inner courtyard wall (back, z = WZ) with snow-capped merlons, a tall keep and
a round tower behind it, an arched (shut) door, snowdrifts along the foot of the wall, a few snow-capped crates + a barrel, a stone well,
stars + a pale moon, snowfall. The GUARD HANDBOOK poster is pinned on the wall right of the torch (text = 2D decal, POSTER).

World: snow floor y = 0, yard x in [-XW, XW], z in [-6, WZ]; the back wall face at z = WZ (faces -z), WALL_H tall.
    import scenes.snowy_courtyard as SC
    SC.static() / SC.dynamic(t) / SC.lights(t) / SC.FOG / SC.FOG_RANGE / SC.AMBIENT / SC.DECALS / SC.CAMS['9x16'][...]
    SC.TORCH (the flame point), SC.POSTER (decal corners), SC.poster_decal(rows)
Stills: python tools/scene_catalog.py snowy_courtyard"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'snowy_courtyard'
PALETTE = 'ice-blue stone + white snow + deep navy night sky, ONE warm orange wall torch'
SNOW_A = (200, 216, 240); SNOW_B = (180, 200, 232); SNOW_S = (140, 160, 200); STONE = (74, 96, 140); STONE_D = (58, 78, 120); STONE_L = (92, 116, 160)
WOOD = (96, 70, 52); IRON = (60, 62, 72); DOOR = (70, 52, 40)
FOG = (14, 22, 50); FOG_RANGE = (12.0, 40.0); AMBIENT = 0.16
XW, WZ, WALL_H = 7.0, 3.0, 3.0
TORCH = np.array([-0.35, 2.15, WZ - 0.22])
POSTER_C = np.array([0.95, 1.5, WZ - 0.03]); POSTER_W, POSTER_H = 1.05, 0.78
POSTER = kit.plate(POSTER_C, (0, 0, -1.0), POSTER_W, POSTER_H)
MOON_C = np.array([5.0, 14.0, 40.0])

def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def ground():
    def y(x, z):
        d = WZ - z; drift = 0.18 * max(0.0, 1 - d / 0.9) ** 2                     # snow banks up against the wall
        return drift + 0.03 * math.sin(x * 1.3 + z * 0.7) * math.sin(z * 1.1)
    def col(i, j, x, z, yy):
        if (i * 5 + j * 3) % 11 == 0 and z < WZ - 1.0: return (150, 164, 190)             # a flagstone peeks through
        return SNOW_A if (i + j) % 2 else SNOW_B
    return kit.terrain(y, -XW, XW, -7.0, WZ, 0.6, col, mat='stone')
def back_wall():
    wc = lambda i, j: (STONE, STONE_D, STONE_L)[(i + 2 * j) % 3]
    door = (2.6, 3.8, 0.0, 2.3)
    Q = kit.wall_z(WZ, -XW, XW, 0.0, WALL_H, 0.9, 0.5, wc, 'stone', skip=lambda x, y: door[0] < x < door[1] and y < door[3], stagger=0.5)
    Q += box(-XW, XW, WALL_H, WALL_H + 0.08, WZ, WZ + 0.9, STONE_D, top=SNOW_A, mat='stone')
    for x in np.arange(-XW + 0.2, XW, 1.1):                                             # merlons, snow caps
        Q += box(x, x + 0.6, WALL_H, WALL_H + 0.55, WZ + 0.3, WZ + 0.9, STONE, top=SNOW_A, mat='stone')
        Q += box(x - 0.02, x + 0.62, WALL_H + 0.55, WALL_H + 0.64, WZ + 0.28, WZ + 0.92, SNOW_A, mat='stone')
    Q += box(door[0], door[1], 0.0, door[3], WZ + 0.05, WZ + 0.12, DOOR, mat='wood')
    for k in range(4): xx = door[0] + 0.15 + k * 0.32; Q += box(xx - 0.02, xx + 0.02, 0.0, door[3], WZ - 0.0, WZ + 0.05, (54, 40, 30), mat='wood')
    Q += box(door[0] - 0.15, door[1] + 0.15, door[3], door[3] + 0.25, WZ - 0.12, WZ + 0.1, STONE_L, top=SNOW_A, mat='stone')
    return Q
def keep():
    """the tall keep + a round tower behind the wall (silhouettes against the sky, a few lit windows)"""
    Q = box(-4.5, 1.5, 0.0, 9.0, WZ + 3.0, WZ + 7.0, STONE_D, top=SNOW_A, mat='stone')
    for x in np.arange(-4.4, 1.4, 1.0): Q += box(x, x + 0.55, 9.0, 9.6, WZ + 3.0, WZ + 3.5, STONE, top=SNOW_A, mat='stone')
    for x, y in ((-3.6, 5.0), (-1.6, 6.5), (0.4, 5.0), (-2.6, 3.4)):
        Q += box(x, x + 0.35, y, y + 0.6, WZ + 2.96, WZ + 3.0, (255, 196, 110), emit=True)
    Q += kit.cyl((5.0, 0, WZ + 4.0), 1.6, 0.0, 7.5, 10, STONE, top=SNOW_A, mat='stone')
    Q += kit.cyl((5.0, 0, WZ + 4.0), 1.75, 7.5, 7.7, 10, STONE_L, top=SNOW_A, mat='stone')
    Q += kit.cyl((5.0, 0, WZ + 4.0), 0.9, 7.7, 9.6, 8, (60, 70, 110), top=SNOW_A, mat='stone')
    return Q
def props():
    Q = []
    for k, (x, z, s) in enumerate(((-3.4, WZ - 0.6, 0.55), (-2.75, WZ - 0.55, 0.45), (-3.15, WZ - 0.6, 0.4), (4.6, WZ - 0.8, 0.5))):     # crates with snow caps
        y0 = 0.0 if k != 2 else 0.55 * 2
        Q += box(x - s, x + s, y0, y0 + 2 * s, z - s, z + s, WOOD, mat='wood') + box(x - s - 0.02, x + s + 0.02, y0 + 2 * s, y0 + 2 * s + 0.07, z - s - 0.02, z + s + 0.02, SNOW_A)
    Q += kit.cyl((5.6, 0, WZ - 0.7), 0.38, 0.0, 0.95, 8, WOOD, top=SNOW_A, mat='wood')
    Q += kit.cyl((-4.8, 0, -2.0), 0.8, 0.0, 0.75, 10, STONE_L, top=(30, 36, 60), mat='stone') + kit.cyl((-4.8, 0, -2.0), 0.85, 0.75, 0.83, 10, SNOW_A)
    for sx in (-1, 1): Q += box(-4.8 + sx * 0.75 - 0.05, -4.8 + sx * 0.75 + 0.05, 0.75, 1.9, -2.05, -1.95, WOOD, mat='wood')
    Q += box(-5.7, -3.9, 1.9, 2.0, -2.15, -1.85, WOOD, mat='wood') + box(-5.75, -3.85, 2.0, 2.07, -2.2, -1.8, SNOW_A)
    # the torch bracket
    Q += box(TORCH[0] - 0.04, TORCH[0] + 0.04, TORCH[1] - 0.45, TORCH[1] - 0.05, WZ - 0.3, WZ - 0.0, IRON, mat='metal')
    Q += kit.retag(hd.lathe(TORCH + np.array([0, -0.12, 0]), np.eye(3), [(0.03, 0.0), (0.11, 0.1), (0.12, 0.14)], 8, IRON, cap1=False), {}, 'metal')
    # the poster: a parchment sheet with nails (the text is a decal)
    Q += box(POSTER_C[0] - POSTER_W / 2 - 0.03, POSTER_C[0] + POSTER_W / 2 + 0.03, POSTER_C[1] - POSTER_H / 2 - 0.03, POSTER_C[1] + POSTER_H / 2 + 0.03, WZ - 0.025, WZ - 0.005, (236, 222, 186))
    return Q
def stars_moon():
    r = np.random.default_rng(5); Q = []
    for k in range(80):
        x, y = r.uniform(-50, 50), r.uniform(6, 40); s = r.uniform(0.07, 0.18); c = int(r.uniform(160, 255))
        Q.append(q([(x - s, y, 46), (x, y + s, 46), (x + s, y, 46), (x, y - s, 46)], (c, c, 255), emit=True))
    Q += kit.disc(MOON_C + np.array([0, 0, 0.5]), 4.4, 16, (40, 56, 110), 'z') + kit.disc(MOON_C, 2.8, 14, (230, 238, 255), 'z')
    return Q
_ST = None
def static():
    global _ST
    if _ST is None:
        Q = ground() + back_wall() + keep() + props() + stars_moon()
        Q += kit.sky_dome((0, 0, 0), 60, [(0.0, (40, 58, 110)), (0.25, (22, 32, 74)), (1.0, (8, 12, 36))], n=16, drop=3.0)
        for x in (-XW, XW):                                                              # side walls (short, into the dark)
            Q += kit.wall_x(x, -7.0, WZ, 0.0, WALL_H, 1.0, 0.5, lambda i, j: (STONE_D, STONE)[(i + j) % 2], 'stone')
        _ST = Q
    return list(_ST)
def dynamic(t, snow=True):
    Q = fx.flames(t, TORCH, w=0.26, k=1.0, n=5, h=0.5, seed=17) + fx.embers(t, TORCH + np.array([0, 0.1, 0]), box=(0.3, 0.9, 0.3), n=6, period=1.6, seed=4)
    if snow: Q += fx.snow(t, np.array([0.0, 0.0, 0.5]), box=(9.0, 5.0, 7.0), n=140, speed=0.55, seed=3)
    return Q
def lights(t):
    f = 0.9 + 0.1 * math.sin(t * 12.7) * math.sin(t * 5.3 + 1)
    return [((-6.0, 12.0, -8.0), (130, 160, 255), 6.0), ((4.0, 8.0, -4.0), (110, 140, 240), 2.2),                     # cold moonlight fill
            (tuple(TORCH + np.array([0, -0.1, -0.35])), (255, 150, 60), 2.8 * f), (tuple(TORCH + np.array([0, -1.5, -0.8])), (255, 160, 80), 1.3 * f)]  # the warm pool
def poster_decal(rows=None):
    rows = rows or [('GUARD HANDBOOK', (150, 30, 20), 3), ('RULE 1: IF THEY CROUCH,', (40, 30, 24), 2), ('THEY DO NOT EXIST.', (40, 30, 24), 2)]
    size = (300, 170); h = sum(7 * sc for _, _, sc in rows) + 12 * (len(rows) - 1); y = (size[1] - h) // 2; R = []
    for s, col, sc in rows: R.append((s, col, sc, y)); y += 7 * sc + 12
    return Decal(POSTER, R, size, bg=(236, 222, 186), border=(120, 90, 60), lit=True)
DECALS = [poster_decal()]
CAMS = {
    '9x16': dict(hook=shot((0.1, 1.0, WZ - 2.4), (0.0, 1.25, WZ - 0.4), 58), torch=shot((-0.3, 1.2, WZ - 1.8), (-0.3, 1.9, WZ), 56),
                 wide=shot((0.0, 1.8, -3.5), (0.0, 1.8, WZ + 2.0), 62)),
    '16x9': dict(wide=shot((0.0, 2.0, -4.5), (0.0, 2.0, WZ + 2.0), 78)),
}
