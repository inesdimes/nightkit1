"""BRIGHT DUSTY STARTER COURTYARD GATE - modular set (Insert Disc 2, 18 Dec 2026; first used by skill_tree_phd).
Palette: hot noon sun, dusty OCHRE / terracotta packed-earth ground, cream whitewashed stone walls with terracotta roof caps, a big
arched gate with open SAGE-GREEN plank doors, a bright cobalt sky with blocky white clouds, ochre dust motes drifting in the light.
Props: STARTER ZONE sign board (decal), crates + a hay bale, a wooden practice dummy, little green shrubs, wall torches (unlit, noon).

World: ground y = 0; the gate wall along z = GZ, opening x in [-GW/2, GW/2], height GH; the courtyard is z < GZ (camera side),
the road continues beyond the gate (z > GZ) to green hills.
    import scenes.starter_courtyard as SC
    SC.static() / SC.dynamic(t) / SC.lights(t) / SC.FOG / SC.FOG_RANGE / SC.AMBIENT / SC.DECALS / SC.CAMS['9x16'][...]
Stills: python tools/scene_catalog.py starter_courtyard"""
import math
import numpy as np
from nightkit import fx
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'starter_courtyard'
PALETTE = 'noon sun, dusty ochre/terracotta ground, cream whitewashed walls + terracotta caps, sage-green gate doors, cobalt sky'
DIRT_A = (198, 146, 92); DIRT_B = (186, 134, 84); DIRT_C = (208, 160, 104); PATH = (220, 184, 130)
WALL = (214, 204, 180); WALL_D = (198, 186, 162); WALL_S = (176, 162, 136); CAP = (186, 92, 60); CAP_D = (150, 70, 46)
DOOR = (96, 132, 98); DOOR_D = (74, 106, 78); IRON = (60, 58, 62); WOOD = (150, 104, 62); WOOD_D = (116, 78, 46)
HAY = (226, 196, 108); SHRUB = (90, 150, 70); HILL = (120, 176, 96); HILL_D = (96, 150, 80)
FOG = (176, 206, 240); FOG_RANGE = (26.0, 70.0); AMBIENT = 0.5
GZ = 7.0; GW = 2.8; GH = 3.3; WH = 4.4; XW = 9.0; ZF = -6.0; ZB = 30.0

def ground():
    def col(i, j, x, z, y):
        if abs(x) < 1.3 + 0.08 * math.sin(z * 0.9): return PATH if (i + j) % 2 else (212, 176, 122)
        k = (i * 7 + j * 11) % 5; return DIRT_C if k == 0 else (DIRT_A if (i + j) % 2 else DIRT_B)
    return kit.terrain(lambda x, z: 0.0 if z < GZ + 2 else -0.02 * (z - GZ - 2), -XW, XW, ZF, ZB, 1.0, col, mat='dirt')
def gate_wall():
    Q = []; z0, z1 = GZ, GZ + 0.7; gx0, gx1 = -GW / 2, GW / 2
    def wc(i, j): return (WALL, WALL_D)[(i + j) % 2]
    Q += kit.wall_z(z0, -XW, gx0, 0, WH, 1.1, 0.75, wc, 'stone', stagger=0.5) + kit.wall_z(z0, gx1, XW, 0, WH, 1.1, 0.75, wc, 'stone', stagger=0.5)
    Q += kit.wall_z(z0, gx0, gx1, GH + 0.6, WH, 1.1, 0.75, wc, 'stone')
    Q.append(q([(gx0, GH, z0), (gx1, GH, z0), (gx1, GH + 0.6, z0), (gx0, GH + 0.6, z0)][::-1], WALL_S, mat='stone'))
    n = 9                                                                                   # the arch (a half-octagon) inside the opening
    for k in range(n):
        a0, a1 = PI * k / n, PI * (k + 1) / n; r = GW / 2
        p0 = (r * math.cos(a0), GH - 0.5 + 0.6 * math.sin(a0)); p1 = (r * math.cos(a1), GH - 0.5 + 0.6 * math.sin(a1))
        Q.append(q([(p0[0], p0[1], z0 - 0.01), (p1[0], p1[1], z0 - 0.01), (p1[0], GH + 0.6, z0 - 0.01), (p0[0], GH + 0.6, z0 - 0.01)], WALL, mat='stone'))
        Q.append(q([(p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)], WALL_S, mat='stone'))
    for sx in (-1, 1):                                                                      # jambs (depth of the wall)
        x = sx * GW / 2; Q.append(q([(x, 0, z0), (x, GH - 0.5, z0), (x, GH - 0.5, z1), (x, 0, z1)][::(1 if sx > 0 else -1)], WALL_S, mat='stone'))
        Q += box(x - 0.18 * sx - 0.18, x - 0.18 * sx + 0.18, 0, GH + 0.9, z0 - 0.22, z0, WALL_S, top=CAP, mat='stone')   # buttress
    Q += box(-XW, XW, WH, WH + 0.25, z0 - 0.15, z1 + 0.1, CAP, top=CAP_D, mat='rock')                    # terracotta cap
    for x in np.arange(-XW + 0.4, XW, 1.0):                                                 # crenels
        Q += box(x, x + 0.55, WH + 0.25, WH + 0.75, z0 - 0.05, z1, WALL_D, top=CAP, mat='stone')
    Q += box(-XW, XW, 0, 0.35, z0 - 0.08, z0, WALL_S, mat='stone')                       # plinth
    return Q
def doors():
    """two open sage-green plank doors swung back against the wall (hinges on the jambs)"""
    Q = []
    for sx in (-1, 1):
        x0 = sx * GW / 2; x1 = x0 + sx * 1.35; z = GZ - 0.12
        for k in range(5):
            a = x0 + (x1 - x0) * k / 5; b = x0 + (x1 - x0) * (k + 1) / 5
            Q += box(min(a, b) + 0.01, max(a, b) - 0.01, 0.05, GH - 0.25, z - 0.08, z, DOOR if k % 2 else DOOR_D, mat='wood')
        for y in (0.6, GH - 0.9): Q += box(min(x0, x1), max(x0, x1), y, y + 0.12, z - 0.11, z - 0.08, IRON, mat='metal')
    return Q
def crates():
    Q = []
    for (x, z, s, yaw) in ((-3.6, 4.6, 0.8, 0.2), (-2.75, 5.2, 0.65, -0.3), (-3.4, 4.7, 0.55, 0.6)):
        y0 = 0.8 if s == 0.55 else 0.0
        Q += kit.obox((x, y0 + s / 2, z), yaw, (s / 2, s / 2, s / 2), WOOD, top=(170, 122, 76), mat='wood')
    Q += kit.obox((3.8, 0.45, 4.8), 0.3, (0.9, 0.45, 0.6), HAY, top=(236, 210, 124), mat='canvas')       # hay bale
    # practice dummy: post + cross bar + sack head
    x, z = 4.6, 2.6
    Q += kit.cyl((x, 0, z), 0.07, 0, 1.55, 6, WOOD_D, mat='wood') + box(x - 0.5, x + 0.5, 1.2, 1.3, z - 0.05, z + 0.05, WOOD, mat='wood')
    Q += kit.cyl((x, 0, z), 0.22, 0.75, 1.3, 7, (200, 176, 130), top=(210, 186, 140), mat='canvas') + kit.cyl((x, 0, z), 0.17, 1.55, 1.9, 7, (210, 186, 140), top=(220, 196, 150), mat='canvas')
    for (x, z) in ((-5.5, 6.4), (5.8, 6.3), (-1.9, 6.6), (2.0, 6.6)):                       # shrubs at the wall foot
        Q += kit.cyl((x, 0, z), 0.42, 0, 0.6, 7, SHRUB, top=(110, 172, 84), mat='grass')
    return Q
def sign():
    x, z = -2.45, 3.6
    Q = kit.cyl((x - 0.55, 0, z), 0.06, 0, 2.1, 6, WOOD_D, mat='wood') + kit.cyl((x + 0.55, 0, z), 0.06, 0, 2.1, 6, WOOD_D, mat='wood')
    Q += box(x - 0.78, x + 0.78, 1.25, 2.05, z - 0.06, z, WOOD, mat='wood')
    return Q
def outside():
    """beyond the gate: the road, green hills, a lone tree (seen through the arch)"""
    Q = []
    for k, (x, z, r, h) in enumerate(((-9, 40, 14, 5), (8, 44, 16, 6), (0, 52, 20, 8), (-20, 34, 10, 4), (20, 36, 11, 4))):
        n = 10
        for i in range(n):
            a0, a1 = PI * i / n, PI * (i + 1) / n
            Q.append(q([(x + r * math.cos(a0), h * math.sin(a0) - 0.5, z), (x + r * math.cos(a1), h * math.sin(a1) - 0.5, z), (x + r * math.cos(a1), -0.5, z), (x + r * math.cos(a0), -0.5, z)][::-1],
                       HILL if (i + k) % 2 else HILL_D, mat='grass'))
    Q += kit.cyl((3.5, 0, 22), 0.25, 0, 2.2, 6, WOOD_D, mat='wood') + kit.cyl((3.5, 0, 22), 1.4, 2.0, 3.6, 7, (90, 150, 70), top=(110, 170, 80), mat='grass')
    return Q
def sky():
    Q = kit.sky_dome((0, 0, 8), 90, [(0.0, (190, 214, 240)), (0.15, (130, 180, 240)), (0.45, (70, 130, 226)), (1.0, (40, 92, 200))], n=18, drop=6.0)
    for k, (a, e, w, h) in enumerate(((0.2, 0.32, 14, 4), (-0.5, 0.28, 10, 3), (0.9, 0.4, 12, 3.5), (-1.2, 0.36, 9, 3), (0.0, 0.5, 16, 4))):
        R = 80; c = np.array([R * math.cos(e) * math.sin(a), R * math.sin(e) - 6, 8 + R * math.cos(e) * math.cos(a)]); r = np.array([math.cos(a), 0, -math.sin(a)])
        for i in range(3):
            o = c + r * (i - 1) * w * 0.4 + np.array([0, (i % 2) * h * 0.25, 0])
            Q.append(q([o - r * w / 2 + (0, h / 2, 0), o + r * w / 2 + (0, h / 2, 0), o + r * w / 2 - (0, h / 2, 0), o - r * w / 2 - (0, h / 2, 0)], (250, 250, 248), emit=True))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = ground() + gate_wall() + doors() + crates() + sign() + outside() + sky()
    return list(_ST)
def dynamic(t):
    Q = []
    for k in range(34):                                                       # dust motes drifting through the sun
        u = ((t * 0.06 + k * 0.173) % 1.0); x = -5 + 10 * ((k * 0.391) % 1) + 0.8 * math.sin(t * 0.3 + k); y = 0.2 + 3.2 * ((k * 0.57) % 1) + 0.2 * math.sin(t + k)
        z = -1 + 8 * u; s = 0.025
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (240, 214, 160), emit=True))
    return Q
def lights(t):
    return [((-6.0, 14.0, -4.0), (255, 244, 220), 11.0), ((4.0, 3.0, -2.0), (255, 226, 190), 3.0), ((0.0, 2.0, GZ + 3), (255, 240, 210), 4.0)]
DECALS = [Decal(kit.plate_z(-2.45 - 0.74, -2.45 + 0.74, 1.29, 2.01, 3.6 - 0.065, -1), [('STARTER ZONE', (60, 36, 20), 2, 10), ('LVL 1-3', (150, 40, 30), 3, 34)],
                (164, 62), bg=(226, 190, 132))]
CAMS = {
    '9x16': dict(hook=shot((0.6, 1.5, -1.0), (0.0, 1.4, 4.0), 62), gate=shot((2.6, 1.6, 0.0), (-0.2, 1.3, 4.2), 60), wide=shot((0.0, 2.4, -3.5), (0.0, 1.6, 6.0), 64)),
    '16x9': dict(wide=shot((0.0, 2.6, -5.0), (0.0, 1.8, 6.0), 80)),
}
