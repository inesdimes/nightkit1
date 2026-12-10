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

# ======================= 16:9 additions (10 Dec 2026, Dungeon Night Shift) =======================
# The staff wall: a basalt wall block on the LEFT edge of the boss platform with the hidden staff door (it slides into the wall)
# and a brick niche (where the wall chicken goes). Opt-in: static() is unchanged, scenes that want it add staff_wall() to layer 0.
SW_X0, SW_X1 = -3.95, -3.0                       # wall thickness (front face at x = SW_X1, facing +x = the platform)
SW_Z0, SW_Z1, SW_H = 10.0, 15.6, 4.4
DOOR_Z0, DOOR_Z1, DOOR_H = 11.75, 13.05, 2.45     # the door hole in the front face
NICHE_Z0, NICHE_Z1, NICHE_Y0, NICHE_Y1, NICHE_D = 10.45, 11.07, 0.95, 1.43, 0.42
DOOR_C = np.array([SW_X1, 0.0, (DOOR_Z0 + DOOR_Z1) / 2]); NICHE_C = np.array([SW_X1, (NICHE_Y0 + NICHE_Y1) / 2, (NICHE_Z0 + NICHE_Z1) / 2])
WIDE_COLS = [(-12.5, 4.0, 8.5), (12.0, 8.0, 9.5), (-13.0, 12.0, 11.0), (13.5, 15.0, 8.0), (-11.0, -2.0, 7.0), (11.5, 1.0, 6.5)]
def _rect_x(x, z0, z1, y0, y1, col, facing=1):
    pts = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    if facing > 0: pts = pts[::-1]
    q = quad(pts, col); q['wind'] = None; return q
def _rect_z(z, x0, x1, y0, y1, col):
    q = quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col); q['wind'] = None; return q
def staff_wall():
    """the wall block with the door hole + the niche (layer 0 / world UVs); a blocky silhouette with a broken top"""
    Q = []; x = SW_X1; step = 0.8
    def facecol(i, j): return BAS if (i + j) % 2 else (68, 49, 83)
    rects = [(SW_Z0, NICHE_Z0, 0, SW_H), (NICHE_Z1, DOOR_Z0, 0, SW_H), (DOOR_Z1, SW_Z1, 0, SW_H), (DOOR_Z0, DOOR_Z1, DOOR_H, SW_H),
             (NICHE_Z0, NICHE_Z1, 0, NICHE_Y0), (NICHE_Z0, NICHE_Z1, NICHE_Y1, SW_H)]
    for z0, z1, y0, y1 in rects:
        zs = list(np.arange(z0, z1, step)) + [z1]; ys = list(np.arange(y0, y1, step)) + [y1]
        for i in range(len(zs) - 1):
            for j in range(len(ys) - 1):
                if zs[i + 1] - zs[i] > 1e-4 and ys[j + 1] - ys[j] > 1e-4: Q.append(_rect_x(x, zs[i], zs[i + 1], ys[j], ys[j + 1], facecol(i, j), 1))
    for z0, z1, y0, y1 in ((SW_Z0, DOOR_Z0, 0, SW_H), (DOOR_Z1, SW_Z1, 0, SW_H), (DOOR_Z0, DOOR_Z1, DOOR_H, SW_H)):   # back (with the door hole)
        Q.append(_rect_x(SW_X0, z0, z1, y0, y1, BAS_D, -1))
    Q.append(_rect_z(SW_Z0, SW_X0, SW_X1, 0, SW_H, BAS)); Q.append(_rect_z(SW_Z1, SW_X0, SW_X1, 0, SW_H, BAS))
    for k, z0 in enumerate(np.arange(SW_Z0, SW_Z1 - 0.01, 0.7)):                                 # broken top: uneven blocks
        hh = SW_H + (0.25 if k % 3 == 0 else (0.5 if k % 3 == 1 else 0.0)); z1 = min(SW_Z1, z0 + 0.7)
        q = quad([(SW_X0, hh, z0), (SW_X1, hh, z0), (SW_X1, hh, z1), (SW_X0, hh, z1)], BAS_E); q['wind'] = None; Q.append(q)
        if hh > SW_H: Q.append(_rect_x(SW_X1, z0, z1, SW_H, hh, BAS_L, 1)); Q.append(_rect_x(SW_X0, z0, z1, SW_H, hh, BAS_D, -1))
    # door reveal (the hole's sides + lintel) and the corridor behind it (dark stone, warm back panel = door_glow)
    for z in (DOOR_Z0, DOOR_Z1): Q.append(_rect_z(z, SW_X0 - 0.4, SW_X1, 0, DOOR_H, BAS_D))
    q = quad([(SW_X0 - 0.4, DOOR_H, DOOR_Z0), (SW_X1, DOOR_H, DOOR_Z0), (SW_X1, DOOR_H, DOOR_Z1), (SW_X0 - 0.4, DOOR_H, DOOR_Z1)], BAS_D); q['wind'] = None; Q.append(q)
    q = quad([(SW_X0 - 0.4, 0.0, DOOR_Z0), (SW_X1, 0.0, DOOR_Z0), (SW_X1, 0.0, DOOR_Z1), (SW_X0 - 0.4, 0.0, DOOR_Z1)], DECK_B); q['wind'] = None; Q.append(q)
    # the niche: a box recess
    x1 = SW_X1 - NICHE_D
    Q.append(_rect_x(x1, NICHE_Z0, NICHE_Z1, NICHE_Y0, NICHE_Y1, BAS_D, 1))
    for z in (NICHE_Z0, NICHE_Z1): Q.append(_rect_z(z, x1, SW_X1, NICHE_Y0, NICHE_Y1, CURB))
    for y in (NICHE_Y0, NICHE_Y1):
        q = quad([(x1, y, NICHE_Z0), (SW_X1, y, NICHE_Z0), (SW_X1, y, NICHE_Z1), (x1, y, NICHE_Z1)], CURB); q['wind'] = None; Q.append(q)
    for k, (x_, z_, h_) in enumerate(WIDE_COLS):
        Q += _hexcol(x_, z_, LAVA_Y - 0.3, h_, 0.7 + 0.1 * (k % 2), BAS_D if k % 2 else BAS, BAS_E, seed=90 + k)
    return tag(Q, 'rock')
def secret_door(u):
    """the stone door slab: u = 0 closed (flush, a thin seam) -> 1 open (recessed 0.2 m, then slid into the wall towards -z)"""
    a = min(1.0, u / 0.25); b = max(0.0, (u - 0.25) / 0.75)
    xo = SW_X1 - 0.04 - 0.22 * a; dz = -(DOOR_Z1 - DOOR_Z0) * b
    Q = []
    v = [(xo - 0.22, 0.0, DOOR_Z0 + dz), (xo, 0.0, DOOR_Z0 + dz), (xo, DOOR_H - 0.02, DOOR_Z0 + dz), (xo - 0.22, DOOR_H - 0.02, DOOR_Z0 + dz)]
    import numpy as _np
    def bx(x0, x1, y0, y1, z0, z1, col):
        return _box(x0, x1, y0, y1, z0, z1, col)
    Q += bx(xo - 0.22, xo, 0.0, DOOR_H - 0.02, DOOR_Z0 + 0.02 + dz, DOOR_Z1 - 0.02 + dz, BAS_L)
    for k in range(3):                                                                  # carved rune lines (so it reads as a door when closed)
        Q += bx(xo, xo + 0.01, 0.5 + k * 0.6, 0.56 + k * 0.6, DOOR_Z0 + 0.25 + dz, DOOR_Z1 - 0.25 + dz, BAS_D)
    return tag(Q, 'rock')
def door_glow(k):
    """warm light from the staff corridor: the back panel + the reveal sides glow, a light pool spills onto the platform (k = 0..1)"""
    if k <= 0.01: return []
    def c(base, f=1.0): return tuple(int(v * k * f + 20 * (1 - k)) for v in base)
    x = SW_X0 - 0.38; Q = []
    q = quad([(x, 0.0, DOOR_Z1), (x, DOOR_H, DOOR_Z1), (x, DOOR_H, DOOR_Z0), (x, 0.0, DOOR_Z0)], c((255, 200, 126)), True); Q.append(q)
    for z, sg in ((DOOR_Z0 + 0.01, 1), (DOOR_Z1 - 0.01, -1)):                      # the reveal sides: warm, brighter towards the light
        for i in range(3):
            xa = x + (SW_X1 - x) * i / 3; xb = x + (SW_X1 - x) * (i + 1) / 3
            Q.append(quad([(xa, 0.0, z), (xb, 0.0, z), (xb, DOOR_H - 0.01, z), (xa, DOOR_H - 0.01, z)], c((236, 150, 90), 0.85 - 0.22 * i), True))
    Q.append(quad([(x, DOOR_H - 0.01, DOOR_Z0), (SW_X1, DOOR_H - 0.01, DOOR_Z0), (SW_X1, DOOR_H - 0.01, DOOR_Z1), (x, DOOR_H - 0.01, DOOR_Z1)], c((200, 120, 70), 0.6), True))
    Q.append(quad([(x, 0.006, DOOR_Z0 + 0.01), (x, 0.006, DOOR_Z1 - 0.01), (SW_X1 + 1.1 * k, 0.006, DOOR_Z1 + 0.5 * k), (SW_X1 + 1.1 * k, 0.006, DOOR_Z0 - 0.5 * k)], c((255, 180, 110), 0.55), True))
    for q in Q: q['wind'] = None
    return Q
def door_light(k): return [] if k <= 0.01 else [((SW_X1 + 0.6, 1.4, DOOR_C[2]), (255, 190, 120), 2.2 * k)]
