"""OBSIDIAN LAVA BRIDGE - modular set (Insert Disc 2, 10 Dec 2026; first used by examples/potion_hoarder.py).
A dark purple-anthracite basalt bridge over a slow glowing orange-red lava river; hexagonal volcanic columns on both sides,
a wide boss platform at the far end framed by two tall columns and a broken arch, two braziers. Warm / dark palette
(the opposite of the cold grey throne rooms). Strong silhouettes, no gravel noise: the read at 180x320 is columns + bridge + lava.

World: +z runs along the bridge (from the near end to the boss), y up, deck top y = 0, lava surface y = LAVA_Y.
    import scenes.obsidian_lava_bridge as LB
    STATIC = LB.static()                    # layer 0 (world-UV textures: stone deck, rock columns)
    LB.lava(t)  LB.embers(t)  LB.braziers(t)   # animated layers (emissive, untextured)
    LB.lights(t)                            # [(pos, colour, intensity)] lava glow from below + brazier fire
    LB.SIGN                                 # the rusty sign plate on the right column: corners for a 2D text warp (sign_corners())
Palette and sizes are module constants; nothing here knows about a story."""
import math
import numpy as np
from nightkit.engine import quad
from nightkit.textures import tag

PI = math.pi
# ---- palette ----
BAS = (62, 44, 76); BAS_D = (40, 30, 54); BAS_L = (84, 62, 98); BAS_E = (104, 76, 110)      # basalt: purple-anthracite
DECK_A = (76, 58, 88); DECK_B = (60, 46, 72); CURB = (50, 38, 64)
LAVA_HOT = (255, 168, 52); LAVA = (246, 92, 26); LAVA_D = (150, 34, 18); CRUST = (70, 22, 16)
RUST = (138, 70, 38); RUST_D = (92, 44, 26); IRON = (58, 46, 46)
FOG = (32, 11, 10)
# ---- layout ----
DECK_HW = 1.9            # half width of the bridge deck
Z0, Z1 = -8.0, 9.4       # bridge deck z range; the boss platform starts at Z1
PLAT_HW, PLAT_Z1 = 3.8, 17.5
LAVA_Y = -3.6
COLS = [(-3.5, -2.0, 6.0), (3.5, -2.0, 5.2), (-3.5, 3.0, 4.4), (-3.4, 8.2, 6.6), (3.3, 13.6, 7.4),
        (-3.9, 13.6, 7.8), (-7.5, 6.0, 9.0), (7.8, 3.0, 8.0), (-8.5, 16.0, 10.0), (8.0, 18.0, 10.5), (9.5, -4.0, 7.0), (-9.0, -6.0, 6.0)]
SIGN_COL = (2.95, 6.6, 5.0)                     # the right column that carries the sign (x, z, top height)
SIGN_C = np.array([2.29, 2.45, 6.14]); SIGN_N = np.array([-0.82, 0.0, -0.57]); SIGN_W, SIGN_H = 2.05, 1.21   # (v2: 2.3 x 1.36 cut the 9:16 frame)

def _n(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def _box(x0, x1, y0, y1, z0, z1, col, emit=False, top=None, side=None):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [((0, 3, 2, 1), side or col), ((4, 5, 6, 7), side or col), ((0, 4, 7, 3), side or col), ((1, 2, 6, 5), side or col),
         ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), col)]
    Q = []
    for f, c in F:
        q = quad([v[i] for i in f], c, emit); q['wind'] = 1; Q.append(q)
    return Q
def _hexcol(x, z, y0, y1, r, col, top_col, seed=0, tilt=(0.0, 0.0)):
    """hexagonal basalt column from y0 to y1 (a faceted prism, alternate faces lighter so the facets read)"""
    rng = np.random.default_rng(seed); a0 = rng.random() * PI
    P0 = [(x + r * math.cos(a0 + k * PI / 3), y0, z + r * math.sin(a0 + k * PI / 3)) for k in range(6)]
    P1 = [(x + tilt[0] + r * 0.93 * math.cos(a0 + k * PI / 3), y1, z + tilt[1] + r * 0.93 * math.sin(a0 + k * PI / 3)) for k in range(6)]
    Q = []
    for k in range(6):
        c = col if k % 2 else tuple(min(255, int(v * 1.18)) for v in col)
        q = quad([P0[k], P1[k], P1[(k + 1) % 6], P0[(k + 1) % 6]], c); q['wind'] = 1; Q.append(q)
        q = quad([P0[(k + 1) % 6], P1[(k + 1) % 6], P1[k], P0[k]], c); q['wind'] = 1; Q.append(q)
    for k in range(1, 5):                                        # top cap (fan), slightly domed
        q = quad([P1[0], P1[k + 1], P1[k]], top_col); q['wind'] = 1; Q.append(q)
    return Q
def static():
    Q = []
    # ---- deck: big slabs (two tones) + curbs + side faces + supports into the lava
    step = 0.95; nx = int(round(2 * DECK_HW / step)); nz = int(round((Z1 - Z0) / step))
    for i in range(nx):
        for j in range(nz):
            x0 = -DECK_HW + i * step; z0 = Z0 + j * step; c = DECK_A if (i + j) % 2 else DECK_B
            if (i * 7 + j * 3) % 11 == 0: c = BAS_D
            q = quad([(x0, 0, z0), (x0, 0, z0 + step), (x0 + step, 0, z0 + step), (x0 + step, 0, z0)], c); q['wind'] = 1; Q.append(q)
    for sx in (-1, 1):
        x = sx * DECK_HW
        Q += _box(min(x, x + sx * 0.28), max(x, x + sx * 0.28), -0.9, 0.22, Z0, Z1, CURB, top=BAS_L)
        for zc in np.arange(Z0 + 1.6, Z1 - 0.5, 3.2):                # merlon-like stubs on the curbs (silhouette rhythm)
            Q += _box(min(x, x + sx * 0.3), max(x, x + sx * 0.3), 0.22, 0.62, zc - 0.32, zc + 0.32, BAS, top=BAS_E)
    Q += _box(-DECK_HW, DECK_HW, -0.9, 0.0, Z0, Z0 + 0.01, BAS_D)
    for zc in (-4.0, 1.5, 7.0):                                        # piers down into the lava, with a wider foot
        Q += _box(-1.3, 1.3, LAVA_Y - 0.4, -0.9, zc - 0.9, zc + 0.9, BAS_D, top=BAS)
        Q += _box(-1.7, 1.7, LAVA_Y - 0.4, LAVA_Y + 0.5, zc - 1.2, zc + 1.2, BAS, top=BAS_L)
    # ---- the boss platform: wider, two steps up, darker slabs
    for i in range(8):
        for j in range(8):
            x0 = -PLAT_HW + i * (2 * PLAT_HW / 8); z0 = Z1 + j * ((PLAT_Z1 - Z1) / 8); dx = 2 * PLAT_HW / 8; dz = (PLAT_Z1 - Z1) / 8
            c = DECK_B if (i + j) % 2 else BAS
            q = quad([(x0, 0, z0), (x0, 0, z0 + dz), (x0 + dx, 0, z0 + dz), (x0 + dx, 0, z0)], c); q['wind'] = 1; Q.append(q)
    Q += _box(-PLAT_HW, PLAT_HW, LAVA_Y - 0.3, 0.0, Z1 - 0.01, Z1 + 0.0, BAS_D)
    for sx in (-1, 1):
        Q += _box(sx * PLAT_HW, sx * (PLAT_HW + 0.01), LAVA_Y - 0.3, 0.0, Z1, PLAT_Z1, BAS_D)
    Q += _box(-PLAT_HW, PLAT_HW, 0.0, 0.35, PLAT_Z1 - 1.6, PLAT_Z1, BAS, top=BAS_L)                    # dais step
    # ---- the framing gate: two tall columns + a broken lintel
    for sx in (-1, 1):
        Q += _hexcol(sx * 3.0, PLAT_Z1 - 0.9, 0.0, 8.5, 0.62, BAS, BAS_E, seed=40 + sx)
    Q += _box(-3.3, 1.2, 8.1, 8.9, PLAT_Z1 - 1.3, PLAT_Z1 - 0.5, BAS_D, top=BAS_L)
    Q += _box(1.6, 3.3, 7.7, 8.5, PLAT_Z1 - 1.3, PLAT_Z1 - 0.5, BAS_D, top=BAS_L)                       # the broken end, dropped a little
    # ---- volcanic columns out of the lava (strong silhouettes)
    for k, (x, z, h) in enumerate(COLS):
        Q += _hexcol(x, z, LAVA_Y - 0.3, h, 0.55 + 0.12 * (k % 3), BAS_D if k % 2 else BAS, BAS_E, seed=k, tilt=(0.08 * (k % 3 - 1), 0.0))
    x, z, h = SIGN_COL
    Q += _hexcol(x, z, LAVA_Y - 0.3, h, 0.72, BAS, BAS_E, seed=77)
    # ---- far cavern wall (beyond the fog it is only a darker band)
    for i in range(-6, 7):
        x0 = i * 6.0; hh = 16 + 5 * math.sin(i * 1.7)
        q = quad([(x0, LAVA_Y - 1, 42), (x0, hh, 42), (x0 + 6, hh + 2 * math.cos(i), 42), (x0 + 6, LAVA_Y - 1, 42)], BAS_D); q['wind'] = None; Q.append(q)
    Q = tag(Q, 'rock')
    for q in Q:                                                          # the walkable slabs read as cut stone
        if abs(q['n'][1]) > 0.9 and abs(q['c'][1]) < 0.01: q['mat'] = 'stone'
    Q += sign_plate()
    return Q
def sign_corners(inset=0.0):
    """world corners of the sign's face (TL, TR, BR, BL as seen from the bridge)"""
    n = _n(SIGN_N); up = np.array([0, 1.0, 0]); r = _n(np.cross(n, up))      # r = the reader's right
    c = SIGN_C + n * 0.06; hw = SIGN_W / 2 - inset; hh = SIGN_H / 2 - inset
    return [c - r * hw + up * hh, c + r * hw + up * hh, c + r * hw - up * hh, c - r * hw - up * hh]
def sign_plate():
    """rusty iron plate bolted to the right column (the text is a 2D warp on top: see examples/potion_hoarder.py sign_overlay)"""
    n = _n(SIGN_N); up = np.array([0, 1.0, 0]); r = _n(np.cross(up, n)); Q = []
    def pl(c, hw, hh, d, col, mat):
        v = [c - r * hw - up * hh, c + r * hw - up * hh, c + r * hw + up * hh, c - r * hw + up * hh]
        F = []
        q = quad([tuple(p + n * d) for p in v][::-1], col); q['wind'] = None; q['mat'] = mat; F.append(q)
        for k in range(4):
            a, b = v[k], v[(k + 1) % 4]
            q = quad([tuple(a), tuple(a + n * d), tuple(b + n * d), tuple(b)][::-1], RUST_D); q['wind'] = None; q['mat'] = mat; F.append(q)
        return F
    Q += pl(SIGN_C, SIGN_W / 2 + 0.06, SIGN_H / 2 + 0.06, 0.04, RUST_D, 'metal')
    Q += pl(SIGN_C, SIGN_W / 2, SIGN_H / 2, 0.06, RUST, 'metal')
    for sx in (-1, 1):                                                     # two iron brackets into the column
        for sy in (-1, 1):
            c = SIGN_C + r * sx * (SIGN_W / 2 - 0.1) + up * sy * (SIGN_H / 2 - 0.1) + n * 0.07
            Q += [dict(q, mat='metal') for q in _box(c[0] - 0.045, c[0] + 0.045, c[1] - 0.045, c[1] + 0.045, c[2] - 0.045, c[2] + 0.045, IRON)]
    return Q

# ======================= animated layers =======================
_LG = None
def _lava_grid():
    global _LG
    if _LG is None:
        cells = []; s = 1.6
        for x0 in np.arange(-26, 26, s):
            for z0 in np.arange(-16, 44, s):
                q = quad([(x0, LAVA_Y, z0), (x0, LAVA_Y, z0 + s), (x0 + s, LAVA_Y, z0 + s), (x0 + s, LAVA_Y, z0)], LAVA, True); q['wind'] = None
                cells.append(q)
        _LG = cells
    return _LG
def _lerpc(a, b, u): u = min(1.0, max(0.0, u)); return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))
def lava(t, flow=0.45):
    """slow flowing lava (river runs along -x): a moving crust pattern; hot veins pulse"""
    out = []
    for q in _lava_grid():
        x, _, z = q['c']; xx = x + t * flow
        v = 0.5 + 0.28 * math.sin(xx * 0.55 + z * 0.21) + 0.22 * math.sin(xx * 0.23 - z * 0.47 + 1.3) + 0.12 * math.sin(xx * 1.3 + z * 0.9 + t * 0.8)
        if v > 0.78: c = _lerpc(LAVA, LAVA_HOT, (v - 0.78) / 0.22)
        elif v > 0.45: c = _lerpc(LAVA_D, LAVA, (v - 0.45) / 0.33)
        else: c = _lerpc(CRUST, LAVA_D, v / 0.45)
        out.append(dict(q, col=c))
    return out
EMBERS = [(-2.6, 2.0, 0.0), (2.4, 4.6, 1.3), (-2.9, 9.5, 2.1), (3.1, 10.8, 3.0), (-1.0, 15.5, 0.7)]   # (x, z, phase s)
def embers(t, period=4.2):
    """4-5 big sparks rising out of the lava past the deck, fading as they climb"""
    Q = []
    for k, (x, z, ph) in enumerate(EMBERS):
        u = ((t + ph) % period) / period; y = LAVA_Y + 0.5 + u * 10.5
        xx = x + 0.35 * math.sin(u * 7 + k); zz = z + 0.25 * math.cos(u * 5 + k)
        s = 0.09 * (1 - 0.5 * u); c = _lerpc(LAVA_HOT, (120, 30, 18), u * 1.1)
        for a in range(2):                                                   # two crossed diamonds = a fat spark from any side
            d = np.array([math.cos(a * PI / 2), 0, math.sin(a * PI / 2)]) * s
            q = quad([tuple(np.array([xx, y - s * 1.4, zz])), tuple(np.array([xx, y, zz]) + d), tuple(np.array([xx, y + s * 1.4, zz])),
                      tuple(np.array([xx, y, zz]) - d)], c, True); q['wind'] = None; Q.append(q)
    return Q
BRAZIERS = [(-2.6, PLAT_Z1 - 2.6), (2.6, PLAT_Z1 - 2.6)]
def braziers(t):
    Q = []
    for k, (x, z) in enumerate(BRAZIERS):
        Q += [dict(q, mat='metal') for q in _box(x - 0.12, x + 0.12, 0, 1.0, z - 0.12, z + 0.12, IRON)]
        Q += [dict(q, mat='metal') for q in _box(x - 0.38, x + 0.38, 1.0, 1.3, z - 0.38, z + 0.38, IRON, top=(30, 22, 22))]
        for j in range(4):                                                    # flames: flickering emissive tongues
            a = j * PI / 2 + 0.4 * k; h = 0.55 + 0.25 * math.sin(t * 9 + j * 2.1 + k) ** 2
            bx, bz = x + 0.16 * math.cos(a), z + 0.16 * math.sin(a); c = LAVA_HOT if j % 2 else (255, 214, 90)
            d = np.array([-math.sin(a), 0, math.cos(a)]) * 0.14
            q = quad([tuple(np.array([bx, 1.3, bz]) - d), tuple(np.array([bx, 1.3, bz]) + d), (bx + 0.05 * math.sin(t * 7 + j), 1.3 + h, bz)], c, True)
            q['wind'] = None; Q.append(q)
    return Q
def lights(t):
    L = []
    for k, (x, z) in enumerate(((-3.0, 0.0), (3.0, 3.0), (-3.0, 7.5), (3.0, 11.0), (0.0, 15.0), (-3.2, -5.0))):
        L.append(((x, LAVA_Y + 1.6, z), (255, 104, 40), 1.45 + 0.12 * math.sin(t * 1.3 + k)))
    for k, (x, z) in enumerate(BRAZIERS):
        L.append(((x, 2.0, z), (255, 150, 70), 1.2 + 0.18 * math.sin(t * 11 + k * 2)))
    return L
