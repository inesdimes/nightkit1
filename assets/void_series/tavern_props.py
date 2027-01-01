"""TAVERN PROPS of THE UNRENDERED VOID (Insert Disc 2, 1 Jan 2027; void_ep02_alliance): the forbidden map (flat with curled ends, or rolled), its animated
picture, Barnaby's coin sack.
    map_flat(c)  map_roll(c, yaw)            3D parchment; MAP_Q(c) = TL, TR, BR, BL of the picture (read from -z)
    map_tex(t, leak=0..1)                    RGBA picture: kingdom, ERASED half, crimson INVISIBLE WALL, OUT OF BOUNDS; leak = the black pours over the wall
    coin_sack(c, R, k=1)                     a fat sack, tied, with gold spilling out of the top"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, font
from nightkit.textures import tag
PI = math.pi; V = np.array
MW, MD = 0.78, 0.72; PARCH = (222, 192, 138); PARCH_D = (186, 152, 100); GOLD = (250, 206, 70); SACK = (150, 108, 66)
def hsh(i, j=0, k=0): v = math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return v - math.floor(v)
def MAP_Q(c): x, y, z = c; a, b = MW / 2 - 0.01, MD / 2 - 0.03; return [V(p, float) for p in ((x - a, y + 0.012, z + b), (x + a, y + 0.012, z + b), (x + a, y + 0.012, z - b), (x - a, y + 0.012, z - b))]
def map_flat(c):
    c = V(c, float); Q = tag(hd.bx(c + V((0, 0.005, 0)), np.eye(3), (MW / 2, 0.005, MD / 2 - 0.02), PARCH), 'canvas')
    for s in (-1, 1): z = c[2] + s * (MD / 2 - 0.005); Q += tag(hd.limb((c[0] - MW / 2 - 0.006, c[1] + 0.020, z), (c[0] + MW / 2 + 0.006, c[1] + 0.020, z), 0.019, 0.019, PARCH_D, n=8, m=1), 'canvas')
    return Q
def map_roll(c, yaw=0.0):
    R = hd.Ry(yaw); c = V(c, float); e = R @ V((0.30, 0, 0)); Q = tag(hd.limb(tuple(c - e), tuple(c + e), 0.042, 0.042, PARCH, n=10, m=1), 'canvas'); a = R @ V((0.012, 0, 0))
    return Q + tag(hd.limb(tuple(c - a), tuple(c + a), 0.046, 0.046, (170, 40, 44), n=10, m=1), 'cloth') + tag(hd.ellip(c + V((0, 0.046, 0)), np.eye(3), (0.022, 0.010, 0.022), 7, 4, (200, 50, 50)), None)
def coin_sack(c, R=None, k=1.0):
    R = np.eye(3) if R is None else R; c = V(c, float); P = lambda x, y, z: tuple(c + R @ (V((x, y, z), float) * k)); Q = tag(hd.ellip(c, R, (0.135 * k, 0.130 * k, 0.115 * k), 12, 7, SACK), 'canvas') + tag(hd.limb(P(0, 0.09, 0), P(0, 0.17, 0), 0.075 * k, 0.095 * k, SACK, n=10, m=1, cap1=False), 'canvas') + tag(hd.limb(P(0, 0.105, 0), P(0, 0.125, 0), 0.080 * k, 0.080 * k, (206, 164, 84), n=10, m=1), 'cloth')
    for i in range(9): a = 2.4 * i; r = 0.022 * math.sqrt(i); Q += [dict(f, mat=None) for f in hd.ellip(P(r * math.cos(a), 0.168 + 0.018 * (i % 3), r * math.sin(a)), R @ hd.Rx(0.5 * (i % 3) - 0.4) @ hd.Rz(0.3 * i), (0.030 * k, 0.009 * k, 0.030 * k), 8, 3, GOLD if i % 2 else (230, 176, 50))]
    for f in hd.bx(P(0, -0.01, 0.114), R, (0.030 * k, 0.034 * k, 0.004 * k), GOLD): f['mat'] = None; Q.append(f)
    return Q
TW, TH, S_ = 168, 150, 6
def _tree(d, x, y, s, k): d.polygon([(x * s, (y - 7) * s), ((x - 3.6) * s, (y + 1) * s), ((x + 3.6) * s, (y + 1) * s)], fill=(38, 112 + 14 * k, 58, 255)); d.polygon([(x * s, (y - 10) * s), ((x - 2.6) * s, (y - 4) * s), ((x + 2.6) * s, (y - 4) * s)], fill=(62, 146 + 12 * k, 74, 255)); d.rectangle([(x - 0.6) * s, (y + 1) * s, (x + 0.6) * s, (y + 3) * s], fill=(96, 62, 40, 255))
WALL_Y = 52                                                      # the crimson line, in texels from the far edge
_BASE = None
def _base():
    s = S_; im = Image.new('RGBA', (TW * s, TH * s), (226, 198, 146, 255)); d = ImageDraw.Draw(im); px = lambda x, y, w, h, c: d.rectangle([x * s, y * s, (x + w) * s - 1, (y + h) * s - 1], fill=c + (255,))
    for i in range(260): px(int(TW * hsh(i, 1)), int(TH * hsh(i, 2)), 1 + int(3 * hsh(i, 3)), 1, (212, 182, 128))
    px(0, WALL_Y, TW, TH - WALL_Y, (150, 184, 96))
    for i in range(330): px(int(TW * hsh(i, 4)), WALL_Y + int((TH - WALL_Y) * hsh(i, 5)), 2, 1, (134, 170, 82) if i % 2 else (166, 198, 110))
    P = [(168, 128), (140, 118), (118, 124), (96, 112)]; [d.line([(a * s, b * s), (c * s, e * s)], fill=(214, 178, 116, 255), width=4 * s) for (a, b), (c, e) in zip(P, P[1:])]                 # road, houses, the castle
    for x, y in ((104, 133), (122, 138), (146, 136)): px(x, y, 9, 7, (238, 222, 188)); d.polygon([((x - 1) * s, y * s), ((x + 10) * s, y * s), ((x + 4.5) * s, (y - 6) * s)], fill=(212, 92, 58, 255)); px(x + 3, y + 3, 3, 4, (120, 74, 46))
    px(143, 98, 18, 13, (176, 178, 196)); [px(x, 92, 5, 19, (196, 198, 214)) for x in (141, 158)]; px(150, 103, 4, 8, (74, 60, 70)); px(143, 88, 5, 3, (64, 110, 220))
    for k in range(17): _tree(d, 6 + 9.8 * k, 84 + 3 * (k % 2), s, k % 3)
    return im
def _black(d, poly, s, t, seed): d.polygon([(x * s, y * s) for x, y in poly], fill=(3, 5, 7, 255))
def map_tex(t, leak=0.0):
    global _BASE
    if _BASE is None: _BASE = _base()
    s = S_; im = _BASE.copy(); m = Image.new('L', im.size, 0); dm = ImageDraw.Draw(m); st = math.floor(t * 8)
    edge = [(x, WALL_Y - 2) for x in range(0, TW + 1, 4)]; dm.rectangle([0, 0, TW * s, (WALL_Y - 2) * s], fill=255)
    top = 92; E = [(0, top)] + [(x, top + 5 * hsh(x, st if x % 12 == 0 else 0, 2)) for x in range(4, 80, 6)] + [(86 + 5 * hsh(y, 0, 3) + 2 * hsh(y, st, 4), y) for y in range(100, TH + 1, 6)] + [(84, TH), (0, TH)]; dm.polygon([(x * s, y * s) for x, y in E], fill=255)              # the erased half of the kingdom
    for i, (x, w) in enumerate(((7, 11), (30, 7), (92, 6), (118, 8), (60, 5))):                                                                             # black tongues that pour over the wall and run down to it
        n = leak * (1.25 - 0.13 * i); y1 = WALL_Y - 2 + (top + 4 - WALL_Y) * min(1.0, max(0.0, n)) * (1.0 if i in (0, 1, 4) else 0.62)
        if n <= 0.02: continue
        for y in range(WALL_Y - 2, int(y1)): k = 1.0 if y < y1 - 5 else 0.55; ww = w * k * (1.15 - 0.25 * hsh(y // 3, i, st % 3)); xx = x + w / 2 + 1.5 * math.sin(0.35 * y + i); dm.rectangle([(xx - ww / 2) * s, y * s, (xx + ww / 2) * s, (y + 1) * s], fill=255)
    a = np.asarray(m)[..., None] / 255.0; g = Image.new('RGBA', im.size, (3, 5, 7, 255)); dg = ImageDraw.Draw(g)
    for k in range(0, TW + 1, 12): o = 2 * math.sin(0.9 * t + k); dg.line([(k * s, 0), ((k + o) * s, TH * s)], fill=(34, 138, 90, 255) if k % 36 else (110, 240, 170, 255), width=3)
    for k in range(4, TH + 1, 12): dg.line([(0, k * s), (TW * s, (k + 1.5 * math.sin(1.1 * t + k)) * s)], fill=(30, 122, 80, 255) if k % 36 != 4 else (96, 220, 154, 255), width=3)
    im = Image.fromarray((np.asarray(im) * (1 - a) + np.asarray(g) * a).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im); pl = 0.5 + 0.5 * math.sin(7 * t)
    for k in range(0, TW, 7): d.rectangle([(k + 1) * s, (WALL_Y - 2.6) * s, (k + 5) * s, (WALL_Y + 1.0) * s], fill=(70, 4, 12, 255)); d.rectangle([(k + 1.5) * s, (WALL_Y - 2) * s, (k + 4.5) * s, (WALL_Y + 0.3) * s], fill=(255, int(48 + 70 * pl), int(44 + 40 * pl), 255))
    def tx(tt, x, y, sc, col, bg=None):
        if bg is not None: d.rectangle([x * s - 12, y * s - 12, x * s + font.width(tt, sc) + 8, y * s + 7 * sc + 10], fill=bg, outline=col + (255,), width=4)
        for ox, oy in ((-4, 0), (4, 0), (0, -4), (0, 4), (4, 4)): font.text(d, tt, int(x * s + ox), int(y * s + oy), (0, 0, 0, 255), sc, None)
        font.text(d, tt, int(x * s), int(y * s), col + (255,), sc, None)
    tx('OUT OF BOUNDS', 8, 20, 9, (226, 255, 240)); tx('INVISIBLE WALL', 6, 60, 9, (255, 92, 84), (40, 6, 12, 255)); tx('ERASED', 20, 118, 9, (120, 255, 178)); return im
