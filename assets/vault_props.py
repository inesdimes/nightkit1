"""BOSS VAULT PROPS (Insert Disc 2, 16 Dec 2026; wrong_class_loot).
    from assets.vault_props import trash_bin, whiteboard, potion, hourglass, inventory_holo, greatsword
    trash_bin(c, yaw, t)             -> (faces, label corners)   dented metal bin, a pink star poking out (until taken: wand_in=False)
    whiteboard(c, yaw)               -> (faces, board corners)   a whiteboard on an A-frame easel (text is a decal)
    potion(c, R=None, s=1.0)         -> faces                    red glass health potion (round flask, cork), c = bottom centre
    hourglass(c, t, s=1.0)           -> faces                    the spinning pixel 'busy' hourglass (emissive, flips every 1.2 s)
    inventory_holo(c, R, t, k, fill) -> faces                    blue holographic inventory grid (6 x 4 cells), k = 0..1 opening
    greatsword(hilt, d, up, t, glow) -> faces                    the massive glowing greatsword (the loot Bob kicks back down)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
BIN = (92, 104, 96); BIN_D = (70, 80, 74); BIN_RIM = (130, 138, 132)
BOARD = (236, 238, 232); FRAME = (150, 152, 158); EASEL = (120, 84, 52)
GLASS = (214, 34, 46); GLASS_L = (255, 130, 130); GLASS_D = (150, 20, 30); CORK = (170, 120, 70)
HG_GOLD = (255, 206, 80); HG_GLASS = (200, 230, 255); HG_SAND = (255, 236, 150)
HOLO = (70, 150, 255); HOLO_L = (170, 220, 255); HOLO_D = (24, 50, 120)
STEEL = (196, 208, 222); STEEL_D = (140, 152, 170); FULLER = (140, 230, 255); GUARD = (230, 180, 70); GRIP = (90, 56, 36); GEM = (60, 200, 255)

def _q(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(map(float, p)) for p in pts], tuple(int(x) for x in col), emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = None if emit else mat; Q.append(f)
def _box(Q, c, half, col, R=None, emit=False, mat=None):
    b = hd.bx(np.asarray(c, float), np.eye(3) if R is None else R, half, col, emit=emit)
    for f in b: f['mat'] = None if emit else mat
    Q += b

def trash_bin(c, yaw, t, wand_in=True):
    c = np.asarray(c, float); R = hd.Ry(yaw); Q = []
    Q += tag(hd.lathe(c, R, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.02), (0.29, 0.68), (0.3, 0.7)], 10, BIN, cap1=False,
                      colfn=lambda i, j: BIN_D if i % 2 else BIN), 'metal')
    Q += tag(hd.lathe(c + R @ np.array([0, 0.68, 0]), R, [(0.3, 0.0), (0.31, 0.03)], 10, BIN_RIM, cap0=False, cap1=False), 'metal')
    _q(Q, [c + R @ np.array([math.cos(a) * 0.27, 0.6, math.sin(a) * 0.27]) for a in np.linspace(0, 2 * PI, 9)[:-1][::-1]], (30, 30, 30))   # dark inside
    for k, (dx, dz, col) in enumerate(((0.08, -0.05, (230, 210, 120)), (-0.1, 0.06, (120, 90, 60)), (0.0, 0.1, (200, 200, 190)))):          # junk
        _box(Q, c + R @ np.array([dx, 0.66, dz]), (0.06, 0.04, 0.05), col, R=R @ hd.Ry(k), mat='canvas')
    if wand_in:                                                                  # a pink star pokes out (the spare "mythic" wands)
        from assets.pink_wizard_wand import wand
        WQ, _ = wand(c + R @ np.array([0.05, 0.58, 0.02]), R @ hd.nz(np.array([0.25, 1.0, 0.1])), t, stick=False, glow=0.7, sparkle=False)
        Q += WQ
    n = R @ np.array([0, 0, 1.0]); up = np.array([0, 1.0, 0.0]); rt = np.cross(n, up); p = c + R @ np.array([0, 0.36, 0.272]) + n * 0.01
    corners = [p - rt * 0.2 + up * 0.09, p + rt * 0.2 + up * 0.09, p + rt * 0.2 - up * 0.09, p - rt * 0.2 - up * 0.09]
    return Q, corners
def whiteboard(c, yaw, w=1.5, h=1.0, y0=0.62):
    """c = floor point under the board centre; the board faces local +z; returns (faces, writing-surface corners TL TR BR BL)"""
    c = np.asarray(c, float); R = hd.Ry(yaw); Q = []
    yc = y0 + h / 2; lean = hd.Rx(-0.08)                                         # leans back a little on the easel
    def B(p): return c + R @ (lean @ (np.asarray(p, float) - np.array([0, y0, 0])) + np.array([0, y0, 0]))
    _q(Q, [B((-w / 2, y0 + h, 0.02)), B((w / 2, y0 + h, 0.02)), B((w / 2, y0, 0.02)), B((-w / 2, y0, 0.02))], BOARD, mat='canvas')
    for a, b in (((-w / 2 - 0.04, y0 + h + 0.04), (w / 2 + 0.04, y0 + h)), ((-w / 2 - 0.04, y0), (w / 2 + 0.04, y0 - 0.04)),
                 ((-w / 2 - 0.04, y0 + h + 0.04), (-w / 2, y0 - 0.04)), ((w / 2, y0 + h + 0.04), (w / 2 + 0.04, y0 - 0.04))):
        x0_, y1_ = a; x1_, y0_ = b
        _box(Q, B(((x0_ + x1_) / 2, (y0_ + y1_) / 2, 0.0)), (abs(x1_ - x0_) / 2, abs(y1_ - y0_) / 2, 0.03), FRAME, R=R @ lean, mat='metal')
    _box(Q, B((0.0, y0 - 0.06, 0.06)), (w / 2 - 0.05, 0.02, 0.05), FRAME, R=R @ lean, mat='metal')          # marker tray
    for k, col in enumerate(((40, 60, 200), (210, 40, 40))): _box(Q, B((-0.3 + 0.12 * k, y0 - 0.03, 0.07)), (0.05, 0.012, 0.012), col, R=R)
    for sx in (-1, 1):                                                           # A-frame easel legs at the sides (never across the writing)
        Q += tag(hd.limb(tuple(c + R @ np.array([sx * (w / 2 + 0.09), 0.0, 0.16])), tuple(B((sx * (w / 2 + 0.065), y0 + h + 0.06, -0.02))), 0.025, 0.02, EASEL, n=5, m=1), 'wood')
    Q += tag(hd.limb(tuple(c + R @ np.array([0, 0.0, -0.45])), tuple(B((0, y0 + h * 0.8, -0.05))), 0.022, 0.02, EASEL, n=5, m=1), 'wood')
    m = 0.05
    corners = [B((w / 2 - m, y0 + h - m, 0.03)), B((-w / 2 + m, y0 + h - m, 0.03)), B((-w / 2 + m, y0 + m, 0.03)), B((w / 2 - m, y0 + m, 0.03))]   # reader's right = local -x (mirrored screen)
    return Q, corners
def potion(c, R=None, s=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float); Q = []
    Q += hd.ellip(c + R @ np.array([0, 0.065 * s, 0]), R, (0.065 * s, 0.065 * s, 0.065 * s), 8, 5, GLASS,
                  colfn=lambda i, j, c_=None: GLASS_L if (i in (1, 2) and j in (1, 2)) else (GLASS_D if i >= 4 else GLASS))
    Q += hd.limb(tuple(c + R @ np.array([0, 0.115 * s, 0])), tuple(c + R @ np.array([0, 0.17 * s, 0])), 0.022 * s, 0.02 * s, GLASS, n=6, m=1)
    Q += hd.limb(tuple(c + R @ np.array([0, 0.165 * s, 0])), tuple(c + R @ np.array([0, 0.195 * s, 0])), 0.024 * s, 0.022 * s, CORK, n=6, m=1)
    for f in Q: f['mat'] = None
    return Q
def hourglass(c, t, s=1.0):
    c = np.asarray(c, float); Q = []
    flip = (t % 1.2) / 1.2; a = PI * (min(1.0, flip / 0.25) if flip < 0.25 else 1.0) + PI * int(t / 1.2)     # flips 180 deg in 0.3 s, every 1.2 s
    R = hd.Ry(t * 1.6) @ hd.Rz(a)
    def P(x, y, z): return c + R @ np.array([x * s, y * s, z * s])
    for y in (-0.16, 0.16): _box(Q, P(0, y, 0), (0.11 * s, 0.018 * s, 0.11 * s), HG_GOLD, R=R, emit=True)
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.limb(tuple(P(sx * 0.09, -0.15, sz * 0.09)), tuple(P(sx * 0.09, 0.15, sz * 0.09)), 0.008 * s, 0.008 * s, HG_GOLD, n=4, m=1)
    sand = 1 - ((t % 1.2) / 1.2)
    for k in range(4):                                                            # glass: two pyramids (top + bottom)
        a0, a1 = k * PI / 2, (k + 1) * PI / 2
        e0 = (math.cos(a0) * 0.085, math.sin(a0) * 0.085); e1 = (math.cos(a1) * 0.085, math.sin(a1) * 0.085)
        _q(Q, [P(e0[0], 0.14, e0[1]), P(e1[0], 0.14, e1[1]), P(0, 0.0, 0)], HG_GLASS, emit=True)
        _q(Q, [P(e0[0], -0.14, e0[1]), P(e1[0], -0.14, e1[1]), P(0, 0.0, 0)], HG_GLASS, emit=True)
        ts = 0.03 + 0.08 * sand; bs = 0.03 + 0.08 * (1 - sand)
        _q(Q, [P(e0[0] * ts / 0.085, 0.01 + ts * 1.4, e0[1] * ts / 0.085), P(e1[0] * ts / 0.085, 0.01 + ts * 1.4, e1[1] * ts / 0.085), P(0, 0.012, 0)], HG_SAND, emit=True)
        _q(Q, [P(e0[0] * bs / 0.085, -0.135, e0[1] * bs / 0.085), P(e1[0] * bs / 0.085, -0.135, e1[1] * bs / 0.085), P(0, -0.135 + bs * 1.2, 0)], HG_SAND, emit=True)
    return Q
def inventory_holo(c, R, t, k=1.0, fill=None, cols=6, rows=4, cw=0.13):
    """faces of a blue hologram grid centred at c facing R's +z; fill = {(i, j): rgb} icons in the cells"""
    if k <= 0.02: return []
    c = np.asarray(c, float); R = np.asarray(R, float); Q = []; rt = R @ np.array([1.0, 0, 0]); up = R @ np.array([0, 1.0, 0]); n = R @ np.array([0, 0, 1.0])
    W_, H_ = cols * cw, rows * cw; hk = k ** 0.7
    fl = 0.85 + 0.15 * math.sin(t * 23.0) * math.sin(t * 7.0)
    def P(x, y, z=0.0): return c + rt * x + up * y * hk + n * z
    col_e = tuple(int(v * fl) for v in HOLO_L); col_c = tuple(int(v * fl) for v in HOLO_D)
    for i in range(cols):
        for j in range(rows):
            x0, y0 = -W_ / 2 + i * cw + 0.008, -H_ / 2 + j * cw + 0.008; x1, y1 = x0 + cw - 0.016, y0 + cw - 0.016
            _q(Q, [P(x0, y1), P(x1, y1), P(x1, y0), P(x0, y0)], col_c, emit=True)
            ic = (fill or {}).get((i, j))
            if ic is not None:
                m = 0.025; _q(Q, [P(x0 + m, y1 - m, 0.004), P(x1 - m, y1 - m, 0.004), P(x1 - m, y0 + m, 0.004), P(x0 + m, y0 + m, 0.004)], ic, emit=True)
    e = 0.012
    for (x0, y0), (x1, y1) in (((-W_ / 2, H_ / 2), (W_ / 2, H_ / 2)), ((-W_ / 2, -H_ / 2), (W_ / 2, -H_ / 2))):
        _q(Q, [P(x0 - e, y0 + e, 0.003), P(x1 + e, y1 + e, 0.003), P(x1 + e, y1 - e, 0.003), P(x0 - e, y0 - e, 0.003)], col_e, emit=True)
    for x in (-W_ / 2, W_ / 2):
        _q(Q, [P(x - e, H_ / 2, 0.003), P(x + e, H_ / 2, 0.003), P(x + e, -H_ / 2, 0.003), P(x - e, -H_ / 2, 0.003)], col_e, emit=True)
    sy = -H_ / 2 + H_ * ((t * 0.9) % 1.0)                                           # scanline sweeping up
    _q(Q, [P(-W_ / 2, sy + 0.006, 0.006), P(W_ / 2, sy + 0.006, 0.006), P(W_ / 2, sy - 0.006, 0.006), P(-W_ / 2, sy - 0.006, 0.006)], HOLO_L, emit=True)
    return Q
def greatsword(hilt, d, up, t, glow=1.0, L=1.7):
    """hilt = the crossguard centre, d = blade direction; a broad 1.7 m blade with a glowing cyan fuller, gold guard, gem pommel"""
    h = np.asarray(hilt, float); d = hd.nz(d); up = np.asarray(up, float); side = hd.nz(np.cross(d, up)); fl = hd.nz(np.cross(side, d)); Q = []
    tip = h + d * L; w0, w1 = 0.13, 0.08
    for s_ in (1, -1):                                                            # the two blade halves (front / back faces)
        _q(Q, [h + side * w0 + fl * 0.02 * s_, tip - d * 0.25 + side * w1 + fl * 0.01 * s_, tip, tip - d * 0.25 - side * w1 + fl * 0.01 * s_, h - side * w0 + fl * 0.02 * s_], STEEL if s_ > 0 else STEEL_D, mat='metal')
        g = tuple(int(c * (0.55 + 0.45 * glow * (0.9 + 0.1 * math.sin(t * 8)))) for c in FULLER)
        _q(Q, [h + d * 0.08 + side * 0.03 + fl * 0.024 * s_, tip - d * 0.32 + side * 0.02 + fl * 0.014 * s_, tip - d * 0.32 - side * 0.02 + fl * 0.014 * s_, h + d * 0.08 - side * 0.03 + fl * 0.024 * s_], g, emit=True)
    for s_ in (1, -1): _q(Q, [h + side * w0 * s_ + fl * 0.02, tip - d * 0.25 + side * w1 * s_ + fl * 0.01, tip - d * 0.25 + side * w1 * s_ - fl * 0.01, h + side * w0 * s_ - fl * 0.02], STEEL_D, mat='metal')
    _box(Q, h - d * 0.02, (0.3, 0.035, 0.05), GUARD, R=np.column_stack([side, d, fl]), mat='metal')
    Q += tag(hd.limb(tuple(h - d * 0.04), tuple(h - d * 0.34), 0.035, 0.035, GRIP, n=6, m=2), 'leather')
    Q += hd.ellip(h - d * 0.38, np.eye(3), (0.05, 0.05, 0.05), 6, 4, GEM); Q[-1]['emit'] = True
    for f in Q[-24:]: f['emit'] = True if tuple(f['col']) == GEM else f['emit']
    if glow > 0.2:                                                                # a few glints along the blade
        for k in range(4):
            u = ((t * 0.7 + k * 0.29) % 1.0); p = h + d * (0.2 + 1.2 * u) + fl * 0.03; s = 0.035 * math.sin(PI * u)
            _q(Q, [p - side * s, p + fl * s * 0.2 + d * s * 1.5, p + side * s, p - d * s * 1.5], (230, 250, 255), emit=True)
    return Q
