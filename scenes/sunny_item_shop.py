"""SUNNY ITEM SHOP - modular set (Insert Disc 2, 28 Dec 2026; unpicked_loot_story act 4, upstairs). Palette: cream walls, teal trim, morning sun.
The cheerful village shop: a counter across the room, bright shelves, two sunlit windows in the right wall (x = XW), the street door in the left wall.
    static()  dynamic(t, door=0..1)  lights(t, door)   COUNTER_C, TOP_Y, DOOR_Z"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot, Decal
from assets.shop_counter import shop_counter, TOP_Y
PI = math.pi; V = np.array
NAME = 'sunny_item_shop'; PALETTE = 'cream walls + teal trim + morning sun'
XW, ZD, CEIL = 4.2, 7.4, 3.6; CR1, CR2 = (226, 208, 166), (216, 196, 154); TEAL, TEAL_D = (52, 140, 136), (40, 116, 116); FL1, FL2 = (176, 124, 76), (160, 110, 66); WOOD = (150, 98, 58); SKY = (170, 224, 255); SUN = (255, 238, 176)
FOG = (70, 62, 50); FOG_RANGE = (12.0, 40.0); AMBIENT = 0.36
COUNTER_C = V((0.4, 0.0, 4.95)); DOOR_Z, DOOR_W, DOOR_H = 2.7, 1.3, 2.4; SIGN = kit.plate_z(-1.7, 2.5, 2.72, 3.3, ZD - 0.08, -1)
POT = ((226, 50, 60), (70, 130, 250), (80, 210, 100), (250, 190, 60), (190, 90, 230))
def static():
    Q = kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.5, lambda i, j: FL1 if (i + j // 3) % 2 else FL2, 'wood') + kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 1.4, lambda i, j: (188, 160, 118), 'wood')
    pap = lambda i, j: CR1 if i % 2 else CR2; tl = lambda i, j: TEAL if i % 2 else TEAL_D
    for z in (0.0, ZD): Q += kit.wall_z(z, -XW, XW, 0, 1.0, 0.45, 1.0, tl, 'wood') + kit.wall_z(z, -XW, XW, 1.0, CEIL, 0.6, 2.6, pap, 'canvas')
    for z0, z1, y0, y1 in ((0, DOOR_Z - DOOR_W / 2, 1, CEIL), (DOOR_Z + DOOR_W / 2, ZD, 1, CEIL), (DOOR_Z - DOOR_W / 2, DOOR_Z + DOOR_W / 2, DOOR_H, CEIL)): Q += kit.wall_x(-XW, z0, z1, y0, y1, 0.6, 2.6, pap, 'canvas')
    for z0, z1 in ((0, DOOR_Z - DOOR_W / 2), (DOOR_Z + DOOR_W / 2, ZD)): Q += kit.wall_x(-XW, z0, z1, 0, 1.0, 0.45, 1.0, tl, 'wood')
    Q += kit.wall_x(XW, 0, ZD, 0, 1.0, 0.45, 1.0, tl, 'wood') + kit.wall_x(XW, 0, ZD, 1.0, CEIL, 0.6, 2.6, pap, 'canvas')
    for zc in (2.6, 5.2):                                                             # windows: sky, hill, frame
        Q += [q([(XW - 0.02, 1.3, zc - 0.7), (XW - 0.02, 1.3, zc + 0.7), (XW - 0.02, 2.8, zc + 0.7), (XW - 0.02, 2.8, zc - 0.7)][::-1], SKY, True), q([(XW - 0.03, 1.3, zc - 0.7), (XW - 0.03, 1.3, zc + 0.7), (XW - 0.03, 1.62, zc + 0.7), (XW - 0.03, 1.82, zc - 0.1), (XW - 0.03, 1.6, zc - 0.7)][::-1], (120, 204, 104), True)]
        for z in (zc - 0.74, zc - 0.03, zc + 0.68): Q += box(XW - 0.09, XW - 0.01, 1.24, 2.86, z, z + 0.06, (244, 240, 226), mat='wood')
        for y in (1.24, 2.02, 2.8): Q += box(XW - 0.09, XW - 0.01, y, y + 0.06, zc - 0.74, zc + 0.74, (244, 240, 226), mat='wood')
        Q += [q([(XW - 0.7, 0.007, zc - 0.7), (XW - 0.7, 0.007, zc + 0.6), (XW - 2.9, 0.007, zc + 0.1), (XW - 2.9, 0.007, zc - 1.2)][::-1], (236, 196, 124))]                   # sun patch on the floor
    a, b = DOOR_Z - DOOR_W / 2, DOOR_Z + DOOR_W / 2
    for z in (a - 0.12, b): Q += box(-XW - 0.02, -XW + 0.08, 0, DOOR_H + 0.12, z, z + 0.12, TEAL_D, mat='wood')
    Q += box(-XW - 0.02, -XW + 0.08, DOOR_H, DOOR_H + 0.12, a, b, TEAL_D, mat='wood') + [q([(-XW - 1.4, -0.3, a - 1.5), (-XW - 1.4, -0.3, b + 1.5), (-XW - 1.4, 3.4, b + 1.5), (-XW - 1.4, 3.4, a - 1.5)], SKY, True)] + kit.tiles_floor(-XW - 1.4, -XW, a - 1, b + 1, 0.0, 0.7, lambda i, j: (140, 200, 100))
    Q += shop_counter(COUNTER_C, PI, 3.6)
    for k, y in enumerate((1.25, 1.8, 2.35)):                                          # shelves behind the counter
        Q += box(-3.7, 4.0, y - 0.05, y, ZD - 0.42, ZD - 0.02, WOOD, mat='wood')
        for j in range(11): Q += hd.potion(V([-3.4 + j * 0.72, y, ZD - 0.24]), None, liquid=POT[(j * 2 + k) % 5], fill=0.85, glow=0.8, scale=1.9)
    Q += box(-1.8, 2.6, 2.66, 3.36, ZD - 0.07, ZD - 0.02, TEAL_D, mat='wood') + [q([tuple(p) for p in SIGN], (250, 240, 210))]
    from assets.shop_barrel import shop_barrel, crate
    Q += shop_barrel(V((3.5, 0, 6.5))) + shop_barrel(V((-3.5, 0, 5.4))) + crate(V((3.6, 0, 0.9)), 0.2, 0.9) + crate(V((-3.5, 0, 6.6)), 0.1, 0.9); return Q
def door_leaf(u):
    a = u * 1.9; h = V((-XW + 0.03, 0, DOOR_Z + DOOR_W / 2)); R = hd.Ry(-a); L = lambda p: h + R @ V(p); Q = []
    for i in range(4): z = -DOOR_W * (i + 0.5) / 4; Q += tag(hd.bx(L((0, DOOR_H / 2, z)), R, (0.035, DOOR_H / 2 - 0.01, DOOR_W / 8 - 0.006), (206, 92, 62) if i % 2 else (190, 80, 54)), 'wood')
    return Q + tag(hd.ellip(L((0.07, 1.1, -DOOR_W + 0.15)), R, (0.04, 0.05, 0.05), 7, 4, (240, 200, 90)), 'metal')
def dynamic(t, door=0.0):
    Q = door_leaf(door)
    for i in range(18): a = i * 2.39; p = V((-2.5 + 6 * ((i * 0.618) % 1), 0.4 + (2.9 * ((i * 0.37) % 1) - t * 0.04 * (1 + i % 3)) % 2.9, 1.0 + 5.5 * ((i * 0.77) % 1) + 0.1 * math.sin(t + a))); s = 0.009; Q.append(q([p + V((-s, 0, 0)), p + V((0, s, 0)), p + V((s, 0, 0)), p + V((0, -s, 0))], (255, 244, 200), True))
    return Q
def lights(t, door=0.0):
    L = [((XW - 0.8, 2.6, 2.6), SUN, 1.5), ((XW - 0.8, 2.6, 5.2), SUN, 1.5), ((0.0, 3.0, 2.2), (255, 236, 206), 0.8), ((0.0, 2.9, 6.4), (255, 226, 190), 0.45)]
    if door > 0.05: L.append(((-XW + 0.5, 1.7, DOOR_Z), (255, 244, 210), 1.2 * door))
    return L
DECALS = [Decal(SIGN, [('VILLAGE ITEM SHOP', (190, 70, 50), 3, 10)], (330, 46))]
CAMS = {'16x9': dict(wide=shot((2.4, 1.7, 0.9), (-2.4, 1.3, 3.8), 74), counter=shot((-3.0, 1.75, 4.1), (0.6, 1.72, 4.6), 62)), '9x16': dict(hook=shot((0.3, 1.6, 0.8), (0.4, 1.5, 6.0), 58))}
