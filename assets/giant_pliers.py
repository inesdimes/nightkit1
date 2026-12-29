"""GIANT RUSTY PLIERS + the goblins' night-shift surgery kit (Insert Disc 2, 29 Dec 2026; inn_sleep_cure).
    pliers(tip, hr, hl, grip)          # jaws close round `tip`; the two handles end exactly in the two hands (world points); grip 0 open .. 1 shut; bent=radians
    arrow(p, d, L)                     # a wooden arrow stuck in at p, sticking out along d (red fletching); dented_tape(...) see the episode
    antidote(c, R, pour, t)            # green bottle; pour_stream(a, b, t)
    tape_roll(c, R), tape_strip(corners)     medic_cap(P, k, dirty)     bandage helpers     zzz(t, p, cam)     bubbles(t, pts)"""
import math
import numpy as np
from nightkit import hd
from nightkit.fx import hsh
from scenes import kit

PI = math.pi
RUST = (170, 92, 50); RUST_D = (124, 66, 40); IRON = (138, 128, 122); GRIP = (196, 52, 44); SHAFT = (206, 156, 92); FL = (226, 48, 44); FL_W = (246, 240, 228); TIN = (196, 202, 212)
GREEN = (84, 226, 90); GREEN_L = (190, 255, 150); CAPW = (250, 250, 248); CROSS = (222, 40, 44); SOOT = (52, 42, 40)
def pliers(tip, hr, hl, grip=1.0, bent=0.0):
    tip, hr, hl = (np.asarray(p, float) for p in (tip, hr, hl)); hm = (hr + hl) / 2; d = hd.nz(tip - hm); L = float(np.linalg.norm(tip - hm)); side = hr - hl; side = hd.nz(side - d * float(side @ d)); n = np.cross(d, side); piv = tip - d * min(0.24, L * 0.42); Q = []; op = 0.05 * (1 - grip) + 0.016
    for sd, h in ((1, hr), (-1, hl)):
        k = piv - d * 0.10 + side * sd * 0.045; hh = h - d * 0.05
        if bent: k = k + n * 0.05 * sd * bent
        Q += kit.retag(hd.limb(piv - side * sd * 0.01, k, 0.026, 0.024, RUST_D, n=6, m=1) + hd.limb(k, hh, 0.024, 0.026, RUST, n=6, m=2), {}, 'metal') + hd.limb(hh + hd.nz(k - hh) * 0.16, hh - hd.nz(k - hh) * 0.02, 0.033, 0.035, GRIP, n=7, m=1)
        j0 = piv + side * sd * 0.03; j1 = piv + d * 0.12 - side * sd * (-0.055 - op * 0.4); j2 = tip + d * 0.03 + side * sd * op                                     # the bowed jaw
        Q += kit.retag(hd.limb(j0, j1, 0.032, 0.03, RUST, n=6, m=1) + hd.limb(j1, j2, 0.03, 0.02, RUST_D, n=6, m=1), {}, 'metal')
    Q += kit.retag(hd.limb(piv - n * 0.035, piv + n * 0.035, 0.034, 0.034, IRON, n=8, m=1), {}, 'metal'); return Q
def arrow(p, d, L=0.56, burn=0.0):
    p = np.asarray(p, float); d = hd.nz(np.asarray(d, float)); e = p + d * L; u, v = hd.frame_for(d, (0, 1, 0)); c = hd.mix(SHAFT, SOOT, burn * 0.7)
    Q = kit.retag(hd.limb(p - d * 0.05, e, 0.0125, 0.0125, c, n=6, m=2), {}, 'wood')
    for k in range(3):
        a = 2 * PI * k / 3; w = u * math.cos(a) + v * math.sin(a); f = hd.face([e - d * 0.17, e - d * 0.14 + w * 0.052, e - d * 0.01 + w * 0.052, e - d * 0.03], FL if k else FL_W)
        if f: f['wind'] = None; f['mat'] = None; Q.append(f)
    return Q + hd.limb(e - d * 0.01, e + d * 0.015, 0.016, 0.014, FL_W, n=6, m=1)
def arrow_head(p, d):
    """the iron tip, visible once the arrow is out"""
    d = hd.nz(np.asarray(d, float)); p = np.asarray(p, float); return kit.retag(hd.limb(p, p - d * 0.1, 0.03, 0.002, TIN, n=5, m=1), {}, 'metal')
def antidote(c, R, fill=1.0, s=1.0):
    c = np.asarray(c, float); Q = [dict(f, emit=True) for f in hd.ellip(c, R, (0.075 * s, 0.08 * s, 0.075 * s), 10, 6, GREEN, colfn=lambda i, j, cl: GREEN_L if (cl[0] > 0.03 * s and cl[1] > 0) else (GREEN if cl[1] < (fill - 0.5) * 0.16 * s else (188, 216, 200)))]
    Q += hd.limb(c + R @ np.array([0, 0.06, 0]) * s, c + R @ np.array([0, 0.15, 0]) * s, 0.026 * s, 0.024 * s, (188, 216, 200), n=7, m=1) + hd.limb(c + R @ np.array([0, 0.14, 0]) * s, c + R @ np.array([0, 0.165, 0]) * s, 0.034 * s, 0.034 * s, (170, 200, 184), n=7, m=1); return Q
def pour_stream(a, b, t, n=7):
    a, b = np.asarray(a, float), np.asarray(b, float); Q = []
    for k in range(n):
        u = (k / n + t * 2.6) % 1.0; p = np.array([a[0] + (b[0] - a[0]) * min(1, u * 1.5), a[1] + (b[1] - a[1]) * u * u * 0.6 + (b[1] - a[1]) * u * 0.4, a[2] + (b[2] - a[2]) * min(1, u * 1.5)]); r = 0.018 + 0.008 * (k % 2)
        Q += [dict(f, emit=True) for f in hd.ellip(p, np.eye(3), (r, r * 1.7, r), 6, 4, GREEN if k % 2 else GREEN_L)]
    return Q
def tape_roll(c, R, s=1.0):
    c = np.asarray(c, float); a = R @ np.array([0.0, 0.0, 1.0]); return kit.retag(hd.limb(c - a * 0.03 * s, c + a * 0.03 * s, 0.075 * s, 0.075 * s, TIN, n=12, m=1), {}, 'metal') + hd.limb(c - a * 0.032 * s, c + a * 0.032 * s, 0.036 * s, 0.036 * s, (150, 110, 70), n=8, m=1)
def tape_strip(a, b, n, w=0.05, col=TIN):
    """a flat strip of silver tape from a to b on a surface with normal n"""
    a, b, n = (np.asarray(p, float) for p in (a, b, n)); s_ = hd.nz(np.cross(b - a, n)) * w / 2; f = hd.face([a - s_, b - s_, b + s_, a + s_], col)
    if f is None: return []
    f['wind'] = None; f['mat'] = 'metal'; return [f]
def medic_cap(P, tilt=0.32, dirty=0.0):
    """a crooked white medic cap with a red cross, above the brows (eyes stay visible)"""
    hc, RH, k = P['_head'], P['_RH'], P['_hk']; R = RH @ hd.Rz(tilt) @ hd.Rx(-0.12); c = hc + RH @ (np.array([0.012, 0.066, -0.006]) * k); w = hd.mix(CAPW, SOOT, 0.55 * dirty); Q = []
    Q += hd.lathe(c, R, [(0.104 * k, -0.012 * k), (0.108 * k, 0.012 * k), (0.112 * k, 0.05 * k), (0.104 * k, 0.082 * k), (0.03 * k, 0.09 * k)], 12, w, colfn=lambda i, j: hd.shade(w, 0.88) if i == 0 else w)
    z = 0.112 * k
    for hx, hy in ((0.034, 0.0115), (0.0115, 0.034)): Q += hd.bx(c + R @ np.array([0, 0.042 * k, z]), R, (hx * k, hy * k, 0.006 * k), hd.mix(CROSS, SOOT, 0.3 * dirty))
    return Q
def soot_faces(Q, k, base=(0, 0, 0)):
    """burnt look: soft dark smudges (low-frequency blobs in body space), k = 0..1"""
    if k <= 0: return Q
    for f in Q:
        if f['emit']: continue
        x, y, z = np.asarray(f['c'], float) - np.asarray(base, float); v = math.sin(17 * x + 3 * z + 1.0) * math.sin(13 * y + 0.6) + 0.6 * math.sin(23 * z + 9 * y); m = min(1.0, max(0.0, (v - 0.05) / 0.7))
        f['col'] = hd.mix(f['col'], SOOT, (0.12 + 0.55 * m) * k)
    return Q
def licks(t, c, cam, w=0.22, h=0.34, k=1.0, n=4, seed=0):
    """pixel fire: slim tongues with a red rim, an orange body and a yellow heart, always facing the camera; it never hides what is behind it completely"""
    Q = []; c, cam = np.asarray(c, float), np.asarray(cam, float)
    if k <= 0.02: return Q
    f_ = cam - c; f_[1] = 0; f_ = hd.nz(f_); r = np.cross(np.array([0, 1.0, 0]), f_)
    for i in range(n):
        ph = (t * (1.9 + 0.7 * hsh(i, seed)) + hsh(i, seed + 1)) % 1.0; x = ((i + 0.5) / n - 0.5) * w; hh = h * k * (0.45 + 0.55 * math.sin(PI * (0.15 + 0.7 * ph))) * (0.7 + 0.5 * hsh(i, seed + 2)); b = c + r * x + f_ * 0.05 * (hsh(i, seed + 3) - 0.5); lean = 0.05 * math.sin(t * 13 + 2.1 * i + seed)
        for col, g, off in (((214, 52, 24), 1.0, 0.0), ((255, 128, 32), 0.74, 0.006), ((255, 222, 96), 0.44, 0.012)):
            ww = 0.052 * k * (0.5 + 0.5 * g); H = hh * g; pt = lambda a, y: tuple(b + r * (a * ww + lean * (y / hh) ** 2) + np.array([0, y, 0]) + f_ * off); q = hd.face([pt(-0.6, 0), pt(-1.0, H * 0.3), pt(-0.5, H * 0.66), pt(0.1, H), pt(0.55, H * 0.6), pt(1.0, H * 0.28), pt(0.6, 0)], col, emit=True)
            if q: q['wind'] = None; q['nobias'] = True; Q.append(q)
        if ph > 0.55: p = b + r * lean + np.array([0, hh + 0.10 * (ph - 0.5) * 2, 0]); s_ = 0.014 * (1.4 - ph); Q += hd.bx(p, np.eye(3), (s_, s_, s_), (255, 150, 50), emit=True)
    return Q
def bandages(P, k=1.0):
    """a head bandage + one on the left forearm + a plaster cross on the cheek side of the skull"""
    hc, RH, hk = P['_head'], P['_RH'], P['_hk']; W = (240, 234, 218); Q = hd.lathe(hc + RH @ (np.array([0, 0.03, -0.004]) * hk), RH @ hd.Rz(-0.2), [(0.099 * hk, 0.0), (0.1 * hk, 0.03 * hk)], 12, W, colfn=lambda i, j: hd.shade(W, 0.9) if j % 3 == 0 else W, cap0=False, cap1=False) if False else []
    a, b = P['_lel'], P['_lwrist']; Q += hd.limb(a + (b - a) * 0.3, a + (b - a) * 0.85, 0.05, 0.043, W, n=8, m=3, colfn=lambda i, j: hd.shade(W, 0.86) if i % 2 else W)
    a, b = P['_rel'], P['_rwrist']; Q += hd.limb(a + (b - a) * 0.55, a + (b - a) * 0.8, 0.045, 0.042, W, n=8, m=1); return Q
_Z = [((-1, 1), (1, 1), (1, 0.62), (-1, 0.62)), ((0.45, 0.7), (1, 0.7), (-0.45, -0.7), (-1, -0.7)), ((-1, -0.62), (1, -0.62), (1, -1), (-1, -1))]
def zzz(t, p, cam, k=1.0, n=3, period=1.5, s=0.075, drift=(0.22, 0.62)):
    """three Z letters floating up from p, always facing the camera, white with a dark rim"""
    p, cam = np.asarray(p, float), np.asarray(cam, float); f_ = hd.nz(cam - p); r = hd.nz(np.cross(f_, np.array([0, 1.0, 0]))); up = np.cross(r, f_) * -1; up = up if up[1] > 0 else -up; Q = []
    for i in range(n):
        u = (t / period + i / n) % 1.0; g = min(1.0, u * 5) * min(1.0, (1 - u) * 4) * k
        if g < 0.05: continue
        c = p + r * (drift[0] * u + 0.05 * math.sin(6 * u + i)) + np.array([0, drift[1] * u, 0]); z = s * (0.6 + 0.9 * u) * g
        for col, gr, off in (((36, 40, 90), 1.32, -0.004), ((236, 244, 255), 1.0, 0.004)):
            for poly in _Z:
                m = np.mean(poly, 0); pts = [c + r * (m[0] + (x - m[0]) * (gr if gr == 1 else 1) + (np.sign(x) * (gr - 1))) * z * 0.8 + up * (y + np.sign(y - m[1]) * (gr - 1)) * z + f_ * off for x, y in poly]; q = hd.face(pts, col, emit=True)
                if q: q['wind'] = None; Q.append(q)
    return Q
def bubbles(t, pts, k=1.0, n=9, period=1.7, r=0.034, rise=0.62, seed=0):
    """green poison bubbles that float up from the points and pop"""
    Q = []
    if k <= 0.02: return Q
    for i in range(n):
        u = (t / period + hsh(i, seed)) % 1.0; p = np.asarray(pts[i % len(pts)], float) + np.array([0.05 * math.sin(7 * u + i), rise * u, 0.04 * math.cos(5 * u + i)]); rr = r * k * (0.45 + 0.75 * hsh(i, seed + 2)) * min(1.0, u * 6) * (1.0 if u < 0.93 else 1.5)
        Q += [dict(f, emit=True, nobias=True) for f in hd.ellip(p, np.eye(3), (rr, rr, rr), 8, 5, (96, 220, 70), colfn=lambda a, b, cl: (210, 255, 170) if (cl[1] > 0.35 * rr and cl[0] < 0) else ((70, 190, 60) if cl[1] < -0.3 * rr else (110, 232, 84)))]
    return Q
