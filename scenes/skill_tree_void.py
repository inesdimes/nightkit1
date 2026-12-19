"""DEEP MIDNIGHT NAVY SKILL-TREE VOID - modular set (Insert Disc 2, 18 Dec 2026; first used by skill_tree_phd).
Palette: a deep midnight-NAVY void (fog + sky = navy, faint star specks) around a floating dark navy stone platform with a cyan rune
ring; behind it a COLOSSAL glowing skill web (~1,500 cyan nodes on 30 rings, links in dim electric cyan, the allocated path + notables
in GOLD, 5 gold keystones on the rim), a near layer of big floating nodes the hero can touch, two red warning beacons on the rim.

World: platform top y = 0, centre (0, 0, 0), radius PR; the web is a shallow bowl facing -z, centre WEB_C, radius WEB_R.
    import scenes.skill_tree_void as SV
    SV.static() / SV.dynamic(t) / SV.lights(t) / SV.FOG / SV.FOG_RANGE / SV.AMBIENT / SV.DECALS / SV.CAMS['9x16'][...]
    SV.web_pt(r, a) (world point on the web) / SV.NODES (list of dicts: p, ring, kind, on) / SV.beacon(t, k) / SV.node(c, r, col, k)
Stills: python tools/scene_catalog.py skill_tree_void"""
import math
import numpy as np
from nightkit import fx
from scenes import kit
from scenes.kit import box, q, shot, Decal

PI = math.pi
NAME = 'skill_tree_void'
PALETTE = 'deep midnight navy void + electric cyan skill web with gold allocated path / keystones, red warning beacons'
NAVY = (10, 14, 40); NAVY_L = (22, 30, 70); STONE = (30, 36, 74); STONE_D = (20, 25, 56); STONE_L = (44, 52, 98); RIM = (60, 70, 120)
CYAN = (110, 236, 255); CYAN_D = (22, 84, 120); CYAN_LINK = (18, 72, 104); GOLD = (255, 206, 80); GOLD_D = (170, 120, 40)
UNLIT = (60, 170, 215); RED = (255, 50, 50)
FOG = (8, 11, 34); FOG_RANGE = (16.0, 46.0); AMBIENT = 0.34
PR = 3.4                                                      # platform radius
WEB_C = np.array([0.0, 3.0, 5.2]); WEB_R = 8.2; RINGS = 30
BEACONS = [(0.3, 2.5), (2.3, 2.4)]                    # they RISE out of the platform when the warning trips (dynamic)

def web_pt(r, a):
    """world point on the web at radius r (m) and angle a (0 = +x, counter-clockwise seen from the front); a shallow bowl (rim further back)"""
    return WEB_C + np.array([r * math.cos(a), r * math.sin(a), 0.028 * r * r])
def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _build():
    """the 1,500 nodes (rings x angles, jittered) + links; a winding allocated path from the centre to the lower right (gold)"""
    N = []; rings = []
    for i in range(RINGS):
        r = 0.55 + (WEB_R - 0.55) * i / (RINGS - 1); n = int(round(10 + 2.9 * i)); ring = []
        for j in range(n):
            a = 2 * PI * (j + 0.5 * (i % 2)) / n + 0.04 * (_h(i * 131 + j) - 0.5); rr = r + 0.08 * (_h(j * 17 + i, 3) - 0.5)
            kind = 'notable' if (j * 7 + i * 3) % 23 == 0 else 'small'
            N.append(dict(p=web_pt(rr, a), ring=i, a=a, r=rr, kind=kind, on=False)); ring.append(len(N) - 1)
        rings.append(ring)
    for k in range(5):                                                                 # five keystones on the rim
        a = PI / 2 + 2 * PI * k / 5; N.append(dict(p=web_pt(WEB_R + 0.55, a), ring=RINGS, a=a, r=WEB_R + 0.55, kind='keystone', on=False))
    # the allocated path: from the centre spiralling out to the lower right (where the hero stands), every node on it gold
    a = -0.4; path = []
    for i in range(RINGS):
        ring = rings[i]; best = min(ring, key=lambda m: abs(((N[m]['a'] - a + PI) % (2 * PI)) - PI)); path.append(best); N[best]['on'] = True
        a += 0.12 * math.sin(i * 0.7) - 0.035
    for i in range(0, RINGS, 2):                                                       # side branches (more gold)
        ring = rings[i]; m = path[i]; k = ring.index(m)
        for d in (1, 2, 3, -1): N[ring[(k + d) % len(ring)]]['on'] = True
    a = 2.3
    for i in range(RINGS):                                                             # a second allocated arm (upper left)
        ring = rings[i]; best = min(ring, key=lambda m: abs(((N[m]['a'] - a + PI) % (2 * PI)) - PI)); N[best]['on'] = True; path.append(best) if False else None
        a += 0.1 * math.cos(i * 0.5) + 0.02
    L = []
    for i, ring in enumerate(rings):
        for k, m in enumerate(ring):
            L.append((m, ring[(k + 1) % len(ring)]))                                    # along the ring
            if i + 1 < RINGS and k % 2 == 0:                                            # spokes to the next ring (every 2nd node)
                nx = rings[i + 1]; j = min(nx, key=lambda mm: abs(((N[mm]['a'] - N[m]['a'] + PI) % (2 * PI)) - PI)); L.append((m, j))
    for a_, b_ in zip(path, path[1:]): L.append((a_, b_))
    return N, L, path
NODES, LINKS, PATH = _build()
N_NODES = len(NODES)
def _diamond(c, s, col, n=(0, 0, -1)):
    c = np.asarray(c, float); return q([c + (0, s, 0), c + (s, 0, 0), c + (0, -s, 0), c + (-s, 0, 0)], col, emit=True)
def _link(a, b, w, col):
    a = np.asarray(a, float); b = np.asarray(b, float); d = b - a; L_ = np.linalg.norm(d)
    if L_ < 1e-6: return None
    sd = np.array([-d[1], d[0], 0.0]) / max(1e-6, math.hypot(d[0], d[1])) * w / 2
    return q([a - sd + (0, 0, 0.01), b - sd + (0, 0, 0.01), b + sd + (0, 0, 0.01), a + sd + (0, 0, 0.01)], col, emit=True)
def web_static():
    Q = []
    for a, b in LINKS:
        on = NODES[a]['on'] and NODES[b]['on']; f = _link(NODES[a]['p'], NODES[b]['p'], 0.05 if on else 0.032, GOLD_D if on else CYAN_LINK)
        if f is not None: Q.append(f)
    for nd in NODES:
        if nd['kind'] == 'keystone':
            c = nd['p']; Q += [_diamond(c, 0.42, GOLD_D), _diamond(c + (0, 0, -0.02), 0.3, GOLD)]
        elif nd['kind'] == 'notable': Q.append(_diamond(nd['p'], 0.13, GOLD if nd['on'] else CYAN))
        else: Q.append(_diamond(nd['p'], 0.075, GOLD if nd['on'] else UNLIT))
    return Q
def platform():
    Q = []; n = 24
    for k in range(n):                                                                  # top: 3 rings of tiles
        a0, a1 = 2 * PI * k / n, 2 * PI * (k + 1) / n
        for j, (r0, r1) in enumerate(((0.0, 1.2), (1.2, 2.4), (2.4, PR))):
            col = (STONE, STONE_D, STONE_L)[(k + j) % 3] if j < 2 else (STONE_D if k % 2 else STONE)
            P = [(r0 * math.cos(a0), 0, r0 * math.sin(a0)), (r0 * math.cos(a1), 0, r0 * math.sin(a1)), (r1 * math.cos(a1), 0, r1 * math.sin(a1)), (r1 * math.cos(a0), 0, r1 * math.sin(a0))]
            if r0 == 0: P = P[1:]
            Q.append(q(P[::-1], col, mat='stone'))
        Q.append(q([(PR * math.cos(a0), 0, PR * math.sin(a0)), (PR * math.cos(a1), 0, PR * math.sin(a1)), (PR * 0.8 * math.cos(a1), -1.4, PR * 0.8 * math.sin(a1)),
                    (PR * 0.8 * math.cos(a0), -1.4, PR * 0.8 * math.sin(a0))], STONE_D, mat='rock'))          # the floating rock underside
        Q.append(q([(PR * 0.8 * math.cos(a0), -1.4, PR * 0.8 * math.sin(a0)), (PR * 0.8 * math.cos(a1), -1.4, PR * 0.8 * math.sin(a1)), (0, -3.0, 0)], NAVY_L, mat='rock'))
        rr0, rr1 = PR - 0.32, PR - 0.22                                                 # the cyan rune ring
        if k % 3 != 2: Q.append(q([(rr0 * math.cos(a0), 0.006, rr0 * math.sin(a0)), (rr1 * math.cos(a0), 0.006, rr1 * math.sin(a0)),
                                   (rr1 * math.cos(a1), 0.006, rr1 * math.sin(a1)), (rr0 * math.cos(a1), 0.006, rr0 * math.sin(a1))], CYAN_D, emit=True))
    return Q
def beacon_post(x, z, y0=0.0):
    return kit.cyl((x, 0, z), 0.07, y0, y0 + 1.3, 6, (60, 64, 90), mat='metal') + kit.cyl((x, 0, z), 0.22, 0, 0.08, 6, (50, 54, 80), mat='metal')
def beacon(t, k, x, z, y0=0.0):
    """the red warning beacon head: k = 0 off (dark red glass), 1 flashing (bright, a rotating reflector)"""
    on = k > 0 and (math.sin(t * 2 * PI * 2.4) > -0.2)
    col = RED if on else (90, 20, 26); Q = kit.cyl((x, 0, z), 0.16, y0 + 1.3, y0 + 1.62, 8, col, top=col, emit=True)
    if k > 0:
        a = t * 2 * PI * 1.6
        for s in (0, PI):
            d = np.array([math.cos(a + s), 0, math.sin(a + s)]); c = np.array([x, y0 + 1.46, z])
            Q.append(q([c + d * 0.17 + (0, 0.09, 0), c + d * 0.9 + (0, 0.25, 0), c + d * 0.9 + (0, -0.25, 0), c + d * 0.17 + (0, -0.09, 0)], (255, 70, 60), emit=True))
    return Q
def node(c, r, col, k=1.0, spin=0.0, ring=True):
    """a big floating node (near layer): a glowing octahedron + an outer ring; k = brightness 0..1.3"""
    c = np.asarray(c, float); cc = tuple(int(min(255, v * (0.35 + 0.65 * k))) for v in col); Q = []
    P = [c + (0, r, 0), c + (0, -r, 0)]; E = [c + np.array([r * math.cos(spin + i * PI / 2), 0, r * math.sin(spin + i * PI / 2)]) for i in range(4)]
    for i in range(4):
        for tip in P: Q.append(q([tip, E[i], E[(i + 1) % 4]], cc, emit=True))
    if ring:
        n = 16; rr = r * 1.55
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            Q.append(q([c + (rr * math.cos(a0), rr * math.sin(a0), 0), c + (rr * math.cos(a1), rr * math.sin(a1), 0),
                        c + (rr * 0.86 * math.cos(a1), rr * 0.86 * math.sin(a1), 0), c + (rr * 0.86 * math.cos(a0), rr * 0.86 * math.sin(a0), 0)], cc, emit=True))
    return Q
def stars():
    Q = []
    for k in range(160):
        a = 2 * PI * _h(k, 1); e = -0.3 + 1.3 * _h(k, 2); R = 38
        c = np.array([R * math.cos(e) * math.sin(a), 2 + R * math.sin(e), R * math.cos(e) * math.cos(a)]); s = 0.08 + 0.1 * _h(k, 4)
        col = (120, 150, 230) if k % 5 else (200, 220, 255)
        Q.append(q([c + (0, s, 0), c + (s, 0, 0), c + (0, -s, 0), c + (-s, 0, 0)], col, emit=True))
    return Q
_STATIC = None
def static():
    global _STATIC
    if _STATIC is None:
        _STATIC = platform() + web_static() + stars()
    return list(_STATIC)
def dynamic(t, beacons=0.0, rise=0.0):
    Q = []
    for k in range(26):                                                        # slow cyan motes rising out of the void
        u = ((t * 0.05 + k * 0.137) % 1.0); x = -5 + 10 * _h(k, 7) + 0.3 * math.sin(t * 0.4 + k); y = -2.5 + 9.0 * u; z = -1.5 + 7.0 * _h(k, 8); s = 0.035
        Q.append(q([(x - s, y, z), (x, y + s, z), (x + s, y, z), (x, y - s, z)], (140, 230, 255) if k % 3 else (255, 220, 120), emit=True))
    if rise > 0.01:
        y0 = -1.65 * (1 - rise)
        for k, (x, z) in enumerate(BEACONS): Q += beacon_post(x, z, y0) + beacon(t + 0.21 * k, beacons, x, z, y0)
    return Q
def pulse_nodes(t, n=60):
    """a travelling shimmer: n random allocated nodes flare (a living web)"""
    Q = []; on = [m for m in range(N_NODES) if NODES[m]['on']]
    for k in range(n):
        m = on[int(_h(k + int(t * 3), 9) * len(on))]; ph = (t * 3) % 1.0; s = 0.11 * math.sin(PI * ph)
        if s > 0.01: Q.append(_diamond(NODES[m]['p'] + (0, 0, -0.03), s, (255, 240, 170)))
    return Q
def lights(t, beacons=0.0):
    L = [((0.0, 3.5, 4.4), (90, 200, 255), 6.0), ((0.0, 4.0, -3.0), (150, 160, 255), 3.6), ((-2.0, 1.5, 1.0), (255, 210, 120), 1.4)]
    if beacons > 0:
        for k, (x, z) in enumerate(BEACONS): L.append(((x, 1.6, z), (255, 40, 40), 3.2 * beacons * (0.55 + 0.45 * math.sin(t * 2 * PI * 2.4 + k))))
    return L
DECALS = []
CAMS = {
    '9x16': dict(hook=shot((0.3, 1.55, -2.4), (0.0, 1.6, 2.0), 62), web=shot((1.5, 2.0, -3.2), (0.0, 3.0, 5.0), 70), side=shot((-3.0, 1.6, -0.8), (0.4, 1.4, 1.4), 60)),
    '16x9': dict(wide=shot((0.0, 2.2, -6.5), (0.0, 2.8, 4.0), 80)),
}
