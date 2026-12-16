"""DARK OBSIDIAN BOSS VAULT - modular set (Insert Disc 2, 16 Dec 2026; first used by wrong_class_loot).
Palette: dark CHARCOAL floor tiles + near-black OBSIDIAN (faceted hexagonal pillars with thin gold rune bands) + the boss's deep red
banners; light comes from four gold-flame braziers, the boss pedestal top light and (in the episode) the golden loot beam; a TOXIC-GREEN
backstage floor hatch hides behind the pedestal; a glowing pale EXIT archway in the right wall.

World: floor y = 0, x in [-XW, XW], z in [ZF, ZD]; the boss pedestal at PED_C; the hatch hole at HATCH_C (the floor leaves it open).
    import scenes.boss_vault as BV
    BV.static() / BV.dynamic(t) / BV.lights(t) / BV.FOG / BV.FOG_RANGE / BV.AMBIENT / BV.DECALS / BV.CAMS['9x16'][...]
    BV.PED_C  BV.PED_TOP  BV.HATCH_C  BV.EXIT_C  BV.BOSS_SPOT  BV.WB_C  BV.BIN_C
Stills: python tools/scene_catalog.py boss_vault"""
import math
import numpy as np
from nightkit import fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.goblin_hatch import HOLE

PI = math.pi
NAME = 'boss_vault'
PALETTE = 'dark charcoal tiles + black obsidian with gold rune bands, red boss banners, gold braziers, toxic-green hatch glow'
FL_A = (50, 50, 55); FL_B = (40, 40, 45); FL_C = (58, 57, 62); GROUT = (24, 24, 28)
WALL = (40, 37, 47); WALL_D = (31, 29, 38); OBS = (16, 15, 20); OBS_L = (30, 29, 36); OBS_E = (78, 76, 92)
RUNE = (240, 186, 70); PED = (74, 70, 82); PED_L = (96, 92, 104); PED_D = (56, 52, 64); TRIM = (200, 150, 60)
BANNER = (150, 24, 28); BANNER_D = (104, 16, 22); EXIT_GLOW = (255, 246, 220); BRAZ = (60, 54, 50); FLAME = (255, 200, 90)
FOG = (14, 12, 20); FOG_RANGE = (14.0, 42.0); AMBIENT = 0.3
XW, ZF, ZD, HT = 7.0, -6.0, 18.0, 10.0
PED_C = np.array([0.0, 0.0, 11.6]); PED_HX, PED_Z0, PED_Z1, PED_TOP = 1.9, 10.6, 12.6, 1.0
HATCH_C = np.array([2.6, 0.0, 13.75])
WB_C = np.array([0.25, 0.0, 13.6]); BIN_C = np.array([1.3, 0.0, 13.0])
BOSS_SPOT = np.array([2.1, 0.0, 7.6])
EXIT_C = np.array([XW, 0.0, 9.85]); EXIT_W, EXIT_H = 3.12, 5.04       # 17 Dec: +30 % wide / +40 % tall (was 2.4 x 3.6 at z 10.4), centred on the boss's
                                                                      # stroll line so his horns (4.2 m) + cape (2.9 m) clear it; no tile-grid hole any more
PILLARS = [(sx * 4.6, z) for sx in (-1, 1) for z in (0.0, 5.0, 13.4, 17.0)]
BRAZIERS = [(-3.2, 2.6), (3.4, 2.2), (-3.2, 14.6), (4.6, 15.2)]

def _sub(r, h):
    """rect r minus rect h (axis-aligned, (x0, x1, z0, z1)) -> up to 4 rects"""
    x0, x1, z0, z1 = r; a0, a1, b0, b1 = h
    if a1 <= x0 or a0 >= x1 or b1 <= z0 or b0 >= z1: return [r]
    out = []
    if z0 < b0: out.append((x0, x1, z0, b0))
    if b1 < z1: out.append((x0, x1, b1, z1))
    zz0, zz1 = max(z0, b0), min(z1, b1)
    if x0 < a0: out.append((x0, a0, zz0, zz1))
    if a1 < x1: out.append((a1, x1, zz0, zz1))
    return out
def floor():
    Q = []; step = 0.9; hw, hd_ = HOLE[0] / 2, HOLE[1] / 2
    hole = (HATCH_C[0] - hw, HATCH_C[0] + hw, HATCH_C[2] - hd_, HATCH_C[2] + hd_)
    xs = np.arange(-XW, XW + 1e-6, step); zs = np.arange(ZF, ZD + 1e-6, step)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            r = (xs[i] + 0.03, xs[i + 1] - 0.03, zs[j] + 0.03, zs[j + 1] - 0.03)                  # 3 cm grout gap shows the dark base
            k = (i * 7 + j * 13) % 5; col = FL_C if k == 0 else (FL_A if (i + j) % 2 else FL_B)
            for x0, x1, z0, z1 in _sub(r, hole): Q.append(q([(x0, 0.0, z0), (x0, 0.0, z1), (x1, 0.0, z1), (x1, 0.0, z0)], col, mat='stone'))
    for x0, x1, z0, z1 in _sub((-XW, XW, ZF, ZD), hole):                                            # grout base, 1 mm under the tiles
        Q.append(q([(x0, -0.002, z0), (x0, -0.002, z1), (x1, -0.002, z1), (x1, -0.002, z0)], GROUT))
    return Q
def pillar(x, z):
    Q = []; n = 6; r = 0.62
    for k in range(n):
        a0, a1 = 2 * PI * k / n + PI / 6, 2 * PI * (k + 1) / n + PI / 6
        p0 = (x + r * math.cos(a0), z + r * math.sin(a0)); p1 = (x + r * math.cos(a1), z + r * math.sin(a1))
        col = OBS_L if k % 2 else OBS
        Q.append(q([(p0[0], 0, p0[1]), (p1[0], 0, p1[1]), (p1[0], HT, p1[1]), (p0[0], HT, p0[1])], col, mat='rock'))
        e0 = (x + (r + 0.005) * math.cos(a0), z + (r + 0.005) * math.sin(a0))
        Q.append(q([(e0[0] - 0.02 * math.sin(a0), 0, e0[1] + 0.02 * math.cos(a0)), (e0[0] + 0.02 * math.sin(a0), 0, e0[1] - 0.02 * math.cos(a0)),
                    (e0[0] + 0.02 * math.sin(a0), HT, e0[1] - 0.02 * math.cos(a0)), (e0[0] - 0.02 * math.sin(a0), HT, e0[1] + 0.02 * math.cos(a0))], OBS_E))
    Q += kit.cyl((x, 0, z), 0.82, 0, 0.45, 6, PED_D, top=PED, mat='stone') + kit.cyl((x, 0, z), 0.8, HT - 0.6, HT, 6, PED_D, mat='stone')
    for y in (2.3, 2.42, 6.8):
        Q += kit.cyl((x, 0, z), r + 0.015, y, y + 0.06, 6, RUNE, emit=True)
    return Q
def banner(x, z, w=1.3, top=8.2, h=4.6):
    Q = [q([(x - w / 2, top, z), (x + w / 2, top, z), (x + w / 2, top - h, z), (x - w / 2, top - h, z)], BANNER, mat='cloth')]
    Q.append(q([(x - w / 2, top - h, z), (x + w / 2, top - h, z), (x, top - h - 0.6, z)], BANNER_D, mat='cloth'))
    Q += box(x - w / 2 - 0.12, x + w / 2 + 0.12, top, top + 0.08, z - 0.06, z, TRIM, mat='metal')
    Q += box(x - 0.08, x + 0.08, top - h * 0.45, top - h * 0.25, z - 0.01, z, (220, 170, 70), emit=True)       # gold sigil bar
    Q += box(x - 0.3, x + 0.3, top - h * 0.36, top - h * 0.34, z - 0.01, z, (220, 170, 70), emit=True)
    return Q
def pedestal():
    Q = []; c = PED_C
    Q += box(c[0] - PED_HX, c[0] + PED_HX, 0, PED_TOP, PED_Z0, PED_Z1, PED_D, top=PED_L, mat='stone', side=PED)
    Q += box(c[0] - PED_HX - 0.04, c[0] + PED_HX + 0.04, PED_TOP - 0.08, PED_TOP, PED_Z0 - 0.04, PED_Z1 + 0.04, TRIM, mat='metal')
    for k, (z0, y1) in enumerate(((PED_Z0 - 0.8, 0.33), (PED_Z0 - 0.4, 0.66))):                           # two front steps
        Q += box(c[0] - 1.1, c[0] + 1.1, 0, y1, z0, PED_Z0, PED if k else PED_D, top=PED_L, mat='stone')
    for sx in (-1, 1):                                                                                    # corner urns with gold rims
        Q += kit.cyl((c[0] + sx * (PED_HX - 0.25), 0, PED_Z0 + 0.3), 0.18, PED_TOP, PED_TOP + 0.35, 6, (40, 36, 46), top=(30, 26, 36), mat='rock')
        Q += kit.cyl((c[0] + sx * (PED_HX - 0.25), 0, PED_Z0 + 0.3), 0.2, PED_TOP + 0.33, PED_TOP + 0.38, 6, RUNE, emit=True)
    return Q
def exit_arch():
    Q = []; c = EXIT_C; z0, z1 = c[2] - EXIT_W / 2, c[2] + EXIT_W / 2
    Q.append(q([(XW + 0.6, 0, z0), (XW + 0.6, 0, z1), (XW + 0.6, EXIT_H, z1), (XW + 0.6, EXIT_H, z0)], EXIT_GLOW, emit=True))
    for zz in (z0, z1):                                                                                    # the opening's side walls (glow too)
        Q.append(q([(XW, 0, zz), (XW + 0.6, 0, zz), (XW + 0.6, EXIT_H, zz), (XW, EXIT_H, zz)], (230, 220, 196), emit=True))
    Q.append(q([(XW, EXIT_H, z0), (XW + 0.6, EXIT_H, z0), (XW + 0.6, EXIT_H, z1), (XW, EXIT_H, z1)], (210, 200, 176), emit=True))
    Q.append(q([(XW, 0.003, z0), (XW + 0.6, 0.003, z0), (XW + 0.6, 0.003, z1), (XW, 0.003, z1)], (240, 232, 210), emit=True))
    Q += box(XW - 0.12, XW, 0, EXIT_H + 0.3, z0 - 0.3, z0, PED_L, mat='stone') + box(XW - 0.12, XW, 0, EXIT_H + 0.3, z1, z1 + 0.3, PED_L, mat='stone')
    Q += box(XW - 0.12, XW, EXIT_H, EXIT_H + 0.3, z0 - 0.3, z1 + 0.3, PED_L, mat='stone')
    Q += box(XW - 0.06, XW, EXIT_H + 0.36, EXIT_H + 0.86, c[2] - 0.55, c[2] + 0.55, (20, 70, 30))                # EXIT sign plate (decal)
    for k in range(5):                                                                                     # light spill on the floor
        w = 0.25 + 0.3 * k; col = tuple(int(v * (0.42 - 0.07 * k)) for v in (255, 240, 200))
        Q.append(q([(XW - w, 0.004 + 0.0005 * k, z0 + 0.1 * k), (XW, 0.004 + 0.0005 * k, z0 - 0.05), (XW, 0.004 + 0.0005 * k, z1 + 0.05), (XW - w, 0.004 + 0.0005 * k, z1 - 0.1 * k)],
                   tuple(max(c_, f_) for c_, f_ in zip(col, FL_A)), emit=True))
    return Q
def brazier(x, z):
    Q = kit.cyl((x, 0, z), 0.07, 0, 1.15, 6, BRAZ, mat='metal') + kit.cyl((x, 0, z), 0.3, 0, 0.06, 6, BRAZ, mat='metal')
    Q += kit.cyl((x, 0, z), 0.32, 1.15, 1.35, 8, (90, 76, 60), top=(40, 20, 10), mat='metal') + kit.cyl((x, 0, z), 0.34, 1.33, 1.37, 8, RUNE, emit=True)
    return Q
def static():
    Q = floor()
    def wc(i, j): return (WALL, WALL_D)[(i + j) % 2]
    ez0, ez1 = EXIT_C[2] - EXIT_W / 2, EXIT_C[2] + EXIT_W / 2
    def skip_exit(zm, ym): return zm - 0.7 < ez1 and zm + 0.7 > ez0 and ym - 0.55 < EXIT_H      # every 1.4 x 1.1 tile the opening touches
    Q += kit.wall_z(ZD, -XW, XW, 0, HT, 1.4, 1.1, wc, 'stone', stagger=0.5)
    Q += kit.wall_z(ZF, -XW, XW, 0, HT, 1.4, 1.1, wc, 'stone', stagger=0.5)
    Q += kit.wall_x(-XW, ZF, ZD, 0, HT, 1.4, 1.1, wc, 'stone') + kit.wall_x(XW, ZF, ZD, 0, HT, 1.4, 1.1, wc, 'stone', skip=skip_exit)
    Q += kit.tiles_ceiling(-XW, XW, ZF, ZD, HT, 2.0, lambda i, j: (20, 18, 26), 'stone')
    hz = [a for a, b in kit._steps(ZF, ZD, 1.4) if a + 0.7 < ez1 and a + 0.7 + 0.7 > ez0]; hz0 = min(hz); hz1 = max(hz) + 1.4
    hy1 = max(b for a, b in kit._steps(0, HT, 1.1) if (a + b) / 2 - 0.55 < EXIT_H)
    for (a, b, c_, d_) in ((hz0, ez0, 0.0, hy1), (ez1, hz1, 0.0, hy1), (ez0, ez1, EXIT_H, hy1)):          # fill the tile hole back to the exact opening
        if b - a > 1e-3 and d_ - c_ > 1e-3: Q.append(q([(XW, c_, a), (XW, c_, b), (XW, d_, b), (XW, d_, a)], WALL_D, mat='stone'))
    for x, z in PILLARS: Q += pillar(x, z)
    for x in (-2.7, 2.7): Q += banner(x, ZD - 0.05)
    Q += banner(-XW + 0.05, 8.0, w=1.1) if False else []
    Q += pedestal() + exit_arch()
    for x, z in BRAZIERS: Q += brazier(x, z)
    return Q
def dynamic(t):
    Q = []
    for i, (x, z) in enumerate(BRAZIERS): Q += fx.flames(t + i * 0.5, np.array([x, 1.4, z]), w=0.22, k=0.6, n=4, h=0.4, seed=i)
    for k in range(30):                                                       # slow gold dust motes
        u = ((t * 0.04 + k * 0.131) % 1.0); x = -6 + 12 * ((k * 0.391) % 1) + 0.3 * math.sin(t * 0.3 + k); y = 0.4 + 6.0 * u; z = -2 + 18 * ((k * 0.73) % 1); s = 0.03
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 214, 140), emit=True))
    return Q
def lights(t):
    L = [((0.0, 6.5, 11.0), (255, 214, 150), 7.0), ((0.0, 5.0, -2.0), (150, 160, 230), 4.0), ((-3.0, 4.0, 8.0), (180, 170, 230), 2.5),
         ((XW - 0.5, 2.0, EXIT_C[2]), (255, 240, 210), 3.5)]
    for i, (x, z) in enumerate(BRAZIERS): L.append(((x, 1.9, z), (255, 180, 90), 1.6 + 0.15 * math.sin(t * 8 + i * 1.7)))
    return L
DECALS = [Decal(kit.plate_x(EXIT_C[2] - 0.5, EXIT_C[2] + 0.5, EXIT_H + 0.39, EXIT_H + 0.83, XW - 0.07, -1), [('EXIT', (120, 255, 140), 4, 6)], (100, 40), bg=(20, 70, 30), lit=False)]
CAMS = {
    '9x16': dict(hook=shot((0.3, 1.5, 2.2), (0.2, 1.8, 7.0), 60),
                 pedestal=shot((-2.0, 2.2, 5.0), (0.8, 1.2, 11.0), 58),
                 back=shot((1.3, 2.1, 17.2), (1.3, 0.9, 12.8), 60)),
    '16x9': dict(wide=shot((0.0, 3.4, -3.5), (0.0, 2.6, 12.0), 74),
                 back=shot((3.5, 2.4, 17.3), (0.5, 0.8, 11.5), 70)),
}
