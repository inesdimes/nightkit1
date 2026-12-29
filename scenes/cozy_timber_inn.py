"""COZY FIRELIT TIMBER INN ROOM - modular set (Insert Disc 2, 29 Dec 2026; first used by inn_sleep_cure).
Palette: DEEP AMBER firelight on honey-coloured log walls + dark posts, a navy night window that turns GOLDEN in the morning.
One small upstairs bedroom: door (kicked open, `door` = 0..1), window with red curtains, the innkeeper's CHALKBOARD (its text is a decal the
episode owns), a stone hearth on the right wall, a patchwork rug, a swinging overhead lamp.

World: floor y = 0, x in [-XW, XW], back wall z = ZB, the camera side is z < 0 (looking +z: screen right = +x), ceiling HT.
    import scenes.cozy_timber_inn as CI
    CI.static() / CI.dynamic(t, morning=0..1, door=0..1, swing=0..1) / CI.lights(t, morning, swing) / CI.ambient(morning)
    CI.DOOR (x0, x1, height), CI.BOARD (x0, x1, y0, y1), CI.board_corners(), CI.lamp_pos(t, swing)
Stills: python tools/scene_catalog.py cozy_timber_inn"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'cozy_timber_inn'
PALETTE = 'deep amber firelight + honey timber, navy night window -> golden morning'
LOG_A = (172, 122, 74); LOG_B = (154, 106, 62); LOG_C = (184, 134, 84); POST = (92, 56, 32); POST_L = (118, 74, 42); FL_A = (142, 92, 52); FL_B = (124, 78, 44)
CEIL_A = (112, 70, 40); CEIL_B = (98, 60, 34); STONE = (138, 124, 112); STONE_D = (112, 100, 92); SOOT = (24, 16, 14); CURT = (150, 48, 44); CURT_D = (120, 36, 36)
SLATE = (34, 48, 44); FRAME = (134, 84, 44); DOOR_C = (132, 80, 42); DOOR_D = (106, 62, 34); IRON = (70, 66, 70)
FOG = (44, 24, 14); FOG_RANGE = (9.0, 26.0); AMBIENT = 0.30
XW, ZF, ZB, HT = 3.0, -4.6, 2.6, 3.0
DOOR = (-2.55, -1.55, 2.12); WIN = (-1.12, -0.32, 1.22, 2.12); BOARD = (0.10, 2.20, 1.36, 2.40)
HEARTH_Z = (-0.5, 1.0); FIRE_C = np.array([XW - 0.34, 0.24, 0.25]); LAMP_PIVOT = np.array([-0.35, HT, 0.75]); LAMP_L = 0.72

def _room():
    Q = kit.tiles_floor(-XW, XW, ZF, ZB, 0.0, 0.4, lambda i, j: FL_A if (i + j // 4) % 2 else FL_B, 'wood')
    Q += kit.tiles_ceiling(-XW, XW, ZF, ZB, HT, 0.6, lambda i, j: CEIL_A if i % 2 else CEIL_B, 'wood')
    logs = lambda i, j: (LOG_A, LOG_B, LOG_C, LOG_B)[(j * 3 + i) % 4]
    dv = 0.25
    hole = lambda xm, ym: (DOOR[0] < xm < DOOR[1] and ym < DOOR[2]) or (WIN[0] < xm < WIN[1] and WIN[2] < ym < WIN[3])
    xs = sorted({-XW, DOOR[0], DOOR[1], WIN[0], WIN[1], 0.6, 1.8, XW}); ys = sorted({round(k * dv, 3) for k in range(13)} | {DOOR[2], WIN[2], WIN[3]})
    for j, (c, d) in enumerate(zip(ys[:-1], ys[1:])):                                                   # back wall: horizontal logs, exact holes
        row = int((c + d) / 2 / dv)
        for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
            if hole((a + b) / 2, (c + d) / 2): continue
            Q.append(q([(a, c, ZB), (b, c, ZB), (b, d, ZB), (a, d, ZB)], logs(i // 2, row), mat='wood'))
    for k in range(1, 12): Q += box(-XW, XW, k * dv - 0.012, k * dv + 0.012, ZB - 0.02, ZB, POST) if k * dv > DOOR[2] else (
        box(-XW, DOOR[0], k * dv - 0.012, k * dv + 0.012, ZB - 0.02, ZB, POST) + (box(DOOR[1], WIN[0], k * dv - 0.012, k * dv + 0.012, ZB - 0.02, ZB, POST) + box(WIN[1], XW, k * dv - 0.012, k * dv + 0.012, ZB - 0.02, ZB, POST)
                                                                      if WIN[2] < k * dv < WIN[3] else box(DOOR[1], XW, k * dv - 0.012, k * dv + 0.012, ZB - 0.02, ZB, POST)))
    for x in (-XW, XW): Q += kit.wall_x(x, ZF, ZB, 0, HT, 1.2, dv, logs, 'wood')
    Q += kit.wall_z(ZF, -XW, XW, 0, HT, 1.2, dv, logs, 'wood')
    for x in (-XW + 0.09, -1.34, 0.0 - 0.12, XW - 0.09): Q += box(x - 0.09, x + 0.09, 0, HT, ZB - 0.12, ZB, POST, mat='wood')      # dark posts + beams
    for z in (-2.0, 0.35, 2.45): Q += box(-XW, XW, HT - 0.2, HT, z - 0.1, z + 0.1, POST, mat='wood')
    Q += box(DOOR[1] + 0.08, XW, 0, 0.12, ZB - 0.05, ZB, POST, mat='wood')
    return Q
def _door_frame():
    x0, x1, h = DOOR; Q = box(x0 - 0.1, x0, 0, h + 0.1, ZB - 0.09, ZB + 0.02, POST_L, mat='wood') + box(x1, x1 + 0.1, 0, h + 0.1, ZB - 0.09, ZB + 0.02, POST_L, mat='wood')
    Q += box(x0, x1, h, h + 0.1, ZB - 0.09, ZB + 0.02, POST_L, mat='wood')
    Q += kit.wall_z(ZB + 1.5, x0 - 0.6, x1 + 0.6, 0, 2.5, 0.4, 0.5, lambda i, j: (120, 74, 40) if (i + j) % 2 else (106, 64, 34), 'wood')              # the corridor behind
    Q += kit.wall_x(x0 - 0.35, ZB, ZB + 1.5, 0, 2.5, 0.5, 0.5, lambda i, j: (104, 62, 34), 'wood') + kit.wall_x(x1 + 0.35, ZB, ZB + 1.5, 0, 2.5, 0.5, 0.5, lambda i, j: (104, 62, 34), 'wood')
    Q += kit.tiles_floor(x0 - 0.35, x1 + 0.35, ZB, ZB + 1.5, 0.0, 0.5, lambda i, j: FL_B, 'wood') + kit.tiles_ceiling(x0 - 0.35, x1 + 0.35, ZB, ZB + 1.5, 2.5, 0.8, lambda i, j: CEIL_B, 'wood')
    c = (x0 + x1) / 2; Q += box(c - 0.07, c + 0.07, 1.62, 1.84, ZB + 1.36, ZB + 1.48, (255, 196, 96), emit=True) + box(c - 0.1, c + 0.1, 1.84, 1.88, ZB + 1.33, ZB + 1.5, IRON)
    return Q
def _window():
    x0, x1, y0, y1 = WIN; Q = []; f = 0.06
    for a, b, c, d in ((x0 - f, x0, y0 - f, y1 + f), (x1, x1 + f, y0 - f, y1 + f), (x0, x1, y1, y1 + f)): Q += box(a, b, c, d, ZB - 0.07, ZB + 0.06, POST_L, mat='wood')
    Q += box(x0 - 0.12, x1 + 0.12, y0 - f, y0, ZB - 0.16, ZB + 0.06, POST_L, mat='wood')                                                             # sill
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; Q += box(xm - 0.02, xm + 0.02, y0, y1, ZB + 0.0, ZB + 0.04, POST_L) + box(x0, x1, ym - 0.02, ym + 0.02, ZB + 0.0, ZB + 0.04, POST_L)
    Q += box(x0 - 0.3, x1 + 0.3, y1 + 0.13, y1 + 0.16, ZB - 0.14, ZB - 0.11, IRON)                                                                      # curtain rod
    for sd, xa in ((-1, x0 - 0.27), (1, x1 + 0.02)):
        for k in range(4): z_ = ZB - 0.11 - (0.035 if k % 2 else 0.0); Q += box(xa + k * 0.0625, xa + (k + 1) * 0.0625, y0 - 0.2, y1 + 0.13, z_ - 0.02, z_ + 0.02, CURT if k % 2 else CURT_D, mat='cloth')
    Q += kit.cyl((x1 - 0.14, 0, ZB - 0.1), 0.05, y0, y0 + 0.09, 7, (176, 92, 56), top=(80, 54, 36))                                                    # flowerpot
    for a in range(5): Q += hd.ellip((x1 - 0.14 + 0.045 * math.cos(a * 1.26), y0 + 0.16 + 0.02 * (a % 2), ZB - 0.1 + 0.04 * math.sin(a * 1.26)), np.eye(3), (0.03, 0.03, 0.03), 6, 4, (236, 96, 120) if a % 2 else (96, 150, 70))
    return Q
def _board():
    x0, x1, y0, y1 = BOARD; f = 0.07; z = ZB - 0.05; Q = box(x0, x1, y0, y1, z, ZB - 0.02, SLATE)
    for a, b, c, d in ((x0 - f, x0, y0 - f, y1 + f), (x1, x1 + f, y0 - f, y1 + f), (x0, x1, y1, y1 + f), (x0, x1, y0 - f, y0)): Q += box(a, b, c, d, ZB - 0.1, ZB - 0.02, FRAME, mat='wood')
    Q += box(x0 + 0.2, x1 - 0.2, y0 - f - 0.02, y0 - f + 0.01, ZB - 0.17, ZB - 0.02, FRAME, mat='wood')                                                # chalk tray
    for k, c in enumerate(((244, 240, 230), (250, 214, 120), (244, 240, 230))): Q += box(x0 + 0.4 + k * 0.17, x0 + 0.5 + k * 0.17, y0 - f + 0.01, y0 - f + 0.03, ZB - 0.13, ZB - 0.11, c)
    return Q
def _hearth():
    z0, z1 = HEARTH_Z; Q = box(XW - 0.75, XW, 0, 0.14, z0 - 0.15, z1 + 0.15, STONE_D, mat='stone')
    for a, b in ((z0, z0 + 0.28), (z1 - 0.28, z1)): Q += box(XW - 0.55, XW, 0.14, 1.12, a, b, STONE, mat='stone')
    Q += box(XW - 0.06, XW, 0.14, 1.12, z0 + 0.28, z1 - 0.28, SOOT) + box(XW - 0.68, XW, 1.12, 1.26, z0 - 0.1, z1 + 0.1, POST_L, mat='wood') + box(XW - 0.45, XW, 1.26, HT, z0 + 0.08, z1 - 0.08, STONE, mat='stone')
    for a in (-0.12, 0.12): Q += kit.retag(hd.limb((FIRE_C[0] + a * 0.4, 0.2, FIRE_C[2] - 0.32), (FIRE_C[0] - a * 0.4, 0.22, FIRE_C[2] + 0.32), 0.055, 0.055, (84, 52, 30), n=6, m=1), {}, 'bark')
    for k, z in enumerate((-0.3, 0.1, 0.62)): Q += kit.cyl((XW - 0.45, 0, z), 0.05 + 0.012 * (k % 2), 1.26, 1.42 + 0.04 * k, 7, ((196, 150, 70), (110, 140, 90), (190, 84, 60))[k], top=(60, 44, 34))    # mantel jars
    return Q
def _bits():
    Q = []; cols = ((118, 52, 44), (150, 112, 66), (62, 78, 88), (136, 88, 56), (92, 52, 50))                                                       # round patchwork rug
    for r0, r1, k0 in ((0.0, 0.45, 0), (0.45, 0.85, 2), (0.85, 1.25, 1)):
        for k in range(20):
            a0, a1 = 2 * PI * k / 20, 2 * PI * (k + 1) / 20; P = lambda r, a: (0.1 + r * math.cos(a) * 1.15, 0.012, 0.05 + r * math.sin(a))
            Q.append(q([P(r0, a0), P(r0, a1), P(r1, a1), P(r1, a0)] if r0 else [P(0, 0), P(r1, a1), P(r1, a0), P(0, 0)], cols[(k + k0) % 5], mat='cloth'))
    Q += box(-XW, -XW + 0.28, 1.5, 1.54, -0.6, 0.9, POST_L, mat='wood')                                                                                  # left shelf: books, a mug, a candle
    for k in range(7): Q += box(-XW + 0.04, -XW + 0.2, 1.54, 1.74 + 0.03 * (k % 3), -0.5 + k * 0.075, -0.435 + k * 0.075, ((150, 50, 44), (60, 90, 120), (190, 150, 70), (90, 120, 70))[k % 4])
    Q += kit.cyl((-XW + 0.14, 0, 0.55), 0.04, 1.54, 1.68, 6, (240, 230, 204), top=(250, 240, 214))
    Q += box(-XW + 0.02, -XW + 0.5, 0, 0.62, -1.7, -0.9, DOOR_C, top=POST_L, mat='wood') + box(-XW + 0.5, -XW + 0.52, 0.12, 0.3, -1.6, -1.0, DOOR_D) + box(-XW + 0.5, -XW + 0.52, 0.36, 0.54, -1.6, -1.0, DOOR_D)       # chest of drawers
    Q += box(-1.36, -1.3, 1.72, 1.78, ZB - 0.2, ZB - 0.1, IRON)                                                                                          # a coat peg + herbs
    for k in range(5): Q += hd.bx((-1.33 + 0.03 * (k - 2), 1.6 - 0.02 * (k % 2), ZB - 0.18), hd.Rz(0.2 * (k - 2)), (0.012, 0.1, 0.012), (110, 140, 76) if k % 2 else (150, 160, 90))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = _room() + _door_frame() + _window() + _board() + _hearth() + _bits()
    return list(_ST)
def door_leaf(k):
    """the plank door, hinged at its left edge; k = 0 shut .. 1 wide open into the room (kicked)"""
    x0, x1, h = DOOR; w = x1 - x0 - 0.02; a = 1.72 * k; R = hd.Ry(a); o = np.array([x0 + 0.01, 0, ZB - 0.03]); Q = []
    def b(xa, xb, ya, yb, za, zb, c, m='wood'): return kit.retag(hd.bx(o + R @ np.array([(xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2]), R, ((xb - xa) / 2, (yb - ya) / 2, (zb - za) / 2), c), {}, m)
    n = 5
    for i in range(n): Q += b(w * i / n + 0.004, w * (i + 1) / n - 0.004, 0.02, h - 0.01, -0.025, 0.025, DOOR_C if i % 2 else DOOR_D)
    for y in (0.35, 1.75): Q += b(0.0, w * 0.86, y - 0.045, y + 0.045, -0.04, 0.04, IRON, 'metal')
    Q += b(w - 0.13, w - 0.07, 0.98, 1.08, -0.07, 0.07, (214, 172, 84), 'metal'); return Q
def lamp_pos(t, swing=0.0):
    a = swing * 0.42 * math.sin(2 * PI * t / 1.55); return LAMP_PIVOT + LAMP_L * np.array([math.sin(a), -math.cos(a), 0.25 * math.sin(a)]), a
def dynamic(t, morning=0.0, door=0.0, swing=0.0):
    Q = door_leaf(door); x0, x1, y0, y1 = WIN; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    lo = hd.mix((24, 34, 84), (255, 206, 104), morning); hi = hd.mix((14, 20, 58), (255, 236, 176), morning)
    Q.append(q([(x0, y0, ZB + 0.05), (x1, y0, ZB + 0.05), (x1, ym, ZB + 0.05), (x0, ym, ZB + 0.05)], lo, emit=True)); Q.append(q([(x0, ym, ZB + 0.05), (x1, ym, ZB + 0.05), (x1, y1, ZB + 0.05), (x0, y1, ZB + 0.05)], hi, emit=True))
    if morning < 0.5:
        for k in range(7): s_ = 0.008 + 0.005 * (k % 2); px, py = x0 + 0.08 + 0.64 * fx.hsh(k, 3), y0 + 0.1 + 0.72 * fx.hsh(k, 9); Q += box(px - s_, px + s_, py - s_, py + s_, ZB + 0.03, ZB + 0.045, (240, 240, 220) if math.sin(t * 3 + k) > -0.6 else (150, 160, 200), emit=True)
        Q += kit.disc((xm + 0.2, y1 - 0.2, ZB + 0.04), 0.085, 10, (246, 240, 210))
    else:
        Q += kit.disc((xm - 0.1, y0 + 0.36, ZB + 0.04), 0.14, 12, (255, 250, 220))
        for k in range(18):                                                                                                                                 # dust in the sun shaft
            u = (t * 0.05 + fx.hsh(k, 5)) % 1.0; s_ = 0.007; p = (xm - 0.2 + 0.9 * u + 0.4 * fx.hsh(k, 6), y1 - 1.4 * u, ZB - 0.3 - 2.2 * u); Q += box(p[0] - s_, p[0] + s_, p[1] - s_, p[1] + s_, p[2] - s_, p[2] + s_, (255, 236, 170), emit=True)
    k_ = 1.0 - 0.75 * morning
    F = fx.flames(t, np.zeros(3), w=0.6, k=0.95 * k_, n=6, h=0.62, seed=4); R = hd.Ry(PI / 2)
    for f in F: f['p'] = [tuple(R @ np.array(p, float) + FIRE_C) for p in f['p']]; f['c'] = R @ np.asarray(f['c'], float) + FIRE_C; f['n'] = R @ np.asarray(f['n'], float)
    Q += F + box(FIRE_C[0] - 0.14, FIRE_C[0] + 0.14, 0.145, 0.165, FIRE_C[2] - 0.32, FIRE_C[2] + 0.32, hd.mix((120, 40, 20), (255, 120, 40), k_), emit=True)
    Q += fx.embers(t, FIRE_C + np.array([-0.05, 0.1, 0]), box=(0.4, 1.0, 0.6), n=int(8 * k_), period=2.0, seed=2)
    Q += fx.flames(t, np.array([-XW + 0.14, 1.68, 0.55]), w=0.01, k=0.22, n=1, h=0.4, seed=8)
    lp, a = lamp_pos(t, swing); R = hd.Rz(a); top = LAMP_PIVOT                                                                                                # the lamp: cord, tin shade, bulb
    Q += hd.limb(tuple(top), tuple(lp + R @ np.array([0, 0.1, 0])), 0.01, 0.01, IRON, n=4, m=1)
    Q += kit.retag(hd.lathe(lp, R, [(0.2, 0.0), (0.12, 0.08), (0.04, 0.12)], 10, (74, 96, 84), cap0=False), {}, 'metal') + [dict(f, emit=True) for f in hd.ellip(lp + R @ np.array([0, -0.01, 0]), R, (0.06, 0.06, 0.06), 8, 5, (255, 236, 170))]
    return Q
def ambient(morning=0.0): return 0.27 + 0.15 * morning
def lights(t, morning=0.0, swing=0.0):
    f = 0.88 + 0.09 * math.sin(t * 11) * math.sin(t * 6.7) + 0.05 * math.sin(t * 23); n = 1.0 - 0.7 * morning; lp, _ = lamp_pos(t, swing)
    L = [((XW - 0.95, 0.75, 0.25), (255, 140, 56), 1.7 * f * n), ((1.2, 1.7, -1.5), (255, 176, 96), 0.8 * f * (1 - 0.4 * morning)), ((-2.5, 1.9, 0.5), (255, 178, 96), 0.55 * n),
         ((-2.05, 1.7, ZB + 0.9), (255, 180, 90), 0.9), (tuple(lp + np.array([0, -0.16, 0])), (255, 226, 160), (0.75 + 0.75 * swing) * (1 - 0.6 * morning))]
    if morning > 0.01: L += [((-0.6, 1.9, 1.7), (255, 214, 120), 2.0 * morning), ((-0.2, 1.9, -1.6), (255, 226, 160), 1.0 * morning)]
    g = 0.46 - 0.08 * morning; return [(p, c, k * g) for p, c, k in L]                          # exposure: steel and linen keep their drawing
def board_corners(m=0.03): x0, x1, y0, y1 = BOARD; return kit.plate_z(x0 + m, x1 - m, y0 + m, y1 - m, ZB - 0.055, -1)
DECALS = [Decal(kit.plate_z(DOOR[0] + 0.08, DOOR[1] - 0.08, DOOR[2] + 0.16, DOOR[2] + 0.42, ZB - 0.03, -1), rows_centered(['REST = FULL HP'], (92, 24), (255, 226, 140), 1), (92, 24), bg=(74, 42, 24), border=(196, 146, 70))]
CAMS = {'9x16': dict(hook=shot((0.0, 1.5, -2.6), (-0.1, 1.2, 1.6), 58), wide=shot((0.0, 1.8, -4.2), (0.0, 1.35, 2.0), 62), board=shot((0.7, 1.6, -1.2), (0.9, 1.6, 2.6), 56)),
        '16x9': dict(wide=shot((0.0, 1.8, -4.2), (0.0, 1.3, 2.0), 80))}
