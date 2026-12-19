"""WATERFALL-CHECK PROPS (Insert Disc 2, 18 Dec 2026; waterfall_check): the big pixel splash, water drips off a soaked hero, dizzy
BONK stars, the superhero-landing eye gleam, the WATERFALL CHECK LOG sign texture (pause-and-read), the dull damp pebble.
    from assets.waterfall_props import splash, drips, bonk_stars, eye_gleam, log_texture, damp_pebble
    splash(t, t0, c, life=0.9, n=26)        # turquoise / white droplets thrown up + a foam ring
    drips(P, t, k=1.0)                      # drops falling off the hero (pose dict after hd.human)
    bonk_stars(t, t0, c, life=1.4)          # 5 yellow pixel stars circling the head
    eye_gleam(P, t, k)                      # two white glints in front of the eyes (superhero landing)
    log_texture()                           # RGBA PIL image for the signpost decal
    damp_pebble(c, r=0.045)                 # a dull grey stone (darker wet top)"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, font
from nightkit.engine import quad

PI = math.pi
def _q(pts, col, emit=False, mat=None):
    f = quad([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit); f['wind'] = None; f['mat'] = None if emit else mat; return f
def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _diamond(c, s, col): c = np.asarray(c, float); return _q([c + (0, s, 0), c + (s, 0, 0), c + (0, -s, 0), c + (-s, 0, 0)], col, emit=True)
def splash(t, t0, c, life=0.9, n=26, up=3.6, spread=1.6, seed=0):
    e = t - t0; Q = []
    if e < 0 or e > life: return Q
    c = np.asarray(c, float)
    for k in range(n):
        a = 2 * PI * _h(k, seed); v = spread * (0.4 + 0.6 * _h(k, seed + 1)); vy = up * (0.5 + 0.5 * _h(k, seed + 2))
        p = c + np.array([math.cos(a) * v * e, vy * e - 4.9 * e * e, math.sin(a) * v * e])
        if p[1] < c[1] - 0.05: continue
        s = 0.05 + 0.05 * _h(k, seed + 3); col = (236, 252, 252) if k % 3 else (90, 220, 232)
        Q.append(_diamond(p, s * (1 - 0.5 * e / life), col))
    r = 0.3 + 1.4 * (e / life); n2 = 14
    for i in range(n2):
        a0, a1 = 2 * PI * i / n2, 2 * PI * (i + 1) / n2
        Q.append(_q([c + (r * math.cos(a0), 0.02, r * math.sin(a0)), c + (r * math.cos(a1), 0.02, r * math.sin(a1)), c + (r * 0.82 * math.cos(a1), 0.02, r * 0.82 * math.sin(a1)),
                     c + (r * 0.82 * math.cos(a0), 0.02, r * 0.82 * math.sin(a0))][::-1], (220, 250, 250), emit=True))
    return Q
def drips(P, t, k=1.0, n=10):
    if k <= 0.02: return []
    Q = []; pts = [P['_head'], P['_chest'], P['_pel'], P.get('_rwrist', P['_chest']), P.get('_lwrist', P['_chest'])]
    for i in range(n):
        src = np.asarray(pts[i % len(pts)], float) + np.array([0.12 * (_h(i, 1) - 0.5), 0, 0.12 * (_h(i, 2) - 0.5)])
        ph = (t * 1.6 + _h(i, 3)) % 1.0; p = src - np.array([0, 0.9 * ph * ph, 0])
        if ph < 0.85: Q.append(_q([p + (0, 0.03, 0), p + (0.012, 0, 0), p + (0, -0.012, 0), p + (-0.012, 0, 0)], (170, 236, 246), emit=True))
    return Q
def bonk_stars(t, t0, c, life=1.4, r=0.24):
    e = t - t0; Q = []
    if e < 0 or e > life: return Q
    c = np.asarray(c, float)
    for k in range(5):
        a = e * 7 + 2 * PI * k / 5; p = c + np.array([r * math.cos(a), 0.05 * math.sin(a * 2), r * math.sin(a)]); s = 0.045
        pts = [p + np.array([s * math.sin(2 * PI * j / 10) * (1 if j % 2 == 0 else 0.45), s * math.cos(2 * PI * j / 10) * (1 if j % 2 == 0 else 0.45), 0]) for j in range(10)]
        for j in range(10): Q.append(_q([p, pts[j], pts[(j + 1) % 10]], (255, 230, 70), emit=True))
    return Q
def eye_gleam(P, t, k):
    if k <= 0.02: return []
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); kk = 1.84 / 1.78; Q = []
    for sd in (1, -1):
        c = hc + RH @ np.array([sd * 0.034 * kk, 0.014 * kk, 0.11 * kk]); s = 0.035 * k * (0.8 + 0.2 * math.sin(t * 20))
        Q.append(_q([c + RH @ np.array([0, s * 2.2, 0]), c + RH @ np.array([s * 0.35, 0, 0]), c + RH @ np.array([0, -s * 2.2, 0]), c + RH @ np.array([-s * 0.35, 0, 0])][::-1], (255, 255, 255), emit=True))
        Q.append(_q([c + RH @ np.array([-s * 2.2, 0, 0]), c + RH @ np.array([0, s * 0.35, 0]), c + RH @ np.array([s * 2.2, 0, 0]), c + RH @ np.array([0, -s * 0.35, 0])][::-1], (255, 255, 255), emit=True))
    return Q
def log_texture(w=320, h=200):
    im = Image.new('RGBA', (w, h), (226, 196, 140, 255)); d = ImageDraw.Draw(im)
    for y in range(0, h, 40): d.line([(0, y), (w, y)], fill=(196, 160, 104, 255), width=2)             # plank seams
    d.rectangle([0, 0, w - 1, h - 1], outline=(110, 74, 44, 255), width=5)
    rows = [('WATERFALL CHECK LOG', (120, 30, 20), 2, 14), ('CHECKED BY:', (40, 30, 20), 2, 52), ('4,812 PLAYERS', (40, 30, 20), 3, 74),
            ('CHESTS FOUND: 0', (170, 30, 20), 3, 114), ('(GO DO THE MAIN QUEST)', (30, 70, 140), 2, 160)]
    d.line([(18, 38), (w - 18, 38)], fill=(120, 30, 20, 255), width=2)
    for s, col, sc, y in rows:
        x = (w - font.width(s, sc)) // 2; font.text(d, s, x, y, col + (255,), sc, None)
    return im
def damp_pebble(c, r=0.045):
    c = np.asarray(c, float); Q = []; col = (112, 110, 106); wet = (84, 84, 84)
    V = [c + np.array(v) * r for v in ((0, 0.8, 0), (0, -0.7, 0), (1.1, 0, 0.1), (-1.0, 0.1, 0), (0.1, 0, 0.9), (0, 0.1, -1.0))]
    for a, b, d in ((0, 2, 4), (0, 4, 3), (0, 3, 5), (0, 5, 2), (1, 4, 2), (1, 3, 4), (1, 5, 3), (1, 2, 5)):
        Q.append(_q([V[a], V[b], V[d]], wet if a == 0 else hd.shade(col, 0.85 + 0.1 * ((a + b + d) % 3)), mat='rock'))
    return Q
