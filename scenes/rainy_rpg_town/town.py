"""OAKHAVEN - the rainy PS1 RPG town (16 Dec 2026, ps1_rainy_town_walk_1h). Builds the whole static set along the closed route.

    from scenes.rainy_rpg_town import town
    S = town.build()      # dict: faces, book (lights / windows / decals / drips / smoke / glows / puddles), ground_y, route, anchors

Zones (route.ZONES): gate (stone wall + gate towers + timber arch, guardhouse, high street), plaza (stalls, fountain), alley
(timber houses leaning in, hanging sword / potion / bread signs), bridge (canal, arched stone bridge with a plank deck, reeds),
tavern (THE SLEEPY SLIME INN, covered porch over the walk), tower (stepping stones, the mage tower with its blue-violet
observatory window), overlook (hill path outside the walls, fence, bench, the town below)."""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.rainy_rpg_town import parts as P, signs
from scenes.rainy_rpg_town.parts import F, Frame, lbox, lquad, kit_tag, tag, V
from scenes.rainy_rpg_town.route import Route, FOUNTAIN_C, TOWER_C

PI = math.pi
WALL_Z = 0.0
CANAL = dict(z0=148.0, z1=156.0, x0=58.0, x1=185.0, water_y=-1.05, bed_y=-1.9)
BRIDGE = dict(x=98.2, half=2.1, z0=145.6, z1=158.4, hump=0.85, p0=147.5, p1=156.5)
PORCH = dict(x0=26.0, x1=53.0, z0=170.4, z1=177.0, y=0.24, roof=3.35)
TAVERN = dict(x0=24.0, x1=55.0, z0=177.0, z1=191.0)
HILL = dict(cx=-66.0, cz=34.0, sx=20.0, sz=42.0, h=18.0)

# ======================= heights =======================
def _sm(u): u = np.clip(u, 0.0, 1.0); return u * u * (3 - 2 * u)
def hill_y(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    h = HILL['h'] * np.exp(-((x - HILL['cx']) ** 2 / (2 * HILL['sx'] ** 2) + (z - HILL['cz']) ** 2 / (2 * HILL['sz'] ** 2)))
    d_in = np.minimum(x + 30.0, z - 0.0)                      # > 0 inside the town (east of x = -30 and north of the wall)
    m = np.where(d_in > 0, 1.0 - _sm(d_in / 8.0), 1.0)
    return h * m
def bridge_y(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    u = (z - BRIDGE['z0']) / (BRIDGE['z1'] - BRIDGE['z0']); on = (np.abs(x - BRIDGE['x']) <= BRIDGE['half'] + 0.6) & (u > 0) & (u < 1)
    return np.where(on, BRIDGE['hump'] * np.sin(PI * np.clip(u, 0, 1)) ** 1.3 + 0.1 * _sm(np.minimum(u, 1 - u) / 0.04), 0.0)
def porch_y(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    dx = np.minimum(x - PORCH['x0'], PORCH['x1'] - x); dz = np.minimum(z - PORCH['z0'], PORCH['z1'] - z)
    return PORCH['y'] * _sm((np.minimum(dx, dz) + 0.35) / 0.7)
def ground_y(x, z):
    """height of the walkable surface (terrain + bridge deck + porch deck); the camera rides on it"""
    return hill_y(x, z) + bridge_y(x, z) + porch_y(x, z)

# ======================= helpers =======================
def _rect(o, yaw, w, d, pad=0.0):
    fr = Frame((o[0], 0.0, o[1]), yaw); return np.array([[p[0], p[2]] for p in (fr(-w / 2 - pad, 0, pad), fr(w / 2 + pad, 0, pad), fr(w / 2 + pad, 0, -d - pad), fr(-w / 2 - pad, 0, -d - pad))])
def _sat(A, B):
    for poly in (A, B):
        for i in range(len(poly)):
            e = poly[(i + 1) % len(poly)] - poly[i]; n = np.array([-e[1], e[0]])
            a = A @ n; b = B @ n
            if a.max() <= b.min() or b.max() <= a.min(): return False
    return True
class Foot:
    """footprint registry: rejects overlaps and anything closer than `clear` metres to the route"""
    def __init__(self, route):
        self.r = route; self.polys = []; ss = np.linspace(0, route.L, 6000, endpoint=False); self.path = route.xz(ss)
    def path_dist(self, poly):
        # distance from polygon (edges) to the dense path points
        best = 1e9
        c = poly.mean(0); near = self.path[np.hypot(*(self.path - c).T) < 40]
        if len(near) == 0: return best
        for i in range(len(poly)):
            a = poly[i]; b = poly[(i + 1) % len(poly)]; ab = b - a; L2 = float(ab @ ab) + 1e-9
            t = np.clip(((near - a) @ ab) / L2, 0, 1); q = a + t[:, None] * ab; best = min(best, float(np.hypot(*(near - q).T).min()))
        inside = all(((poly[(i + 1) % len(poly)] - poly[i])[0] * (near[:, 1] - poly[i][1]) - (poly[(i + 1) % len(poly)] - poly[i])[1] * (near[:, 0] - poly[i][0]) >= 0).all() for i in range(len(poly)))
        return best
    def ok(self, poly, clear, shrink=0.25):
        c = poly.mean(0); sp = c + (poly - c) * (1 - shrink / max(0.5, np.abs(poly - c).max()))
        if any(_sat(sp, q) for q in self.polys): return False
        return self.path_dist(poly) >= clear
    def add(self, poly): self.polys.append(poly)

class Town:
    def __init__(self, seed=7):
        self.rng = np.random.default_rng(seed); self.B = P.Book(); self.Q = []; self.r = Route(ground_y); self.foot = Foot(self.r); self.nh = 0
        self.anchors = {}
    def add(self, Q):
        assert isinstance(Q, list), type(Q); self.Q += Q
    def house(self, o, yaw, w, d, clear, **kw):
        poly = _rect(o, yaw, w, d)
        if not self.foot.ok(poly, clear): return False
        self.foot.add(poly); hid = self.nh; self.nh += 1
        self.add(P.house(self.B, (o[0], 0.0, o[1]), yaw, w, d, self.rng, hid=hid, **kw)); return True
    def filler(self, o, yaw, w, d, clear=6.0):
        poly = _rect(o, yaw, w, d)
        if not self.foot.ok(poly, clear): return False
        self.foot.add(poly); self.add(P.filler_house(self.B, (o[0], 0.0, o[1]), yaw, w, d, self.rng)); return True
    def block(self, poly):
        self.foot.add(np.asarray(poly, float))

    def street_row(self, s0, s1, side, setback, width=(4.6, 7.2), depth=(6.5, 9.0), floors=(2, 3), gaps=0.12, clear=None, **kw):
        """houses along the route between arc s0..s1 on one side (+1 = left of travel), facades `setback` m from the path"""
        s = s0; r = self.r; n = 0
        while s < s1:
            w = float(self.rng.uniform(*width)); pa, pb = r.xz(s), r.xz(s + w); t = pb - pa; L = float(np.hypot(*t)); t = t / L
            left = np.array([-t[1], t[0]]); nrm = left * side
            mid = (pa + pb) / 2 + nrm * setback; f = -nrm; yaw = math.atan2(f[0], f[1])
            d = float(self.rng.uniform(*depth)); fl = int(self.rng.integers(floors[0], floors[1] + 1))
            if self.house(mid, yaw, L + 0.06, d, (setback - 0.35) if clear is None else clear, floors=fl, **kw): n += 1
            s += w + (float(self.rng.uniform(1.4, 3.2)) if self.rng.random() < gaps else 0.0)
        return n

    def lamps_along(self, s0, s1, every, side_off, alt=True, h=2.9):
        r = self.r; s = s0; k = 0
        while s < s1:
            p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
            sd = (1 if k % 2 == 0 else -1) if alt else 1; q = p + left * side_off * sd
            self.add(P.lantern_post(self.B, (q[0], ground_y(q[0], q[1]), q[1]), h=h)); s += every; k += 1

    def puddles_along(self, s0, s1, every, spread=1.4):
        r = self.r; s = s0
        while s < s1:
            p = r.xz(s + self.rng.uniform(-1, 1)); t = r.xz(s + 0.5) - r.xz(s); t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
            q = p + left * self.rng.uniform(-spread, spread)
            if PORCH['x0'] - 0.8 < q[0] < PORCH['x1'] + 0.8 and PORCH['z0'] - 0.8 < q[1] < PORCH['z1']: s += every; continue   # dry porch
            self.add(P.puddle(self.B, (q[0], ground_y(q[0], q[1]), q[1]), float(self.rng.uniform(0.35, 0.9)), self.rng)); s += every * self.rng.uniform(0.7, 1.3)

# ======================= the build =======================
def build(seed=7):
    T = Town(seed); B = T.B; r = T.r; rng = T.rng
    zs = r.zone_s; L = r.L
    def S(name, frac=0.0):
        names = ['gate', 'plaza', 'alley', 'bridge', 'tavern', 'tower', 'overlook']
        i = names.index(name); a = zs[name]; b = zs[names[i + 1]] if i + 1 < len(names) else L + r.s_origin
        return a + (b - a) * frac
    ground(T)
    gate(T); high_street(T, S); plaza(T, S); alley(T, S); canal(T, S); tavern(T, S); tower(T, S); overlook(T, S); fillers(T); horizon(T)
    return dict(faces=T.Q, book=B, ground_y=ground_y, route=r, anchors=T.anchors, foot=T.foot.polys)

# ---------------------------------------------------------------- ground
def ground(T):
    Q = []
    cz0, cz1 = CANAL['z0'], CANAL['z1']
    # town cobbles (leave the canal strip open east of its source)
    for (x0, x1, z0, z1) in ((-30, 190, 0.8, cz0), (-30, CANAL['x0'], cz0, cz1), (-30, 190, cz1, 205)):
        Q.append(F([(x0, 0, z0), (x0, 0, z1), (x1, 0, z1), (x1, 0, z0)], P.COBBLE, 'cobble', kind='ground'))
    # canal: embankment walls, bed, water
    x0, x1 = CANAL['x0'], CANAL['x1']
    for z, sgn in ((cz0, 1), (cz1, -1)):
        Q.append(F([(x0, CANAL['bed_y'], z), (x1, CANAL['bed_y'], z), (x1, 0.0, z), (x0, 0.0, z)], P.STONE_W, 'brick'))
    Q.append(F([(x0, CANAL['bed_y'], cz0), (x0, CANAL['bed_y'], cz1), (x0, 0, cz1), (x0, 0, cz0)], P.STONE_W, 'brick'))
    Q.append(F([(x0, CANAL['water_y'], cz0), (x0, CANAL['water_y'], cz1), (x1, CANAL['water_y'], cz1), (x1, CANAL['water_y'], cz0)], (30, 40, 56), None, kind='water'))
    T.add(Q)
    # terrain west / south (hill, meadows) as a height field, grass; gravel road outside the gate
    def colf(i, j, x, z, y): return P.GRASS if (i * 7 + j * 3) % 5 else P.GRASS_D
    for (xa, xb, za, zb, st) in ((-110, -30, -60, 210, 2.6), (-30, 120, -60, 0.8, 3.0)):
        G = kit.terrain(lambda x, z: float(hill_y(x, z)), xa, xb, za, zb, st, colf, mat='grass')
        T.add(tag(G, kind='ground'))
    # road from the south into the gate (gravel strip slightly above the grass)
    T.add([F([(-2.4, 0.02, -70), (-2.4, 0.02, -1.0), (2.4, 0.02, -1.0), (2.4, 0.02, -70)], P.GRAVEL, 'gravel', kind='ground')])

# ---------------------------------------------------------------- 1 gate
def gate(T):
    B = T.B; Q = []; rng = T.rng
    wz0, wz1, wh = -0.8, 0.8, 4.4
    for (xa, xb) in ((-20.6, -5.6), (5.6, 92.0)):
        Q += kit_tag(kit.box(xa, xb, -0.5, wh, wz0, wz1, P.STONE), 'brick')
        x = xa + 0.4
        while x < xb - 0.6:                                    # merlons
            Q += kit_tag(kit.box(x, x + 0.7, wh, wh + 0.65, wz0, wz0 + 0.45, P.STONE_L), 'brick'); x += 1.25
    T.block([(-20.6, -1), (-5.6, -1), (-5.6, 1), (-20.6, 1)]); T.block([(5.6, -1), (92, -1), (92, 1), (5.6, 1)])
    # round corner tower at the west end
    Q += kit_tag(hd.lathe(np.array([-21.6, -0.5, 0.0]), np.eye(3), [(2.5, 0.0), (2.5, 6.2), (2.9, 6.2), (2.9, 6.9)], 12, P.STONE), 'brick')
    Q += kit_tag(hd.lathe(np.array([-21.6, 6.9, 0.0]), np.eye(3), [(3.1, 0.0), (0.05, 3.0)], 12, P.ROOF[2], cap0=True, cap1=False), 'shingle')
    T.block([(-24.6, -3), (-18.6, -3), (-18.6, 3), (-24.6, 3)])
    # gate towers
    for sx in (-1, 1):
        xa, xb = (2.3, 5.7) if sx > 0 else (-5.7, -2.3)
        Q += kit_tag(kit.box(xa, xb, -0.5, 7.6, -1.7, 1.7, P.STONE_W), 'brick')
        Q += kit_tag(kit.box(xa - 0.2, xb + 0.2, 7.6, 8.0, -1.9, 1.9, P.STONE_L), 'brick')
        c = np.array([(xa + xb) / 2, 8.0, 0.0])
        for (a, b) in (((xa - 0.3, -2.0), (xb + 0.3, -2.0)), ((xb + 0.3, -2.0), (xb + 0.3, 2.0)), ((xb + 0.3, 2.0), (xa - 0.3, 2.0)), ((xa - 0.3, 2.0), (xa - 0.3, -2.0))):
            Q.append(F([(a[0], 8.0, a[1]), (b[0], 8.0, b[1]), (c[0], 10.6, c[2]), (c[0], 10.6, c[2])], P.ROOF[0], 'shingle'))
        T.block([(xa, -1.7), (xb, -1.7), (xb, 1.7), (xa, 1.7)])
        # slit windows (lit) on the outer face and inner face
        for z, yaw in ((-1.72, PI), (1.72, 0.0)):
            fr = Frame(((xa + xb) / 2, 0, z), yaw); q_, g = P.window(B, fr, 0.0, 5.4, 0.22, 0.75, z=0.0, rng=rng, shutters=False, panes=False)
            Q += q_
        # wall lanterns flanking the gate, outside and inside
        for z, yaw in ((-1.7, PI), (1.7, 0.0)):
            fr = Frame((xa if sx > 0 else xb, 0, z), yaw)
            Q += P.wall_lantern(B, fr, (0.55 if (sx > 0) == (yaw == 0.0) else -0.55), 2.75, 0.0, I=1.05, R=10.0)
    # the timber arch: two posts, lintel, a peaked arch on top, knee braces
    for sx in (-1, 1):
        x = sx * 2.12
        Q += kit_tag(kit.box(x - 0.14, x + 0.14, 0.0, 3.75, -1.05, -0.75, P.TIMBER), 'timber')
        Q += kit_tag(hd.limb((x, 3.0, -0.9), (sx * 1.35, 3.72, -0.9), 0.08, 0.08, P.TIMBER, n=4, m=1), 'timber')
    Q += kit_tag(kit.box(-2.45, 2.45, 3.72, 4.0, -1.1, -0.7, P.TIMBER), 'timber')
    for sx in (-1, 1):
        Q += kit_tag(hd.limb((sx * 2.4, 3.95, -0.9), (0.0, 4.75, -0.9), 0.12, 0.12, P.TIMBER_D, n=5, m=2), 'timber')
    Q += kit_tag(kit.box(-0.12, 0.12, 3.95, 4.7, -1.0, -0.8, P.TIMBER), 'timber')
    # sign hanging from the lintel on two short chains (faces south, the approaching walk)
    corners = kit.plate((-0.12, 3.2, -0.96), (0, 0, -1), 2.75, 0.84)
    Q += P.sign_board(B, corners, signs.text_board([('OAKHAVEN', 2), ('POP. 42', 1)], (110, 34), seed=3), thick=0.06)
    for sx in (-1.2, 0.95):
        Q += kit_tag(hd.limb((sx, 3.7, -0.93), (sx, 3.68, -0.93), 0.015, 0.015, P.IRON, n=4, m=1), 'metal')
        Q += kit_tag(kit.box(sx - 0.02, sx + 0.02, 3.7, 3.73, -0.95, -0.91, P.IRON), 'metal')
    T.anchors['gate_lantern_pivot'] = np.array([1.74, 3.72, -0.9])
    T.anchors['gate_sign'] = np.array([0.0, 3.2, -0.96])
    T.add(Q)
    # guardhouse (inside, east), door to the street
    T.house((5.2, 7.0), -PI / 2, 7.0, 6.0, 3.0, floors=2, lit=True, lamp_door=True, lower_stone=True, gable_front=False, door_x=1.2)
    T.add(P.bench((4.65, 0.0, 9.4), -PI / 2, 1.6)); T.add(P.barrel((4.7, 0.0, 4.6))); T.add(P.barrel((4.65, 0.0, 5.4), 0.3, 0.8))
    for k in range(3):                                         # spear rack
        T.add(kit_tag(hd.limb((4.75, 0.05, 2.3 + k * 0.25), (4.65, 2.2, 2.2 + k * 0.25), 0.02, 0.02, P.WOOD_D, n=4, m=1), 'wood'))
        T.add(kit_tag(hd.limb((4.65, 2.2, 2.2 + k * 0.25), (4.63, 2.45, 2.2 + k * 0.25), 0.03, 0.005, P.IRON_L, n=4, m=1), 'metal'))
    T.add(kit_tag(kit.box(4.6, 4.75, 1.0, 1.08, 2.1, 2.9, P.WOOD), 'wood'))
    # west side: stable + hay, the well
    T.house((-5.4, 8.0), PI / 2, 8.0, 6.0, 3.0, floors=1, lit=False, gable_front=False, lower_stone=False)
    T.add(P.well((-4.6, 0.0, 21.0))); T.block([(-5.7, 19.9), (-3.5, 19.9), (-3.5, 22.1), (-5.7, 22.1)])
    T.add(P.lantern_post(T.B, (-3.6, 0.0, 16.5)))
    # outside: milestone + signpost at the hill path junction
    T.add(kit_tag(kit.box(-3.6, -3.2, 0.0, 0.8, -10.2, -9.8, P.STONE_L), 'stone'))
    T.add(kit_tag(kit.box(-10.6, -10.45, 0.0, 2.3, -34.6, -34.45, P.WOOD_D), 'wood'))
    for ang, yy in ((0.5, 2.0), (-0.6, 1.72)):
        fr = Frame((-10.52, yy, -34.52), ang); T.add(lbox(fr, -0.12, 0.85, -0.1, 0.1, -0.03, 0.03, P.WOOD_L, 'wood'))
    T.add(P.lantern_post(T.B, (3.9, 0.0, -9.0), h=2.8))
    T.add(P.lantern_post(T.B, (3.8, 0.0, -24.5), h=2.8)); T.add(P.lantern_post(T.B, (-7.0, 0.0, -36.5), h=2.8))

# ---------------------------------------------------------------- 1b high street
def high_street(T, S):
    r = T.r
    s0 = r.zone_s['gate'] + 34.0; s1 = r.zone_s['plaza'] - 3.0
    T.street_row(s0, s1, +1, 6.2, width=(5.0, 7.5), depth=(6, 8), floors=(1, 2), gaps=0.35)
    T.street_row(s0 - 6, s1, -1, 6.2, width=(5.0, 7.5), depth=(6, 8), floors=(1, 2), gaps=0.35)
    # garden fences on both sides (gaps for the gates)
    rr = np.random.default_rng(3)
    for side in (1, -1):
        s = s0 + 2.0
        while s < s1 - 4:
            a = r.xz(s); b = r.xz(s + 4.0); t = (b - a) / np.linalg.norm(b - a); left = np.array([-t[1], t[0]]) * side * 4.3
            if rr.random() < 0.8: T.add(P.fence([a + left, b + left], h=0.95))
            s += 5.2
    T.lamps_along(s0 + 4, s1, 15.0, 4.35)
    T.puddles_along(r.zone_s['gate'] + 4, s1, 7.0, spread=1.6)
    for k, s in enumerate((s0 + 9, s0 + 27, s0 + 46)):
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]]) * (1 if k % 2 else -1)
        q = p + left * 5.0; T.add(P.barrel((q[0], 0, q[1]))); q2 = p + left * 5.1 + t * 0.9; T.add(P.crate((q2[0], 0, q2[1]), 0.3))
        T.add(P.bush((p + left * 4.9 - t * 2.4)[[0]].tolist() + [0.0] + (p + left * 4.9 - t * 2.4)[[1]].tolist(), 0.7))

# ---------------------------------------------------------------- 2 plaza
def plaza(T, S):
    B = T.B; rng = T.rng; fc = FOUNTAIN_C
    T.block([(-3.5, 80.5), (40.5, 80.5), (40.5, 149.5), (-3.5, 149.5)])          # keep fillers out of the square
    T.add([F([(-3.5, 0.01, 80.5), (-3.5, 0.01, 149.5), (40.5, 0.01, 149.5), (40.5, 0.01, 80.5)], (110, 108, 104), 'flag', kind='ground')])
    # fountain: octagonal basin, water, pillar, bowl, finial
    c = np.array([fc[0], 0.0, fc[1]])
    T.add(kit_tag(hd.lathe(c, np.eye(3), [(3.0, 0.0), (3.0, 0.62), (2.7, 0.62), (2.7, 0.2)], 8, P.STONE_L, cap0=False, cap1=False), 'brick'))
    T.add([dict(f, kind='water') for f in kit.disc(c + V(0, 0.46, 0), 2.72, 8, (34, 48, 66), 'y', emit=False)])
    T.add(kit_tag(hd.lathe(c, np.eye(3), [(0.42, 0.0), (0.32, 1.5), (0.5, 1.55)], 8, P.STONE), 'stone'))
    T.add(kit_tag(hd.lathe(c + V(0, 1.5, 0), np.eye(3), [(0.3, 0.0), (1.15, 0.28), (1.2, 0.36), (1.05, 0.36)], 8, P.STONE_L, cap1=False), 'stone'))
    T.add([dict(f, kind='water') for f in kit.disc(c + V(0, 1.82, 0), 1.04, 8, (40, 56, 76), 'y', emit=False)])
    T.add(kit_tag(hd.lathe(c + V(0, 1.86, 0), np.eye(3), [(0.12, 0.0), (0.09, 0.55), (0.22, 0.7), (0.0, 0.95)], 6, P.STONE_L), 'stone'))
    T.anchors['fountain'] = c.copy()
    # stalls: west row (face east), middle back-to-back, east row (face west)
    for z in (92.5, 99.5, 106.5, 113.5, 120.5): T.add(P.stall(B, (1.6, 0.0, z), PI / 2, rng))
    for z in (99.0, 107.0, 115.0):
        T.add(P.stall(B, (13.9, 0.0, z), -PI / 2, rng)); T.add(P.stall(B, (25.3, 0.0, z), PI / 2, rng))
    T.add(P.stall(B, (37.0, 0.0, 104.0), -PI / 2, rng)); T.add(P.stall(B, (37.0, 0.0, 113.0), -PI / 2, rng)); T.add(P.stall(B, (37.0, 0.0, 122.0), -PI / 2, rng))
    T.add(P.barrel((19.4, 0, 104.0))); T.add(P.barrel((20.2, 0, 104.4), 0.3, 0.8)); T.add(P.crate((19.6, 0, 111.0), 0.4)); T.add(P.crate((19.4, 0.6, 111.1), 0.9, 0.45))
    # lamps round the square
    for (x, z) in ((10.9, 90.0), (28.3, 90.5), (10.9, 125.5), (28.1, 125.5), (15.7, 130.7), (23.4, 130.2)):
        T.add(P.lantern_post(B, (x, 0.0, z), h=3.0))
    # benches facing the fountain
    T.add(P.bench((19.6, 0.0, 128.2), PI, 1.8)); T.add(P.bench((24.9, 0.0, 131.0), -PI * 0.6, 1.6))
    # notice board by the west row
    fr = Frame((1.2, 0, 127.5), PI / 2)
    T.add(lbox(fr, -0.9, 0.9, 1.0, 2.2, -0.05, 0.0, P.WOOD, 'wood'))
    for x in (-0.85, 0.85): T.add(lbox(fr, x - 0.06, x + 0.06, 0.0, 2.45, -0.08, 0.02, P.WOOD_D, 'wood'))
    T.add(lbox(fr, -1.05, 1.05, 2.3, 2.45, -0.3, 0.25, P.ROOF[0], 'shingle'))
    for k, (x, y, w, h) in enumerate(((-0.55, 1.75, 0.5, 0.6), (0.1, 1.85, 0.45, 0.4), (0.55, 1.45, 0.4, 0.5), (-0.2, 1.3, 0.5, 0.3))):
        T.add([lquad(fr, [(x - w / 2, y - h / 2, 0.01), (x + w / 2, y - h / 2, 0.01), (x + w / 2, y + h / 2, 0.01), (x - w / 2, y + h / 2, 0.01)], (214, 204, 178), 'canvas')])
    # facades round the square
    plaza_row(T, [(-4.0, z) for z in np.arange(84.0, 149.0, 7.0)], PI / 2)                 # west, face east
    plaza_row(T, [(x, 150.0) for x in np.arange(0.0, 41.0, 7.2)], PI)                     # north, face south
    plaza_row(T, [(41.0, z) for z in np.arange(98.0, 149.0, 7.0)], -PI / 2)              # east, face west
    plaza_row(T, [(x, 80.0) for x in np.arange(13.0, 35.0, 7.0)], 0.0)                  # south, face north
    T.puddles_along(S('plaza'), S('plaza', 1.0), 6.5, spread=1.8)

def plaza_row(T, pts, yaw):
    for (x, z) in pts:
        fr = Frame((x, 0, z), yaw); w = 6.8 + T.rng.random() * 0.4
        T.house((x, z), yaw, w, float(T.rng.uniform(7, 9)), 2.0, floors=int(T.rng.integers(2, 4)), lamp_door=T.rng.random() < 0.5)

# ---------------------------------------------------------------- 3 alley
def alley(T, S):
    r = T.r; B = T.B; a0, a1 = S('alley') - 2.0, S('bridge') - 3.0
    for side in (1, -1):
        T.street_row(a0, a1, side, 2.15, width=(4.2, 6.4), depth=(6.0, 8.5), floors=(2, 3), gaps=0.06, jetty=0.42, clear=1.75)
    # wall lanterns: attached to the facades (find the facade by offsetting from the path), alternating
    s = a0 + 6.0; k = 0
    while s < a1 - 3:
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]]) * (1 if k % 2 == 0 else -1)
        q = p + left * 2.13; f = -left; yaw = math.atan2(f[0], f[1]); fr = Frame((q[0], 0.0, q[1]), yaw)
        T.add(P.wall_lantern(B, fr, 0.0, 2.55, 0.0, I=0.95, R=8.5, out=0.38)); s += 9.5; k += 1
    # hanging shop signs (bracket from the wall over the alley): sword, potion, bread
    for kind, frac, side in (('sword', 0.17, 1), ('potion', 0.47, -1), ('bread', 0.78, 1)):
        s = a0 + (a1 - a0) * frac; p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]]) * side
        base = p + left * 2.13; tip = p + left * 1.12
        T.add(kit_tag(hd.limb((base[0], 3.05, base[1]), (tip[0], 3.05, tip[1]), 0.025, 0.025, P.IRON, n=4, m=1), 'metal'))
        T.add(kit_tag(hd.limb((base[0], 2.6, base[1]), (base[0] + (tip[0] - base[0]) * 0.5, 3.05, base[1] + (tip[1] - base[1]) * 0.5), 0.02, 0.02, P.IRON, n=4, m=1), 'metal'))
        mid = (base + tip) / 2 - left * 0.02
        # the board hangs in the plane that contains the bracket (seen edge-on from far, face-on as you pass)
        nrm = np.array([t[0], 0.0, t[1]]); cen = np.array([mid[0], 2.66, mid[1]])
        for sgn in (1, -1):
            corners = kit.plate(cen + sgn * nrm * 0.026, sgn * nrm, 0.72, 0.72)
            T.add(P.sign_board(B, corners, signs.icon_board(kind, seed=hash(kind) % 97 + (sgn > 0)), thick=0.025))
        for dx in (-0.25, 0.25):
            c0 = cen + np.array([(tip[0] - base[0]), 0, (tip[1] - base[1])]) / np.linalg.norm(tip - base) * dx
            T.add(kit_tag(hd.limb((c0[0], 3.04, c0[2]), (c0[0], 3.02, c0[2]), 0.01, 0.01, P.IRON, n=3, m=1), 'metal'))
        T.anchors['sign_' + kind] = cen
    # overhead passage (a room bridging the alley) near the middle
    s = a0 + (a1 - a0) * 0.6; p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); yaw = math.atan2(t[0], t[1]); fr = Frame((p[0], 0, p[1]), yaw)
    T.add(lbox(fr, -2.25, 2.25, 3.4, 5.6, -1.6, 1.6, P.PLASTER[2], 'plaster', faces=(1, 1, 0, 0, 0, 1)))
    T.add(lbox(fr, -2.3, 2.3, 3.25, 3.45, -1.65, 1.65, P.TIMBER, 'timber', faces=(1, 1, 0, 0, 0, 1)))
    for zz, yy in ((1.61, 0.0), (-1.61, PI)):
        f2 = Frame(fr(0, 0, zz), yaw + yy); q_, g = P.window(B, f2, 0.0, 4.55, 0.6, 0.7, z=0.0, rng=T.rng); T.add(q_)
    T.add([lquad(fr, [(-2.6, 5.6, 1.9), (2.6, 5.6, 1.9), (2.6, 6.6, 0.0), (-2.6, 6.6, 0.0)], P.ROOF[1], 'shingle')])
    T.add([lquad(fr, [(2.6, 5.6, -1.9), (-2.6, 5.6, -1.9), (-2.6, 6.6, 0.0), (2.6, 6.6, 0.0)], P.ROOF[1], 'shingle')])
    # barrels / crates against the walls, puddles
    s = a0 + 4.0; k = 0
    while s < a1:
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]]) * (1 if k % 3 else -1)
        q = p + left * 1.72
        if T.rng.random() < 0.55: T.add(P.barrel((q[0], 0, q[1]), 0.34, 0.86))
        else: T.add(P.crate((q[0] + left[0] * 0.05, 0, q[1] + left[1] * 0.05), math.atan2(t[0], t[1]), 0.62))
        s += float(T.rng.uniform(7, 13)); k += 1
    T.puddles_along(a0, a1, 4.5, spread=0.9)

# ---------------------------------------------------------------- 4 canal + bridge
def canal(T, S):
    r = T.r; B = T.B; rng = T.rng; bx, bh = BRIDGE['x'], BRIDGE['half']; cz0, cz1 = CANAL['z0'], CANAL['z1']
    T.block([(CANAL['x0'], cz0 - 0.6), (CANAL['x1'], cz0 - 0.6), (CANAL['x1'], cz1 + 0.6), (CANAL['x0'], cz1 + 0.6)])
    # curbs along the edges (not where the bridge lands)
    for z, sgn in ((cz0, -1), (cz1, 1)):
        for (xa, xb) in ((CANAL['x0'], bx - bh - 0.6), (bx + bh + 0.6, CANAL['x1'])):
            T.add(kit_tag(kit.box(xa, xb, 0.0, 0.22, min(z, z + sgn * 0.42), max(z, z + sgn * 0.42), P.STONE_L), 'stone'))
    # the bridge: stone arch (sides + underside), plank deck following the hump, parapets
    zz = np.linspace(BRIDGE['z0'], BRIDGE['z1'], 15)
    yy = [float(bridge_y(bx, z)) for z in zz]
    Q = []
    for i in range(len(zz) - 1):
        za, zb, ya, yb = zz[i], zz[i + 1], yy[i], yy[i + 1]
        for k in range(4):                                       # planks across (x), four strips
            xa = bx - bh + 2 * bh * k / 4; xb = bx - bh + 2 * bh * (k + 1) / 4
            Q.append(F([(xa, ya, za), (xa, yb, zb), (xb, yb, zb), (xb, ya, za)], P.WOOD if (i + k) % 2 else P.WOOD_L, 'wood', kind='ground'))
        for sx in (-1, 1):                                       # deck edge boards (the ramps at both ends have no parapet)
            xe = bx + sx * bh
            Q.append(F([(xe, ya - 0.25, za), (xe, yb - 0.25, zb), (xe, yb, zb), (xe, ya, za)], P.WOOD_D, 'wood'))
    zp = np.linspace(BRIDGE['p0'], BRIDGE['p1'], 11); yp = [float(bridge_y(bx, z)) for z in zp]
    def arch_y(z):
        u = (z - cz0 + 0.5) / (cz1 - cz0 + 1.0); return CANAL['water_y'] + 0.2 + 1.3 * math.sin(PI * min(1, max(0, u))) if cz0 - 0.5 < z < cz1 + 0.5 else 0.0
    for i in range(len(zp) - 1):
        za, zb, ya, yb = zp[i], zp[i + 1], yp[i], yp[i + 1]
        for sx in (-1, 1):                                       # parapet walls (stone) over the water span only
            xo = bx + sx * (bh + 0.45); xi = bx + sx * bh
            for xw in (xo, xi):
                Q.append(F([(xw, ya - 0.3 if xw == xo else ya, za), (xw, yb - 0.3 if xw == xo else yb, zb), (xw, yb + 0.95, zb), (xw, ya + 0.95, za)], P.STONE_L, 'brick'))
            Q.append(F([(xo, ya + 0.95, za), (xo, yb + 0.95, zb), (xi, yb + 0.95, zb), (xi, ya + 0.95, za)], P.STONE, 'stone'))
            Q.append(F([(xo, arch_y(za), za), (xo, arch_y(zb), zb), (xo, yb - 0.3, zb), (xo, ya - 0.3, za)], P.STONE_W, 'brick'))
    for z, y in ((zp[0], yp[0]), (zp[-1], yp[-1])):              # parapet end caps
        for sx in (-1, 1):
            xo = bx + sx * (bh + 0.45); xi = bx + sx * bh
            Q.append(F([(xi, y, z), (xo, y - 0.3, z), (xo, y + 0.95, z), (xi, y + 0.95, z)], P.STONE_L, 'brick'))
    # arch soffit (underside)
    for i in range(len(zz) - 1):
        za, zb = zz[i], zz[i + 1]
        if cz0 - 0.5 < za < cz1 + 0.5:
            u0 = (za - cz0 + 0.5) / (cz1 - cz0 + 1.0); u1 = (zb - cz0 + 0.5) / (cz1 - cz0 + 1.0)
            ya_, yb_ = CANAL['water_y'] + 0.2 + 1.3 * math.sin(PI * min(1, u0)), CANAL['water_y'] + 0.2 + 1.3 * math.sin(PI * min(1, u1))
            Q.append(F([(bx - bh - 0.45, ya_, za), (bx + bh + 0.45, ya_, za), (bx + bh + 0.45, yb_, zb), (bx - bh - 0.45, yb_, zb)], P.STONE_D, 'brick'))
    T.add(Q)
    T.block([(bx - bh - 0.5, BRIDGE['z0']), (bx + bh + 0.5, BRIDGE['z0']), (bx + bh + 0.5, BRIDGE['z1']), (bx - bh - 0.5, BRIDGE['z1'])])
    for (x, z) in ((bx - bh - 0.22, BRIDGE['p0'] + 1.2), (bx + bh + 0.22, BRIDGE['p0'] + 1.2), (bx - bh - 0.22, BRIDGE['p1'] - 1.2), (bx + bh + 0.22, BRIDGE['p1'] - 1.2)):
        y = float(bridge_y(bx, z)) + 0.95
        T.add(kit_tag(kit.box(x - 0.2, x + 0.2, y - 0.1, y + 0.35, z - 0.2, z + 0.2, P.STONE_L), 'stone'))
        T.add(P.lamp_head(B, (x, y + 0.62, z), s=1.0, I=1.0, R=9.5))
        T.add(kit_tag(kit.box(x - 0.03, x + 0.03, y + 0.35, y + 0.42, z - 0.03, z + 0.03, P.IRON), 'metal'))
    T.anchors['bridge'] = np.array([bx, float(bridge_y(bx, (cz0 + cz1) / 2)), (cz0 + cz1) / 2])
    # reeds along both walls (east of the bridge more, west a few), a moored rowboat, mooring posts
    for k in range(26):
        x = float(rng.uniform(CANAL['x0'] + 6, CANAL['x1'] - 6))
        if abs(x - bx) < 4.0: continue
        z = cz0 + 0.5 if k % 2 else cz1 - 0.5
        T.add(P.reeds((x, CANAL['water_y'], z), rng, n=7, h=1.5))
    boat = Frame((118.0, CANAL['water_y'] + 0.05, cz1 - 1.4), PI / 2 + 0.06)
    T.add(kit_tag(hd.lathe(boat(0, 0, 0), boat.R @ hd.Rx(PI / 2), [(0.0, -1.9), (0.55, -1.2), (0.7, 0.0), (0.55, 1.2), (0.0, 1.9)], 8, P.WOOD_D,
                           cap0=False, cap1=False), 'wood'))
    for x in (112.0, 124.0, 84.0): T.add(kit_tag(kit.box(x - 0.15, x + 0.15, 0.0, 0.85, cz1 + 0.5, cz1 + 0.8, P.WOOD_D), 'wood'))
    # the culvert the canal comes out of (west end) and the grate where it leaves (east)
    T.add(kit_tag(kit.box(CANAL['x0'] - 1.5, CANAL['x0'], -1.9, 4.5, cz0 - 1.0, cz1 + 1.0, P.STONE), 'brick'))
    # south bank houses (between the alley and the canal) and north bank (the tavern street's south side)
    sb0, sb1 = S('bridge'), r.zone_s['bridge'] + 50.0
    T.street_row(sb0, sb1, -1, 3.6, width=(5.0, 7.0), depth=(6, 8), floors=(2, 3), gaps=0.15, clear=3.2)
    T.lamps_along(sb0 + 6, sb1, 14.0, 3.0, alt=False)
    for x in (70.0, 84.0, 112.0, 126.0, 140.0):
        T.add(P.lantern_post(B, (x, 0.0, cz1 + 1.3), h=2.8))
    T.puddles_along(sb0, S('bridge', 1.0), 7.0, spread=1.2)

# ---------------------------------------------------------------- 5 tavern
def tavern(T, S):
    B = T.B; rng = T.rng; pr = PORCH; tv = TAVERN
    x0, x1, z0, z1 = tv['x0'], tv['x1'], tv['z0'], tv['z1']; Q = []
    T.block([(x0, z0 - 7.0), (x1, z0 - 7.0), (x1, z1), (x0, z1)])
    wallc = (186, 164, 132)
    h1, h2 = 3.4, 2.9
    Q += kit_tag(kit.box(x0, x1, -0.3, h1, z0, z1, hd.shade(P.STONE, 1.05)), 'brick')
    Q += kit_tag(kit.box(x0 - 0.3, x1 + 0.3, h1, h1 + h2, z0 - 0.4, z1 + 0.3, wallc), 'plaster')
    # timbers on the upper south facade
    zf = z0 - 0.42
    for x in np.arange(x0 - 0.2, x1 + 0.4, 1.4):
        Q.append(F([(x - 0.1, h1, zf), (x + 0.1, h1, zf), (x + 0.1, h1 + h2, zf), (x - 0.1, h1 + h2, zf)], P.TIMBER, 'timber'))
    for y in (h1 + 0.05, h1 + h2 - 0.2):
        Q.append(F([(x0 - 0.3, y, zf - 0.005), (x1 + 0.3, y, zf - 0.005), (x1 + 0.3, y + 0.2, zf - 0.005), (x0 - 0.3, y + 0.2, zf - 0.005)], P.TIMBER, 'timber'))
    # big roof, ridge along x, two chimneys, dormers
    ytop = h1 + h2; dep = (z1 + 0.3 - (z0 - 0.4)) / 2 + 0.5; zm = (z1 + 0.3 + z0 - 0.4) / 2; ridge = ytop + dep * 0.85
    Q.append(F([(x0 - 0.8, ytop - 0.05, z0 - 0.9), (x1 + 0.8, ytop - 0.05, z0 - 0.9), (x1 + 0.8, ridge, zm), (x0 - 0.8, ridge, zm)], P.ROOF[0], 'shingle'))
    Q.append(F([(x1 + 0.8, ytop - 0.05, z1 + 0.8), (x0 - 0.8, ytop - 0.05, z1 + 0.8), (x0 - 0.8, ridge, zm), (x1 + 0.8, ridge, zm)], P.ROOF[0], 'shingle'))
    for x in (x0 - 0.3, x1 + 0.3):
        Q.append(F([(x, ytop, z0 - 0.4), (x, ytop, z1 + 0.3), (x, ridge - 0.2, zm), (x, ridge - 0.2, zm)], wallc, 'plaster'))
    for cx in (x0 + 4.0, x1 - 5.0):
        Q += kit_tag(kit.box(cx - 0.45, cx + 0.45, ytop, ridge + 1.1, zm + 1.0, zm + 1.9, P.STONE_D), 'brick'); B.smoke.append(np.array([cx, ridge + 1.25, zm + 1.45]))
    T.add(Q)
    # windows: ground floor big warm (always lit), upper floor some lit; the door, ajar with warm light
    def south_frame(x): return Frame((x, 0.0, z0), PI)
    for x in (x0 + 2.5, x0 + 6.5, x0 + 10.5, x1 - 10.5, x1 - 6.5, x1 - 2.5):
        q_, g = P.window(B, south_frame(x), 0.0, 1.55, 1.15, 1.2, z=0.0, lit=True, rng=rng, shutters=False, col=(255, 186, 104)); T.add(q_)
        B.lights.append(dict(p=np.array([x, 1.4, z0 - 1.3]), col=(255, 170, 90), I=0.55, R=5.5, grp=g, kind='spill'))
    for x in np.arange(x0 + 2.0, x1 - 1.0, 3.6):
        q_, g = P.window(B, Frame((x, 0.0, z0 - 0.42), PI), 0.0, h1 + 1.4, 0.7, 0.85, z=0.0, rng=rng); T.add(q_)
    dc = (x0 + x1) / 2
    fr = south_frame(dc)
    T.add([lquad(fr, [(-0.75, 0.24, 0.02), (0.75, 0.24, 0.02), (0.75, 2.5, 0.02), (-0.75, 2.5, 0.02)], (255, 176, 96), emit=True, kind='window', grp=B.grp(), bias=0.0)])
    B.windows.append(dict(grp=B.ngrp - 1, c=fr(0, 1.3, 0.02), n=fr.ez.copy(), col=(255, 176, 96), rank=0.0, house=-1, w=1.5, h=2.2, door=True))
    T.add([lquad(fr, [(0.75, 0.24, 0.05), (0.95, 0.24, 0.9), (0.95, 2.5, 0.9), (0.75, 2.5, 0.05)], P.DOOR[0], 'wood')])     # door swung open
    T.add(lbox(fr, -1.0, 1.0, 2.5, 2.7, 0.0, 0.12, P.TIMBER, 'timber'))
    B.lights.append(dict(p=np.array([dc, 1.3, z0 - 1.5]), col=(255, 160, 80), I=0.9, R=7.0, grp=-1, kind='hearth'))
    T.add(P.wall_lantern(B, fr, 1.45, 2.65, 0.0, I=1.1, R=9.0))
    T.anchors['tavern_door'] = np.array([dc, 1.2, z0])
    # the inn board high on the facade + a hanging sign at the porch's east end
    T.add(P.sign_board(B, kit.plate((dc, h1 + 1.45, z0 - 0.5), (0, 0, -1), 5.2, 1.17), signs.inn_board(), col=(60, 74, 96), thick=0.08))
    # porch: deck, posts, beam, roof sloping down to the street side
    px0, px1, pz0, pz1, py, ry = pr['x0'], pr['x1'], pr['z0'], pr['z1'], pr['y'], pr['roof']
    Q = []
    for i, x in enumerate(np.arange(px0, px1, 0.5)):
        Q.append(F([(x, py, pz0), (x, py, pz1), (min(px1, x + 0.5), py, pz1), (min(px1, x + 0.5), py, pz0)], P.WOOD if i % 2 else P.WOOD_L, 'wood', kind='ground'))
    Q.append(F([(px0, 0.0, pz0), (px1, 0.0, pz0), (px1, py, pz0), (px0, py, pz0)], P.WOOD_D, 'wood'))
    for x in (px0, px1): Q.append(F([(x, 0.0, pz0), (x, 0.0, pz1), (x, py, pz1), (x, py, pz0)], P.WOOD_D, 'wood'))
    for x in np.linspace(px0 + 0.2, px1 - 0.2, 7):
        Q += kit_tag(kit.box(x - 0.13, x + 0.13, py, ry, pz0 - 0.13, pz0 + 0.13, P.TIMBER), 'timber')
    Q += kit_tag(kit.box(px0 - 0.1, px1 + 0.1, ry - 0.08, ry + 0.18, pz0 - 0.18, pz0 + 0.18, P.TIMBER), 'timber')
    Q.append(F([(px0 - 0.4, ry + 0.15, pz0 - 0.75), (px1 + 0.4, ry + 0.15, pz0 - 0.75), (px1 + 0.4, ry + 0.75, pz1), (px0 - 0.4, ry + 0.75, pz1)], P.ROOF[3], 'shingle'))
    Q.append(F([(px0 - 0.4, ry + 0.08, pz0 - 0.75), (px1 + 0.4, ry + 0.08, pz0 - 0.75), (px1 + 0.4, ry + 0.68, pz1), (px0 - 0.4, ry + 0.68, pz1)], P.WOOD_D, 'wood'))
    for x in np.linspace(px0 + 0.2, px1 - 0.2, 13):            # rafters under the roof
        Q += kit_tag(hd.limb((x, ry + 0.06, pz0 - 0.6), (x, ry + 0.66, pz1), 0.05, 0.05, P.TIMBER_D, n=4, m=1), 'timber')
    T.add(Q)
    B.drips.append((np.array([px0 - 0.4, ry + 0.12, pz0 - 0.75]), np.array([px1 + 0.4, ry + 0.12, pz0 - 0.75])))
    T.anchors['porch'] = dict(x0=px0, x1=px1, z0=pz0, z1=pz1, y=py, roof=ry)
    # bench against the facade (the pass-4 cameo sits here), barrels at the porch ends, a lantern hanging from the beam
    T.add(P.bench((dc - 3.8, py, z0 - 0.42), PI, 2.4, back=False)); T.anchors['bench'] = np.array([dc - 3.8, py, z0 - 0.42])
    T.add(P.bench((dc + 6.5, py, z0 - 0.42), PI, 1.8))
    for (x, z) in ((px0 + 0.7, z0 - 0.7), (px0 + 1.45, z0 - 0.75), (px1 - 0.7, z0 - 0.7), (px0 + 0.9, z0 - 1.5)):
        T.add(P.barrel((x, py, z), 0.34, 0.86))
    for x in (dc - 8.5, dc + 9.0):
        T.add(kit_tag(hd.limb((x, ry - 0.08, pz0 + 0.0), (x, ry - 0.45, pz0 + 0.0), 0.012, 0.012, P.IRON, n=4, m=1), 'metal'))
        T.add(P.lamp_head(B, (x, ry - 0.68, pz0), s=0.9, I=1.0, R=8.0))
    # hanging inn sign at the east end over the walk (bracket from the corner post)
    base = np.array([px1 + 0.05, 2.95, pz0]); tip = np.array([px1 + 1.05, 2.95, pz0])
    T.add(kit_tag(hd.limb(tuple(base), tuple(tip), 0.025, 0.025, P.IRON, n=4, m=1), 'metal'))
    cen = np.array([px1 + 0.56, 2.48, pz0])
    for sgn in (1, -1):
        T.add(P.sign_board(B, kit.plate(cen + np.array([0, 0, sgn * 0.026]), (0, 0, sgn), 0.8, 0.8), signs.icon_board('slime', seed=11 + sgn), thick=0.025))
    # the rest of the tavern street: houses south (canal side) and north (east of the inn), lamps, puddles
    ts0, ts1 = S('bridge', 0.82), S('tavern', 1.0) - 2.0
    T.street_row(ts0, ts1, -1, 3.4, width=(5.0, 7.0), depth=(6, 8), floors=(2, 3), gaps=0.18, clear=3.0)
    T.street_row(ts0, ts1, 1, 4.6, width=(5.0, 7.0), depth=(6, 8.5), floors=(2, 3), gaps=0.15, clear=4.0)
    T.lamps_along(S('tavern', 0.45), ts1, 14.0, 3.0)
    T.lamps_along(S('bridge', 0.6), S('tavern', 0.12), 12.0, 3.0)
    T.puddles_along(S('bridge', 0.8), S('tavern', 1.0), 6.5, spread=1.3)
    # village green with an old oak, a bench
    T.add(P.tree_round((-6.0, 0.0, 173.5), h=7.5, r=3.0, rng=rng)); T.block([(-7.5, 172), (-4.5, 172), (-4.5, 175), (-7.5, 175)])
    T.add(P.bench((-6.0, 0.0, 177.0), 0.0, 1.7))

# ---------------------------------------------------------------- 6 mage tower
def tower(T, S):
    B = T.B; rng = T.rng; yb = float(hill_y(TOWER_C[0] + 4.4, TOWER_C[1])); c = np.array([TOWER_C[0], yb, TOWER_C[1]]); R0 = 4.4
    T.block([(c[0] - 5.5, c[2] - 5.5), (c[0] + 5.5, c[2] - 5.5), (c[0] + 5.5, c[2] + 5.5), (c[0] - 5.5, c[2] + 5.5)])
    Q = kit_tag(hd.lathe(c + V(0, -0.4, 0), np.eye(3), [(R0 + 0.3, 0.0), (R0 + 0.3, 1.0), (R0, 1.2), (R0, 17.0)], 16, (112, 112, 124), cap0=False, cap1=False), 'brick')
    Q += kit_tag(hd.lathe(c + V(0, 16.6, 0), np.eye(3), [(R0 + 0.6, 0.0), (R0 + 0.6, 3.2), (R0 + 0.8, 3.4)], 16, (100, 98, 116), cap0=True, cap1=False), 'brick')
    Q += kit_tag(hd.lathe(c + V(0, 20.0, 0), np.eye(3), [(R0 + 1.4, 0.0), (0.08, 7.5)], 16, (64, 56, 96), cap0=True, cap1=False), 'shingle')
    Q += kit_tag(hd.limb(tuple(c + V(0, 27.4, 0)), tuple(c + V(0, 28.6, 0)), 0.05, 0.02, (200, 180, 100), n=4, m=1), 'metal')
    T.add(Q)
    # observatory windows: a ring of tall blue-violet windows on the top drum (emissive, glowing)
    g = B.grp(); vio = (150, 120, 255)
    for k in range(16):
        if k % 2: continue
        a0 = 2 * PI * (k + 0.2) / 16; a1 = 2 * PI * (k + 0.8) / 16; rr = R0 + 0.63
        p0 = c + V(rr * math.sin(a0), 0, rr * math.cos(a0)); p1 = c + V(rr * math.sin(a1), 0, rr * math.cos(a1))
        T.add([F([p0 + V(0, 17.4, 0), p1 + V(0, 17.4, 0), p1 + V(0, 19.4, 0), p0 + V(0, 19.4, 0)], vio, emit=True, kind='window', grp=g, bias=0.0)])
    B.windows.append(dict(grp=g, c=c + V(0, 18.4, 0), n=V(1, 0, 0), col=vio, rank=0.0, house=-1, w=1, h=2, magic=True))
    B.lights.append(dict(p=c + V(0, 18.4, 0), col=(140, 110, 255), I=1.6, R=14.0, grp=g, kind='magic'))
    B.glows.append(dict(p=c + V(0, 18.4, 0), col=(150, 120, 255), r=3.2, grp=g))
    T.anchors['observatory'] = c + V(0, 18.4, 0)
    # telescope out of the drum, facing the sky
    tp = c + V(R0 * 0.75, 19.0, -R0 * 0.4)
    T.add(kit_tag(hd.limb(tuple(tp), tuple(tp + V(1.6, 1.4, -0.6)), 0.16, 0.12, (150, 120, 70), n=8, m=2), 'metal'))
    # spiral of small windows up the tower (some lit, warm)
    for k in range(6):
        a = 0.7 + k * 1.05; y = 2.5 + k * 2.35; n = V(math.sin(a), 0, math.cos(a)); p = c + n * (R0 + 0.02) + V(0, y, 0)
        fr = Frame((p[0], 0.0, p[2]), a); q_, gg = P.window(B, fr, 0.0, y + yb, 0.45, 0.8, z=0.0, rng=rng, shutters=False, lit=(k % 2 == 0)); T.add(q_)
    # door with a blue magic lantern, facing the path (east)
    fr = Frame((c[0] + R0, yb, c[2]), PI / 2)
    T.add(P.door(B, fr, 0.0, 1.2, 2.3, 0.06, col=(70, 60, 110), rng=rng))
    T.add(P.lamp_head(B, fr(0.95, 2.6, 0.35), s=0.9, col=(150, 170, 255), I=1.0, R=8.0))
    # stepping stones along the tower path, hedges, low garden wall, pines, glowing mushrooms
    r = T.r; s = S('tower', 0.0) - 8.0; e = S('tower', 1.0) + 6.0; k = 0
    while s < e:
        p = r.xz(s); t = r.xz(s + 0.3) - p; t /= np.linalg.norm(t); y = float(ground_y(p[0], p[1]))
        rr = 0.36 + 0.1 * rng.random(); off = np.array([-t[1], t[0]]) * (rng.random() - .5) * 0.35
        T.add(tag(kit.disc(np.array([p[0] + off[0], y + 0.035, p[1] + off[1]]), rr, 7, (150, 146, 138), 'y', emit=False), mat='flag', kind='ground'))
        s += 0.75; k += 1
    for k, s in enumerate(np.arange(S('tower', 0.05), S('tower', 0.95), 11.0)):
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
        for sd in (1, -1):
            q = p + left * sd * (3.4 + rng.random())
            if np.hypot(q[0] - c[0], q[1] - c[2]) < 7.5: continue
            T.add(P.bush((q[0], float(ground_y(*q)), q[1]), 0.7 + 0.4 * rng.random()))
    for k, s in enumerate(np.arange(S('tower', 0.1), S('tower', 0.95), 16.0)):
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
        q = p + left * 3.1; T.add(P.lantern_post(B, (q[0], float(ground_y(*q)), q[1]), h=2.6, I=0.85))
    # mushrooms that glow faintly (cyan) in the tower garden
    for k in range(14):
        a = rng.random() * 2 * PI; d = 5.6 + rng.random() * 3.5; q = V(c[0] + d * math.sin(a), 0.0, c[2] + d * math.cos(a))
        if np.hypot(*(r.xz(np.linspace(S('tower'), S('tower', 1), 200)) - q[[0, 2]]).T).min() < 1.8: continue
        y = float(ground_y(q[0], q[2])); gg = B.grp()
        T.add(kit_tag(hd.limb(tuple(q + V(0, y, 0)), tuple(q + V(0, y + 0.18, 0)), 0.03, 0.03, (210, 210, 200), n=4, m=1), None))
        T.add(tag(hd.ellip(tuple(q + V(0, y + 0.2, 0)), np.eye(3), (0.11, 0.06, 0.11), 6, 2, (90, 220, 230), v1=PI * 0.5), emit=True, kind='glass', grp=gg, mat=None))
        B.glows.append(dict(p=q + V(0, y + 0.2, 0), col=(80, 220, 240), r=0.25, grp=gg))
    # pines + trees on the meadow west of the path
    for k in range(40):
        x = float(rng.uniform(-105, -56)); z = float(rng.uniform(-30, 200))
        if np.hypot(x - c[0], z - c[2]) < 8 or np.hypot(*(T.foot.path - np.array([x, z])).T).min() < 6.0: continue
        y = float(ground_y(x, z))
        T.add(P.pine((x, y, z), h=float(rng.uniform(6, 11)), r=float(rng.uniform(1.4, 2.4))) if rng.random() < 0.7 else P.tree_round((x, y, z), h=float(rng.uniform(5, 8)), r=float(rng.uniform(2, 3)), rng=rng))

# ---------------------------------------------------------------- 7 overlook
def overlook(T, S):
    B = T.B; r = T.r; rng = T.rng
    s0, s1 = S('overlook', 0.0) - 20.0, S('overlook', 1.0) + 2.0
    # gravel path ribbon following the terrain
    ss = np.arange(s0, s1, 1.5); Q = []
    for a, b in zip(ss[:-1], ss[1:]):
        pa, pb = r.xz(a), r.xz(b); ta = r.xz(a + 0.3) - pa; ta /= np.linalg.norm(ta); tb = r.xz(b + 0.3) - pb; tb /= np.linalg.norm(tb)
        la = np.array([-ta[1], ta[0]]) * 1.25; lb = np.array([-tb[1], tb[0]]) * 1.25
        pts = [pa + la, pb + lb, pb - lb, pa - la]
        Q.append(F([(p[0], float(ground_y(p[0], p[1])) + 0.04, p[1]) for p in pts], P.GRAVEL, 'gravel', kind='ground'))
    T.add(Q)
    # fence on the town side (left of travel = east while heading south) along the crest
    fs0, fs1 = S('overlook', 0.0) - 4.0, S('overlook', 0.55)
    pts = []
    for s in np.arange(fs0, fs1, 3.0):
        p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
        pts.append(p + left * 1.95)
    T.add(P.fence(pts, h=1.0, y_fn=lambda x, z: float(ground_y(x, z))))
    # the bench at the top, facing the town, and a lone tree
    s = S('overlook', 0.12); p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); left = np.array([-t[1], t[0]])
    q = p - left * 2.3; f = left; yaw = math.atan2(f[0], f[1]); T.add(P.bench((q[0], float(ground_y(*q)), q[1]), yaw, 1.8))
    q2 = p - left * 6.0 - t * 3.0; T.add(P.tree_round((q2[0], float(ground_y(*q2)), q2[1]), h=7.0, r=2.8, rng=rng))
    T.anchors['overlook_view'] = np.array([28.0, -2.0, 95.0])
    # two lamp posts on the way down, a few bushes and rocks
    for frac in (-0.1, 0.18, 0.45, 0.66, 0.84):
        s = S('overlook', frac); p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); q = p - np.array([-t[1], t[0]]) * 2.6
        T.add(P.lantern_post(B, (q[0], float(ground_y(*q)), q[1]), h=2.7, I=0.9))
    for k in range(16):
        s = float(rng.uniform(s0, s1)); p = r.xz(s); t = r.xz(s + 0.5) - p; t /= np.linalg.norm(t); q = p + np.array([-t[1], t[0]]) * rng.choice([-1, 1]) * rng.uniform(3, 7)
        T.add(P.bush((q[0], float(ground_y(*q)), q[1]), 0.5 + 0.4 * rng.random()))

# ---------------------------------------------------------------- fillers + horizon
def fillers(T):
    """background houses on a jittered grid wherever the street rows left space (the overlook sees the whole town)"""
    rng = T.rng
    for x in np.arange(-28.0, 176.0, 9.5):
        for z in np.arange(6.0, 210.0, 10.5):
            o = (x + rng.uniform(-1.5, 1.5), z + rng.uniform(-1.5, 1.5)); yaw = float(rng.choice([0.0, PI / 2, PI, -PI / 2])) + rng.uniform(-0.08, 0.08)
            if o[0] < -14.0 and o[1] < 85.0: continue                  # open gardens below the hill (the overlook sees over them)
            T.filler(o, yaw, float(rng.uniform(5, 7.5)), float(rng.uniform(5.5, 8)), clear=5.5)
    for k in range(30):                                       # trees in back gardens
        x, z = float(rng.uniform(-25, 170)), float(rng.uniform(5, 205))
        poly = _rect((x, z), 0.0, 2.5, 2.5)
        if T.foot.ok(poly, 6.0): T.foot.add(poly); T.add(P.tree_round((x, 0.0, z), h=float(rng.uniform(5, 8)), r=float(rng.uniform(1.8, 2.8)), rng=rng))

def horizon(T):
    """dark rolling hills + forest silhouettes far away (fogged, they give the sky a bottom edge)"""
    rng = T.rng; Q = []; cx, cz = 50.0, 90.0
    n = 36
    for k in range(n):
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n; R = 330.0
        h0 = 22 + 16 * math.sin(3 * a0 + 1) + 8 * math.sin(7 * a0); h1 = 22 + 16 * math.sin(3 * a1 + 1) + 8 * math.sin(7 * a1)
        p0 = (cx + R * math.sin(a0), cz + R * math.cos(a0)); p1 = (cx + R * math.sin(a1), cz + R * math.cos(a1))
        Q.append(F([(p0[0], -5, p0[1]), (p1[0], -5, p1[1]), (p1[0], h1, p1[1]), (p0[0], h0, p0[1])], (34, 44, 50), 'grass'))
    for k in range(70):
        a = rng.random() * 2 * PI; R = float(rng.uniform(140, 240)); x, z = cx + R * math.sin(a), cz + R * math.cos(a)
        Q += P.pine((x, float(hill_y(x, z)), z), h=float(rng.uniform(10, 16)), r=float(rng.uniform(3, 5)), col=(28, 40, 40))
    T.add(Q)
