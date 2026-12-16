"""LIBRARY PROPS + THE WIZARD (Insert Disc 2, 13 Dec 2026; dialogue_skipper).
    from assets.library_props import WIZARD, wizard, scroll, x_button, giant_book, held_map
    wizard(P, t, hat=True)             # old wizard: long white beard to the belt, deep purple robe with gold trim, a tall pointy star hat
    scroll(c, R, t, glow=1.0)          # a glowing parchment scroll (unrolled), returns (faces, corners of its text face)
    x_button(c, n, t, press=0.0, s=1.0)   # the giant glowing blue PS1 'X' button (a round pad + white X), pushed down by press 0..1
    giant_book(c, yaw, thick=1.0)      # a huge leather tome (thick x the size of a normal book); returns (faces, corners of the cover label)
    held_map(grip_l, grip_r, n)        # corners of a map held open between two hands (texture flipped = upside down)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag, tag_nearest

PI = math.pi
def _poly(Q, pts, col, emit=False, mat=None):
    f = hd.face([tuple(p) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = mat; Q.append(f)
ROBE = (92, 50, 150); ROBE_D = (70, 36, 120); TRIM = (240, 196, 80); BEARD = (240, 240, 236); HAT = (80, 44, 140); STAR = (255, 230, 120)
WIZARD = hd.spec(h=1.76, build=0.95, skin=(226, 186, 156), hair=(236, 236, 232), hair_style='long', beard=BEARD, eye=(90, 110, 180),
                 brow=(230, 230, 226), tunic=ROBE, tunic2=ROBE_D, sleeves='long', skirt=0.92, pants=ROBE_D, boots=(70, 50, 40),
                 belt=TRIM, buckle=(250, 220, 120), cloak=(60, 30, 100), cloak_len=1.25)
REFS = [(ROBE, 'cloth'), (ROBE_D, 'cloth'), ((60, 30, 100), 'cloth'), (TRIM, 'cloth'), ((70, 50, 40), 'leather')]

def wizard(P, t, hat=True):
    Q = hd.human(WIZARD, P); tag_nearest(Q, REFS, max_dist=26)
    hc = np.asarray(P['_head'], float); RH = P['_RH']
    # the long beard: a tapering wedge from the chin down to the belt, swaying a little
    chin = hc + RH @ np.array([0, -0.09, 0.09]); RW = P['_RW']; low = np.asarray(P['_chest'], float) + RW @ np.array([0.02 * math.sin(t * 1.3), -0.42, 0.17])
    Q += hd.limb(tuple(chin), tuple(low), 0.075, 0.02, BEARD, n=6, m=2, flat=0.55)
    if hat:
        base = hc + RH @ np.array([0, 0.11, -0.01]); R = RH @ hd.Rx(-0.15) @ hd.Rz(0.12)
        Q += hd.lathe(base, R, [(0.0, -0.01), (0.27, 0.0), (0.27, 0.025), (0.13, 0.04), (0.08, 0.25), (0.035, 0.42), (0.0, 0.5)], 10, HAT)
        tip = base + R @ np.array([0.07, 0.48, -0.04]); Q += hd.ellip(tip, np.eye(3), (0.03, 0.03, 0.03), 5, 3, STAR)
        for k in range(3):
            a = k * 2.1 + 0.4; p = base + R @ np.array([0.11 * math.sin(a), 0.12 + 0.07 * k, 0.11 * math.cos(a)])
            Q += hd.bx(p, R @ hd.Ry(a), (0.022, 0.022, 0.004), STAR, emit=True)
        tag(Q[-40:], 'cloth')
    return Q
def scroll(c, R, t, glow=1.0, w=0.5, h=0.62):
    c = np.asarray(c, float); up = R @ np.array([0, 1.0, 0]); rt = R @ np.array([1.0, 0, 0]); n = R @ np.array([0, 0, 1.0]); Q = []
    _poly(Q, [c - rt * w / 2 + up * h / 2, c + rt * w / 2 + up * h / 2, c + rt * w / 2 - up * h / 2, c - rt * w / 2 - up * h / 2], (236, 220, 170), emit=glow > 0.5, mat='canvas')
    for e in (1, -1): Q += tag(hd.limb(tuple(c - rt * (w / 2 + 0.04) + up * e * h / 2), tuple(c + rt * (w / 2 + 0.04) + up * e * h / 2), 0.03, 0.03, (200, 170, 110), n=6, m=1), 'wood')
    if glow > 0:
        for k in range(8):
            a = k * PI / 4 + t * 1.5; p0 = c - n * 0.02 + (rt * math.cos(a) + up * math.sin(a)) * 0.36; p1 = c - n * 0.02 + (rt * math.cos(a) + up * math.sin(a)) * (0.5 + 0.06 * math.sin(t * 6 + k))
            ww = (rt * -math.sin(a) + up * math.cos(a)) * 0.03
            _poly(Q, [p0 - ww, p0 + ww, p1], (255, 230, 140), emit=True)
    corners = [c - rt * w * 0.42 + up * h * 0.4 + n * 0.004, c + rt * w * 0.42 + up * h * 0.4 + n * 0.004, c + rt * w * 0.42 - up * h * 0.4 + n * 0.004, c - rt * w * 0.42 - up * h * 0.4 + n * 0.004]
    return Q, corners
def x_button(c, n, t, press=0.0, s=1.0):
    """a round PS1 controller face button, blown up: blue ring + dark pad + white X (all emissive), floating; press pushes it along -n"""
    c = np.asarray(c, float) - np.asarray(n, float) * 0.05 * press * s; n = hd.nz(n); u, v = hd.frame_for(n, np.array([0, 0, 1.0])); Q = []
    R = 0.26 * s; pul = 0.85 + 0.15 * math.sin(t * 9)
    ring = tuple(int(c_ * pul) for c_ in (90, 170, 255))
    pts = [c + (u * math.cos(a) + v * math.sin(a)) * R for a in np.linspace(0, 2 * PI, 17)[:-1]]
    inner = [c + n * 0.006 + (u * math.cos(a) + v * math.sin(a)) * R * 0.8 for a in np.linspace(0, 2 * PI, 17)[:-1]]
    for i in range(16):
        _poly(Q, [pts[i], pts[(i + 1) % 16], inner[(i + 1) % 16], inner[i]], ring, emit=True)
        _poly(Q, [c + n * 0.006, inner[i], inner[(i + 1) % 16]], (20, 30, 90) if press < 0.5 else (60, 90, 200), emit=True)
        _poly(Q, [pts[i] - n * 0.06 * s, pts[(i + 1) % 16] - n * 0.06 * s, pts[(i + 1) % 16], pts[i]], (40, 80, 180), emit=True)   # rim side
    for a in (PI / 4, -PI / 4):                                                    # the X (two bars)
        d = u * math.cos(a) + v * math.sin(a); e = np.cross(n, d) * 0.035 * s
        _poly(Q, [c + n * 0.012 - d * R * 0.55 - e, c + n * 0.012 + d * R * 0.55 - e, c + n * 0.012 + d * R * 0.55 + e, c + n * 0.012 - d * R * 0.55 + e], (240, 248, 255), emit=True)
    for k in range(10):                                                            # glow rays
        a = k * 2 * PI / 10 + t * 2; p0 = c + (u * math.cos(a) + v * math.sin(a)) * R * 1.08; p1 = c + (u * math.cos(a) + v * math.sin(a)) * R * (1.35 + 0.1 * math.sin(t * 12 + k))
        ww = (u * -math.sin(a) + v * math.cos(a)) * 0.02 * s
        _poly(Q, [p0 - ww, p0 + ww, p1], (150, 210, 255), emit=True)
    return Q
def giant_book(c, yaw, thick=1.0, open_=False):
    c = np.asarray(c, float); R = hd.Ry(yaw); Q = []
    hx, hz = 0.42, 0.55; hy = 0.09 * thick
    Q += hd.bx(c + np.array([0, hy, 0]), R, (hx, hy, hz), (120, 40, 36))                                  # leather cover
    Q += hd.bx(c + np.array([0, hy, 0]) + R @ np.array([0.015, 0, 0]), R, (hx - 0.005, hy - 0.02, hz - 0.03), (240, 230, 200))   # page block (seen at the sides)
    Q += hd.bx(c + np.array([0, hy, 0]) + R @ np.array([-hx, 0, 0]), R, (0.03, hy + 0.005, hz + 0.005), (100, 30, 28))         # spine
    for k in (-1, 1): Q += hd.bx(c + np.array([0, hy, 0]) + R @ np.array([-hx + 0.02, 0, k * hz * 0.6]), R, (0.035, hy + 0.012, 0.03), (230, 190, 80))   # spine bands
    for x in (-1, 1):
        for z in (-1, 1): Q += hd.bx(c + R @ np.array([x * (hx - 0.05), 2 * hy, z * (hz - 0.05)]), R, (0.05, 0.008, 0.05), (230, 190, 80))   # gold corners
    tag(Q, 'leather')
    top = c + np.array([0, 2 * hy + 0.006, 0])
    corners = [top + R @ np.array([-0.3, 0, 0.36]), top + R @ np.array([0.3, 0, 0.36]), top + R @ np.array([0.3, 0, -0.36]), top + R @ np.array([-0.3, 0, -0.36])]
    return Q, corners
def held_map(gl, gr, n):
    """corners (TL, TR, BR, BL) of a map held by its two top corners, hanging a little forward of the hands"""
    gl = np.asarray(gl, float); gr = np.asarray(gr, float); n = hd.nz(n); down = hd.nz(np.cross(gr - gl, n))
    if down[1] > 0: down = -down
    h = 0.42
    return [gl + n * 0.03, gr + n * 0.03, gr + n * 0.06 + down * h, gl + n * 0.06 + down * h]
