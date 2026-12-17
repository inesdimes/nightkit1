"""Building blocks for OAKHAVEN (scenes/rainy_rpg_town, 16 Dec 2026). Metres, y up, x east, z north.

Every builder returns plain nightkit faces (dicts from scenes.kit.q) with extra keys the deferred renderer reads:
  kind  'solid' | 'puddle' | 'water' | 'window' | 'glass' | 'decal' | 'ground' | 'foliage' | 'flame'
  grp   window / lamp-glass group id (per-pass brightness), decal = index into the decal list
and appends records to the shared Book: lights (lanterns, hearths, window spill), windows, decals, emitters (rain drips),
colliders (for the clearance check: every face counts anyway, see the QA in the episode script).

A Frame is a local box: origin o (x, y, z), yaw (front faces (sin yaw, cos yaw)); local y up, z out of the facade towards the
street, x = cos/-sin of yaw (in this mirrored renderer local +x shows on the LEFT of a reader standing in front; text never
uses frame x - signs take reader-space corners from scenes.kit.plate)."""
import math
import numpy as np
from nightkit import hd
from scenes import kit

PI = math.pi
V = lambda *a: np.array(a, float)

# ---------------------------------------------------------------- palette (albedo; the night light does the mood)
PLASTER = [(196, 184, 160), (188, 170, 140), (176, 168, 150), (204, 192, 166), (170, 156, 132), (182, 176, 160)]
PLASTER_TINT = [(190, 176, 150), (176, 160, 168), (168, 178, 176), (196, 180, 140)]
TIMBER = (66, 46, 34); TIMBER_D = (52, 36, 28)
STONE = (120, 118, 112); STONE_D = (96, 94, 92); STONE_L = (140, 136, 126); STONE_W = (110, 112, 118)
ROOF = [(112, 58, 46), (96, 62, 50), (78, 72, 76), (120, 76, 52), (70, 64, 70), (104, 52, 44)]
WOOD = (122, 86, 58); WOOD_D = (92, 64, 44); WOOD_L = (146, 106, 72); DOOR = [(92, 56, 40), (70, 66, 74), (98, 70, 40), (60, 72, 60)]
IRON = (52, 52, 58); IRON_L = (84, 84, 92)
COBBLE = (104, 104, 108); COBBLE_W = (92, 94, 102); GRAVEL = (112, 104, 92); GRASS = (62, 84, 54); GRASS_D = (50, 70, 46); DIRT = (96, 82, 64)
GLASS_DARK = (26, 30, 44); LAMP_GLASS = (255, 214, 140); WIN_LIT = [(255, 190, 110), (255, 200, 128), (250, 176, 96), (255, 210, 150)]
CANVAS = [((168, 60, 52), (214, 196, 160)), ((52, 92, 140), (210, 196, 162)), ((70, 120, 74), (214, 200, 160)), ((170, 128, 52), (206, 190, 150))]

class Book:
    """everything a set build collects besides faces"""
    def __init__(self):
        self.lights = []      # dict(p, col, I, R, grp, kind) - kind lamp | spill | hearth | magic
        self.windows = []     # dict(grp, c, n, col, rank, house)
        self.decals = []      # dict(corners (TL, TR, BR, BL), img RGBA, front normal)
        self.drips = []       # (a, b) eave lines that drip in the rain
        self.smoke = []       # chimney tops (x, y, z)
        self.glows = []       # dict(p, col, r, grp) halo sprites (lamp glass, windows of the tower)
        self.puddles = []     # (c, r)
        self.ngrp = 0
    def grp(self): self.ngrp += 1; return self.ngrp - 1

def F(pts, col, mat=None, emit=False, kind=None, grp=-1, bias=None, decal=-1):
    f = kit.q(pts, col, emit, mat)
    if kind: f['kind'] = kind
    if grp >= 0: f['grp'] = grp
    if bias is not None: f['bias'] = bias
    if decal >= 0: f['decal'] = decal
    return f

def tag(Q, **kw):
    for f in Q:
        for k, v in kw.items(): f[k] = v
    return Q

class Frame:
    def __init__(self, o, yaw):
        self.o = np.asarray(o, float); self.yaw = yaw; self.R = hd.Ry(yaw)
        self.ex = self.R @ V(1, 0, 0); self.ey = V(0, 1, 0); self.ez = self.R @ V(0, 0, 1)
    def __call__(self, x, y, z): return self.o + self.ex * x + self.ey * y + self.ez * z
    def P(self, pts): return [self(*p) for p in pts]

def lbox(fr, x0, x1, y0, y1, z0, z1, col, mat=None, top=None, emit=False, kind=None, faces=(1, 1, 1, 1, 1, 1), side=None):
    """box in a frame: faces flags = (front +z, back -z, left -x, right +x, top, bottom)"""
    v = [fr(x, y, z) for x, y, z in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    sc = side or col
    spec = [((4, 5, 6, 7), col), ((1, 0, 3, 2), col), ((0, 4, 7, 3), sc), ((5, 1, 2, 6), sc), ((3, 7, 6, 2), top or col), ((0, 1, 5, 4), hd.shade(col, 0.7))]
    return [F([v[i] for i in ix], c, mat, emit, kind) for (ix, c), on in zip(spec, faces) if on]

def lquad(fr, pts, col, mat=None, emit=False, kind=None, grp=-1, bias=None, decal=-1):
    return F(fr.P(pts), col, mat, emit, kind, grp, bias, decal)

# ---------------------------------------------------------------- windows, doors
def window(B, fr, x, y, w, h, z=0.0, lit=None, house=-1, rng=None, shutters=True, col=None, panes=True):
    """window centred (x, y) on a facade plane z: dark frame, glass (emissive, per-pass group), cross mullion, sill, shutters"""
    rng = rng or np.random.default_rng(0); g = B.grp(); Q = []
    lc = col or WIN_LIT[int(rng.integers(0, len(WIN_LIT)))]
    rank = float(rng.random()) if lit is None else (0.0 if lit else 1.0)
    B.windows.append(dict(grp=g, c=fr(x, y, z + 0.03), n=fr.ez.copy(), col=lc, rank=rank, house=house, w=w, h=h))
    Q.append(lquad(fr, [(x - w / 2, y - h / 2, z + 0.03), (x + w / 2, y - h / 2, z + 0.03), (x + w / 2, y + h / 2, z + 0.03), (x - w / 2, y + h / 2, z + 0.03)],
                   GLASS_DARK, emit=True, kind='window', grp=g, bias=0.0))
    t = 0.07; fz = z + 0.05
    for (a0, a1, b0, b1) in ((x - w / 2 - t, x + w / 2 + t, y + h / 2, y + h / 2 + t), (x - w / 2 - t, x + w / 2 + t, y - h / 2 - t, y - h / 2),
                             (x - w / 2 - t, x - w / 2, y - h / 2, y + h / 2), (x + w / 2, x + w / 2 + t, y - h / 2, y + h / 2)):
        Q.append(lquad(fr, [(a0, b0, fz), (a1, b0, fz), (a1, b1, fz), (a0, b1, fz)], TIMBER_D, 'timber'))
    if panes:
        m = 0.035; mz = z + 0.06
        Q.append(lquad(fr, [(x - m, y - h / 2, mz), (x + m, y - h / 2, mz), (x + m, y + h / 2, mz), (x - m, y + h / 2, mz)], TIMBER_D, 'timber'))
        Q.append(lquad(fr, [(x - w / 2, y - m + h * 0.1, mz), (x + w / 2, y - m + h * 0.1, mz), (x + w / 2, y + m + h * 0.1, mz), (x - w / 2, y + m + h * 0.1, mz)], TIMBER_D, 'timber'))
    Q += lbox(fr, x - w / 2 - 0.1, x + w / 2 + 0.1, y - h / 2 - 0.12, y - h / 2 - 0.05, z, z + 0.14, WOOD_D, 'wood', faces=(1, 0, 1, 1, 1, 1))
    if shutters:
        sc = DOOR[int(rng.integers(0, len(DOOR)))]
        for sd in (-1, 1):
            xa = x + sd * (w / 2 + t + 0.02); xb = xa + sd * w * 0.48
            Q.append(lquad(fr, [(min(xa, xb), y - h / 2, z + 0.04), (max(xa, xb), y - h / 2, z + 0.04), (max(xa, xb), y + h / 2, z + 0.04), (min(xa, xb), y + h / 2, z + 0.04)], sc, 'wood'))
    return Q, g

def door(B, fr, x, w=1.0, h=2.0, z=0.0, col=None, y0=0.0, lamp=False, rng=None):
    rng = rng or np.random.default_rng(0); col = col or DOOR[int(rng.integers(0, len(DOOR)))]
    Q = [lquad(fr, [(x - w / 2, y0, z + 0.03), (x + w / 2, y0, z + 0.03), (x + w / 2, y0 + h, z + 0.03), (x - w / 2, y0 + h, z + 0.03)], col, 'wood')]
    for (a0, a1, b0, b1) in ((x - w / 2 - 0.1, x + w / 2 + 0.1, y0 + h, y0 + h + 0.12), (x - w / 2 - 0.1, x - w / 2, y0, y0 + h), (x + w / 2, x + w / 2 + 0.1, y0, y0 + h)):
        Q.append(lquad(fr, [(a0, b0, z + 0.05), (a1, b0, z + 0.05), (a1, b1, z + 0.05), (a0, b1, z + 0.05)], TIMBER_D, 'timber'))
    Q += lbox(fr, x - 0.04, x + 0.04, y0 + h * 0.48, y0 + h * 0.52, z + 0.04, z + 0.1, IRON_L, 'metal')       # handle
    if lamp: Q += wall_lantern(B, fr, x + w / 2 + 0.35, y0 + h + 0.25, z)
    return Q

# ---------------------------------------------------------------- lanterns
def lamp_head(B, p, s=1.0, col=LAMP_GLASS, I=1.0, R=9.0, kind='lamp', yaw=0.0, glass_grp=None):
    """iron lantern: square glass box with a pyramid cap, at world point p (centre of the glass)"""
    p = np.asarray(p, float); g = B.grp() if glass_grp is None else glass_grp; fr = Frame(p, yaw); Q = []
    a = 0.11 * s; h = 0.15 * s
    for (x0, x1, z0, z1) in ((-a, a, a, a), (a, -a, -a, -a), (-a, -a, -a, a), (a, a, a, -a)):
        Q.append(lquad(fr, [(x0, -h, z0), (x1, -h, z1), (x1, h, z1), (x0, h, z0)], col, emit=True, kind='glass', grp=g, bias=0.0))
    for (x, z) in ((-a, -a), (a, -a), (a, a), (-a, a)):
        Q += lbox(fr, x - 0.012 * s, x + 0.012 * s, -h - 0.02 * s, h + 0.02 * s, z - 0.012 * s, z + 0.012 * s, IRON, 'metal', faces=(1, 1, 1, 1, 0, 0))
    Q += lbox(fr, -a - 0.02 * s, a + 0.02 * s, -h - 0.05 * s, -h, -a - 0.02 * s, a + 0.02 * s, IRON, 'metal')
    top = h + 0.12 * s; c = fr(0, top, 0)
    for (x0, z0, x1, z1) in ((-a, a, a, a), (a, a, a, -a), (a, -a, -a, -a), (-a, -a, -a, a)):
        Q.append(F([fr(x0 * 1.25, h, z0 * 1.25), fr(x1 * 1.25, h, z1 * 1.25), c, c], IRON, 'metal'))
    Q += lbox(fr, -0.02 * s, 0.02 * s, top, top + 0.06 * s, -0.02 * s, 0.02 * s, IRON, 'metal')
    B.lights.append(dict(p=p.copy(), col=col, I=I, R=R, grp=g, kind=kind))
    B.glows.append(dict(p=p.copy(), col=col, r=0.32 * s, grp=g))
    return Q

def lantern_post(B, p, h=2.9, arm=0.0, yaw=0.0, I=1.0, R=9.5):
    """street lamp: stone foot, wooden post, iron lantern on top (arm > 0: hung from a side arm)"""
    p = np.asarray(p, float); fr = Frame(p, yaw); Q = []
    Q += lbox(fr, -0.22, 0.22, 0.0, 0.35, -0.22, 0.22, STONE_D, 'stone')
    Q += kit.cyl(p, 0.075, 0.35, h, 6, WOOD_D, mat='wood')
    if arm > 0:
        Q += lbox(fr, -0.04, arm + 0.04, h - 0.08, h, -0.04, 0.04, IRON, 'metal')
        Q += lamp_head(B, fr(arm, h - 0.38, 0), I=I, R=R)
    else:
        Q += lamp_head(B, p + V(0, h + 0.2, 0), I=I, R=R)
    return Q

def wall_lantern(B, fr, x, y, z=0.0, I=0.85, R=8.0, out=0.42):
    """bracket lantern on a facade (frame fr, facade plane z)"""
    Q = lbox(fr, x - 0.03, x + 0.03, y + 0.18, y + 0.24, z, z + out + 0.03, IRON, 'metal')
    Q += lbox(fr, x - 0.06, x + 0.06, y - 0.05, y + 0.3, z, z + 0.04, IRON, 'metal')
    Q += lamp_head(B, fr(x, y - 0.02, z + out), s=0.8, I=I, R=R)
    return Q

# ---------------------------------------------------------------- houses
def house(B, o, yaw, w, d, rng, floors=2, jetty=0.35, gable_front=None, h1=2.8, h2=2.6, lit=None, door_x=None, lamp_door=None,
          base_col=None, roof_col=None, chimney=True, back=True, sign=None, hid=-1, ground_mat='plaster', lower_stone=None):
    """timber-framed town house; front facade (street) at local z = 0, body to z = -d. Returns faces."""
    fr = Frame(o, yaw); Q = []
    pc = base_col or PLASTER[int(rng.integers(0, len(PLASTER)))]
    rc = roof_col or ROOF[int(rng.integers(0, len(ROOF)))]
    stone_ground = (rng.random() < 0.45) if lower_stone is None else lower_stone
    gc = (hd.shade(STONE, 0.95 + 0.1 * rng.random()) if stone_ground else pc)
    gm = 'brick' if stone_ground else ground_mat
    x0, x1 = -w / 2, w / 2
    # ground floor
    Q += lbox(fr, x0, x1, -0.3, h1, -d, 0.0, gc, gm, faces=(1, 1 if back else 0, 1, 1, 0, 0))
    ytop = h1; zf = 0.0
    for k in range(floors - 1):
        zf = jetty * (k + 1); hh = h2
        Q += lbox(fr, x0, x1, ytop, ytop + hh, -d - (jetty * (k + 1) if back else 0), zf, pc, 'plaster', faces=(1, 1 if back else 0, 1, 1, 0, 1))
        # floor beam + jetty underside
        Q.append(lquad(fr, [(x0 - 0.02, ytop - 0.02, zf + 0.03), (x1 + 0.02, ytop - 0.02, zf + 0.03), (x1 + 0.02, ytop + 0.22, zf + 0.03), (x0 - 0.02, ytop + 0.22, zf + 0.03)], TIMBER, 'timber'))
        # posts + braces (flat timbers on the facade)
        n = max(2, int(round(w / 1.3))); xs = np.linspace(x0 + 0.1, x1 - 0.1, n + 1)
        for i, xx in enumerate(xs):
            Q.append(lquad(fr, [(xx - 0.09, ytop + 0.2, zf + 0.025), (xx + 0.09, ytop + 0.2, zf + 0.025), (xx + 0.09, ytop + hh, zf + 0.025), (xx - 0.09, ytop + hh, zf + 0.025)], TIMBER, 'timber'))
        for i in range(n):
            if (i + k) % 3 == 0:
                a, b = xs[i] + 0.08, xs[i + 1] - 0.08; ya, yb = ytop + 0.25, ytop + hh * 0.42
                sgn = 1 if i % 2 else -1
                pa, pb = ((a, ya), (b, yb)) if sgn > 0 else ((b, ya), (a, yb))
                dx = 0.07
                Q.append(lquad(fr, [(pa[0] - dx, pa[1], zf + 0.026), (pa[0] + dx, pa[1], zf + 0.026), (pb[0] + dx, pb[1], zf + 0.026), (pb[0] - dx, pb[1], zf + 0.026)], TIMBER, 'timber'))
        Q.append(lquad(fr, [(x0 - 0.02, ytop + hh - 0.18, zf + 0.03), (x1 + 0.02, ytop + hh - 0.18, zf + 0.03), (x1 + 0.02, ytop + hh, zf + 0.03), (x0 - 0.02, ytop + hh, zf + 0.03)], TIMBER, 'timber'))
        # upper windows
        nw = max(1, int(w / 2.2)); wx = np.linspace(x0, x1, nw + 2)[1:-1]
        for xx in wx:
            q_, g = window(B, fr, xx + (rng.random() - .5) * 0.2, ytop + hh * 0.52, 0.62, 0.78, z=zf, lit=lit, house=hid, rng=rng)
            Q += q_
        # side timbers (corner posts)
        for xx, sd in ((x0, -1), (x1, 1)):
            Q.append(lquad(fr, [(xx + sd * 0.025, ytop, zf), (xx + sd * 0.025, ytop, zf - 0.25), (xx + sd * 0.025, ytop + hh, zf - 0.25), (xx + sd * 0.025, ytop + hh, zf)], TIMBER, 'timber'))
        ytop += hh
    ztop_front = zf
    # ground floor: door + windows
    dx_ = door_x if door_x is not None else float(rng.choice([-1, 1])) * w * 0.25
    Q += door(B, fr, dx_, 1.0, 2.05, 0.0, rng=rng, y0=0.0, lamp=(rng.random() < 0.3) if lamp_door is None else lamp_door)
    gw = [xx for xx in np.linspace(x0, x1, max(2, int(w / 1.9)) + 2)[1:-1] if abs(xx - dx_) > 1.15]
    for xx in gw[:2]:
        q_, g = window(B, fr, xx, 1.45, 0.7, 0.85, z=0.0, lit=lit, house=hid, rng=rng)
        Q += q_
    # roof
    gf = (rng.random() < 0.5) if gable_front is None else gable_front
    zb = -d - ((floors - 1) * jetty if back else 0); zf_ = ztop_front; ov = 0.4; pitch = 0.95
    if gf:      # ridge runs front-back, the gable faces the street
        half = w / 2 + ov; rh = half * pitch; ridge = ytop + rh
        for sd in (-1, 1):
            Q.append(lquad(fr, [(0, ridge, zf_ + ov), (sd * half, ytop - 0.05, zf_ + ov), (sd * half, ytop - 0.05, zb - ov), (0, ridge, zb - ov)], rc, 'shingle'))
        Q.append(lquad(fr, [(x0, ytop, zf_), (x1, ytop, zf_), (0, ytop + (w / 2) * pitch, zf_), (0, ytop + (w / 2) * pitch, zf_)], pc, 'plaster'))
        Q.append(lquad(fr, [(x0, ytop, zb), (x1, ytop, zb), (0, ytop + (w / 2) * pitch, zb), (0, ytop + (w / 2) * pitch, zb)], pc, 'plaster'))
        Q.append(lquad(fr, [(-0.09, ytop, zf_ + 0.03), (0.09, ytop, zf_ + 0.03), (0.09, ytop + (w / 2) * pitch - 0.1, zf_ + 0.03), (-0.09, ytop + (w / 2) * pitch - 0.1, zf_ + 0.03)], TIMBER, 'timber'))
        if rng.random() < 0.7:
            q_, g = window(B, fr, 0, ytop + (w / 2) * pitch * 0.42, 0.5, 0.6, z=zf_, lit=lit, house=hid, rng=rng, shutters=False)
            Q += q_
        B.drips.append((fr(-half, ytop - 0.05, zf_ + ov), fr(-half, ytop - 0.05, zb - ov)))
        B.drips.append((fr(half, ytop - 0.05, zf_ + ov), fr(half, ytop - 0.05, zb - ov)))
    else:       # ridge along the street
        dep = (zf_ - zb) / 2 + ov; rh = dep * pitch; ridge = ytop + rh; zm = (zf_ + zb) / 2
        Q.append(lquad(fr, [(x0 - ov, ytop - 0.05, zf_ + ov), (x1 + ov, ytop - 0.05, zf_ + ov), (x1 + ov, ridge, zm), (x0 - ov, ridge, zm)], rc, 'shingle'))
        Q.append(lquad(fr, [(x1 + ov, ytop - 0.05, zb - ov), (x0 - ov, ytop - 0.05, zb - ov), (x0 - ov, ridge, zm), (x1 + ov, ridge, zm)], rc, 'shingle'))
        for xx in (x0, x1):
            Q.append(lquad(fr, [(xx, ytop, zf_), (xx, ytop, zb), (xx, ytop + ((zf_ - zb) / 2) * pitch, zm), (xx, ytop + ((zf_ - zb) / 2) * pitch, zm)], pc, 'plaster'))
        B.drips.append((fr(x0 - ov, ytop - 0.05, zf_ + ov), fr(x1 + ov, ytop - 0.05, zf_ + ov)))
        if rng.random() < 0.5 and w > 4.5:      # dormer
            dw = 1.1; dzf = zf_ - 0.2
            Q += lbox(fr, -dw / 2, dw / 2, ytop, ytop + 1.25, dzf - 1.2, dzf, pc, 'plaster', faces=(1, 0, 1, 1, 0, 0))
            Q.append(lquad(fr, [(-dw / 2 - 0.15, ytop + 1.25, dzf + 0.15), (dw / 2 + 0.15, ytop + 1.25, dzf + 0.15), (dw / 2 + 0.15, ytop + 1.6, dzf - 0.6), (-dw / 2 - 0.15, ytop + 1.6, dzf - 0.6)], rc, 'shingle'))
            q_, g = window(B, fr, 0, ytop + 0.62, 0.48, 0.58, z=dzf, lit=lit, house=hid, rng=rng, shutters=False)
            Q += q_
    if chimney and rng.random() < 0.75:
        cx = (rng.random() - .5) * w * 0.6; cz = zb + (zf_ - zb) * (0.3 + 0.4 * rng.random())
        ch_top = ridge + 0.6
        Q += lbox(fr, cx - 0.3, cx + 0.3, ytop, ch_top, cz - 0.3, cz + 0.3, hd.shade(STONE_D, 0.9), 'brick')
        Q += lbox(fr, cx - 0.36, cx + 0.36, ch_top, ch_top + 0.12, cz - 0.36, cz + 0.36, STONE_D, 'stone')
        B.smoke.append(fr(cx, ch_top + 0.15, cz))
    # warm spill on the street in front of the lit ground-floor windows (a weak, low light)
    B.lights.append(dict(p=fr(0.0, 1.2, 1.1), col=(255, 176, 100), I=0.22, R=4.5, grp=-2 - hid if hid >= 0 else -1, kind='spill', house=hid))
    return Q

def filler_house(B, o, yaw, w, d, rng, h=None):
    """cheap background house for the overlook view: walls, roof, 2-3 windows (no timbers)"""
    fr = Frame(o, yaw); Q = []; h = h or (4.6 + rng.random() * 2.4); pc = PLASTER[int(rng.integers(0, len(PLASTER)))]
    rc = ROOF[int(rng.integers(0, len(ROOF)))]
    Q += lbox(fr, -w / 2, w / 2, -0.3, h, -d, 0, pc, 'plaster', faces=(1, 1, 1, 1, 0, 0))
    dep = d / 2 + 0.35; ridge = h + dep * 0.9
    Q.append(lquad(fr, [(-w / 2 - .35, h, .35), (w / 2 + .35, h, .35), (w / 2 + .35, ridge, -d / 2), (-w / 2 - .35, ridge, -d / 2)], rc, 'shingle'))
    Q.append(lquad(fr, [(w / 2 + .35, h, -d - .35), (-w / 2 - .35, h, -d - .35), (-w / 2 - .35, ridge, -d / 2), (w / 2 + .35, ridge, -d / 2)], rc, 'shingle'))
    for xx in (-w / 2, w / 2):
        Q.append(lquad(fr, [(xx, h, 0), (xx, h, -d), (xx, ridge - 0.3, -d / 2), (xx, ridge - 0.3, -d / 2)], pc, 'plaster'))
    for zsd, zz in ((1, 0.0), (-1, -d)):
        f2 = Frame(fr(0, 0, zz), yaw if zsd > 0 else yaw + PI)
        for xx in np.linspace(-w / 2, w / 2, 4)[1:-1]:
            if rng.random() < 0.7:
                q_, g = window(B, f2, xx, h * 0.68, 0.55, 0.7, z=0.0, rng=rng, shutters=False, panes=False)
                Q += q_
    if rng.random() < 0.5:
        cx = (rng.random() - .5) * w * .5
        Q += lbox(fr, cx - .28, cx + .28, h, ridge + .5, -d / 2 - .28, -d / 2 + .28, STONE_D, 'brick')
        B.smoke.append(fr(cx, ridge + 0.6, -d / 2))
    return Q

# ---------------------------------------------------------------- street furniture
def barrel(p, r=0.36, h=0.9, col=None):
    p = np.asarray(p, float); col = col or WOOD
    prof = [(r * 0.86, 0.0), (r, h * 0.5), (r * 0.86, h)]
    Q = kit_tag(hd.lathe(p, np.eye(3), prof, 9, col, colfn=lambda i, j: col if j % 2 else hd.shade(col, 0.85)), 'wood')
    for y in (0.12, h - 0.14):
        rr = r * (0.88 + 0.1 * math.sin(PI * y / h))
        Q += kit_tag(hd.lathe(p + V(0, y, 0), np.eye(3), [(rr + 0.012, 0), (rr + 0.012, 0.05)], 9, IRON, cap0=False, cap1=False), 'metal')
    return Q

def kit_tag(Q, mat):
    for f in Q:
        f['mat'] = mat; f['wind'] = None
    return Q

def crate(p, yaw=0.0, s=0.6, col=None):
    col = col or WOOD_L; fr = Frame(p, yaw); h = s
    Q = lbox(fr, -s / 2, s / 2, 0, h, -s / 2, s / 2, col, 'wood')
    for z in (s / 2 + 0.005, -s / 2 - 0.005):
        Q.append(lquad(fr, [(-s / 2, 0.02, z), (-s / 2 + 0.08, 0.02, z), (s / 2, h - 0.02, z), (s / 2 - 0.08, h - 0.02, z)], WOOD_D, 'wood'))
    return Q

def bench(p, yaw, L=1.8, col=None, back=True):
    """wooden bench, seat at 0.46 m, front edge towards local +z (back=False: a plain backless bench)"""
    fr = Frame(p, yaw); col = col or WOOD; Q = []
    Q += lbox(fr, -L / 2, L / 2, 0.40, 0.46, -0.22, 0.22, col, 'wood')
    if back: Q += lbox(fr, -L / 2, L / 2, 0.62, 0.9, -0.26, -0.21, col, 'wood')
    for x in (-L / 2 + 0.12, L / 2 - 0.12):
        Q += lbox(fr, x - 0.05, x + 0.05, 0.0, 0.40, -0.18, 0.18, WOOD_D, 'wood')
        if back: Q += lbox(fr, x - 0.04, x + 0.04, 0.46, 0.9, -0.25, -0.2, WOOD_D, 'wood')
    return Q

def fence(pts, h=1.05, col=None, post_every=1.8, y_fn=None):
    """rustic rail fence along a polyline (x, z)"""
    col = col or WOOD_D; Q = []; y_fn = y_fn or (lambda x, z: 0.0)
    P = [np.array(p, float) for p in pts]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(math.ceil(L / post_every)))
        for i in range(n + 1):
            c = a + (b - a) * i / n; y = y_fn(c[0], c[1])
            Q += kit_tag(kit.box(c[0] - 0.06, c[0] + 0.06, y - 0.1, y + h, c[1] - 0.06, c[1] + 0.06, col), 'wood')
        d = (b - a) / L; nrm = np.array([-d[1], d[0]]) * 0.035
        for yy in (0.45, 0.88):
            ya, yb = y_fn(*a) + yy, y_fn(*b) + yy
            for t in (0.0,):
                Q.append(F([(a[0] + nrm[0], ya - 0.05, a[1] + nrm[1]), (b[0] + nrm[0], yb - 0.05, b[1] + nrm[1]), (b[0] + nrm[0], yb + 0.05, b[1] + nrm[1]),
                            (a[0] + nrm[0], ya + 0.05, a[1] + nrm[1])], hd.shade(col, 1.1), 'wood'))
                Q.append(F([(a[0], ya + 0.05, a[1]), (b[0], yb + 0.05, b[1]), (b[0] - nrm[0] * 2, yb + 0.05, b[1] - nrm[1] * 2), (a[0] - nrm[0] * 2, ya + 0.05, a[1] - nrm[1] * 2)], col, 'wood'))
    return Q

def tree_round(p, h=6.0, r=2.4, rng=None, col=None):
    rng = rng or np.random.default_rng(0); p = np.asarray(p, float); col = col or (40, 62, 44)
    Q = kit_tag(hd.limb(tuple(p), tuple(p + V(0, h * 0.45, 0)), 0.22, 0.16, (70, 54, 40), n=6, m=2), 'bark')
    for k in range(3):
        c = p + V((rng.random() - .5) * r * .5, h * (0.55 + 0.13 * k), (rng.random() - .5) * r * .5)
        rr = r * (1.0 - 0.18 * k)
        Q += kit_tag(hd.ellip(tuple(c), np.eye(3), (rr, rr * 0.72, rr), 8, 4, hd.shade(col, 0.9 + 0.1 * k),
                              colfn=lambda i, j, cl: hd.shade(col, 0.85 + 0.25 * ((i + j) % 2))), 'pine')
    return tag(Q, kind='foliage')

def pine(p, h=7.0, r=1.8, col=None):
    p = np.asarray(p, float); col = col or (32, 52, 44)
    Q = kit_tag(hd.limb(tuple(p), tuple(p + V(0, h * 0.3, 0)), 0.18, 0.14, (62, 48, 38), n=5, m=1), 'bark')
    for k in range(3):
        y0 = h * (0.2 + 0.24 * k); rr = r * (1.0 - 0.26 * k)
        Q += kit_tag(hd.lathe(p + V(0, y0, 0), np.eye(3), [(rr, 0.0), (rr * 0.5, h * 0.22), (0.02, h * 0.38)], 7, hd.shade(col, 0.9 + 0.08 * k), cap1=False), 'pine')
    return tag(Q, kind='foliage')

def bush(p, r=0.8, col=None):
    p = np.asarray(p, float); col = col or (46, 70, 48)
    return tag(kit_tag(hd.ellip(tuple(p + V(0, r * 0.5, 0)), np.eye(3), (r, r * 0.7, r), 7, 3, col,
                                colfn=lambda i, j, cl: hd.shade(col, 0.85 + 0.2 * ((i * 3 + j) % 2))), 'pine'), kind='foliage')

def reeds(p, rng, n=9, h=1.2, col=(88, 104, 62)):
    p = np.asarray(p, float); Q = []
    for k in range(n):
        a = rng.random() * 2 * PI; rr = rng.random() * 0.5; b = p + V(rr * math.cos(a), 0, rr * math.sin(a))
        tip = b + V((rng.random() - .5) * 0.3, h * (0.7 + 0.5 * rng.random()), (rng.random() - .5) * 0.3)
        w = 0.035; d = V(math.cos(a + 1.2), 0, math.sin(a + 1.2)) * w
        Q.append(F([b - d, b + d, tip, tip], hd.shade(col, 0.85 + 0.3 * rng.random()), 'grass'))
        if k % 3 == 0: Q += kit_tag(hd.limb(tuple(tip - V(0, 0.25, 0)), tuple(tip), 0.03, 0.025, (86, 60, 40), n=4, m=1), None)   # cattail head
    return tag(Q, kind='foliage')

def well(p):
    p = np.asarray(p, float); Q = []
    Q += kit_tag(hd.lathe(p, np.eye(3), [(0.95, 0.0), (0.95, 0.85), (0.75, 0.85), (0.75, 0.2)], 10, STONE, cap0=False, cap1=False), 'brick')
    Q += [dict(f, kind='water') for f in kit.disc(p + V(0, 0.35, 0), 0.74, 10, (20, 28, 40), 'y', emit=False)]
    for sd in (-1, 1):
        Q += kit_tag(kit.box(p[0] + sd * 0.85 - 0.06, p[0] + sd * 0.85 + 0.06, 0.8, 2.3, p[2] - 0.06, p[2] + 0.06, WOOD_D), 'wood')
    Q += kit_tag(hd.limb((p[0] - 0.9, 2.0, p[2]), (p[0] + 0.9, 2.0, p[2]), 0.06, 0.06, WOOD, n=6, m=1), 'wood')
    for sd in (-1, 1):
        Q.append(F([(p[0] - 1.15, 2.2, p[2] + sd * 0.0), (p[0] + 1.15, 2.2, p[2]), (p[0] + 1.15, 1.95, p[2] + sd * 0.75), (p[0] - 1.15, 1.95, p[2] + sd * 0.75)],
                   ROOF[0], 'shingle'))
    Q += kit_tag(hd.limb((p[0] + 0.1, 1.97, p[2]), (p[0] + 0.1, 1.45, p[2]), 0.012, 0.012, IRON, n=4, m=1), 'metal')
    Q += barrel((p[0] + 0.1, 1.2, p[2]), 0.14, 0.25)
    return Q

def stall(B, p, yaw, rng, w=2.6, d=1.6, cols=None):
    """closed market stall: plank counter, 4 posts, striped canvas roof sloping to the front, goods under tarps"""
    fr = Frame(p, yaw); Q = []; c1, c2 = cols or CANVAS[int(rng.integers(0, len(CANVAS)))]
    Q += lbox(fr, -w / 2, w / 2, 0.0, 0.95, -d / 2, d / 2 - 0.15, WOOD, 'wood')
    Q += lbox(fr, -w / 2 - 0.05, w / 2 + 0.05, 0.95, 1.02, -d / 2 - 0.05, d / 2 - 0.05, WOOD_L, 'wood')
    for x in (-w / 2, w / 2):
        for z, h in ((d / 2 - 0.05, 2.25), (-d / 2, 2.55)):
            Q += lbox(fr, x - 0.05, x + 0.05, 0.0, h, z - 0.05, z + 0.05, WOOD_D, 'wood')
    n = 6; xs = np.linspace(-w / 2 - 0.15, w / 2 + 0.15, n + 1)
    for i in range(n):
        col = c1 if i % 2 == 0 else c2
        Q.append(lquad(fr, [(xs[i], 2.18, d / 2 + 0.35), (xs[i + 1], 2.18, d / 2 + 0.35), (xs[i + 1], 2.6, -d / 2 - 0.1), (xs[i], 2.6, -d / 2 - 0.1)], col, 'canvas'))
        Q.append(lquad(fr, [(xs[i], 1.98, d / 2 + 0.36), (xs[i + 1], 1.98, d / 2 + 0.36), (xs[i + 1], 2.18, d / 2 + 0.36), (xs[i], 2.18, d / 2 + 0.36)], col, 'canvas'))
    B.drips.append((fr(-w / 2 - 0.15, 1.98, d / 2 + 0.36), fr(w / 2 + 0.15, 1.98, d / 2 + 0.36)))
    tarp = [(84, 92, 70), (96, 84, 70), (70, 80, 96)][int(rng.integers(0, 3))]
    Q += kit_tag(hd.ellip(tuple(fr(0, 1.02, -0.05)), fr.R, (w * 0.42, 0.28, d * 0.32), 8, 3, tarp, v1=PI * 0.5), 'canvas')
    for k in range(2):
        Q += crate(fr(-w / 2 + 0.45 + k * 0.7, 0.0, -d / 2 - 0.45), yaw + 0.2 * k, 0.55)
    return Q

def puddle(B, c, r, rng, y=0.012, n=9):
    """irregular (convex) dark puddle disc, kind 'puddle' (mirror + ripples in the shader)"""
    c = np.asarray(c, float); B.puddles.append((c.copy(), r))
    sx = 0.75 + 0.5 * rng.random(); rot = rng.random() * PI
    pts = []
    for k in range(n):
        a = 2 * PI * k / n; rr = r * (0.9 + 0.12 * rng.random())
        x, z = rr * math.cos(a) * sx, rr * math.sin(a) / sx; x, z = x * math.cos(rot) - z * math.sin(rot), x * math.sin(rot) + z * math.cos(rot)
        pts.append((c[0] + x, c[1] + y, c[2] + z))
    return [F(pts, (34, 38, 50), None, kind='puddle')]

# ---------------------------------------------------------------- signs (decals)
def sign_board(B, corners, img, col=WOOD_L, thick=0.05, back_col=None):
    """a board with a picture/text decal on the front: corners TL, TR, BR, BL (reader's view)"""
    TL, TR, BR, BL = [np.asarray(c, float) for c in corners]
    n = hd.nz(np.cross(TR - TL, BL - TL))           # front normal (towards the reader in this renderer's handedness)
    di = len(B.decals); B.decals.append(dict(corners=(TL, TR, BR, BL), img=img, n=n))
    Q = [F([TL, TR, BR, BL], col, 'wood', kind='decal', decal=di)]
    # thickness: back face and rim
    off = -n * thick
    Q.append(F([TR + off, TL + off, BL + off, BR + off], back_col or hd.shade(col, 0.8), 'wood'))
    for a, b in ((TL, TR), (TR, BR), (BR, BL), (BL, TL)):
        Q.append(F([a, b, b + off, a + off], hd.shade(col, 0.7), 'wood'))
    return Q
