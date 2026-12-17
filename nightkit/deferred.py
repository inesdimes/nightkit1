"""DEFERRED nightkit renderer (Insert Disc 2, 16 Dec 2026; written for the 60-min ps1_rainy_town_walk_1h ambient walk).

Why: nightkit.ps1.render_textured draws face by face in Python (~1-3 s a frame on a town), far too slow for 86,400 frames.
This module rasterises ALL triangles of a frame at once with numpy (bounding-box pixel samples, edge functions, a max-1/Z
z-buffer via np.maximum.at) into a G-buffer: per pixel the face id and 1/Z. Shading is then per pixel and vectorised:
world position from the depth, the face's colour / normal / material, point lights with soft pools, fog, textures sampled
in world space (triplanar, nearest = the same pixel-art look as nightkit/textures.py), decals (signs) sampled on their quad.

Same camera convention as nightkit.engine.Renderer: cam = (x, y, z, yaw, pitch), yaw 0 looks at +z, fov is HORIZONTAL,
screen x = W/2 + fpx * X / Z (the renderer's mirrored screen is kept, so sets built for nightkit read the same).

    from nightkit.deferred import Table, View, raster, world_pos
    T = Table(faces)                      # faces = nightkit face dicts (p, col, emit, n, c, optional mat / kind / grp / decal)
    v = View(cam, fov, W, H)
    fid, iz = raster(T, v, far=60.0, dyn=None)   # dyn = an extra Table for moving faces (ids continue after T)
    P = world_pos(v, iz)                  # (H, W, 3) world positions (valid where fid >= 0)
"""
import math
import numpy as np

KINDS = dict(solid=0, puddle=1, water=2, window=3, glass=4, decal=5, ground=6, foliage=7, flame=8, wet=9)


class Table:
    """faces -> flat numpy arrays. Every polygon is fanned into triangles; tri_f maps a triangle to its face index."""
    def __init__(self, faces, mats=None, id0=0):
        self.faces = faces; F = len(faces); self.F = F; self.id0 = id0
        mats = mats if mats is not None else {}
        tv = []; tf = []
        col = np.zeros((F, 3), np.float32); nrm = np.zeros((F, 3), np.float32); cen = np.zeros((F, 3), np.float32)
        emit = np.zeros(F, bool); mat = np.full(F, -1, np.int16); kind = np.zeros(F, np.int16); grp = np.full(F, -1, np.int32)
        dec = np.full(F, -1, np.int32); bias = np.zeros(F, np.float32)
        for i, q in enumerate(faces):
            P = np.asarray(q['p'], np.float32)
            for k in range(1, len(P) - 1): tv.append((P[0], P[k], P[k + 1])); tf.append(i)
            col[i] = q['col']; nrm[i] = q['n']; cen[i] = q['c']; emit[i] = bool(q['emit'])
            m = q.get('mat')
            if m is not None and m in mats: mat[i] = mats[m]
            kind[i] = KINDS.get(q.get('kind', 'solid'), 0); grp[i] = q.get('grp', -1); dec[i] = q.get('decal', -1)
            bias[i] = q.get('bias', 0.04 if q['emit'] else 0.0)
        self.tri_v = np.asarray(tv, np.float32).reshape(-1, 3, 3); self.tri_f = np.asarray(tf, np.int32)
        c = self.tri_v.mean(1); self.tri_c = c; self.tri_r = np.sqrt(((self.tri_v - c[:, None, :]) ** 2).sum(2)).max(1)
        self.col, self.nrm, self.cen, self.emit, self.mat, self.kind, self.grp, self.dec, self.bias = col, nrm, cen, emit, mat, kind, grp, dec, bias

    @staticmethod
    def concat(a, b):
        """attribute arrays of a static table + a dynamic table (ids of b follow a)"""
        if b is None: return a
        o = Table.__new__(Table); o.F = a.F + b.F
        for k in ('col', 'nrm', 'cen', 'emit', 'mat', 'kind', 'grp', 'dec', 'bias'): setattr(o, k, np.concatenate([getattr(a, k), getattr(b, k)]))
        o.faces = None; return o


class View:
    def __init__(self, cam, fov, W, H):
        self.cam = tuple(float(v) for v in cam); cx, cy, cz, yaw, pitch = self.cam
        self.W, self.H = W, H; self.fpx = W / (2 * math.tan(math.radians(fov) / 2)); self.fov = fov
        self.ca, self.sa, self.cp, self.sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
        self.pos = np.array([cx, cy, cz], np.float32)
        # camera axes in world space (right as the SCREEN shows it, up, forward)
        self.fwd = np.array([self.sa * self.cp, self.sp, self.ca * self.cp], np.float32)
    def to_cam(self, P):
        d = np.asarray(P, np.float32) - self.pos
        X = self.ca * d[..., 0] - self.sa * d[..., 2]; Zr = self.sa * d[..., 0] + self.ca * d[..., 2]
        Y = self.cp * d[..., 1] - self.sp * Zr; Z = self.sp * d[..., 1] + self.cp * Zr
        return X, Y, Z
    def project(self, P):
        """world points (..., 3) -> screen x, y, Z (Z <= 0.05 = behind)"""
        X, Y, Z = self.to_cam(P); Zs = np.maximum(Z, 0.05)
        return self.W / 2 + self.fpx * X / Zs, self.H / 2 - self.fpx * Y / Zs, Z
    def ray_dirs(self):
        """(H, W, 3) unit world directions through the pixel centres"""
        gx, gy = np.meshgrid(np.arange(self.W, dtype=np.float32) + 0.5, np.arange(self.H, dtype=np.float32) + 0.5)
        X = (gx - self.W / 2) / self.fpx; Y = -(gy - self.H / 2) / self.fpx; Z = np.ones_like(X)
        return self.cam_to_world_dir(X, Y, Z)
    def cam_to_world_dir(self, X, Y, Z):
        py = self.cp * Y + self.sp * Z; Zr = -self.sp * Y + self.cp * Z
        px = self.ca * X + self.sa * Zr; pz = -self.sa * X + self.ca * Zr
        d = np.stack([px, py, pz], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)


def world_pos(v, iz):
    """G-buffer depth (1/Z) -> world positions (H, W, 3); 0-depth pixels get the far direction * 1e3"""
    gx, gy = np.meshgrid(np.arange(v.W, dtype=np.float32) + 0.5, np.arange(v.H, dtype=np.float32) + 0.5)
    Z = np.where(iz > 0, 1.0 / np.maximum(iz, 1e-6), 1e3).astype(np.float32)
    X = (gx - v.W / 2) * Z / v.fpx; Y = -(gy - v.H / 2) * Z / v.fpx
    py = v.cp * Y + v.sp * Z; Zr = -v.sp * Y + v.cp * Z
    px = v.ca * X + v.sa * Zr; pz = -v.sa * X + v.ca * Zr
    return np.stack([px + v.pos[0], py + v.pos[1], pz + v.pos[2]], -1)


NEAR = 0.05
def _clip_near(tri):
    """one camera-space triangle (3, 3) crossing Z = NEAR -> 0, 1 or 2 triangles in front"""
    out = []
    for i in range(3):
        a = tri[i]; b = tri[(i + 1) % 3]; ina = a[2] > NEAR; inb = b[2] > NEAR
        if ina: out.append(a)
        if ina != inb: out.append(a + (b - a) * ((NEAR - a[2]) / (b[2] - a[2])))
    return [np.stack([out[0], out[k], out[k + 1]]) for k in range(1, len(out) - 1)]


def raster(T, v, far=60.0, dyn=None, chunk=1_500_000):
    """-> fid (H, W) int32 (-1 = sky), iz (H, W) float32 (1/Z, 0 = sky). dyn: Table of moving faces (ids after T)."""
    W, H = v.W, v.H
    tabs = [(T, 0)] + ([(dyn, T.F)] if dyn is not None and dyn.F else [])
    CV = []; FI = []; BI = []
    hx = W / 2 / v.fpx * 1.05; hy = H / 2 / v.fpx * 1.05
    for tb, off in tabs:
        if len(tb.tri_f) == 0: continue
        # sphere cull: behind, too far, outside the side / top planes
        X, Y, Z = v.to_cam(tb.tri_c); r = tb.tri_r
        keep = (Z > -r) & (Z - r < far) & (np.abs(X) - r * 1.5 < hx * np.maximum(Z, 0) + r) & (np.abs(Y) - r * 1.5 < hy * np.maximum(Z, 0) + r)
        ix = np.nonzero(keep)[0]
        if len(ix) == 0: continue
        Xv, Yv, Zv = v.to_cam(tb.tri_v[ix]); cv = np.stack([Xv, Yv, Zv], -1)       # (n, 3, 3)
        fi = tb.tri_f[ix] + off; bi = tb.bias[tb.tri_f[ix]]
        CV.append(cv); FI.append(fi); BI.append(bi)
    fid = np.full(H * W, -1, np.int32); zb = np.zeros(H * W, np.float32)
    if not CV: return fid.reshape(H, W), zb.reshape(H, W)
    cv = np.concatenate(CV); fi = np.concatenate(FI); bi = np.concatenate(BI)
    zmin = cv[:, :, 2].min(1); zmax = cv[:, :, 2].max(1)
    ok = zmax > NEAR; cv, fi, bi, zmin = cv[ok], fi[ok], bi[ok], zmin[ok]
    cross = zmin <= NEAR
    if cross.any():
        extra = []; ef = []; eb = []
        for t_, f_, b_ in zip(cv[cross], fi[cross], bi[cross]):
            for nt in _clip_near(t_): extra.append(nt); ef.append(f_); eb.append(b_)
        cv = np.concatenate([cv[~cross]] + ([np.asarray(extra, np.float32)] if extra else []))
        fi = np.concatenate([fi[~cross], np.asarray(ef, np.int32)]); bi = np.concatenate([bi[~cross], np.asarray(eb, np.float32)])
    Z = cv[:, :, 2]
    sx = W / 2 + v.fpx * cv[:, :, 0] / Z; sy = H / 2 - v.fpx * cv[:, :, 1] / Z
    izv = 1.0 / np.maximum(Z - np.where(Z > 0.3, bi[:, None], 0.0), 0.02)
    x0 = np.maximum(0, np.ceil(sx.min(1) - 0.5)).astype(np.int32); x1 = np.minimum(W - 1, np.floor(sx.max(1) - 0.5)).astype(np.int32)
    y0 = np.maximum(0, np.ceil(sy.min(1) - 0.5)).astype(np.int32); y1 = np.minimum(H - 1, np.floor(sy.max(1) - 0.5)).astype(np.int32)
    wd = x1 - x0 + 1; ht = y1 - y0 + 1
    area2 = (sx[:, 1] - sx[:, 0]) * (sy[:, 2] - sy[:, 0]) - (sx[:, 2] - sx[:, 0]) * (sy[:, 1] - sy[:, 0])
    ok = (wd > 0) & (ht > 0) & (np.abs(area2) > 1e-7)
    if not ok.any(): return fid.reshape(H, W), zb.reshape(H, W)
    sx, sy, izv, fi, x0, y0, wd, ht, area2 = sx[ok], sy[ok], izv[ok], fi[ok], x0[ok], y0[ok], wd[ok], ht[ok], area2[ok]
    # barycentric planes: w_k(gx, gy) = A_k gx + B_k gy + C_k ; depth plane the same way
    inv = 1.0 / area2
    def edge(i, j):                      # weight of the vertex opposite edge (i, j)
        A = (sy[:, i] - sy[:, j]) * inv; B = (sx[:, j] - sx[:, i]) * inv; C = (sx[:, i] * sy[:, j] - sx[:, j] * sy[:, i]) * inv
        return A, B, C
    A0, B0, C0 = edge(1, 2); A1, B1, C1 = edge(2, 0); A2, B2, C2 = edge(0, 1)
    AZ = A0 * izv[:, 0] + A1 * izv[:, 1] + A2 * izv[:, 2]; BZ = B0 * izv[:, 0] + B1 * izv[:, 1] + B2 * izv[:, 2]
    CZ = C0 * izv[:, 0] + C1 * izv[:, 1] + C2 * izv[:, 2]
    cnt = (wd * ht).astype(np.int64); cum = np.cumsum(cnt)
    lo = 0; n = len(cnt)
    while lo < n:
        base = cum[lo - 1] if lo else 0
        hi = int(np.searchsorted(cum, base + chunk, side='right')); hi = max(hi, lo + 1)
        c = cnt[lo:hi]; tot = int(c.sum()); idx = np.repeat(np.arange(lo, hi, dtype=np.int32), c)
        st = np.cumsum(c) - c; loc = np.arange(tot, dtype=np.int64) - np.repeat(st, c)
        w_ = wd[idx]; px = x0[idx] + (loc % w_).astype(np.int32); py = y0[idx] + (loc // w_).astype(np.int32)
        gx = px.astype(np.float32) + 0.5; gy = py.astype(np.float32) + 0.5
        e = -1e-5
        m = (A0[idx] * gx + B0[idx] * gy + C0[idx] >= e)
        m &= (A1[idx] * gx + B1[idx] * gy + C1[idx] >= e)
        m &= (A2[idx] * gx + B2[idx] * gy + C2[idx] >= e)
        idx, px, py, gx, gy = idx[m], px[m], py[m], gx[m], gy[m]
        d = (AZ[idx] * gx + BZ[idx] * gy + CZ[idx]).astype(np.float32)
        pix = py * W + px
        np.maximum.at(zb, pix, d)
        win = d >= zb[pix]
        fid[pix[win]] = fi[idx[win]]
        lo = hi
    return fid.reshape(H, W), zb.reshape(H, W)


def sample_world_tex(tex, rep, P, N, kind_axis=None):
    """triplanar nearest sampling of a (n, n) luminance map that repeats every `rep` metres; P, N (m, 3) -> (m,)"""
    n = tex.shape[0]; ax = np.argmax(np.abs(N), 1)
    u = np.where(ax == 1, P[:, 0], np.where(ax == 0, P[:, 2], P[:, 0]))
    vv = np.where(ax == 1, P[:, 2], -P[:, 1])
    k = n / rep
    return tex[np.floor(vv * k).astype(np.int64) % n, np.floor(u * k).astype(np.int64) % n]
