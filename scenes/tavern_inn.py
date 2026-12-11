"""TAVERN INN - modular set (Insert Disc 2, 10 Dec 2026). Palette: warm amber firelight + dark oak.
The RPG tavern every quest starts in: a low beamed hall, a big stone fireplace with a log fire on the back wall, the bar counter
along the right wall (shelves of bottles, two tapped barrels on a rack), round tables with stools, a staircase up the left wall to
the rooms. Props: assets/ale_mug, assets/quest_board (URGENT: 5 RATS), assets/wooden_barrel.
Easter egg plate over the bar: ROOMS 10 G = FULL HP (sleeping heals everything, always).

World: floor y = 0, room x in [-XW, XW], z in [0, ZD] (the camera side is z = 0, the fireplace wall z = ZD), ceiling CEIL.
    import scenes.tavern_inn as TI
    TI.static()  TI.dynamic(t)  TI.lights(t)  TI.DECALS  TI.CAMS['9x16' | '16x9'][preset]
    TI.FIRE_C (hearth centre)  TI.BAR_TOP (counter top y)  TI.MUGS (where the mugs stand)  TI.TABLES
Stills: python tools/scene_catalog.py tavern_inn"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.ale_mug import ale_mug
from assets.quest_board import quest_board, decal as board_decal
from assets.wooden_barrel import wooden_barrel

PI = math.pi
NAME = 'tavern_inn'
PALETTE = 'warm amber firelight + dark oak'
XW, ZD, CEIL = 5.0, 10.0, 4.2
OAK = (86, 54, 32); OAK_D = (64, 40, 24); OAK_L = (112, 72, 42); FLOOR_A = (118, 78, 46); FLOOR_B = (100, 64, 38)
PLASTER = (168, 128, 86); PLASTER_D = (150, 112, 74); STONE = (128, 112, 98); STONE_D = (102, 88, 78); SOOT = (22, 16, 14)
BOTTLES = ((60, 120, 70), (140, 50, 40), (70, 80, 150), (190, 150, 60))
FOG = (34, 20, 13); FOG_RANGE = (11.0, 30.0); AMBIENT = 0.2
FIRE_C = np.array([-1.7, 0.25, ZD - 0.55])
BAR_X0, BAR_X1, BAR_Z0, BAR_Z1, BAR_TOP = 2.7, 3.35, 1.6, 7.4, 1.08
TABLES = [np.array([-0.6, 0.0, 4.6]), np.array([-2.6, 0.0, 2.6])]
MUGS = [np.array([BAR_X0 + 0.25, BAR_TOP, 3.4]), np.array([BAR_X0 + 0.3, BAR_TOP, 4.9]), np.array([-0.45, 0.78, 4.5]), np.array([-0.8, 0.78, 4.75])]
BOARD_C = np.array([1.15, 0.0, ZD - 0.06]); BOARD_YAW = PI
STAIR = dict(x0=-XW, x1=-XW + 1.1, z0=5.2, z1=8.6, h=2.6, n=12)
EGG = kit.plate_x(4.2, 6.2, 3.22, 3.72, XW - 0.07, -1)                      # ROOMS 10 G = FULL HP, right wall over the bar

def static():
    Q = []
    # floor: long planks (running along z), ceiling boards
    Q += kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.5, lambda i, j: FLOOR_A if (i + (j // 3)) % 2 else FLOOR_B, 'wood')
    Q += kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 1.25, lambda i, j: OAK_D if i % 2 else OAK, 'wood')
    # walls: plank wainscot to 1.2 m, warm plaster above (doors / fireplace cut out)
    wain = lambda i, j: OAK if i % 2 else OAK_D
    plas = lambda i, j: PLASTER
    for x, side in ((-XW, 1), (XW, -1)):
        Q += kit.wall_x(x, 0, ZD, 0, 1.2, 0.4, 1.2, wain, 'wood'); Q += kit.wall_x(x, 0, ZD, 1.2, CEIL, 1.0, 1.0, plas, 'canvas')
        Q += box(x, x + side * 0.08, 1.15, 1.25, 0, ZD, OAK_L, mat='wood')                                   # chair rail
    hearth = lambda xm, ym: -2.9 < xm < -0.5
    Q += kit.wall_z(ZD, -XW, XW, 0, 1.2, 0.4, 1.2, wain, 'wood', skip=hearth); Q += kit.wall_z(ZD, -XW, XW, 1.2, CEIL, 1.0, 1.0, plas, 'canvas', skip=hearth)
    Q += kit.wall_z(0.0, -XW, XW, 0, CEIL, 1.0, 1.0, plas, 'canvas')
    # beams + posts (the dark oak frame that gives the room its silhouette)
    for z in (2.2, 5.0, 7.8):
        Q += box(-XW, XW, CEIL - 0.32, CEIL, z - 0.16, z + 0.16, OAK_D, mat='wood')
        for x in (-XW + 0.1, XW - 0.1): Q += box(x - 0.14, x + 0.14, 0, CEIL, z - 0.14, z + 0.14, OAK_D, mat='wood')
    Q += box(-XW, XW, CEIL - 0.26, CEIL, ZD - 0.2, ZD, OAK_D, mat='wood')
    # the fireplace: stone surround, dark firebox, mantel, hood up to the ceiling
    fx0, fx1 = -2.9, -0.5
    Q += box(fx0, fx1, 0, 0.28, ZD - 1.0, ZD, STONE_D, mat='stone')                                          # hearth stone
    for x0, x1 in ((fx0, fx0 + 0.45), (fx1 - 0.45, fx1)): Q += box(x0, x1, 0.28, 1.45, ZD - 0.7, ZD, STONE, mat='stone')
    Q += box(fx0 + 0.45, fx1 - 0.45, 0.28, 1.45, ZD - 0.08, ZD, SOOT)                                       # firebox back
    Q += box(fx0 - 0.1, fx1 + 0.1, 1.45, 1.62, ZD - 0.85, ZD, OAK_L, mat='wood')                             # mantel beam
    Q += box(fx0 + 0.1, fx1 - 0.1, 1.62, CEIL, ZD - 0.6, ZD, STONE, mat='stone')                              # hood
    for k in range(4): Q += box(fx0 + 0.1, fx1 - 0.1, 1.9 + k * 0.6, 1.93 + k * 0.6, ZD - 0.62, ZD - 0.6, STONE_D)
    for a in (-0.3, 0.35): Q += kit.retag(hd.limb((FIRE_C[0] - 0.45, 0.36, FIRE_C[2] + a * 0.2), (FIRE_C[0] + 0.45, 0.4, FIRE_C[2] - a * 0.3), 0.08, 0.08, (74, 46, 28), n=6, m=1), {}, 'bark')
    Q += box(-2.75, -2.55, 1.62, 1.95, ZD - 0.5, ZD - 0.3, (196, 186, 160))                                  # a skull-ish jar on the mantel
    # the bar: counter, foot rail, back shelves with bottles, barrel rack
    Q += box(BAR_X0, BAR_X1, 0, BAR_TOP - 0.06, BAR_Z0, BAR_Z1, OAK, side=OAK_D, mat='wood')
    Q += box(BAR_X0 - 0.12, BAR_X1 + 0.05, BAR_TOP - 0.06, BAR_TOP, BAR_Z0 - 0.1, BAR_Z1 + 0.1, OAK_L, mat='wood')
    Q += box(BAR_X0 - 0.2, BAR_X0 - 0.16, 0.18, 0.22, BAR_Z0, BAR_Z1, (170, 130, 60), mat='metal')
    for k, y in enumerate((1.45, 1.95, 2.45)):
        Q += box(XW - 0.45, XW - 0.02, y - 0.04, y, 2.0, 6.8, OAK_L, mat='wood')
        for j in range(10):
            z = 2.15 + j * 0.46 + 0.08 * (k % 2); c = BOTTLES[(j + k) % 4]; hh = 0.22 + 0.06 * ((j * 7 + k) % 3)
            Q += box(XW - 0.3, XW - 0.18, y, y + hh, z - 0.06, z + 0.06, c); Q += box(XW - 0.26, XW - 0.22, y + hh, y + hh + 0.08, z - 0.02, z + 0.02, c)
    Q += box(XW - 0.9, XW - 0.05, 0, 0.42, 6.9, 8.9, OAK_D, mat='wood')                                      # barrel rack
    Q += wooden_barrel((XW - 1.4, 0.42, 7.35), PI / 2, 0.95, tap=False, lying=True)
    Q += wooden_barrel((XW - 1.4, 0.42, 8.45), PI / 2, 0.95, tap=False, lying=True)
    Q += wooden_barrel((XW - 0.6, 0.0, 0.7), 0.4) + wooden_barrel((XW - 1.3, 0.0, 0.55), 1.2, 0.9)          # by the door side
    Q += box(XW - 0.12, XW - 0.07, 3.17, 3.77, 4.1, 6.3, (60, 34, 20), mat='wood')                              # the easter egg plank
    # tables + stools
    for k, c in enumerate(TABLES):
        Q += kit.cyl(c, 0.62, 0.72, 0.78, 10, OAK_L, top=OAK_L, mat='wood'); Q += kit.cyl(c, 0.1, 0.0, 0.72, 6, OAK_D, mat='wood')
        Q += kit.cyl(c, 0.35, 0.0, 0.05, 8, OAK_D, top=OAK_D, mat='wood')
        for a in (0.4, 2.3, 4.2):
            p = c + np.array([0.95 * math.cos(a + k), 0, 0.95 * math.sin(a + k)])
            Q += kit.cyl(p, 0.22, 0.42, 0.48, 8, OAK, top=OAK, mat='wood')
            for b in range(3):
                d = np.array([math.cos(b * 2.1), 0, math.sin(b * 2.1)]) * 0.15
                Q += kit.retag(hd.limb(tuple(p + d + np.array([0, 0.42, 0])), tuple(p + d * 1.3), 0.025, 0.025, OAK_D, n=4, m=1), {}, 'wood')
    # staircase up the left wall to a landing (the rooms)
    s = STAIR; n = s['n']; dz = (s['z1'] - s['z0']) / n; dh = s['h'] / n
    for k in range(n):
        Q += box(s['x0'], s['x1'], 0, dh * (k + 1), s['z0'] + k * dz, s['z0'] + (k + 1) * dz, OAK if k % 2 else OAK_L, mat='wood')
    Q += box(s['x0'], s['x1'] + 0.9, s['h'] - 0.12, s['h'], s['z1'], ZD, OAK_L, mat='wood')                  # landing
    for k in range(n + 1):
        z = s['z0'] + k * dz; Q += box(s['x1'] - 0.04, s['x1'], dh * k, dh * k + 0.95, z - 0.03, z + 0.03, OAK_D, mat='wood')
    Q += kit.retag(hd.limb((s['x1'] - 0.02, 0.95, s['z0']), (s['x1'] - 0.02, s['h'] + 0.95, s['z1']), 0.035, 0.035, OAK_L, n=4, m=1), {}, 'wood')
    Q += quest_board(BOARD_C, BOARD_YAW)
    for i, m in enumerate(MUGS): Q += ale_mug(m, 0.6 * i, 1.0, foam=1.0 if i != 2 else 0.0)
    return Q

def dynamic(t):
    Q = fx.flames(t, FIRE_C + np.array([0, 0.18, 0.05]), w=1.1, k=1.0, n=8, h=1.0, seed=4)
    for k_, (y0, y1, col) in enumerate(((0.3, 0.75, (190, 74, 24)), (0.75, 1.15, (110, 40, 16)))):              # the glowing firebox back
        Q += kit.box(FIRE_C[0] - 0.74, FIRE_C[0] + 0.74, y0, y1, ZD - 0.1, ZD - 0.09, col, emit=True)
    Q += fx.embers(t, FIRE_C + np.array([0, 0.3, 0]), box=(1.0, 1.4, 0.4), n=12, period=2.2, seed=2)
    Q += kit.box(FIRE_C[0] - 0.55, FIRE_C[0] + 0.55, 0.29, 0.31, FIRE_C[2] - 0.25, FIRE_C[2] + 0.25, (255, 120, 40), emit=True)   # coal bed
    for x, z in LANTERNS:                                                                  # hanging lanterns: glow + a chain
        Q += box(x - 0.1, x + 0.1, 2.95, 3.25, z - 0.1, z + 0.1, (255, 196, 96), emit=True)
        Q += box(x - 0.13, x + 0.13, 3.25, 3.3, z - 0.13, z + 0.13, (40, 30, 24)); Q += box(x - 0.01, x + 0.01, 3.3, CEIL, z - 0.01, z + 0.01, (40, 30, 24))
    return Q
LANTERNS = [(0.9, 3.2), (1.9, 6.4), (-2.6, 2.6)]
def lights(t):
    f = 0.85 + 0.1 * math.sin(t * 11) * math.sin(t * 6.7) + 0.05 * math.sin(t * 23)
    L = [(tuple(FIRE_C + np.array([0, 0.9, -0.9])), (255, 136, 50), 3.4 * f), (tuple(FIRE_C + np.array([0, 2.0, -3.0])), (255, 150, 70), 1.2 * f)]
    L += [((x, 2.8, z), (255, 186, 100), 1.15) for x, z in LANTERNS]
    L.append(((3.6, 3.0, 4.5), (255, 176, 90), 1.0))
    return L

DECALS = [board_decal(BOARD_C, BOARD_YAW),
          Decal(EGG, rows_centered(('ROOMS 10 G', '= FULL HP'), (140, 48), (240, 200, 110), 2), (140, 48))]
CAMS = {
    '16x9': dict(wide=shot((0.6, 2.1, 0.9), (-0.4, 1.3, 9.0), 80),
                 bar=shot((-0.6, 1.8, 2.6), (3.6, 1.9, 5.6), 66),
                 hearth=shot((-0.2, 1.4, 5.6), (-1.4, 1.2, 9.8), 70)),
    '9x16': dict(hook=shot((0.4, 1.45, 6.3), (-0.9, 1.25, 9.9), 64),
                 bar=shot((0.6, 1.55, 2.4), (3.4, 1.35, 5.2), 58),
                 board=shot((0.6, 1.5, 7.1), (1.15, 1.5, 9.9), 54)),
}
