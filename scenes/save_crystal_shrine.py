"""SAVE CRYSTAL SHRINE - modular set (Insert Disc 2, 11 Dec 2026). Palette: deep purple / navy stone + a glowing cyan crystal.
An octagonal temple hall: purple flagstones with a glowing rune ring, eight navy pillars with cyan-flame braziers between them, a
stepped round dais in the middle and, floating over it, the giant SAVE CRYSTAL (a spinning cyan octahedron with sparkles orbiting it).
A stone tablet in front of the dais: ARE YOU SURE? (YES / NO) - the save prompt every player fears. Easter egg on the back wall:
a plaque LAST SAVE: 47 HOURS AGO.

World: floor y = 0, the hall is centred on (0, 0, CZ) with radius RAD; the camera side is z < CZ. Ceiling CEIL.
    import scenes.save_crystal_shrine as SC
    SC.static()  SC.dynamic(t, glow=1.0)  SC.lights(t, glow=1.0)  SC.DECALS  SC.CAMS[...]
    SC.CRYSTAL_C (crystal centre)  SC.crystal(t, glow, spin)  SC.TABLET  SC.DAIS_TOP (y of the dais top)
Stills: python tools/scene_catalog.py save_crystal_shrine"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'save_crystal_shrine'
PALETTE = 'deep purple / navy stone + glowing cyan crystal'
CZ, RAD, CEIL = 8.0, 7.0, 7.5
STONE = (70, 50, 110); STONE_D = (52, 36, 86); STONE_L = (92, 70, 136); NAVY = (36, 40, 86); NAVY_D = (24, 26, 60); GOLD = (196, 164, 84)
CYAN = (90, 240, 255); CYAN_D = (40, 170, 210); CYAN_L = (200, 255, 255); RUNE = (70, 210, 240)
FOG = (10, 8, 26); FOG_RANGE = (9.0, 30.0); AMBIENT = 0.14
DAIS_TOP = 0.75; CRYSTAL_C = np.array([0.0, 3.0, CZ])
TABLET = np.array([0.0, 0.0, CZ - 2.9])
TAB_PLATE = kit.plate_z(-0.75, 0.75, 0.95, 1.75, TABLET[2] - 0.13, -1)
EGG_PLATE = kit.plate_z(-1.0, 1.0, 3.2, 3.7, CZ + RAD * 0.92 - 0.12, -1)

def _oct_pts(n=8, r=RAD):
    return [(r * math.cos(PI / 8 + 2 * PI * k / n), r * math.sin(PI / 8 + 2 * PI * k / n)) for k in range(n)]
def static():
    Q = []
    flag = lambda i, j: (STONE, STONE_D, STONE_L)[(i + 2 * j) % 3]
    Q += kit.tiles_floor(-RAD, RAD, CZ - RAD, CZ + RAD, 0.0, 1.0, flag, 'stone')
    Q += kit.tiles_ceiling(-RAD, RAD, CZ - RAD, CZ + RAD, CEIL, 1.4, lambda i, j: NAVY_D, 'stone')
    P8 = _oct_pts()
    for k in range(8):                                                      # the eight wall panels (two-sided quads) + pillars at the corners
        (x0, z0), (x1, z1) = P8[k], P8[(k + 1) % 8]
        if k == 5: continue                                                  # the camera-side panel stays open (the entrance)
        for j in range(5):
            y0, y1 = j * CEIL / 5, (j + 1) * CEIL / 5
            Q.append(q([(x0, y0, CZ + z0), (x1, y0, CZ + z1), (x1, y1, CZ + z1), (x0, y1, CZ + z0)], (NAVY, NAVY_D)[j % 2], mat='stone'))
        Q += kit.cyl((x0, 0, CZ + z0), 0.45, 0.0, CEIL, 8, STONE_L, top=STONE_L, mat='stone')
        Q += kit.cyl((x0, 0, CZ + z0), 0.62, 0.0, 0.35, 8, GOLD, top=GOLD, mat='metal')
    # the stepped dais
    for i, (r, y) in enumerate(((2.6, 0.25), (2.0, 0.5), (1.5, DAIS_TOP))):
        Q += kit.cyl((0, 0, CZ), r, 0.0, y, 16, (STONE_L, STONE, STONE_L)[i], top=(STONE, STONE_L, NAVY)[i], mat='stone')
    # the glowing rune ring on the floor (segments with gaps) + the dais top ring
    for k in range(24):
        if k % 3 == 2: continue
        a0, a1 = 2 * PI * k / 24, 2 * PI * (k + 0.8) / 24; r0, r1 = 3.3, 3.55
        Q.append(q([(r0 * math.cos(a0), 0.012, CZ + r0 * math.sin(a0)), (r1 * math.cos(a0), 0.012, CZ + r1 * math.sin(a0)),
                    (r1 * math.cos(a1), 0.012, CZ + r1 * math.sin(a1)), (r0 * math.cos(a1), 0.012, CZ + r0 * math.sin(a1))], RUNE, emit=True))
    # the stone tablet: ARE YOU SURE?
    Q += box(TABLET[0] - 0.8, TABLET[0] + 0.8, 0.0, 0.28, TABLET[2] - 0.28, TABLET[2] + 0.28, STONE_D, top=STONE_L, mat='stone')
    Q += box(TABLET[0] - 0.75, TABLET[0] + 0.75, 0.28, 1.82, TABLET[2] - 0.12, TABLET[2] + 0.12, STONE_L, mat='stone')
    Q += box(TABLET[0] - 0.79, TABLET[0] + 0.79, 1.78, 1.9, TABLET[2] - 0.15, TABLET[2] + 0.15, STONE_D, top=STONE_L, mat='stone')
    Q += box(-1.1, 1.1, 3.1, 3.8, CZ + RAD * 0.92 - 0.11, CZ + RAD * 0.92 - 0.05, (60, 46, 30), mat='wood')        # the easter-egg plaque
    return Q

def crystal(t, glow=1.0, spin=1.0, c=None, s=1.0):
    """the SAVE CRYSTAL: a tall octahedron (bright cyan, lighter top facets), bobbing, spinning, with an inner core"""
    c = CRYSTAL_C if c is None else np.asarray(c, float); c = c + np.array([0, 0.15 * math.sin(t * 1.4), 0]); a = t * 0.9 * spin
    R = hd.Ry(a); top = c + np.array([0, 1.35 * s, 0]); bot = c - np.array([0, 1.15 * s, 0]); Q = []
    ring = [c + R @ np.array([0.72 * s * math.cos(2 * PI * k / 6), 0.0, 0.72 * s * math.sin(2 * PI * k / 6)]) for k in range(6)]
    br = lambda col, k: tuple(int(min(255, v * (0.75 + 0.25 * glow) * k)) for v in col)
    for k in range(6):
        a_, b_ = ring[k], ring[(k + 1) % 6]
        Q.append(q([tuple(top), tuple(b_), tuple(a_), tuple(a_)], br(CYAN_L if k % 2 else CYAN, 1.0), emit=True))
        Q.append(q([tuple(bot), tuple(a_), tuple(b_), tuple(b_)], br(CYAN_D if k % 2 else CYAN, 0.95), emit=True))
    return Q
def sparkles(t, glow=1.0):
    Q = []
    for i in range(18):
        a = t * (0.6 + 0.07 * i) + i * 2.1; r = 1.3 + 0.35 * math.sin(i * 1.7); y = CRYSTAL_C[1] + 1.4 * math.sin(t * 0.8 + i)
        p = (r * math.cos(a), y, CZ + r * math.sin(a)); s = 0.05 * (0.5 + 0.5 * math.sin(t * 6 + i)) * glow
        if s < 0.01: continue
        Q.append(dict(q([(p[0] - s, p[1], p[2]), (p[0], p[1] + s, p[2]), (p[0] + s, p[1], p[2]), (p[0], p[1] - s, p[2])], CYAN_L, emit=True), wind=None))
    return Q
def braziers(t):
    Q = []
    for k, (x, z) in enumerate(_oct_pts(8, RAD - 1.3)):
        if k in (5, 6): continue
        c = (x, 0.0, CZ + z)
        Q += kit.cyl(c, 0.18, 0.0, 0.9, 6, (60, 60, 80), top=(30, 30, 40), mat='metal')
        Q += kit.cyl((x, 0.9, CZ + z), 0.32, 0.0, 0.14, 8, GOLD, top=(20, 40, 60), mat='metal')
        for j in range(4):                                                   # a cyan flame (four flickering diamonds)
            h = 0.3 + 0.12 * math.sin(t * 9 + j * 1.9 + k); w = 0.12 - 0.02 * j; y = 1.05 + j * 0.11
            Q.append(dict(q([(x - w, y, CZ + z), (x, y + h * (1 - j * 0.2), CZ + z), (x + w, y, CZ + z), (x, y - 0.05, CZ + z)],
                            (CYAN, CYAN_L, CYAN, CYAN_L)[j], emit=True), wind=None))
            Q.append(dict(q([(x, y, CZ + z - w), (x, y + h * (1 - j * 0.2), CZ + z), (x, y, CZ + z + w), (x, y - 0.05, CZ + z)],
                            (CYAN, CYAN_L, CYAN, CYAN_L)[j], emit=True), wind=None))
    return Q
def dynamic(t, glow=1.0):
    return crystal(t, glow) + sparkles(t, glow) + braziers(t)
def lights(t, glow=1.0):
    p = 0.85 + 0.15 * math.sin(t * 2.2)
    L = [(tuple(CRYSTAL_C), (90, 235, 255), 3.6 * p * glow), ((0.0, 5.5, CZ - 3.0), (150, 110, 255), 1.1), ((0.0, 2.0, CZ - 6.5), (190, 180, 255), 0.9)]
    for k, (x, z) in enumerate(_oct_pts(8, RAD - 1.3)):
        if k in (5, 6): continue
        L.append(((x, 1.6, CZ + z), (80, 220, 255), 0.55))
    return L

DECALS = [Decal(TAB_PLATE, [('ARE YOU', (200, 250, 255), 3, 10), ('SURE?', (200, 250, 255), 3, 40), ('> YES    NO', (255, 230, 140), 2, 78)], (150, 104), lit=True),
          Decal(EGG_PLATE, rows_centered(('LAST SAVE:', '47 HOURS AGO'), (170, 44), (240, 210, 140), 2, gap=4), (170, 44))]
CAMS = {
    '9x16': dict(hook=shot((0.0, 1.35, CZ - 5.6), (0.0, 2.6, CZ), 62),
                 tablet=shot((0.35, 1.45, CZ - 4.6), (0.0, 1.35, TABLET[2]), 50),
                 crystal=shot((1.6, 1.2, CZ - 3.0), (0.0, 3.2, CZ), 58)),
    '16x9': dict(wide=shot((0.0, 2.2, CZ - 6.6), (0.0, 2.6, CZ + 1.0), 78),
                 crystal=shot((2.6, 1.6, CZ - 3.4), (0.0, 3.0, CZ), 64),
                 tablet=shot((-1.2, 1.4, CZ - 5.0), (0.0, 1.3, TABLET[2]), 60)),
}
