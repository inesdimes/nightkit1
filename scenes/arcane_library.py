"""ARCANE LIBRARY - modular set (Insert Disc 2, 13 Dec 2026; first used by dialogue_skipper).
Palette: deep PURPLE stone + warm GOLD candle light - tall octagonal stone columns, floor-to-ceiling bookshelves with coloured spines,
gold floor inlay, candle stands + floating candles, tall arched windows glowing gold at the back, drifting dust motes.
Plus its OUTSIDE: an empty sunlit stone COURTYARD (pale sandstone, blue sky, the library's big closed door) at an offset (COURT_O),
for the "I left - where do I go?" beat; cut between them with a wipe.

World (library): floor y = 0, x in [-XW, XW], z in [0, ZD]; the reading table at TABLE_C.
    import scenes.arcane_library as AL
    AL.static() / AL.dynamic(t)  / AL.lights(t)   / AL.FOG / AL.FOG_RANGE / AL.AMBIENT        library
    AL.court_static() / AL.court_dynamic(t) / AL.court_lights(t) / AL.COURT_FOG / ...        courtyard
    AL.TABLE_C  AL.TABLE_TOP  AL.COURT_O  AL.COURT_DOOR  AL.CAMS[...]
Stills: python tools/scene_catalog.py arcane_library"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'arcane_library'
PALETTE = 'deep purple stone + warm gold candlelight (+ a sunlit sandstone courtyard outside)'
FL_A = (74, 54, 104); FL_B = (62, 44, 90); INLAY = (170, 132, 62); WALL = (70, 50, 96); WALL_D = (54, 38, 78); COL = (96, 74, 126); COL_L = (120, 96, 150)
SHELF = (96, 60, 40); SHELF_D = (70, 44, 30); BOOKS = [(150, 40, 40), (40, 90, 150), (60, 120, 60), (180, 140, 60), (110, 50, 120), (40, 40, 60), (160, 90, 40)]
WOOD = (120, 76, 46); GOLD = (236, 190, 80); CANDLE = (244, 236, 210); FLAME = (255, 220, 120)
FOG = (34, 20, 50); FOG_RANGE = (10.0, 34.0); AMBIENT = 0.3
XW, ZD, HT = 6.5, 16.0, 9.0
TABLE_C = np.array([0.0, 0.0, 6.4]); TABLE_TOP = 0.82; TABLE_HX, TABLE_HZ = 1.05, 0.55
COLS = [(sx * 4.2, z) for sx in (-1, 1) for z in (2.5, 6.5, 10.5, 14.5)]
CANDLES = [(-2.2, 4.2), (2.3, 4.4), (-2.4, 9.0), (2.4, 9.2)]
# courtyard
COURT_O = np.array([60.0, 0.0, 0.0]); SAND = (206, 188, 150); SAND_B = (190, 172, 136); SAND_L = (222, 206, 170)
COURT_FOG = (170, 206, 244); COURT_FOG_RANGE = (18.0, 70.0); COURT_AMBIENT = 0.5
COURT_DOOR = COURT_O + np.array([0.0, 0.0, 8.0])

def shelf_wall_x(x, sx, z0, z1):
    Q = []
    Q += box(x, x + sx * 0.04, 0, HT - 1.0, z0, z1, SHELF_D, mat='wood')
    for y in np.arange(0.3, HT - 1.2, 0.9):
        Q += box(x + sx * 0.02, x + sx * 0.5, y, y + 0.06, z0, z1, SHELF, mat='wood')
        z = z0 + 0.05; k = int(y * 13 + x * 7)
        while z < z1 - 0.12:
            w = 0.08 + 0.05 * ((k * 37) % 5) / 5; h = 0.55 + 0.2 * ((k * 53) % 7) / 7
            Q += box(x + sx * 0.03, x + sx * 0.42, y + 0.06, y + 0.06 + h, z, z + w, BOOKS[k % len(BOOKS)], mat='leather'); z += w + 0.01; k += 1
    return Q
def column(x, z):
    Q = kit.cyl((x, 0, z), 0.5, 0, HT, 8, COL, top=COL_L, mat='stone')
    Q += kit.cyl((x, 0, z), 0.68, 0, 0.5, 8, COL_L, top=COL_L, mat='stone') + kit.cyl((x, 0, z), 0.66, HT - 0.6, HT, 8, COL_L, mat='stone')
    Q += kit.cyl((x, 0, z), 0.53, 2.6, 2.75, 8, GOLD, mat='metal')
    return Q
def static():
    Q = []
    def fl(i, j): return INLAY if (i % 6 == 3 or j % 6 == 3) else (FL_A if (i + j) % 2 else FL_B)
    G = kit.tiles_floor(-XW, XW, -4, ZD, 0.0, 0.5, fl)
    for f in G: f['mat'] = 'metal' if tuple(f['col']) == INLAY else 'stone'
    Q += G
    Q += kit.tiles_ceiling(-XW, XW, -4, ZD, HT, 2.0, lambda i, j: WALL_D, 'stone')
    Q += shelf_wall_x(-XW, 1, -4, ZD) + shelf_wall_x(XW, -1, -4, ZD)
    # back wall: stone with three tall arched windows glowing gold
    def skipw(x, y): return any(abs(x - wx) < 0.8 and 1.5 < y < 6.2 for wx in (-3.0, 0.0, 3.0))
    Q += kit.wall_z(ZD, -XW, XW, 0, HT, 1.0, 0.9, lambda i, j: (WALL, WALL_D)[(i + j) % 2], 'stone', skip=skipw, stagger=0.5)
    for wx in (-3.0, 0.0, 3.0):
        Q += box(wx - 0.8, wx + 0.8, 1.5, 6.2, ZD + 0.05, ZD + 0.1, (255, 214, 130), emit=True)
        for k in range(5): Q += box(wx - 0.8, wx + 0.8, 1.5 + k * 1.05, 1.56 + k * 1.05, ZD - 0.02, ZD + 0.02, (60, 40, 30))
        Q += box(wx - 0.03, wx + 0.03, 1.5, 6.2, ZD - 0.02, ZD + 0.02, (60, 40, 30))
    Q += kit.wall_z(-4, -XW, XW, 0, HT, 1.0, 0.9, lambda i, j: (WALL, WALL_D)[(i + j) % 2], 'stone', stagger=0.5)
    for x, z in COLS: Q += column(x, z)
    # the reading table + two benches, a lectern
    c = TABLE_C
    Q += box(c[0] - TABLE_HX, c[0] + TABLE_HX, TABLE_TOP - 0.07, TABLE_TOP, c[2] - TABLE_HZ, c[2] + TABLE_HZ, WOOD, top=(140, 92, 56), mat='wood')
    for sx in (-1, 1):
        for sz in (-1, 1): Q += box(c[0] + sx * (TABLE_HX - 0.12) - 0.06, c[0] + sx * (TABLE_HX - 0.12) + 0.06, 0, TABLE_TOP - 0.07, c[2] + sz * (TABLE_HZ - 0.1) - 0.06, c[2] + sz * (TABLE_HZ - 0.1) + 0.06, (90, 58, 36), mat='wood')
    for k, (dx, dz, s) in enumerate([(-0.7, 0.1, 0.05), (-0.55, -0.15, 0.08), (0.75, 0.2, 0.06)]):            # small books on the table
        Q += box(c[0] + dx - 0.15, c[0] + dx + 0.15, TABLE_TOP, TABLE_TOP + s, c[2] + dz - 0.2, c[2] + dz + 0.2, BOOKS[k + 2], mat='leather')
    for sx in (-1.6, 1.6):
        Q += box(c[0] + sx - 0.3, c[0] + sx + 0.3, 0.42, 0.48, c[2] - 1.6, c[2] + 1.6, WOOD, mat='wood') if False else []
    # floor candle stands
    for x, z in CANDLES:
        Q += kit.cyl((x, 0, z), 0.05, 0, 1.4, 6, GOLD, mat='metal') + kit.cyl((x, 0, z), 0.22, 0, 0.06, 6, GOLD, mat='metal')
        Q += kit.cyl((x, 0, z), 0.16, 1.4, 1.46, 6, GOLD, mat='metal') + kit.cyl((x, 0, z), 0.05, 1.46, 1.68, 6, CANDLE)
    return Q
def dynamic(t):
    Q = []
    for i, (x, z) in enumerate(CANDLES): Q += fx.flames(t + i * 0.4, np.array([x, 1.7, z]), w=0.09, k=0.35, n=3, h=0.18, seed=i)
    for k in range(8):                                                       # floating candles
        x = -3.0 + 0.85 * k; z = 5.0 + 2.5 * ((k * 0.37) % 1); y = 3.4 + 0.5 * ((k * 0.61) % 1) + 0.08 * math.sin(t * 1.3 + k)
        Q += kit.cyl((x, 0, z), 0.045, y, y + 0.22, 5, CANDLE, emit=True)
        Q += fx.flames(t + k * 0.3, np.array([x, y + 0.24, z]), w=0.07, k=0.3, n=2, h=0.12, seed=10 + k)
    for k in range(26):                                                      # drifting dust motes in the window light
        u = ((t * 0.05 + k * 0.137) % 1.0); x = -5 + 10 * ((k * 0.391) % 1) + 0.3 * math.sin(t * 0.4 + k); y = 0.5 + 5.5 * u; z = 3 + 11 * ((k * 0.73) % 1); s = 0.025
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 226, 160), emit=True))
    return Q
def lights(t):
    L = [((0.0, 5.0, ZD - 1.0), (255, 200, 120), 9.0), ((0.0, 7.5, 6.0), (190, 150, 255), 6.0), ((0.0, 3.0, 0.5), (220, 190, 255), 3.0)]
    for i, (x, z) in enumerate(CANDLES): L.append(((x, 1.9, z), (255, 190, 110), 0.9 + 0.1 * math.sin(t * 9 + i)))
    return L
# ======================= the courtyard =======================
def court_static():
    o = COURT_O; Q = []
    def fl(i, j): return (SAND, SAND_B, SAND_L)[(i * 3 + j * 5) % 3]
    Q += kit.tiles_floor(o[0] - 14, o[0] + 14, o[2] - 16, o[2] + 12, 0.0, 1.0, fl, 'stone')
    # the library facade behind (z = 8.5) with the big closed door
    Q += kit.wall_z(o[2] + 8.5, o[0] - 14, o[0] + 14, 0, 9, 1.2, 0.8, lambda i, j: ((120, 96, 150), (104, 82, 132))[(i + j) % 2], 'stone', stagger=0.5)
    d = COURT_DOOR
    Q += box(d[0] - 1.3, d[0] + 1.3, 0, 3.6, d[2] + 0.4, d[2] + 0.48, (110, 66, 38), mat='wood')
    Q += box(d[0] - 1.5, d[0] + 1.5, 3.6, 4.0, d[2] + 0.35, d[2] + 0.5, (150, 120, 170), mat='stone')
    for sx in (-1, 1): Q += box(d[0] + sx * 0.18 - 0.06, d[0] + sx * 0.18 + 0.06, 1.5, 1.7, d[2] + 0.3, d[2] + 0.4, GOLD, mat='metal')
    Q += box(d[0] - 0.02, d[0] + 0.02, 0, 3.6, d[2] + 0.36, d[2] + 0.4, (60, 36, 22))
    # low sandstone walls round the yard (empty, three exits: left, right, ahead)
    for x0, x1, z0, z1 in ((o[0] - 14, o[0] - 4, o[2] - 9, o[2] - 8.4), (o[0] + 4, o[0] + 14, o[2] - 9, o[2] - 8.4),
                           (o[0] - 9.6, o[0] - 9.0, o[2] - 8.4, o[2] - 1.5), (o[0] - 9.6, o[0] - 9.0, o[2] + 1.5, o[2] + 8.4),
                           (o[0] + 9.0, o[0] + 9.6, o[2] - 8.4, o[2] - 1.5), (o[0] + 9.0, o[0] + 9.6, o[2] + 1.5, o[2] + 8.4)):
        Q += box(x0, x1, 0, 1.3, z0, z1, SAND_B, top=SAND_L, mat='stone')
    Q += kit.cyl(o + np.array([0, 0, -2.0]), 0.9, 0, 0.5, 8, SAND_B, top=(150, 150, 150), mat='stone')       # a dry well-head in the middle-ahead
    return Q
def court_dynamic(t):
    o = COURT_O; Q = []
    for k in range(10):                                                     # wind: dust streaks blowing across
        u = ((t * 0.35 + k * 0.17) % 1.0); x = o[0] - 12 + 24 * u; y = 0.3 + 1.6 * ((k * 0.41) % 1); z = o[2] - 6 + 10 * ((k * 0.73) % 1)
        Q.append(q([(x, y, z), (x + 0.6, y + 0.02, z), (x + 0.6, y + 0.05, z), (x, y + 0.03, z)], (236, 222, 190), emit=True))
    Q += kit.disc(np.array([o[0] + 20, 30.0, o[2] - 70.0]), 4.0, 14, (255, 250, 220), 'z')
    return Q
def court_lights(t):
    o = COURT_O
    return [(tuple(o + np.array([18, 28, -30])), (255, 248, 232), 36.0), (tuple(o + np.array([-10, 10, 10])), (210, 230, 255), 10.0), (tuple(o + np.array([0, 4, -4])), (255, 250, 240), 3.0)]
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((1.9, 1.7, 3.6), (0.2, 1.4, 6.0), 58),
                 table=shot((-1.6, 1.9, 3.4), tuple(TABLE_C + np.array([0, 1.0, 0])), 58),
                 windows=shot((0.0, 1.6, 2.0), (0.0, 4.0, 15.0), 62)),
    '16x9': dict(wide=shot((0.0, 3.0, -2.5), (0.0, 3.0, 12.0), 74),
                 table=shot((-3.0, 2.2, 3.0), tuple(TABLE_C + np.array([0, 0.9, 0])), 66),
                 court=shot(tuple(COURT_O + np.array([0, 1.6, -4.5])), tuple(COURT_O + np.array([0, 1.4, 6.0])), 70)),
}
