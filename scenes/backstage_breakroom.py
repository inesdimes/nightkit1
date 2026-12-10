"""BACKSTAGE BREAKROOM - modular set (Insert Disc 2, 10 Dec 2026; first used by Dungeon Night Shift acts 2 + 4).
The staff room behind the dungeon wall: grey concrete, fluorescent tubes, linoleum. The wall the staff walk through is a FAKE stone
flat (stone on the room side too, wooden stage braces at its foot) with a STAFF ONLY - NO COLLISION plate; a chalkboard
(DAYS SINCE A POT SURVIVED: 0), the MANA COLA vending machine, a folding table, a comically small white plastic chair, Steve's
corner table, a CRT TV on a bracket, lockers, the metal back door (EXIT) that opens onto the dev void.

World: floor y = 0, room x in [-XW, XW], z in [0, ZD], ceiling CEIL. The fake wall is at z = 0 (its room side faces +z).
    import scenes.backstage_breakroom as BR
    STATIC = BR.static()                  # layer 0 (world UVs)
    BR.tubes(t, k=1.0)  BR.vending(t)  BR.back_door(u)  BR.lights(t, k=1.0, red=0.0)
    BR.SIGN / BR.BOARD / BR.VEND_LOGO / BR.TV_SCREEN / BR.EXIT_SIGN    # corner quads (TL, TR, BR, BL) for 2D text decals
Text is never modelled in 3D (unreadable at 320x180): the scene warps pixel-font textures onto these quads."""
import math
import numpy as np
from nightkit.engine import quad
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
XW, ZD, CEIL = 4.6, 8.2, 5.4
CONC = (128, 130, 128); CONC_D = (112, 114, 114); CONC_L = (140, 142, 138)
FAKE = (132, 128, 140); FAKE_D = (104, 100, 112); FAKE_L = (156, 152, 162)
LINO_A = (150, 146, 128); LINO_B = (118, 114, 102); TRIM = (90, 92, 96)
WOODB = (150, 108, 66); STEEL = (110, 114, 122); STEEL_D = (74, 78, 86)
CHAIR = (236, 236, 230); TABLE = (196, 196, 188); BOARD_C = (34, 58, 44); FRAME = (120, 86, 52)
FOG = (26, 26, 30)
def _q(pts, col, emit=False):
    q = quad(pts, col, emit); q['wind'] = None; return q
def _box(x0, x1, y0, y1, z0, z1, col, top=None, emit=False):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [((0, 3, 2, 1), col), ((4, 5, 6, 7), col), ((0, 4, 7, 3), col), ((1, 2, 6, 5), col), ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), col)]
    return [_q([v[i] for i in f], c, emit) for f, c in F]
def _wall(axis, fixed, u0, u1, v0, v1, du, dv, colfn):
    Q = []; us = list(np.arange(u0, u1, du)) + [u1]; vs = list(np.arange(v0, v1, dv)) + [v1]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a, b, c, d = us[i], us[i + 1], vs[j], vs[j + 1]
            if b - a < 1e-4 or d - c < 1e-4: continue
            pts = [(a, c, fixed), (b, c, fixed), (b, d, fixed), (a, d, fixed)] if axis == 'z' else [(fixed, c, a), (fixed, c, b), (fixed, d, b), (fixed, d, a)]
            Q.append(_q(pts, colfn(i, j)))
    return Q
# ---- text quads (TL, TR, BR, BL as seen from inside the room)
def _qz(x0, x1, y0, y1, z, facing):      # a quad on a z wall: facing +1 = seen from +z
    if facing > 0: return [np.array(p, float) for p in ((x1, y1, z), (x0, y1, z), (x0, y0, z), (x1, y0, z))]
    return [np.array(p, float) for p in ((x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z))]
def _qx(z0, z1, y0, y1, x, facing):      # a quad on an x wall: facing +1 = seen from +x
    if facing > 0: return [np.array(p, float) for p in ((x, y1, z0), (x, y1, z1), (x, y0, z1), (x, y0, z0))]
    return [np.array(p, float) for p in ((x, y1, z1), (x, y1, z0), (x, y0, z0), (x, y0, z1))]
SIGN = _qz(-1.3, 1.3, 3.05, 3.55, 0.06, 1)                         # STAFF ONLY - NO COLLISION (above the walk-through)
BOARD = _qx(1.0, 3.6, 1.25, 2.85, -XW + 0.06, 1)                   # the chalkboard on the left wall, near the fake wall
VEND_X0, VEND_X1, VEND_Z0, VEND_Z1, VEND_H = XW - 0.95, XW - 0.05, 5.3, 6.4, 2.05
VEND_LOGO = _qx(VEND_Z0 + 0.08, VEND_Z1 - 0.08, VEND_H - 0.42, VEND_H - 0.1, VEND_X0 - 0.012, -1)
TV_C = np.array([1.35, 3.35, ZD - 0.42]); TV_HALF = (0.42, 0.33, 0.32)
TV_SCREEN = _qz(TV_C[0] - 0.33, TV_C[0] + 0.33, TV_C[1] - 0.25, TV_C[1] + 0.25, TV_C[2] - TV_HALF[2] - 0.012, -1)
DOOR_X0, DOOR_X1, DOOR_H = -3.3, -2.1, 2.4                         # the back door (z = ZD)
EXIT_SIGN = _qz(-3.05, -2.35, 2.62, 2.9, ZD - 0.06, -1)
TABLE_C = np.array([1.15, 0.0, 4.0]); TABLE_HALF = (0.95, 0.42); TABLE_H = 0.76
CHAIR_C = np.array([-1.35, 0.0, 3.6]); CHAIR_YAW = PI * 0.5        # the tiny plastic chair (faces +x, towards the table)
CHAIR_SEAT = 0.46
STEVE_TABLE = np.array([-3.45, 0.0, 6.4]); STEVE_CHAIR = np.array([-3.45, 0.0, 7.25])
def chair(c, yaw, col=CHAIR, s=1.0):
    """monobloc plastic chair: seat 0.44 x 0.44 at 0.46 m, four splayed legs, slatted backrest (local +z = front)"""
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    Q += hd.bx(L((0, CHAIR_SEAT, 0)), R, (0.22 * s, 0.025 * s, 0.22 * s), col)
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.limb(tuple(L((sx * 0.19, CHAIR_SEAT - 0.02, sz * 0.19))), tuple(L((sx * 0.23, 0.0, sz * 0.23))), 0.022 * s, 0.026 * s, hd.shade(col, 0.92), n=6, m=1)
    for k in range(3): Q += hd.bx(L((0, CHAIR_SEAT + 0.13 + k * 0.11, -0.21 - 0.02 * k)), R @ hd.Rx(-0.15), (0.2 * s, 0.035 * s, 0.015 * s), col)
    for sx in (-1, 1): Q += hd.limb(tuple(L((sx * 0.19, CHAIR_SEAT, -0.2))), tuple(L((sx * 0.19, CHAIR_SEAT + 0.42, -0.27))), 0.02 * s, 0.02 * s, col, n=6, m=1)
    return tag(Q, None)
def folding_table(c, hx, hz, h=TABLE_H, top=TABLE):
    c = np.asarray(c, float); Q = _box(c[0] - hx, c[0] + hx, h - 0.04, h, c[2] - hz, c[2] + hz, top, top=hd.shade(top, 1.06))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = c[0] + sx * (hx - 0.08), c[2] + sz * (hz - 0.08); Q += _box(x - 0.025, x + 0.025, 0, h - 0.04, z - 0.025, z + 0.025, STEEL_D)
    return tag(Q, 'metal')
def static():
    Q = []
    # floor (linoleum checker) + ceiling (panels)
    def lino(i, j): return LINO_A if (i + j) % 2 else LINO_B
    for i, x0 in enumerate(np.arange(-XW, XW - 1e-6, 0.6)):
        for j, z0 in enumerate(np.arange(0.0, ZD - 1e-6, 0.6)):
            x1 = min(XW, x0 + 0.6); z1 = min(ZD, z0 + 0.6); Q.append(_q([(x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0)], lino(i, j)))
    for i, x0 in enumerate(np.arange(-XW, XW - 1e-6, 1.15)):
        for j, z0 in enumerate(np.arange(0.0, ZD - 1e-6, 1.15)):
            x1 = min(XW, x0 + 1.15); z1 = min(ZD, z0 + 1.15); Q.append(_q([(x0, CEIL, z0), (x1, CEIL, z0), (x1, CEIL, z1), (x0, CEIL, z1)], (196, 196, 190) if (i + j) % 2 else (184, 184, 178)))
    # concrete walls (block courses), skirting
    def conc(i, j): return CONC if (i + j) % 2 else (CONC_L if j % 3 == 0 else CONC_D)
    Q += _wall('x', -XW, 0.0, ZD, 0.0, CEIL, 1.2, 0.6, conc)
    Q += _wall('x', XW, 0.0, ZD, 0.0, CEIL, 1.2, 0.6, conc)
    for x0, x1, y0, y1 in ((-XW, DOOR_X0, 0.0, CEIL), (DOOR_X1, XW, 0.0, CEIL), (DOOR_X0, DOOR_X1, DOOR_H, CEIL)):
        Q += _wall('z', ZD, x0, x1, y0, y1, 1.2, 0.6, conc)
    for x in (-XW + 0.01, XW - 0.01): Q += _box(min(x, x + 0.01), max(x, x + 0.01), 0, 0.12, 0, ZD, TRIM)
    # the fake stone flat at z = 0 (stone blocks, offset courses) + stage braces + a plinth line
    for j, y0 in enumerate(np.arange(0.0, CEIL - 1e-6, 0.45)):
        off = 0.35 if j % 2 else 0.0
        for i, x0 in enumerate(np.arange(-XW - off, XW, 0.7)):
            a, b = max(-XW, x0), min(XW, x0 + 0.7); y1 = min(CEIL, y0 + 0.45)
            if b - a > 1e-3: Q.append(_q([(a, y0, 0.0), (b, y0, 0.0), (b, y1, 0.0), (a, y1, 0.0)], FAKE if (i + j) % 3 else (FAKE_L if (i * j) % 2 else FAKE_D)))
    for x in (-3.4, 3.4):                                                                     # wooden stage braces (it is a set piece)
        Q += tag([dict(q) for q in hd.limb((x, 0.05, 0.9), (x, 2.4, 0.08), 0.05, 0.05, WOODB, n=4, m=1)], 'wood')
        Q += _box(x - 0.2, x + 0.2, 0, 0.12, 0.55, 1.15, WOODB)
    # the sign plate (yellow, black border) - the text is a decal
    c = np.mean(SIGN, 0); Q += _box(-1.36, 1.36, 3.0, 3.6, 0.0, 0.05, (30, 30, 30)); Q += [_q([tuple(p) for p in SIGN], (236, 196, 40))]
    # chalkboard (wooden frame) + chalk tray
    Q += _box(-XW, -XW + 0.05, 1.18, 2.92, 0.93, 3.67, FRAME); Q += [_q([tuple(p) for p in BOARD][::-1], BOARD_C)]
    Q += _box(-XW, -XW + 0.14, 1.18, 1.22, 0.93, 3.67, FRAME)
    # lockers (left wall, back), counter + coffee machine (right wall, front)
    for k in range(4):
        z0 = 4.3 + k * 0.5; Q += _box(-XW, -XW + 0.5, 0, 1.95, z0, z0 + 0.48, (96, 120, 110) if k % 2 else (88, 112, 102))
        Q += _box(-XW + 0.5, -XW + 0.51, 1.5, 1.6, z0 + 0.06, z0 + 0.42, (60, 72, 68))
    Q += _box(XW - 0.65, XW, 0, 0.92, 1.4, 3.6, (120, 96, 74), top=(178, 172, 160))
    Q += _box(XW - 0.5, XW - 0.12, 0.92, 1.42, 2.2, 2.6, (46, 46, 50)); Q += _box(XW - 0.52, XW - 0.4, 1.0, 1.12, 2.32, 2.48, (200, 60, 40), emit=False)
    # the vending machine body (front panel = vending())
    Q += _box(VEND_X0, VEND_X1, 0, VEND_H, VEND_Z0, VEND_Z1, (40, 70, 170), top=(30, 50, 120))
    # the back door frame + EXIT plate, the TV bracket + CRT body
    Q += _box(DOOR_X0 - 0.08, DOOR_X0, 0, DOOR_H + 0.08, ZD - 0.08, ZD, STEEL); Q += _box(DOOR_X1, DOOR_X1 + 0.08, 0, DOOR_H + 0.08, ZD - 0.08, ZD, STEEL)
    Q += _box(DOOR_X0 - 0.08, DOOR_X1 + 0.08, DOOR_H, DOOR_H + 0.08, ZD - 0.08, ZD, STEEL)
    Q += _box(-3.1, -2.3, 2.58, 2.94, ZD - 0.05, ZD, (20, 60, 30)); Q += [_q([tuple(p) for p in EXIT_SIGN], (40, 200, 90), True)]
    x, y, z = TV_C; hx, hy, hz = TV_HALF
    Q += _box(x - 0.08, x + 0.08, y - hy - 0.5, y - hy, ZD - 0.2, ZD, STEEL_D)
    Q += _box(x - hx, x + hx, y - hy, y + hy, z - hz, z + hz, (60, 58, 62), top=(72, 70, 74))
    Q += _box(x - hx + 0.06, x + hx - 0.06, y - hy + 0.05, y + hy - 0.05, z - hz - 0.01, z - hz, (30, 30, 34))
    # furniture
    Q += folding_table(TABLE_C, *TABLE_HALF)
    Q += folding_table(STEVE_TABLE, 0.55, 0.4, top=(176, 170, 156))
    Q += chair(STEVE_CHAIR, PI, (180, 70, 60))
    Q += chair(TABLE_C + np.array([0.55, 0, 0.8]), PI, (90, 110, 170)); Q += chair(TABLE_C + np.array([-0.2, 0, -0.85]), 0.15, (90, 110, 170))
    Q = tag(Q, 'stone')
    for q in Q:
        if q['col'] in (WOODB, FRAME, (120, 96, 74)): q['mat'] = 'wood'
        elif q['col'] in (BOARD_C,): q['mat'] = None
        elif q['col'] in (STEEL, STEEL_D, (60, 58, 62), (72, 70, 74), (46, 46, 50)): q['mat'] = 'metal'
        elif q['col'] in (LINO_A, LINO_B, (196, 196, 190), (184, 184, 178), (236, 196, 40), CHAIR, TABLE, (178, 172, 160)): q['mat'] = None
        elif q['col'] in (CONC, CONC_D, CONC_L): q['mat'] = 'canvas'
    return Q
def tiny_chair(squash=0.0):
    """the comically small chair; squash 0..1 = it bows under the boss (seat drops, legs splay)"""
    Q = chair(CHAIR_C, CHAIR_YAW)
    if squash > 0:
        c = CHAIR_C
        for q in Q:
            q['p'] = [(c[0] + (p[0] - c[0]) * (1 + 0.12 * squash * (1 - p[1] / 0.9)), p[1] * (1 - 0.14 * squash), c[2] + (p[2] - c[2]) * (1 + 0.12 * squash * (1 - p[1] / 0.9))) for p in q['p']]
            P_ = np.asarray(q['p'], float); n = np.cross(P_[1] - P_[0], P_[2] - P_[0]); q['n'] = n / (np.linalg.norm(n) + 1e-9); q['c'] = P_.mean(0)
    return Q
TUBES = [(-1.6, 2.2), (1.6, 2.2), (-1.6, 5.6), (1.6, 5.6)]
def tubes(t, k=1.0, red=0.0):
    """fluorescent fixtures: k = power (0 = off); one tube flickers now and then"""
    Q = []
    for i, (x, z) in enumerate(TUBES):
        f = k
        if i == 2: f *= 0.35 if (math.sin(t * 23.0) > 0.93 or (t % 7.3) < 0.12) else 1.0
        col = tuple(int(c * f + 30 * (1 - f)) for c in (236, 246, 255))
        if red > 0: col = tuple(int(c * (1 - red) + rc * red) for c, rc in zip(col, (90, 10, 10)))
        Q += _box(x - 0.7, x + 0.7, CEIL - 0.08, CEIL - 0.01, z - 0.14, z + 0.14, (180, 180, 184))
        Q.append(_q([(x - 0.65, CEIL - 0.085, z - 0.09), (x + 0.65, CEIL - 0.085, z - 0.09), (x + 0.65, CEIL - 0.085, z + 0.09), (x - 0.65, CEIL - 0.085, z + 0.09)], col, True))
    return Q
def vending(t, k=1.0):
    """the glowing front of MANA COLA: blue glass, rows of cans, a coin slot; hums (buzz light flicker)"""
    x = VEND_X0 - 0.01; Q = []; f = k * (0.92 + 0.08 * math.sin(t * 50))
    glass = tuple(int(c * f) for c in (90, 170, 255))
    Q.append(_q([(x, 0.55, VEND_Z1 - 0.1), (x, VEND_H - 0.5, VEND_Z1 - 0.1), (x, VEND_H - 0.5, VEND_Z0 + 0.35), (x, 0.55, VEND_Z0 + 0.35)], glass, True))
    cans = ((60, 120, 255), (240, 80, 200), (80, 230, 255), (255, 210, 60))
    for r in range(4):
        y = 0.7 + r * 0.3
        for c_ in range(4):
            z = VEND_Z0 + 0.45 + c_ * 0.15; col = cans[(r + c_) % 4]
            Q.append(_q([(x - 0.012, y, z), (x - 0.012, y + 0.18, z), (x - 0.012, y + 0.18, z + 0.09), (x - 0.012, y, z + 0.09)], col, True))
    Q.append(_q([(x, VEND_H - 0.44, VEND_Z0 + 0.06), (x, VEND_H - 0.08, VEND_Z0 + 0.06), (x, VEND_H - 0.08, VEND_Z1 - 0.06), (x, VEND_H - 0.44, VEND_Z1 - 0.06)][::-1], (20, 30, 90), True))
    Q += _box(x - 0.02, x, 1.2, 1.5, VEND_Z0 + 0.08, VEND_Z0 + 0.28, (150, 150, 160))
    return Q
def back_door(u):
    """the metal back door, hinged at x = DOOR_X0, opening outwards (towards +z); u = 0 closed .. 1 open (100 deg)"""
    a = -u * 1.75; hx, hz = DOOR_X0, ZD; w = DOOR_X1 - DOOR_X0
    d = np.array([math.cos(a), 0, -math.sin(a)]); n = np.array([math.sin(a), 0, math.cos(a)])
    p0 = np.array([hx, 0.0, hz]); p1 = p0 + d * w; Q = []
    for off, col in ((0.0, (128, 134, 146)), (0.05, (104, 110, 122))):
        o = n * off; Q.append(_q([tuple(p0 + o), tuple(p1 + o), tuple(p1 + o + np.array([0, DOOR_H - 0.02, 0])), tuple(p0 + o + np.array([0, DOOR_H - 0.02, 0]))], col))
    h = p0 + d * (w - 0.15) + np.array([0, 1.05, 0]) - n * 0.05; Q += hd.bx(h, hd.Ry(-a), (0.1, 0.02, 0.025), (200, 200, 210))
    return tag(Q, 'metal')
def lights(t, k=1.0, red=0.0, vend=1.0):
    L = []
    for i, (x, z) in enumerate(TUBES):
        f = k * (0.35 if (i == 2 and (math.sin(t * 23.0) > 0.93 or (t % 7.3) < 0.12)) else 1.0)
        L.append(((x, CEIL - 0.6, z), (232, 240, 255), 1.35 * f))
    L.append(((VEND_X0 - 0.8, 1.4, (VEND_Z0 + VEND_Z1) / 2), (80, 150, 255), 1.2 * vend))
    if red > 0:
        for x, z in ((-2.5, 1.5), (2.5, 4.5), (-1.0, 7.0)): L.append(((x, CEIL - 0.4, z), (255, 40, 30), 5.0 * red))
    return L
