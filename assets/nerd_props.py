"""THEORYCRAFTER PROPS (Insert Disc 2, 18 Dec 2026; skill_tree_phd): the knight's tiny pixel glasses, a glowing chalk stick, a chunky
calculator, his iron heater shield, a pebble, ridiculous rainbow buff aura rings, the floating equation board, and the tiny LVL 1 skeleton
(Skeleton Steve's rig scaled down, holding a pebble, can sneeze).
    from assets.nerd_props import glasses, chalk, calculator, iron_shield, pebble, aura_rings, equation_board, mini_skeleton
    glasses(P)                         # after knight_q(P) (needs P['_head'], P['_RH']); thick black frames + a glint, eyes stay visible
    chalk(grip, dir, glow=1.0)          # 9 cm glowing chalk, tip at grip + dir * 0.07
    calculator(c, R)                    # c = centre, R = rotation (local y = long side, z = screen normal)
    iron_shield(c, R, s=1.0)            # heater shield, local z = face normal, y = up
    pebble(c, r=0.05)
    aura_rings(c, t, k=1.0)             # c = the hero's base; 4 rotating rainbow rings + sparkles
    equation_board(c, R, t, n_strokes)  # floating glowing pane (local z = facing), strokes appear one by one; returns (faces, text corners)
    mini_skeleton(base, yaw, t, s=0.56, hand=None, sneeze=0.0, pebble_in_hand=True)  -> (faces, pebble world point, head world point)"""
import math
import numpy as np
from nightkit import hd
from nightkit.engine import quad
from nightkit.textures import tag

PI = math.pi
def _q(pts, col, emit=False, mat=None):
    f = quad([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit); f['wind'] = None; f['mat'] = None if emit else mat; return f
def _box(c, R, half, col, emit=False, mat=None, top=None):
    c = np.asarray(c, float); hx, hy, hz = half
    P = [c + R @ np.array(p) for p in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz))]
    F = [((0, 3, 2, 1), col), ((4, 5, 6, 7), col), ((0, 4, 7, 3), col), ((1, 2, 6, 5), col), ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), hd.shade(col, 0.7))]
    return [_q([P[i] for i in f], cc, emit, mat) for f, cc in F]

# ---------------- glasses ----------------
def glasses(P, k=1.84 / 1.78):
    """thick black square frames on the series knight's face (eyes visible inside), a bridge, temples to the ears, a white glint"""
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float)
    Z = hd._ZF.get((round(k, 3), 0.0)) or next(iter(hd._ZF.values()))
    ze = Z['eyeR'] + 0.016; Q = []; blk = (14, 14, 20)
    def L(x, y, z): return hc + RH @ np.array([x, y, z])
    w, h, th = 0.025 * k, 0.019 * k, 0.0075 * k
    for sd in (1, -1):
        cx = sd * 0.034 * k; cy = 0.012 * k; z = ze - 0.002 * abs(sd)
        for (x0, x1, y0, y1) in ((cx - w, cx + w, cy + h - th, cy + h), (cx - w, cx + w, cy - h, cy - h + th), (cx - w, cx - w + th, cy - h, cy + h), (cx + w - th, cx + w, cy - h, cy + h)):
            Q.append(_q([L(x0, y1, z), L(x1, y1, z), L(x1, y0, z), L(x0, y0, z)][::-1], blk))
        Q.append(_q([L(cx + w - th * 2.2, cy + h - th * 1.4, z + 0.001), L(cx + w - th * 1.2, cy + h - th * 1.4, z + 0.001), L(cx + w - th * 1.2, cy + h - th * 2.4, z + 0.001),
                     L(cx + w - th * 2.2, cy + h - th * 2.4, z + 0.001)][::-1], (255, 255, 255), emit=True))                     # glint
        ex = sd * 0.088 * k                                                                                                   # temple arm to the ear
        Q.append(_q([L(sd * (0.034 * k + w), cy + h, z), L(ex, cy + h, -0.005), L(ex, cy + h - th, -0.005), L(sd * (0.034 * k + w), cy + h - th, z)][::(1 if sd < 0 else -1)], blk))
    Q.append(_q([L(-0.009 * k, 0.022 * k, ze + 0.002), L(0.009 * k, 0.022 * k, ze + 0.002), L(0.009 * k, 0.017 * k, ze + 0.002), L(-0.009 * k, 0.017 * k, ze + 0.002)][::-1], blk))
    return Q

# ---------------- hand props ----------------
def chalk(grip, d, glow=1.0):
    g = np.asarray(grip, float); d = hd.nz(np.asarray(d, float)); col = tuple(int(min(255, v * (0.55 + 0.45 * glow))) for v in (200, 250, 255))
    Q = hd.limb(g - d * 0.02, g + d * 0.07, 0.011, 0.01, col, n=6, m=1)
    for f in Q: f['emit'] = True; f['mat'] = None
    tip = g + d * 0.075; s = 0.018 * glow
    Q.append(_q([tip + (0, s, 0), tip + (s, 0, 0), tip + (0, -s, 0), tip + (-s, 0, 0)], (255, 255, 255), emit=True))
    return Q, tip
def calculator(c, R, lcd=(130, 230, 120)):
    """chunky grey calculator: local x = width, y = long side (screen at +y), z = face normal"""
    c = np.asarray(c, float); R = np.asarray(R, float); Q = _box(c, R, (0.05, 0.08, 0.016), (64, 66, 76), mat='metal', top=(80, 82, 92))
    def L(x, y, z): return c + R @ np.array([x, y, z])
    z = 0.0175
    Q.append(_q([L(-0.04, 0.072, z), L(0.04, 0.072, z), L(0.04, 0.036, z), L(-0.04, 0.036, z)][::-1], lcd, emit=True))
    for i in range(3):
        for j in range(4):
            x = -0.03 + 0.03 * i; y = 0.018 - 0.026 * j; col = (230, 120, 60) if (i == 2 and j == 3) else (200, 200, 210)
            Q.append(_q([L(x - 0.01, y + 0.008, z), L(x + 0.01, y + 0.008, z), L(x + 0.01, y - 0.008, z), L(x - 0.01, y - 0.008, z)][::-1], col, emit=(i == 2 and j == 3)))
    return Q
def iron_shield(c, R, s=1.0):
    """heater shield, local z = face normal (front), y = up; 0.62 x 0.76 m"""
    c = np.asarray(c, float); R = np.asarray(R, float)
    o = [(-0.31, 0.36), (0.31, 0.36), (0.3, 0.02), (0.2, -0.22), (0.0, -0.4), (-0.2, -0.22), (-0.3, 0.02)]
    def L(x, y, z): return c + R @ (np.array([x, y, z]) * s)
    Q = []; face = (138, 144, 156); rim = (78, 82, 94); back = (92, 70, 50)
    for k in range(len(o)):
        a, b = o[k], o[(k + 1) % len(o)]
        Q.append(_q([L(a[0], a[1], 0.03), L(b[0], b[1], 0.03), L(b[0], b[1], -0.03), L(a[0], a[1], -0.03)][::-1], rim, mat='metal'))
        Q.append(_q([L(0, 0, 0.034), L(a[0] * 0.86, a[1] * 0.86 - 0.004, 0.034), L(b[0] * 0.86, b[1] * 0.86 - 0.004, 0.034)][::-1], face, mat='metal'))
        Q.append(_q([L(a[0], a[1], 0.03), L(b[0], b[1], 0.03), L(b[0] * 0.86, b[1] * 0.86 - 0.004, 0.034), L(a[0] * 0.86, a[1] * 0.86 - 0.004, 0.034)][::-1], rim, mat='metal'))
        Q.append(_q([L(0, 0, -0.03), L(b[0], b[1], -0.03), L(a[0], a[1], -0.03)][::-1], back, mat='wood'))
    Q += _box(L(0, 0.04, 0.045), R, (0.06 * s, 0.06 * s, 0.015 * s), (214, 184, 92), mat='metal')                        # gold boss
    Q += _box(L(0, 0.04, 0.036), R, (0.02 * s, 0.26 * s, 0.006), (44, 88, 190), mat='cloth') + _box(L(0, 0.12, 0.036), R, (0.2 * s, 0.02 * s, 0.006), (44, 88, 190), mat='cloth')
    return Q
def pebble(c, r=0.05, col=(132, 128, 120)):
    c = np.asarray(c, float); Q = []
    V = [c + np.array(v) * r for v in ((0, 1, 0), (0, -0.8, 0), (1, 0, 0.1), (-0.9, 0.1, 0), (0.1, 0, 1), (0, 0.1, -0.9))]
    for a, b, d in ((0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2), (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5)):
        Q.append(_q([V[a], V[b], V[d]], hd.shade(col, 0.85 + 0.1 * ((a + b + d) % 3)), mat='rock'))
    return Q

# ---------------- buff aura ----------------
AURA = [(255, 80, 220), (80, 240, 255), (255, 220, 70), (120, 255, 120)]
def aura_rings(c, t, k=1.0, top=1.95):
    """four tilted rainbow rings spinning round the hero (base c) + rising sparkles; k = 0..1 grows them in"""
    c = np.asarray(c, float); Q = []
    if k <= 0.01: return Q
    for i, col in enumerate(AURA):
        y = 0.25 + (top - 0.3) * i / 3 + 0.05 * math.sin(t * 3 + i); r = (0.5 + 0.08 * (i % 2)) * (0.6 + 0.4 * k); n = 18; sp = t * (2.6 + 0.7 * i) * (1 if i % 2 else -1)
        tilt = 0.18 * math.sin(t * 1.7 + i * 1.3)
        for j in range(n):
            if (j + i) % 3 == 2: continue                                                 # dashed (reads as spinning)
            a0, a1 = sp + 2 * PI * j / n, sp + 2 * PI * (j + 0.8) / n
            P0 = c + np.array([r * math.cos(a0), y + tilt * r * math.sin(a0), r * math.sin(a0)]); P1 = c + np.array([r * math.cos(a1), y + tilt * r * math.sin(a1), r * math.sin(a1)])
            Q.append(_q([P0 + (0, 0.035, 0), P1 + (0, 0.035, 0), P1 - (0, 0.035, 0), P0 - (0, 0.035, 0)], col, emit=True))
    for j in range(14):                                                                    # sparkles rising
        u = (t * 0.9 + j * 0.137) % 1.0; a = j * 2.4; r = 0.35 + 0.3 * ((j * 0.37) % 1); p = c + np.array([r * math.cos(a), 0.2 + 2.0 * u, r * math.sin(a)]); s = 0.03 * (1 - u)
        Q.append(_q([p + (0, s, 0), p + (s, 0, 0), p + (0, -s, 0), p + (-s, 0, 0)], AURA[j % 4], emit=True))
    return Q

# ---------------- equation board ----------------
def _strokes(seed):
    rng = np.random.default_rng(seed); S = []
    for row in range(5):
        x = -0.4; y = 0.24 - row * 0.12
        while x < 0.36:
            w = rng.uniform(0.04, 0.11); pts = [(x + w * u, y + 0.025 * math.sin(u * 7 + rng.uniform(0, 6)) + rng.uniform(-0.008, 0.008)) for u in np.linspace(0, 1, 5)]
            S.append(pts); x += w + rng.uniform(0.02, 0.05)
    return S
_ST = _strokes(4)
def equation_board(c, R, t, n_strokes, w=0.95, h=0.7, alpha=1.0):
    """a floating glowing pane: navy fill, cyan frame, n_strokes glowing chalk squiggles (5 rows, left to right); returns (faces, corners TL TR BR BL)"""
    c = np.asarray(c, float); R = np.asarray(R, float); Q = []
    def L(x, y, z=0.0): return c + R @ np.array([x, y, z])
    if alpha <= 0.02: return Q, None
    fill = tuple(int(v * alpha) for v in (16, 34, 70)); fr = tuple(int(v * alpha) for v in (110, 236, 255))
    Q.append(_q([L(-w / 2, h / 2, -0.01), L(w / 2, h / 2, -0.01), L(w / 2, -h / 2, -0.01), L(-w / 2, -h / 2, -0.01)][::-1], fill, emit=True))
    b = 0.018
    for (x0, x1, y0, y1) in ((-w / 2, w / 2, h / 2 - b, h / 2), (-w / 2, w / 2, -h / 2, -h / 2 + b), (-w / 2, -w / 2 + b, -h / 2, h / 2), (w / 2 - b, w / 2, -h / 2, h / 2)):
        Q.append(_q([L(x0, y1), L(x1, y1), L(x1, y0), L(x0, y0)][::-1], fr, emit=True))
    n = int(min(len(_ST), n_strokes)); sc = (w / 0.95, h / 0.7)
    for k in range(n):
        pts = _ST[k]; col = (255, 226, 120) if k % 7 == 3 else (190, 245, 255)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            a = L(x0 * sc[0], y0 * sc[1], 0.004); bb = L(x1 * sc[0], y1 * sc[1], 0.004); d = bb - a; up = R @ np.array([0, 1.0, 0]) * 0.008
            Q.append(_q([a + up, bb + up, bb - up, a - up][::-1], col, emit=True))
    corners = [L(-w / 2, h / 2, 0.006), L(w / 2, h / 2, 0.006), L(w / 2, -h / 2, 0.006), L(-w / 2, -h / 2, 0.006)]
    return Q, corners

# ---------------- the tiny LVL 1 skeleton ----------------
def mini_skeleton(base, yaw, t, s=0.56, hand=None, sneeze=0.0, pebble_in_hand=True, poke=0.0, look=0.0):
    """Skeleton Steve's rig at s x size. hand = right-hand target in UNSCALED rig space (None = holds the pebble at the chest);
    sneeze 0..1 (head back then snaps forward at 1), poke 0..1 (right arm jabs forward). Returns (faces, pebble point, head point)"""
    from assets.skeleton_steve import steve_rig, steve
    from final_boss import xform
    base = np.asarray(base, float); R = hd.Ry(yaw)
    sn = math.sin(PI * min(1.0, sneeze / 0.75)) if sneeze < 0.75 else -0.9 * math.sin(PI * min(1.0, (sneeze - 0.75) / 0.25))
    pitch = -0.45 * max(0.0, sn) + 0.55 * max(0.0, -sn); idle = 0.03 * math.sin(t * 2.3)
    rh = base + R @ np.array([0.12, 1.02 + idle, 0.32]) if hand is None else np.asarray(hand, float)
    if poke > 0: rh = rh + R @ np.array([-0.02, 0.06, 0.42]) * math.sin(PI * min(1.0, poke))
    lh = base + R @ np.array([-0.2, 0.86 + idle, 0.12])
    rig = steve_rig(base, yaw, lean=0.05 + 0.12 * max(0.0, -sn), right_hand=rh, left_hand=lh, head_yaw=look, head_pitch=pitch)
    Q = steve(rig, jaw=0.06 + 0.12 * max(0.0, sn) + 0.1 * max(0.0, -sn))
    xform(Q, lambda p: tuple(base + (np.asarray(p, float) - base) * s))
    hp = base + (rh - base) * s + R @ np.array([0.0, -0.01, 0.05])
    head = base + (np.asarray(rig.get('head', base + np.array([0, 1.7, 0])), float) - base) * s if isinstance(rig, dict) and 'head' in rig else base + np.array([0, 1.66 * s, 0])
    if pebble_in_hand: Q += pebble(hp, 0.055)
    return Q, hp, head
