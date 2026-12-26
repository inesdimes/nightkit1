"""WRONG PATH PROPS (Insert Disc 2, 26 Dec 2026; wrong_path): the huge light-bulb arrow BOSS: THIS WAY (+ the boss's half-painted copy on an easel),
the cave mouth with DEAD END over it, the ice chamber behind it, the far tower with its balcony, and the final boss's holiday corner
(boss-size striped deck chair, paint bucket, brush, ukulele, plan board).
    from assets.wrong_path_props import *
    arrow_sign(c, tilt, t, bulbs=True, k=1.0)   arrow_plate(c, tilt)       # local +x = where it points, faces -z; plate = TL, TR, BR, BL for the text
    ice_chamber()  CH                           cave_mouth()  MOUTH_PLATE  # dead end: corridor x -4.4..-2, chamber x CH[0]..-4.4, z CH[1]..CH[2]
    tower(c)  TOWER_BALCONY(c)   deck_chair(c)  bucket(c)  brush(g, tip, wet)  ukulele(c, R)  plan_board(c, w, h)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q
PI = math.pi
V = np.array
YEL = (255, 214, 48); YEL_D = (226, 160, 24); RIM = (176, 28, 30); WOOD = (118, 82, 50); WOOD_D = (84, 56, 34); BULB = (255, 252, 214); BULB_D = (190, 96, 40)
SNOW = (232, 238, 248); ICE = ((158, 206, 240), (140, 192, 232), (174, 218, 246)); ICE_D = ((74, 104, 150), (62, 90, 134), (84, 116, 162))
STONE = (150, 158, 184); STONE_D = (122, 130, 160)
CH = (-7.8, -0.2, 2.6); WALL_H = 2.35                                     # the dead-end chamber: end wall x, side walls z0 / z1

# ======================= the arrow =======================
SHAFT = (-1.6, 0.6, 0.48); HEAD = (0.6, 1.62, 0.92)                       # (x0, x1, half height) / (base x, tip x, half height)
def _poly(grow, z):
    a, b, h = SHAFT; hb, tip, hh = HEAD; g = grow
    return [[(a - g, -h - g, z), (b, -h - g, z), (b, h + g, z), (a - g, h + g, z)], [(hb - g, -hh - 1.7 * g, z), (tip + 1.6 * g, 0, z), (hb - g, hh + 1.7 * g, z), (hb - g, 0, z)]]
def arrow_sign(c, tilt, t, bulbs=True, k=1.0, s=1.0, post=True):
    """k = brightness of the yellow face (pulses when somebody looks at it)"""
    c = V(c, float); R = hd.Rz(tilt); W_ = lambda p: c + R @ (V(p, float) * s); Q = []
    for pts in _poly(0.1, 0.05) + _poly(0.1, -0.02): Q.append(q([W_(p) for p in pts], RIM, mat='wood'))
    a, b, h = SHAFT; g = 0.1                                             # the rim has a thickness (top / bottom edges)
    for y in (-h - g, h + g): Q.append(q([W_(p) for p in ((a - g, y, -0.02), (b, y, -0.02), (b, y, 0.05), (a - g, y, 0.05))], hd.shade(RIM, 0.7), mat='wood'))
    col = tuple(int(min(255, v * k)) for v in YEL)
    for pts in _poly(0.0, -0.035): Q.append(q([W_(p) for p in pts], col, emit=True))
    if bulbs:                                                              # running casino bulbs on the rim
        a, b, h = SHAFT; hb, tip, hh = HEAD; path = [(a, h), (b, h), (hb, hh), (tip, 0), (hb, -hh), (b, -h), (a, -h), (a, h)]; pts = []
        for p0, p1 in zip(path, path[1:]):
            n = max(1, int(round(math.dist(p0, p1) / 0.32)))
            for i in range(n): pts.append((p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n))
        for i, (x, y) in enumerate(pts):
            on = (i + int(t * 8)) % 3 != 0; r = 0.055 * s; ce = W_((x * 1.03, y * 1.07, -0.06))
            Q.append(q([ce + (0, r, 0), ce + (r, 0, 0), ce - (0, r, 0), ce - (r, 0, 0)], BULB if on else BULB_D, emit=True))
    if post:
        p = W_((-0.95, 0, 0.1)); Q += box(p[0] - 0.08, p[0] + 0.08, 0.0, p[1] + 0.2, p[2] - 0.02, p[2] + 0.14, WOOD_D, mat='wood')
        Q += box(p[0] - 0.2, p[0] + 0.2, 0.0, 0.12, p[2] - 0.14, p[2] + 0.26, SNOW)
    return Q
def arrow_plate(c, tilt, s=1.0):
    c = V(c, float); R = hd.Rz(tilt); a, b = -1.5, 0.98; h = 0.44
    return [c + R @ (V(p, float) * s) for p in ((a, h, -0.045), (b, h, -0.045), (b, -h, -0.045), (a, -h, -0.045))]

# ======================= the wrong way =======================
MOUTH_C = V([-1.32, 2.72, 1.2]); _MN = hd.nz(V([0.8, 0.0, -0.62]))
MOUTH_PLATE = kit.plate(MOUTH_C + _MN * 0.05, _MN, 1.7, 0.5)
def cave_mouth():
    """lintel + icicles over the gap in the cliff, the crooked DEAD END board"""
    Q = kit.box(-2.0, -1.35, 2.86, 2.98, 1.16, 1.28, WOOD_D, mat='wood') + kit.obox((-3.0, 3.05, 1.2), 0.0, (1.1, 0.75, 1.25), (72, 84, 110), top=SNOW, mat='rock')
    for i in range(9):
        z = 0.45 + 0.19 * i; L = 0.16 + 0.22 * abs(math.sin(i * 2.3)); Q += hd.limb((-2.0, 2.34, z), (-2.0, 2.34 - L, z), 0.045, 0.004, (206, 232, 250), n=5, m=1)
    yaw = math.atan2(_MN[0], _MN[2]); Q += kit.obox(MOUTH_C, yaw, (0.9, 0.3, 0.035), WOOD, mat='wood')
    Q += kit.obox(MOUTH_C + V([0, 0.33, 0]), yaw, (0.92, 0.05, 0.07), SNOW)
    return Q
def ice_chamber():
    x1, z0, z1 = CH; Q = []; fl = lambda i, j: ((206, 218, 238), (190, 206, 232), (214, 226, 244))[(i * 3 + j) % 3]
    Q += kit.tiles_floor(-4.4, -2.0, 0.3, 2.1, 0.0, 0.6, fl, 'stone') + kit.tiles_floor(x1, -4.4, z0, z1, 0.0, 0.6, fl, 'stone')
    dk = lambda i, j: ICE_D[(i * 2 + j) % 3]; ic = lambda i, j: ICE[(i * 2 + j * 5) % 3]
    for z in (0.35, 2.05): Q += kit.wall_z(z, -4.4, -2.0, 0.0, 2.6, 0.6, 0.5, dk, None)
    for z in (z0, z1): Q += kit.wall_z(z, x1, -4.4, 0.0, WALL_H, 0.7, 0.47, ic, None)
    Q += kit.wall_x(x1, z0, z1, 0.0, WALL_H, 0.7, 0.47, ic, None)
    for a, b in ((z0, 0.35), (2.05, z1)): Q += kit.wall_x(-4.4, a, b, 0.0, WALL_H, 0.7, 0.47, dk, None)
    Q += box(x1 - 0.7, x1 + 0.06, WALL_H, WALL_H + 0.16, z0 - 0.6, z1 + 0.6, SNOW); Q += box(x1, -4.4, WALL_H, WALL_H + 0.16, z0 - 0.7, z0 + 0.06, SNOW); Q += box(x1, -4.4, WALL_H, WALL_H + 0.16, z1 - 0.06, z1 + 0.7, SNOW)
    for i, (z, y, h) in enumerate(((0.3, 1.7, 0.5), (0.75, 0.5, 0.35), (1.9, 1.8, 0.4), (2.2, 0.7, 0.5), (1.3, 0.3, 0.25))):       # white glints in the ice
        Q.append(q([(x1 + 0.012, y, z), (x1 + 0.012, y + h, z + 0.22), (x1 + 0.012, y + h, z + 0.29), (x1 + 0.012, y, z + 0.07)], (226, 244, 255), emit=True))
    return Q
def snow_pile(c, r, h, seed=0):
    return [f for f in hd.lathe(tuple(c), hd.Ry(seed), [(r, 0.0), (r * 0.75, h * 0.55), (r * 0.3, h * 0.92), (0.0, h)], 9, SNOW) if f]

# ======================= the tower =======================
def TOWER_BALCONY(c): return V(c, float) + V([2.3, 10.0, 0.0])
def tower(c):
    c = V(c, float); Q = []
    for k in range(9): Q += kit.cyl(c, 2.0 if k % 2 else 2.06, c[1] + 1.4 * k, c[1] + 1.4 * (k + 1), 10, STONE if k % 2 else STONE_D, mat='stone')
    Q += hd.lathe(tuple(c + V([0, 14.6, 0])), np.eye(3), [(2.5, 0.0), (1.2, 2.4), (0.0, 5.2)], 10, (150, 44, 70), cap1=False)
    Q += kit.cyl(c, 2.05, c[1] + 12.6, c[1] + 14.6, 10, STONE, mat='stone'); Q += hd.lathe(tuple(c + V([0, 16.4, 0])), np.eye(3), [(1.6, 0.0), (1.1, 1.0)], 10, SNOW, cap0=False)
    Q += box(c[0] + 1.0, c[0] + 3.4, c[1] + 9.6, c[1] + 10.0, c[2] - 1.7, c[2] + 1.7, STONE_D, top=SNOW, mat='stone')             # balcony
    for z in np.linspace(-1.6, 1.6, 6): Q += box(c[0] + 3.2, c[0] + 3.4, c[1] + 10.0, c[1] + 10.75, c[2] + z - 0.13, c[2] + z + 0.13, STONE, mat='stone')
    Q += box(c[0] + 3.15, c[0] + 3.45, c[1] + 10.75, c[1] + 10.95, c[2] - 1.75, c[2] + 1.75, SNOW)
    Q += box(c[0] + 1.9, c[0] + 2.08, c[1] + 10.0, c[1] + 13.2, c[2] - 0.95, c[2] + 0.95, (255, 226, 140), emit=True)                          # the dark door behind her
    return Q

# ======================= the boss's holiday corner =======================
def deck_chair(c):
    """boss size; the sitter looks at -z; c = floor point under the hips (seat ~0.9 m)"""
    c = V(c, float); Q = []; n = 7; w = 1.7; RED_, WH = (226, 60, 54), (244, 240, 228)
    for i in range(n):
        x0 = -w / 2 + w * i / n; x1 = x0 + w / n; col = RED_ if i % 2 == 0 else WH
        pts = [(-0.75, 1.02), (0.1, 0.78), (0.5, 0.86), (1.5, 2.95)]
        for (z0, y0), (z1, y1) in zip(pts, pts[1:]): Q.append(q([c + (x0, y0, z0), c + (x1, y0, z0), c + (x1, y1, z1), c + (x0, y1, z1)], col, mat='cloth'))
    for sx in (-1, 1):
        x = sx * (w / 2 + 0.06)
        for a, b in (((x, 0.0, 0.95), (x, 1.04, -0.8)), ((x, 0.0, -0.6), (x, 3.05, 1.55)), ((x, 1.3, -0.55), (x, 1.36, 0.6))): Q += tag(hd.limb(tuple(c + a), tuple(c + b), 0.055, 0.055, WOOD, n=6, m=1), 'wood')
    for y, z in ((1.04, -0.8), (3.05, 1.55)): Q += tag(hd.limb(tuple(c + (-w / 2 - 0.1, y, z)), tuple(c + (w / 2 + 0.1, y, z)), 0.05, 0.05, WOOD_D, n=6, m=1), 'wood')
    return [f for f in Q if f]
def bucket(c, col=(255, 214, 48)):
    c = V(c, float); Q = tag(hd.lathe(tuple(c), np.eye(3), [(0.2, 0.0), (0.26, 0.42)], 12, (150, 156, 172), cap1=False), 'metal')
    Q += hd.lathe(tuple(c + V([0, 0.35, 0])), np.eye(3), [(0.25, 0.0), (0.0, 0.005)], 12, col, cap0=False)
    for k, (a, L) in enumerate(((3.6, 0.22), (4.3, 0.3), (5.2, 0.16))): p = c + V([0.262 * math.cos(a), 0.42, 0.262 * math.sin(a)]); Q += hd.limb(tuple(p), tuple(p - V([0.02 * math.cos(a), L, 0.02 * math.sin(a)])), 0.03, 0.035, col, n=5, m=1)
    return [f for f in Q if f]
def brush(g, tip, col=(40, 26, 30)):
    g = V(g, float); tip = V(tip, float); d = hd.nz(tip - g); L = float(np.linalg.norm(tip - g))
    Q = tag(hd.limb(tuple(g - d * 0.35), tuple(g + d * (L - 0.26)), 0.05, 0.05, (214, 150, 84), n=6, m=1), 'wood') + tag(hd.limb(tuple(g + d * (L - 0.28)), tuple(g + d * (L - 0.16)), 0.09, 0.1, (190, 196, 210), n=8, m=1), 'metal')
    return [f for f in Q + hd.limb(tuple(g + d * (L - 0.16)), tuple(tip), 0.1, 0.04, col, n=8, m=1) if f]
def ukulele(c, R, s=1.0):
    """c = bottom of the body, local +y = the neck, the strings face local -z"""
    c = V(c, float); W_ = lambda p: tuple(c + R @ (V(p, float) * s)); A, B, D = (206, 128, 58), (150, 84, 36), (52, 30, 20)
    Q = hd.ellip(W_((0, 0.24, 0)), R, (0.25 * s, 0.24 * s, 0.075 * s), 12, 6, A) + hd.ellip(W_((0, 0.52, 0)), R, (0.19 * s, 0.18 * s, 0.07 * s), 12, 6, A)
    Q += hd.ellip(W_((0, 0.42, -0.055)), R, (0.075 * s, 0.075 * s, 0.022 * s), 10, 4, D) + hd.bx(W_((0, 0.14, -0.075)), R, (0.09 * s, 0.018 * s, 0.012 * s), D)
    Q += hd.bx(W_((0, 0.92, -0.02)), R, (0.04 * s, 0.32 * s, 0.022 * s), B) + hd.bx(W_((0, 1.28, -0.02)), R, (0.075 * s, 0.09 * s, 0.022 * s), D)
    for i in (-1, 0, 1): Q += hd.bx(W_((0.018 * i, 0.68, -0.055)), R, (0.003 * s, 0.53 * s, 0.002 * s), (244, 240, 228))
    return tag([f for f in Q if f], 'wood')
def plan_board(c, w, h):
    c = V(c, float); Q = tag(hd.bx(tuple(c), np.eye(3), (w / 2 + 0.08, h / 2 + 0.08, 0.04), WOOD), 'wood') + hd.bx(tuple(c - V([0, 0, 0.03])), np.eye(3), (w / 2, h / 2, 0.03), (30, 46, 74))
    Q += box(c[0] - w / 2 - 0.1, c[0] + w / 2 + 0.1, c[1] + h / 2 + 0.08, c[1] + h / 2 + 0.2, c[2] - 0.1, c[2] + 0.1, SNOW)
    for sx in (-1, 1): x = c[0] + sx * (w / 2 - 0.2); Q += box(x - 0.07, x + 0.07, 0.0, c[1], c[2] + 0.05, c[2] + 0.19, WOOD_D, mat='wood')
    return [f for f in Q if f]
