"""BOSS LOOT HALL - modular set (Insert Disc 2, 28 Dec 2026; unpicked_loot_story act 1). Palette: damp slate grey stone + crimson banners.
A pillared boss chamber: torches, crimson banners and carpet, the heavy iron-bound exit door in the LEFT wall (x = -XW), the hidden STAFF ONLY
panel in the back wall (a stone slab that slides sideways, neon-yellow light above it), and an iron floor grate over a shaft (act 3 looks up through it).
World: floor y = 0, x in [-XW, XW], z in [0, ZD], ceiling CEIL.  The boss stands at BOSS_AT facing -z (the camera side).
    static(grate_hole=True)  dynamic(t, door=0..1, panel=0..1, alarm=0..1)  lights(t, panel, alarm)  SIGN (decal corners)  shaft() (act 3)"""
import math
import numpy as np
from nightkit import hd, fx
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
PI = math.pi; V = np.array
NAME = 'boss_loot_hall'; PALETTE = 'damp slate grey + crimson banners'
XW, ZD, CEIL = 7.2, 13.0, 7.6
S1, S2, S3 = (92, 98, 112), (80, 86, 100), (104, 110, 124); F1, F2 = (78, 82, 94), (68, 72, 84); CRIM, CRIM_D, CRIM_L = (164, 26, 40), (116, 16, 30), (200, 46, 56); GOLDT = (214, 170, 80)
IRON = (62, 62, 70); WOOD = (92, 60, 40); WOOD_D = (70, 44, 30)
FOG = (18, 18, 28); FOG_RANGE = (12.0, 34.0); AMBIENT = 0.36
BOSS_AT = V((0.0, 0.0, 7.4)); DOOR_Z, DOOR_W, DOOR_H = 5.0, 2.2, 3.2                         # exit door in the wall x = -XW
PANEL_X, PANEL_W, PANEL_H = 3.9, 2.6, 4.7                                                   # sliding stone panel in the wall z = ZD (tall: the boss fits)
GRATE = V((1.6, 0.0, 3.2)); GR = 0.75                                                       # floor grate (half size)
TORCH = [(-3.6, ZD - 0.35), (0.9, ZD - 0.35), (XW - 0.35, 9.0), (XW - 0.35, 3.0), (-XW + 0.35, 9.2), (-XW + 0.35, 1.6)]
SIGN = kit.plate_z(PANEL_X - 0.95, PANEL_X + 0.95, PANEL_H + 0.42, PANEL_H + 0.86, ZD - 0.08, -1)
def _h(i, j, s=0): v = math.sin(i * 127.1 + j * 311.7 + s * 17.3) * 43758.5453; return v - math.floor(v)
def static(hole=True):
    Q = []
    st = lambda i, j: (S1, S2, S3, S1)[int(_h(i, j) * 4)]
    g0, g1, h0, h1 = GRATE[0] - GR, GRATE[0] + GR, GRATE[2] - GR, GRATE[2] + GR
    fl = lambda i, j: F1 if (i + j) % 2 else F2
    if hole:
        for a, b, c, d in ((-XW, g0, 0, ZD), (g1, XW, 0, ZD), (g0, g1, 0, h0), (g0, g1, h1, ZD)): Q += kit.tiles_floor(a, b, c, d, 0.0, 0.9, fl, 'stone')
    else: Q += kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.9, fl, 'stone')
    Q += [q([(-1.2, 0.006, 8.6), (-1.2, 0.006, ZD), (1.2, 0.006, ZD), (1.2, 0.006, 8.6)][::-1], CRIM_D, mat='cloth')]
    Q += kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 2.0, lambda i, j: (54, 56, 68), 'stone')
    a, b = PANEL_X - PANEL_W / 2, PANEL_X + PANEL_W / 2
    for x0, x1, y0, y1 in ((-XW, a, 0, PANEL_H), (b, XW, 0, PANEL_H), (-XW, XW, PANEL_H, CEIL)): Q += kit.wall_z(ZD, x0, x1, y0, y1, 1.1, 0.62, st, 'stone', stagger=0.5)
    Q += box(a - 0.3, a, 0, PANEL_H + 0.3, ZD - 0.16, ZD + 0.1, S3, mat='stone') + box(b, b + 0.3, 0, PANEL_H + 0.3, ZD - 0.16, ZD + 0.1, S3, mat='stone') + box(a - 0.3, b + 0.3, PANEL_H, PANEL_H + 0.3, ZD - 0.16, ZD + 0.1, S3, mat='stone')
    Q += kit.wall_z(ZD + 2.4, a - 0.4, b + 0.4, 0, CEIL, 0.9, 0.6, lambda i, j: (150, 160, 84) if (i + j) % 2 else (134, 146, 74), 'stone')            # the staff corridor (yellow-green light)
    Q += kit.wall_x(a - 0.02, ZD, ZD + 2.4, 0, CEIL, 0.8, 0.6, lambda i, j: (124, 134, 70), 'stone') + kit.wall_x(b + 0.02, ZD, ZD + 2.4, 0, CEIL, 0.8, 0.6, lambda i, j: (124, 134, 70), 'stone')
    Q += kit.tiles_floor(a, b, ZD, ZD + 2.4, 0.0, 0.8, lambda i, j: (110, 114, 84), 'stone')
    for x, f in ((-XW, 1), (XW, -1)):
        if x > 0: Q += kit.wall_x(x, 0, ZD, 0, CEIL, 1.1, 0.62, st, 'stone'); continue
        for z0, z1, y0, y1 in ((0, DOOR_Z - DOOR_W / 2, 0, DOOR_H), (DOOR_Z + DOOR_W / 2, ZD, 0, DOOR_H), (0, ZD, DOOR_H, CEIL)): Q += kit.wall_x(x, z0, z1, y0, y1, 1.1, 0.62, st, 'stone')
    Q += kit.wall_z(0.0, -XW, XW, 0, CEIL, 1.1, 0.62, st, 'stone')
    z0, z1 = DOOR_Z - DOOR_W / 2, DOOR_Z + DOOR_W / 2                                               # door arch + a bright daylight corridor behind it
    for za, zb in ((z0 - 0.35, z0), (z1, z1 + 0.35)): Q += box(-XW - 0.1, -XW + 0.22, 0, DOOR_H + 0.35, za, zb, S3, mat='stone')
    Q += box(-XW - 0.1, -XW + 0.22, DOOR_H, DOOR_H + 0.4, z0 - 0.35, z1 + 0.35, S3, mat='stone')
    Q += [q([(-XW - 1.6, 0, z0 - 1), (-XW - 1.6, 0, z1 + 1), (-XW - 1.6, 4, z1 + 1), (-XW - 1.6, 4, z0 - 1)], (255, 226, 170), True)] + kit.tiles_floor(-XW - 1.6, -XW, z0, z1, 0.0, 0.8, lambda i, j: (150, 130, 104), 'stone')
    for x in (-4.9, 4.9):                                                                         # octagonal pillars
        for z in (2.0, 10.6):
            Q += kit.cyl((x, 0, z), 0.52, 0, CEIL, 8, S1, mat='stone') + kit.cyl((x, 0, z), 0.74, 0, 0.45, 8, S3, top=S1, mat='stone') + kit.cyl((x, 0, z), 0.7, CEIL - 0.5, CEIL, 8, S3, mat='stone')
    for x in (-5.6, -1.6, 6.2): Q += _banner((x, 0, ZD - 0.1), 0)
    for z in (6.6, 11.6): Q += _banner((XW - 0.1, 0, z), 1)
    Q += _banner((-XW + 0.1, 0, 11.4), 2)
    for i in range(9):                                                                             # damp puddles
        x, z = -6 + 12 * _h(i, 1), 1 + 11 * _h(i, 2); r = 0.25 + 0.4 * _h(i, 3)
        if abs(x - GRATE[0]) < 1.4 and abs(z - GRATE[2]) < 1.4: continue
        Q += [q([(x + r * math.cos(k * PI / 4) * 1.4, 0.004, z + r * math.sin(k * PI / 4)) for k in range(4)], (52, 58, 74)), q([(x + r * math.cos((k + 4) * PI / 4) * 1.4, 0.004, z + r * math.sin((k + 4) * PI / 4)) for k in range(4)], (52, 58, 74))]
        Q += [q([(x - r * 1.4, 0.004, z), (x + r * 0.99, 0.004, z + r * 0.7), (x + r * 1.4, 0.004, z), (x + r * 0.99, 0.004, z - r * 0.7)], (52, 58, 74))]
    for x, z in TORCH: Q += box(x - 0.05, x + 0.05, 2.3, 2.75, z - 0.05, z + 0.05, IRON, mat='metal') + box(x - 0.11, x + 0.11, 2.72, 2.82, z - 0.11, z + 0.11, IRON, mat='metal')
    if hole: Q += grate()
    return Q
def _banner(c, side):
    x, _, z = c; w, y0, y1 = 0.62, 2.4, 6.2; Q = []
    def P(u, y, o=0.0): return (x + u, y, z - o) if side == 0 else ((x - o, y, z + u) if side == 1 else (x + o, y, z + u))
    Q.append(q([P(-w, y1), P(w, y1), P(w, y0 + 0.5), P(-w, y0 + 0.5)], CRIM, mat='cloth'))
    Q.append(q([P(-w, y0 + 0.5), P(w, y0 + 0.5), P(0, y0)], CRIM_D, mat='cloth'))
    Q.append(q([P(0, 5.3, 0.02), P(0.32, 4.8, 0.02), P(0, 4.3, 0.02), P(-0.32, 4.8, 0.02)], GOLDT, mat='metal')); Q.append(q([P(0, 5.0, 0.03), P(0.14, 4.8, 0.03), P(0, 4.6, 0.03), P(-0.14, 4.8, 0.03)], CRIM_D, mat='cloth'))
    Q.append(q([P(-w - 0.08, y1 + 0.08, 0.01), P(w + 0.08, y1 + 0.08, 0.01), P(w + 0.08, y1 - 0.02, 0.01), P(-w - 0.08, y1 - 0.02, 0.01)], GOLDT, mat='metal'))
    return Q
def grate():
    Q = []; x, _, z = GRATE; n = 6
    for sx in (-1, 1): Q += box(x + sx * GR - 0.05, x + sx * GR + 0.05, -0.06, 0.03, z - GR, z + GR, IRON, mat='metal') + box(x - GR, x + GR, -0.06, 0.03, z + sx * GR - 0.05, z + sx * GR + 0.05, IRON, mat='metal')
    for i in range(1, n): u = -GR + 2 * GR * i / n; Q += box(x + u - 0.022, x + u + 0.022, -0.04, 0.015, z - GR, z + GR, IRON, mat='metal')
    Q += box(x - GR, x + GR, -0.05, 0.0, z - 0.022, z + 0.022, IRON, mat='metal'); return Q
def shaft(depth=2.6):
    """the walls of the shaft under the grate (act 3 looks up through it)"""
    x0, x1, z0, z1 = GRATE[0] - GR, GRATE[0] + GR, GRATE[2] - GR, GRATE[2] + GR; c = lambda i, j: (62, 58, 60) if (i + j) % 2 else (52, 48, 52)
    return kit.wall_x(x0, z0, z1, -depth, 0, 0.5, 0.4, c, 'stone') + kit.wall_x(x1, z0, z1, -depth, 0, 0.5, 0.4, c, 'stone') + kit.wall_z(z0, x0, x1, -depth, 0, 0.5, 0.4, c, 'stone') + kit.wall_z(z1, x0, x1, -depth, 0, 0.5, 0.4, c, 'stone')
def exit_door(u):
    """heavy iron-bound door, hinged at z = DOOR_Z + W/2; u 0 shut .. 1 open (swings into the corridor)"""
    a = u * 1.7; h = V((-XW + 0.02, 0, DOOR_Z + DOOR_W / 2)); R = hd.Ry(a); Q = []; W = DOOR_W; n = 5
    L = lambda p: h + R @ V(p)
    for i in range(n): z = -W * (i + 0.5) / n; Q += tag(hd.bx(L((0, DOOR_H / 2, z)), R, (0.07, DOOR_H / 2 - 0.02, W / n / 2 - 0.008), WOOD if i % 2 else WOOD_D), 'wood')
    for y in (0.5, 1.6, 2.7): Q += tag(hd.bx(L((0, y, -W / 2)), R, (0.09, 0.09, W / 2), IRON), 'metal')
    for s in (-1, 1): Q += tag(hd.ellip(L((s * 0.13, 1.35, -W + 0.25)), R, (0.05, 0.09, 0.09), 8, 4, GOLDT), 'metal')
    return Q
def panel(u):
    """the secret stone slab: slides to -x"""
    a = PANEL_X - PANEL_W / 2 - u * (PANEL_W - 0.04); z = ZD + 0.02 + (0.12 if u > 0.001 else 0); return kit.wall_z(z, max(-XW, a), a + PANEL_W, 0, PANEL_H, 1.1, 0.62, lambda i, j: (S1, S2, S3)[(i + 2 * j) % 3], 'stone', stagger=0.5) if u < 0.995 else []
def dynamic(t, door=0.0, pan=0.0, alarm=0.0, torch=1.0):
    Q = exit_door(door) + panel(pan)
    for i, (x, z) in enumerate(TORCH): Q += fx.flames(t + i * 0.7, (x, 2.8, z), w=0.24, k=torch, n=4, h=0.5, seed=i)
    on = alarm * (0.5 + 0.5 * math.sin(t * 13)) ; c = tuple(int(30 + (v - 30) * (0.25 + 0.75 * on if alarm > 0 else 0.12)) for v in (255, 236, 40))
    x, y, z = PANEL_X, PANEL_H + 1.12, ZD - 0.2; Q += box(x - 0.26, x + 0.26, y - 0.12, y - 0.04, z - 0.14, z + 0.14, IRON, mat='metal')
    Q += [f for f in hd.ellip((x, y - 0.04, z), np.eye(3), (0.2, 0.24, 0.14), 10, 5, c, v1=PI * 0.5)]
    for f in Q[-50:]:
        if tuple(f['col']) == c: f['emit'] = True; f['mat'] = None
    Q += [q([tuple(p + V((0, 0, 0.02))) for p in SIGN], (236, 200, 40) if alarm > 0 or pan > 0 else (96, 92, 70))]
    return Q
def lights(t, door=0.0, pan=0.0, alarm=0.0, torch=1.0):
    L = [((x * 0.93, 3.0, z - (0.5 if z > ZD - 1 else 0)), (255, 166, 104), (0.85 + 0.1 * math.sin(t * 9 + i * 2)) * torch) for i, (x, z) in enumerate(TORCH)]
    L.append(((0, 6.4, 3.5), (150, 178, 235), 4.2)); L.append(((0, 5.6, 9.5), (140, 168, 230), 2.6))
    if door > 0.02: L.append(((-XW + 0.6, 1.8, DOOR_Z), (255, 220, 160), 3.2 * door))
    if pan > 0.02: L.append(((PANEL_X, 2.6, ZD + 0.9), (226, 255, 120), 4.0 * pan))
    if alarm > 0: L.append(((PANEL_X, PANEL_H + 0.8, ZD - 0.8), (255, 236, 60), 2.6 * alarm * (0.5 + 0.5 * math.sin(t * 13))))
    return L
SIGN_ROWS = dict(rows=[('STAFF ONLY', (24, 20, 20), 3, 7)], size=(190, 36))
DECALS = [Decal(SIGN, SIGN_ROWS['rows'], SIGN_ROWS['size'])]
CAMS = {'16x9': dict(wide=shot((-1.0, 2.3, 0.6), (0.4, 1.5, 9.0), 78), staff=shot((1.6, 1.8, 5.6), (3.7, 2.1, 13.0), 66), exit=shot((2.6, 1.9, 2.2), (-7.0, 1.4, 5.2), 66)), '9x16': dict(hook=shot((-0.6, 1.8, 1.0), (0.2, 1.8, 9.0), 56))}
