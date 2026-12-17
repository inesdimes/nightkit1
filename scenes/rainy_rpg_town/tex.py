"""Pixel-art luminance textures for OAKHAVEN (scenes/rainy_rpg_town, 16 Dec 2026), same idea as nightkit/textures.py:
32x32 maps around 1.0 that multiply a face's own colour, drawn pixel by pixel, tiling. LIB entries = (map, metres per repeat).
The nightkit library is merged in (wood, bark, grass, dirt, stone, rock, canvas, cloth, leather, metal, bone, skin, ...)."""
import math
import numpy as np
from nightkit import textures as NT
from nightkit.textures import N, _px, _line, _ellipse, D2, D1, M, L1, L2

def _rng(s): return np.random.default_rng(s)

def cobble():
    """rounded cobbles in offset rows: dark joint ring, light crown pixel, a shadow under each stone"""
    a = np.full((N, N), .80); r = _rng(101)
    rows = 6; h = N // rows + (1 if N % rows else 0)
    for j in range(rows + 1):
        y0 = j * N // rows; off = (j % 2) * 3
        x = -off
        while x < N:
            w = int(r.integers(4, 7)); tone = M + (r.random() - .5) * .12
            for yy in range(1, N // rows - 1):
                for xx in range(1, w - 1):
                    _px(a, x + xx, y0 + yy, tone)
            for xx in range(1, w - 1): _px(a, x + xx, y0 + 1, tone + .07)                 # light top edge
            _px(a, x + 2, y0 + 2, L2)                                                     # wet crown highlight
            for xx in range(1, w - 1): _px(a, x + xx, y0 + N // rows - 2, tone - .1)     # shadowed bottom edge
            x += w
    return a, 0.85

def flag():
    """large worn flagstones with thin joints and a few cracks"""
    a = np.full((N, N), M); r = _rng(102)
    for y0, y1 in ((0, 11), (11, 22), (22, 32)):
        xs = [0, int(r.integers(9, 14)), int(r.integers(18, 24)), N]; sh = int(r.integers(0, 8))
        for x0, x1 in zip(xs[:-1], xs[1:]):
            tone = M + (r.random() - .5) * .1
            for y in range(y0, y1):
                for x in range(x0, x1): _px(a, x + sh, y, tone)
            for x in range(x0, x1): _px(a, x + sh, y0, D2)
            for y in range(y0, y1): _px(a, x0 + sh, y, D2)
    for k in range(3):
        x, y = int(r.integers(0, N)), int(r.integers(0, N))
        for s in range(5): x += int(r.integers(-1, 2)); y += 1; _px(a, x, y, D1)
    return a, 2.2

def brick():
    """dressed stone courses (walls, gate towers, the mage tower)"""
    a = np.full((N, N), M); r = _rng(103)
    for j in range(4):
        y0 = j * 8; off = 0 if j % 2 == 0 else 5
        for i in range(-1, 4):
            x0 = i * 10 + off; tone = M + (r.random() - .5) * .14
            for y in range(y0 + 1, y0 + 8):
                for x in range(x0 + 1, x0 + 10): _px(a, x, y, tone)
            for x in range(x0, x0 + 10): _px(a, x, y0, D2); _px(a, x, y0 + 1, tone + .06)
            for y in range(y0, y0 + 8): _px(a, x0, y, D2)
            if r.random() < .5: _px(a, x0 + int(r.integers(2, 8)), y0 + int(r.integers(2, 6)), D1)
    return a, 1.3

def plaster():
    """lime plaster: soft blotches, a few hairline cracks, low contrast"""
    rr = _rng(104); a = np.full((N, N), M)
    for k in range(9):
        cx, cy = int(rr.integers(0, N)), int(rr.integers(0, N)); rad = int(rr.integers(2, 5)); v = 1 + (rr.random() - .5) * .1
        _ellipse(a, cx, cy, rad, max(1, rad - 1), v, fill=True)
    for k in range(2):
        x, y = int(rr.integers(0, N)), int(rr.integers(0, N))
        for s in range(6): x += int(rr.integers(-1, 2)); y += 1; _px(a, x, y, .9)
    for k in range(30): _px(a, int(rr.integers(0, N)), int(rr.integers(0, N)), .96)
    return a, 1.8

def shingle():
    """roof tiles: rows of rounded tile ends, each row shadowed under the one above, a few odd tiles"""
    a = np.full((N, N), M); r = _rng(105)
    for j in range(4):
        y0 = j * 8; off = 0 if j % 2 == 0 else 2
        for i in range(-1, 9):
            x0 = i * 4 + off; tone = M + (r.random() - .5) * .16
            for y in range(y0, y0 + 8):
                for x in range(x0, x0 + 4): _px(a, x, y, tone - (0.1 if y == y0 or y == y0 + 1 else 0))
            _px(a, x0, y0 + 7, D1); _px(a, x0 + 3, y0 + 7, D1); _px(a, x0 + 1, y0 + 6, tone + .08)
    return a, 1.1

def gravel():
    """packed path gravel: many small pebbles, darker wet hollows"""
    a = np.full((N, N), M); r = _rng(106)
    for k in range(60):
        x, y = int(r.integers(0, N)), int(r.integers(0, N)); _px(a, x, y, L1 if k % 2 else L2); _px(a, x, y + 1, D1)
    for k in range(5): _ellipse(a, int(r.integers(0, N)), int(r.integers(0, N)), 2, 1, .9, fill=True)
    return a, 0.9

def timber():
    """dark oak beams: long grain along u"""
    a = np.full((N, N), M); r = _rng(107)
    for g in range(9):
        y = int(r.integers(0, N)); ph = r.random() * 6
        for x in range(N):
            if r.random() < .7: _px(a, x, y + int(round(.5 * math.sin(x / 6 + ph))), .88)
    return a, 0.9

def thatch():
    """straw: short slanted strands"""
    a = np.full((N, N), M); r = _rng(108)
    for k in range(90):
        x, y = int(r.integers(0, N)), int(r.integers(0, N))
        for s in range(3): _px(a, x + s, y + s, .86 if k % 2 else 1.1)
    return a, 0.7

LIB = dict(NT.LIB)
for f in (cobble, flag, brick, plaster, shingle, gravel, timber, thatch):
    m, rep = f(); LIB[f.__name__] = (m.astype(np.float32), rep)
NAMES = sorted(LIB)
IDX = {k: i for i, k in enumerate(NAMES)}

GROUND = ('cobble', 'flag', 'gravel', 'grass', 'dirt')
def soften(k, k_ground=None):
    """pull every map towards 1.0 by factor k (look B, Enes 11 Dec: textures x0.45-0.55); ground maps by k_ground"""
    for nm in NAMES:
        kk = k_ground if (k_ground is not None and nm in GROUND) else k
        m, s = LIB[nm]; LIB[nm] = ((1.0 + (m - 1.0) * kk).astype(np.float32), s)

def sheet(path, scale=6):
    from PIL import Image, ImageDraw
    ks = NAMES; w = N * scale + 8; im = Image.new('RGB', (len(ks) * w, N * scale + 20), (20, 20, 24)); d = ImageDraw.Draw(im)
    for i, k in enumerate(ks):
        m = np.clip(LIB[k][0] * 150, 0, 255).astype(np.uint8)
        im.paste(Image.fromarray(np.kron(m, np.ones((scale, scale), np.uint8))).convert('RGB'), (i * w, 0)); d.text((i * w, N * scale + 4), k, fill=(200, 200, 200))
    im.save(path)
