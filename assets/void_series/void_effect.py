"""UNRENDERED VOID - the signature effect of the series (Insert Disc 2, 30 Dec 2026; void_ep01_silence).
Pitch-black abyss, sharp dim-green / white PS1 wireframe on it, and everything it touches loses its textures: flat, dull grey, low-poly.
    from assets.void_series import void_effect as VE
Corruption (faces = nightkit face dicts, never changed in place):
    VE.kill(Q)                             all faces -> flat untextured grey ('dead': True)
    VE.corrupt(Q, n, d, glow=0.03)         the half space n.p > d is dead; faces on the border are cut exactly there, a thin green rim marks the cut
    VE.kill_where(Q, fn)                   fn(centres (N, 3)) -> bool array: per-face corruption (capes, soft shapes)
    VE.edges(Q, step=1)                    unique outline segments of (dead) faces for the wire pass
The wall:
    VE.Wall(path, seed)                    path = [(x, z), ...] in plan, the living world is on its LEFT when you walk along it
      .side(points (N, 3))                 signed distance in plan: > 0 alive, < 0 inside the void
      .faces(t)  .wires(t)                 the black surface (opaque) + its crawling grid + loose cubes
      .deep(t)                             the abyss behind it: an endless ground grid + ghost outlines (drawn only on black pixels)
    VE.tendril(pts, r0, r1, t)             (faces, wires) of a black wire tentacle through the points pts
Wire pass, after the 3D frame (real 1-pixel lines at the native 180x320, z-tested):
    VE.draw_wires(fr, [(segs (N, 2, 3), cols (N, 3)), ...], deep=[...])
The eaten sword:
    VE.eaten_sword(grip, d, up, length, k, frac)   (faces, wires): the last `frac` of the blade is dead grey wireframe"""
import math
import numpy as np
from PIL import Image
from nightkit import hd
from nightkit.textures import tag
PI = math.pi; V = np.array
BLACK = (2, 4, 5); LINE = (30, 128, 84); LINE_B = (120, 255, 178); LINE_W = (226, 255, 240); DEEP = (18, 78, 54); DEADWIRE = (58, 92, 78)
def hsh(i, j=0, k=0): v = np.sin(np.asarray(i) * 127.1 + np.asarray(j) * 311.7 + k * 74.7) * 43758.5453; return v - np.floor(v)
# ======================= grey, untextured =======================
def grey(c):
    """dull grey in four flat steps (the shape stays readable, the colour is gone)"""
    l = 0.30 * c[0] + 0.59 * c[1] + 0.11 * c[2]; v = 88 + 22 * int(min(3, l // 58)); return (v, v, v + 3)
def _dead(q): f = dict(q); f['col'] = grey(q['col']); f['mat'] = None; f['emit'] = False; f['dead'] = True; return f
def kill(Q): return [_dead(q) for q in Q]
def kill_where(Q, fn):
    if not Q: return []
    m = fn(np.array([np.mean(q['p'], 0) for q in Q], float)); return [_dead(q) if k else q for q, k in zip(Q, m)]
def _clip(P, s):
    """polygon P (list of points) with signed values s -> (part with s <= 0, part with s > 0, the cut segment or None)"""
    A, B, C = [], [], []; n = len(P)
    for i in range(n):
        p, q, a, b = P[i], P[(i + 1) % n], s[i], s[(i + 1) % n]
        (A if a <= 0 else B).append(p)
        if (a <= 0) != (b <= 0): x = p + (q - p) * (a / (a - b)); A.append(x); B.append(x); C.append(x)
    return A, B, (C[0], C[1]) if len(C) >= 2 else None
def _tris(P): return [P] if len(P) <= 4 else [[P[0], P[i], P[i + 1]] for i in range(1, len(P) - 1)]
def corrupt(Q, n, d, glow=0.03):
    """returns (faces, cut segments (N, 2, 3)): dead where n.p > d; the border runs exactly along the plane"""
    n = hd.nz(V(n, float)); out = []; cut = []
    for q in Q:
        P = [np.asarray(p, float) for p in q['p']]; s = [float(p @ n) - d for p in P]
        if max(s) <= 0: out.append(q); continue
        if min(s) > 0: out.append(_dead(q)); continue
        A, B, c = _clip(P, s)
        for part, dead in ((A, False), (B, True)):
            if len(part) < 3: continue
            for tr in _tris(part):
                f = dict(q); f['p'] = [tuple(p) for p in tr]; f['c'] = np.mean(tr, 0); out.append(_dead(f) if dead else f)
        if c is not None: cut.append(c)
    return out, np.array(cut, float).reshape(-1, 2, 3)
def edges(Q, step=1, only_dead=True):
    seen = {}
    for q in Q[::step]:
        if only_dead and not q.get('dead'): continue
        P = q['p']; n = len(P)
        for i in range(n):
            a, b = tuple(np.round(P[i], 4)), tuple(np.round(P[(i + 1) % n], 4))
            if a != b: seen.setdefault((min(a, b), max(a, b)), 0)
    return np.array([[a, b] for a, b in seen], float).reshape(-1, 2, 3)
def wires(segs, col=DEADWIRE): return segs, np.tile(np.array(col, float), (len(segs), 1))
# ======================= the wall =======================
def _quad(P, col=BLACK):
    f = hd.face([tuple(p) for p in P], col, emit=True)
    if f is not None: f['wind'] = None; f['mat'] = None; f['nobias'] = True
    return f
class Wall:
    """a towering front of nothing. height grows with the distance so that no sky shows over it; ground = y 0"""
    def __init__(self, path, seed=0, cell=0.55, h0=5.2, amp=0.16, far=12.0):
        self.P = np.asarray(path, float); self.seed = seed; self.amp = amp; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))]; self.s = s
        st = [0.0]
        while st[-1] < s[-1]: st.append(st[-1] + cell * (1 + 0.35 * max(0.0, st[-1] - far) / cell * 0.35))
        st[-1] = s[-1]; self.S = np.array(st); self.X = np.interp(self.S, s, self.P[:, 0]); self.Z = np.interp(self.S, s, self.P[:, 1])
        tx, tz = np.gradient(self.X, self.S), np.gradient(self.Z, self.S); l = np.hypot(tx, tz) + 1e-9; self.nx, self.nz = -tz / l, tx / l        # left normal = the living side
        ys = [0.0]
        while ys[-1] < h0 + 14: ys.append(ys[-1] + cell * (1 + max(0.0, ys[-1] - 3.5) * 0.35))
        self.Y = np.array(ys)
    def side(self, C):
        C = np.asarray(C, float).reshape(-1, 3); best = np.full(len(C), 1e9); sg = np.ones(len(C))
        for (x0, z0), (x1, z1) in zip(self.P[:-1], self.P[1:]):
            dx, dz = x1 - x0, z1 - z0; L2 = dx * dx + dz * dz; u = np.clip(((C[:, 0] - x0) * dx + (C[:, 2] - z0) * dz) / L2, 0, 1); ex, ez = C[:, 0] - x0 - u * dx, C[:, 2] - z0 - u * dz; d = np.hypot(ex, ez)
            m = d < best - 1e-9; best = np.where(m, d, best); sg = np.where(m, np.sign(dx * ez - dz * ex + 1e-12), sg)
        return best * sg
    def grid(self, t):
        i, j = np.meshgrid(np.arange(len(self.S)), np.arange(len(self.Y)), indexing='ij'); h = hsh(i, j, self.seed)
        b = self.amp * (h - 0.35) + 0.09 * np.sin(1.7 * self.S[:, None] + 1.3 * self.Y[None] - 2.4 * t) + 0.05 * np.sin(5.0 * t + 9 * h); b = np.maximum(b, -0.05)
        return np.stack([self.X[:, None] + self.nx[:, None] * b, np.broadcast_to(self.Y[None], b.shape), self.Z[:, None] + self.nz[:, None] * b], -1), h
    def cubes(self, t, n=26, smax=9.0):
        """loose voxels that break off the front edge towards the living side, step by step (no smooth drift: a glitch)"""
        out = []
        for k in range(n):
            ph = t * 1.6 + float(hsh(k, 3, self.seed)) * 3; c = math.floor(ph); u = ph - c; s = float(hsh(k, c, self.seed + 1)) * min(smax, self.s[-1]); y = 0.15 + 3.2 * float(hsh(k, c, self.seed + 2)); r = 0.04 + 0.07 * float(hsh(k, c, self.seed + 4))
            x, z, nx, nz_ = (np.interp(s, self.S, a) for a in (self.X, self.Z, self.nx, self.nz)); o = 0.10 + 0.42 * math.floor(u * 6) / 6; r *= 1 - 0.6 * u; out.append((V((x + nx * o, y + 0.25 * math.floor(u * 6) / 6, z + nz_ * o)), r))
        return out
    def faces(self, t):
        G, _ = self.grid(t); Q = []; a, b = G.shape[:2]
        for i in range(a - 1):
            for j in range(b - 1): f = _quad([G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]); Q.append(f) if f is not None else None
        for c, r in self.cubes(t):
            for f in hd.bx(c, np.eye(3), (r, r, r), BLACK): f['emit'] = True; f['mat'] = None; f['nobias'] = True; Q.append(f)
        return Q
    def wires(self, t):
        G, h = self.grid(t); a, b = G.shape[:2]; pulse = np.maximum(0, 1 - np.abs(((self.Y[None] * 0.55 + 0.23 * self.S[:, None] - 1.5 * t) % 3.0) - 0.35) / 0.35)     # a scan line climbs the wall
        k = np.clip(0.30 + 0.45 * h + 0.9 * pulse, 0, 1.25)
        S1 = np.stack([G[:-1], G[1:]], 2).reshape(-1, 2, 3); k1 = k[:-1].reshape(-1); S2 = np.stack([G[:, :-1], G[:, 1:]], 2).reshape(-1, 2, 3); k2 = k[:, :-1].reshape(-1)
        dg = hsh(*np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'), self.seed + 9) > 0.72; S3 = np.stack([G[:-1, :-1], G[1:, 1:]], 2)[dg]; k3 = k[:-1, :-1][dg] * 0.8                        # some cells show their triangle
        S_ = np.concatenate([S1, S2, S3]); K = np.concatenate([k1, k2, k3]); C = np.where(K[:, None] <= 1, np.array(DEEP) + (np.array(LINE_B) - np.array(DEEP)) * np.minimum(1, K)[:, None] ** 1.8, np.array(LINE_W))
        g0 = S1[::b]; S_ = np.concatenate([S_, np.stack([G[:-1, 0], G[1:, 0]], 1)]); C = np.concatenate([C, np.tile(np.array(LINE_W, float), (a - 1, 1))])                                                  # the bright foot line on the ground
        cs = [edges(hd.bx(c, np.eye(3), (r, r, r), BLACK), only_dead=False) for c, r in self.cubes(t)]
        if cs: cc = np.concatenate(cs); S_ = np.concatenate([S_, cc]); C = np.concatenate([C, np.tile(np.array(LINE_B, float), (len(cc), 1))])
        return S_, C
_GHOST = None
def deep_grid(cx, cz, t, r=16, y=-0.35, ghosts=()):
    """the unrendered world inside the black: a ground grid that runs to the horizon + the outlines of erased houses"""
    x0, z0 = math.floor(cx), math.floor(cz); L = []; K = []
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            p = V((x0 + i, y, z0 + j), float)
            if hsh(x0 + i, z0 + j, 5) < 0.93: L.append((p, p + V((1.0, 0, 0)))); K.append(math.hypot(i, j))
            if hsh(x0 + i, z0 + j, 6) < 0.93: L.append((p, p + V((0, 0, 1.0)))); K.append(math.hypot(i, j))
    S_ = np.array(L); K = np.array(K); C = np.array(DEEP, float)[None] * np.clip(1.25 - K / r, 0.12, 1)[:, None] * 1.15
    for g in ghosts: S_ = np.concatenate([S_, g]); C = np.concatenate([C, np.tile(np.array(LINE, float) * (0.62 + 0.18 * math.sin(3 * t + len(g))), (len(g), 1))])
    return S_, C
def ghost_house(c, w=3.6, d=3.0, h=2.6):
    x, z = c; P = [V((x + sx * w / 2, y, z + sz * d / 2)) for y in (0.0, h) for sz in (-1, 1) for sx in (-1, 1)]; r = [V((x + s * w / 2, h + 1.4, z)) for s in (-1, 1)]
    E = [(0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4), (0, 4), (1, 5), (2, 6), (3, 7)]; L = [(P[a], P[b]) for a, b in E] + [(P[4], r[0]), (P[6], r[0]), (P[5], r[1]), (P[7], r[1]), (r[0], r[1])]
    L += [(V((x - 0.4, 0, z - d / 2)), V((x - 0.4, 1.8, z - d / 2))), (V((x + 0.4, 0, z - d / 2)), V((x + 0.4, 1.8, z - d / 2))), (V((x - 0.4, 1.8, z - d / 2)), V((x + 0.4, 1.8, z - d / 2)))]; return np.array(L, float)
def tendril(pts, r0=0.10, r1=0.02, t=0.0, n=6):
    """a black tentacle through pts (Catmull-Rom), hexagonal, with its own bright wire cage"""
    P = [V(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; C = []
    for i in range(1, len(P) - 2):
        for u in np.linspace(0, 1, 5)[:-1]: a, b, c, d = P[i - 1:i + 3]; C.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    C.append(P[-2]); m = len(C); R = []; up = V((0.12, 1.0, 0.07))
    for i, c in enumerate(C):
        d = hd.nz(C[min(m - 1, i + 1)] - C[max(0, i - 1)]); u = hd.nz(up - d * float(up @ d)); w = np.cross(d, u); r = (r0 + (r1 - r0) * i / (m - 1)) * (1 + 0.22 * math.sin(7 * t - 1.3 * i)); R.append([c + r * (u * math.cos(2 * PI * k / n) + w * math.sin(2 * PI * k / n)) for k in range(n)])
    R = np.array(R); Q = [f for i in range(m - 1) for k in range(n) if (f := _quad([R[i, k], R[i, (k + 1) % n], R[i + 1, (k + 1) % n], R[i + 1, k]])) is not None]
    S_ = np.concatenate([np.stack([R, np.roll(R, -1, 1)], 2).reshape(-1, 2, 3), np.stack([R[:-1], R[1:]], 2).reshape(-1, 2, 3)]); i = np.r_[np.repeat(np.arange(m), n), np.repeat(np.arange(m - 1), n)]
    k = 0.55 + 0.45 * np.sin(1.1 * i - 9 * t); return Q, (S_, np.array(LINE) + (np.array(LINE_W, float) - np.array(LINE)) * np.clip(k, 0, 1)[:, None])
# ======================= the wire pass =======================
def draw_wires(fr, groups, deep=(), slack=1.025):
    """1-pixel lines on the native low-res picture; `groups` are z-tested, `deep` shows only through black void pixels"""
    img = np.asarray(fr.img).astype(np.float32).copy(); H, W = img.shape[:2]; zb = fr.zb; cx, cy, cz, ca, sa, cp, sp, f = fr.vi
    hole = (img.max(2) <= 14) & (zb > 0) if len(deep) else None
    for gs, isdeep in ((deep, True), (groups, False)):
        for S_, C in gs:
            if len(S_) == 0: continue
            d = S_ - V((cx, cy, cz)); X = ca * d[..., 0] - sa * d[..., 2]; Zr = sa * d[..., 0] + ca * d[..., 2]; Y = cp * d[..., 1] - sp * Zr; Z = sp * d[..., 1] + cp * Zr; zn = 0.12
            ok = Z.max(1) > zn; X, Y, Z, C_ = X[ok], Y[ok], Z[ok], np.asarray(C, float)[ok]
            for e in (0, 1):                                                       # near clip
                m = Z[:, e] < zn
                if m.any(): u = (zn - Z[m, e]) / (Z[m, 1 - e] - Z[m, e]); X[m, e] += (X[m, 1 - e] - X[m, e]) * u; Y[m, e] += (Y[m, 1 - e] - Y[m, e]) * u; Z[m, e] = zn
            sx = W / 2 + f * X / Z; sy = H / 2 - f * Y / Z; ok = (sx.max(1) >= 0) & (sx.min(1) < W) & (sy.max(1) >= 0) & (sy.min(1) < H); sx, sy, Z, C_ = sx[ok], sy[ok], Z[ok], C_[ok]
            if len(sx) == 0: continue
            n = np.minimum(1500, np.ceil(np.maximum(np.abs(sx[:, 1] - sx[:, 0]), np.abs(sy[:, 1] - sy[:, 0]))).astype(int) + 1); idx = np.repeat(np.arange(len(n)), n); st = np.repeat(np.cumsum(n) - n, n); u = (np.arange(n.sum()) - st) / np.maximum(1, n[idx] - 1)
            x = np.floor(sx[idx, 0] + (sx[idx, 1] - sx[idx, 0]) * u).astype(int); y = np.floor(sy[idx, 0] + (sy[idx, 1] - sy[idx, 0]) * u).astype(int); iz = 1 / Z[idx, 0] + (1 / Z[idx, 1] - 1 / Z[idx, 0]) * u
            ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); x, y, iz, idx = x[ok], y[ok], iz[ok], idx[ok]; ok = hole[y, x] if isdeep else iz * slack >= zb[y, x]; x, y, iz, idx = x[ok], y[ok], iz[ok], idx[ok]
            c = C_[idx] * np.clip(1.25 - 0.035 / np.maximum(iz, 1e-3), 0.25, 1)[:, None]; np.maximum.at(img, (y, x), c)
    fr.img = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); fr.low = fr.img.copy(); return fr
# ======================= the eaten sword =======================
def eaten_sword(grip, d, up, length=0.98, k=1.25, frac=0.0):
    """the series sword (k = overall scale); its last `frac` is dead: grey, untextured, with its wireframe showing"""
    g = np.asarray(grip, float); d = hd.nz(d); Q = hd.sword((0, 0, 0), tuple(d), tuple(up), length=length / k)
    for q in Q: q['p'] = [tuple(g + k * np.asarray(p, float)) for p in q['p']]; q['c'] = g + k * np.asarray(q['c'], float)
    tag(Q, 'metal')
    if frac <= 0: return Q, []
    tip = length + 0.05 * k; Q, cut = corrupt(Q, d, float(g @ d) + tip * (1 - frac))
    for f in Q:
        if f.get('dead'): f['col'] = (104, 104, 110)
    u = hd.nz(V(up, float) - d * float(V(up, float) @ d)); s = np.cross(d, u) * 0.028 * k; L = []
    for i in range(4): a = g + d * (tip * (1 - frac) + (tip * frac - 0.07) * i / 4); b = g + d * (tip * (1 - frac) + (tip * frac - 0.07) * (i + 1) / 4); L += [(a - s, a + s), (a - s, b + s), (a - s, b - s), (a + s, b + s)]
    e = g + d * (tip - 0.07); L += [(e - s, g + d * tip), (e + s, g + d * tip)]; return Q, [(np.array(L), np.tile(np.array(LINE_B, float), (len(L), 1)))]
