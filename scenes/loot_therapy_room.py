"""LOOT THERAPY ROOM - modular set (Insert Disc 2, 28 Dec 2026; unpicked_loot_story act 3). Palette: warm dim lamp light, dusty rose wall, teal carpet.
A basement breakroom with a horseshoe of metal folding chairs (open towards the camera, -z), the UNPICKED LOOT SUPPORT GROUP banner, a floor lamp, a coffee
and doughnut table, a red ceiling siren and the ceiling grate (CG) under the boss hall.
    static()  dynamic(t, siren=0..1)  lights(t, siren)  SEATS[k] = (seat point, yaw) for k in arrows, shield, gary, bob, greg, staff, boots"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot, Decal
PI = math.pi; V = np.array
NAME = 'loot_therapy_room'; PALETTE = 'warm lamp light + dusty rose + teal carpet'
XW, ZD, CEIL = 4.8, 7.6, 4.8; WA, WB = (134, 100, 94), (124, 92, 88); WOOD, WOOD_D = (126, 84, 54), (96, 62, 40); CARP, CARP_D = (44, 96, 100), (36, 82, 88)
STEEL, STEEL_D = (150, 152, 160), (104, 106, 114); FOG = (30, 18, 16); FOG_RANGE = (10.0, 26.0); AMBIENT = 0.27
CEN = V((0.0, 0.0, 3.7)); RAD = 2.05; SEAT_Y = 0.47; CG = V((0.0, CEIL, 2.7)); CGR = 0.75; LAMP = V((-3.7, 0.0, 5.0)); SIREN = V((1.9, CEIL - 0.1, 4.3))
BANNER = kit.plate_z(-2.35, 2.35, 2.55, 3.95, ZD - 0.1, -1)
ORDER = ('arrows', 'shield', 'gary', 'bob', 'greg', 'staff', 'boots'); SEATS = {}
for _i, _k in enumerate(ORDER):
    _a = math.radians(-100 + 200 * _i / 6); _p = CEN + V((RAD * math.sin(_a), SEAT_Y, RAD * math.cos(_a) * 0.95)); _f = V((0.0, 0, 0.9)) - _p                                  # they face a point between the circle and the camera
    SEATS[_k] = (_p, math.atan2(_f[0], _f[2]))
def folding_chair(c, yaw, col=STEEL):
    """metal folding chair: c = seat centre (top of the seat); local +z = front"""
    c = np.asarray(c, float); R = hd.Ry(yaw); h = c[1]; L = lambda p: c + R @ V(p); Q = tag(hd.bx(L((0, -0.018, 0)), R, (0.23, 0.018, 0.21), col), 'metal')
    for s in (-1, 1):
        Q += tag(hd.limb(L((s * 0.235, -h, 0.25)), L((s * 0.235, 0.48, -0.27)), 0.018, 0.018, STEEL_D, n=5, m=1) + hd.limb(L((s * 0.215, -h, -0.27)), L((s * 0.215, 0.0, 0.15)), 0.018, 0.018, STEEL_D, n=5, m=1), 'metal')
    Q += tag(hd.bx(L((0, 0.38, -0.245)), R @ hd.Rx(-0.27), (0.235, 0.1, 0.012), col), 'metal') + tag(hd.limb(L((-0.235, -h + 0.1, 0.2)), L((0.235, -h + 0.1, 0.2)), 0.012, 0.012, STEEL_D, n=5, m=1), 'metal'); return Q
def static():
    Q = kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.8, lambda i, j: (112, 80, 58) if (i + j) % 2 else (102, 72, 52), 'wood')
    for k in range(20):
        a0, a1 = 2 * PI * k / 20, 2 * PI * (k + 1) / 20
        for r0, r1, c in ((0.0, 2.4, CARP if k % 2 else CARP_D), (2.4, 2.75, (206, 160, 90))): Q.append(q([CEN + V((r0 * math.sin(a0), 0.008, r0 * math.cos(a0))), CEN + V((r1 * math.sin(a0), 0.008, r1 * math.cos(a0))), CEN + V((r1 * math.sin(a1), 0.008, r1 * math.cos(a1))), CEN + V((r0 * math.sin(a1), 0.008, r0 * math.cos(a1)))], c, mat='cloth'))
    x0, x1, z0, z1 = CG[0] - CGR, CG[0] + CGR, CG[2] - CGR, CG[2] + CGR
    for a, b, c, d in ((-XW, x0, 0, ZD), (x1, XW, 0, ZD), (x0, x1, 0, z0), (x0, x1, z1, ZD)): Q += kit.tiles_ceiling(a, b, c, d, CEIL, 1.2, lambda i, j: (92, 72, 64), 'canvas')
    for s in (0, 1): Q += kit.wall_x((x0, x1)[s], z0, z1, CEIL, CEIL + 1.6, 0.8, 0.4, lambda i, j: (84, 90, 104), 'stone') + kit.wall_z((z0, z1)[s], x0, x1, CEIL, CEIL + 1.6, 0.8, 0.4, lambda i, j: (84, 90, 104), 'stone')
    for i in range(7): u = -CGR + 2 * CGR * i / 6; Q += box(CG[0] + u - 0.025, CG[0] + u + 0.025, CEIL - 0.03, CEIL + 0.04, z0, z1, (62, 62, 70), mat='metal')
    pan = lambda i, j: WOOD if i % 2 else WOOD_D; pap = lambda i, j: WA if i % 2 else WB
    for f, *a in ((kit.wall_z, ZD, -XW, XW), (kit.wall_z, 0.0, -XW, XW), (kit.wall_x, -XW, 0, ZD), (kit.wall_x, XW, 0, ZD)): Q += f(*a, 0, 1.1, 0.4, 1.1, pan, 'wood') + f(*a, 1.1, CEIL, 0.6, 3.7, pap, 'canvas')
    Q += box(-XW, XW, 1.08, 1.18, ZD - 0.08, ZD, WOOD_D, mat='wood')
    Q += box(-2.45, 2.45, 2.47, 4.03, ZD - 0.08, ZD - 0.04, (238, 226, 196), mat='canvas') + [q([tuple(p) for p in BANNER], (250, 240, 212))]
    for s in (-1, 1): Q += tag(hd.limb((s * 2.4, 4.0, ZD - 0.07), (s * 2.9, 4.6, ZD - 0.03), 0.012, 0.012, (120, 90, 60), n=4, m=1), None)
    for i, x in enumerate(np.arange(-2.2, 2.3, 0.55)): Q += [q([(x, 2.46, ZD - 0.11), (x + 0.4, 2.46, ZD - 0.11), (x + 0.2, 2.16, ZD - 0.11)], ((220, 90, 80), (240, 190, 80), (90, 170, 170))[i % 3], mat='cloth')]
    for k in ORDER: Q += folding_chair(*SEATS[k], col=(170, 120, 70) if k == 'bob' else STEEL)
    Q += box(2.9, 4.6, 0.72, 0.78, 5.9, 7.0, (206, 196, 176), mat='canvas')                      # snack table: coffee pot, cups, doughnuts
    for x in (3.0, 4.5):
        for z in (6.0, 6.9): Q += box(x - 0.03, x + 0.03, 0, 0.72, z - 0.03, z + 0.03, STEEL_D, mat='metal')
    Q += tag(hd.lathe((3.3, 0.78, 6.5), np.eye(3), [(0.14, 0), (0.15, 0.25), (0.08, 0.36), (0.09, 0.4)], 9, (60, 54, 56)), 'metal') + hd.lathe((3.3, 0.8, 6.5), np.eye(3), [(0.152, 0.0), (0.156, 0.12)], 9, (92, 48, 26), cap0=False, cap1=False)
    for i in range(4): c = V((3.8 + 0.24 * (i % 3), 0.8 + 0.07 * (i // 3), 6.35 + 0.1 * (i // 3))); Q += tag(hd.lathe(c, np.eye(3), [(0.045, 0.0), (0.1, 0.01), (0.1, 0.05), (0.045, 0.06)], 9, ((240, 130, 170), (150, 90, 56), (240, 220, 180))[i % 3]), None)
    Q += tag(hd.limb(LAMP, LAMP + V((0, 1.75, 0)), 0.03, 0.025, (90, 70, 50), n=6, m=1), 'metal') + tag(hd.lathe(LAMP, np.eye(3), [(0.22, 0.0), (0.18, 0.05)], 10, (90, 70, 50)), 'metal')
    Q += box(-XW + 0.01, -XW + 0.05, 1.7, 2.8, 2.1, 3.0, (236, 226, 200)) + box(XW - 0.05, XW - 0.01, 1.7, 2.9, 2.6, 3.5, (236, 226, 200)); return Q
POSTER = kit.plate_x(2.65, 3.45, 1.75, 2.85, XW - 0.06, -1); POSTER2 = kit.plate_x(2.15, 2.95, 1.75, 2.75, -XW + 0.06, 1)
def dynamic(t, siren=0.0, hall=1.0):
    f = 0.96 + 0.04 * math.sin(t * 5.1); Q = hd.lathe(LAMP + V((0, 1.62, 0)), np.eye(3), [(0.3, 0.0), (0.18, 0.36)], 12, tuple(int(v * f) for v in (255, 214, 140)), cap0=False, cap1=False)
    for g in Q: g['emit'] = True; g['wind'] = None
    on = siren * (0.5 + 0.5 * math.sin(t * 12)); c = tuple(int(60 + (v - 60) * on) if i == 0 else int(16 + (v - 16) * on) for i, v in enumerate((255, 60, 40)))
    b = hd.ellip(SIREN, np.eye(3), (0.17, 0.24, 0.17), 10, 5, c, v0=PI * 0.5, v1=PI)
    for g in b: g['emit'] = on > 0.05
    Q += b + box(SIREN[0] - 0.2, SIREN[0] + 0.2, CEIL - 0.1, CEIL, SIREN[2] - 0.2, SIREN[2] + 0.2, (70, 70, 76), mat='metal')
    if on > 0.05:
        a = t * 7
        for s in (0, PI): d = V((math.cos(a + s), -0.25, math.sin(a + s))); n = V((-math.sin(a + s), 0, math.cos(a + s))); Q += [q([SIREN + d * 0.2, SIREN + d * 1.5 + n * 0.3, SIREN + d * 1.5 - n * 0.3], (200, 40, 30), True)]
    Q.append(q([(CG[0] - CGR, CEIL + 1.55, CG[2] - CGR), (CG[0] + CGR, CEIL + 1.55, CG[2] - CGR), (CG[0] + CGR, CEIL + 1.55, CG[2] + CGR), (CG[0] - CGR, CEIL + 1.55, CG[2] + CGR)], tuple(int(v * hall) for v in (150, 172, 214)), True)); return Q
def lights(t, siren=0.0, hall=1.0):
    L = [(tuple(LAMP + V((0.4, 1.7, -0.3))), (255, 190, 116), 2.6), ((0.0, 3.9, 3.0), (255, 196, 140), 2.0), ((2.6, 2.6, 1.4), (255, 170, 120), 1.0), ((CG[0], CEIL - 0.6, CG[2]), (150, 180, 240), 1.0 * hall)]
    if siren > 0: L.append(((SIREN[0], CEIL - 0.7, SIREN[2]), (255, 40, 30), 5.0 * siren * (0.5 + 0.5 * math.sin(t * 12))))
    return L
DECALS = [Decal(BANNER, [('UNPICKED LOOT', (176, 40, 50), 4, 12), ('SUPPORT GROUP', (176, 40, 50), 4, 46), ('"YOU ARE STILL META TO US"', (40, 90, 100), 2, 86)], (340, 106)),
          Decal(POSTER, [('IT IS', (60, 50, 60), 2, 12), ('NOT YOUR', (60, 50, 60), 2, 34), ('STATS', (200, 60, 50), 3, 58), ('IT IS HIM', (60, 50, 60), 2, 94)], (110, 124)), Decal(POSTER2, [('ONE DAY', (60, 50, 60), 2, 14), ('AT A', (60, 50, 60), 2, 38), ('TIMER', (200, 60, 50), 3, 62)], (104, 100))]
CAMS = {'16x9': dict(wide=shot((0.4, 1.9, -0.0), (0.0, 1.5, 6.0), 84), grate=shot((-0.6, 1.0, 5.6), (0.1, 4.6, 2.5), 70)), '9x16': dict(hook=shot((0, 1.6, 0.4), (0, 1.5, 6), 58))}
