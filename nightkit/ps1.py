"""PS1 mode: a drop-in for zraster.zrender() that draws the way the PlayStation GPU/GTE did.

What it adds over zrender (flat colour per face, sub-pixel exact):
  1. vertex snapping  - projected vertices land on whole pixels (no sub-pixel precision) -> the PS1 "wobble" when the camera moves
  2. affine textures  - every face gets a small 4-bit texture, UVs interpolated linearly in SCREEN space (no perspective
                        correction) -> textures bend along the triangle diagonal on near faces; nearest sampling, no mipmaps
  3. Gouraud shading  - lighting + fog per VERTEX, colour interpolated across the triangle (affine, like the hardware);
                        vertex normals are averaged with the neighbouring faces inside one layer (crease angle `crease`)
  4. optional near_drop - a polygon with a vertex closer than near_drop metres is dropped instead of clipped (PS1 holes)
Kept on purpose: the per-pixel depth buffer (the PS1 had none, it sorted polygons into an ordering table; our HD figures
interpenetrate, so a sort would show their insides - pass sort=True to get the real ordering-table behaviour).
Colour depth (15-bit + ordered dither) stays in post.ps1(), as before.

Faces have no UVs, so each face gets its own planar UVs (origin = first vertex, axes = first edge + its in-plane normal):
the texture moves with the face, so walking figures do not "swim". Same signature/returns as zrender."""
import math
import numpy as np
from PIL import Image

def clamp(v, a, b): return a if v < a else (b if v > b else v)

def _value_noise(n, cells, rng):
    g = rng.random((cells + 1, cells + 1)); g[-1] = g[0]; g[:, -1] = g[:, 0]          # wraps
    x = np.arange(n) * cells / n; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f)[None, :] + g[i][:, i + 1] * f[None, :]
    b = g[i + 1][:, i] * (1 - f)[None, :] + g[i + 1][:, i + 1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]

def make_texture(n=64, seed=7, contrast=1.0, levels=16, fine=False):
    """Greyscale detail texture around 1.0 (multiplies the lit colour), tiling, quantized to `levels` (a 4-bit CLUT).
    fine=True: high-frequency grain only (no blotches), so faces with different UV offsets do not read as patches."""
    r = np.random.default_rng(seed)
    if fine: v = 0.5 * _value_noise(n, 16, r) + 0.5 * _value_noise(n, 32, r)
    else: v = 0.55 * _value_noise(n, 4, r) + 0.30 * _value_noise(n, 8, r) + 0.15 * _value_noise(n, 16, r)
    v = (v - v.mean()) / (v.std() + 1e-9)
    if not fine: speck = r.random((n, n)); v -= 1.6 * (speck > 0.965); v += 0.9 * (speck < 0.02)     # grit
    v = np.clip(v, -2.2, 2.2) / 2.2
    v = np.round((v * 0.5 + 0.5) * (levels - 1)) / (levels - 1) * 2 - 1
    return (1.0 + 0.16 * contrast * v).astype(np.float32)

TEX_ENV = make_texture(seed=7, contrast=1.0)       # static sets: ground, rocks, walls
TEX_FIG = make_texture(seed=11, contrast=0.35, fine=True)   # closed surfaces (HD figures): fine grain, soft

def _vertex_normals(Q, crease):
    """Per face, per vertex normal: average of the face normals at the same point (within `crease` degrees)."""
    cc = math.cos(math.radians(crease)); acc = {}
    keys = []
    for q in Q:
        ks = [(round(p[0] * 500), round(p[1] * 500), round(p[2] * 500)) for p in q['p']]; keys.append(ks)
        w = q.get('wind'); n = q['n']
        for k in ks: acc.setdefault(k, []).append(n)
    out = []
    for q, ks in zip(Q, keys):
        n0 = q['n']; vn = []
        for k in ks:
            L = acc[k]
            if len(L) == 1: vn.append(n0); continue
            s = np.zeros(3)
            for m in L:
                if float(m @ n0) >= cc: s += m
            vn.append(s / (np.linalg.norm(s) + 1e-9))
        out.append(vn)
    return out

def ps1render(R, cam, layers, lights=(), fov=70, fog_start=4, fog_end=24, ambient=0.06, shake=(0, 0), bias=None, cull=True,
              return_z=False, textures=True, texel=0.035, smooth=True, crease=55, snap=1.0, near_drop=None, sort=False,
              tex_env=None, tex_fig=None, flat=False, persp=False, mats=False, world_uv=()):
    """Clean textured mode (10 Dec, Enes keeps the clean look): snap=0, smooth=False, flat=True, persp=True, mats=True ->
    exactly the zrender picture + per-material hand-drawn textures (nightkit/textures.py, faces tagged q['mat']).
    world_uv: layer indices whose UVs come from world position (static sets: the pattern runs on across tiles)."""
    if mats:
        from nightkit.textures import LIB, N as TN
    W, H = R.W, R.H; vi = R.view(cam, fov); cx, cy, cz, ca, sa, cp, sp, fpx = vi
    fog = np.array(R.fog, float)
    img = np.empty((H, W, 3)); img[:] = fog
    zb = np.zeros((H, W))
    camp = np.array([cx, cy, cz])
    LP = [(np.array(lp, float), np.array(lc, float) / 255.0, li) for lp, lc, li in lights]
    TE = TEX_ENV if tex_env is None else tex_env; TF = TEX_FIG if tex_fig is None else tex_fig
    tris = []                                       # sort=True: (depth, ...) drawn back to front at the end
    for li_, Q in enumerate(layers):
        lb = bias[li_] if bias else 1.0
        VN = _vertex_normals(Q, crease) if smooth else None
        for fi, q in enumerate(Q):
            w = q.get('wind')
            if cull and w is not None and w * float(np.dot(q['n'], camp - q['c'])) <= 0: continue
            P = np.asarray(q['p'], float); nv = len(P)
            d = P - camp
            X = ca * d[:, 0] - sa * d[:, 2]; Zr = sa * d[:, 0] + ca * d[:, 2]; Y = cp * d[:, 1] - sp * Zr; Z = sp * d[:, 1] + cp * Zr
            if Z.max() <= 0.04: continue
            if near_drop is not None and Z.min() < near_drop: continue
            emit = q['emit']
            # --- per-vertex colour (Gouraud): lighting + fog at each vertex -------------------------------------------
            base = np.array(q['col'], float)
            if emit: cols = np.repeat(base[None], nv, 0)
            elif flat:                                                              # zrender's colour, once per face
                wc, nrm = q['c'], q['n']; l = np.array([ambient] * 3)
                for (lp, lc, li) in LP:
                    dv = lp - wc; dd = float(dv @ dv); ld = dv / math.sqrt(dd + 1e-9)
                    l = l + li / (1 + dd * 0.18) * (0.3 + 0.7 * abs(float(nrm @ ld))) * lc
                cols = np.repeat((base * np.minimum(1.6, l))[None], nv, 0)
            else:
                ns = VN[fi] if smooth else [q['n']] * nv
                cols = np.empty((nv, 3))
                for k in range(nv):
                    l = np.array([ambient] * 3)
                    for (lp, lc, li) in LP:
                        dv = lp - P[k]; dd = float(dv @ dv); ld = dv / math.sqrt(dd + 1e-9)
                        l = l + li / (1 + dd * 0.18) * (0.3 + 0.7 * abs(float(ns[k] @ ld))) * lc
                    cols[k] = base * np.minimum(1.6, l)
            dist = np.sqrt((d * d).sum(1))
            if flat: dist = np.repeat(math.sqrt(float(((q['c'] - camp) ** 2).sum())), nv)
            fg = np.clip((dist - fog_start) / (fog_end - fog_start), 0, 1) * (0.5 if emit else 1)
            cols = np.clip(cols + (fog - cols) * fg[:, None], 0, 255)
            # --- planar UVs in texels, fixed to the face ----------------------------------------------------------------
            if mats:
                m_ = q.get('mat'); tex = None; uv = np.zeros((nv, 2))
                if m_ in LIB and not emit:
                    tex, rep_ = LIB[m_]; tpx = rep_ / TN
                    if li_ in world_uv:                                             # triplanar: drop the normal's main axis
                        ax = int(np.argmax(np.abs(q['n'])))
                        uv = P[:, [0, 2]] if ax == 1 else np.stack([P[:, 2] if ax == 0 else P[:, 0], -P[:, 1]], 1)
                        uv = uv / tpx                                                 # ground: (x, z); walls: (along, down)
                    else:
                        e1 = P[1] - P[0]; e1 = e1 / (np.linalg.norm(e1) + 1e-9); e2 = np.cross(q['n'], e1)
                        uv = np.stack([(P - P[0]) @ e1, (P - P[0]) @ e2], 1) / tpx
            elif textures and not emit:
                e1 = P[1] - P[0]; e1 = e1 / (np.linalg.norm(e1) + 1e-9); e2 = np.cross(q['n'], e1)
                off = ((fi * 2654435761 + int(base.sum()) * 97) % 4096)
                uv = np.stack([(P - P[0]) @ e1, (P - P[0]) @ e2], 1) / texel + np.array([off % 64, off // 64])
                tex = TF if w is not None else TE
            else: uv = np.zeros((nv, 2)); tex = None
            A = np.concatenate([np.stack([X, Y, Z], 1), cols, uv], 1)                # (persp: UVs divided by Z after the clip)             # attributes clipped together
            # --- near clip (the PS1 GTE did not clip, but drop-only is opt-in via near_drop) ---------------------------
            out = []; zn = 0.04
            for i in range(nv):
                a = A[i]; b = A[(i + 1) % nv]; ina = a[2] > zn; inb = b[2] > zn
                if ina: out.append(a)
                if ina != inb: out.append(a + (b - a) * ((zn - a[2]) / (b[2] - a[2])))
            if len(out) < 3: continue
            O = np.array(out)
            sx = W / 2 + fpx * O[:, 0] / O[:, 2] + shake[0]; sy = H / 2 - fpx * O[:, 1] / O[:, 2] + shake[1]
            if snap: sx = np.round(sx / snap) * snap; sy = np.round(sy / snap) * snap      # 1. vertex snapping
            if sx.max() < 0 or sx.min() > W or sy.max() < 0 or sy.min() > H: continue
            pz = 1.0 / O[:, 2] if persp else None                                     # true 1/Z for perspective-correct UVs
            iz = 1.0 / (O[:, 2] - (0.08 if emit and not q.get('nobias') and O[:, 2].min() > 0.12 else 0.0)) * lb
            for k in range(1, len(O) - 1):                                         # fan -> triangles (affine per triangle)
                idx = (0, k, k + 1)
                t = (sx[list(idx)], sy[list(idx)], iz[list(idx)], O[list(idx), 3:6], O[list(idx), 6:8], tex,
                     None if pz is None else pz[list(idx)])
                if sort: tris.append((-float(O[:, 2].mean()), t))
                else: _raster(img, zb, W, H, *t, ztest=True)
    if sort:
        tris.sort(key=lambda x: x[0])
        for _, t in tris: _raster(img, zb, W, H, *t, ztest=False)
    if return_z: return Image.fromarray(np.round(img).astype(np.uint8)), vi, zb
    return Image.fromarray(np.round(img).astype(np.uint8)), vi

def render_textured(R, cam, layers, lights=(), world_uv=(0,), **kw):
    """DEFAULT for new shorts (Enes, 10 Dec 2026): the clean zrender picture + hand-drawn material textures.
    Same call and returns as zrender. Faces are textured when they carry q['mat'] (hd.human and the series knight tag themselves;
    tag other assets with textures.tag / tag_nearest in the asset code). world_uv: layer indices of static sets (pattern runs on)."""
    return ps1render(R, cam, layers, lights, snap=0, smooth=False, flat=True, persp=True, mats=True, textures=False,
                     world_uv=world_uv, **kw)

def _raster(img, zb, W, H, sx, sy, iz, col, uv, tex, pz=None, ztest=True):
    x0 = max(0, int(math.floor(sx.min()))); x1 = min(W, int(math.ceil(sx.max())) + 1)
    y0 = max(0, int(math.floor(sy.min()))); y1 = min(H, int(math.ceil(sy.max())) + 1)
    if x0 >= x1 or y0 >= y1: return
    area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
    if abs(area) < 1e-9: return                                                    # snapped to nothing: PS1 drops it too
    gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    w0 = ((sx[1] - gx) * (sy[2] - gy) - (sx[2] - gx) * (sy[1] - gy)) / area
    w1 = ((sx[2] - gx) * (sy[0] - gy) - (sx[0] - gx) * (sy[2] - gy)) / area
    w2 = 1.0 - w0 - w1
    m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
    if not m.any(): return
    d = w0 * iz[0] + w1 * iz[1] + w2 * iz[2]
    sub = zb[y0:y1, x0:x1]
    if ztest: m &= d > sub
    if not m.any(): return
    w0, w1, w2 = w0[m], w1[m], w2[m]
    c = w0[:, None] * col[0] + w1[:, None] * col[1] + w2[:, None] * col[2]       # 3. Gouraud, affine
    if tex is not None:
        if pz is None:
            u = w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]; v = w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]   # 2. affine UV
        else:                                                                       # perspective-correct (clean mode)
            q0, q1, q2 = w0 * pz[0], w1 * pz[1], w2 * pz[2]; qs = q0 + q1 + q2
            u = (q0 * uv[0, 0] + q1 * uv[1, 0] + q2 * uv[2, 0]) / qs; v = (q0 * uv[0, 1] + q1 * uv[1, 1] + q2 * uv[2, 1]) / qs
        n = tex.shape[0]
        c = c * tex[np.floor(v).astype(int) % n, np.floor(u).astype(int) % n][:, None]   # nearest, wrap, no mip
    sub[m] = d[m] if ztest else np.maximum(sub[m], d[m])
    img[y0:y1, x0:x1][m] = np.clip(c, 0, 255)
