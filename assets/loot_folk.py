"""LOOT FOLK - the living, talking items nobody picked up (Insert Disc 2, 28 Dec 2026; unpicked_loot_story).
Chunky low-poly items with big readable cartoon faces (white eyes, brows, a mouth that opens while they talk), so a speaker reads at 480x270.
    from assets.loot_folk import gary, aurelius, greg, shield_guy, arrows, boots_pair, Face
    Q = gary(c, R, s=1.0, f=Face(...), paint=0.0, flake=0.0)    # RUSTY DAGGER, stands on its pommel, 0.62 m; paint 0..1 = neon purple coat + glitter
    Q = aurelius(c, R, s, f, t)                                 # SHINY GOLD STAFF, 1.75 m, monocle + moustache, gold sparkles
    Q = greg(c, R, s, f, t)                                     # RED HEALTH POTION, 0.46 m, sloshing glow
    Q = shield_guy(c, R, s, f)   arrows(c, R, s, f)   boots_pair(c, R, s, f)
c = the point the item stands on, R = its world rotation (local +z = the face side, +y = up).
    head(kind, c, R, s) -> (world centre, radius) of the face (QA: no 2D text over it);  name_tag(kind, c, R, s) -> (faces, decal corners)
    Face(open=0..1, look=(x, y), lid=0..1 (1 = shut), brow=-1 sad .. 1 angry, smile=-1..1, wide=1.0)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
V = np.array
IRON = (150, 138, 130); IRON_D = (112, 98, 90); RUST = (176, 92, 50); RUST_D = (124, 62, 36); GRIP = (96, 60, 40); GUARD = (134, 112, 82)
PURPLE = (178, 62, 255); PURPLE_D = (120, 30, 206); PURPLE_L = (226, 140, 255); GLIT = ((255, 236, 140), (150, 250, 255), (255, 170, 240))
GOLD = (255, 204, 70); GOLD_D = (206, 146, 36); GOLD_L = (255, 238, 160); GEM = (90, 210, 255)
WHITE = (250, 248, 240); INK = (22, 16, 22); MOUTH = (74, 20, 28); TONGUE = (214, 90, 90)
WOODC = (158, 106, 60); WOODD = (124, 80, 44); LEATH = (140, 90, 54); LEATHD = (106, 66, 40)

class Face:
    def __init__(self, open=0.0, look=(0.0, 0.0), lid=0.0, brow=0.0, smile=0.0, wide=1.0, tear=0.0):
        self.open, self.look, self.lid, self.brow, self.smile, self.wide, self.tear = open, look, lid, brow, smile, wide, tear

def _lerp(a, b, u): return a + (b - a) * u
def _mix(a, b, u): u = max(0.0, min(1.0, u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))
def _ell(rx, ry, n=10): return [(rx * math.cos(2 * PI * k / n), ry * math.sin(2 * PI * k / n)) for k in range(n)]
def _pd(c, R, pts, col, lift, emit=False):
    """flat polygon in the face plane: pts = (x to the item's own +x, y up); always drawn with the normal towards +z"""
    P = [c + R @ V((x, y, lift)) for x, y in pts]; q = hd.face(P, col, emit=emit)
    if q is None: return []
    q['wind'] = None; q['mat'] = None; return [q]
def face_on(c, R, w, f, eye=1.0):
    """two eyes + brows + a mouth, w = the distance between the eyes; c on the item's surface"""
    Q = []; rx, ry = 0.36 * w * eye, 0.46 * w * eye * f.wide; lx, ly = f.look
    for sd in (-1, 1):
        ex = sd * 0.44 * w; e = c + R @ V((ex, 0.0, 0.0))
        Q += _pd(e, R, _ell(rx * 1.16, ry * 1.14), INK, 0.004)
        Q += _pd(e, R, _ell(rx, ry), WHITE, 0.008)
        px = max(-0.5, min(0.5, lx)) * rx; py = max(-0.5, min(0.5, ly)) * ry
        Q += _pd(e + R @ V((px, py, 0)), R, _ell(rx * 0.5, ry * 0.5, 8), INK, 0.012)
        Q += _pd(e + R @ V((px + rx * 0.16, py + ry * 0.2, 0)), R, _ell(rx * 0.17, ry * 0.16, 6), WHITE, 0.016, True)
        if f.lid > 0.03:                                                                  # an upper lid that comes down
            y0 = ry * 1.16; y1 = y0 - 2.3 * ry * f.lid
            Q += _pd(e, R, [(-rx * 1.2, y1), (rx * 1.2, y1), (rx * 1.2, y0), (-rx * 1.2, y0)], f.skin if hasattr(f, 'skin') else IRON_D, 0.02)
            Q += _pd(e, R, [(-rx * 1.2, y1 - 0.05 * w), (rx * 1.2, y1 - 0.05 * w), (rx * 1.2, y1 + 0.03 * w), (-rx * 1.2, y1 + 0.03 * w)], INK, 0.022)
        inner = -sd; tilt = f.brow * 0.24 * w; by = ry * 1.25 + 0.06 * w * abs(f.brow)
        yi, yo = by - tilt, by + tilt; xi, xo = inner * rx * 1.05, -inner * rx * 1.05; th = 0.13 * w
        Q += _pd(e, R, [(xi, yi), (xo, yo), (xo, yo + th), (xi, yi + th)], INK, 0.024)
        if f.tear > 0.02:
            ty = -ry * (0.9 + 1.6 * f.tear); Q += _pd(e + R @ V((sd * rx * 0.5, ty, 0)), R, [(0, 0.2 * w), (0.09 * w, 0), (0, -0.1 * w), (-0.09 * w, 0)], (130, 210, 255), 0.022, True)
    m = c + R @ V((0.0, -0.86 * w, 0.0)); o = max(0.0, min(1.0, f.open)); mw = 0.34 * w
    if o > 0.06:
        ho = (0.1 + 0.42 * o) * w
        Q += _pd(m, R, _ell(mw * (1.12 - 0.25 * o), ho * 0.62 + 0.04 * w), INK, 0.006); Q += _pd(m, R, _ell(mw * (0.98 - 0.25 * o), ho * 0.55), MOUTH, 0.010)
        if o > 0.35: Q += _pd(m + R @ V((0, -ho * 0.26, 0)), R, _ell(mw * 0.5, ho * 0.2, 8), TONGUE, 0.014)
    else:
        s_ = f.smile * 0.16 * w; xs = (-mw, -mw * 0.4, mw * 0.4, mw); ys = (s_, -s_ * 0.5, -s_ * 0.5, s_); t = 0.075 * w
        for i in range(3): Q += _pd(m, R, [(xs[i], ys[i] - t / 2), (xs[i + 1], ys[i + 1] - t / 2), (xs[i + 1], ys[i + 1] + t / 2), (xs[i], ys[i] + t / 2)], INK, 0.012)
    return Q
def _prism(c, R, prof, half_z, col, edge, mat):
    """a flat blade-like slab from a 2D outline (x, y) with a bevelled rim"""
    n = len(prof); cen = V((np.mean([p[0] for p in prof]), np.mean([p[1] for p in prof]), 0.0)); Q = []; inn = [(cen[0] + (x - cen[0]) * 0.74, cen[1] + (y - cen[1]) * 0.86) for x, y in prof]
    ins = c + R @ cen
    for sz in (1, -1):
        q = hd.face([c + R @ V((x, y, sz * half_z)) for x, y in inn], col, inside=ins)
        if q: q['mat'] = mat; Q.append(q)
        for i in range(n):
            j = (i + 1) % n
            q = hd.face([c + R @ V((*inn[i], sz * half_z)), c + R @ V((*inn[j], sz * half_z)), c + R @ V((*prof[j], 0.0)), c + R @ V((*prof[i], 0.0))], edge if (i + (sz > 0)) % 2 else hd.shade(edge, 0.86), inside=ins)
            if q: q['mat'] = mat; Q.append(q)
    return Q

# ======================= RUSTY DAGGER ("Gary") =======================
G_FACE = V((0.0, 0.36, 0.024))
def gary(c, R=None, s=1.0, f=None, paint=0.0, flake=0.0, t=0.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(); Rs = R * s; Q = []
    base, edge = _mix(IRON_D, PURPLE_D, paint), _mix(RUST, PURPLE, paint)
    blade = [(-0.088, 0.22), (0.088, 0.22), (0.098, 0.42), (0.07, 0.56), (0.0, 0.68), (-0.07, 0.56), (-0.098, 0.42)]
    Q += _prism(c, Rs, blade, 0.022, _mix(IRON, PURPLE, paint), edge, 'metal')
    if paint < 0.6:                                                                   # rust patches (hidden under the paint)
        for x, y, r in ((0.05, 0.5, 0.026), (-0.055, 0.27, 0.022), (0.02, 0.585, 0.018)): Q += [dict(q, mat='metal') for q in _pd(c + Rs @ V((x, y, 0)), Rs, _ell(r, r * 0.8, 7), RUST, 0.0225)]
    if flake > 0.02:                                                                  # a chip of paint gone: rust shows
        r = 0.046 * flake; Q += [dict(q, mat='metal') for q in _pd(c + Rs @ V((0.045, 0.505, 0)), Rs, [(-r, -r * 0.6), (r * 0.3, -r), (r, 0.0), (r * 0.5, r), (-r * 0.6, r * 0.8)], RUST, 0.0235)]
    Q += tag(hd.bx(c + Rs @ V((0, 0.205, 0)), R, (0.155 * s, 0.024 * s, 0.034 * s), _mix(GUARD, PURPLE_L, paint * 0.8)), 'metal')
    for sd in (-1, 1): Q += tag(hd.ellip(c + Rs @ V((sd * 0.158, 0.205, 0)), R, (0.028 * s, 0.03 * s, 0.03 * s), 7, 4, _mix(RUST_D, PURPLE_D, paint)), 'metal')
    Q += tag(hd.limb(c + Rs @ V((0, 0.05, 0)), c + Rs @ V((0, 0.19, 0)), 0.034 * s, 0.03 * s, GRIP, n=8, m=3, colfn=None), 'leather')
    Q += tag(hd.ellip(c + Rs @ V((0, 0.032, 0)), R, (0.046 * s, 0.032 * s, 0.046 * s), 8, 4, _mix(GUARD, PURPLE_L, paint * 0.8)), 'metal')
    f.skin = _mix(IRON_D, PURPLE_D, paint); Q += face_on(c + Rs @ V((0, 0.40, 0.022)), Rs, 0.092, f)
    if paint > 0.5:                                                                   # glitter: tiny twinkling squares
        for i in range(9):
            a = (i * 0.618) % 1.0; tw = 0.5 + 0.5 * math.sin(t * 7 + i * 2.1)
            if tw < 0.35: continue
            r = 0.009 * tw; p = c + Rs @ V((0.078 * (2 * a - 1), 0.25 + 0.34 * ((i * 0.37) % 1.0), 0)); Q += _pd(p, Rs, [(0, r * 1.7), (r, 0), (0, -r * 1.7), (-r, 0)], GLIT[i % 3], 0.027, True)
    return Q

# ======================= SHINY GOLD STAFF ("Aurelius") =======================
def aurelius(c, R=None, s=1.0, f=None, t=0.0, spark=1.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(); Rs = R * s; Q = []
    L = lambda x, y, z=0.0: c + Rs @ V((x, y, z))
    Q += tag(hd.limb(L(0, 0.03), L(0, 1.28), 0.03 * s, 0.034 * s, GOLD, n=8, m=4), 'metal')
    Q += tag(hd.limb(L(0, 0.0), L(0, 0.09), 0.02 * s, 0.048 * s, GOLD_D, n=8, m=1), 'metal')
    for y in (0.45, 0.85, 1.22): Q += tag(hd.limb(L(0, y - 0.022), L(0, y + 0.022), 0.05 * s, 0.05 * s, GOLD_L if y > 1 else GOLD_D, n=8, m=1), 'metal')
    hc = L(0, 1.45); Q += tag(hd.ellip(hc, R, (0.17 * s, 0.175 * s, 0.09 * s), 12, 7, GOLD, colfn=lambda i, j, cl: GOLD if (i + j) % 3 else GOLD_D), 'metal')
    for sd in (-1, 1):                                                                # two curled wings
        a, b, d = L(sd * 0.15, 1.40), L(sd * 0.30, 1.52), L(sd * 0.25, 1.68)
        Q += tag(hd.limb(a, b, 0.036 * s, 0.028 * s, GOLD, n=6, m=1) + hd.limb(b, d, 0.028 * s, 0.008 * s, GOLD_L, n=6, m=1), 'metal')
    g = L(0, 1.70); Q += tag(hd.limb(L(0, 1.6), L(0, 1.65), 0.05 * s, 0.03 * s, GOLD_D, n=8, m=1), 'metal')      # crown gem
    for up in (1, -1):
        for k in range(5):
            a0, a1 = 2 * PI * k / 5, 2 * PI * (k + 1) / 5; rr = 0.052 * s
            q = hd.face([g + R @ V((0, up * 0.085 * s, 0)), g + R @ V((rr * math.cos(a0), 0, rr * math.sin(a0))), g + R @ V((rr * math.cos(a1), 0, rr * math.sin(a1)))], hd.shade(GEM, 0.8 + 0.1 * (k % 3)), inside=g, emit=True)
            if q: q['mat'] = None; Q.append(q)
    f.skin = GOLD_D; fc = L(0, 1.475, 0.088); Q += face_on(fc, Rs, 0.115, f)
    e = fc + Rs @ V((0.05, 0, 0)); ring = _ell(0.058, 0.066, 12)                        # monocle on his own +x eye, with a chain
    for i in range(12):
        (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % 12]; Q += _pd(e, Rs, [(x0, y0), (x1, y1), (x1 * 1.2, y1 * 1.2), (x0 * 1.2, y0 * 1.2)], (255, 250, 220), 0.03)
    Q += hd.limb(e + Rs @ V((0.06, -0.02, 0.03)), L(0.10, 1.30, 0.07), 0.005 * s, 0.005 * s, GOLD_L, n=4, m=1)
    for sd in (-1, 1): Q += _pd(fc + Rs @ V((0, -0.062, 0)), Rs, [(sd * 0.004, -0.012), (sd * 0.05, -0.016), (sd * 0.088, 0.016), (sd * 0.05, 0.012), (sd * 0.004, 0.012)][::sd], (110, 66, 20), 0.03)   # moustache
    if spark > 0:
        for i in range(12):
            u = (t * 0.6 + i * 0.137) % 1.0; a = i * 2.4 + t * 1.5; rad = (0.14 + 0.16 * ((i * 0.53) % 1.0)) * s; p = c + V((math.cos(a) * rad, 0, math.sin(a) * rad)) + Rs @ V((0, 0.3 + 1.45 * u, 0)); z = 0.017 * s * spark * math.sin(PI * u)
            for d in (V((1.0, 0, 0)), V((0, 0, 1.0))):
                q = hd.face([p - d * z, p + V((0, 1.7 * z, 0)), p + d * z, p - V((0, 1.7 * z, 0))], GOLD_L, emit=True)
                if q: q['wind'] = None; q['mat'] = None; Q.append(q)
    return Q

# ======================= HEALTH POTION ("Greg") =======================
def greg(c, R=None, s=1.0, f=None, t=0.0, slosh=0.0):
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(); Rs = R * s; Q = []
    RED, REDL, GLASS = (232, 40, 52), (255, 92, 92), (206, 220, 232)
    prof = [(0.0, 0.0), (0.09, 0.004), (0.142, 0.05), (0.16, 0.12), (0.156, 0.18), (0.13, 0.235)]
    Q += hd.lathe(c, R, [(r * s, y * s) for r, y in prof], 12, RED, colfn=lambda i, j: REDL if j in (1, 2) else RED, cap1=False)
    y0, y1 = 0.235 + slosh * 0.012, 0.29
    Q += hd.lathe(c, R, [(0.13 * s, 0.235 * s), (0.07 * s, y1 * s), (0.046 * s, 0.31 * s), (0.044 * s, 0.385 * s), (0.058 * s, 0.39 * s), (0.056 * s, 0.41 * s)], 12, GLASS, colfn=lambda i, j: hd.shade(GLASS, 1.12) if j in (1, 2) else GLASS, cap0=False, cap1=False)
    Q += tag(hd.lathe(c + Rs @ V((0, 0.40, 0)), R, [(0.04 * s, 0.0), (0.046 * s, 0.03 * s), (0.036 * s, 0.062 * s)], 9, (168, 120, 72)), 'wood')
    for i in range(4):                                                                # bubbles
        u = (t * 0.8 + i * 0.27) % 1.0; Q += _pd(c + Rs @ V((0.09 * math.sin(i * 2.4), 0.03 + 0.19 * u, 0.0)), Rs, _ell(0.009, 0.009, 6), (255, 170, 170), 0.166, True)
    f.skin = (190, 26, 40); Q += face_on(c + Rs @ V((0, 0.165, 0.176)), Rs, 0.1, f)
    return Q

# ======================= the quiet ones =======================
def shield_guy(c, R=None, s=1.0, f=None):
    """round wooden shield, standing on its rim, a big crack"""
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(lid=0.3); Rs = R * s; r = 0.27; m = c + Rs @ V((0, r, 0)); Q = []; n = 12
    for i in range(n):
        a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n; p0, p1 = (r * math.cos(a0), r * math.sin(a0)), (r * math.cos(a1), r * math.sin(a1))
        for z, rr, col in ((0.03, 0.88, WOODC if i % 2 else WOODD), (-0.03, 0.88, WOODD)):
            q = hd.face([m + Rs @ V((0, 0, z * 1.3)), m + Rs @ V((p0[0] * rr, p0[1] * rr, z)), m + Rs @ V((p1[0] * rr, p1[1] * rr, z))], col, inside=m)
            if q: q['mat'] = 'wood'; Q.append(q)
        for z in (0.045, -0.045):
            q = hd.face([m + Rs @ V((p0[0] * 0.86, p0[1] * 0.86, z)), m + Rs @ V((p1[0] * 0.86, p1[1] * 0.86, z)), m + Rs @ V((*p1, z * 0.6)), m + Rs @ V((*p0, z * 0.6))], (120, 118, 122), inside=m)
            if q: q['mat'] = 'metal'; Q.append(q)
    ck = [(0.02, 0.2), (0.055, 0.13), (0.03, 0.10), (0.085, 0.02), (0.06, 0.02), (0.012, 0.10), (0.035, 0.13)]
    Q += _pd(m + Rs @ V((0.08, 0.02, 0)), Rs, ck, (44, 26, 18), 0.048)
    f.skin = WOODD; Q += face_on(m + Rs @ V((-0.03, 0.02, 0.045)), Rs, 0.115, f); return Q
def arrows(c, R=None, s=1.0, f=None):
    """three arrows tied with a string, points up; three pairs of eyes share one mood"""
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(); Rs = R * s; Q = []
    for k, (x, tl, h) in enumerate(((-0.085, -0.13, 0.60), (0.0, 0.0, 0.68), (0.085, 0.13, 0.62))):
        d = R @ V((math.sin(tl), math.cos(tl), 0)); a = c + Rs @ V((x * 0.6, 0.0, 0.012 * (k % 2))); b = a + d * h * s
        Q += tag(hd.limb(a, b, 0.013 * s, 0.013 * s, (196, 154, 96), n=6, m=1), 'wood')
        side = R @ V((math.cos(tl), -math.sin(tl), 0))
        for sg in (1, -1):
            Q += [q for q in (hd.face([a + d * 0.02 * s, a + d * 0.13 * s, a + d * 0.1 * s + side * sg * 0.042 * s, a + side * sg * 0.042 * s], ((214, 70, 60), (240, 236, 226), (90, 130, 210))[k]),) if q]
        for q in (hd.face([b - side * 0.034 * s, b + side * 0.034 * s, b + d * 0.09 * s], (168, 172, 182)),):
            if q: q['wind'] = None; q['mat'] = 'metal'; Q.append(q)
        g = Face(f.open if k == 1 else 0.0, f.look, f.lid, f.brow, f.smile, f.wide); g.skin = (150, 112, 66)
        Q += face_on(a + d * (h - 0.13) * s + R @ V((0, 0, 0.016 * s)), Rs, 0.058, g)
    Q += tag(hd.limb(c + Rs @ V((0, 0.24, 0)), c + Rs @ V((0, 0.29, 0)), 0.082 * s, 0.086 * s, (206, 190, 150), n=8, m=1, flat=0.4), 'canvas'); return Q
def boot(c, R, s=1.0, col=LEATH, side=1):
    c = np.asarray(c, float); Rs = R * s; Q = []
    Q += hd.limb(c + Rs @ V((0, 0.05, -0.02)), c + Rs @ V((0, 0.29, -0.03)), 0.062 * s, 0.074 * s, col, n=8, m=2, cap1=False)
    Q += hd.limb(c + Rs @ V((0, 0.27, -0.03)), c + Rs @ V((0, 0.315, -0.03)), 0.086 * s, 0.086 * s, hd.shade(col, 0.76), n=8, m=1)
    Q += hd.ellip(c + Rs @ V((0, 0.052, 0.06)), R, (0.066 * s, 0.052 * s, 0.125 * s), 9, 5, col); Q += hd.bx(c + Rs @ V((0, 0.012, 0.045)), R, (0.066 * s, 0.012 * s, 0.13 * s), hd.shade(col, 0.55))
    return tag(Q, 'leather')
def boots_pair(c, R=None, s=1.0, f=None):
    """+1 LEATHER BOOTS: the right boot does the looking"""
    c = np.asarray(c, float); R = np.eye(3) if R is None else R; f = f or Face(lid=0.4); Q = boot(c + R @ V((-0.085 * s, 0, 0)), R @ hd.Ry(-0.16), s) + boot(c + R @ V((0.085 * s, 0, 0)), R @ hd.Ry(0.16), s, hd.shade(LEATH, 0.92))
    f.skin = LEATHD; Q += face_on(c + R @ V((0.0, 0.215 * s, 0.056 * s)), R * s, 0.1, f); return Q

HEADS = dict(gary=((0, 0.40, 0.03), 0.13), aurelius=((0, 1.46, 0.05), 0.2), greg=((0, 0.15, 0.1), 0.17), shield=((0, 0.28, 0.04), 0.2), arrows=((0, 0.52, 0.02), 0.13), boots=((0, 0.2, 0.05), 0.14))
def head(kind, c, R, s=1.0): p, r = HEADS[kind]; return np.asarray(c, float) + R @ (V(p) * s), r * s
TAGS = dict(gary=(0.0, 0.112, 0.05, 0.17), aurelius=(0.0, 1.06, 0.05, 0.24), greg=(0.0, 0.325, 0.075, 0.15), shield=(0.0, 0.10, 0.06, 0.2), arrows=(0.0, 0.33, 0.05, 0.17), boots=(0.0, 0.075, 0.205, 0.19))
def name_tag(kind, c, R, s=1.0):
    """a HELLO MY NAME IS sticker on the item: (faces, corners TL TR BR BL for the text decal)"""
    x, y, z, w = TAGS[kind]; w *= s; h = w * 0.62; p = np.asarray(c, float) + R @ (V((x, y, z)) * s); n = R @ V((0, 0, 1.0)); up = R @ V((0, 1.0, 0)); r = np.cross(n, up)
    q = hd.face([p - r * w / 2 + up * h / 2, p + r * w / 2 + up * h / 2, p + r * w / 2 - up * h / 2, p - r * w / 2 - up * h / 2], (246, 246, 250)); q['wind'] = None; q['mat'] = None
    o = n * 0.004; return [q], [p - r * w / 2 + up * h / 2 + o, p + r * w / 2 + up * h / 2 + o, p + r * w / 2 - up * h / 2 + o, p - r * w / 2 - up * h / 2 + o]
