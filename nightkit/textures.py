"""Hand-designed pixel textures per material (10 Dec 2026 test) for nightkit/ps1.py render(mats=True).

Every texture is a 32x32 luminance map around 1.0 that multiplies the face's own lit colour, so the palette of every asset
stays exactly as designed; only shapes are added (plank seams, knots, pebbles, weave, rivets...). Drawn pixel by pixel in
code, 4-6 tone steps, tiling. LIB[name] = (map, metres per repeat).
Tag faces with q['mat'] = name (tag()/tag_nearest()); faces without a 'mat' are drawn untextured."""
import math
import numpy as np

N = 32
def _rng(seed): return np.random.default_rng(seed)
def _px(a, x, y, v):
    a[y % N, x % N] = v
def _line(a, x0, y0, x1, y1, v):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        _px(a, int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n)), v)
def _ellipse(a, cx, cy, rx, ry, v, fill=False):
    for y in range(-ry - 1, ry + 2):
        for x in range(-rx - 1, rx + 2):
            d = (x / max(rx, .5)) ** 2 + (y / max(ry, .5)) ** 2
            if (fill and d <= 1.0) or (not fill and .55 <= d <= 1.15): _px(a, cx + x, cy + y, v)

# tone steps (multipliers of the face colour)
D2, D1, M, L1, L2 = .72, .86, 1.0, 1.10, 1.20

def wood():
    """four horizontal planks: dark seams, wavy grain, one knot, nail heads"""
    a = np.full((N, N), M); r = _rng(1)
    for p in range(4):
        y0 = p * 8; a[y0, :] = D2; a[y0 + 1, :] = np.minimum(a[y0 + 1, :], L1 + .02)
        off = r.integers(0, N)
        for g in range(3):
            yy = y0 + 2 + 2 * g; ph = r.random() * 6
            for x in range(N):
                if r.random() < .78: _px(a, x, yy + int(round(.6 * math.sin(x / 5 + ph))), D1 if g != 1 else .92)
        _px(a, off, y0 + 3, .8); _px(a, off + 1, y0 + 3, .8)          # nails at the plank ends
        _px(a, off + 15, y0 + 5, .8)
    _ellipse(a, 22, 12, 3, 1, D2); _px(a, 22, 12, D1)                  # knot
    return a, 0.55
def bark():
    """vertical furrows that wander, light ridges"""
    a = np.full((N, N), M); r = _rng(2)
    for k in range(7):
        x = r.integers(0, N);
        for y in range(N):
            if r.random() < .35: x += r.integers(-1, 2)
            _px(a, x, y, D2); _px(a, x + 1, y, D1)
            if r.random() < .5: _px(a, x + 3, y, L1)
    for k in range(4): _px(a, r.integers(0, N), r.integers(0, N), L2)
    return a, 0.6
def grass():
    """tufts: light 'v' blades with a dark root pixel, dark specks, one clover"""
    a = np.full((N, N), M); r = _rng(3)
    for k in range(26):
        x, y = r.integers(0, N), r.integers(0, N)
        _px(a, x, y, L1); _px(a, x - 1, y - 1, L2 if k % 3 else L1); _px(a, x + 1, y - 1, L1); _px(a, x, y + 1, D1)
    for k in range(30): _px(a, r.integers(0, N), r.integers(0, N), D1)
    for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): _px(a, 9 + dx, 22 + dy, L2)
    _px(a, 10, 24, D2)
    return a, 0.8
def dirt():
    """pebbles: light top, dark shadow pixel under, hairline cracks"""
    a = np.full((N, N), M); r = _rng(4)
    for k in range(16):
        x, y = r.integers(0, N), r.integers(0, N); w = r.integers(1, 3)
        for dx in range(w + 1): _px(a, x + dx, y, L1); _px(a, x + dx, y + 1, D1 if dx else L1)
        _px(a, x + 1, y + 2, D2)
    for k in range(3):
        x, y = r.integers(0, N), r.integers(0, N)
        for s in range(6): x += r.integers(-1, 2); y += 1; _px(a, x, y, D1)
    for k in range(25): _px(a, r.integers(0, N), r.integers(0, N), .93)
    return a, 0.7
def stone():
    """irregular blocks: dark mortar, light top-left edge, shadowed bottom-right edge"""
    a = np.full((N, N), M); r = _rng(5)
    rows = [0, 9, 17, 25]
    for i, y0 in enumerate(rows):
        y1 = rows[i + 1] if i + 1 < len(rows) else N
        xs = sorted(set([0] + list(r.integers(5, N - 4, 2)))) + [N]
        shift = 0 if i % 2 == 0 else 6
        for j in range(len(xs) - 1):
            x0, x1 = xs[j] + shift, xs[j + 1] + shift; tone = M + (r.random() - .5) * .08
            for y in range(y0, y1):
                for x in range(x0, x1): _px(a, x, y, tone)
            for x in range(x0, x1): _px(a, x, y0, D2); _px(a, x, y0 + 1, L1); _px(a, x, y1 - 1, D1)
            for y in range(y0, y1): _px(a, x0, y, D2); _px(a, x0 + 1, y, L1); _px(a, x1 - 1, y, D1)
            _px(a, x0 + 3, y0 + 3, .93)
    return a, 0.6
def rock():
    """natural rock: a few angular cracks, light facet patches, dark pits"""
    a = np.full((N, N), M); r = _rng(6)
    for k in range(5):
        x, y = r.integers(0, N), r.integers(0, N); w, h = r.integers(4, 9), r.integers(3, 6)
        for yy in range(h):
            for xx in range(w - yy): _px(a, x + xx, y + yy, 1.06)
    for k in range(4):
        x, y = r.integers(0, N), r.integers(0, N)
        for s in range(r.integers(5, 10)): x += r.integers(-1, 2); y += r.integers(0, 2); _px(a, x, y, D2)
    for k in range(14): _px(a, r.integers(0, N), r.integers(0, N), D1)
    return a, 0.5
def canvas():
    """coarse weave + a sewn-on patch + a stain"""
    a = np.full((N, N), M)
    for y in range(N):
        for x in range(N): a[y, x] = 1.04 if ((x // 2 + y // 2) % 2) else .97
    for x in range(18, 28): _px(a, x, 4, D1); _px(a, x, 13, D1)
    for y in range(4, 14): _px(a, 18, y, D1); _px(a, 27, y, D1)
    for x in range(19, 27, 2): _px(a, x, 5, L2); _px(a, x, 12, L2)     # stitches
    for y in range(19, 23):
        for x in range(4, 9): _px(a, x, y, .9)
    return a, 0.5
def cloth():
    """fine weave, one seam with stitches"""
    a = np.full((N, N), M)
    for y in range(N):
        for x in range(N): a[y, x] = 1.035 if ((x + y) % 2) else .975
    for y in range(N): _px(a, 16, y, D1); _px(a, 17, y, 1.05)
    for y in range(0, N, 4): _px(a, 15, y, L1); _px(a, 18, y + 2, L1)
    return a, 0.16
def leather():
    """mottled hide, creases, a stitched edge"""
    a = np.full((N, N), M); r = _rng(8)
    for k in range(40): _px(a, r.integers(0, N), r.integers(0, N), .93 if k % 2 else 1.05)
    for k in range(4):
        x, y = r.integers(0, N), r.integers(0, N)
        for s in range(5): _px(a, x + s, y + (s // 2), D1)
    for x in range(0, N, 3): _px(a, x, 2, L2); _px(a, x + 1, 2, L1)
    return a, 0.2
def metal():
    """brushed streaks, two scratches, rivets only where a plate is big enough to reach them"""
    a = np.full((N, N), M); r = _rng(9)
    for y in range(N):
        if r.random() < .45:
            x0 = r.integers(0, N);
            for x in range(x0, x0 + r.integers(6, 18)): _px(a, x, y, 1.05 if y % 3 else .96)
    _line(a, 4, 24, 13, 18, L2); _line(a, 20, 9, 26, 6, L2)
    for (x, y) in ((13, 13), (27, 13), (13, 27), (27, 27)):         # away from texel 0: small faces (UV origin) show no rivets
        _px(a, x, y, L2); _px(a, x + 1, y, L1); _px(a, x, y + 1, D1); _px(a, x + 1, y + 1, D2)
    return a, 0.3
def bone():
    """pale, porous dots, two hairline cracks"""
    a = np.full((N, N), M); r = _rng(10)
    for k in range(18): _px(a, r.integers(0, N), r.integers(0, N), .92)
    x, y = 6, 4
    for s in range(10): x += r.integers(0, 2); y += 1; _px(a, x, y, D1)
    x, y = 24, 18
    for s in range(7): x -= r.integers(0, 2); y += 1; _px(a, x, y, D1)
    for k in range(6): _px(a, r.integers(0, N), r.integers(0, N), 1.06)
    return a, 0.18
def skin():
    """very soft: a few freckles / warts so faces stay clean"""
    a = np.full((N, N), M); r = _rng(11)
    for k in range(7):
        x, y = r.integers(0, N), r.integers(0, N); _px(a, x, y, .93); _px(a, x + 1, y, .96)
    for k in range(10): _px(a, r.integers(0, N), r.integers(0, N), 1.03)
    return a, 0.22
def slime():
    """bubbles with a light rim and a highlight pixel"""
    a = np.full((N, N), M)
    for (cx, cy, rr) in ((8, 8, 3), (22, 6, 2), (16, 20, 4), (4, 26, 2), (27, 24, 2)):
        _ellipse(a, cx, cy, rr, rr, L1); _px(a, cx - rr // 2, cy - rr // 2, L2)
    return a, 0.35
def pine():
    """needle chevrons in rows"""
    a = np.full((N, N), M)
    for y0 in range(0, N, 6):
        for x0 in range(0, N, 6):
            o = 3 if (y0 // 6) % 2 else 0
            for s in range(3): _px(a, x0 + o + s, y0 + s, D1); _px(a, x0 + o + 5 - s, y0 + s, D1)
            _px(a, x0 + o + 2, y0 + 3, L1); _px(a, x0 + o + 3, y0 + 3, L1)
    return a, 0.8
def membrane():
    """bat wing: veins fanning out, light skin between"""
    a = np.full((N, N), 1.03)
    for k in range(4): _line(a, 0, 0, 31, 6 + 8 * k, D1)
    for k in range(10): _px(a, 3 * k + 2, 2 * k + 9, .95)
    return a, 0.3
def fur():
    """short soft strands (16 Dec 2026, Punch + the orangutan plush): small downward flicks, light tips, low contrast"""
    a = np.full((N, N), M); r = _rng(16)
    for k in range(70):
        x, y = int(r.integers(0, N)), int(r.integers(0, N)); ln = int(r.integers(2, 4)); dx = int(r.integers(-1, 2))
        for s in range(ln): _px(a, x + (dx if s == ln - 1 else 0), y + s, .9 if k % 3 else .86)
        _px(a, x, y - 1, 1.07)
    return a, 0.16

LIB = {f.__name__: f() for f in (wood, bark, grass, dirt, stone, rock, canvas, cloth, leather, metal, bone, skin, slime, pine, membrane, fur)}
for k, (m, s) in LIB.items(): LIB[k] = (m.astype(np.float32), s)

# the series knight (dragon_taxes.knight + quest_egg_assets.knight): steel tunic/plates, blue cape, leather straps, skin; hair untextured
KNIGHT_REFS = [((150, 158, 172), 'metal'), ((112, 118, 130), 'metal'), ((178, 186, 200), 'metal'), ((74, 78, 90), 'metal'),
               ((135, 140, 151), 'metal'), ((128, 136, 152), 'metal'), ((28, 61, 137), 'cloth'), ((36, 78, 176), 'cloth'),
               ((44, 88, 190), 'cloth'), ((112, 78, 54), 'leather'), ((70, 50, 36), 'leather'), ((49, 36, 28), 'leather'), ((60, 44, 34), None),
               ((214, 170, 136), 'skin'), ((196, 156, 124), 'skin'), ((214, 185, 126), None), ((214, 184, 92), None), ((187, 184, 188), None)]

def tag(faces, mat):
    for q in faces or (): q['mat'] = mat
    return faces
def tag_nearest(faces, refs, default=None, max_dist=60, force=False):
    """refs: [((r,g,b), mat)]; each face gets the mat of the nearest reference colour (None = untextured).
    Already tagged faces are kept unless force=True (then only faces within max_dist of a reference are re-tagged)."""
    R = np.array([c for c, _ in refs], float); Ms = [m for _, m in refs]
    for q in faces or ():
        if q['emit'] or (q.get('mat') is not None and not force): continue
        d = np.linalg.norm(R - np.asarray(q['col'], float), axis=1); i = int(d.argmin())
        if d[i] <= max_dist: q['mat'] = Ms[i]
        elif not force: q['mat'] = default
    return faces

def sheet(scale=8):
    """preview image of every texture (on a mid-grey) for checking the designs"""
    from PIL import Image, ImageDraw
    ks = list(LIB); W = len(ks) * (N * scale + 10)
    im = Image.new('RGB', (W, N * scale + 30), (20, 20, 24)); d = ImageDraw.Draw(im)
    for i, k in enumerate(ks):
        m = np.clip(LIB[k][0] * 150, 0, 255).astype(np.uint8)
        im.paste(Image.fromarray(m).resize((N * scale, N * scale), Image.NEAREST).convert('RGB'), (i * (N * scale + 10), 0))
        d.text((i * (N * scale + 10) + 4, N * scale + 8), k, fill=(255, 230, 60))
    return im
