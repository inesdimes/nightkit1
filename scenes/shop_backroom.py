"""SHOP BACKROOM - modular set (Insert Disc 2, 28 Dec 2026; unpicked_loot_story act 4). Palette: warm amber wood, neon paint accents.
The basement under the Village Item Shop: a workbench with paint cans + glitter jars, a wall of freshly painted neon swords, barrels and crates, the
trapdoor in the floor (HATCH) that comes up from the despawn tunnels, a chalkboard, and daylight falling through the gaps of the shop floor above.
    static()  dynamic(t, hatch=0..1, board=True)  lights(t)  BOARD corners; assets/paint_can, assets/shop_barrel"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot, Decal
from assets.paint_can import paint_can, glitter_jar
from assets.shop_barrel import shop_barrel, crate
from assets import loot_pile as LP
PI = math.pi; V = np.array
NAME = 'shop_backroom'; PALETTE = 'warm amber wood + neon paint'
XW, ZD, CEIL = 5.4, 7.6, 4.75; P1, P2, P3 = (134, 86, 50), (120, 76, 44), (146, 96, 58); BEAM = (92, 58, 36); FL1, FL2 = (112, 74, 46), (100, 64, 40); STEEL = (120, 118, 116)
FOG = (28, 14, 8); FOG_RANGE = (10.0, 26.0); AMBIENT = 0.27
BENCH = V((0.9, 0.0, 4.9)); BW, BD, BH = 1.7, 0.5, 0.92; HATCH = V((-3.2, 0.0, 4.2)); HW, HD = 1.25, 1.1; BOARD = kit.plate_z(-3.3, -0.9, 1.75, 3.35, ZD - 0.1, -1); LANT = V((0.9, 3.3, 4.2))
def static():
    Q = []; wl = lambda i, j: (P1, P2, P3)[i % 3]; fl = lambda i, j: FL1 if (i + j // 3) % 2 else FL2; x0, x1, z0, z1 = HATCH[0] - HW, HATCH[0] + HW, HATCH[2] - HD, HATCH[2] + HD
    for a, b, c, d in ((-XW, x0, 0, ZD), (x1, XW, 0, ZD), (x0, x1, 0, z0), (x0, x1, z1, ZD)): Q += kit.tiles_floor(a, b, c, d, 0.0, 0.5, fl, 'wood')
    for s in (0, 1): Q += kit.wall_x((x0, x1)[s], z0, z1, -4.5, 0, 1.1, 0.7, lambda i, j: (104, 108, 64), 'stone') + kit.wall_z((z0, z1)[s], x0, x1, -4.5, 0, 1.2, 0.7, lambda i, j: (92, 96, 58), 'stone')
    Q += kit.tiles_floor(x0, x1, z0, z1, -4.5, 1.2, lambda i, j: (150, 160, 80))
    for x in (x0 - 0.09, x1 + 0.01): Q += box(x, x + 0.08, 0, 0.05, z0 - 0.1, z1 + 0.1, BEAM, mat='wood')
    for z in (z0 - 0.09, z1 + 0.01): Q += box(x0, x1, 0, 0.05, z, z + 0.08, BEAM, mat='wood')
    for w, *a in ((kit.wall_z, ZD, -XW, XW), (kit.wall_z, 0.0, -XW, XW), (kit.wall_x, -XW, 0, ZD), (kit.wall_x, XW, 0, ZD)): Q += w(*a, 0, CEIL, 0.42, CEIL, wl, 'wood')
    n = 22                                                                                       # the shop floor above: planks with bright gaps
    for i in range(n): a = -XW + 2 * XW * i / n; b = a + 2 * XW / n - 0.035; Q.append(q([(a, CEIL, 0), (b, CEIL, 0), (b, CEIL, ZD), (a, CEIL, ZD)], (P2, P1, BEAM)[i % 3], mat='wood'))
    for z in (1.3, 3.6, 5.9): Q += box(-XW, XW, CEIL - 0.26, CEIL - 0.01, z - 0.13, z + 0.13, BEAM, mat='wood')
    b = BENCH; Q += box(b[0] - BW, b[0] + BW, BH - 0.09, BH, b[2] - BD, b[2] + BD, (164, 112, 68), mat='wood')
    for sx in (-1, 1):
        for sz in (-1, 1): Q += box(b[0] + sx * (BW - 0.12) - 0.07, b[0] + sx * (BW - 0.12) + 0.07, 0, BH - 0.09, b[2] + sz * (BD - 0.1) - 0.07, b[2] + sz * (BD - 0.1) + 0.07, BEAM, mat='wood')
    for i, (x, z, c) in enumerate(((-0.35, 5.15, (178, 62, 255)), (-0.62, 4.95, (70, 230, 255)), (2.35, 5.15, (255, 80, 160)))): Q += paint_can(V((x, BH, z)), c, 1.0, open_=i != 1)
    for x, c in ((1.95, (255, 226, 110)), (2.18, (160, 250, 255))): Q += glitter_jar(V((x, BH, 4.75)), c)
    for i, (x, z, c) in enumerate(((3.1, 5.3, (178, 62, 255)), (3.45, 5.05, (90, 255, 130)), (-0.95, 5.6, (255, 170, 50)))): Q += paint_can(V((x, 0, z)), c, 1.35, open_=i == 0)
    for x, z, r, c in ((0.2, 3.9, 0.3, (178, 62, 255)), (1.7, 3.6, 0.18, (70, 230, 255)), (2.6, 4.2, 0.22, (255, 80, 160)), (-0.8, 4.3, 0.14, (178, 62, 255))): Q += [f for f in [hd.face([(x + r * (1 + 0.25 * math.sin(k * 2.6)) * math.cos(k * PI / 5), 0.008, z + r * (1 + 0.25 * math.sin(k * 2.6)) * math.sin(k * PI / 5)) for k in range(10)], c)] if f and not f.update(wind=None, mat=None)]
    Q += box(-0.4, 4.6, 1.65, 1.72, ZD - 0.1, ZD, BEAM, mat='wood') + box(-0.4, 4.6, 3.35, 3.42, ZD - 0.1, ZD, BEAM, mat='wood')                                                                 # the rack of 'legendary' stock
    for i in range(9):
        c = ((178, 62, 255), (70, 230, 255), (255, 80, 160), (110, 255, 120), (255, 180, 50))[i % 5]; x = -0.1 + i * 0.56; Q += LP.place(LP.item_q('sword'), hd.Rx(-PI / 2) * 1.35, (x, 2.05, ZD - 0.13), c, 1.0)
    Q += box(-3.4, -0.8, 1.65, 3.45, ZD - 0.07, ZD - 0.03, BEAM, mat='wood') + [q([tuple(p) for p in BOARD], (34, 54, 48))]
    for x, z, s in ((4.5, 6.6, 1.0), (3.75, 6.75, 1.0), (4.6, 5.7, 1.0), (-4.7, 6.7, 1.05), (-4.75, 1.6, 1.0)): Q += shop_barrel(V((x, 0, z)), s=s)
    Q += crate(V((-4.6, 0, 2.7)), 0.2, 0.9) + crate(V((-4.5, 0.82, 2.75)), 0.5, 0.7) + crate(V((4.6, 0, 1.6)), -0.2, 1.0); return Q
def hatch_leaf(u):
    a = u * 1.95; h = V((HATCH[0] - HW, 0.03, HATCH[2])); R = hd.Rz(a); L = lambda p: h + R @ V(p); Q = []
    for i in range(5): z = -HD + 2 * HD * (i + 0.5) / 5; Q += tag(hd.bx(L((HW, 0.03, z)), R, (HW - 0.01, 0.03, HD / 5 - 0.008), P1 if i % 2 else P2), 'wood')
    for x in (0.4, 2 * HW - 0.4): Q += tag(hd.bx(L((x, 0.07, 0)), R, (0.06, 0.012, HD - 0.05), (70, 66, 64)), 'metal')
    return Q
def gap_light(t): return 0.9 + 0.1 * math.sin(t * 0.9)
def dynamic(t, hatch=0.0, shade_x=None):
    Q = hatch_leaf(hatch); n = 22; k = gap_light(t)
    for i in range(1, n):
        x = -XW + 2 * XW * i / n; c = tuple(int(v * k) for v in (255, 226, 150)); z0 = 0.0
        if shade_x is not None and abs(x - shade_x) < 0.35: c = (90, 60, 40)                     # someone stands on the plank above
        Q.append(q([(x - 0.036, CEIL + 0.01, 0), (x + 0.001, CEIL + 0.01, 0), (x + 0.001, CEIL + 0.01, ZD), (x - 0.036, CEIL + 0.01, ZD)], c, True))
    f = 0.94 + 0.06 * math.sin(t * 6.3) * math.sin(t * 2.7); y = LANT + V((0.02 * math.sin(t * 1.1), 0, 0)); Q += box(y[0] - 0.12, y[0] + 0.12, y[1] - 0.17, y[1] + 0.13, y[2] - 0.12, y[2] + 0.12, tuple(int(v * f) for v in (255, 206, 110)), emit=True)
    for s in (-0.2, 0.16): Q += box(y[0] - 0.16, y[0] + 0.16, y[1] + s - 0.03, y[1] + s + 0.03, y[2] - 0.16, y[2] + 0.16, (96, 70, 36), mat='metal')
    Q += box(y[0] - 0.01, y[0] + 0.01, y[1] + 0.18, CEIL, y[2] - 0.01, y[2] + 0.01, (50, 36, 24))
    for i in range(26):                                                                          # dust in the light
        a = i * 2.39; p = V((-4.5 + 9 * ((i * 0.618) % 1), 0.4 + (3.9 * ((i * 0.37) % 1) - t * 0.05 * (1 + i % 3)) % 3.9, 1.5 + 5.5 * ((i * 0.77) % 1) + 0.1 * math.sin(t + a))); s = 0.011
        Q.append(q([p + V((-s, 0, 0)), p + V((0, s, 0)), p + V((s, 0, 0)), p + V((0, -s, 0))], (230, 180, 110), True))
    return Q
def lights(t, hatch=0.0):
    f = 0.94 + 0.06 * math.sin(t * 6.3) * math.sin(t * 2.7); L = [(tuple(LANT + V((0, -0.3, -0.5))), (255, 196, 124), 2.1 * f), ((-2.8, 3.6, 3.0), (255, 208, 150), 1.4), ((3.6, 3.4, 5.6), (255, 170, 96), 1.3), ((0.0, 2.6, 0.8), (255, 176, 110), 1.3)]
    if hatch > 0.05: L.append(((HATCH[0], -0.6, HATCH[2]), (220, 255, 120), 2.4 * hatch))
    return L
DECALS = [Decal(BOARD, [('PROFIT MARGIN:', (236, 240, 230), 2, 26), ('9,400%', (255, 226, 90), 5, 58)], (220, 146))]
CAMS = {'16x9': dict(wide=shot((-0.6, 2.0, 0.3), (0.0, 1.6, 6.0), 84), bench=shot((0.2, 1.7, 1.9), (1.1, 1.2, 5.2), 62)), '9x16': dict(hook=shot((0.4, 1.7, 0.9), (0.9, 1.5, 6.0), 58))}
