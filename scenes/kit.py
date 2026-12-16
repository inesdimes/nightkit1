"""SCENE KIT - shared building blocks for the modular sets in scenes/ (Insert Disc 2, 10 Dec 2026).
Written with the 5 catalog sets (tavern_inn, dungeon_prison, moonlit_courtyard, item_shop, hud_control_room) so that a new set or an
episode does not re-type boxes, wall tiles, text plates, camera presets and the still renderer every time.

Geometry (metres, y up; every face is a dict from nightkit.engine.quad, 'wind' None = two-sided, 'mat' = texture name or None):
    q(pts, col, emit=False, mat=None)                 one quad
    box(x0, x1, y0, y1, z0, z1, col, top=None, emit=False, mat=None)
    tiles_floor(x0, x1, z0, z1, y, step, colfn, mat)  checker / plank floors (colfn(i, j) -> rgb), faces up
    tiles_ceiling(...)                                same, faces down
    wall_x(x, z0, z1, y0, y1, du, dv, colfn, mat) / wall_z(z, x0, x1, y0, y1, du, dv, colfn, mat)   tiled wall planes
    plate_z / plate_x / plate(c, n, w, h)             TL, TR, BR, BL corners of a text quad (as the reader sees it)
Text: never modelled in 3D (unreadable at 180x320). A set lists DECALS = [Decal(corners, rows, size, bg)]; the renderer warps a
pixel-font texture onto the quad at full resolution with z-buffer occlusion (same method as dns_common.decal / potion_hoarder).
Cameras: shot(cam, tgt, fov) - fov is HORIZONTAL (nightkit.engine.Renderer); 9:16 sets use ~52-60, 16:9 wides ~70-80.
    CAMS = {'9x16': {'hook': shot(...), ...}, '16x9': {'wide': shot(...), ...}}
Stills:  render_still(module, '9x16' | '16x9', preset, t=0.0) -> PIL image 1080x1920 / 1920x1080
         (internal 180x320 / 320x180, nightkit.ps1.render_textured, post.ps1 dither, x6 nearest; exactly the shorts pipeline)."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
if ROOT not in sys.path: sys.path.insert(0, ROOT)
from nightkit.engine import quad, Renderer, Camera
from nightkit import post, font, hd
from nightkit.textures import tag

PI = math.pi
FORMATS = {'9x16': (180, 320, 6), '16x9': (320, 180, 6)}

# ======================= geometry =======================
def q(pts, col, emit=False, mat=None):
    f = quad([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit); f['wind'] = None; f['mat'] = None if emit else mat
    return f
def box(x0, x1, y0, y1, z0, z1, col, top=None, emit=False, mat=None, side=None):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    sc = side or col
    F = [((0, 3, 2, 1), col), ((4, 5, 6, 7), col), ((0, 4, 7, 3), sc), ((1, 2, 6, 5), sc), ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), hd.shade(col, 0.7))]
    return [q([v[i] for i in f], c, emit, mat) for f, c in F]
def obox(c, yaw, half, col, top=None, emit=False, mat=None):
    """box rotated about y: c = centre, half = (hx, hy, hz)"""
    R = hd.Ry(yaw); c = np.asarray(c, float); hx, hy, hz = half
    P = [c + R @ np.array(p) for p in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz))]
    F = [((0, 3, 2, 1), col), ((4, 5, 6, 7), col), ((0, 4, 7, 3), col), ((1, 2, 6, 5), col), ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), hd.shade(col, 0.7))]
    return [q([P[i] for i in f], cc, emit, mat) for f, cc in F]
def _steps(a, b, d): s = list(np.arange(a, b - 1e-6, d)) + [b]; return list(zip(s[:-1], s[1:]))
def tiles_floor(x0, x1, z0, z1, y, step, colfn, mat=None, down=False):
    Q = []
    for i, (a, b) in enumerate(_steps(x0, x1, step)):
        for j, (c, d) in enumerate(_steps(z0, z1, step)):
            P = [(a, y, c), (a, y, d), (b, y, d), (b, y, c)]
            Q.append(q(P[::-1] if down else P, colfn(i, j), mat=mat))
    return Q
def tiles_ceiling(x0, x1, z0, z1, y, step, colfn, mat=None): return tiles_floor(x0, x1, z0, z1, y, step, colfn, mat, down=True)
def wall_x(x, z0, z1, y0, y1, du, dv, colfn, mat=None, skip=None):
    """tiled wall in the plane x = const; skip(z_mid, y_mid) -> True leaves a hole (doors, windows)"""
    Q = []
    for i, (a, b) in enumerate(_steps(z0, z1, du)):
        for j, (c, d) in enumerate(_steps(y0, y1, dv)):
            if skip and skip((a + b) / 2, (c + d) / 2): continue
            Q.append(q([(x, c, a), (x, c, b), (x, d, b), (x, d, a)], colfn(i, j), mat=mat))
    return Q
def wall_z(z, x0, x1, y0, y1, du, dv, colfn, mat=None, skip=None, stagger=0.0):
    """tiled wall in the plane z = const; stagger shifts every other course (brick / stone bond)"""
    Q = []
    for j, (c, d) in enumerate(_steps(y0, y1, dv)):
        off = stagger * du if j % 2 else 0.0; xs = sorted(set([x0, x1] + [x for x in np.arange(x0 - off, x1, du) if x0 < x < x1]))
        for i, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
            if skip and skip((a + b) / 2, (c + d) / 2): continue
            Q.append(q([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], colfn(i, j), mat=mat))
    return Q
def cyl(c, r, y0, y1, n, col, top=None, mat=None, emit=False):
    """upright n-gon prism (posts, chimneys, barrels without bulge)"""
    c = np.asarray(c, float); Q = []
    for k in range(n):
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        p0 = (c[0] + r * math.cos(a0), c[2] + r * math.sin(a0)); p1 = (c[0] + r * math.cos(a1), c[2] + r * math.sin(a1))
        Q.append(q([(p0[0], y0, p0[1]), (p1[0], y0, p1[1]), (p1[0], y1, p1[1]), (p0[0], y1, p0[1])], col, emit, mat))
    if top is not None:
        for k in range(n):
            a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
            Q.append(q([(c[0], y1, c[2]), (c[0] + r * math.cos(a0), y1, c[2] + r * math.sin(a0)), (c[0] + r * math.cos(a1), y1, c[2] + r * math.sin(a1)),
                        (c[0], y1, c[2])], top, emit, mat))
    return Q
def disc(c, r, n, col, normal='z', emit=True):
    """flat filled n-gon facing +-normal axis (moons, lamp glows, button tops)"""
    c = np.asarray(c, float); Q = []
    for k in range(n):
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        if normal == 'z': P = [c, c + (r * math.cos(a0), r * math.sin(a0), 0), c + (r * math.cos(a1), r * math.sin(a1), 0), c]
        elif normal == 'x': P = [c, c + (0, r * math.sin(a0), r * math.cos(a0)), c + (0, r * math.sin(a1), r * math.cos(a1)), c]
        else: P = [c, c + (r * math.cos(a0), 0, r * math.sin(a0)), c + (r * math.cos(a1), 0, r * math.sin(a1)), c]
        Q.append(q(P, col, emit))
    return Q
def terrain(fn, x0, x1, z0, z1, step, colfn, mat=None):
    """height-field ground (16 Dec 2026, punch_true_ending): y = fn(x, z); colfn(i, j, x, z, y) -> rgb"""
    Q = []
    for i, (a, b) in enumerate(_steps(x0, x1, step)):
        for j, (c, d) in enumerate(_steps(z0, z1, step)):
            P = [(a, fn(a, c), c), (a, fn(a, d), d), (b, fn(b, d), d), (b, fn(b, c), c)]
            xm, zm = (a + b) / 2, (c + d) / 2; Q.append(q(P, colfn(i, j, xm, zm, fn(xm, zm)), mat=mat))
    return Q
def sky_dome(centre, R, rings, n=18, drop=4.0):
    """emissive gradient dome: rings = [(elevation 0..1, rgb), ...] from the horizon up (16 Dec 2026)"""
    Q = []; centre = np.asarray(centre, float)
    def P(a, e): el = e * PI / 2 * 0.985; return centre + np.array([R * math.cos(el) * math.sin(a), R * math.sin(el) - drop, R * math.cos(el) * math.cos(a)])
    for (e0, c0), (e1, c1) in zip(rings, rings[1:]):
        for k in range(n):
            a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
            Q.append(q([P(a0, e0), P(a1, e0), P(a1, e1), P(a0, e1)], tuple(int((x + y) / 2) for x, y in zip(c0, c1)), emit=True))
    return Q
def retag(Q, table, default=None):
    """table = {rgb: mat}; faces whose colour is in the table get that mat (sets mix materials inside one layer)"""
    for f in Q:
        if f['emit']: continue
        f['mat'] = table.get(tuple(f['col']), f.get('mat') if f.get('mat') is not None else default)
    return Q

# ======================= text plates =======================
def plate_z(x0, x1, y0, y1, z, facing):
    """text quad on a z wall: facing +1 = read from +z"""
    if facing > 0: return [np.array(p, float) for p in ((x1, y1, z), (x0, y1, z), (x0, y0, z), (x1, y0, z))]
    return [np.array(p, float) for p in ((x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z))]
def plate_x(z0, z1, y0, y1, x, facing):
    """text quad on an x wall: facing +1 = read from +x"""
    if facing > 0: return [np.array(p, float) for p in ((x, y1, z0), (x, y1, z1), (x, y0, z1), (x, y0, z0))]
    return [np.array(p, float) for p in ((x, y1, z1), (x, y1, z0), (x, y0, z0), (x, y0, z1))]
def plate(c, n, w, h, up=(0, 1, 0)):
    """TL, TR, BR, BL of a w x h rectangle centred at c, read from the side n points to"""
    n = hd.nz(np.asarray(n, float)); up = np.asarray(up, float); up = hd.nz(up - n * float(up @ n)); r = hd.nz(np.cross(n, up))   # the reader's right (screen is mirrored vs. a right-handed frame)
    c = np.asarray(c, float); return [c - r * w / 2 + up * h / 2, c + r * w / 2 + up * h / 2, c + r * w / 2 - up * h / 2, c - r * w / 2 - up * h / 2]
class Decal:
    """a text plate: corners (TL, TR, BR, BL), rows = [(text, rgb, scale, y)] on a size=(w, h) pixel texture; bg = plate colour or None"""
    def __init__(self, corners, rows, size, bg=None, border=None, lit=True, image=None):
        """image = an RGBA PIL image (or a function returning one) drawn under the rows (tally marks, icons, screen glow)"""
        self.corners, self.rows, self.size, self.bg, self.border, self.lit, self.image = corners, rows, size, bg, border, lit, image
    def tex(self):
        im = Image.new('RGBA', self.size, (0, 0, 0, 0) if self.bg is None else tuple(self.bg) + (255,)); d = ImageDraw.Draw(im)
        if self.image is not None:
            pic = self.image() if callable(self.image) else self.image; im.alpha_composite(pic.convert('RGBA').resize(self.size, Image.NEAREST))
        if self.border is not None: d.rectangle([0, 0, self.size[0] - 1, self.size[1] - 1], outline=tuple(self.border) + (255,), width=2)
        for s, col, sc, y in self.rows:
            x = (self.size[0] - font.width(s, sc)) // 2
            font.text(d, s, x + max(1, sc // 2), y + max(1, sc // 2), (16, 10, 8, 220), sc, None); font.text(d, s, x, y, tuple(col) + (255,), sc, None)
        return im
def rows_centered(lines, size, col, sc, gap=None, cols=None):
    """lines -> rows list centred vertically in a texture of `size`"""
    gap = sc * 3 if gap is None else gap; h = len(lines) * 7 * sc + (len(lines) - 1) * gap; y = (size[1] - h) // 2
    return [(s, (cols[i] if cols else col), sc, y + i * (7 * sc + gap)) for i, s in enumerate(lines)]

# ======================= cameras + stills =======================
def shot(cam, tgt, fov): return dict(cam=tuple(map(float, cam)), tgt=tuple(map(float, tgt)), fov=float(fov))
def _persp(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u); A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))
def draw_decal(arr, R, vi, zb, low, S, dcl):
    """warp a Decal onto the full-res frame; hidden where the low-res z-buffer has something nearer"""
    W, H = R.W, R.H; pr = [R.project(tuple(map(float, c)), vi) for c in dcl.corners]
    if any(p is None for p in pr): return arr
    cam = np.array(vi[:3]); n = np.cross(dcl.corners[1] - dcl.corners[0], dcl.corners[3] - dcl.corners[0])
    if float(n @ (cam - np.mean(dcl.corners, 0))) <= 0: return arr                                   # seen from behind
    xs = [p[0] for p in pr]; ys = [p[1] for p in pr]
    if max(xs) < 0 or min(xs) > W or max(ys) < 0 or min(ys) > H: return arr
    FW, FH = W * S, H * S; dst = [(p[0] * S, p[1] * S) for p in pr]; tex = dcl.tex(); tw, th = tex.size
    x0 = int(max(0, min(p[0] for p in dst))); x1 = int(min(FW, max(p[0] for p in dst) + 1)); y0 = int(max(0, min(p[1] for p in dst))); y1 = int(min(FH, max(p[1] for p in dst) + 1))
    if x1 - x0 < 4 or y1 - y0 < 4: return arr
    co = _persp([(x - x0, y - y0) for x, y in dst], [(0, 0), (tw, 0), (tw, th), (0, th)])
    wim = np.asarray(tex.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(co), Image.NEAREST)).astype(np.float32)
    iz = max(1.0 / p[2] for p in pr) * 1.05; m = np.kron((zb <= iz).astype(np.float32), np.ones((S, S), np.float32))[y0:y1, x0:x1]
    k = 1.0
    if dcl.lit:
        xa, xb = int(max(0, min(xs))), int(min(W, max(xs) + 1)); ya, yb = int(max(0, min(ys))), int(min(H, max(ys) + 1))
        if xb > xa and yb > ya: k = float(np.clip(low[ya:yb, xa:xb].mean() / 80.0, 0.6, 1.25))
    al = wim[..., 3:4] / 255.0 * m[..., None]
    arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1 - al) + np.clip(wim[..., :3] * k, 0, 255) * al
    return arr
def render_still(mod, aspect, preset, t=0.0, dither=True):
    """one still of a set: mod = the scene module (static, dynamic, lights, FOG, FOG_RANGE, AMBIENT, DECALS, CAMS)"""
    W, H, S = FORMATS[aspect]; sh = mod.CAMS[aspect][preset]
    from nightkit.ps1 import render_textured
    R = Renderer(W, H, fog=mod.FOG); cam = Camera.look(sh['cam'], sh['tgt'])
    layers = [mod.static(), mod.dynamic(t)]
    img, vi, zb = render_textured(R, cam, layers, mod.lights(t), fov=sh['fov'], fog_start=mod.FOG_RANGE[0], fog_end=mod.FOG_RANGE[1],
                                  ambient=mod.AMBIENT, return_z=True, world_uv=(0,))
    low = np.asarray(img).astype(np.float32)
    arr = post.upscale(post.ps1(img) if dither else img, S)
    for d in mod.DECALS: arr = draw_decal(arr, R, vi, zb, low, S, d)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
