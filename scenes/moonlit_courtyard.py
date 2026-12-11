"""MOONLIT COURTYARD - modular set (Insert Disc 2, 10 Dec 2026). Palette: deep navy moonlight + warm orange guard-torch contrast.
A castle courtyard at night: flagstone yard, crenellated curtain walls on three sides with a wall walk, a gatehouse with a dark
arched gate in the back wall, a round corner tower, a big low-poly full moon over the battlements, stars. Shadow bands along the
walls (darker flagstones: the engine has no shadow maps, so the shade is painted in). Two guard torch posts make warm pools.
Props: assets/stealth_bush (x3 along the left wall), assets/guard_torch_post (x2), assets/warning_sign (ALARM = OVERTIME).
Easter egg plate on the right wall: GUARDS NEVER LOOK UP.

World: floor y = 0, yard x in [-XW, XW], z in [0, ZD] (the gate wall is z = ZD), walls WALL_H tall.
    import scenes.moonlit_courtyard as MC
    MC.static()  MC.dynamic(t, torches=1.0)  MC.lights(t)  MC.DECALS  MC.CAMS[...]
    MC.BUSHES  MC.TORCH_POSTS  MC.SIGN_AT  MC.GATE_C  MC.PATROL (a guard's walk: list of floor points)
Stills: python tools/scene_catalog.py moonlit_courtyard"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.stealth_bush import stealth_bush
from assets.guard_torch_post import torch_post, torch_light
from assets.warning_sign import warning_sign, decal as sign_decal

PI = math.pi
NAME = 'moonlit_courtyard'
PALETTE = 'deep navy moonlight + warm orange guard-torch contrast'
XW, ZD, WALL_H, WALL_T = 8.0, 17.0, 5.2, 1.2
FLAG_A = (74, 84, 116); FLAG_B = (62, 72, 104); FLAG_S = (36, 42, 70); WALL = (76, 86, 124); WALL_D = (60, 68, 104); WALL_L = (92, 102, 140)
GATE_DARK = (8, 8, 16); WOOD = (80, 58, 40)
MOON = (236, 240, 255); MOON_D = (204, 212, 236); HALO = (40, 50, 96)
FOG = (12, 16, 38); FOG_RANGE = (14.0, 46.0); AMBIENT = 0.16
GATE_C = np.array([0.0, 0.0, ZD]); GATE_W, GATE_H = 2.6, 3.4
BUSHES = [np.array([-6.4, 0.0, 4.5]), np.array([-6.0, 0.0, 8.0]), np.array([-6.6, 0.0, 11.6])]
TORCH_POSTS = [np.array([2.6, 0.0, 7.5]), np.array([2.2, 0.0, 14.2])]
SIGN_AT = np.array([-2.6, 0.0, 13.6]); SIGN_YAW = PI - 0.35          # faces the yard (-z)
PATROL = [np.array([3.4, 0.0, 4.0]), np.array([3.4, 0.0, 14.5]), np.array([-3.0, 0.0, 15.0])]
MOON_C = np.array([-10.0, 24.0, 64.0]); MOON_R = 5.5
EGG = kit.plate_x(9.0, 12.0, 2.6, 3.4, XW - 0.03, -1)

def _wall_x(x, sx):
    """a curtain wall along z at x (inner face at x, thickness outwards), with merlons along its top"""
    Q = kit.wall_x(x, 0, ZD, 0, WALL_H, 1.4, 0.7, lambda i, j: (WALL, WALL_D, WALL_L)[(i + 2 * j) % 3], 'stone')
    Q += box(x, x + sx * WALL_T, WALL_H - 0.02, WALL_H, 0, ZD, WALL_D, mat='stone')
    for z in np.arange(0.4, ZD - 0.3, 1.3): Q += box(x + sx * (WALL_T - 0.5), x + sx * WALL_T, WALL_H, WALL_H + 0.75, z, z + 0.7, WALL, top=WALL_L, mat='stone')
    return Q
def static():
    Q = []
    def flag(i, j):                                                       # shadow bands at the foot of the walls
        x = -XW + (i + 0.5) * 1.0; z = (j + 0.5) * 1.0
        if x < -XW + 2.6 or z > ZD - 2.2: return FLAG_S if (i + j) % 2 else hd.shade(FLAG_S, 0.9)
        return FLAG_A if (i + j) % 2 else FLAG_B
    Q += kit.tiles_floor(-XW, XW, -4, ZD, 0.0, 1.0, flag, 'stone')
    Q += _wall_x(-XW, -1) + _wall_x(XW, 1)
    # back wall with the gatehouse: two towers flanking the arched gate
    wc = lambda i, j: (WALL, WALL_D, WALL_L)[(i + 2 * j) % 3]
    for x0, x1, y0 in ((-XW, -GATE_W / 2, 0.0), (GATE_W / 2, XW, 0.0), (-GATE_W / 2, GATE_W / 2, GATE_H)):       # three pieces: clean gate edges
        Q += kit.wall_z(ZD, x0, x1, y0, WALL_H, 1.4, 0.7, wc, 'stone', stagger=0.5)
    for z in np.arange(-XW + 0.4, XW - 0.3, 1.3): Q += box(z, z + 0.7, WALL_H, WALL_H + 0.75, ZD + 0.5, ZD + WALL_T, WALL, top=WALL_L, mat='stone')
    Q += box(-GATE_W / 2, GATE_W / 2, 0, GATE_H, ZD + 0.6, ZD + 0.62, GATE_DARK)
    for sx in (-1, 1):                                                    # gate tower blocks
        x0 = sx * (GATE_W / 2 + 0.1); x1 = sx * (GATE_W / 2 + 1.9)
        Q += box(x0, x1, 0, WALL_H + 2.2, ZD - 0.7, ZD + 0.6, WALL_D, top=WALL_L, mat='stone')
        for k in range(2): Q += box(x0 + sx * (0.2 + k * 0.95), x0 + sx * (0.75 + k * 0.95), WALL_H + 2.2, WALL_H + 2.85, ZD - 0.7, ZD - 0.2, WALL, top=WALL_L, mat='stone')
        Q += box(x0 + sx * 0.7, x0 + sx * 1.0, WALL_H, WALL_H + 0.9, ZD - 0.72, ZD - 0.7, (240, 180, 80), emit=True)   # lit arrow slit
    Q += box(-GATE_W / 2 - 0.1, GATE_W / 2 + 0.1, GATE_H, GATE_H + 0.5, ZD - 0.5, ZD + 0.6, WALL_L, mat='stone')      # lintel
    for k in range(6):                                                    # portcullis teeth hanging in the gate top
        x = -GATE_W / 2 + 0.25 + k * (GATE_W - 0.5) / 5; Q += box(x - 0.04, x + 0.04, GATE_H - 0.5, GATE_H, ZD - 0.2, ZD - 0.14, (50, 50, 60), mat='metal')
    # round corner tower (back left), outside the walls
    Q += kit.cyl((-XW - 1.0, 0, ZD + 0.2), 2.0, 0, WALL_H + 3.2, 10, WALL_D, top=WALL, mat='stone')
    for k in range(10):
        a = 2 * PI * (k + 0.5) / 10
        if k % 2: Q += kit.obox((-XW - 1.0 + 1.85 * math.cos(a), WALL_H + 3.55, ZD + 0.2 + 1.85 * math.sin(a)), -a, (0.3, 0.35, 0.2), WALL, mat='stone')
    # wall walk stairs up the right wall (silhouette + a guard route)
    for k in range(10):
        Q += box(XW - 1.2, XW, 0, 0.5 * (k + 1), 2.0 + k * 0.5, 2.5 + k * 0.5, WALL_D, top=WALL_L, mat='stone')
    # a cart + hay in the left shadow (cover), a well in the middle-left
    Q += box(-7.6, -6.4, 0.5, 1.0, 14.3, 16.2, WOOD, mat='wood'); Q += box(-7.5, -6.5, 1.0, 1.35, 14.4, 16.0, (150, 130, 74), mat='canvas')
    for z in (14.6, 15.9):
        for sx in (-1, 1): Q += kit.retag(hd.lathe(np.array([-7.0 + sx * 0.62, 0.42, z]), hd.Rz(PI / 2), [(0.42, 0.0), (0.42, 0.08)], 8, (60, 44, 30)), {}, 'wood')
    Q += kit.cyl((-2.8, 0, 6.0), 0.85, 0.0, 0.8, 10, WALL_L, top=(20, 24, 40), mat='stone')
    for sx in (-1, 1): Q += box(-2.8 + sx * 0.8 - 0.06, -2.8 + sx * 0.8 + 0.06, 0.8, 2.0, 5.94, 6.06, WOOD, mat='wood')
    Q += box(-3.7, -1.9, 2.0, 2.12, 5.9, 6.1, WOOD, mat='wood')
    # props
    for i, b in enumerate(BUSHES): Q += stealth_bush(b, 1.0 + 0.1 * (i % 2), seed=i)
    Q += warning_sign(SIGN_AT, SIGN_YAW)
    Q += box(XW - 0.05, XW - 0.02, 2.5, 3.5, 8.9, 12.1, (52, 40, 32), mat='wood')        # the easter egg plank
    return Q
def stars():
    r = np.random.default_rng(3); Q = []
    for k in range(70):
        x, y = r.uniform(-60, 60), r.uniform(10, 45); s = r.uniform(0.08, 0.2); c = int(r.uniform(150, 255))
        Q += [q([(x - s, y, 70), (x, y + s, 70), (x + s, y, 70), (x, y - s, 70)], (c, c, min(255, c + 20)), emit=True)]
    return Q
def moon():
    Q = kit.disc(MOON_C + np.array([0, 0, 1.0]), MOON_R * 1.6, 16, HALO, 'z') + kit.disc(MOON_C, MOON_R, 14, MOON, 'z')
    for (dx, dy, r) in ((-1.2, 0.8, 0.9), (1.4, -0.6, 0.7), (0.3, 1.9, 0.5)):              # craters
        Q += kit.disc(MOON_C + np.array([dx, dy, -0.05]), r, 7, MOON_D, 'z')
    return Q
_SKY = None
def dynamic(t, torches=1.0):
    global _SKY
    if _SKY is None: _SKY = stars() + moon()
    Q = list(_SKY)
    for i, c in enumerate(TORCH_POSTS): Q += torch_post(c, t + i * 0.7, torches)
    for sx in (-1, 1):                                                                # gate torches in wall brackets
        c = np.array([sx * (GATE_W / 2 + 0.5), 2.6, ZD - 0.75])
        Q += kit.box(c[0] - 0.05, c[0] + 0.05, 2.2, 2.6, c[2] - 0.05, c[2] + 0.05, WOOD)
        Q += fx.flames(t + sx, c, w=0.2, k=0.6 * torches, n=4, h=0.45, seed=7 + sx)
    return Q
def lights(t, torches=1.0):
    L = [((-3.0, 16.0, 2.0), (120, 150, 255), 20.0), ((4.0, 12.0, 14.0), (100, 130, 240), 9.0), ((-6.0, 10.0, 10.0), (110, 140, 255), 5.0)]   # moon fill (high, cold)
    for i, c in enumerate(TORCH_POSTS): L += torch_light(c, t + i * 0.7, torches)
    for sx in (-1, 1): L.append(((sx * (GATE_W / 2 + 0.6), 2.4, ZD - 1.2), (255, 150, 60), 0.9 * torches))
    return L

DECALS = [sign_decal(SIGN_AT, SIGN_YAW),
          Decal(EGG, rows_centered(('GUARDS NEVER', 'LOOK UP'), (150, 44), (230, 220, 190), 2, gap=4), (150, 44))]
CAMS = {
    '16x9': dict(wide=shot((0.5, 2.0, 0.6), (-0.6, 3.6, 16.0), 78),
                 bushes=shot((-2.2, 1.3, 2.4), (-6.3, 0.6, 8.5), 70),
                 gate=shot((1.0, 1.6, 9.0), (-0.6, 2.0, 16.5), 72)),
    '9x16': dict(hook=shot((-5.6, 1.0, 1.4), (-3.6, 2.6, 12.0), 62),
                 sign=shot((-0.8, 1.5, 10.4), (-2.6, 1.6, 13.6), 54),
                 torch=shot((0.4, 1.6, 4.4), (2.6, 2.1, 7.5), 58)),
}
