"""THE UNRENDERED VOID - shared episode helpers (1 Jan 2027, lifted unchanged from void_ep01_silence.py for parts 2-10).
    from void_common import *
fast face builder (installed on import), onframe, Shots (one Performer per camera shot), slerp_keys, soft shadow(), Badge, join_i, clip_at_cuts,
SMix (every noise burst through a 2nd-order Butterworth) + the series' sounds: drone, surge, pluck, chime, wood, error_buzz, eaten, boom"""
from sh_common import *
from assets.void_series import void_effect as VE
from nightkit import sfx, fx as FX
import soundfile as _sf
from scipy.signal import butter, sosfiltfilt

_cross = np.cross                                                # fast 3-vector cross product (from uls_common: frames bit-identical)
def _fast_cross(a, b, *k, **kw):
    if not k and not kw:
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape == (3,) and b_.shape == (3,):
            t_ = np.result_type(a_, b_); x, y, z = a_.tolist(); u, v, w = b_.tolist()
            if t_ == np.float64 or t_.kind in 'iu': return np.array([y * w - z * v, z * u - x * w, x * v - y * u], t_)
    return _cross(a, b, *k, **kw)
np.cross = _fast_cross
_slow_quad, _slow_face = hd.quad, hd.face
def _fast_quad(p, col, emit=False):                              # the same maths as engine.quad / hd.face in plain floats (checked: tools/qa/ve1_geo.py SELFTEST=1)
    P = [(float(v[0]), float(v[1]), float(v[2])) for v in p]; (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = P[0], P[1], P[2]; a, b, c = x1 - x0, y1 - y0, z1 - z0; d, e, f = x2 - x0, y2 - y0, z2 - z0
    x, y, z = b * f - c * e, c * d - a * f, a * e - b * d; l = math.sqrt(x * x + y * y + z * z) + 1e-9; m = len(P); sx = sy = sz = 0.0
    for v in P: sx += v[0]; sy += v[1]; sz += v[2]
    return dict(p=P, col=col, emit=emit, n=np.array((x / l, y / l, z / l)), c=np.array((sx / m, sy / m, sz / m)))
def _fast_face(pts, col, inside=None, emit=False, closed=True):
    P = []
    for p in pts:
        p = (float(p[0]), float(p[1]), float(p[2]))
        if not P or max(abs(p[0] - P[-1][0]), abs(p[1] - P[-1][1]), abs(p[2] - P[-1][2])) > 1e-7: P.append(p)
    if len(P) > 2 and max(abs(P[0][0] - P[-1][0]), abs(P[0][1] - P[-1][1]), abs(P[0][2] - P[-1][2])) <= 1e-7: P.pop()
    if len(P) < 3: return None
    q = _fast_quad(P, col, emit); n = q['n']
    if float(n[0]) ** 2 + float(n[1]) ** 2 + float(n[2]) ** 2 < 0.98: return _slow_face(pts, col, inside, emit, closed)      # (nearly) degenerate: the original decides
    if inside is not None:
        c = q['c']
        if n[0] * (c[0] - inside[0]) + n[1] * (c[1] - inside[1]) + n[2] * (c[2] - inside[2]) < 0: q = _fast_quad(P[::-1], col, emit)
        if closed: q['wind'] = 1.0
    return q
hd.quad, hd.face = _fast_quad, _fast_face
def onframe(t): return math.ceil(float(t) * FPS - 1e-6) / FPS     # hard cuts sit exactly on a frame
A_ = body.arm; mir = body.mirror
def Lh(*a, **k): return mir(A_(*a, **k))
class Shots:
    """one body.Performer per camera shot: no blend, head lag or face lag leaks over a hard cut"""
    def __init__(self, spec, keys, cuts, seed):
        self.c = [-9.0] + sorted(cuts); self.p = []
        for a, b in zip(self.c, self.c[1:] + [1e9]):
            ks = [k for k in keys if a - 1e-6 <= k[0] < b - 1e-6]; self.p.append(body.Performer(spec, [(a - 5.0 if a > 0 else ks[0][0],) + tuple(ks[0][1:])] + ks[1:], seed=seed) if ks else None)
    def at(self, t, **kw): i = max(k for k, c in enumerate(self.c) if t >= c - 1e-6); return (self.p[i] or self.p[i - 1]).at(t, **kw)
def slerp_keys(keys, t, hard=()):
    if t <= keys[0][0]: return nz(V(keys[0][1]))
    for (a, da), (b, db) in zip(keys, keys[1:]):
        if a <= t < b:
            u = (t - a) / max(1e-6, b - a); u = u * u if b in hard else sm(u); x, y = nz(V(da)), nz(V(db)); om = math.acos(max(-1, min(1, float(x @ y))))
            return x if om < 1e-4 else nz((x * math.sin((1 - u) * om) + y * math.sin(u * om)) / math.sin(om))
    return nz(V(keys[-1][1]))
def shadow(x, z, rx, rz, col=(140, 112, 74), y=0.008, n=14):
    c = (x, y, z); P = [(x + rx * math.cos(2 * PI * k / n), y, z + rz * math.sin(2 * PI * k / n)) for k in range(n)]; out = []
    for k in range(n): f = quad([c, P[(k + 1) % n], P[k], P[k]], col, True); f['wind'] = None; f['mat'] = None; f['nobias'] = True; out.append(f)
    return out
YELLOW, RED_A, RED_B, CYAN = (255, 226, 60), (255, 44, 40), (255, 120, 104), (120, 244, 255)
class Badge:
    """the series badge: 'PART 1 / 10', tiny + crisp, top-left safe corner (y 7-10 %)"""
    def __init__(self, a, b, t1, x=0.055, y=0.072, sc=5):
        self.t1 = t1; w = font.width(a + b, sc); x0, y0 = int(FW * x), int(FH * y); h = 7 * sc + 18; self.box = (x0 / FW, y0 / FH, (x0 + w + 26) / FW, (y0 + h) / FH); ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle([x0, y0, x0 + w + 26, y0 + h], fill=(4, 8, 14, 235), outline=CYAN + (255,), width=3); font.text(d, a, x0 + 15, y0 + 10, CYAN + (255,), sc, None); font.text(d, b, x0 + 15 + len(a) * 6 * sc, y0 + 10, WHT + (255,), sc, None); z = np.asarray(ov).astype(np.float32); self.rgb, self.a = z[..., :3], z[..., 3:] / 255
    def on(self, t): return t < self.t1
    def apply(self, arr, t): return arr if not self.on(t) else arr * (1 - self.a * (1 - seg01(t, self.t1 - 0.08, self.t1))) + self.rgb * self.a * (1 - seg01(t, self.t1 - 0.08, self.t1))
def join_i(subs):
    """a lone "I" (thin bar + thick round outline) reads as "0": show it with the word before it"""
    if subs is None: return
    for w in [v for v in vars(subs).values() if hasattr(v, 'items') and isinstance(v.items, list)] + ([subs] if isinstance(getattr(subs, 'items', None), list) else []):
        out = []
        for it in w.items:
            if it[2] == 'I' and out: a, b, tx, spk, hot = out[-1]; out[-1] = (a, it[1], tx + ', I', spk, hot)
            else: out.append(it)
        w.items = out
def clip_at_cuts(subs, cuts, lead=0.13):
    """the last word of a line must not hang over into the next speaker's shot. cuts = the cuts BETWEEN two lines only (a cut inside a sentence must not clip it).
    The first word of the new line starts a little before its cut (caption lead): it moves to the cut instead of being cut off there (1 Jan 2027)"""
    def fix(a, b):
        for c in cuts:
            if a < c < b: a, b = (c, b) if c - a <= lead else (a, c)
        return a, b
    for w in [v for v in vars(subs).values() if isinstance(getattr(v, 'items', None), list)] if subs is not None else []: w.items = [fix(it[0], it[1]) + tuple(it[2:]) for it in w.items]
class SMix(Mix):
    """every noise burst goes through a smooth 2nd-order Butterworth band-pass (brief: no raw noise, no digital hiss)"""
    def bp(self, x, lo, hi):
        if len(x) < 32: return x
        return sosfiltfilt(butter(2, [max(20.0, lo), min(hi, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x, padlen=min(len(x) - 1, 200))
def _n(x): return x / (np.std(x) + 1e-9)
def drone(m, a, b, v, f0=55.0, fade=0.12, wob=0.35, buf='fx'):
    """the Void's voice: detuned low sines + harmonics, 4th-order Butterworth low-pass at 380 Hz, slow beating. No noise in it at all."""
    s_ = m.T(b - a); x = sum(g * np.sin(2 * np.pi * f0 * r * s_ + p) for r, g, p in ((1, 1.0, 0), (1.007, 0.8, 1.1), (2.0, 0.55, 0.4), (2.013, 0.45, 2.0), (3.0, 0.22, 0.9), (4.02, 0.16, 1.7), (5.97, 0.07, 0.2)))
    x = sosfiltfilt(butter(4, 380, 'low', fs=SR, output='sos'), x) * (1 - wob / 2 + wob / 2 * np.sin(2 * np.pi * 0.9 * s_)); m.put(buf, x * np.minimum(1, s_ / fade) * np.minimum(1, (b - a - s_) / fade), a, v)
def surge(m, t0, d, v, f0=42, f1=96):
    s_ = m.T(d); f = f0 + (f1 - f0) * (s_ / d) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + 0.6 * np.sin(2 * ph + 0.5) + 0.3 * np.sin(3 * ph); m.put('fx', sosfiltfilt(butter(4, 390, 'low', fs=SR, output='sos'), x) * np.sin(np.pi * np.minimum(1, s_ / d)) ** 0.7, t0, v)
def pluck(m, t0, n_, v, d=0.7, warp=0.0, buf='mus'):
    """lute string: decaying harmonics; warp = semitones it slides down (a tape that dies)"""
    s_ = m.T(d); f = 440 * 2 ** ((n_ - warp * np.clip((s_ - 0.16) / (d - 0.16), 0, 1) ** 1.3 - 69) / 12); ph = 2 * np.pi * np.cumsum(f) / SR; m.put(buf, sum(np.sin(k * ph) * np.exp(-s_ * (3.2 + 1.9 * k)) / k ** 1.15 for k in range(1, 8)) * np.minimum(1, s_ / 0.003) * np.minimum(1, (d - s_) / 0.05), t0, v)
def chime(m, t0, n_, v, d=0.5): s_ = m.T(d); f = 440 * 2 ** ((n_ - 69) / 12); m.put('fx', (np.sin(2 * np.pi * f * s_) + 0.35 * np.sin(2 * np.pi * 2.0 * f * s_) + 0.12 * np.sin(2 * np.pi * 3.01 * f * s_)) * np.exp(-s_ * 9) * np.minimum(1, s_ / 0.002), t0, v)
def wood(m, t0, v, f=190, d=0.14):
    s_ = m.T(d); m.put('fx', (np.sin(2 * np.pi * f * s_) + 0.55 * np.sin(2 * np.pi * f * 2.76 * s_) + 0.25 * np.sin(2 * np.pi * f * 5.4 * s_)) * np.exp(-s_ * 34) * np.minimum(1, s_ / 0.001), t0, v)
def error_buzz(m, t0, v):
    for k in range(2):
        for n_ in (44, 50): m.tone(t0 + 0.16 * k, n_, 0.12, v, 'sq', duty=0.5, dec=1.0, buf='ui')
def eaten(m, t0, v):                                              # texture loss: a fast falling run of clean square blips
    for k, n_ in enumerate((91, 86, 82, 77, 72, 65)): m.tone(t0 + 0.026 * k, n_, 0.045, v * (1 - 0.1 * k), 'sq', duty=0.25, dec=8, buf='ui')
def boom(m, t0, v, seed): m.thud(t0, 46, v, 0.7, seed); m.thud(t0, 96, v * 0.65, 0.35, seed + 1); m.clank(t0 + 0.015, v * 0.16, seed + 2, 0.55)
from nightkit import face as _facemod
class nohead:
    """with nohead(): bodies are built without the face mesh (60 % of the cost); joints, hands and grips are identical. For measuring only."""
    def __enter__(self): self.h = _facemod.head; _facemod.head = lambda *a, **k: []
    def __exit__(self, *a): _facemod.head = self.h
_g = globals(); __all__ = [k for k in _g if not k.startswith('__')]
