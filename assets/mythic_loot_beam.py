"""MYTHIC LOOT BEAM (Insert Disc 2, 16 Dec 2026; wrong_class_loot).
The blazing golden vertical "mythic drop" pillar of every loot game: a white-hot core, a ring of scrolling gold light strips, rising
sparkles spiralling up, a floor glow disc and (on eruption) an expanding shock ring. All emissive.
    from assets.mythic_loot_beam import beam, beam_light
    Q = beam(t, c, k=1.0, t0=None, h=11.0, r=0.42)     # c = floor point; k = strength 0..1 (0 = off); t0 = eruption time (burst + ring)
    L = beam_light(c, k, t)                             # a renderer light tuple for the gold light pool
Strips are thin with gaps so the vault behind still reads through the beam."""
import math
import numpy as np
from nightkit import hd

PI = math.pi
CORE = (255, 252, 226); GOLD = (255, 206, 70); GOLD_D = (236, 150, 30); SPARK = (255, 240, 170)

def _q(Q, pts, col):
    f = hd.face([tuple(map(float, p)) for p in pts], tuple(int(c) for c in col), emit=True)
    if f is not None: f['wind'] = None; f['mat'] = None; Q.append(f)
def _mix(a, b, u): return tuple(int(x + (y - x) * max(0.0, min(1.0, u))) for x, y in zip(a, b))
def beam(t, c, k=1.0, t0=None, h=11.0, r=0.42, n_strip=10):
    if k <= 0.01: return []
    c = np.asarray(c, float); Q = []
    burst = 0.0
    if t0 is not None and t >= t0: burst = math.exp(-(t - t0) * 5.0)              # 1 at the eruption, fades in ~0.6 s
    grow = 1.0 if t0 is None else min(1.0, max(0.0, (t - t0) / 0.14) if t >= t0 else 0.0)
    hh = h * grow * k; rr = r * k * (1.0 + 0.9 * burst)
    if hh < 0.05: return []
    # white-hot core: two crossed planes, slowly turning
    for j in range(2):
        a = t * 0.6 + j * PI / 2; d = np.array([math.cos(a), 0.0, math.sin(a)]) * rr * 0.32
        _q(Q, [c - d, c + d, c + d + np.array([0, hh, 0]), c - d + np.array([0, hh, 0])], CORE)
    # ring of scrolling gold strips (dashes moving up)
    for i in range(n_strip):
        a = 2 * PI * i / n_strip + t * 0.9; p = c + np.array([math.cos(a), 0, math.sin(a)]) * rr
        tg = np.array([-math.sin(a), 0, math.cos(a)]) * 0.045 * (1 + burst)
        seg = 1.1; off = (t * 2.6 + i * 0.37) % seg; y = -off
        while y < hh:
            y0 = max(0.0, y); y1 = min(hh, y + seg * 0.62)
            if y1 > y0 + 0.02:
                fade = 1.0 - (y0 / max(hh, 1e-6)) * 0.45
                col = _mix(GOLD_D, GOLD, fade) if i % 2 else _mix(GOLD, SPARK, 0.3 * fade)
                _q(Q, [p - tg + np.array([0, y0, 0]), p + tg + np.array([0, y0, 0]), p + tg + np.array([0, y1, 0]), p - tg + np.array([0, y1, 0])], col)
            y += seg
    # inner thin strips (fill the beam a little)
    for i in range(5):
        a = 2 * PI * i / 5 - t * 1.4; p = c + np.array([math.cos(a), 0, math.sin(a)]) * rr * 0.62
        tg = np.array([-math.sin(a), 0, math.cos(a)]) * 0.03
        _q(Q, [p - tg, p + tg, p + tg + np.array([0, hh * 0.92, 0]), p - tg + np.array([0, hh * 0.92, 0])], _mix(GOLD, CORE, 0.45))
    # rising sparkles spiralling up
    for i in range(18):
        u = (t * 0.55 + i * 0.137) % 1.0; a = i * 2.39 + t * 2.0 + u * 5.0
        rad = rr * (0.7 + 0.9 * ((i * 0.53) % 1.0)); p = c + np.array([math.cos(a) * rad, u * hh * 0.85 + 0.1, math.sin(a) * rad])
        s = 0.05 * (1 - u) + 0.02
        _q(Q, [p + np.array([-s, 0, 0]), p + np.array([0, s * 1.6, 0]), p + np.array([s, 0, 0]), p + np.array([0, -s * 1.6, 0])], SPARK)
        _q(Q, [p + np.array([0, 0, -s]), p + np.array([0, s * 1.6, 0]), p + np.array([0, 0, s]), p + np.array([0, -s * 1.6, 0])], SPARK)
    # floor glow: two concentric discs (rays) + the shock ring at the eruption
    for j, (r0, r1, col) in enumerate(((0.0, rr * 1.5, _mix(GOLD, CORE, 0.25)), (rr * 1.5, rr * 2.6, GOLD_D))):
        n = 16
        for i in range(n):
            if j == 1 and i % 2: continue
            a0, a1 = 2 * PI * i / n + t * 0.3, 2 * PI * (i + 1) / n + t * 0.3
            y = 0.012 + 0.004 * j
            _q(Q, [c + np.array([math.cos(a0) * r0, y, math.sin(a0) * r0]), c + np.array([math.cos(a0) * r1, y, math.sin(a0) * r1]),
                   c + np.array([math.cos(a1) * r1, y, math.sin(a1) * r1]), c + np.array([math.cos(a1) * r0, y, math.sin(a1) * r0])], col)
    if t0 is not None and 0.0 <= t - t0 < 0.7:
        u = (t - t0) / 0.7; R0 = 0.4 + 4.6 * (1 - (1 - u) ** 2); w = 0.22 * (1 - u) + 0.04; n = 36
        col = _mix(CORE, GOLD_D, u)
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            _q(Q, [c + np.array([math.cos(a0) * R0, 0.02, math.sin(a0) * R0]), c + np.array([math.cos(a0) * (R0 + w), 0.02, math.sin(a0) * (R0 + w)]),
                   c + np.array([math.cos(a1) * (R0 + w), 0.02, math.sin(a1) * (R0 + w)]), c + np.array([math.cos(a1) * R0, 0.02, math.sin(a1) * R0])], col)
    return Q
def beam_light(c, k, t, burst=0.0):
    c = np.asarray(c, float)
    return ((float(c[0]), 1.6, float(c[2])), (255, 210, 110), float(7.0 * k * (1.0 + 0.06 * math.sin(t * 9.0)) + 10.0 * burst))
