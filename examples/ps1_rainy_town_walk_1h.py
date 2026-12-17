"""ps1_rainy_town_walk_1h - 60-minute 16:9 PS1-style ambient walk through OAKHAVEN at 2 AM in the rain (Insert Disc 2, 16 Dec 2026).

Brief: Enes (Gemini), sleep / study / relax video. One 10-minute closed first-person loop (scenes/rainy_rpg_town, 7 zones) walked six
times; every 10 minutes the atmosphere changes (drizzle -> steady rain + hearths -> canal mist + fireflies -> knight & Goblin Bob on
the tavern bench -> moonlight -> 3 AM stillness). All weather/light parameters are smooth functions of the GLOBAL time (40 s ramps
centred on the pass boundaries), so each 10-minute pass file can be rendered on its own and the 1.5 s crossfades join identical
frames. No HUD, no text overlays, no subtitles, no progress bar.

Renderer: nightkit/deferred.py (vectorised raster -> face id + depth) + the per-pixel shading below (lantern light pools, wet
cobble sheen, puddle / canal reflections, fog, rolling mist, night sky with clouds and moon) + low-res overlays (rain streaks with a
z-test and lamp-lit drops, splashes, eave drips, chimney smoke, fireflies, halos, bloom).
Look: RTW_LOOK=soft (default, Enes 11 Dec: look B = 480x270 x4, nearest-2x then bilinear) | ps1 (the brief's 320x180 x6 nearest).

    python examples/ps1_rainy_town_walk_1h.py still 12.0,95.5,300        # contact sheet of full-HD frames at global seconds
    python examples/ps1_rainy_town_walk_1h.py seg <t0> <t1> <out.mkv>    # low-res lossless RGB segment (global seconds, [t0, t1))
    python examples/ps1_rainy_town_walk_1h.py camcheck                    # clearance / smoothness / loop-seam report
"""
import os, sys, math, time, pickle, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from nightkit import deferred as D
from scenes.rainy_rpg_town import town as TOWN, tex as TX, parts as PARTS
from scenes.rainy_rpg_town.route import Route, LOOP, ZONES, EYE

SLUG = 'ps1_rainy_town_walk_1h'
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
RENDERS = os.path.abspath(os.path.join(ROOT, '..', 'renders', SLUG))
LOOK = os.environ.get('RTW_LOOK', 'soft')
W, H, S = {'soft': (480, 270, 4), 'ps1': (320, 180, 6)}[LOOK]
FPS = 24; DUR = 3600.0; NPASS = 6; PASS_LEN = 600.0; XF = 1.5
FOV = 76.0
PI = math.pi
TX.soften(0.5 if LOOK == 'soft' else 0.8, 0.85)

def sm(u): u = np.clip(u, 0.0, 1.0); return u * u * (3 - 2 * u)
def smf(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def hsh(i, s=0.0): v = np.sin(np.asarray(i, float) * 127.1 + s * 311.7) * 43758.5453; return v - np.floor(v)

# ======================= set (cached) =======================
def _src_key():
    h = hashlib.md5()
    for f in ('scenes/rainy_rpg_town/town.py', 'scenes/rainy_rpg_town/parts.py', 'scenes/rainy_rpg_town/route.py', 'scenes/rainy_rpg_town/signs.py'):
        h.update(open(os.path.join(ROOT, f), 'rb').read())
    return h.hexdigest()[:10]
class World:
    def __init__(self):
        key = _src_key(); pk = os.path.join(OUT, f'rtw_town_{key}.pkl')
        if os.path.exists(pk): S_ = pickle.load(open(pk, 'rb'))
        else:
            S_ = TOWN.build(); S_ = dict(faces=S_['faces'], book=S_['book'], anchors=S_['anchors'], foot=S_['foot'])
            pickle.dump(S_, open(pk, 'wb'))
        self.faces = S_['faces']; self.B = S_['book']; self.anchors = S_['anchors']
        self.route = Route(TOWN.ground_y)
        self.T = D.Table(self.faces, mats=TX.IDX)
        B = self.B
        # lights
        self.L_p = np.array([l['p'] for l in B.lights], np.float32); self.L_c = np.array([l['col'] for l in B.lights], np.float32) / 255.0
        self.L_I = np.array([l['I'] for l in B.lights], np.float32); self.L_R = np.array([l['R'] for l in B.lights], np.float32)
        self.L_kind = np.array([l['kind'] for l in B.lights]); self.L_grp = np.array([l.get('grp', -1) for l in B.lights])
        self.L_house = np.array([l.get('house', -1) for l in B.lights])
        rr = np.random.default_rng(5); self.L_rank = rr.random(len(B.lights)).astype(np.float32); self.L_ph = rr.random(len(B.lights)).astype(np.float32) * 100
        # windows (group -> state)
        G = B.ngrp + 1; self.G = G
        self.g_col = np.zeros((G, 3), np.float32); self.g_rank = np.ones(G, np.float32) * 2; self.g_kind = np.zeros(G, np.int8)  # 0 lamp glass 1 window 2 magic 3 door
        self.g_house = np.full(G, -1, np.int32)
        for w in B.windows:
            g = w['grp']; self.g_col[g] = np.array(w['col']) / 255.0; self.g_rank[g] = w['rank']; self.g_house[g] = w.get('house', -1)
            self.g_kind[g] = 2 if w.get('magic') else (3 if w.get('door') else 1)
        for l in B.lights:
            if l['kind'] in ('lamp', 'magic') and l['grp'] >= 0 and self.g_kind[l['grp']] == 0:
                self.g_col[l['grp']] = np.array(l['col']) / 255.0; self.g_rank[l['grp']] = -1
        # lamp glass group -> light index (to dim lamps in pass 6)
        self.g_light = np.full(G, -1, np.int32)
        for i, l in enumerate(B.lights):
            if l['kind'] in ('lamp',) and l['grp'] >= 0: self.g_light[l['grp']] = i
        # house -> spill lights follow that house's lit fraction
        self.house_rank = {}
        for w in B.windows:
            if w.get('house', -1) >= 0: self.house_rank.setdefault(w['house'], []).append(w['rank'])
        # glows
        self.GL_p = np.array([g['p'] for g in B.glows], np.float32); self.GL_c = np.array([g['col'] for g in B.glows], np.float32) / 255.0
        self.GL_r = np.array([g['r'] for g in B.glows], np.float32); self.GL_g = np.array([g['grp'] for g in B.glows])
        # decals: float images + 3 mips
        self.dec = []
        for d in B.decals:
            im = np.asarray(d['img'].convert('RGBA')).astype(np.float32) / 255.0; mips = [im]
            for k in range(3):
                a = mips[-1]; h2, w2 = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; a = a[:h2, :w2]
                mips.append((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4)
            TL, TR, BR, BL = d['corners']; eu = TR - TL; ev = BL - TL
            self.dec.append(dict(o=TL, eu=eu / float(eu @ eu), ev=ev / float(ev @ ev), w_m=float(np.linalg.norm(eu)), n=d['n'], mips=mips))
        self.WIN_c = np.array([w['c'] for w in B.windows], np.float32); self.WIN_n = np.array([w['n'] for w in B.windows], np.float32)
        self.WIN_g = np.array([w['grp'] for w in B.windows])
        self.drips = B.drips; self.smoke = np.array(B.smoke, np.float32) if B.smoke else np.zeros((0, 3), np.float32)
        self.puddles = B.puddles
        # camera tables (one loop at 24 fps, plus smoothing of the ground height along the path)
        self._cam_tables()
        # noise textures
        r = np.random.default_rng(11); self.NZ = _tile_noise(256, r)

    # ----------------------------------------------------------------- camera
    def _cam_tables(self):
        r = self.route; n = 16384; ss = np.linspace(0, r.L, n, endpoint=False) + r.s_origin; xz = r.xz(ss)
        gy = TOWN.ground_y(xz[:, 0], xz[:, 1]).astype(float)
        k = int(1.4 / (r.L / n)) | 1; ker = np.hanning(k + 2)[1:-1]; ker /= ker.sum()
        gy = np.convolve(np.r_[gy[-k:], gy, gy[:k]], ker, 'same')[k:-k]
        self.cs = ss; self.cy = gy
        # slope (for a little pitch along hills)
        slope = np.gradient(gy) / (r.L / n); k2 = int(6.0 / (r.L / n)) | 1; ker2 = np.hanning(k2 + 2)[1:-1]; ker2 /= ker2.sum()
        self.cslope = np.convolve(np.r_[slope[-k2:], slope, slope[:k2]], ker2, 'same')[k2:-k2]
        steps = round(r.L / 0.72 / 2) * 2; self.step_len = r.L / steps; self.n_steps = steps
    def cam(self, tl):
        """loop time -> (pos, yaw, pitch, info)"""
        r = self.route; tl = tl % LOOP; s = float(r.s_at(tl)); x, z = r.xz(s)
        sl = (s - r.s_origin) % r.L
        gy = float(np.interp(sl, self.cs - r.s_origin, self.cy, period=r.L)); slope = float(np.interp(sl, self.cs - r.s_origin, self.cslope, period=r.L))
        ns = sl / self.step_len                                       # steps walked (integer = heel strike)
        bob = -0.012 * math.cos(2 * PI * ns); sway = 0.007 * math.sin(PI * ns)
        yaw = float(r.yaw_at_s(s)); pitch = math.radians(-2.5) + 0.45 * math.atan(slope) + math.radians(0.12) * math.sin(2 * PI * ns + 0.6)
        # looks: gate sign, tower observatory, overlook over the town, porch / bench
        pos = np.array([x, gy + EYE + bob, z])
        right = np.array([math.cos(yaw), 0.0, -math.sin(yaw)])     # renderer's screen-right direction at this yaw
        pos = pos + right * sway
        for (ta, tb, ramp, tgt, wy, wp) in self.looks():
            w = smf((tl - ta) / ramp) * (1 - smf((tl - (tb - ramp)) / ramp)) if ta <= tl <= tb else 0.0
            if w <= 0: continue
            d = np.asarray(tgt, float) - pos; ty = math.atan2(d[0], d[2]); tp = math.atan2(d[1], math.hypot(d[0], d[2]))
            dy = (ty - yaw + PI) % (2 * PI) - PI
            yaw += dy * w * wy; pitch += (tp - pitch) * w * wp
        return pos, yaw, pitch, dict(s=s, zone=r.zone(tl), steps=ns, gy=gy)
    def looks(self):
        a = self.anchors
        return [(2.0, 11.5, 4.0, a['gate_sign'], 0.0, 0.3),                     # read the sign while walking up to the gate
                (430.0, 461.0, 8.0, a['observatory'], 0.55, 0.6),              # the glowing observatory high above
                (531.0, 566.0, 10.0, a['overlook_view'], 0.55, 0.35),           # look over the rooftops from the hill
                (372.0, 388.0, 5.0, a['bench'] + np.array([0, 0.9, 0]), 0.22, 0.0)]   # a glance at the porch bench

    # ----------------------------------------------------------------- per-pass parameters
def _tile_noise(n, r):
    """smooth tileable value noise (fbm, 4 octaves) in [0, 1]"""
    acc = np.zeros((n, n), np.float32); amp = 1.0; tot = 0.0
    for o, cells in enumerate((4, 8, 16, 32)):
        g = r.random((cells, cells)).astype(np.float32)
        x = np.arange(n) * cells / n; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
        a = g[i][:, i] * (1 - f)[None, :] + g[i][:, j] * f[None, :]; b = g[j][:, i] * (1 - f)[None, :] + g[j][:, j] * f[None, :]
        acc += amp * (a * (1 - f)[:, None] + b * f[:, None]); tot += amp; amp *= 0.5
    return acc / tot
def nz2(NZ, u, v):
    """bilinear sample of the tile noise at float coords (texels)"""
    n = NZ.shape[0]; u = np.asarray(u, np.float32); v = np.asarray(v, np.float32)
    i = np.floor(u).astype(np.int64); j = np.floor(v).astype(np.int64); fu = u - i; fv = v - j; i %= n; j %= n; i1 = (i + 1) % n; j1 = (j + 1) % n
    return (NZ[j, i] * (1 - fu) + NZ[j, i1] * fu) * (1 - fv) + (NZ[j1, i] * (1 - fu) + NZ[j1, i1] * fu) * fv

PASSES = [
    dict(name='drizzle',   rain=0.30, mist=0.04, canal_mist=0.10, moon=0.0, ff=0.0, win=0.40, lamp=1.00, warm=0.0, hearth=0.55, lamps_off=0.0,
         amb=(0.124, 0.159, 0.301), fog=(26, 33, 56), fogR=(9.0, 60.0), cloud=0.92, wet=0.85, wind=0.13, sky=((22, 28, 48), (8, 11, 24)), smoke=0.6),
    dict(name='steady',    rain=0.78, mist=0.06, canal_mist=0.12, moon=0.0, ff=0.0, win=0.48, lamp=1.06, warm=0.6, hearth=1.0, lamps_off=0.0,
         amb=(0.118, 0.147, 0.283), fog=(26, 31, 52), fogR=(7.5, 50.0), cloud=1.0, wet=1.0, wind=0.17, sky=((22, 26, 44), (8, 10, 22)), smoke=1.0),
    dict(name='mist',      rain=0.12, mist=0.30, canal_mist=0.95, moon=0.08, ff=1.0, win=0.36, lamp=1.0, warm=0.3, hearth=0.7, lamps_off=0.0,
         amb=(0.136, 0.171, 0.295), fog=(38, 44, 64), fogR=(6.0, 44.0), cloud=0.9, wet=0.8, wind=0.05, sky=((30, 36, 54), (10, 13, 26)), smoke=0.7),
    dict(name='cameo',     rain=0.50, mist=0.08, canal_mist=0.2, moon=0.0, ff=0.0, win=0.42, lamp=1.04, warm=0.5, hearth=1.0, lamps_off=0.0,
         amb=(0.118, 0.153, 0.289), fog=(26, 32, 54), fogR=(8.0, 54.0), cloud=0.96, wet=0.95, wind=0.12, sky=((22, 27, 46), (8, 10, 22)), smoke=0.9),
    dict(name='moonlight', rain=0.03, mist=0.14, canal_mist=0.35, moon=1.0, ff=0.0, win=0.30, lamp=0.96, warm=0.0, hearth=0.6, lamps_off=0.0,
         amb=(0.142, 0.177, 0.307), fog=(32, 40, 64), fogR=(12.0, 80.0), cloud=0.45, wet=0.75, wind=0.06, sky=((30, 38, 62), (9, 13, 30)), smoke=0.5),
    dict(name='stillness', rain=0.16, mist=0.10, canal_mist=0.25, moon=0.3, ff=0.0, win=0.12, lamp=0.92, warm=0.0, hearth=0.35, lamps_off=0.5,
         amb=(0.100, 0.130, 0.248), fog=(21, 26, 44), fogR=(8.5, 56.0), cloud=0.75, wet=0.8, wind=0.05, sky=((18, 22, 38), (6, 8, 18)), smoke=0.3),
]
RAMP = 40.0
MOON_DIR = np.array([0.66, 0.30, 0.69], np.float32); MOON_DIR /= np.linalg.norm(MOON_DIR)   # low over the town, NE: in frame from the hill
def params(T):
    """global time -> blended pass parameters (40 s smooth ramps centred on the 10-minute boundaries)"""
    k = int(min(NPASS - 1, max(0, T // PASS_LEN))); u = T - k * PASS_LEN
    a = PASSES[k]; out = dict(a)
    if u > PASS_LEN - RAMP / 2 and k + 1 < NPASS: b = PASSES[k + 1]; w = smf((u - (PASS_LEN - RAMP / 2)) / RAMP)
    elif u < RAMP / 2 and k > 0: b = PASSES[k - 1]; w = 1 - smf((u + RAMP / 2) / RAMP); a, b = a, b
    else: b = None; w = 0.0
    if b is not None:
        for key, va in a.items():
            if key == 'name': continue
            vb = b[key]
            if isinstance(va, tuple) and isinstance(va[0], tuple): out[key] = tuple(tuple(x + (y - x) * w for x, y in zip(p, q)) for p, q in zip(va, vb))
            elif isinstance(va, tuple): out[key] = tuple(x + (y - x) * w for x, y in zip(va, vb))
            else: out[key] = va + (vb - va) * w
    out['pass'] = k; out['T'] = T
    # pass 6: the town goes to sleep - lamps dim one by one over 50:00-52:30, windows go dark; final fade 59:50-60:00
    if k == 5: out['lamps_off'] = PASSES[5]['lamps_off'] * smf((T - 3000.0) / 150.0); out['win'] = 0.12 + 0.2 * (1 - smf((T - 3000.0) / 240.0))
    out['cameo'] = 1.0 if 1800.0 <= T < 2400.0 else 0.0
    out['fade'] = smf(T / 2.5) * (1 - smf((T - 3590.0) / 10.0))
    return out

# ======================= dynamic faces =======================
def gate_lantern(Wd, t, B):
    """the swinging iron lantern under the timber arch: pivot on the lintel, chain, lantern; returns faces + its light pos"""
    pv = Wd.anchors['gate_lantern_pivot']; a = 0.09 * math.sin(2 * PI * t / 2.7) + 0.025 * math.sin(2 * PI * t / 1.13 + 1.0)
    b = 0.03 * math.sin(2 * PI * t / 3.9 + 0.4); L = 0.62
    d = np.array([math.sin(b), -math.cos(a) * math.cos(b), math.sin(a)]); c = pv + d * L
    Q = PARTS.kit_tag(PARTS.hd.limb(tuple(pv), tuple(pv + d * (L - 0.28)), 0.012, 0.012, PARTS.IRON, n=4, m=2), 'metal')
    Q += PARTS.lamp_head(B, c, s=1.05, I=1.0, R=10.0)
    return Q, c

def dyn_table(Wd, T, tl, prm):
    """moving faces this frame (ids continue after the static table) + their extra lights / glows"""
    B = PARTS.Book(); B.ngrp = Wd.G + 10; faces = []
    pos, _, _, _ = Wd.cam(tl)
    if np.linalg.norm(pos - Wd.anchors['gate_lantern_pivot']) < 70:
        q, c = gate_lantern(Wd, tl, B); faces += q
    if prm['cameo'] > 0 and np.linalg.norm(pos - Wd.anchors['bench']) < 45:
        import rtw_cameo
        faces += rtw_cameo.faces(Wd, tl, T, B)
    if not faces: return None, B
    return D.Table(faces, mats=TX.IDX, id0=Wd.T.F), B

# ======================= shading =======================
class Shader:
    def __init__(self, Wd):
        self.Wd = Wd
        gx, gy = np.meshgrid(np.arange(W, dtype=np.float32) + 0.5, np.arange(H, dtype=np.float32) + 0.5); self.gx, self.gy = gx, gy
        self.lib = [TX.LIB[k] for k in TX.NAMES]

    def frame(self, T):
        Wd = self.Wd; prm = params(T); tl = T % LOOP
        pos, yaw, pitch, info = Wd.cam(tl)
        if os.environ.get('RTW_CAM'):                                   # debug: x,y,z,yaw_deg,pitch_deg
            c_ = [float(x) for x in os.environ['RTW_CAM'].split(',')]; pos = np.array(c_[:3]); yaw = math.radians(c_[3]); pitch = math.radians(c_[4])
        v = D.View((pos[0], pos[1], pos[2], yaw, pitch), float(os.environ.get('RTW_FOV', FOV)), W, H)
        dyn, DB = dyn_table(Wd, T, tl, prm)
        far = min(prm['fogR'][1] * self.zone_fog(tl)[1] + 25.0, 360.0)
        fid, iz = D.raster(Wd.T, v, far=far, dyn=dyn)
        img, aux = self.shade(v, fid, iz, dyn, DB, prm, T, tl, info)
        img = self.overlays(img, v, fid, iz, aux, prm, T, tl, DB)
        img *= prm['fade']
        return np.clip(img, 0, 255).astype(np.uint8)

    def zone_fog(self, tl):
        """zone multipliers for the fog range: the hill path sees far (the town below), the alley is close"""
        k = [(0.0, 1.0, 1.0)]
        def w(a, b, r): return smf((tl - a) / r) * (1 - smf((tl - (b - r)) / r)) if a <= tl <= b else 0.0
        o = w(520.0, 600.5, 14.0); al = w(178.0, 272.0, 8.0)
        return (1.0 + 0.5 * o, 1.0 + 1.6 * o - 0.12 * al)

    def shade(self, v, fid, iz, dyn, DB, prm, T, tl, info):
        Wd = self.Wd; TT = D.Table.concat(Wd.T, dyn); NZ = Wd.NZ
        valid = fid >= 0; f = np.where(valid, fid, 0)
        P = D.world_pos(v, iz); cam = v.pos
        Vd = cam[None, None, :] - P; dist = np.sqrt((Vd ** 2).sum(-1)) + 1e-6; Vn = Vd / dist[..., None]
        N = TT.nrm[f]; fl = np.sign((N * Vn).sum(-1)); fl[fl == 0] = 1; N = N * fl[..., None]
        col = TT.col[f] / 255.0; kind = TT.kind[f]; emit = TT.emit[f]; mat = TT.mat[f]
        # ---- textures (world triplanar, nearest) with a distance contrast fade (no shimmer far away)
        tex = np.ones((H, W), np.float32); fpx = v.fpx
        for mi in np.unique(mat[valid]):
            if mi < 0: continue
            m = valid & (mat == mi) & ~emit
            if not m.any(): continue
            tmap, rep = self.lib[mi]; t_ = D.sample_world_tex(tmap, rep, P[m], N[m])
            q = (rep / tmap.shape[0]) / (dist[m] / fpx); fade = np.clip((q - 0.5) / 0.9, 0, 1)
            tex[m] = 1 + (t_ - 1) * fade
        alb = col * tex[..., None]
        ground = (kind == D.KINDS['ground']); puddle = (kind == D.KINDS['puddle']); water = (kind == D.KINDS['water'])
        wet = (ground | puddle | water) & valid
        alb = np.where(ground[..., None], alb * (1 - 0.22 * prm['wet']), alb)
        # ---- ambient: night sky from above + a little bounce
        amb = np.asarray(prm['amb'], np.float32)
        light = amb[None, None, :] * (0.72 + 0.28 * np.clip(N[..., 1], -1, 1))[..., None]
        spec = np.zeros((H, W, 3), np.float32)
        if prm['moon'] > 0.01:
            md = MOON_DIR; md /= np.linalg.norm(md); mc = np.array([0.62, 0.70, 0.92], np.float32) * 0.32 * prm['moon']
            ndl = np.clip((N * md).sum(-1), 0, 1); light += mc * (0.25 + 0.75 * ndl)[..., None]
            hv = md[None, None, :] + Vn; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); nh = np.clip((N * hv).sum(-1), 0, 1)
            spec += (mc * 2.2)[None, None, :] * np.where(wet, nh ** 60 * 1.0 + nh ** 8 * 0.18, 0.0)[..., None]
        # ---- point lights (lanterns, spill, hearths, the observatory) - screen boxes only
        Lp, Lc, LI, LR = self.light_state(prm, T, DB)
        dc = np.sqrt(((Lp - cam) ** 2).sum(1)); cand = np.nonzero(dc < LR + 45.0)[0]
        Xc, Yc, Zc = v.to_cam(Lp[cand])
        for j, li in enumerate(cand):
            R = LR[li]; z_ = Zc[j]
            if z_ < -R: continue
            if z_ > R + 0.3:
                sx = W / 2 + fpx * Xc[j] / z_; sy = H / 2 - fpx * Yc[j] / z_; rp = fpx * R / math.sqrt(max(1e-3, z_ * z_ - R * R)) * 1.08 + 2
                x0, x1 = int(max(0, sx - rp)), int(min(W, sx + rp + 1)); y0, y1 = int(max(0, sy - rp)), int(min(H, sy + rp + 1))
            else: x0, x1, y0, y1 = 0, W, 0, H
            if x1 <= x0 or y1 <= y0: continue
            Pb = P[y0:y1, x0:x1]; dv = Lp[li] - Pb; d2 = (dv ** 2).sum(-1); dd = np.sqrt(d2) + 1e-6; ld = dv / dd[..., None]
            Nb = N[y0:y1, x0:x1]; ndl = (Nb * ld).sum(-1)
            win = np.clip(1 - d2 / (R * R), 0, 1) ** 2; att = np.minimum(LI[li] * 2.4 / (1 + d2 * 0.25), 1.25) * win
            light[y0:y1, x0:x1] += Lc[li] * (att * (0.22 + 0.78 * np.clip(ndl, 0, 1)))[..., None]
            wb = wet[y0:y1, x0:x1]
            if wb.any():
                hv = ld + Vn[y0:y1, x0:x1]; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); nh = np.clip((Nb * hv).sum(-1), 0, 1)
                pk = puddle[y0:y1, x0:x1] | water[y0:y1, x0:x1]
                s_ = np.where(pk, nh ** 90 * 1.5 + nh ** 14 * 0.22, (nh ** 12 * 0.55 + nh ** 40 * 0.5) * prm['wet'])
                att2 = LI[li] / (1 + d2 * 0.05) * np.clip(1 - d2 / (2.6 * R * R), 0, 1)
                spec[y0:y1, x0:x1] += Lc[li] * (s_ * att2 * wb)[..., None]
        lit = alb * np.minimum(light, 1.9) * 255.0
        # ---- puddles + canal: dark, mirror the sky, ripples
        pw = (puddle | water) & valid
        if pw.any():
            rl = Vn[pw].copy(); rl[:, 1] = -rl[:, 1]                   # reflected view ray (flat surface): -V mirrored
            skyc = self.sky_col(-rl * np.array([1, -1, 1], np.float32), prm, T)
            fres = (0.25 + 0.55 * (1 - np.clip(Vn[pw][:, 1], 0, 1)) ** 3)
            base = lit[pw] * 0.55 + skyc * fres[:, None]
            if water[pw].any():
                Pw = P[pw]; flow = nz2(NZ, Pw[:, 0] * 1.6 - T * 0.9, Pw[:, 2] * 5.0) - 0.5
                base = base * (1.0 + 0.35 * flow)[:, None]
            lit[pw] = base
            rain = prm['rain']
            if rain > 0.02:                                          # ripple rings: one drop site per 0.4 m cell
                Pp = P[pw]; cx = np.floor(Pp[:, 0] / 0.4); cz = np.floor(Pp[:, 2] / 0.4)
                ph = hsh(cx * 13.1 + cz * 7.7, 3.0); per = 1.1 - 0.5 * rain
                age = ((T + ph * per) % per) / per; ox = (hsh(cx, 1.0) - 0.5) * 0.2; oz = (hsh(cz, 2.0) - 0.5) * 0.2
                rr = np.hypot(Pp[:, 0] - (cx + 0.5) * 0.4 - ox, Pp[:, 2] - (cz + 0.5) * 0.4 - oz)
                ring = np.exp(-((rr - age * 0.2) / 0.018) ** 2) * (1 - age) * np.minimum(1.0, rain * 1.6)
                lit[pw] += (ring * 46.0)[:, None] * np.array([0.8, 0.85, 1.0])
        lit += spec * 255.0
        # ---- emissive: windows, lamp glass, the observatory, glowing mushrooms
        em = emit & valid
        if em.any():
            gid = TT.grp[f[em]]; kd = kind[em]; base = TT.col[f[em]] / 255.0
            g_on, g_col = self.group_state(prm, T)
            gid_c = np.clip(gid, 0, len(g_on) - 1)
            on = np.where(gid >= 0, g_on[gid_c], 1.0); gc = np.where((gid >= 0)[:, None], g_col[gid_c], base)
            winmask = (kd == D.KINDS['window']); glass = (kd == D.KINDS['glass'])
            dark = np.array(PARTS.GLASS_DARK, np.float32) / 255.0
            c_win = dark + (gc * 1.05 - dark) * on[:, None]
            c_glass = gc * (0.25 + 0.95 * on)[:, None]
            out = np.where(winmask[:, None], c_win, np.where(glass[:, None], c_glass, base))
            lit[em] = out * 255.0
        # ---- decals (signs): sample the board picture on its quad, lit like the board
        dmask = valid & (kind == D.KINDS['decal'])
        if dmask.any():
            di = TT.dec[f[dmask]]; Pd = P[dmask]; Ld = lit[dmask]; dist_d = dist[dmask]
            for k in np.unique(di):
                if k < 0: continue
                dk = Wd.dec[k]; mk = di == k; Pk = Pd[mk]; rel = Pk - dk['o']
                if float(dk['n'] @ (cam - dk['o'])) <= 0: continue
                u = np.clip(rel @ dk['eu'], 0, 0.9999); w_ = np.clip(rel @ dk['ev'], 0, 0.9999)
                tpp = dk['mips'][0].shape[1] / dk['w_m'] * dist_d[mk].mean() / fpx
                lv = int(np.clip(np.floor(np.log2(max(tpp, 1e-3)) + 0.3), 0, 3)); im = dk['mips'][lv]
                px = im[(w_ * im.shape[0]).astype(int), (u * im.shape[1]).astype(int)]
                bl = (light[dmask][mk] * 255.0)
                rgb = px[:, :3] * np.minimum(bl, 1.9 * 255) ; a = px[:, 3:4]
                Ld[mk] = Ld[mk] * (1 - a) + rgb * a
            lit[dmask] = Ld
        # ---- fog (distance) + rolling height mist
        fs, fe = prm['fogR']; zf = self.zone_fog(tl); fs *= zf[0]; fe *= zf[1]
        fogc = np.asarray(prm['fog'], np.float32)
        ff = np.clip((dist - fs) / (fe - fs), 0, 1) ** 1.15
        ff = np.where(emit, ff * 0.55, ff)
        mist = prm['mist']; cm = prm['canal_mist']
        if mist + cm > 0.02:
            yc = cam[1]; yp = P[..., 1]; hgt = 2.6
            near_canal = np.exp(-((P[..., 2] - 152.0) / 9.0) ** 2) * (P[..., 0] > 50) * cm
            dens = (mist + near_canal) * 0.09
            n1 = nz2(NZ, P[..., 0] * 1.2 + T * 0.35, P[..., 2] * 1.2 + T * 0.12)
            dens = dens * (0.55 + 0.9 * n1)
            ea = np.exp(-np.clip(yc, -5, 50) / hgt); eb = np.exp(-np.clip(yp, -5, 50) / hgt)
            dy = yp - yc; opt = np.where(np.abs(dy) > 0.05, hgt * (ea - eb) / np.where(np.abs(dy) > 0.05, dy, 1.0), ea) * dist * dens
            ma = 1 - np.exp(-np.clip(opt, 0, 8))
            mistc = fogc * 1.25 + 6
            ff = 1 - (1 - ff) * (1 - ma * 0.85)
        lit = lit * (1 - ff[..., None]) + fogc * ff[..., None]
        # ---- sky
        sky = ~valid
        if sky.any():
            dirs = v.ray_dirs()[sky]; lit[sky] = self.sky_col(dirs, prm, T)
        return lit.astype(np.float32), dict(P=P, dist=dist, valid=valid, Lp=Lp, Lc=Lc, LI=LI, LR=LR)

    def sky_col(self, dirs, prm, T):
        """night sky along unit directions (n, 3): gradient, drifting clouds (fbm on a high plane), moon in pass 5"""
        e = np.clip(dirs[:, 1], -0.2, 1.0); h, zc = (np.asarray(c, np.float32) for c in prm['sky'])
        u = np.clip(e / 0.55, 0, 1) ** 0.7; base = h + (zc - h) * u[:, None]
        fogc = np.asarray(prm['fog'], np.float32); hz = np.clip(1 - e / 0.12, 0, 1) ** 2; base = base * (1 - hz[:, None]) + fogc * hz[:, None]
        dy = np.maximum(dirs[:, 1], 0.04); px = dirs[:, 0] / dy * 3.0 + T * 0.05 * (1 + prm['wind']); pz = dirs[:, 2] / dy * 3.0 + T * 0.02
        c1 = nz2(self.Wd.NZ, px, pz); cov = prm['cloud']
        cl = np.clip((c1 - (1 - cov) * 0.7 - 0.15) / 0.35, 0, 1) * np.clip((e - 0.02) / 0.15, 0, 1)
        cloudc = fogc * 1.05 + 3
        if prm['moon'] > 0.01:
            md = MOON_DIR; md /= np.linalg.norm(md)
            cosang = dirs @ md; disc = np.clip((cosang - 0.99955) / 0.00012, 0, 1); halo = np.clip((cosang - 0.985) / 0.015, 0, 1) ** 3
            mcol = np.array([235, 238, 250], np.float32)
            base = base + (mcol * disc[:, None] * (1 - cl[:, None] * 0.85) + np.array([60, 70, 100], np.float32) * halo[:, None]) * prm['moon']
            cloudc = cloudc + np.array([30, 34, 48], np.float32) * prm['moon'] * (0.4 + 2.0 * halo[:, None]) * (1 - np.clip(c1 - 0.6, 0, 1)[:, None] * 2)
            # a few stars where the sky is clear
            st = (hsh(np.floor(dirs[:, 0] * 900) * 3.1 + np.floor(dirs[:, 2] * 900) * 1.7 + np.floor(dirs[:, 1] * 900) * 5.3, 4.0) > 0.9993) * (e > 0.15)
            base = base + (st * (1 - cl) * 120.0 * prm['moon'])[:, None]
        return base * (1 - cl[:, None] * 0.9) + cloudc * (cl[:, None] * 0.9)

    def light_state(self, prm, T, DB):
        Wd = self.Wd; I = Wd.L_I.copy() * prm['lamp']; C = Wd.L_c.copy()
        kind = Wd.L_kind
        lamp = kind == 'lamp'
        warm = prm['warm']
        C[lamp] = C[lamp] * (1 + np.array([0.04, -0.01, -0.06], np.float32) * warm)
        fl = 1 + 0.035 * np.sin(T * 7.3 + Wd.L_ph) + 0.025 * np.sin(T * 13.1 + Wd.L_ph * 1.7)
        I = I * fl
        I[kind == 'hearth'] *= prm['hearth'] * (1 + 0.12 * np.sin(T * 9.0) + 0.08 * np.sin(T * 23.0 + 1.0))
        off = prm['lamps_off']
        if off > 0:
            dim = sm((off * 1.15 - Wd.L_rank[lamp]) / 0.15); I[lamp] *= (1 - 0.92 * dim)
        # spill lights follow their house's lit windows
        sp = kind == 'spill'
        wf = prm['win']; hr = Wd.L_house
        for i in np.nonzero(sp)[0]:
            ranks = Wd.house_rank.get(int(hr[i]), [])
            I[i] *= (sum(1 for r in ranks if r < wf) / max(1, len(ranks)))
        Lp = Wd.L_p; Lc = C; LR = Wd.L_R
        if DB is not None and DB.lights:
            Lp = np.vstack([Lp, np.array([l['p'] for l in DB.lights], np.float32)]); Lc = np.vstack([Lc, np.array([l['col'] for l in DB.lights], np.float32) / 255.0])
            I = np.r_[I, np.array([l['I'] for l in DB.lights], np.float32) * prm['lamp'] * fl[:len(DB.lights)].mean()]; LR = np.r_[LR, np.array([l['R'] for l in DB.lights], np.float32)]
        return Lp, Lc, I.astype(np.float32), LR

    def group_state(self, prm, T):
        """per emissive group: on (0..1) and colour"""
        Wd = self.Wd; G = Wd.G + 64; on = np.ones(G, np.float32); col = np.ones((G, 3), np.float32)
        col[:Wd.G] = Wd.g_col; gk = Wd.g_kind; rk = Wd.g_rank
        win = gk == 1
        frac = prm['win']; on[:Wd.G][win] = sm((frac - rk[win]) / 0.04)
        # a soft hearth flicker on lit windows
        ph = np.arange(Wd.G, dtype=np.float32)
        on[:Wd.G][win] *= (0.93 + 0.05 * np.sin(T * 5.0 + ph[win] * 1.3) + 0.03 * np.sin(T * 11.0 + ph[win]))
        on[:Wd.G][gk == 3] = 0.9 + 0.1 * math.sin(T * 6.0)
        on[:Wd.G][gk == 2] = 0.85 + 0.15 * math.sin(T * 0.7)
        # lamp glass follows its lamp
        off = prm['lamps_off']
        if off > 0:
            gl = (gk == 0) & (Wd.g_light >= 0)
            on[:Wd.G][gl] = 1 - 0.85 * sm((off * 1.15 - Wd.L_rank[Wd.g_light[gl]]) / 0.15)
        return on, col

    # ----------------------------------------------------------------- overlays
    def overlays(self, img, v, fid, iz, aux, prm, T, tl, DB):
        Wd = self.Wd; cam = v.pos
        add = np.zeros((H, W, 3), np.float32)
        # halos round lamp glass / the observatory / mushrooms
        on, gcol = self.group_state(prm, T)
        GLp = Wd.GL_p; GLc = Wd.GL_c; GLr = Wd.GL_r; GLg = Wd.GL_g
        if DB is not None and DB.glows:
            GLp = np.vstack([GLp, np.array([g['p'] for g in DB.glows], np.float32)]); GLc = np.vstack([GLc, np.array([g['col'] for g in DB.glows], np.float32) / 255.0])
            GLr = np.r_[GLr, np.array([g['r'] for g in DB.glows], np.float32)]; GLg = np.r_[GLg, -np.ones(len(DB.glows), int)]
        sx, sy, Z = v.project(GLp); vis = (Z > 0.3) & (sx > -40) & (sx < W + 40) & (sy > -40) & (sy < H + 40)
        mistk = 1.0 + 1.4 * (prm['mist'] + 0.4 * prm['canal_mist']) + 0.5 * prm['rain']
        for i in np.nonzero(vis)[0]:
            xi, yi = int(sx[i]), int(sy[i])
            if 0 <= xi < W and 0 <= yi < H and iz[yi, xi] > 1.0 / Z[i] * 1.08: continue      # hidden behind something nearer
            g = GLg[i]; k = on[g] if g >= 0 else 1.0
            if k < 0.05: continue
            rp = max(1.2, min(16.0, GLr[i] * v.fpx / Z[i] * 1.6 * mistk)); dfade = math.exp(-Z[i] / 70.0)
            self._splat(add, sx[i], sy[i], rp, GLc[i] * 255.0 * 0.5 * k * dfade)
        # far lit windows: a tiny soft glint (the town sparkles from the hill and down long streets)
        wc = Wd.WIN_c; wn = Wd.WIN_n; wg = Wd.WIN_g
        rel = cam - wc; dd = np.sqrt((rel ** 2).sum(1)); facing = (rel * wn).sum(1) > 0.0
        sel = facing & (dd > 18.0) & (dd < 260.0) & (on[wg] > 0.3)
        if sel.any():
            sx, sy, Z = v.project(wc[sel]); vis = (Z > 1.0) & (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
            xi = np.clip(sx.astype(int), 0, W - 1); yi = np.clip(sy.astype(int), 0, H - 1)
            vis &= iz[yi, xi] <= 1.0 / np.maximum(Z, 0.1) * 1.08
            gcs = gcol[wg[sel]] * on[wg[sel]][:, None]
            for k in np.nonzero(vis)[0]:
                kk = math.exp(-Z[k] / 150.0)
                self._splat(add, sx[k], sy[k], 1.1, gcs[k] * 255.0 * 0.32 * kk)
        # fireflies (pass 3) near the bridge and the reeds
        if prm['ff'] > 0.02:
            c0 = Wd.anchors['bridge']; n = 46
            i = np.arange(n); a = hsh(i, 1.0) * 2 * PI; rr = 2.0 + hsh(i, 2.0) * 9.0
            px = c0[0] + rr * np.cos(a) + 1.2 * np.sin(T * (0.13 + 0.1 * hsh(i, 3.0)) + i)
            pz = c0[2] + rr * np.sin(a) * 0.8 + 1.2 * np.cos(T * (0.11 + 0.1 * hsh(i, 4.0)) + i * 1.3)
            py = TOWN.CANAL['water_y'] + 0.6 + 1.6 * hsh(i, 5.0) + 0.35 * np.sin(T * (0.4 + 0.3 * hsh(i, 6.0)) + i * 2.1)
            blink = np.clip(np.sin(T * (0.8 + 0.6 * hsh(i, 7.0)) + i * 3.0) * 1.6 - 0.2, 0, 1) * prm['ff']
            fx, fy, fz = v.project(np.stack([px, py, pz], 1))
            for j in range(n):
                if fz[j] < 0.3 or blink[j] < 0.03: continue
                xi, yi = int(fx[j]), int(fy[j])
                if not (0 <= xi < W and 0 <= yi < H) or iz[yi, xi] > 1.0 / fz[j] * 1.03: continue
                self._splat(add, fx[j], fy[j], max(1.0, 0.18 * v.fpx / fz[j]), np.array([255, 214, 110], np.float32) * 0.85 * blink[j])
                add[yi, xi] += np.array([255, 236, 170], np.float32) * blink[j] * min(1.0, 4.0 / fz[j] + 0.3)
        # steam from the cameo mugs
        st = getattr(DB, 'steam', None) if DB is not None else None
        if st:
            for ci, c in enumerate(st):
                for j in range(7):
                    age = (T * 0.35 + j / 7.0 + ci * 0.37) % 1.0
                    p = np.asarray(c) + np.array([0.03 * math.sin(T * 1.3 + j * 2.0) + 0.04 * age, 0.32 * age, 0.02 * math.cos(T * 1.1 + j)])
                    sx, sy, Z = v.project(p[None])
                    if Z[0] < 0.3 or not (0 <= sx[0] < W and 0 <= sy[0] < H) or iz[int(sy[0]), int(sx[0])] > 1.0 / Z[0] * 1.03: continue
                    self._splat(add, sx[0], sy[0], max(0.8, (0.025 + 0.05 * age) * v.fpx / Z[0]), np.array([200, 200, 205], np.float32) * 0.08 * math.sin(PI * age))
        img = img + add
        # rain streaks + splashes + eave drips (lit by the lamps they pass)
        img = self.rain(img, v, iz, aux, prm, T)
        img = self.smoke(img, v, iz, prm, T)
        # bloom
        b = np.clip(img - 205, 0, None)
        if b.max() > 1:
            bb = np.asarray(Image.fromarray(np.clip(b * 1.4, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 if LOOK == 'soft' else 3))).astype(np.float32)
            img = img + bb * 0.45
        return img

    def _splat(self, add, x, y, r, col):
        R = int(math.ceil(r * 3.2)); x0, x1 = int(max(0, x - R)), int(min(W, x + R + 1)); y0, y1 = int(max(0, y - R)), int(min(H, y + R + 1))
        if x1 <= x0 or y1 <= y0: return
        gx = self.gx[y0:y1, x0:x1] - x; gy = self.gy[y0:y1, x0:x1] - y
        g = np.exp(-(gx * gx + gy * gy) / (2 * r * r)); add[y0:y1, x0:x1] += g[..., None] * col

    def rain(self, img, v, iz, aux, prm, T):
        dens = prm['rain']
        if dens < 0.01: return img
        Wd = self.Wd; cam = v.pos
        n = int(3200 * dens); i = np.arange(n)
        Tx, Ty, Tz = 26.0, 13.0, 26.0; spd = 6.8; wind = prm['wind']
        bx = hsh(i, 11.0) * Tx; by = hsh(i, 12.0) * Ty; bz = hsh(i, 13.0) * Tz
        y = (by - spd * T) % Ty; x = (bx + wind * spd * T) % Tx; z = bz
        x = cam[0] + ((x - cam[0] + Tx / 2) % Tx) - Tx / 2; z = cam[2] + ((z - cam[2] + Tz / 2) % Tz) - Tz / 2; y = cam[1] - 3.0 + y
        head = np.stack([x, y, z], 1).astype(np.float32); vel = np.array([wind * spd, -spd, 0.0], np.float32)
        tail = head - vel * (1.0 / FPS) * 1.1
        # no rain under the porch roof or under the gate arch timber line / inside the tavern
        pr = Wd.anchors['porch']
        under = (x > pr['x0'] - 0.3) & (x < pr['x1'] + 0.3) & (z > pr['z0'] - 0.6) & (z < pr['z1'] + 14.0) & (y < pr['roof'] + 0.6)
        gy_ = TOWN.ground_y(x, z); keep = ~under & (y > gy_)
        head, tail = head[keep], tail[keep]
        # eave drips: drop columns under the drip lines near the camera
        dh, dt = self._drips(cam, T, dens)
        if dh is not None: head = np.vstack([head, dh]); tail = np.vstack([tail, dt])
        # lamp light on each drop
        Lp, Lc, LI, LR = aux['Lp'], aux['Lc'], aux['LI'], aux['LR']
        near = np.nonzero(np.sqrt(((Lp - cam) ** 2).sum(1)) < 30)[0]
        lc = np.tile(np.array([0.36, 0.42, 0.58], np.float32), (len(head), 1)) * (0.9 + 0.6 * prm['moon'])
        for li in near:
            d2 = ((head - Lp[li]) ** 2).sum(1); lc += Lc[li] * (LI[li] * 1.6 / (1 + d2 * 0.5))[:, None] * (d2 < LR[li] ** 2)[:, None]
        hx, hy, hz = v.project(head); tx_, ty_, tz_ = v.project(tail)
        ok = (hz > 0.35) & (tz_ > 0.35)
        mx = (hx + tx_) / 2; my = (hy + ty_) / 2; ok &= (mx >= 0) & (mx < W) & (my >= 0) & (my < H)
        xi = np.clip(mx.astype(int), 0, W - 1); yi = np.clip(my.astype(int), 0, H - 1)
        ok &= iz[yi, xi] < (2.0 / np.maximum(hz + tz_, 0.02)) * 1.02
        if ok.any():
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            al = np.clip(1.6 / np.maximum(hz, 0.5), 0.18, 0.62) * (0.75 + 0.25 * dens)
            cc = np.clip(lc * 255.0 * 0.85, 0, 255)
            for k_ in np.nonzero(ok)[0]:
                d.line([(float(hx[k_]), float(hy[k_])), (float(tx_[k_]), float(ty_[k_]))], fill=(int(cc[k_, 0]), int(cc[k_, 1]), int(cc[k_, 2]), int(255 * al[k_])), width=1)
            L_ = np.asarray(lay).astype(np.float32); a_ = L_[..., 3:4] / 255.0
            img = img * (1 - a_) + L_[..., :3] * a_
        # splashes on the ground near the camera (bright 1-2 px flecks for one frame)
        m = int(220 * dens); j = np.arange(m) + int(T * FPS) * 977
        ang = hsh(j, 21.0) * 2 * PI; rr = 0.8 + 11.0 * hsh(j, 22.0) ** 0.7
        fwd = v.fwd; base_a = math.atan2(fwd[0], fwd[2])
        px = cam[0] + rr * np.sin(base_a + (ang - PI) * 0.6); pz = cam[2] + rr * np.cos(base_a + (ang - PI) * 0.6)
        py = TOWN.ground_y(px, pz) + 0.03
        pr_ = Wd.anchors['porch']; und = (px > pr_['x0']) & (px < pr_['x1']) & (pz > pr_['z0']) & (pz < pr_['z1'])
        sx, sy, Z = v.project(np.stack([px, py, pz], 1)); xi = sx.astype(int); yi = sy.astype(int)
        ok = (Z > 0.5) & (xi >= 0) & (xi < W) & (yi >= 1) & (yi < H) & ~und
        ok &= iz[np.clip(yi, 0, H - 1), np.clip(xi, 0, W - 1)] < (1.0 / np.maximum(Z, 0.01)) * 1.05
        for a_, b_ in zip(xi[ok], yi[ok]):
            img[b_, a_] = img[b_, a_] * 0.5 + np.array([150, 160, 190]) * 0.5
        return img

    def _drips(self, cam, T, dens):
        H_, T_ = [], []
        for a, b in self.Wd.drips:
            a = np.asarray(a, float); b = np.asarray(b, float)
            m = (a + b) / 2
            if np.linalg.norm(m - cam) > 16 + np.linalg.norm(b - a) / 2: continue
            L = np.linalg.norm(b - a); k = max(2, int(L / 0.28)); u = (np.arange(k) + 0.5) / k
            P0 = a[None] + (b - a)[None] * u[:, None]
            ph = hsh(np.arange(k) + int(a[0] * 31 + a[2] * 17), 7.0)
            gy = TOWN.ground_y(P0[:, 0], P0[:, 2]); hgt = P0[:, 1] - gy
            fall = ((T * (0.7 + 0.6 * dens) + ph) % 1.0)
            y = P0[:, 1] - fall * hgt * 1.0
            keep = hsh(np.arange(k), 9.0) < 0.35 + 0.6 * dens
            hd_ = np.stack([P0[:, 0], y, P0[:, 2]], 1)[keep]; H_.append(hd_); T_.append(hd_ + np.array([0, 0.22, 0]))
        if not H_: return None, None
        return np.vstack(H_).astype(np.float32), np.vstack(T_).astype(np.float32)

    def smoke(self, img, v, iz, prm, T):
        """chimney smoke: soft grey puffs drifting up and with the wind"""
        Wd = self.Wd; cam = v.pos; k = prm['smoke']
        if k < 0.02 or len(Wd.smoke) == 0: return img
        near = Wd.smoke[np.sqrt(((Wd.smoke - cam) ** 2).sum(1)) < 55]
        if len(near) == 0: return img
        add = np.zeros((H, W, 3), np.float32); a_acc = np.zeros((H, W), np.float32)
        for ci, c in enumerate(near):
            for j in range(9):
                age = ((T * 0.11 + j / 9.0 + hsh(ci, 1.0)) % 1.0)
                p = c + np.array([prm['wind'] * 10 * age + 0.4 * math.sin(T * 0.3 + j), age * 5.5, 0.3 * math.cos(T * 0.2 + j * 1.7)])
                sx, sy, Z = v.project(p[None])
                if Z[0] < 0.5 or not (0 <= sx[0] < W and 0 <= sy[0] < H): continue
                if iz[int(sy[0]), int(sx[0])] > 1.0 / Z[0] * 1.02: continue
                r = max(1.0, (0.35 + 0.9 * age) * v.fpx / Z[0]); al = 0.10 * k * math.sin(PI * age)
                R = int(min(40, r * 2)); x0, x1 = int(max(0, sx[0] - R)), int(min(W, sx[0] + R + 1)); y0, y1 = int(max(0, sy[0] - R)), int(min(H, sy[0] + R + 1))
                if x1 <= x0 or y1 <= y0: continue
                g = np.exp(-((self.gx[y0:y1, x0:x1] - sx[0]) ** 2 + (self.gy[y0:y1, x0:x1] - sy[0]) ** 2) / (2 * r * r)) * al
                a_acc[y0:y1, x0:x1] = 1 - (1 - a_acc[y0:y1, x0:x1]) * (1 - g)
        sc = np.asarray(prm['fog'], np.float32) * 1.6 + 10
        return img * (1 - a_acc[..., None]) + sc * a_acc[..., None]

# ======================= output =======================
_WD = None
def world():
    global _WD
    if _WD is None: _WD = World()
    return _WD

def frame_low(T):
    return SH().frame(T)
_SH = None
def SH():
    global _SH
    if _SH is None: _SH = Shader(world())
    return _SH

def upscale(img):
    im = Image.fromarray(img)
    if LOOK == 'soft': return im.resize((W * 2, H * 2), Image.NEAREST).resize((1920, 1080), Image.BILINEAR)
    return im.resize((1920, 1080), Image.NEAREST)

def write_segment(t0, t1, out):
    """frames T in [t0, t1) at 24 fps -> lossless low-res RGB (libx264rgb qp 0)"""
    f0 = int(round(t0 * FPS)); f1 = int(round(t1 * FPS))
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', out], stdin=subprocess.PIPE)
    t_start = time.time()
    for f in range(f0, f1):
        p.stdin.write(frame_low(max(0.0, f / FPS)).tobytes())
        if (f - f0) % 480 == 0: print(f'{out}: {f - f0}/{f1 - f0} frames, {time.time() - t_start:.0f} s', flush=True)
    p.stdin.close(); p.wait(); print('segment done', out, f1 - f0, 'frames', round(time.time() - t_start), 's', flush=True)

def _pt_tri_dist(p, A, B, C):
    """distance from point p to triangles (n, 3) each (vectorised, Ericson's closest-point)"""
    ab = B - A; ac = C - A; ap = p - A
    d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
    bp = p - B; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
    cp = p - C; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-12, 1e-12, va + vb + vc); v_ = vb / den; w_ = vc / den
    Q = A + ab * v_[:, None] + ac * w_[:, None]
    # vertex / edge regions
    reg = [(d1 <= 0) & (d2 <= 0), (d3 >= 0) & (d4 <= d3), (d6 >= 0) & (d5 <= d6)]
    Q = np.where(reg[0][:, None], A, Q); Q = np.where(reg[1][:, None], B, Q); Q = np.where(reg[2][:, None], C, Q)
    eab = (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = d1 / np.where(np.abs(d1 - d3) < 1e-12, 1e-12, d1 - d3); Q = np.where(eab[:, None], A + ab * t[:, None], Q)
    eac = (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = d2 / np.where(np.abs(d2 - d6) < 1e-12, 1e-12, d2 - d6); Q = np.where(eac[:, None], A + ac * t[:, None], Q)
    ebc = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0); t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-12, 1e-12, (d4 - d3) + (d5 - d6))
    Q = np.where(ebc[:, None], B + (C - B) * t[:, None], Q)
    return np.sqrt(((p - Q) ** 2).sum(1))

def camcheck(step=4):
    """clearance (camera vs every triangle incl. the swinging lantern and the pass-4 cameo), turn rates, loop seam"""
    Wd = world(); T_ = Wd.T; tv = T_.tri_v.astype(np.float64); tc = T_.tri_c; tr = T_.tri_r
    worst = []; ts = np.arange(0, LOOP, step / FPS); prev = None; rates = []
    for tl in ts:
        pos, yaw, pitch, info = Wd.cam(tl)
        near = np.nonzero(np.sqrt(((tc - pos) ** 2).sum(1)) < tr + 2.0)[0]
        d = 9.0; who = ''
        if len(near):
            dd = _pt_tri_dist(pos, tv[near, 0], tv[near, 1], tv[near, 2]); i = int(np.argmin(dd)); d = float(dd[i]); who = f'static face {T_.tri_f[near[i]]} col {tuple(T_.col[T_.tri_f[near[i]]].astype(int))}'
        for TT in (tl, 1800.0 + tl):                                   # pass 1 (lantern) and pass 4 (lantern + cameo)
            dyn, DB = dyn_table(Wd, TT, tl, params(TT))
            if dyn is not None:
                dd = _pt_tri_dist(pos, dyn.tri_v[:, 0].astype(float), dyn.tri_v[:, 1].astype(float), dyn.tri_v[:, 2].astype(float))
                if dd.min() < d: d = float(dd.min()); who = 'dynamic (lantern / cameo)'
        worst.append((d, tl, who, info['zone']))
        if prev is not None:
            dy = (yaw - prev[0] + PI) % (2 * PI) - PI; rates.append((abs(math.degrees(dy)) * FPS / step, abs(math.degrees(pitch - prev[1])) * FPS / step, tl))
        prev = (yaw, pitch)
    worst.sort()
    print('min clearance per zone:')
    for z, a, b in ZONES:
        zz = [w for w in worst if w[3] == z]; m = min(zz)
        print(f'  {z:9s} {m[0]:.2f} m at loop {m[1]:6.1f} s  ({m[2]})')
    bad = [w for w in worst if w[0] < 0.8]
    print('samples under 0.8 m:', len(bad), [(round(w[0], 2), round(w[1], 1), w[2]) for w in bad[:12]])
    r = np.array(rates); print('yaw rate max %.1f deg/s (p99 %.1f), pitch rate max %.1f deg/s' % (r[:, 0].max(), np.percentile(r[:, 0], 99), r[:, 1].max()))
    i = int(np.argmax(r[:, 0])); print('  fastest turn at loop', round(r[i, 2], 1))
    a = Wd.cam(0.0); b = Wd.cam(LOOP - 1.0 / FPS); c = Wd.cam(1.0 / FPS)
    print('loop seam: pos jump last->first %.4f m (a normal step %.4f m), yaw %.3f deg, pitch %.3f deg' % (
        float(np.linalg.norm(a[0] - b[0])), float(np.linalg.norm(c[0] - a[0])), math.degrees((a[1] - b[1] + PI) % (2 * PI) - PI), math.degrees(a[2] - b[2])))

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'still'
    if mode == 'still':
        ts = [float(x) for x in sys.argv[2].split(',')]; sc = float(os.environ.get('SCALE', '0.5')); cols = int(os.environ.get('COLS', '2'))
        ims = []
        for t in ts:
            t0 = time.time(); a = frame_low(t); print('frame', t, round(time.time() - t0, 2), 's', flush=True)
            ims.append(upscale(a).resize((int(1920 * sc), int(1080 * sc)), Image.BILINEAR))
        rows = -(-len(ims) // cols); w_, h_ = ims[0].size
        sheet = Image.new('RGB', (cols * (w_ + 4), rows * (h_ + 4)), (0, 0, 0))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * (w_ + 4), (i // cols) * (h_ + 4)))
        out = os.environ.get('OUTP', os.path.join(OUT, 'rtw_still.png')); sheet.save(out); print('wrote', out)
    elif mode == 'camcheck':
        camcheck()
    elif mode == 'seg':
        write_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
