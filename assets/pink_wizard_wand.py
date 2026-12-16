"""PINK WIZARD WAND (Insert Disc 2, 16 Dec 2026; wrong_class_loot).
A comically tiny (~0.32 m) sparkly pink wand: pink shaft with white stripes, a ball pommel, a glowing pink star at the tip,
twinkling sparkles. Optionally the GOLD GLOW-STICK Goblin Bob duct-taped along the shaft (the fake "mythic" glow).
    from assets.pink_wizard_wand import wand, PINK
    Q, tip = wand(grip, d, t, up=(0, 1, 0), s=1.0, stick=True, glow=1.0, tape=1.0)
grip = where the fingers hold it (near the pommel), d = direction from the grip to the tip; tape 0..1 grows the two tape bands."""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag

PI = math.pi
PINK = (255, 110, 196); PINK_D = (200, 60, 150); PINK_L = (255, 190, 236); STAR = (255, 150, 220); WHITE = (250, 244, 250)
STICK = (255, 214, 70); STICK_C = (255, 246, 190); TAPE = (196, 198, 204); TAPE_D = (150, 152, 160)
LENGTH = 0.32

def _poly(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
def _star(Q, c, u, v, r, col, n=5, inner=0.45, emit=True):
    """a flat n-point star in the plane (u, v) centred at c (two-sided)"""
    pts = []
    for k in range(2 * n):
        a = PI / 2 + k * PI / n; rr = r if k % 2 == 0 else r * inner
        pts.append(c + (u * math.cos(a) + v * math.sin(a)) * rr)
    for k in range(2 * n): _poly(Q, [c, pts[k], pts[(k + 1) % (2 * n)]], col, emit=emit)
def wand(grip, d, t, up=(0, 1, 0), s=1.0, stick=True, glow=1.0, tape=1.0, sparkle=True):
    g = np.asarray(grip, float); d = hd.nz(d); up = np.asarray(up, float)
    side = hd.nz(np.cross(d, up)) if abs(float(np.dot(d, hd.nz(up)))) < 0.97 else hd.nz(np.cross(d, np.array([1.0, 0, 0])))
    upn = hd.nz(np.cross(side, d)); Q = []
    butt = g - d * 0.06 * s; tip = g + d * 0.25 * s
    # shaft: pink with three white stripe rings, a ball pommel
    n_seg = 6
    for k in range(n_seg):
        a = butt + (tip - butt) * k / n_seg; b = butt + (tip - butt) * (k + 1) / n_seg
        Q += hd.limb(tuple(a), tuple(b), 0.011 * s, 0.011 * s, WHITE if k % 2 else PINK, n=6, m=1, cap0=(k == 0), cap1=(k == n_seg - 1))
    Q += hd.ellip(butt - d * 0.012 * s, np.eye(3), (0.022 * s, 0.022 * s, 0.022 * s), 6, 4, PINK_D)
    tag(Q, None)
    # the star at the tip: two crossed stars (reads from any angle), pink glow + a white core
    sc = tip + d * 0.05 * s; pul = 1.0 + 0.08 * math.sin(t * 7.0)
    col = tuple(int(min(255, c_ * (0.55 + 0.45 * glow))) for c_ in STAR)
    _star(Q, sc, upn, side, 0.06 * s * pul, col); _star(Q, sc + d * 0.002, d, side, 0.05 * s * pul, col)
    _star(Q, sc - upn * 0.0 + (np.cross(upn, side)) * 0.004, upn, side, 0.028 * s, WHITE)
    _poly(Q, [tip, tip + side * 0.012 * s, sc, tip - side * 0.012 * s], PINK_L, emit=True)
    if sparkle and glow > 0.05:                                              # twinkling 4-point sparkles round the star
        for k in range(6):
            ph = (t * 1.7 + k * 0.37) % 1.0; a = k * 2.1 + t * 1.3
            p = sc + (upn * math.cos(a) + side * math.sin(a)) * (0.07 + 0.06 * ph) * s + d * 0.03 * math.sin(a * 2) * s
            r = 0.016 * s * math.sin(PI * ph) * glow
            if r > 0.003: _star(Q, p, upn, side, r, (255, 230, 250), n=4, inner=0.25)
    if stick:                                                                 # Bob's gold glow-stick, taped along the shaft
        o = side * 0.024 * s; a = g - d * 0.02 * s + o; b = g + d * 0.19 * s + o
        Q += hd.limb(tuple(a), tuple(b), 0.012 * s, 0.012 * s, STICK, n=6, m=1)
        Q += hd.limb(tuple(a + d * 0.03 * s), tuple(b - d * 0.03 * s), 0.0075 * s, 0.0075 * s, STICK_C, n=5, m=1)
        for q in Q[-14:]: q['emit'] = True; q['mat'] = None
        for k_, f in enumerate((0.25, 0.7)):
            if tape <= f * 0.6: continue
            w = 0.034 * s * min(1.0, (tape - f * 0.6) / 0.4 + 0.2); c = a + (b - a) * f - o * 0.5
            Q += tag(hd.limb(tuple(c - d * 0.016 * s), tuple(c + d * 0.016 * s), w, w, TAPE if k_ == 0 else TAPE_D, n=7, m=1), 'canvas')
    return Q, sc
def stick_alone(c, d, s=1.0):
    """the glow-stick on its own (in Bob's hand before he tapes it)"""
    c = np.asarray(c, float); d = hd.nz(d); a = c - d * 0.1 * s; b = c + d * 0.1 * s
    Q = hd.limb(tuple(a), tuple(b), 0.012 * s, 0.012 * s, STICK, n=6, m=1) + hd.limb(tuple(a + d * 0.03 * s), tuple(b - d * 0.03 * s), 0.0075 * s, 0.0075 * s, STICK_C, n=5, m=1)
    for q in Q: q['emit'] = True; q['mat'] = None
    return Q
def tape_roll(c, n, s=1.0):
    """a grey duct-tape roll (ring) facing n"""
    c = np.asarray(c, float); n = hd.nz(n); u, v = hd.frame_for(n, np.array([0, 1.0, 0])); Q = []
    for k in range(10):
        a0, a1 = 2 * PI * k / 10, 2 * PI * (k + 1) / 10
        for r0, r1, col in ((0.035, 0.055, TAPE), (0.025, 0.035, (120, 90, 60))):
            p = [c + (u * math.cos(a0) + v * math.sin(a0)) * r0 * s, c + (u * math.cos(a1) + v * math.sin(a1)) * r0 * s,
                 c + (u * math.cos(a1) + v * math.sin(a1)) * r1 * s, c + (u * math.cos(a0) + v * math.sin(a0)) * r1 * s]
            _poly(Q, p, col, mat='canvas')
            _poly(Q, [x + n * 0.025 * s for x in p], col, mat='canvas')
        po = [c + (u * math.cos(a0) + v * math.sin(a0)) * 0.055 * s, c + (u * math.cos(a1) + v * math.sin(a1)) * 0.055 * s]
        _poly(Q, [po[0], po[1], po[1] + n * 0.025 * s, po[0] + n * 0.025 * s], TAPE_D, mat='canvas')
    return Q
