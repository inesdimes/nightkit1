"""FISHING GEAR + APOCALYPSE PROPS (Insert Disc 2, 13 Dec 2026; side_quest_addict).
    from assets.fishing_gear import straw_hat, rod, line_and_bobber, camp_chair, rusty_boot, wristwatch, meteor, quest_map
    straw_hat(P)                              # a wide straw hat on the series knight's helmet (pose P after hd.human / knight_q ran)
    rod(grip, d, length=2.1, gold=False)      # rod from the hand along d; returns (faces, tip point); gold = the LVL 99 golden rod (emissive)
    line_and_bobber(tip, bob, t, sag=0.2)     # fishing line (thin quads) + a red/white float ("mantar") at bob
    camp_chair(c, yaw, rock=0.0)              # a small folding camp chair (green canvas); rock = rocking angle
    rusty_boot(c, R, s=1.0, wet=1.0)          # a soggy old brown boot (+ drips)
    wristwatch(wrist, R, s=1.0)               # a tiny gold watch on a giant wrist (the boss)
    meteor(c, t, r=2.4, dirv=(0, -1, 0))      # a flaming low-poly meteor: dark rock with glowing cracks + a fire trail opposite dirv
    quest_map(c, n, up, w, h)                 # corners of the floor map (the '?' icons are a 2D decal texture: map_tex(t))"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, font
from nightkit.textures import tag

PI = math.pi
def _poly(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
STRAW = (232, 196, 110); STRAW_D = (196, 156, 80); BAND = (200, 50, 40)
ROD = (120, 84, 50); ROD_TIP = (60, 50, 44); GOLD = (255, 214, 70); GOLD_L = (255, 246, 170)
CANVAS = (70, 130, 80); FRAME = (150, 150, 160); BOOT = (110, 70, 40); BOOT_D = (80, 50, 30); SOLE = (50, 40, 34)
ROCK = (70, 50, 44); ROCK_D = (46, 32, 28); CRACK = (255, 150, 40); FIRE = [(255, 240, 150), (255, 180, 60), (255, 110, 30), (220, 60, 20)]

def straw_hat(P, s=1.0, tilt=-0.08):
    hc = np.asarray(P['_head'], float); RH = P['_RH']; c = hc + RH @ np.array([0, 0.17 * s, -0.01])
    Q = hd.lathe(c, RH @ hd.Rx(tilt), [(0.0, 0.17 * s), (0.11 * s, 0.16 * s), (0.135 * s, 0.05 * s), (0.14 * s, 0.0), (0.33 * s, -0.03 * s), (0.33 * s, -0.045 * s), (0.14 * s, -0.01 * s)],
                 12, STRAW, colfn=lambda i, j: STRAW_D if (i + j) % 2 else STRAW)
    Q += hd.lathe(c, RH @ hd.Rx(tilt), [(0.142 * s, 0.0), (0.142 * s, 0.045 * s)], 12, BAND, cap0=False, cap1=False)
    return tag(Q, 'canvas')
def rod(grip, d, length=2.1, gold=False, bend=0.0, side=(0, 1, 0)):
    g = np.asarray(grip, float); d = hd.nz(d); sd = hd.nz(np.asarray(side, float) - d * float(np.asarray(side, float) @ d)); Q = []
    pts = [g - d * 0.25]
    for k in range(1, 7):
        u = k / 6; pts.append(g + d * length * u - sd * bend * length * u * u)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        r0 = 0.022 - 0.0028 * k; r1 = r0 - 0.0028
        col = GOLD if gold else (ROD if k < 4 else ROD_TIP)
        seg = hd.limb(tuple(a), tuple(b), max(r0, 0.006), max(r1, 0.005), col, n=5, m=1)
        if gold:
            for f in seg: f['emit'] = True
        Q += seg if gold else tag(seg, 'wood')
    reel = g + d * 0.12 - sd * 0.05
    Q += hd.ellip(reel, hd.frame3(d) if hasattr(hd, 'frame3') else np.eye(3), (0.04, 0.04, 0.025), 8, 4, GOLD_L if gold else (170, 170, 180))
    if gold:
        for f in Q: f['emit'] = True; f['mat'] = None
    return Q, pts[-1]
def line_and_bobber(tip, bob, t, sag=0.2, bob_on=True, dip=0.0):
    tip = np.asarray(tip, float); bob = np.asarray(bob, float) + np.array([0, 0.02 * math.sin(t * 2.6) - dip, 0]); Q = []
    pts = [tip + (bob - tip) * u + np.array([0, -sag * math.sin(PI * u), 0]) for u in np.linspace(0, 1, 9)]
    for a, b in zip(pts, pts[1:]):
        _poly(Q, [a + np.array([0, 0.006, 0]), b + np.array([0, 0.006, 0]), b - np.array([0, 0.006, 0]), a - np.array([0, 0.006, 0])], (236, 236, 240), emit=True)
    if bob_on:
        Q += hd.ellip(bob + np.array([0, 0.03, 0]), np.eye(3), (0.05, 0.035, 0.05), 8, 3, (240, 40, 40), v1=PI / 2)
        Q += hd.ellip(bob + np.array([0, 0.03, 0]), np.eye(3), (0.05, 0.035, 0.05), 8, 3, (245, 245, 245), v0=PI / 2)
        Q += hd.limb(tuple(bob + np.array([0, 0.06, 0])), tuple(bob + np.array([0, 0.12, 0])), 0.008, 0.006, (240, 40, 40), n=4, m=1)
    return Q
def camp_chair(c, yaw, rock=0.0):
    c = np.asarray(c, float); R = hd.Ry(yaw) @ hd.Rx(rock); L = lambda p: c + R @ np.asarray(p, float); Q = []
    for sx in (-1, 1):                                                         # X legs each side
        Q += hd.limb(tuple(L((sx * 0.24, 0.0, -0.22))), tuple(L((sx * 0.24, 0.42, 0.2))), 0.014, 0.014, FRAME, n=4, m=1)
        Q += hd.limb(tuple(L((sx * 0.24, 0.0, 0.2))), tuple(L((sx * 0.24, 0.42, -0.22))), 0.014, 0.014, FRAME, n=4, m=1)
        Q += hd.limb(tuple(L((sx * 0.24, 0.42, -0.22))), tuple(L((sx * 0.25, 0.85, -0.3))), 0.014, 0.014, FRAME, n=4, m=1)
    _poly(Q, [L((-0.24, 0.42, 0.2)), L((0.24, 0.42, 0.2)), L((0.24, 0.4, -0.22)), L((-0.24, 0.4, -0.22))], CANVAS, mat='canvas')       # seat
    _poly(Q, [L((-0.25, 0.44, -0.23)), L((0.25, 0.44, -0.23)), L((0.25, 0.84, -0.3)), L((-0.25, 0.84, -0.3))], hd.shade(CANVAS, 0.85), mat='canvas')   # back
    for f in Q:
        if f.get('mat') is None: f['mat'] = 'metal'
    return Q
def seat_point(c, yaw, rock=0.0):
    return np.asarray(c, float) + hd.Ry(yaw) @ hd.Rx(rock) @ np.array([0, 0.42, -0.02])
def rusty_boot(c, R, s=1.0, wet=1.0, t=0.0):
    c = np.asarray(c, float); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    Q += hd.bx(L((0, 0.12, 0)), R, (0.07 * s, 0.13 * s, 0.075 * s), BOOT)                   # shaft
    Q += hd.bx(L((0, 0.0, 0.09)), R, (0.07 * s, 0.045 * s, 0.13 * s), BOOT_D)                # foot
    Q += hd.bx(L((0, -0.05, 0.08)), R, (0.075 * s, 0.012 * s, 0.145 * s), SOLE)              # sole (flapping off at the toe)
    Q += hd.bx(L((0, -0.07, 0.2)), R @ hd.Rx(0.35), (0.07 * s, 0.008 * s, 0.06 * s), SOLE)
    Q += hd.bx(L((0, 0.26, 0)), R, (0.075 * s, 0.015 * s, 0.08 * s), (130, 90, 50))         # cuff
    tag(Q, 'leather')
    if wet > 0:
        for k in range(4):                                                                     # drips
            u = ((t * 1.6 + k * 0.27) % 1.0); p = L((0.03 * (k - 1.5), -0.08, 0.1 * (k % 2))) + np.array([0, -0.6 * u, 0]); ss = 0.012
            _poly(Q, [p + (-ss, 0, 0), p + (0, ss * 1.6, 0), p + (ss, 0, 0), p + (0, -ss, 0)], (150, 220, 240), emit=True)
        for k in range(2): Q += hd.ellip(L((0.02 - 0.05 * k, 0.12, 0.08 + 0.02 * k)), R, (0.02 * s, 0.05 * s, 0.01 * s), 5, 3, (60, 120, 50))   # weed
    return Q
def wristwatch(wrist, R, s=1.0):
    w = np.asarray(wrist, float); Q = hd.lathe(w, R @ hd.Rz(PI / 2), [(0.0, -0.05 * s), (0.13 * s, -0.05 * s), (0.13 * s, 0.05 * s), (0.0, 0.05 * s)], 10, (60, 40, 30), cap0=False, cap1=False)
    face_c = w + R @ np.array([0, 0.14 * s, 0])
    Q += hd.lathe(face_c, R, [(0.0, 0.0), (0.075 * s, 0.0), (0.075 * s, 0.03 * s), (0.0, 0.03 * s)], 10, (250, 200, 60))
    Q += hd.lathe(face_c + R @ np.array([0, 0.031 * s, 0]), R, [(0.0, 0.0), (0.06 * s, 0.0)], 10, (250, 250, 240), cap0=False, cap1=False)
    for f in Q: f['mat'] = 'metal'
    return Q, face_c + R @ np.array([0, 0.035 * s, 0])
def meteor(c, t, r=2.4, dirv=(0, -1.0, 0.3), trail=1.0):
    c = np.asarray(c, float); dv = hd.nz(dirv); Q = []
    def col(i, j, cl):
        return CRACK if (i * 7 + j * 3) % 5 == 0 else (ROCK if (i + j) % 2 else ROCK_D)
    rock = hd.ellip(c, hd.Ry(t * 0.6) @ hd.Rx(t * 0.4), (r, r * 0.9, r * 0.95), 10, 7, ROCK, colfn=col)
    for f in rock: f['emit'] = tuple(f['col']) == CRACK; f['mat'] = None if f['emit'] else 'rock'
    Q += rock
    if trail > 0:                                                                # flame trail: fan of emissive triangles behind the rock
        u, v = hd.frame_for(dv, np.array([0, 0, 1.0]))
        for k in range(14):
            a = 2 * PI * k / 14 + t * 3; L = r * (2.2 + 1.2 * math.sin(t * 9 + k * 1.7)) * trail
            base = c - dv * r * 0.3; p0 = base + (u * math.cos(a) + v * math.sin(a)) * r * 0.95; p1 = base + (u * math.cos(a + 0.45) + v * math.sin(a + 0.45)) * r * 0.95
            tipp = base - dv * L + (u * math.cos(a + 0.2) + v * math.sin(a + 0.2)) * r * 0.3
            _poly(Q, [p0, p1, tipp], FIRE[k % 4], emit=True)
        for k in range(10):                                                      # licking flames round the rock
            a = 2 * PI * k / 10 - t * 4; p = c + (u * math.cos(a) + v * math.sin(a)) * r * 1.05; h = r * (0.35 + 0.25 * math.sin(t * 13 + k))
            _poly(Q, [p - u * 0.25 * r, p + u * 0.25 * r, p - dv * h], FIRE[(k + 1) % 4], emit=True)
    return Q
def map_tex(t, n=40, seed=3, w=420, h=300):
    """the world map with n blinking yellow '?' quest markers (parchment, coast lines, a red X far away)"""
    im = Image.new('RGBA', (w, h), (226, 204, 150, 255)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    d.rectangle([0, 0, w - 1, h - 1], outline=(130, 90, 50, 255), width=5)
    for k in range(5):                                                         # coastlines / rivers
        pts = [(r.uniform(10, w - 10), r.uniform(10, h - 10)) for _ in range(5)]; d.line(pts, fill=(120, 150, 170, 255), width=3)
    for k in range(9): x, y = r.uniform(20, w - 20), r.uniform(20, h - 20); d.polygon([(x, y - 10), (x - 8, y + 6), (x + 8, y + 6)], fill=(120, 110, 90, 255))   # mountains
    d.line([(w - 40, 24), (w - 24, 40)], fill=(200, 30, 30, 255), width=4); d.line([(w - 24, 24), (w - 40, 40)], fill=(200, 30, 30, 255), width=4)   # the main quest X (far, tiny)
    for k in range(n):
        x, y = int(r.uniform(14, w - 34)), int(r.uniform(12, h - 36)); on = (int(t * 5 + k * 1.37) % 3) != 0
        col = (255, 230, 60, 255) if on else (190, 150, 40, 255)
        font.text(d, '?', x + 2, y + 2, (60, 40, 10, 255), 3, None); font.text(d, '?', x, y, col, 3, None)
    return im
