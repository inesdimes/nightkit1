"""DUNGEON PRISON - modular set (Insert Disc 2, 10 Dec 2026). Palette: cold poison-green torchlight + wet dark grey stone.
A straight cell block: a flagstone corridor with puddles, four barred cells on each side, stone pillars between the cells with
green-flamed wall torches, hanging chains + shackles, ribbed vault. The hero cell (left, second) stands open: the tally wall
(DAY 999) on its back wall, a rusty lockpick glinting on the threshold.
Props: assets/iron_cell_door, assets/rusty_lockpick, assets/prison_tally_wall.
Easter egg plate over the hero cell: NEW GAME / STARTS HERE (every RPG opens in a cell).

World: floor y = 0; corridor x in [-XC, XC], cells out to x = +-XW, z from 0 to ZD (cells every CELL m from z = 0), ceiling CEIL.
    import scenes.dungeon_prison as DP
    DP.static()  DP.dynamic(t, door=0.78)  DP.lights(t)  DP.DECALS  DP.CAMS[...]
    DP.HERO_CELL (cell centre)  DP.DOOR_HINGE  DP.PICK_AT  DP.TORCHES  DP.green_flames(t, c)
Stills: python tools/scene_catalog.py dungeon_prison"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.iron_cell_door import iron_cell_door, bar_wall
from assets.rusty_lockpick import lockpick_floor
from assets.prison_tally_wall import tally_patch, decal as tally_decal

PI = math.pi
NAME = 'dungeon_prison'
PALETTE = 'cold poison-green torchlight + wet dark grey stone'
XC, XW, ZD, CELL, CEIL = 1.6, 5.0, 14.4, 3.6, 3.7
ST = (62, 64, 68); ST_D = (46, 48, 52); ST_L = (76, 78, 82); FLAG_A = (58, 60, 62); FLAG_B = (46, 48, 50); WET = (30, 40, 42)
MOSS = (44, 70, 40); STRAW = (104, 88, 52); IRON = (60, 62, 66)
FOG = (7, 10, 11); FOG_RANGE = (5.0, 19.0); AMBIENT = 0.1
HERO_CELL = np.array([-(XC + XW) / 2, 0.0, CELL * 1.5])               # left side, second cell
DOOR_W = 1.1
DOOR_HINGE = np.array([-XC, 0.0, CELL * 1.5 - DOOR_W / 2])
PICK_AT = np.array([-XC + 0.25, 0.0, CELL * 1.5 + 0.1])
TALLY_C = np.array([-XW + 0.02, 1.55, CELL * 1.5]); TALLY_N = np.array([1.0, 0, 0])
TORCHES = [(sx * (XC - 0.02), z) for z in (CELL, 2 * CELL, 3 * CELL) for sx in (-1, 1)]
EGG = kit.plate_x(CELL * 1.5 - 0.8, CELL * 1.5 + 0.8, 2.55, 2.95, -XC + 0.05, 1)

def static():
    Q = []
    stone = lambda i, j: (ST, ST_D, ST_L)[(i * 2 + j) % 3]
    # corridor flagstones (wet patches = darker, slightly green), cell floors (rougher, straw)
    Q += kit.tiles_floor(-XC, XC, 0, ZD, 0.0, 0.8, lambda i, j: WET if (i * 5 + j * 3) % 7 == 0 else (FLAG_A if (i + j) % 2 else FLAG_B), 'stone')
    for sx in (-1, 1):
        Q += kit.tiles_floor(min(sx * XC, sx * XW), max(sx * XC, sx * XW), 0, ZD, 0.0, 1.2, lambda i, j: FLAG_B if (i + j) % 2 else ST_D, 'rock')
    Q += kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 1.2, lambda i, j: ST_D, 'stone')
    # outer walls (block courses), end walls
    for x in (-XW, XW): Q += kit.wall_x(x, 0, ZD, 0, CEIL, 0.9, 0.45, stone, 'stone')
    Q += kit.wall_z(ZD, -XW, XW, 0, CEIL, 0.9, 0.45, stone, 'stone', stagger=0.5)
    Q += [q([(-0.75, 0, ZD - 0.02), (0.75, 0, ZD - 0.02), (0.75, 2.2, ZD - 0.02), (0.75, 2.2, ZD - 0.02)], (4, 8, 6))]
    Q += box(-0.75, 0.75, 0, 2.2, ZD - 0.03, ZD - 0.02, (4, 8, 6), emit=True)                                   # the dark way on (a doorway)
    Q += box(-0.95, 0.95, 2.2, 2.5, ZD - 0.12, ZD, ST_L, mat='stone')
    Q += kit.wall_z(0.0, -XW, XW, 0, CEIL, 0.9, 0.45, stone, 'stone', stagger=0.5)
    # cell dividers = thick pillars on the corridor side (the torches hang on them)
    for k in range(1, 4):
        z = k * CELL
        for sx in (-1, 1):
            Q += box(sx * XC, sx * XW, 0, CEIL, z - 0.18, z + 0.18, ST_D, mat='stone')
            Q += box(sx * (XC - 0.12), sx * (XC + 0.3), 0, CEIL, z - 0.32, z + 0.32, ST, top=ST_L, mat='stone')
        Q += box(-XC - 0.3, XC + 0.3, CEIL - 0.35, CEIL, z - 0.22, z + 0.22, ST_L, mat='stone')            # vault rib over the corridor
    # cell fronts: bars with a door opening in the middle of each cell
    for k in range(4):
        z0, z1 = k * CELL + 0.32, (k + 1) * CELL - 0.32; zm = (k + 0.5) * CELL
        for sx in (-1, 1):
            x = sx * XC
            Q += bar_wall((x, 0, z0), (x, 0, zm - DOOR_W / 2 - 0.05), CEIL - 0.35, 0.22)
            Q += bar_wall((x, 0, zm + DOOR_W / 2 + 0.05), (x, 0, z1), CEIL - 0.35, 0.22)
            Q += box(x - 0.05, x + 0.05, 2.25, CEIL - 0.35, zm - DOOR_W / 2, zm + DOOR_W / 2, IRON, mat='metal')     # transom over the door
            if not (sx < 0 and k == 1):                                                                       # every door shut but the hero's
                Q += iron_cell_door((x, 0, zm - DOOR_W / 2), -PI / 2 if sx < 0 else PI / 2, 0.0, DOOR_W, 2.2) if sx < 0 else \
                     iron_cell_door((x, 0, zm + DOOR_W / 2), PI / 2, 0.0, DOOR_W, 2.2)
    # cell furniture: straw beds, buckets, chains with shackles
    for k in range(4):
        for sx in (-1, 1):
            zc = (k + 0.5) * CELL
            Q += box(sx * (XW - 0.1), sx * (XW - 1.0), 0, 0.12, zc + 0.3, zc + 1.4, STRAW, mat='canvas')
            Q += chain((sx * (XW - 0.06), 2.6, zc - 0.9), 1.4)
    Q += moss()
    Q += tally_patch(TALLY_C, TALLY_N, 1.5, 1.1)
    Q += box(-XC + 0.02, -XC + 0.08, 2.48, 3.02, CELL * 1.5 - 0.86, CELL * 1.5 + 0.86, (40, 34, 26), mat='wood')     # the easter egg plank
    Q += lockpick_floor(PICK_AT, 0.7, 1.4)
    return Q
def chain(top, length, link=0.09):
    """hanging chain (alternating link orientation) ending in an open shackle"""
    top = np.asarray(top, float); Q = []; n = int(length / link)
    for k in range(n):
        c = top - np.array([0, (k + 0.5) * link, 0]); R = hd.Ry(PI / 2 * (k % 2))
        Q += hd.bx(c, R, (0.035, link * 0.55, 0.008), IRON)
    e = top - np.array([0, n * link + 0.08, 0])
    for a in range(5):
        a0, a1 = PI * a / 5, PI * (a + 1) / 5
        Q += hd.limb(tuple(e + np.array([0.08 * math.cos(a0), -0.08 * math.sin(a0), 0])), tuple(e + np.array([0.08 * math.cos(a1), -0.08 * math.sin(a1), 0])), 0.014, 0.014, IRON, n=4, m=1)
    return kit.retag(Q, {}, 'metal')
def moss():
    """a few flat moss / damp streaks low on the corridor walls and pillars (no clutter, just colour)"""
    Q = []
    for k, (x, z, w, h) in enumerate(((-XC - 0.32, 3.4, 0.5, 0.35), (XC + 0.32, 7.0, 0.4, 0.5), (-XC - 0.32, 10.6, 0.45, 0.3), (XC + 0.32, 3.8, 0.3, 0.25))):
        n = np.array([1.0 if x > 0 else -1.0, 0, 0]) * -1
        Q += hd.decal((x, h / 2 + 0.05, z), n, (0, 1, 0), w, h, MOSS, lift=0.01)
    return kit.retag(Q, {}, 'slime')
def green_flames(t, c, k=1.0, seed=0):
    """fx.flames in poison green (same flicker logic, own colours)"""
    Q = fx.flames(t, c, w=0.16, k=0.55 * k, n=4, h=0.55, seed=seed)
    for f in Q:
        f['col'] = (170, 255, 150) if f['col'][1] > 150 else (40, 210, 90)
    Q += kit.box(c[0] - 0.05, c[0] + 0.05, c[1] - 0.02, c[1] + 0.08, c[2] - 0.05, c[2] + 0.05, (210, 255, 200), emit=True)      # hot core
    return Q
def torch_sconce(x, z):
    sx = 1 if x > 0 else -1; Q = []
    a = np.array([x, 1.85, z]); b = a + np.array([-sx * 0.28, 0.25, 0])
    Q += hd.limb(tuple(a), tuple(b), 0.03, 0.03, IRON, n=4, m=1)
    Q += hd.lathe(b - np.array([0, 0.06, 0]), np.eye(3), [(0.03, 0.0), (0.09, 0.12), (0.1, 0.16)], 6, IRON, cap1=False)
    return kit.retag(Q, {}, 'metal'), b + np.array([0, 0.12, 0])
def dynamic(t, door=0.78, pick_glint=None):
    Q = iron_cell_door(DOOR_HINGE, -PI / 2, door, DOOR_W, 2.2)
    for i, (x, z) in enumerate(TORCHES):
        sc, fire = torch_sconce(x, z); Q += sc; Q += green_flames(t, fire, seed=i)
    g = (0.5 + 0.5 * math.sin(t * 3.0)) ** 4 if pick_glint is None else pick_glint
    if g > 0.05:
        Q += [f for f in lockpick_floor(PICK_AT, 0.7, 1.4, glint=g) if f['emit']]
    for k in range(6):                                                                       # drips: little emissive beads falling
        ph = (t * 0.6 + k * 0.37) % 1.0; x = (-0.9, 0.7, -0.3, 1.1, -1.2, 0.2)[k]; z = 1.5 + k * 2.1
        Q += kit.box(x - 0.012, x + 0.012, CEIL * (1 - ph) - 0.02, CEIL * (1 - ph) + 0.02, z - 0.012, z + 0.012, (150, 200, 190), emit=True)
    return Q
def lights(t):
    L = []
    for i, (x, z) in enumerate(TORCHES):
        f = 0.85 + 0.15 * math.sin(t * 9 + i * 1.7) * math.sin(t * 5.3 + i)
        L.append(((x * 0.8, 2.2, z), (80, 255, 110), 1.45 * f))
    L.append(((HERO_CELL[0] + 1.2, 2.6, HERO_CELL[2]), (160, 180, 190), 0.6))                  # a little moonlight through a slit
    L.append(((0.0, 3.0, 1.0), (110, 170, 150), 0.3))
    return L

DECALS = [tally_decal(TALLY_C, TALLY_N, 1.5, 1.1),
          Decal(EGG, rows_centered(('NEW GAME', 'STARTS HERE'), (150, 40), (150, 255, 150), 2, gap=4), (150, 40))]
CAMS = {
    '16x9': dict(corridor=shot((0.35, 1.75, 0.6), (-0.1, 1.4, 12.0), 74),
                 cell=shot((0.9, 1.6, 4.0), (-4.8, 1.45, 5.7), 70),
                 bars=shot((1.0, 1.25, 7.6), (-1.6, 1.2, 4.8), 62)),
    '9x16': dict(hook=shot((0.9, 1.55, 4.3), (-4.9, 1.5, 5.55), 58),
                 corridor=shot((0.0, 1.6, 0.8), (-0.3, 1.5, 10.0), 58),
                 pick=shot((-0.75, 0.62, 6.1), (-1.35, 0.02, 5.5), 50)),
}
