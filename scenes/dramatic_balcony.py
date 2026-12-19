"""DRAMATIC AMBER SUNSET BALCONY - modular set (Insert Disc 2, 18 Dec 2026; first used by character_helmet).
Palette: a huge low AMBER-ORANGE sun on the horizon, a sky going magenta-violet overhead, warm sandstone balcony floor + balustrade +
two columns, deep crimson banners, purple mountain silhouettes and far castle towers, slow drifting embers / petals (the cutscene look).

World: balcony floor y = 0, x in [-BW, BW], z in [BZ0, BZ1]; the balustrade along z = BZ1 (the view out over the valley is +z).
    import scenes.dramatic_balcony as DB
    DB.static() / DB.dynamic(t) / DB.lights(t) / DB.FOG / DB.FOG_RANGE / DB.AMBIENT / DB.DECALS / DB.CAMS['9x16'][...]
Stills: python tools/scene_catalog.py dramatic_balcony"""
import math
import numpy as np
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'dramatic_balcony'
PALETTE = 'huge amber sunset sun, magenta-violet sky, warm sandstone balcony, crimson banners, purple mountain silhouettes'
SAND = (214, 160, 110); SAND_D = (184, 128, 88); SAND_L = (232, 184, 130); BANNER = (150, 26, 40); BANNER_D = (110, 18, 30); GOLD = (220, 170, 70)
MTN = (96, 54, 110); MTN_D = (70, 40, 92); TOWER = (60, 34, 70)
FOG = (230, 120, 96); FOG_RANGE = (30.0, 120.0); AMBIENT = 0.46
BW, BZ0, BZ1 = 3.2, -3.0, 2.6
SUN_C = np.array([1.5, 4.5, 70.0]); SUN_R = 11.0

def balcony():
    Q = kit.tiles_floor(-BW, BW, BZ0, BZ1, 0.0, 0.8, lambda i, j: SAND if (i + j) % 2 else SAND_D, 'stone')
    Q += box(-BW - 0.1, BW + 0.1, -0.6, 0.0, BZ0, BZ1 + 0.25, SAND_D, mat='stone')
    z = BZ1                                                                              # balustrade: rail + base + balusters
    Q += box(-BW, BW, 0.0, 0.16, z, z + 0.24, SAND_D, top=SAND_L, mat='stone') + box(-BW - 0.05, BW + 0.05, 0.92, 1.04, z - 0.02, z + 0.26, SAND_L, top=SAND_L, mat='stone')
    for x in np.arange(-BW + 0.2, BW, 0.32):
        Q += kit.cyl((x, 0, z + 0.12), 0.06, 0.16, 0.92, 6, SAND, mat='stone') + kit.cyl((x, 0, z + 0.12), 0.085, 0.45, 0.62, 6, SAND_L, mat='stone')
    for x in (-BW, BW):                                                                  # side walls (low) + columns
        Q += box(x - 0.12 if x < 0 else x, x if x < 0 else x + 0.12, 0, 1.04, BZ0, BZ1, SAND_D, top=SAND_L, mat='stone')
        Q += kit.cyl((x * 0.92, 0, BZ1 - 0.1), 0.26, 0, 4.6, 8, SAND_L, mat='stone') + kit.cyl((x * 0.92, 0, BZ1 - 0.1), 0.36, 4.6, 4.9, 8, GOLD, mat='stone')
        Q += kit.cyl((x * 0.92, 0, BZ1 - 0.1), 0.36, 0, 0.25, 8, SAND_D, mat='stone')
    Q += box(-BW, BW, 4.9, 5.25, BZ1 - 0.45, BZ1 + 0.25, SAND_D, top=SAND, mat='stone')    # lintel between the columns
    Q += box(-BW, BW, 0, 4.9, BZ0 - 0.1, BZ0, SAND_D, mat='stone')                          # back wall (the palace)
    Q += box(-0.9, 0.9, 0, 2.6, BZ0, BZ0 + 0.05, (60, 30, 30), mat='wood')                  # doorway
    for x in (-1.9, 1.9):                                                                  # crimson banners on the back wall
        Q.append(q([(x - 0.42, 4.2, BZ0 + 0.06), (x + 0.42, 4.2, BZ0 + 0.06), (x + 0.42, 1.6, BZ0 + 0.06), (x - 0.42, 1.6, BZ0 + 0.06)], BANNER, mat='cloth'))
        Q.append(q([(x - 0.42, 1.6, BZ0 + 0.06), (x + 0.42, 1.6, BZ0 + 0.06), (x, 1.1, BZ0 + 0.06)], BANNER_D, mat='cloth'))
        Q += box(x - 0.08, x + 0.08, 2.9, 3.3, BZ0 + 0.07, BZ0 + 0.08, GOLD, emit=True)
    return Q
def backdrop():
    """the sunset: sky dome bands, the huge sun disc + halo rings, mountain ridges, far castle towers"""
    Q = kit.sky_dome((0, 0, 10), 110, [(0.0, (255, 170, 90)), (0.08, (250, 130, 90)), (0.25, (210, 80, 120)), (0.55, (120, 50, 130)), (1.0, (50, 26, 90))], n=20, drop=8.0)
    c = SUN_C; n = 22
    for r, col in ((SUN_R * 1.9, (255, 150, 90)), (SUN_R * 1.4, (255, 176, 96)), (SUN_R, (255, 214, 120))):
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            Q.append(q([c + (0, 0, -0.01 * r), c + (r * math.cos(a1), r * math.sin(a1), -0.01 * r), c + (r * math.cos(a0), r * math.sin(a0), -0.01 * r)], col, emit=True))
    for k, (z, h, col, ph) in enumerate(((52.0, 9.0, MTN, 0.0), (40.0, 6.0, MTN_D, 1.7), (30.0, 3.5, (60, 34, 76), 3.1))):
        xs = np.linspace(-70, 70, 26)
        for x0, x1 in zip(xs, xs[1:]):
            y0 = h * (0.55 + 0.45 * math.sin(x0 * 0.11 + ph) * math.cos(x0 * 0.05 + k)); y1 = h * (0.55 + 0.45 * math.sin(x1 * 0.11 + ph) * math.cos(x1 * 0.05 + k))
            Q.append(q([(x0, -6, z), (x1, -6, z), (x1, y1 - 4, z), (x0, y0 - 4, z)], col, emit=True))
    for (x, z, h, w) in ((-14, 34, 9, 1.6), (-11, 34, 12, 2.0), (-8.5, 34, 8, 1.4), (12, 36, 10, 1.8)):      # castle towers (silhouettes)
        Q.append(q([(x - w, -4, z), (x + w, -4, z), (x + w, h - 4, z), (x - w, h - 4, z)], TOWER, emit=True))
        Q.append(q([(x - w * 1.2, h - 4, z), (x + w * 1.2, h - 4, z), (x, h - 1, z)], TOWER, emit=True))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = balcony() + backdrop()
    return list(_ST)
def dynamic(t):
    Q = []
    for k in range(24):                                                    # drifting embers / petals in the warm wind
        u = ((t * 0.07 + k * 0.137) % 1.0); x = -4 + 8 * u + 0.4 * math.sin(t + k); y = 0.4 + 3.2 * ((k * 0.57) % 1) + 0.3 * math.sin(t * 0.8 + k)
        z = -2.0 + 5.5 * ((k * 0.391) % 1); s = 0.025
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 200, 120) if k % 3 else (255, 140, 160), emit=True))
    for x in (-1.9, 1.9):                                                  # banner sway (a bottom flap)
        sw = 0.12 * math.sin(t * 1.6 + x)
        Q.append(q([(x - 0.42, 1.62, BZ0 + 0.065), (x + 0.42, 1.62, BZ0 + 0.065), (x + 0.42 + sw, 1.3, BZ0 + 0.065 + abs(sw) * 0.3), (x - 0.42 + sw, 1.3, BZ0 + 0.065 + abs(sw) * 0.3)], BANNER, mat='cloth'))
    return Q
def lights(t):
    return [((1.5, 3.0, 12.0), (255, 170, 90), 9.0), ((0.0, 3.0, -1.5), (200, 140, 220), 1.6), ((-2.5, 2.0, 1.0), (255, 190, 120), 1.4)]
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((0.9, 1.5, -1.0), (-0.3, 1.5, 2.0), 56), sun=shot((0.0, 1.3, -2.4), (0.6, 2.6, 8.0), 62), wide=shot((-2.4, 2.0, -2.6), (0.6, 1.4, 2.2), 64)),
    '16x9': dict(wide=shot((0.0, 2.0, -2.8), (0.5, 2.4, 8.0), 80)),
}
