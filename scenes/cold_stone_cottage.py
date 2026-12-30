"""COLD STONE COTTAGE - modular set (Insert Disc 2, 30 Dec 2026; first used by npc_house_robbery).
Palette: ICE BLUE + pale slate stone, weathered grey-blue timber, crisp pale-blue morning light through one small window (no fire, no lamp).
A villager's one-room house: deep-set plank door (back left) with ONE tiny latch on the OUTSIDE, a small window with a ledge beside it, the dinner
table under the window, a narrow bed on the right; outside a frosty lane with two more cottages, firs and mountains (door view / window view).

World: floor y = 0, x in [-XW, XW], back wall z = ZB (0.3 m thick: the outer face is ZO), the camera side is z < 0 (looking +z: right = +x), ceiling HT.
    import scenes.cold_stone_cottage as CC
    CC.static() / CC.dynamic(t, door=0..1) / CC.lights(t) / CC.AMBIENT
    CC.DOOR (x0, x1, height), CC.DOOR_Z (plane of the shut leaf), CC.WIN (x0, x1, y0, y1), CC.LEDGE_Y, CC.TABLE (x0, x1, z0, z1, top), CC.BED (x0, x1, z0, z1)
Stills: python tools/scene_catalog.py cold_stone_cottage"""
import math
import numpy as np
from nightkit import hd, fx
from scenes import kit
from scenes.kit import box, q, shot

PI = math.pi
NAME = 'cold_stone_cottage'
PALETTE = 'ice blue + pale slate stone, grey-blue timber, pale morning window light'
ST = ((150, 168, 190), (136, 154, 178), (164, 182, 202), (144, 160, 180), (156, 176, 200)); DOOR_A = (70, 98, 138); DOOR_B = (58, 84, 122)
FL = ((108, 124, 148), (96, 112, 136), (118, 134, 158)); BEAM = (92, 104, 126); BEAM_L = (120, 134, 156); PLANK_A = (126, 140, 162); PLANK_B = (110, 124, 148)
CEIL_A = (92, 106, 130); CEIL_B = (82, 96, 120); IRON = (62, 72, 92); LINEN = (214, 226, 240); QUILT_A = (92, 130, 178); QUILT_B = (180, 202, 226)
FROST = (196, 214, 230); FROST_B = (180, 200, 220); FIR = (74, 112, 122); FIR_D = (60, 94, 108); ROOF = (92, 112, 146); SNOW = (232, 242, 250)
FOG = (176, 200, 226); FOG_RANGE = (9.0, 34.0); AMBIENT = 0.30
XW, ZF, ZB, HT = 3.0, -4.4, 2.6, 2.75; TH = 0.30; ZO = ZB + TH
DOOR = (-2.35, -1.35, 2.02); DOOR_Z = ZB + 0.24; WIN = (-1.03, -0.31, 1.24, 1.96); LEDGE_Y = WIN[2] + 0.02
TABLE = (-0.70, 0.46, 1.88, 2.44, 0.74); BED = (2.02, 2.94, 0.30, 2.42)

def _hsh(i, j): v = math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return v - math.floor(v)
def _stone(i, j): return ST[int(_hsh(i, j) * 5) % 5]
def _hole(x, y): return (DOOR[0] < x < DOOR[1] and y < DOOR[2]) or (WIN[0] < x < WIN[1] and WIN[2] < y < WIN[3])
def _stone_wall_z(z):
    """staggered stone blocks with exact door + window holes (the 'stone' texture draws the joints)"""
    Q = []; ys = sorted({round(k * 0.25, 3) for k in range(11)} | {DOOR[2], WIN[2], WIN[3], HT})
    for j, (c, d) in enumerate(zip(ys[:-1], ys[1:])):
        row = int((c + d) / 2 / 0.25); off = 0.22 if row % 2 else 0.0
        xs = sorted({-XW, XW, DOOR[0], DOOR[1], WIN[0], WIN[1]} | {round(-XW + off + k * 0.44, 3) for k in range(1, 14) if -XW + off + k * 0.44 < XW - 0.05})
        for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
            if b - a < 1e-3 or _hole((a + b) / 2, (c + d) / 2): continue
            Q.append(q([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], _stone(int((a + XW - off + 0.01) / 0.44), row), mat='stone'))
    return Q
def _room():
    fl = lambda i, j: FL[int(_hsh(i, j + 9) * 3) % 3]; Q = kit.tiles_floor(-XW, XW, ZF, ZB, 0.0, 0.5, fl, 'stone') + kit.tiles_floor(DOOR[0], DOOR[1], ZB, ZO, 0.0, 0.5, fl, 'stone')
    Q += kit.tiles_ceiling(-XW, XW, ZF, ZB, HT, 0.5, lambda i, j: CEIL_A if i % 2 else CEIL_B, 'wood') + _stone_wall_z(ZB) + _stone_wall_z(ZO)
    for x in (-XW, XW): Q += kit.wall_x(x, ZF, ZB, 0, HT, 0.5, 0.25, _stone, 'stone')
    Q += kit.wall_z(ZF, -XW, XW, 0, HT, 0.5, 0.25, _stone, 'stone')
    for x0, x1, y0, y1 in ((DOOR[0], DOOR[1], 0.0, DOOR[2]), WIN):                                         # the deep reveals
        for x in (x0, x1): Q.append(q([(x, y0, ZB), (x, y0, ZO), (x, y1, ZO), (x, y1, ZB)], ST[1], mat='stone'))
        Q.append(q([(x0, y1, ZB), (x1, y1, ZB), (x1, y1, ZO), (x0, y1, ZO)], hd.shade(ST[1], 0.8), mat='stone'))
    for z in (-1.9, 0.1, 2.0): Q += box(-XW, XW, HT - 0.17, HT, z - 0.09, z + 0.09, BEAM, mat='wood')
    Q += box(DOOR[0] - 0.16, DOOR[1] + 0.16, DOOR[2], DOOR[2] + 0.17, ZB - 0.05, ZB + 0.02, BEAM_L, mat='wood')                             # lintel inside + outside
    Q += box(DOOR[0] - 0.16, DOOR[1] + 0.16, DOOR[2], DOOR[2] + 0.17, ZO - 0.02, ZO + 0.05, BEAM_L, mat='wood')
    for x in (DOOR[0] - 0.09, DOOR[1]): Q += box(x, x + 0.09, 0, DOOR[2], ZO - 0.02, ZO + 0.03, BEAM_L, mat='wood')                         # outer door posts
    return Q
def _window():
    x0, x1, y0, y1 = WIN; f = 0.05; Q = []
    for z0, z1 in ((ZB - 0.04, ZB + 0.01), (ZO - 0.01, ZO + 0.04)):
        for a, b, c, d in ((x0 - f, x0, y0 - f, y1 + f), (x1, x1 + f, y0 - f, y1 + f), (x0, x1, y1, y1 + f)): Q += box(a, b, c, d, z0, z1, BEAM_L, mat='wood')
    Q += box(x0 - 0.09, x1 + 0.09, y0 - 0.05, y0 + 0.02, ZB - 0.14, ZO + 0.03, PLANK_A, mat='wood')                                          # the ledge runs right through
    Q += box(-0.80, -0.775, y0, y1, ZO - 0.05, ZO - 0.03, BEAM) + box(x0, x1, y1 - 0.20, y1 - 0.175, ZO - 0.05, ZO - 0.03, BEAM)
    for a, b, c in ((0.05, 0.30, 0.07), (0.16, 0.41, 0.03)):                                                                                   # two glass glints
        Q.append(q([(x0 + a * 0.72, y1 - 0.19, ZO - 0.055), (x0 + a * 0.72 + c * 0.6, y1 - 0.19, ZO - 0.055), (x0 + 0.015 + c * 0.6, y1 - 0.19 - a * 0.72 - 0.02, ZO - 0.055), (x0 + 0.015, y1 - 0.19 - a * 0.72, ZO - 0.055)], (236, 246, 255), emit=True))
    return Q
def _furniture():
    x0, x1, z0, z1, top = TABLE; Q = box(x0, x1, top - 0.05, top, z0, z1, PLANK_A, top=(138, 152, 174), mat='wood')
    for x in (x0 + 0.06, x1 - 0.06):
        for z in (z0 + 0.06, z1 - 0.06): Q += box(x - 0.035, x + 0.035, 0, top - 0.05, z - 0.035, z + 0.035, BEAM, mat='wood')
    a, b, c, d = BED; Q += box(a, b, 0.16, 0.34, c, d, PLANK_B, mat='wood') + box(a, b, 0.34, 0.50, c + 0.04, d - 0.06, LINEN, mat='cloth') + box(a, b, 0, 0.98, d - 0.05, d, BEAM_L, mat='wood') + box(a, b, 0, 0.56, c - 0.04, c + 0.02, BEAM_L, mat='wood')
    for i in range(4):                                                                                                                         # the quilt: patches over the front 2/3
        for j in range(5): X0 = a - 0.015 + i * (b - a + 0.03) / 4; Z0 = c + 0.05 + j * 0.28; Q += box(X0, X0 + (b - a + 0.03) / 4, 0.495, 0.525, Z0, Z0 + 0.28, QUILT_A if (i + j) % 2 else QUILT_B, mat='cloth')
    Q += box(a - 0.02, a, 0.26, 0.52, c + 0.05, c + 1.45, QUILT_A, mat='cloth') + hd.ellip(((a + b) / 2, 0.55, d - 0.26), np.eye(3), (0.34, 0.09, 0.16), 10, 6, (236, 242, 250))
    x = -XW; Q += box(x, x + 0.24, 1.42, 1.46, -0.6, 1.1, PLANK_A, mat='wood')                                                                # left shelf: plates + jugs
    for k in range(5): Q += kit.cyl((x + 0.12, 0, -0.42 + k * 0.33), 0.06 + 0.015 * (k % 2), 1.46, 1.60 + 0.07 * (k % 3), 8, ((186, 204, 224), (112, 138, 172), (206, 218, 232))[k % 3], top=(70, 84, 108))
    x = XW; Q += box(x - 0.05, x, 1.50, 1.56, -1.5, -0.4, BEAM_L, mat='wood')
    for k in range(4): Q += box(x - 0.09, x - 0.03, 1.16 + 0.05 * (k % 2), 1.5, -1.38 + k * 0.26, -1.22 + k * 0.26, ((108, 134, 146), (140, 156, 178))[k % 2], mat='cloth')
    Q += box(0.62, 1.95, 0.0, 0.012, 0.35, 1.32, (124, 152, 190), mat='cloth') + box(0.70, 1.87, 0.012, 0.016, 0.43, 1.24, (170, 192, 218), mat='cloth')                    # a thin rug by the chest
    return Q
def _tree(x, z, s):
    Q = box(x - 0.09 * s, x + 0.09 * s, 0, 0.5 * s, z - 0.09 * s, z + 0.09 * s, BEAM, mat='wood')
    for k in range(3): Q += hd.lathe((x, (0.4 + 0.75 * k) * s, z), np.eye(3), [((0.85 - 0.22 * k) * s, 0.0), (0.02, 1.15 * s)], 8, FIR if k % 2 else FIR_D, colfn=lambda i, j, k=k: SNOW if j % 3 == 0 else (FIR if k % 2 else FIR_D))
    return Q
def _house(x, z, w, h, d):
    Q = box(x - w, x + w, 0, h, z, z + d, ST[1], mat='stone') + box(x - 0.25, x + 0.25, 0, 1.4, z - 0.03, z, BEAM) + box(x + 0.55, x + 0.95, 0.9, 1.35, z - 0.03, z, (250, 236, 190), emit=True); r = 0.25
    for s in (-1, 1): Q.append(q([(x + s * (w + r), h - 0.1, z - r), (x, h + w * 0.8, z - r), (x, h + w * 0.8, z + d), (x + s * (w + r), h - 0.1, z + d)], SNOW if s > 0 else ROOF))
    Q.append(q([(x - w, h, z), (x + w, h, z), (x, h + w * 0.8, z), (x, h + w * 0.8, z)], ST[3], mat='stone')); return Q
def _outside():
    Q = kit.tiles_floor(-9.0, 7.0, ZO, ZO + 14.0, -0.02, 1.0, lambda i, j: FROST if (i + j) % 2 else FROST_B, 'dirt') + kit.tiles_floor(-2.6, -1.1, ZO, ZO + 7.0, 0.0, 0.5, lambda i, j: FL[(i * 2 + j) % 3], 'stone')
    Q += _house(-4.2, ZO + 7.5, 1.6, 2.2, 3.0) + _house(1.6, ZO + 8.5, 1.7, 2.1, 3.0) + _tree(-1.3, ZO + 9.0, 1.4) + _tree(-6.8, ZO + 6.0, 1.5) + _tree(3.9, ZO + 6.4, 1.3) + _tree(-0.2, ZO + 11.5, 1.6)
    for k in range(9): x = -8.4 + 1.8 * k; Q += [] if -3.0 < x < -0.6 else box(x, x + 1.7, 0, 0.55 + 0.06 * (k % 3), ZO + 4.6, ZO + 4.95, ST[k % 5], top=SNOW, mat='stone')
    # the side of the lane seen in the reverse angle (camera outside, looking at the house): the ground runs on past both corners
    Q += kit.tiles_floor(-9.0, -XW, ZF, ZO, -0.02, 1.0, lambda i, j: FROST if (i + j) % 2 else FROST_B, 'dirt') + kit.tiles_floor(XW, 7.0, ZF, ZO, -0.02, 1.0, lambda i, j: FROST_B, 'dirt')
    Q += box(-XW - 0.3, XW + 0.3, HT, HT + 0.16, ZO - 0.05, ZO + 0.38, ROOF, top=SNOW, mat='wood')                                            # snowy eaves
    for k in range(12): x = -2.9 + k * 0.52; l = 0.10 + 0.10 * _hsh(k, 3); Q += hd.limb((x, HT, ZO + 0.34), (x, HT - l, ZO + 0.34), 0.022, 0.003, (222, 240, 252), n=5, m=1)
    Q += kit.sky_dome((0, 0, 3.0), 30.0, [(0.0, (222, 236, 248)), (0.10, (200, 222, 244)), (0.3, (166, 200, 236)), (0.65, (134, 176, 226)), (1.0, (118, 162, 218))], 18, 4.0)
    for k in range(7):
        x = -15 + 5.0 * k; h = 5.0 + 2.6 * _hsh(k, 7); z = 24.0; Q.append(q([(x - 3.6, -1, z), (x + 3.6, -1, z), (x + 0.3, h, z), (x - 0.3, h, z)], (168, 190, 220), emit=True))
        Q.append(q([(x - 1.1, h * 0.68, z - 0.1), (x + 1.1, h * 0.68, z - 0.1), (x + 0.3, h, z - 0.1), (x - 0.3, h, z - 0.1)], (236, 244, 252), emit=True))
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = _room() + _window() + _furniture() + _outside()
    return list(_ST)
def door_leaf(k, jolt=0.0):
    """the thin plank door, hinged at its left edge in the outer part of the reveal; k = 0 shut .. 1 wide open into the room; jolt = metres it shakes in its frame"""
    x0, x1, h = DOOR; w = x1 - x0 - 0.02; R = hd.Ry(1.52 * k); o = np.array([x0 + 0.01, 0, DOOR_Z + jolt]); Q = []
    def b(xa, xb, ya, yb, za, zb, c, m='wood'): return kit.retag(hd.bx(o + R @ np.array([(xa + xb) / 2, (ya + yb) / 2, (za + zb) / 2]), R, ((xb - xa) / 2, (yb - ya) / 2, (zb - za) / 2), c), {}, m)
    for i in range(5): Q += b(w * i / 5 + 0.004, w * (i + 1) / 5 - 0.004, 0.015, h - 0.01, -0.02, 0.02, DOOR_A if i % 2 else DOOR_B)
    for y in (0.32, 1.68): Q += b(0.02, w - 0.05, y - 0.05, y + 0.05, -0.036, 0.036, BEAM_L)
    Q += b(w - 0.12, w - 0.075, 0.95, 1.05, -0.05, 0.05, IRON, 'metal') + b(w - 0.13, w - 0.065, 0.97, 1.03, -0.085, -0.05, (150, 164, 186), 'metal'); return Q
KNOB = np.array([DOOR[1] - 0.01 - 0.0975, 1.0, DOOR_Z - 0.085])
def dynamic(t, door=0.0, jolt=0.0):
    Q = door_leaf(door, jolt); xm = (WIN[0] + WIN[1]) / 2
    for k in range(16):                                                                                                                         # dust drifting in the window light
        u = (t * 0.05 + fx.hsh(k, 5)) % 1.0; s_ = 0.006; p = (xm + 0.25 * math.sin(k * 2.1) + 0.7 * u, 1.9 - 1.5 * u, ZB - 0.25 - 1.9 * u); Q += box(p[0] - s_, p[0] + s_, p[1] - s_, p[1] + s_, p[2] - s_, p[2] + s_, (226, 240, 255), emit=True)
    for k in range(18):                                                                                                                         # a few snowflakes in the lane
        u = (t * 0.10 + fx.hsh(k, 11)) % 1.0; s_ = 0.014; p = (-5.0 + 7.5 * fx.hsh(k, 12) + 0.2 * math.sin(t + k), 3.4 - 3.4 * u, ZO + 0.8 + 3.5 * fx.hsh(k, 13)); Q += box(p[0] - s_, p[0] + s_, p[1] - s_, p[1] + s_, p[2] - s_, p[2] + s_, (244, 250, 255), emit=True)
    return Q
def lights(t, door=0.0):
    g = 0.28; L = [((-0.67, 1.75, ZB - 0.45), (206, 228, 255), 1.5), ((0.2, 2.2, -1.2), (206, 224, 250), 1.15), ((1.6, 1.9, 0.4), (196, 216, 246), 0.75), ((-1.85, 1.6, ZB - 0.2), (214, 232, 255), 0.35 + 0.9 * door),
                   ((-1.6, 2.4, ZO + 1.9), (236, 242, 250), 1.5), ((-1.0, 4.0, ZO + 5.2), (240, 244, 252), 2.4)]
    return [(p, c, k * g) for p, c, k in L]
DECALS = []
CAMS = {'9x16': dict(hook=shot((0.0, 1.45, -2.4), (0.0, 1.15, 1.6), 56), door=shot((-1.35, 1.45, 0.05), (-1.42, 1.25, 2.6), 54), bed=shot((0.7, 1.5, -1.6), (1.0, 1.2, 2.4), 52), outside=shot((-1.5, 1.45, ZO + 2.6), (-1.35, 1.25, ZO), 52)),
        '16x9': dict(wide=shot((0.0, 1.8, -4.0), (0.0, 1.2, 2.0), 78))}
