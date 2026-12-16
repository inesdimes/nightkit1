"""PUNCH - TRUE ENDING: shared engine for the 16:9 tribute film (Insert Disc 2, 16 Dec 2026). Master script: examples/punch_true_ending.py.
Built on the Dungeon Night Shift 16:9 engine (examples/dns_common.py: camera paths, Frame3D, soft look B = 480x270 x4 -> 1920x1080, Canvas,
blue PS1 panels, Mix, PART runner) + what a wordless film needs: the poetic PS1 text box (no speaker, slow crawl, soft blips),
full-resolution glows (fireflies, lantern, sun), a cheap low-res bloom, rain streaks with a z-test, sun shafts, centred title cards."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from dns_common import (W, H, S, FW, FH, FPS, PI, sm, seg01, lerp, lerp3, win, nz, hsh, shot, CamPath, Frame3D, final_rgb, Canvas, CW, CH,
                        ps1_panel, wrap, fade, Mix, SR, face_box, near_dist, _hit, WHT, YEL, GOLD, motion)
from nightkit.engine import Renderer
from nightkit import font, hd
from assets.monkey_punch import punch, Track, POSES, pose, alive, walk_legs, gallop, blend
from assets.keepsake_prop import plush
from assets import ps1_fireflies as FF

SLUG = 'punch_true_ending'
RENDERS = os.path.abspath(os.path.join(ROOT, '..', 'renders', SLUG))
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
DUR = 235.0; N = int(round(DUR * FPS))
ACTS = dict(boot=(0.0, 10.0), a1=(10.0, 50.0), a2=(50.0, 115.0), a3=(115.0, 165.0), a4=(165.0, 182.0), a5=(182.0, 225.0), outro=(225.0, 235.0))

# ======================= the poetic text box =======================
BX0, BX1, BY1 = 0.16, 0.84, 0.88                # 12 % bottom margin (brief QA lock 1)
class PoemBox:
    """blue PS1 window, no speaker name, centred lines typed slowly (CPS), a soft blip every 3rd letter, blinking arrow at the end"""
    CPS = 15.0
    def __init__(self, text, t0, t1):
        font.check(text); self.tx, self.t0, self.t1 = text, t0, t1
        self.lines = wrap(text.upper(), 31); self.n = sum(len(l) for l in self.lines); self.t_done = t0 + 0.35 + self.n / self.CPS
    def box(self):
        h = (30 + 19 * len(self.lines)) / CH; return (BX0, BY1 - h, BX1, BY1)
    def on(self, t): return self.t0 <= t < self.t1
    def blips(self):
        out = []; k = 0
        for li in self.lines:
            for ch in li:
                if ch != ' ' and k % 3 == 0: out.append(self.t0 + 0.35 + k / self.CPS)
                k += 1
        return out
    def draw(self, cv, t):
        if not self.on(t): return
        a = sm(seg01(t, self.t0, self.t0 + 0.3)) * (1 - sm(seg01(t, self.t1 - 0.35, self.t1)))
        x0, x1 = int(CW * BX0), int(CW * BX1); y1 = int(CH * BY1); hfull = 30 + 19 * len(self.lines); yc = y1 - hfull // 2
        hh = max(8, int(hfull * a)); y0 = yc - hh // 2; y1_ = yc + hh // 2
        ps1_panel(cv.d, x0, y0, x1, y1_, alpha=int(150 + 80 * a)); cv.used = True; cv.boxes.append(('poem', (x0 / CW, (y1 - hfull) / CH, x1 / CW, y1 / CH)))
        if a < 0.9: return
        shown = int(max(0.0, t - self.t0 - 0.35) * self.CPS); k = 0
        for i, li in enumerate(self.lines):
            s = li[:max(0, shown - k)]; k += len(li)
            if s:
                x = CW // 2 - font.width(li, 2) // 2; cv.ot(s, x, y0 + 16 + i * 19, WHT, 2, o=1)
        if t >= self.t_done and int(t * 2.5) % 2 == 0:
            ax, ay = x1 - 20, y1_ - 13; cv.d.polygon([(ax, ay), (ax + 8, ay), (ax + 4, ay + 5)], fill=(255, 255, 255, 255))

def card(cv, rows, alpha=1.0, glow=None):
    """centred pixel text rows on the UI canvas: rows = [(text, rgb, scale, y_px)] (y on the 640x360 canvas)"""
    if alpha <= 0.02: return
    for s, col, sc, y in rows:
        c = tuple(int(v * alpha) for v in col)
        x = CW // 2 - font.width(s, sc) // 2; cv.ot(s, x, y, c, sc, o=max(1, sc // 2), outline=tuple(int(v * alpha) for v in (0, 0, 0)))
        cv.boxes.append(('card', (x / CW, y / CH, (x + font.width(s, sc)) / CW, (y + 7 * sc) / CH)))

# ======================= glows, bloom, rain, shafts =======================
_GK = {}
def _gauss(rp):
    rp = max(2, int(rp))
    if rp not in _GK:
        yy, xx = np.mgrid[-3 * rp:3 * rp + 1, -3 * rp:3 * rp + 1]; g = np.exp(-(xx * xx + yy * yy) / (2.0 * rp * rp)) - math.exp(-4.5)
        _GK[rp] = (np.clip(g, 0, None) / (1 - math.exp(-4.5))).astype(np.float32)
    return _GK[rp]
def glow(arr, fr, items, occl=True, maxr=140):
    """items = [(world pos, rgb, radius in metres, strength)] -> soft additive halos at full res (hidden behind nearer geometry)"""
    fpx = fr.vi[7]
    for p, col, rm, k in items:
        if k <= 0.01: continue
        q = fr.proj(p)
        if q is None: continue
        if occl and not fr.depth_ok(p, 1.06): continue
        rp = min(maxr, rm * fpx / max(0.05, q[2]) * S)
        if rp < 1.5: continue
        g = _gauss(rp); h = g.shape[0] // 2; cx, cy = int(q[0] * S), int(q[1] * S)
        x0, x1, y0, y1 = cx - h, cx + h + 1, cy - h, cy + h + 1
        gx0, gy0 = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(FW, x1), min(FH, y1)
        if x1 <= x0 or y1 <= y0: continue
        gg = g[gy0:gy0 + (y1 - y0), gx0:gx0 + (x1 - x0)]
        arr[y0:y1, x0:x1] += gg[..., None] * np.asarray(col, np.float32)[None, None, :] * k
    return arr
def bloom(img, thr=200, k=0.55, rad=5):
    """low-res bloom: bright pixels blurred and added back (soft PS1-era glow round lamps, sun, fireflies)"""
    a = np.asarray(img).astype(np.float32); b = np.clip(a - thr, 0, None) * (255.0 / (255 - thr))
    bb = np.asarray(Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(rad))).astype(np.float32)
    return Image.fromarray(np.clip(a + bb * k, 0, 255).astype(np.uint8))
def rain(arr, fr, t, box_, n=420, speed=6.5, length=0.28, col=(176, 192, 228), alpha=110, skip=None, seed=1, wind=0.25):
    """falling rain streaks in a world box (x0, x1, y0, y1, z0, z1): drawn at full res, hidden behind nearer geometry"""
    x0, x1, y0, y1, z0, z1 = box_; hgt = y1 - y0
    lay = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); used = False
    for i in range(n):
        u = ((hsh(i, seed) + t * speed / hgt) % 1.0)
        x = x0 + (x1 - x0) * hsh(i, seed + 1); z = z0 + (z1 - z0) * hsh(i, seed + 2); y = y1 - hgt * u
        p0 = np.array([x, y, z]); p1 = p0 + np.array([wind * length, length, 0.0])
        if skip is not None and skip(p0): continue
        a = fr.proj(p0); b = fr.proj(p1)
        if a is None or b is None: continue
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if not (0 <= mx < W and 0 <= my < H): continue
        if fr.zb[int(my), int(mx)] > (1.0 / ((a[2] + b[2]) / 2)) * 1.02: continue
        near = max(0.25, min(1.0, 3.0 / max(0.3, a[2])))
        d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=col + (int(alpha * near),), width=max(1, int(2 * near))); used = True
    if not used: return arr
    L = np.asarray(lay).astype(np.float32); al = L[..., 3:4] / 255.0
    return arr * (1 - al) + L[..., :3] * al
def shafts(arr, fr, sun_world, k=0.18, col=(255, 222, 160), n=7, t=0.0):
    """soft sun shafts radiating from the (projected) sun position, additive, blurred at low res"""
    q = fr.proj(sun_world)
    if q is None: return arr
    sx, sy = q[0], q[1]; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for i in range(n):
        a = -PI / 2 + (i - n / 2) * 0.22 + 0.05 * math.sin(t * 0.3 + i); w = 0.05 + 0.03 * hsh(i, 9); L = 900
        p1 = (sx + L * math.cos(a - w), sy - L * math.sin(a - w) * -1); p2 = (sx + L * math.cos(a + w), sy - L * math.sin(a + w) * -1)
        d.polygon([(sx, sy), p1, p2], fill=int(60 + 50 * hsh(i, 4)))
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255.0
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((FW, FH), Image.BILINEAR)).astype(np.float32) / 255.0
    return arr + m[..., None] * np.asarray(col, np.float32) * k
def vignette(arr, k=0.35, col=(0, 0, 0)):
    yy, xx = np.ogrid[0:FH, 0:FW]; r = ((xx - FW / 2) / (FW / 2)) ** 2 + ((yy - FH / 2) / (FH / 2)) ** 2
    m = np.clip((r - 0.35) / 1.3, 0, 1)[..., None] * k
    return arr * (1 - m) + np.asarray(col, np.float32) * m

# ======================= characters =======================
def punch_faces(P, plush_mode=None, plush_free=None, t=0.0, scale=1.0, palette=None, plush_scale=0.85):
    """Punch (+ his plush): attached (P['plush']) or free = dict(c=..., R=..., sit=bool, arms=None)"""
    Q, info = punch(P, scale=scale, palette=palette)
    px = info['plush']
    if px is not None:
        c, R, arms = px; PQ, pi = plush(c, R, arms, t=t, scale=plush_scale * scale, sit=P.get('plush') in ('hug', 'chin')); Q = Q + PQ; info['plush_head'] = pi['head']
    elif plush_free is not None:
        PQ, pi = plush(plush_free['c'], plush_free['R'], plush_free.get('arms'), t=t, scale=plush_scale * scale, sit=plush_free.get('sit', False))
        Q = Q + PQ; info['plush_head'] = pi['head']
    return Q, info
def plush_world(info_at, mode_a, mode_b, u):
    """blend two plush transforms (c, R): positions lerp, rotation by orthonormalised lerp"""
    (ca, Ra), (cb, Rb) = mode_a, mode_b; c = ca + (cb - ca) * u; R = Ra + (Rb - Ra) * u
    U, _, Vt = np.linalg.svd(R); return c, U @ Vt
FRIENDS = [dict(fur=(176, 132, 92), fur_d=(130, 96, 66), fur_l=(220, 190, 150), face=(240, 176, 160), face_l=(250, 198, 182), ear=(220, 146, 136), hand=(126, 92, 76)),
           dict(fur=(128, 96, 76), fur_d=(96, 70, 54), fur_l=(184, 154, 120), face=(232, 160, 146), face_l=(244, 184, 168), ear=(208, 130, 122), hand=(100, 72, 62)),
           dict(fur=(190, 150, 104), fur_d=(146, 110, 76), fur_l=(232, 204, 160), face=(244, 182, 166), face_l=(252, 204, 188), ear=(226, 152, 140), hand=(134, 98, 80))]

# ======================= frame helpers =======================
def render_set(sh, layers, lights, fog_col, fog_rng, ambient, shake=(0, 0)):
    RND = Renderer(W, H, fog=tuple(int(c) for c in fog_col)); return Frame3D(RND, sh, layers, lights, fog=fog_rng, ambient=ambient, shake=shake)
def to_full(fr, bloom_k=0.5, thr=205):
    img = bloom(fr.img, thr, bloom_k) if bloom_k > 0 else fr.img
    return final_rgb(img)
def grade(arr, mul=(1.0, 1.0, 1.0), add=(0, 0, 0), sat=1.0):
    a = arr * np.asarray(mul, np.float32) + np.asarray(add, np.float32)
    if sat != 1.0: g = a.mean(2, keepdims=True); a = g + (a - g) * sat
    return a

# ======================= movement helpers =======================
def _ease(u, e):
    u = max(0.0, min(1.0, u))
    if e == 'io': return u * u * (3 - 2 * u)
    if e == 'i': return u * u
    if e == 'o': return 1 - (1 - u) * (1 - u)
    return u
class Mover:
    """keys = [(t, (x, y, z), ease)] ease of the segment that ENDS at this key: 'io' | 'i' | 'o' | 'l'; dist(t) = path length so far"""
    def __init__(self, keys):
        self.k = [(t, np.asarray(p, float), (e[0] if e else 'io')) for t, p, *e in keys]
        ts = np.linspace(self.k[0][0], self.k[-1][0], 600); ps = np.array([self.pos(x) for x in ts])
        self._ts = ts; self._d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(ps, axis=0), axis=1))])
    def pos(self, t):
        if t <= self.k[0][0]: return self.k[0][1].copy()
        for (ta, pa, _), (tb, pb, e) in zip(self.k, self.k[1:]):
            if t < tb: return pa + (pb - pa) * _ease((t - ta) / (tb - ta), e)
        return self.k[-1][1].copy()
    def vel(self, t, h=0.05): return (self.pos(t + h) - self.pos(t - h)) / (2 * h)
    def dist(self, t): return float(np.interp(t, self._ts, self._d))
def keyed(keys, t, ease='io'):
    """scalar keys [(t, v)] -> smooth value"""
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t < tb: return va + (vb - va) * _ease((t - ta) / (tb - ta), ease)
    return keys[-1][1]
def yaw_keyed(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if t < tb: d = (vb - va + PI) % (2 * PI) - PI; return va + d * _ease((t - ta) / (tb - ta), 'io')
    return keys[-1][1]
def to_local(P, world, scale=1.0):
    R0 = hd.Ry(P.get('yaw', 0.0)) @ hd.Rx(P.get('rp', 0.0)) @ hd.Rz(P.get('rr', 0.0))
    return tuple(R0.T @ (np.asarray(world, float) - np.asarray(P.get('base', (0, 0, 0)), float)) / scale)
def hug_xf(P, scale=1.0):
    """the attached-plush transform for pose P (as punch() computes it)"""
    _, info = punch(dict(P, plush=P.get('plush') or 'hug'), scale=scale); c, R, _ = info['plush']; return c, R
def attach(P, mode, scale=1.0, pscale=0.85):
    """plush transform for an attached mode + the two hand points on it (l, r) as punch() would use them"""
    _, info = punch(dict(P, plush=mode), scale=scale); c, R, _ = info['plush']; Rs = info['Rs']; s = scale
    if mode in ('hug', 'chin'): sides = [c + Rs @ np.array([sx * 0.042, 0.012, 0.042]) * s for sx in (-1, 1)]
    elif mode == 'show': sides = [None, c + R @ np.array([-0.06, -0.045, 0.0]) * s]
    elif mode == 'back': sides = None
    else: sides = [c + R @ np.array([sx * 0.065, 0.0, 0.01]) * s for sx in (-1, 1)]
    return c, R, sides
class PlushTrack:
    """seq = [(t, mode, dur)], mode = 'hug' | 'chin' | 'show' | 'back' | dict(c=, R=, sit=) (lying / sitting free).
    Moving from a free spot to the arms: the hands reach first (30 % of dur), then carry it. Into a free spot: carried, then released (0.35 s).
    apply(P, t) -> (P with hand targets set and plush=None, plush_free dict)"""
    def __init__(self, seq): self.s = seq
    def _xf(self, P, m):
        if isinstance(m, dict): R = m['R']; c = np.asarray(m['c'], float); return c, R, [c + R @ np.array([sx * 0.065, 0.0, 0.012]) for sx in (-1, 1)], m.get('sit', True)
        c, R, sides = attach(P, m); return c, R, sides, m in ('hug', 'chin')
    def apply(self, P, t):
        i = 0
        for j, (tk, m, d) in enumerate(self.s):
            if tk <= t: i = j
        tk, m, d = self.s[i]; pm = self.s[i - 1][1] if i > 0 else m
        u = seg01(t, tk, tk + d) if i > 0 else 1.0
        held_now = not isinstance(m, dict); held_prev = not isinstance(pm, dict)
        cA, RA, sA, sitA = self._xf(P, pm); cB, RB, sB, sitB = self._xf(P, m)
        if held_now and not held_prev: um = sm(seg01(u, 0.3, 1.0)); hw = sm(seg01(u, 0.0, 0.3))
        elif held_prev and not held_now: um = sm(u); hw = 1.0 - sm(seg01(t, tk + d, tk + d + 0.35))
        else: um = sm(u); hw = 1.0 if held_now else 0.0
        c = cA + (cB - cA) * um; U, _, Vt = np.linalg.svd(RA + (RB - RA) * um); R = U @ Vt
        P = dict(P); P['plush'] = None
        if m == 'back' and pm == 'back': P['plush'] = 'back'; return P, None
        if hw > 0:
            sd = sB if (sB is not None and um >= 1.0) else [c + R @ np.array([sx * 0.065, 0.0, 0.012]) for sx in (-1, 1)]
            if um >= 1.0 and sB is not None: sd = sB
            for side, k in (('l', 0), ('r', 1)):
                if sd[k] is None: continue
                own = np.asarray(P.get('base', (0, 0, 0)), float)
                tw = to_local(P, sd[k]); oh = P.get(side + 'h', POSES['sit'][side + 'h'])
                P[side + 'h'] = tuple(np.asarray(oh) + (np.asarray(tw) - np.asarray(oh)) * hw)
                if hw > 0.5: P[side + 'e'] = (1.0 if side == 'r' else -1.0, -0.3, -0.2)
        return P, dict(c=c, R=R, sit=(sitB if um > 0.5 else sitA))
