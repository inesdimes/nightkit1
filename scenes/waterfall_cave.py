"""DIM MOSSY SECRET CAVE (behind the waterfall) - modular set (Insert Disc 2, 18 Dec 2026; first used by waterfall_check).
Palette: dim cool slate-green rock, thick MOSS carpets and hanging moss, small glowing teal mushrooms, wet black floor puddles, the
waterfall curtain seen from inside as a bright TURQUOISE light wall at the mouth (+ soft teal light shafts), slow drips.
Props: a folding camp chair (Goblin Bob's post), a lit wooden signpost (the log decal is the episode's), a dull grey pebble.

World: floor y = 0, the mouth (curtain) along z = CZ0, the back wall at z = CZ1, x in [-CX, CX]; the room is lit from the mouth.
    import scenes.waterfall_cave as WC
    WC.static() / WC.dynamic(t) / WC.lights(t) / WC.FOG / WC.FOG_RANGE / WC.AMBIENT / WC.DECALS / WC.CAMS['9x16'][...]
    WC.SIGN_C (signpost centre at the board) / WC.CHAIR_C / WC.PEBBLE_P / WC.BACK_WALL_Z
Stills: python tools/scene_catalog.py waterfall_cave"""
import math
import numpy as np
from scenes import kit
from scenes.kit import box, q, shot, Decal
import scenes.emerald_waterfall as EW

PI = math.pi
NAME = 'waterfall_cave'
PALETTE = 'dim slate-green rock, thick moss, glowing teal mushrooms, wet black puddles, the waterfall as a bright turquoise light wall'
ROCK = (60, 70, 68); ROCK_D = (48, 56, 55); MOSS = (50, 92, 50); MOSS_D = (40, 72, 42); FLOOR = (50, 56, 54); PUDDLE = (20, 34, 40)
WOOD = (150, 104, 62); WOOD_D = (110, 74, 44); SIGN_BG = (224, 196, 140)
FOG = (12, 22, 24); FOG_RANGE = (8.0, 22.0); AMBIENT = 0.22
CX, CZ0, CZ1, CH = 2.8, 0.0, 6.2, 3.2
BACK_WALL_Z = CZ1
SIGN_C = np.array([2.02, 1.3, 4.05]); SIGN_YAW = 0.42                # board centre; faces the room (toward the mouth, a little -x)
CHAIR_C = np.array([1.3, 0.0, 4.9]); CHAIR_YAW = PI + 0.3            # Bob's post at the back right, beside the sign
PEBBLE_P = np.array([-0.55, 0.05, 3.5])

def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def shell():
    """floor + lumpy walls + low ceiling (a box of jittered quads, inward-facing)"""
    Q = []; step = 0.7
    def floor_col(i, j): return MOSS_D if _h(i * 5 + j * 3, 2) > 0.8 else (FLOOR if (i + j) % 2 else (58, 66, 62))
    Q += kit.tiles_floor(-CX, CX, CZ0, CZ1, 0.0, step, floor_col, 'rock')
    def D(a, b, s): return 0.25 * (_h(int(a * 10) * 13 + int(b * 10) * 7, s) - 0.5)
    for x0 in np.arange(-CX, CX, step):                                                        # back wall (the "illusory" one: solid)
        for y0 in np.arange(0, CH, step):
            x1, y1 = x0 + step, min(CH, y0 + step); col = MOSS if _h(x0 * 7 + y0 * 3, 4) > 0.8 else (ROCK if _h(x0 + y0 * 9, 5) > 0.5 else ROCK_D)
            z = CZ1
            Q.append(q([(x0, y0, z + D(x0, y0, 1)), (x1, y0, z + D(x1, y0, 1)), (x1, y1, z + D(x1, y1, 1)), (x0, y1, z + D(x0, y1, 1))], col, mat='rock'))
    for sx in (-1, 1):                                                                         # side walls
        for z0 in np.arange(CZ0, CZ1, step):
            for y0 in np.arange(0, CH, step):
                z1, y1 = z0 + step, min(CH, y0 + step); x = sx * CX
                col = MOSS if _h(z0 * 7 + y0 * 3 + sx, 6) > 0.8 else (ROCK if _h(z0 + y0 * 9 + sx, 7) > 0.5 else ROCK_D)
                P = [(x + sx * D(z0, y0, 2), y0, z0), (x + sx * D(z1, y0, 2), y0, z1), (x + sx * D(z1, y1, 2), y1, z1), (x + sx * D(z0, y1, 2), y1, z0)]
                Q.append(q(P if sx > 0 else P[::-1], col, mat='rock'))
    for x0 in np.arange(-CX, CX, step):                                                        # ceiling
        for z0 in np.arange(CZ0, CZ1, step):
            Q.append(q([(x0, CH, z0), (x0 + step, CH, z0), (x0 + step, CH, z0 + step), (x0, CH, z0 + step)], ROCK_D if _h(x0 + z0 * 3, 8) > 0.15 else MOSS_D, mat='rock'))
    for x0 in np.arange(-CX, CX, step):                                                        # the mouth wall around the opening (inside face)
        for y0 in np.arange(0, CH, step):
            if -1.0 < x0 + step / 2 < 1.0 and y0 + step / 2 < 2.45: continue
            Q.append(q([(x0, y0, CZ0), (x0 + step, y0, CZ0), (x0 + step, y0 + step, CZ0), (x0, y0 + step, CZ0)][::-1], ROCK_D, mat='rock'))
    return Q
def moss_props():
    Q = []
    for k in range(14):                                                                        # hanging moss strands from the ceiling
        x = -CX + 0.3 + (2 * CX - 0.6) * _h(k, 11); z = CZ0 + 0.5 + (CZ1 - CZ0 - 1) * _h(k, 12); L = 0.4 + 0.7 * _h(k, 13); w = 0.06
        Q.append(q([(x - w, CH, z), (x + w, CH, z), (x + w * 0.3, CH - L, z), (x - w * 0.3, CH - L, z)], MOSS, mat='grass'))
        Q.append(q([(x + w, CH, z), (x - w, CH, z), (x - w * 0.3, CH - L, z), (x + w * 0.3, CH - L, z)], MOSS_D, mat='grass'))
    for k in range(9):                                                                         # moss mounds + boulders on the floor
        x = -CX + 0.4 + (2 * CX - 0.8) * _h(k, 14); z = CZ0 + 1.0 + (CZ1 - CZ0 - 1.4) * _h(k, 15)
        if abs(x - CHAIR_C[0]) < 0.6 and abs(z - CHAIR_C[2]) < 0.6: continue
        if abs(x - PEBBLE_P[0]) < 0.7 and abs(z - PEBBLE_P[2]) < 0.7: continue
        if abs(x) < 1.0 and z < 2.5: continue
        r = 0.2 + 0.25 * _h(k, 16); Q += kit.cyl((x, 0, z), r, 0, r * 0.7, 6, MOSS_D if k % 2 else ROCK, top=MOSS, mat='rock')
    for k in range(6):                                                                         # puddles
        x = -CX + 0.5 + (2 * CX - 1) * _h(k, 17); z = CZ0 + 1 + 4 * _h(k, 18); r = 0.25 + 0.2 * _h(k, 19); n = 8
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            Q.append(q([(x, 0.004, z), (x + r * math.cos(a1), 0.004, z + r * 0.7 * math.sin(a1)), (x + r * math.cos(a0), 0.004, z + r * 0.7 * math.sin(a0))], PUDDLE))
    return Q
def signpost():
    c = SIGN_C; R = np.array([[math.cos(SIGN_YAW), 0, math.sin(SIGN_YAW)], [0, 1, 0], [-math.sin(SIGN_YAW), 0, math.cos(SIGN_YAW)]])
    def L(x, y, z): return c + R @ np.array([x, y, z])
    Q = []
    for sx in (-0.65, 0.65): p = L(sx, -1.3, 0.05); Q += kit.cyl((p[0], 0, p[2]), 0.05, 0, 1.78, 6, WOOD_D, mat='wood')
    Q += kit.obox(L(0, 0, 0.05), SIGN_YAW, (0.8, 0.52, 0.04), WOOD, mat='wood')
    Q += kit.obox(L(0, 0.6, 0.0), SIGN_YAW, (0.16, 0.08, 0.06), (60, 50, 40), mat='metal')             # a little lantern on top
    Q += kit.obox(L(0, 0.6, -0.07), SIGN_YAW, (0.07, 0.05, 0.01), (255, 220, 140), emit=True)
    return Q
def sign_corners():
    c = SIGN_C; R = np.array([[math.cos(SIGN_YAW), 0, math.sin(SIGN_YAW)], [0, 1, 0], [-math.sin(SIGN_YAW), 0, math.cos(SIGN_YAW)]])
    def L(x, y, z): return c + R @ np.array([x, y, z])
    w, h = 0.74, 0.46; return [L(-w, h, -0.002), L(w, h, -0.002), L(w, -h, -0.002), L(-w, -h, -0.002)]       # reader's left = local -x (the board faces local -z)
def mouth_light(t):
    """the waterfall seen from inside: a bright turquoise curtain in the mouth + soft light shafts into the room"""
    Q = EW.curtain(t, -1.0, 1.0, 2.45, 0.0, CZ0 - 0.05, n=10, seed=7, k=1.0)
    for k, (x, w) in enumerate(((-0.55, 0.5), (0.25, 0.6), (0.75, 0.4))):          # light pools on the floor (no volumes in the camera's way)
        z0 = CZ0 + 0.3 + 0.3 * k; Q.append(q([(x - w, 0.005, z0), (x - w * 1.3, 0.005, z0 + 1.6), (x + w * 1.3, 0.005, z0 + 1.6), (x + w, 0.005, z0)], (52, 110, 108), emit=True))
    return Q
def mushrooms(t):
    Q = []
    for k, (x, z) in enumerate(((-2.4, 5.4), (-2.2, 5.7), (2.3, 5.2), (2.5, 1.6), (-2.5, 2.2), (2.4, 4.0))):
        g = 0.8 + 0.2 * math.sin(t * 2 + k); col = tuple(int(v * g) for v in (90, 240, 220))
        Q += kit.cyl((x, 0, z), 0.025, 0, 0.12, 4, (180, 200, 180)) + kit.cyl((x, 0, z), 0.07, 0.12, 0.16, 6, col, top=col, emit=True)
    return Q
_ST = None
def static():
    global _ST
    if _ST is None: _ST = shell() + moss_props() + signpost()
    return list(_ST)
def dynamic(t):
    Q = mouth_light(t) + mushrooms(t)
    for k in range(6):                                                                         # drips (clean, slow)
        ph = (t * 0.7 + k * 0.31) % 1.0; x = -2 + 4 * _h(k, 30); z = 1 + 4.5 * _h(k, 31); y = CH - (CH - 0.05) * ph * ph
        s = 0.018; Q.append(q([(x, y + s * 2, z), (x + s, y, z), (x, y - s, z), (x - s, y, z)], (150, 230, 240), emit=True))
    for k in range(14):                                                                        # damp motes in the shafts
        u = (t * 0.05 + k * 0.13) % 1.0; x = -0.8 + 1.8 * _h(k, 32); y = 0.3 + 1.8 * _h(k, 33) + 0.2 * math.sin(t + k); z = 0.4 + 2.4 * u; s = 0.012
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (150, 240, 230), emit=True))
    return Q
def lights(t):
    return [((0.0, 1.6, CZ0 + 0.4), (110, 230, 230), 3.0), ((0.0, 2.6, 3.0), (120, 170, 160), 0.8), (tuple(SIGN_C + np.array([0, 0.6, -0.4])), (255, 214, 140), 2.0),
            ((-2.3, 0.3, 5.4), (90, 240, 220), 0.6), ((2.4, 0.3, 4.0), (90, 240, 220), 0.6)]
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((-0.6, 1.4, 0.7), (0.8, 1.1, 3.6), 60), sign=shot((0.4, 1.35, 1.6), (1.4, 1.3, 3.2), 54), back=shot((0.0, 1.5, 1.2), (0.0, 1.3, 6.0), 60)),
    '16x9': dict(wide=shot((0.0, 1.8, 0.4), (0.0, 1.2, 5.0), 80)),
}
