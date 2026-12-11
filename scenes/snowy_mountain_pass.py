"""SNOWY MOUNTAIN PASS - modular set (Insert Disc 2, 11 Dec 2026). Palette: bright ice blue + white snowstorm + brown wood.
A narrow ledge path along a cliff: the rock wall with snow caps on the left, the drop into a misty chasm on the right, a sagging
wooden rope bridge over a second chasm ahead, the path going on beyond it, low-poly ice-blue peaks far away, falling snow
blown sideways. A signpost before the bridge: INVISIBLE WALL AHEAD. Easter egg: in the middle of the bridge the invisible wall
itself flickers now and then (a faint hex grid of light).

World: path floor y = 0, x in [-PW, PW], the camera side is z < 0, the bridge spans z BR0..BR1, the far side goes on to ZD.
    import scenes.snowy_mountain_pass as SP
    SP.static()  SP.dynamic(t, wall=None)  SP.lights(t)  SP.DECALS  SP.CAMS['9x16' | '16x9'][preset]
    SP.SIGN_AT  SP.WALL_Z (where the invisible wall stands)  SP.bridge_y(z) (deck height on the sagging bridge)
Stills: python tools/scene_catalog.py snowy_mountain_pass"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'snowy_mountain_pass'
PALETTE = 'bright ice blue + white snowstorm + brown wood'
PW, BR0, BR1, ZD = 2.0, 9.0, 17.0, 30.0
SNOW = (232, 238, 248); SNOW_B = (206, 218, 238); SNOW_S = (172, 190, 222); ROCK = (96, 110, 138); ROCK_D = (72, 84, 110); ICE = (150, 196, 236)
WOOD = (118, 82, 50); WOOD_D = (88, 60, 36); ROPE = (176, 150, 104)
FOG = (196, 212, 236); FOG_RANGE = (9.0, 125.0); AMBIENT = 0.42
SIGN_AT = np.array([-1.35, 0.0, 8.3]); WALL_Z = 13.0
def bridge_y(z):
    u = float(np.clip((z - BR0) / (BR1 - BR0), 0, 1)); return -0.4 * math.sin(PI * u)
SIGN_C = SIGN_AT + np.array([0.0, 1.55, -0.04])
SIGN_PLATE = kit.plate_z(SIGN_AT[0] - 0.62, SIGN_AT[0] + 0.62, 1.3, 1.82, SIGN_AT[2] - 0.05, -1)

def _rock(c, half, yaw, seed):
    """a chunky rock block with a snow cap"""
    r = np.random.default_rng(seed); Q = kit.obox(c, yaw, half, ROCK if seed % 2 else ROCK_D, top=SNOW, mat='rock')
    cap = (c[0], c[1] + half[1] + 0.05, c[2]); Q += kit.obox(cap, yaw + 0.2, (half[0] * 0.9, 0.08, half[2] * 0.9), SNOW, mat=None)
    return Q
def _peak(c, r, h, n=7):
    """a low-poly mountain: ice-blue cone with a white top third"""
    base = np.asarray(c, float)
    Q = hd.lathe(base, np.eye(3), [(r, 0.0), (r * 0.62, h * 0.4), (r * 0.34, h * 0.66)], n, ICE, cap0=False, cap1=False)
    Q += hd.lathe(base, np.eye(3), [(r * 0.34, h * 0.66), (0.0, h)], n, SNOW, cap0=False, cap1=False)
    return Q
def static():
    Q = []
    snow = lambda i, j: (SNOW, SNOW_B, SNOW)[(i * 3 + j * 5) % 3] if (i * 7 + j * 3) % 11 else SNOW_S
    Q += kit.tiles_floor(-PW, PW, -6.0, BR0, 0.0, 0.8, snow, 'stone')                                     # the ledge path
    Q += kit.tiles_floor(-PW, PW, BR1, ZD, 0.0, 0.8, snow, 'stone')                                       # beyond the bridge
    # the cliff wall on the left: stacked rock blocks with snow caps
    k = 0
    for z in np.arange(-6.0, ZD, 1.6):
        if BR0 - 0.4 < z < BR1 - 1.0: continue
        h = 2.6 + 2.2 * abs(math.sin(z * 0.7)); Q += _rock((-PW - 1.0, h / 2, z + 0.8), (1.0, h / 2, 0.85), 0.1 * math.sin(z), k); k += 1
        Q += _rock((-PW - 1.9, h + 0.9, z + 0.4), (0.9, 1.2, 0.8), 0.2, k); k += 1
    # the drop on the right: the ledge's side face going down, dark blue misty depth
    Q += box(PW, PW + 0.05, -9.0, 0.0, -6.0, BR0, ROCK_D, mat='rock'); Q += box(PW, PW + 0.05, -9.0, 0.0, BR1, ZD, ROCK_D, mat='rock')
    Q += box(PW - 0.02, PW + 0.18, -0.05, 0.08, -6.0, BR0, SNOW)                                           # the snowy lip
    for z0, z1 in ((BR0 - 0.05, BR0), (BR1, BR1 + 0.05)):                                                 # the chasm faces under the bridge
        Q += box(-PW - 3.0, PW + 0.05, -9.0, 0.0, z0, z1, ROCK_D, mat='rock')
    Q += box(-12, 14, -9.0, -8.9, -8, ZD + 10, (120, 140, 176))                                           # the misty bottom
    for i, (x, y, z) in enumerate(((4.5, -3.0, 4.0), (6.0, -5.0, 11.0), (3.5, -2.5, 20.0), (0.0, -4.0, 13.0))):
        Q += hd.decal((x, y, z), (0, 1, 0), (0, 0, 1), 3.5, 2.5, (200, 214, 236), emit=True)              # mist sheets
    # the bridge: sagging plank deck, posts, rope rails
    n = 20
    for i in range(n):
        z0 = BR0 + (BR1 - BR0) * i / n; z1 = z0 + (BR1 - BR0) / n * 0.82; y = bridge_y((z0 + z1) / 2)
        Q += box(-0.8, 0.8, y - 0.06, y, z0, z1, WOOD if i % 2 else WOOD_D, top=(134, 96, 60), mat='wood')
    for sx in (-1, 1):
        for zz in (BR0 - 0.15, BR1 + 0.15):
            Q += box(sx * 0.85 - 0.07, sx * 0.85 + 0.07, 0.0, 1.3, zz - 0.07, zz + 0.07, WOOD_D, mat='wood')
        pts = [(sx * 0.85, 1.05 + bridge_y(z) * 0.9, z) for z in np.linspace(BR0 - 0.15, BR1 + 0.15, 12)]
        for a, b in zip(pts, pts[1:]): Q += kit.retag(hd.limb(a, b, 0.025, 0.025, ROPE, n=4, m=1), {}, 'cloth')
        for z in np.linspace(BR0 + 0.4, BR1 - 0.4, 9):                                                    # vertical hangers
            Q += kit.retag(hd.limb((sx * 0.85, bridge_y(z), z), (sx * 0.85, 1.05 + bridge_y(z) * 0.9, z), 0.012, 0.012, ROPE, n=3, m=1), {}, 'cloth')
    # the signpost: INVISIBLE WALL AHEAD
    Q += box(SIGN_AT[0] - 0.06, SIGN_AT[0] + 0.06, 0.0, 1.95, SIGN_AT[2] - 0.06, SIGN_AT[2] + 0.06, WOOD_D, mat='wood')
    Q += box(SIGN_AT[0] - 0.68, SIGN_AT[0] + 0.68, 1.26, 1.86, SIGN_AT[2] - 0.04, SIGN_AT[2] + 0.02, WOOD, mat='wood')
    Q += box(SIGN_AT[0] - 0.7, SIGN_AT[0] + 0.7, 1.86, 1.94, SIGN_AT[2] - 0.08, SIGN_AT[2] + 0.06, SNOW)        # snow on the board
    # far peaks + a nearer ridge
    for (x, z, r, h) in ((-26, 70, 16, 30), (-8, 88, 22, 40), (14, 76, 18, 34), (34, 64, 14, 24), (-40, 52, 12, 20), (24, 46, 9, 15), (6, 52, 10, 18)):
        Q += _peak((x, -9.0, z), r, h + 9)
    for i, x in enumerate(np.arange(4.0, 26.0, 3.5)):
        Q += _rock((x, -6.0 + 2.0 * abs(math.sin(x)), 34.0 + 3 * math.sin(x * 1.3)), (1.8, 4.0, 1.6), 0.3 * i, 50 + i)
    return Q

def _snowflakes(t, n=150):
    Q = []
    for i in range(n):
        hx = (math.sin(i * 12.9898) * 43758.5453) % 1.0; hz = (math.sin(i * 78.233) * 12345.678) % 1.0; hs = (math.sin(i * 39.425) * 9876.54) % 1.0
        fall = 1.1 + 0.9 * hs; y = 7.5 - ((t * fall + hs * 7.5) % 7.5); drift = 1.6 * (t * 0.6 + hs * 3.0)
        x = -5.0 + ((hx * 10.0 + drift) % 10.0); z = -4.0 + hz * 26.0 + 0.4 * math.sin(t * 1.3 + i)
        s = 0.025 + 0.02 * hs
        Q.append(dict(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (246, 250, 255), emit=True), wind=None))
    return Q
def invisible_wall(t, k=None):
    """the easter egg: a faint hex grid of light across the bridge at WALL_Z; k = brightness 0..1 (None = a flicker now and then)"""
    if k is None: k = max(0.0, math.sin(t * 1.7)) ** 12 + 0.25 * max(0.0, math.sin(t * 5.3)) ** 30
    if k < 0.05: return []
    col = tuple(int(lerp_c) for lerp_c in (180 + 70 * k, 220 + 30 * k, 255))
    Q = []; r = 0.18
    for j in range(7):
        for i in range(-4, 5):
            cx = i * r * 1.5; cy = 0.25 + j * r * 1.73 + (r * 0.87 if i % 2 else 0.0)
            if abs(cx) > 0.8 or cy > 2.2: continue
            if ((i * 5 + j * 3 + int(t * 3)) % 4) and k < 0.9: continue
            for a in range(6):
                a0, a1 = PI / 3 * a, PI / 3 * (a + 1)
                p0 = (cx + r * 0.95 * math.cos(a0), cy + r * 0.95 * math.sin(a0) + bridge_y(WALL_Z), WALL_Z); p1 = (cx + r * 0.95 * math.cos(a1), cy + r * 0.95 * math.sin(a1) + bridge_y(WALL_Z), WALL_Z)
                Q += kit.retag(hd.limb(p0, p1, 0.006, 0.006, col, n=3, m=1), {}, None)
    for f in Q: f['emit'] = True
    return Q
def dynamic(t, wall=None):
    return _snowflakes(t) + invisible_wall(t, wall)
def lights(t):
    return [((-4.0, 9.0, 2.0), (236, 244, 255), 4.0), ((3.0, 7.0, 12.0), (220, 234, 255), 3.2), ((0.0, 5.0, 22.0), (230, 240, 255), 2.4),
            ((2.0, 3.0, -2.0), (255, 248, 236), 1.2)]

DECALS = [Decal(SIGN_PLATE, rows_centered(('INVISIBLE', 'WALL AHEAD'), (160, 64), (250, 236, 200), 2, gap=6), (160, 64), bg=None, border=None, lit=True)]
CAMS = {
    '9x16': dict(hook=shot((0.65, 1.55, 3.6), (-0.6, 1.45, 12.5), 60),
                 sign=shot((0.15, 1.5, 6.4), (-1.35, 1.6, 8.35), 52),
                 bridge=shot((1.5, 2.3, 7.4), (0.0, 0.4, 14.0), 60)),
    '16x9': dict(wide=shot((1.2, 2.3, -1.0), (-0.4, 1.0, 14.0), 76),
                 bridge=shot((3.2, 1.4, 10.2), (0.0, 0.2, 13.5), 72),
                 peaks=shot((0.4, 1.6, 4.0), (3.0, 5.0, 50.0), 74)),
}
