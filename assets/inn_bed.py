"""TINY INN BED - a wooden bed one size too small, with a mattress that gives way under a body, a pillow, a patchwork QUILT that is laid over
whatever lies there, and a nightstand (Insert Disc 2, 29 Dec 2026; inn_sleep_cure).
    from assets.inn_bed import Bed, nightstand
    B = Bed(pos=(x, z), yaw)                    # local +z = towards the pillow, +x = the near (camera) side = the RIGHT side of a sleeper on his belly
    B.frame()                                   # static wood
    B.mattress(V_, dip)                         # height field: never above the lowest body vertex (no clipping), dip = landing squash (m)
    B.quilt(V_, e, lift, s_max)                 # patchwork cloth from the far edge to s = e, always above every body vertex under it (tents over arrows)
V_ = (n, 3) world vertices of the sleeper (+ arrows). s = across the bed (+ = the camera / near side), v = along it."""
import math
import numpy as np
from nightkit import hd
from scenes import kit

PI = math.pi
W2, L2, TOP, HEAD_H, FOOT_H = 0.41, 0.74, 0.50, 0.70, 0.52                                # half width / length, mattress top, board heights
WOOD = (150, 98, 54); WOOD_D = (116, 74, 40); WOOD_L = (178, 122, 70); SHEET = (196, 182, 158); SHEET_D = (180, 165, 140); PILLOW = (214, 206, 190)
PATCH = ((186, 62, 52), (232, 186, 92), (74, 118, 128), (214, 130, 66), (120, 146, 86), (226, 208, 172))

class Bed:
    def __init__(self, pos, yaw):
        self.o = np.array([pos[0], 0.0, pos[1]], float); self.yaw = yaw; self.R = hd.Ry(yaw)     # local z -> along the bed (pillow), local x -> across
        self._f = None
    def w(self, p): return self.o + self.R @ np.asarray(p, float)
    def l(self, V_): return (np.asarray(V_, float) - self.o) @ self.R
    def _b(self, x0, x1, y0, y1, z0, z1, c, m='wood'):
        return kit.retag(hd.bx(self.w(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), self.R, ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), c), {}, m)
    def frame(self):
        if self._f is None:
            Q = []; b = self._b
            for z, h in ((L2 + 0.03, HEAD_H), (-L2 - 0.03, FOOT_H)):
                for sx in (-1, 1): Q += b(sx * W2 - 0.045, sx * W2 + 0.045, 0, h + 0.05, z - 0.045, z + 0.045, WOOD_D); Q += kit.retag(hd.ellip(self.w((sx * W2, h + 0.08, z)), self.R, (0.05, 0.05, 0.05), 8, 5, WOOD_L), {}, 'wood')
                Q += b(-W2, W2, 0.24, h - 0.03, z - 0.022, z + 0.022, WOOD); Q += b(-W2, W2, h - 0.05, h, z - 0.032, z + 0.032, WOOD_L)
            for sx in (-1, 1): Q += b(sx * (W2 + 0.02) - 0.02, sx * (W2 + 0.02) + 0.02, 0.22, 0.36, -L2, L2, WOOD)
            Q += b(-W2 + 0.02, W2 - 0.02, 0.2, 0.24, -L2, L2, WOOD_D); self._f = Q
        return list(self._f)
    # ---- mattress + pillow
    NX, NZ = 13, 25
    def _surface(self, V_, dip):
        xs = np.linspace(-W2, W2, self.NX); zs = np.linspace(-L2, L2, self.NZ); X, Z = np.meshgrid(xs, zs, indexing='ij'); H = np.full(X.shape, TOP)
        f = lambda a, c, w, s: 1 / (1 + np.exp((np.abs(a - c) - w) / s))
        H = H + 0.085 * f(X, 0, 0.29, 0.018) * f(Z, L2 - 0.2, 0.14, 0.018)
        if dip: H = H - dip * np.exp(-(X / 0.3) ** 2 - ((Z - 0.1) / 0.5) ** 2)
        if V_ is not None and len(V_):
            L = self.l(V_); m = (np.abs(L[:, 0]) < W2 + 0.05) & (np.abs(L[:, 2]) < L2 + 0.05) & (L[:, 1] < TOP + 0.16); L = L[m]
            if len(L):
                ix = np.clip(np.round((L[:, 0] + W2) / (2 * W2) * (self.NX - 1)).astype(int), 0, self.NX - 1); iz = np.clip(np.round((L[:, 2] + L2) / (2 * L2) * (self.NZ - 1)).astype(int), 0, self.NZ - 1)
                D = np.full(H.shape, 9.0); np.minimum.at(D, (ix, iz), L[:, 1] - 0.012)
                E = D.copy()                                                                      # one cell around too: a face between two nodes stays under him
                E[1:] = np.minimum(E[1:], D[:-1]); E[:-1] = np.minimum(E[:-1], D[1:]); D2 = E.copy(); E[:, 1:] = np.minimum(E[:, 1:], D2[:, :-1]); E[:, :-1] = np.minimum(E[:, :-1], D2[:, 1:])
                H = np.minimum(H, np.maximum(E, 0.30))
        return xs, zs, H
    def mattress(self, V_=None, dip=0.0):
        xs, zs, H = self._surface(V_, dip); Q = []; R, o = self.R, self.o; P = lambda x, y, z: tuple(o + R @ np.array([x, y, z]))
        for i in range(self.NX - 1):
            for j in range(self.NZ - 1):
                pil = abs((xs[i] + xs[i + 1]) / 2) < 0.31 and zs[j] > L2 - 0.37 and zs[j + 1] < L2 - 0.03
                Q.append(kit.q([P(xs[i], H[i, j], zs[j]), P(xs[i], H[i, j + 1], zs[j + 1]), P(xs[i + 1], H[i + 1, j + 1], zs[j + 1]), P(xs[i + 1], H[i + 1, j], zs[j])],
                               PILLOW if pil else (SHEET if (j // 2) % 2 else SHEET_D), mat='cloth'))
        for i, x in ((0, -W2), (self.NX - 1, W2)):
            for j in range(self.NZ - 1): Q.append(kit.q([P(x, 0.26, zs[j]), P(x, 0.26, zs[j + 1]), P(x, H[i, j + 1], zs[j + 1]), P(x, H[i, j], zs[j])], SHEET_D, mat='cloth'))
        for j, z in ((0, -L2), (self.NZ - 1, L2)):
            for i in range(self.NX - 1): Q.append(kit.q([P(xs[i], 0.26, z), P(xs[i + 1], 0.26, z), P(xs[i + 1], H[i + 1, j], z), P(xs[i], H[i, j], z)], SHEET_D, mat='cloth'))
        return Q
    # ---- quilt
    def quilt(self, V_, e, lift=0.0, side=-1, v0=-0.60, v1=0.80, hang=0.34, slope=1.9, wave=0.0, margin=0.03, gap=None, near_hang=0.0):
        """e = the free edge (s, -W2..W2+) coming from the far side s = side * W2 ... ; lift = height of the rolling edge while it is pulled over;
        near_hang = how far the near edge drapes down (m), gap = (v, half width): an opening in that drape for an arm"""
        cell = 0.055; far = side * (W2 + 0.05); L = abs(e - far); nS = max(2, int(math.ceil(L / cell)) + 1); S_ = np.linspace(far, e, nS); nV = int((v1 - v0) / cell) + 1; Vv = np.linspace(v0, v1, nV)
        SS, VV = np.meshgrid(S_, Vv, indexing='ij')
        if gap is not None and near_hang > 0.01: op = np.exp(-np.maximum(0.0, np.abs(Vv - gap[0]) - gap[1]) ** 2 / 0.0040) * min(1.0, near_hang / 0.3); SS = far + (SS - far) * (1 - 0.13 / L * op)[None, :]     # the edge gives way to the arm
        H = np.full(SS.shape, TOP + 0.035); H = np.where((np.abs(VV) > L2) & (VV > 0), HEAD_H + 0.035, H)
        lo, hi = min(far, e) - 0.05, max(far, e) + 0.05
        if V_ is not None and len(V_):
            B = self.l(V_); m = (B[:, 0] > lo) & (B[:, 0] < hi) & (B[:, 2] > v0 - 0.05) & (B[:, 2] < v1 + 0.05) & (B[:, 1] > TOP); B = B[m]
            if len(B):
                key = np.round(B / 0.02).astype(int); _, idx = np.unique(key, axis=0, return_index=True); B = B[idx]
                d = np.sqrt((SS.ravel()[:, None] - B[None, :, 0]) ** 2 + (VV.ravel()[:, None] - B[None, :, 2]) ** 2)
                H = np.maximum(H, (B[None, :, 1] + margin + 0.02 - slope * np.maximum(0.0, d - 0.04)).max(1).reshape(H.shape))
        if lift: H = H + lift * np.exp(-((SS - e) / 0.13) ** 2) * (0.6 + 0.4 * np.exp(-((VV - 0.35) / 0.5) ** 2))
        H = H + wave * np.sin(VV * 9.0 + 1.3) * 0.5 + 0.008 * np.sin(SS * 23 + VV * 17)
        G = np.stack([SS, H, VV], -1); rows = [G]
        drop = lambda g0, sgn, n: np.stack([np.stack([g0[:, 0] + sgn * 0.02 * (k + 1), np.maximum(0.03, g0[:, 1] - hang * (k + 1) / n), g0[:, 2]], -1) for k in range(n)], 0)
        top = drop(G[0], side, 4)[::-1]; G = np.concatenate([top, G], 0)                               # hangs over the far side
        if near_hang > 0.01:                                                                       # ... and over the near one, down to the bed rail
            open_ = np.zeros(nV) if gap is None else np.exp(-np.maximum(0.0, np.abs(Vv - gap[0]) - gap[1]) ** 2 / 0.0012); e0 = G[-1]; bot = np.minimum(e0[:, 1], np.maximum(e0[:, 1] - near_hang * 1.6, TOP - 0.16)); bot = bot + (e0[:, 1] - bot) * open_
            G = np.concatenate([G, np.stack([np.stack([e0[:, 0] - side * (0.03 * math.sin(math.pi / 2 * u) + 0.012 * np.sin(Vv * 21) * u), e0[:, 1] + (bot - e0[:, 1]) * u, e0[:, 2]], -1) for u in (0.2, 0.4, 0.6, 0.8, 1.0)], 0)], 0)
        PW = (G.reshape(-1, 3) @ self.R.T + self.o).reshape(G.shape); Q = []
        for i in range(G.shape[0] - 1):
            for j in range(nV - 1):
                c = PATCH[((i // 3) * 5 + (j // 3) * 2 + (i // 3) * (j // 3)) % 6]; seam = i % 3 == 2 or j % 3 == 2
                Q.append(kit.q([PW[i, j], PW[i, j + 1], PW[i + 1, j + 1], PW[i + 1, j]], hd.shade(c, 0.86) if seam else c, mat='cloth'))
        return Q
    def quilt_edge(self, V_, e, v): return self.w((e, TOP + 0.05, v))

def nightstand(c, yaw=0.0):
    """small round-topped nightstand 0.56 m high with a candle; c = floor centre; coins land on its top (y = 0.56)"""
    c = np.asarray(c, float); R = hd.Ry(yaw); Q = []
    b = lambda p, h, col: kit.retag(hd.bx(c + R @ np.array(p), R, h, col), {}, 'wood')
    Q += b((0, 0.53, 0), (0.21, 0.025, 0.19), WOOD_L) + b((0, 0.40, 0), (0.18, 0.10, 0.16), WOOD) + b((0, 0.40, -0.162), (0.14, 0.07, 0.008), WOOD_D) + b((0, 0.40, -0.18), (0.025, 0.012, 0.012), (214, 172, 84))
    for sx in (-1, 1):
        for sz in (-1, 1): Q += b((sx * 0.15, 0.15, sz * 0.13), (0.02, 0.15, 0.02), WOOD_D)
    p = c + R @ np.array([0.12, 0, 0.09]); return Q + kit.cyl(p, 0.028, 0.555, 0.68, 6, (240, 230, 204), top=(250, 240, 214)) + kit.cyl(p, 0.05, 0.555, 0.565, 8, (150, 120, 60), top=(190, 150, 80), mat='metal')
STAND_TOP = 0.555
