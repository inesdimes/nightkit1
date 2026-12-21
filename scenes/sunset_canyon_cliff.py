"""SUNSET CANYON CLIFF + STONE WATCHTOWER - modular set (Insert Disc 2, 21 Dec 2026; first used by examples/fall_damage_crisis.py).
Palette: warm GOLDEN sunset (a huge low sun disc, orange -> rose -> violet sky) + VIOLET / plum canyon walls with gold-lit rims, a warm
ochre dust canyon floor. A sheer cliff: the grassy-gold plateau top (y = CY, z < 0) with a stone watchtower + a little wooden railing
stub, a straight drop at z = 0 down to the canyon floor (y = 0), a dusty trail winding away down the canyon, scattered boulders + a
few dry shrubs, distant mesas, birds. The canyon floor is where heroes land (IMPACT) and where the cozy campfire sits (FIRE_AT).

World: canyon floor y = 0 (x in [-12, 12], z in [0, 40]); cliff top y = CY for z < 0; the drop face at z = 0.
    import scenes.sunset_canyon_cliff as SCC
    SCC.static() / SCC.dynamic(t) / SCC.lights(t) / SCC.FOG / SCC.FOG_RANGE / SCC.AMBIENT / SCC.DECALS / SCC.CAMS['9x16'][...]
    SCC.EDGE (the hero's spot on the lip), SCC.IMPACT, SCC.FIRE_AT, SCC.SIGN_C / sign_decal(rows) (the wooden safety sign on the floor)
Stills: python tools/scene_catalog.py sunset_canyon_cliff"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'sunset_canyon_cliff'
PALETTE = 'golden sunset sky + violet / plum canyon walls with gold rims, ochre dust floor, stone watchtower'
CY = 22.0
EDGE = np.array([0.0, CY, -0.32]); IMPACT = np.array([0.0, 0.0, 4.2]); FIRE_AT = np.array([-0.9, 0.0, 7.6])
SIGN_C = np.array([2.05, 1.35, 5.45]); SIGN_N = np.array([-0.45, 0.0, -0.9]); SIGN_W, SIGN_H = 1.35, 1.0
DUST_A = (210, 150, 96); DUST_B = (196, 136, 86); DUST_T = (226, 176, 116); ROCK_V = (112, 66, 112); ROCK_VD = (88, 50, 94); ROCK_VL = (150, 92, 136)
RIM = (240, 176, 96); TOP_A = (206, 164, 84); TOP_B = (190, 146, 72); TOWER = (150, 128, 120); TOWER_D = (120, 100, 98); WOOD = (110, 74, 46)
FOG = (232, 140, 110); FOG_RANGE = (26.0, 90.0); AMBIENT = 0.42
SUN_C = np.array([-14.0, 9.0, 70.0])

def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def floor():
    def y(x, z):
        return 0.04 * math.sin(x * 0.9 + z * 0.5) + (0.0 if abs(x - _trail_x(z)) < 0.7 else 0.06 * math.sin(x * 2.1) * math.cos(z * 1.7))
    def col(i, j, x, z, yy):
        if abs(x - _trail_x(z)) < 0.55: return DUST_T
        return DUST_A if (i + j) % 2 else DUST_B
    return kit.terrain(y, -12.0, 12.0, -0.5, 40.0, 0.8, col, mat='dirt')
def _trail_x(z): return -0.9 * math.sin(z * 0.22) - 0.2
def canyon_walls():
    Q = []
    for sx in (-1, 1):                                                                  # two violet walls, stepped strata, gold rims
        for j, z in enumerate(np.arange(-1.0, 40.0, 1.6)):
            xw = sx * (8.0 + 1.6 * math.sin(z * 0.15 + sx) + 0.6 * _h(j, 3 + sx))
            for k, (y0, y1) in enumerate(((-0.2, 5.0), (5.0, 10.0), (10.0, 15.5), (15.5, 18.0 + 4 * _h(j, 5)))):
                inset = sx * 0.5 * k; col = ROCK_VL if k == 3 else ((ROCK_V, ROCK_VD)[(j + k) % 2])
                Q.append(q([(xw + inset, y0, z), (xw + inset, y0, z + 1.6), (xw + inset, y1, z + 1.6), (xw + inset, y1, z)][::(1 if sx < 0 else -1)], col, mat='rock'))
            ytop = 18.0 + 4 * _h(j, 5); xt = xw + sx * 1.5
            Q.append(q([(xt, ytop, z), (xt + sx * 6, ytop, z), (xt + sx * 6, ytop, z + 1.6), (xt, ytop, z + 1.6)][::(1 if sx > 0 else -1)], RIM, mat='rock'))
    for k in range(5):                                                                  # far mesas (silhouettes)
        x = -26 + 13 * k + 4 * _h(k, 8); h = 8 + 7 * _h(k, 9)
        Q += box(x - 4, x + 4, -0.5, h, 52 + 6 * _h(k, 10), 58, (150, 80, 120), top=(236, 150, 110))
    return Q
def cliff():
    """the drop: plateau top (z < 0) + a sheer stepped face at z = 0 (violet with gold strata)"""
    Q = []
    for i, x in enumerate(np.arange(-8.0, 8.0, 1.0)):
        for j, y in enumerate(np.arange(-0.2, CY, 1.4)):
            d = 0.25 * (_h(i * 9 + j, 2) - 0.5); col = RIM if j % 5 == 4 else (ROCK_V if (i + j) % 2 else ROCK_VD)
            Q.append(q([(x, y, d), (x + 1.0, y, d), (x + 1.0, min(CY, y + 1.4), d), (x, min(CY, y + 1.4), d)], col, mat='rock'))
    def top(i, j): return TOP_A if (i + j) % 2 else TOP_B
    Q += kit.tiles_floor(-8.0, 8.0, -14.0, 0.0, CY, 1.0, top, 'grass')
    Q += box(-8.0, 8.0, CY - 0.4, CY, -0.12, 0.0, RIM, mat='rock')                     # the lip
    # watchtower behind the hero (square stone tower, crenellations, a dark window, a little flag)
    tx, tz = -2.6, -4.2
    Q += box(tx - 1.2, tx + 1.2, CY, CY + 7.5, tz - 1.2, tz + 1.2, TOWER, top=TOWER_D, mat='stone')
    for a in range(4):
        for k in range(3):
            u = -0.9 + k * 0.9
            c = (tx + u, tz - 1.2) if a == 0 else ((tx + 1.2, tz + u) if a == 1 else ((tx - u, tz + 1.2) if a == 2 else (tx - 1.2, tz - u)))
            Q += box(c[0] - 0.25, c[0] + 0.25, CY + 7.5, CY + 8.1, c[1] - 0.25, c[1] + 0.25, TOWER, mat='stone')
    Q += box(tx - 0.3, tx + 0.3, CY + 4.5, CY + 5.5, tz - 1.22, tz - 1.2, (30, 20, 26))
    Q += box(tx - 0.03, tx + 0.03, CY + 8.1, CY + 9.6, tz - 0.03, tz + 0.03, WOOD, mat='wood')
    # a short wooden railing stub (that stops right where the hero jumps)
    for x in (-3.6, -2.6, -1.6):
        Q += box(x - 0.05, x + 0.05, CY, CY + 0.9, -0.55, -0.45, WOOD, mat='wood')
    Q += box(-3.7, -1.5, CY + 0.8, CY + 0.88, -0.55, -0.45, WOOD, mat='wood')
    return Q
def props():
    Q = []
    for k in range(18):                                                                 # boulders + dry shrubs on the floor
        x = -7 + 14 * _h(k, 11); z = 2 + 30 * _h(k, 12)
        if abs(x - _trail_x(z)) < 1.2 or (abs(x - IMPACT[0]) < 2.0 and abs(z - IMPACT[2]) < 2.0): continue
        if _h(k, 13) > 0.5: Q += kit.cyl((x, 0, z), 0.35 + 0.4 * _h(k, 14), 0.0, 0.3 + 0.5 * _h(k, 15), 6, ROCK_VD, top=ROCK_VL, mat='rock')
        else: Q += kit.cyl((x, 0, z), 0.3, 0.0, 0.35, 5, (150, 120, 60), top=(176, 140, 70), mat='grass')
    # the wooden safety sign (2 posts + board; the text is a decal)
    side = np.cross(SIGN_N, [0, 1.0, 0]); side /= np.linalg.norm(side)
    for s in (-1, 1):
        p = SIGN_C + side * s * (SIGN_W / 2 - 0.08); Q += box(p[0] - 0.05, p[0] + 0.05, 0.0, SIGN_C[1] + SIGN_H / 2 + 0.1, p[2] - 0.05, p[2] + 0.05, WOOD, mat='wood')
    c = SIGN_C - SIGN_N * 0.04
    Q.append(q([c - side * SIGN_W / 2 * 1.04 + np.array([0, SIGN_H / 2 * 1.06, 0]), c + side * SIGN_W / 2 * 1.04 + np.array([0, SIGN_H / 2 * 1.06, 0]),
                c + side * SIGN_W / 2 * 1.04 - np.array([0, SIGN_H / 2 * 1.06, 0]), c - side * SIGN_W / 2 * 1.04 - np.array([0, SIGN_H / 2 * 1.06, 0])], (150, 104, 60), mat='wood'))
    return Q
def sky():
    Q = kit.sky_dome((0, 0, 10), 110, [(0.0, (255, 196, 120)), (0.08, (250, 150, 110)), (0.22, (220, 110, 130)), (0.45, (140, 80, 150)), (1.0, (60, 40, 100))], n=18, drop=8.0)
    Q += kit.disc(SUN_C + np.array([0, 0, 1.0]), 11.0, 18, (255, 170, 100), 'z') + kit.disc(SUN_C, 7.0, 18, (255, 236, 170), 'z')
    for k in range(6):                                                                  # long thin clouds lit from below
        y = 14 + 5 * k; x = -30 + 12 * _h(k, 21); w = 14 + 8 * _h(k, 22)
        Q.append(q([(x, y, 80), (x + w, y, 80), (x + w, y + 0.8, 80), (x, y + 0.8, 80)], (255, 170 - 8 * k, 140 + 6 * k), emit=True))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = floor() + canyon_walls() + cliff() + props() + sky()
    return list(_ST)
def dynamic(t):
    Q = []
    for k in range(5):                                                                  # birds gliding over the canyon
        u = (t * 0.03 + k * 0.2) % 1.0; x = -20 + 40 * u; y = 16 + 3 * _h(k, 30) + 0.4 * math.sin(t * 2 + k); z = 20 + 10 * _h(k, 31); f = 0.3 * math.sin(t * 6 + k)
        Q.append(q([(x - 0.5, y + f, z), (x, y, z), (x + 0.5, y + f, z), (x, y - 0.05, z)], (70, 40, 60), emit=True))
    for k in range(14):                                                                 # floating dust motes, gold
        ph = (t * 0.15 + _h(k, 40)) % 1.0; c = np.array([-5 + 10 * _h(k, 41), 0.3 + 3 * ph, 1 + 10 * _h(k, 42)]); s = 0.03
        Q.append(q([c + (-s, 0, 0), c + (0, s, 0), c + (s, 0, 0), c + (0, -s, 0)], (255, 220, 150), emit=True))
    return Q
def lights(t):
    return [((-20.0, 14.0, 60.0), (255, 190, 120), 26.0), ((6.0, 18.0, -10.0), (200, 150, 230), 8.0), ((0.0, 6.0, 8.0), (255, 170, 110), 3.0)]
def sign_corners(): return kit.plate(SIGN_C, SIGN_N, SIGN_W * 0.94, SIGN_H * 0.92)
def sign_decal(rows=None):
    rows = rows or [('CLIFF INCIDENT REPORT', (120, 30, 20), 2), ('ACCIDENTAL SLIP: 6%', (40, 26, 16), 2), ('"JUST CHECKING": 94%', (40, 26, 16), 2), ('SURVIVORS: BARELY', (150, 40, 24), 2)]
    size = (280, 170); h = sum(7 * sc for _, _, sc in rows) + 14 * (len(rows) - 1); y = (size[1] - h) // 2; R = []
    for s, col, sc in rows: R.append((s, col, sc, y)); y += 7 * sc + 14
    return Decal(sign_corners(), R, size, bg=(226, 190, 130), border=(120, 80, 44), lit=True)
DECALS = [sign_decal()]
CAMS = {
    '9x16': dict(hook=shot((2.0, CY + 1.0, -0.6), (0.0, CY + 0.6, 0.6), 58), floor=shot((-0.8, 1.4, 1.2), (0.6, 0.9, 5.2), 60),
                 wide=shot((3.0, 4.0, -4.0), (0.0, 6.0, 10.0), 64)),
    '16x9': dict(wide=shot((4.0, 6.0, -6.0), (0.0, 8.0, 12.0), 78)),
}
