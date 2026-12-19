"""BRIGHT SUNLIT CREAM & GOLD MIRROR CHAMBER - modular set (Insert Disc 2, 18 Dec 2026; first used by character_helmet).
Palette: warm CREAM marble (cream / pale-gold checker floor, cream walls), GOLD pilasters + trim, tall arched windows on the left wall
throwing bright warm sunbeams, a rose-red runner rug, a big gold-framed arched WALL MIRROR in the back wall.
The mirror is a PS1-era mirror: an opening in the back wall with the whole room reflected behind it (geometry copied across the mirror
plane) - the episode adds its own reflected actors with reflect(Q).

World: floor y = 0, x in [-XW, XW], z in [ZF, MZ]; the mirror plane z = MZ, opening x in [-MW/2, MW/2], y in [MY0, MY1] (+ arch).
    import scenes.mirror_chamber as MC
    MC.static() / MC.dynamic(t) / MC.lights(t) / MC.FOG / MC.FOG_RANGE / MC.AMBIENT / MC.DECALS / MC.CAMS['9x16'][...]
    MC.reflect(Q) -> the faces mirrored behind the glass;  MC.reflect_lights(L)
Stills: python tools/scene_catalog.py mirror_chamber"""
import math
import numpy as np
from nightkit.engine import refresh
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'mirror_chamber'
PALETTE = 'warm cream marble + pale gold checker, gold pilasters and frames, bright sunbeams from arched windows, rose runner rug'
FL_A = (232, 212, 172); FL_B = (196, 156, 92); WALL = (226, 204, 164); WALL_D = (214, 190, 150); GOLD = (206, 156, 58); GOLD_D = (160, 116, 40)
RUG = (178, 52, 64); RUG_B = (222, 178, 70); CEIL = (214, 190, 150); GLASS = (210, 236, 250)
FOG = (240, 220, 186); FOG_RANGE = (18.0, 40.0); AMBIENT = 0.34
XW, ZF, MZ, HT = 4.2, -5.0, 6.0, 4.6
MW, MY0, MY1 = 1.5, 0.12, 2.5                                  # the mirror opening (+ a half-round arch on top)
WINDOWS = [-1.8, 1.6]                                          # z of the arched windows in the left wall (x = -XW)

def _arch_pts(cx, y1, w, n=8):
    return [(cx + w / 2 * math.cos(PI * k / n), y1 + w / 2 * math.sin(PI * k / n)) for k in range(n + 1)]
def room():
    Q = kit.tiles_floor(-XW, XW, ZF, MZ, 0.0, 0.8, lambda i, j: FL_A if (i + j) % 2 else FL_B, 'stone')
    Q += [q([(-0.7, 0.004, ZF), (0.7, 0.004, ZF), (0.7, 0.004, MZ - 0.4), (-0.7, 0.004, MZ - 0.4)][::-1], RUG, mat='cloth')]
    for sx in (-1, 1): Q.append(q([(sx * 0.7, 0.005, ZF), (sx * 0.62, 0.005, ZF), (sx * 0.62, 0.005, MZ - 0.4), (sx * 0.7, 0.005, MZ - 0.4)][::(1 if sx > 0 else -1)], RUG_B, mat='cloth'))
    def wc(i, j): return (WALL, WALL_D)[(i + j) % 2]
    # back wall (the mirror wall) with the opening
    x0, x1 = -MW / 2, MW / 2; top = MY1 + MW / 2
    Q += kit.wall_z(MZ, -XW, x0, 0, HT, 0.9, 0.9, wc, 'canvas') + kit.wall_z(MZ, x1, XW, 0, HT, 0.9, 0.9, wc, 'canvas')
    Q += kit.wall_z(MZ, x0, x1, top, HT, 0.9, 0.9, wc, 'canvas') + kit.wall_z(MZ, x0, x1, 0, MY0, 0.9, 0.9, wc, 'canvas')
    ap = _arch_pts(0.0, MY1, MW)
    for (ax, ay), (bx, by) in zip(ap, ap[1:]):                                       # fill between the arch and the top band
        Q.append(q([(ax, ay, MZ), (bx, by, MZ), (bx, top, MZ), (ax, top, MZ)][::-1], WALL, mat='canvas'))
    Q += kit.wall_z(ZF, -XW, XW, 0, HT, 0.9, 0.9, wc, 'canvas')
    Q += kit.wall_x(XW, ZF, MZ, 0, HT, 0.9, 0.9, wc, 'canvas')
    def skip_win(zm, ym): return any(abs(zm - wz) < 0.55 and 0.9 < ym < 3.3 for wz in WINDOWS)
    Q += kit.wall_x(-XW, ZF, MZ, 0, HT, 0.9, 0.9, wc, 'canvas', skip=skip_win)
    for wz in WINDOWS:                                                                # window light panes (bright, emissive)
        zz0, zz1 = None, None
        for a, b in kit._steps(ZF, MZ, 0.9):
            if abs((a + b) / 2 - wz) < 0.55: zz0 = a if zz0 is None else min(zz0, a); zz1 = b if zz1 is None else max(zz1, b)
        ys = [a for a, b in kit._steps(0, HT, 0.9) if 0.9 < (a + b) / 2 < 3.3]; yy0 = min(ys); yy1 = max(b for a, b in kit._steps(0, HT, 0.9) if 0.9 < (a + b) / 2 < 3.3)
        Q.append(q([(-XW - 0.05, yy0, zz0), (-XW - 0.05, yy0, zz1), (-XW - 0.05, yy1, zz1), (-XW - 0.05, yy1, zz0)][::-1], (255, 246, 214), emit=True))
        Q += box(-XW, -XW + 0.08, yy0, yy1, (zz0 + zz1) / 2 - 0.03, (zz0 + zz1) / 2 + 0.03, GOLD_D, mat='metal') + box(-XW, -XW + 0.08, (yy0 + yy1) / 2 - 0.03, (yy0 + yy1) / 2 + 0.03, zz0, zz1, GOLD_D, mat='metal')
    Q += kit.tiles_ceiling(-XW, XW, ZF, MZ, HT, 1.2, lambda i, j: CEIL, 'stone')
    for x in (-XW + 0.02, XW - 0.02):                                                 # gold pilasters + trims
        for z in np.arange(ZF + 0.9, MZ - 0.2, 1.8):
            if x < 0 and any(abs(z - wz) < 0.75 for wz in WINDOWS): continue
            Q += box(x - 0.1, x + 0.1, 0, HT, z - 0.12, z + 0.12, GOLD, mat='metal')
    for x in (-2.4, -1.2, 1.2, 2.4): Q += box(x - 0.11, x + 0.11, 0, HT, MZ - 0.12, MZ, GOLD, mat='metal')
    Q += box(-XW, XW, HT - 0.18, HT - 0.08, MZ - 0.06, MZ, GOLD, mat='metal') + box(-XW, XW, 0, 0.22, MZ - 0.05, MZ, GOLD_D, mat='metal')
    return Q
def mirror_frame():
    """thick ornate gold frame round the opening (on the room side), a crest on top"""
    Q = []; x0, x1 = -MW / 2, MW / 2; w = 0.16; z0, z1 = MZ - 0.1, MZ
    Q += box(x0 - w, x0, MY0 - w, MY1, z0, z1, GOLD, mat='metal') + box(x1, x1 + w, MY0 - w, MY1, z0, z1, GOLD, mat='metal')
    Q += box(x0 - w, x1 + w, MY0 - w, MY0, z0, z1, GOLD, mat='metal')
    ap = _arch_pts(0.0, MY1, MW); ao = _arch_pts(0.0, MY1, MW + 2 * w)
    for i in range(len(ap) - 1):
        a, b, c, d = ap[i], ap[i + 1], ao[i + 1], ao[i]
        Q.append(q([(a[0], a[1], z0), (b[0], b[1], z0), (c[0], c[1], z0), (d[0], d[1], z0)][::-1], GOLD, mat='metal'))
        Q.append(q([(a[0], a[1], z0), (a[0], a[1], z1), (b[0], b[1], z1), (b[0], b[1], z0)], GOLD_D, mat='metal'))
    Q += kit.obox((0, MY1 + MW / 2 + w + 0.12, MZ - 0.08), 0.0, (0.16, 0.16, 0.05), GOLD, mat='metal')
    Q += kit.obox((0, MY1 + MW / 2 + w + 0.12, MZ - 0.14), PI / 4, (0.07, 0.07, 0.02), (200, 40, 60), emit=True)
    return Q
def sunbeams():
    """soft emissive slabs from the windows across the floor (one-sided, pale gold)"""
    Q = []
    for wz in WINDOWS:
        a = np.array([-XW, 3.2, wz]); d = np.array([2.6, -3.2, 0.9])
        for k, (w0, c) in enumerate(((0.3, (255, 236, 190)),)):
            p0 = a + (0, 0, -w0); p1 = a + (0, 0, w0); p2 = a + d + (0, 0, w0 + 0.2); p3 = a + d + (0, 0, -w0 - 0.2)
            Q.append(q([p0, p1, p2, p3][::-1], tuple(int(v * 0.8) for v in c), emit=True))
        b = a + d; Q.append(q([(b[0] - 0.6, 0.006, wz - 0.75), (b[0] - 0.6, 0.006, wz + 0.95), (b[0] + 0.9, 0.006, wz + 1.0), (b[0] + 0.9, 0.006, wz - 0.8)], (255, 238, 196), emit=True))
    return Q
def reflect(Q):
    """mirror copies of faces across the glass plane z = MZ (winding reversed so they still face the room)"""
    out = []
    for f in Q:
        g = dict(f); g['p'] = [(p[0], p[1], 2 * MZ - p[2]) for p in f['p']][::-1]; refresh(g); out.append(g)
    return out
def reflect_lights(L): return [((p[0], p[1], 2 * MZ - p[2]), c, k) for p, c, k in L]
_ST = None
def static():
    global _ST
    if _ST is None:
        S = room() + mirror_frame(); _ST = S + reflect([f for f in S if f['c'][2] < MZ - 0.05])
    return list(_ST)
def dynamic(t):
    Q = []
    for k in range(18):                                                             # gold dust in the sunbeams
        u = ((t * 0.05 + k * 0.173) % 1.0); x = -3.6 + 2.6 * ((k * 0.391) % 1); y = 0.6 + 2.6 * ((k * 0.57) % 1) + 0.15 * math.sin(t + k)
        z = WINDOWS[k % 2] - 0.6 + 1.2 * u; s = 0.02
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (255, 236, 170), emit=True))
    for k in range(5):                                                              # the mirror's twinkles (on the glass plane)
        ph = (t * 0.7 + k * 0.29) % 1.0; s = 0.045 * math.sin(PI * ph)
        x = -0.5 + ((k * 0.61) % 1.0); y = 0.6 + 1.7 * ((k * 0.37) % 1.0); c = np.array([x, y, MZ - 0.012])
        if s > 0.005: Q += [q([c + (0, s * 2, 0), c + (s * 0.4, 0, 0), c + (0, -s * 2, 0), c + (-s * 0.4, 0, 0)][::-1], (255, 255, 255), emit=True),
                            q([c + (-s * 2, 0, 0), c + (0, s * 0.4, 0), c + (s * 2, 0, 0), c + (0, -s * 0.4, 0)][::-1], (255, 255, 255), emit=True)]
    return Q + sunbeams()
def lights(t):
    return [((-3.0, 3.2, -1.6), (255, 226, 180), 1.9), ((-3.0, 3.2, 1.8), (255, 226, 180), 1.9), ((1.5, 3.8, 2.0), (255, 216, 176), 1.1), ((0.0, 2.0, -3.5), (255, 232, 204), 1.0)]
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((1.05, 1.65, 2.5), (-0.2, 1.55, 5.4), 56), mirror=shot((0.0, 1.6, 2.2), (0.0, 1.5, 6.0), 58), wide=shot((2.6, 2.2, -2.5), (-0.5, 1.4, 4.0), 64)),
    '16x9': dict(wide=shot((3.0, 2.4, -3.8), (-0.5, 1.4, 4.0), 78)),
}
