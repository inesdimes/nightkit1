"""DEV VOID - modular set (Insert Disc 2, 10 Dec 2026; first used by Dungeon Night Shift act 3).
Where the map ends: a dark purple PS1 void. The last grass-block tiles of the level (jagged edge, half-built blocks with the
magenta/black 'missing texture' showing), floating half grass / stone cubes, a faint developer grid far below, the breakroom's
back door standing alone in a concrete fragment, three forgotten-loot islands, and the giant glowing PS1-style MEMORY CARD in the sky.

World: walkable tiles top y = 0, z from 0 (the door) to EDGE_Z (the edge), x in [-PW, PW].
    import scenes.dev_void as DV
    STATIC = DV.static()            # layer 0: tiles, door fragment, islands (world UVs)
    DV.floaters(t)  DV.grid()  DV.stars()  DV.memory_card(t, k)  DV.door_glow(u)
    DV.lights(t, card=0.0)
    DV.ISLANDS['daggers'|'villager'|'crate']  = island top centre (x, y, z)
    DV.CARD_LABEL                    # corners of the card's label (2D decal)"""
import math
import numpy as np
from nightkit.engine import quad
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
FOG = (30, 12, 46)
GRASS = (96, 150, 70); GRASS_D = (72, 120, 56); DIRT = (124, 86, 58); DIRT_D = (96, 66, 46); STONE_ = (120, 116, 128); STONE_D = (92, 88, 104)
MISS_A = (230, 40, 220); MISS_B = (18, 10, 24)
CONC = (112, 110, 120); CONC_D = (88, 86, 98)
PW, EDGE_Z = 3.0, 7.0
ISLANDS = dict(daggers=np.array([-5.6, -0.6, 10.2]), villager=np.array([0.6, -0.15, 12.2]), crate=np.array([5.8, -0.4, 10.0]))
CARD_C = np.array([0.0, 19.0, 36.0]); CARD_W, CARD_H = 9.0, 11.0
def _hs(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _q(pts, col, emit=False):
    q = quad(pts, col, emit); q['wind'] = None; return q
def cube(c, s, top=GRASS, side=DIRT, bottom=DIRT_D, half=None, rot=0.0):
    """a block centred at c with edge s; half='x'/'z': the far half is missing and the cut face shows the missing-texture checker"""
    c = np.asarray(c, float); R = hd.Ry(rot); h = s / 2
    x0, x1, y0, y1, z0, z1 = -h, h, -h, h, -h, h
    if half == 'x': x1 = 0.0
    if half == 'z': z1 = 0.0
    V_ = lambda x, y, z: tuple(c + R @ np.array([x, y, z]))
    F = [([V_(x0, y1, z0), V_(x1, y1, z0), V_(x1, y1, z1), V_(x0, y1, z1)], top, 'grass' if top in (GRASS, GRASS_D) else 'stone'),
         ([V_(x0, y0, z0), V_(x0, y0, z1), V_(x1, y0, z1), V_(x1, y0, z0)], bottom, 'dirt'),
         ([V_(x0, y0, z0), V_(x1, y0, z0), V_(x1, y1, z0), V_(x0, y1, z0)], side, 'dirt'),
         ([V_(x0, y0, z1), V_(x0, y1, z1), V_(x1, y1, z1), V_(x1, y0, z1)], side, 'dirt'),
         ([V_(x0, y0, z0), V_(x0, y1, z0), V_(x0, y1, z1), V_(x0, y0, z1)], hd.shade(side, 0.86), 'dirt'),
         ([V_(x1, y0, z0), V_(x1, y0, z1), V_(x1, y1, z1), V_(x1, y1, z0)], hd.shade(side, 0.86), 'dirt')]
    Q = []
    for k, (pts, col, m) in enumerate(F):
        cut = (half == 'x' and k == 5) or (half == 'z' and k == 3)
        if cut:                                                         # 2x2 missing-texture checker on the cut face
            P = [np.array(p) for p in pts]; a, b, cc, d = P
            for i in range(2):
                for j in range(2):
                    p00 = a + (b - a) * (i / 2) + (d - a) * (j / 2); du = (b - a) / 2; dv = (d - a) / 2
                    Q.append(_q([tuple(p00), tuple(p00 + du), tuple(p00 + du + dv), tuple(p00 + dv)], MISS_A if (i + j) % 2 else MISS_B, True))
            continue
        if side == STONE_ and m == 'dirt': m = 'stone'
        q = _q(pts, col); q['mat'] = m; Q.append(q)
    return Q
def static():
    Q = []
    # the walkable tiles: 1 m grass blocks; the far edge is jagged (some blocks missing, some half)
    for i, x in enumerate(np.arange(-PW + 0.5, PW, 1.0)):
        for j, z in enumerate(np.arange(0.5, EDGE_Z + 1.5, 1.0)):
            edge = EDGE_Z - 1.0 + 1.6 * _hs(i, 3)
            if z > edge + 0.5: continue
            half = 'z' if (z > edge - 0.5 and _hs(i * 7 + j, 5) > 0.45) else None
            Q += cube((x, -0.5, z), 1.0, top=GRASS if (i + j) % 2 else GRASS_D, half=half)
    for x in (-PW - 0.5, PW + 0.5):                                         # a ragged rim on the sides
        for j, z in enumerate(np.arange(0.5, EDGE_Z - 1.0, 1.0)):
            if _hs(int(x * 10) + j, 9) > 0.45: Q += cube((x, -0.5 - 0.4 * _hs(j, 2), z), 1.0, top=GRASS_D)
    # the door fragment: a slab of concrete wall (the breakroom's back wall seen from outside) with the open doorway;
    # 11 Dec: 5.4 m tall and 7 m wide so the 4.2 m boss passes THROUGH it (no collision) without his head / horns showing over the top
    FX0, FX1, FH_ = -3.5, 3.5, 5.4
    for x0, x1, y0, y1 in ((FX0, -0.6, 0, FH_), (0.6, FX1, 0, FH_), (-0.6, 0.6, 2.4, FH_)):
        for z, col in ((0.0, CONC), (-0.25, CONC_D)):
            Q.append(_q([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col))
    for x in (FX0, FX1): Q.append(_q([(x, 0, -0.25), (x, 0, 0), (x, FH_, 0), (x, FH_, -0.25)], CONC_D))
    Q.append(_q([(FX0, FH_, -0.25), (FX1, FH_, -0.25), (FX1, FH_, 0), (FX0, FH_, 0)], CONC_D))
    for k in range(9):                                                        # broken edge of the fragment (jagged top)
        x0 = FX0 + k * 0.78; Q.append(_q([(x0, FH_, 0.0), (x0 + 0.78, FH_, 0.0), (x0 + 0.5, FH_ + 0.4 * _hs(k, 4), 0.0)], CONC))
    # the islands: a few blocks each, floating
    for name, c in ISLANDS.items():
        for k, (dx, dz) in enumerate(((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1))):
            if name == 'villager' and k > 4: continue
            Q += cube((c[0] + dx, c[1] - 0.5, c[2] + dz), 1.0, top=GRASS if (k % 2) else GRASS_D)
        for k in range(3): Q += cube((c[0] + 0.3 * (k - 1), c[1] - 1.5 - 0.6 * k, c[2] + 0.2 * k), 1.0 - 0.25 * k, top=DIRT, side=DIRT_D, rot=0.4 * k)
    Q = [q for q in Q]
    for q in Q:
        if q.get('mat') is None and not q['emit']: q['mat'] = 'stone'
    return Q
FLOAT = [(-7.5, 1.5, 5.0, 1.0, None), (-6.0, 4.5, 14.0, 1.4, 'x'), (7.0, 2.5, 4.0, 0.8, 'z'), (8.5, 5.0, 15.0, 1.6, None), (-3.0, 7.0, 18.0, 1.2, 'z'),
         (3.5, -3.0, 14.0, 1.0, 'x'), (-9.0, -2.0, 9.0, 1.3, None), (10.0, 0.5, 9.0, 1.1, 'x'), (-7.5, 10.5, 24.0, 2.0, None), (-11.0, 6.0, 20.0, 1.8, 'z'),
         (12.0, 8.0, 22.0, 2.2, None), (-2.5, -4.5, 6.0, 0.9, None), (5.0, 3.0, 19.0, 1.0, 'z'), (-6.5, -5.0, 16.0, 1.5, 'x')]
def floaters(t):
    Q = []
    for i, (x, y, z, s, half) in enumerate(FLOAT):
        yy = y + 0.25 * math.sin(t * 0.5 + i * 1.7); Q += cube((x, yy, z), s, top=GRASS if i % 3 else STONE_, side=DIRT if i % 3 else STONE_, half=half, rot=0.3 * i + 0.05 * t)
    return Q
def grid(y=-26.0):
    Q = []
    for i in range(-10, 11):
        x = i * 4.0; Q.append(_q([(x - 0.08, y, -40), (x - 0.08, y, 90), (x + 0.08, y, 90), (x + 0.08, y, -40)], (96, 50, 140), True))
    for j in range(-10, 24):
        z = j * 4.0; Q.append(_q([(-40, y, z - 0.08), (-40, y, z + 0.08), (40, y, z + 0.08), (40, y, z - 0.08)], (96, 50, 140), True))
    return Q
def stars():
    Q = []
    for i in range(70):
        a = _hs(i, 1) * 2 * PI; e = 0.15 + _hs(i, 2) * 1.2; r = 70
        c = np.array([r * math.sin(a) * math.cos(e) * 0.8, 8 + r * math.sin(e) * 0.6, 30 + r * math.cos(a) * math.cos(e)])
        s = 0.18 + 0.2 * _hs(i, 3); col = (200, 180, 255) if i % 3 else (255, 240, 255)
        Q.append(_q([tuple(c + np.array([-s, 0, 0])), tuple(c + np.array([0, s, 0])), tuple(c + np.array([s, 0, 0])), tuple(c + np.array([0, -s, 0]))], col, True))
    return Q
def card_frame():
    """(centre, R) of the memory card: tilted a little, facing the platform (-z)"""
    R = hd.Ry(PI) @ hd.Rx(0.18) @ hd.Rz(-0.08); return CARD_C, R
def memory_card(t, k=1.0):
    """a giant PS1-style memory card floating in the sky: grey body with ridges, a label area, a notch at the top, a pulsing green LED"""
    c, R = card_frame(); L = lambda x, y, z=0.0: tuple(c + R @ np.array([x, y, z])); w, h = CARD_W / 2, CARD_H / 2
    glow = 0.75 + 0.25 * math.sin(t * 2.2); body = tuple(int(v * (0.6 + 0.4 * glow * k)) for v in (176, 178, 190))
    Q = []
    # body outline with the chamfered top-right corner + the connector notch
    out = [(-w, -h), (w, -h), (w, h - 1.6), (w - 1.6, h), (-w, h)]
    Q.append(_q([L(x, y) for x, y in out][::-1], body, True))
    Q.append(_q([L(x, y, 0.35) for x, y in out], tuple(int(v * 0.7) for v in body), True))
    for i in range(len(out)):
        (xa, ya), (xb, yb) = out[i], out[(i + 1) % len(out)]
        Q.append(_q([L(xa, ya), L(xb, yb), L(xb, yb, 0.35), L(xa, ya, 0.35)], tuple(int(v * 0.55) for v in body), True))
    for k_ in range(5):                                                  # grip ridges at the bottom
        y = -h + 0.6 + k_ * 0.45; Q.append(_q([L(-w + 0.8, y, -0.02), L(w - 0.8, y, -0.02), L(w - 0.8, y + 0.18, -0.02), L(-w + 0.8, y + 0.18, -0.02)][::-1], tuple(int(v * 0.8) for v in body), True))
    Q.append(_q([L(-w + 0.8, 0.2, -0.03), L(w - 0.8, 0.2, -0.03), L(w - 0.8, h - 1.8, -0.03), L(-w + 0.8, h - 1.8, -0.03)][::-1], tuple(int(v * glow * k) for v in (226, 228, 236)), True))
    led = tuple(int(v * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 4.0))) * k) for v in (80, 255, 110))
    Q.append(_q([L(w - 1.4, -h + 2.6, -0.05), L(w - 0.9, -h + 2.6, -0.05), L(w - 0.9, -h + 3.1, -0.05), L(w - 1.4, -h + 3.1, -0.05)][::-1], led, True))
    return Q
def card_label():
    c, R = card_frame(); w, h = CARD_W / 2, CARD_H / 2
    L = lambda x, y: c + R @ np.array([x, y, -0.04])
    return [L(w - 0.8, h - 1.8), L(-w + 0.8, h - 1.8), L(-w + 0.8, 0.2), L(w - 0.8, 0.2)]           # TL, TR, BR, BL as seen from the platform
def card_led():
    c, R = card_frame(); w, h = CARD_W / 2, CARD_H / 2; return c + R @ np.array([w - 1.15, -h + 2.85, -0.05])
def door_glow(u):
    """light spilling out of the open breakroom door (the room is behind z < 0)"""
    if u <= 0.01: return []
    k = u; col = tuple(int(v * k) for v in (226, 216, 190))
    q = _q([(-0.6, 0.0, -0.2), (0.6, 0.0, -0.2), (0.6, 2.4, -0.2), (-0.6, 2.4, -0.2)], col, True)
    q2 = _q([(-0.6, 0.004, 0.0), (0.6, 0.004, 0.0), (0.9, 0.004, 2.2 * k), (-0.9, 0.004, 2.2 * k)], tuple(int(v * 0.45 * k) for v in (250, 240, 210)), True)
    return [q, q2]
def lights(t, card=0.0, door=1.0):
    L = [((0.0, 6.0, 4.0), (140, 90, 220), 1.6), ((-6.0, 4.0, 12.0), (120, 70, 200), 1.4), ((6.0, 4.0, 12.0), (120, 70, 200), 1.4)]
    if door > 0: L.append(((0.0, 1.6, 1.0), (250, 240, 210), 0.8 * door))
    if card > 0: L.append(((0.0, 14.0, 30.0), (190, 200, 255), 6.0 * card))
    return L
