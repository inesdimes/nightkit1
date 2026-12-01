"""nightkit.sfx - sound effects that match nightkit.fx (1 Dec 2026). Pure numpy, 48 kHz mono, peak about 1.0.
Use: s = audio.Sound(DUR); s.place(sfx.impact(), t0, v=0.5, pan=0.1)
Rules learned the hard way (fire crackle, 30 Nov): no per-sample random gates, every burst gets a >= 2 ms attack.
Claude cannot listen: these are built from measurements; Enes judges the sound."""
import numpy as np

SR = 48000
def _t(d): return np.arange(int(SR * d)) / SR
def _rng(seed): return np.random.default_rng(seed)
def _norm(x, peak=1.0):
    m = np.abs(x).max(); return x / m * peak if m > 0 else x
def _att(x, a=0.002, r=0.01):
    """short fade in / out so nothing starts or stops with a click"""
    n = len(x); ka, kr = max(2, int(a * SR)), max(2, int(r * SR)); e = np.ones(n)
    e[:ka] = np.linspace(0, 1, ka)[:n]; e[-kr:] = np.minimum(e[-kr:], np.linspace(1, 0, kr)); return x * e
def bandpass(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))
def sweep_noise(d, f0, f1, width=0.7, seed=0):
    """noise through a band-pass whose centre glides from f0 to f1 (log), width in octaves. STFT overlap-add."""
    n = int(SR * d); x = _rng(seed).normal(0, 1, n + 2048); N, hop = 1024, 256; win = np.hanning(N); out = np.zeros(n + 2048)
    fr = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(fr, 1.0)); frames = (n + 1024) // hop
    for k in range(frames):
        i = k * hop; u = min(1.0, i / max(1, n)); fc = np.log2(f0) + (np.log2(f1) - np.log2(f0)) * u
        m = np.exp(-((lf - fc) / width) ** 2); out[i:i + N] += np.fft.irfft(np.fft.rfft(x[i:i + N] * win) * m, N) * win
    return out[512:512 + n]
def _sat(x, k=1.5): return np.tanh(x * k) / np.tanh(k)
def tone(f, d, shape='sine'):
    t = _t(d); ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR
    if shape == 'square': return np.sign(np.sin(ph)) * 0.6 + 0.4 * np.sin(ph)
    if shape == 'saw': return 2 * ((ph / (2 * np.pi)) % 1) - 1
    return np.sin(ph)

# ---------------------------------------------------------------------------------------------- whooshes / hits
def whoosh(d=0.4, f0=300, f1=2600, seed=0):
    """air swish (fast move, camera whip, a thrown thing)"""
    t = _t(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * np.exp(-((t / d - 0.6) / 0.35) ** 2)
    return _norm(_att(sweep_noise(d, f0, f1, 0.8, seed) * e))
def slash(d=0.28, seed=1):
    """sword trail: high swish + a short metal ring"""
    w = whoosh(d, 900, 5200, seed); t = _t(d)
    ring = (np.sin(2 * np.pi * 2830 * t) + 0.6 * np.sin(2 * np.pi * 4170 * t)) * np.exp(-t * 18) * np.clip((t - 0.06) * 400, 0, 1)
    return _norm(_att(w + 0.25 * ring))
def impact(d=0.9, f0=95, f1=38, seed=2, body=1.0):
    """punchy hit: falling sub thump + noise crack + click (stomps, landings, KLANG under a metal sound)"""
    t = _t(d); f = f1 + (f0 - f1) * np.exp(-t * 18); sub = tone(f, d) * np.exp(-t * 5.5)
    n = bandpass(_rng(seed).normal(0, 1, len(t)), 80, 2200) * np.exp(-t * 26)
    click = np.exp(-t * 900) * np.sin(2 * np.pi * 3000 * t)
    return _norm(_att(_sat(sub * body + 0.5 * n / np.abs(n).max() + 0.3 * click, 2.0), 0.001, 0.05))
def boom(d=2.2, seed=3):
    """big explosion / boss landing: impact + long rumble tail"""
    t = _t(d); rum = bandpass(_rng(seed).normal(0, 1, len(t)), 25, 260); rum = rum / np.abs(rum).max() * np.exp(-t * 1.8)
    i = impact(0.9, 80, 30, seed); x = np.zeros(len(t)); x[:len(i)] += i
    return _norm(_att(_sat(x + 0.8 * rum, 1.4), 0.001, 0.2))
def poof(d=0.45, seed=4):
    """soft smoke puff (something appears / disappears)"""
    t = _t(d); n = sweep_noise(d, 1800, 350, 1.2, seed) * np.minimum(1, t / 0.008) * np.exp(-t * 9)
    return _norm(_att(n))

# ---------------------------------------------------------------------------------------------- magic / pickups
def sparkle(d=1.0, n=12, seed=5, lo=2500, hi=7000):
    """glittery high pings (sparkles, a glint, magic dust)"""
    r = _rng(seed); t = _t(d); x = np.zeros(len(t))
    for k in range(n):
        t0 = r.uniform(0, d * 0.6); f = r.uniform(lo, hi); i = int(t0 * SR); tt = t[:len(t) - i]
        x[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * r.uniform(10, 25)) * np.minimum(1, tt / 0.002) * r.uniform(0.4, 1)
    return _norm(_att(x))
def heal(d=1.3, seed=6):
    """healing: soft rising major arpeggio + sparkle tail"""
    t = _t(d); x = np.zeros(len(t))
    for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        i = int(k * 0.09 * SR); tt = t[:len(t) - i]
        x[i:] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.minimum(1, tt / 0.02) * np.exp(-tt * 3.0)
    s = sparkle(d, 10, seed, 3000, 8000); return _norm(_att(x / 3 + 0.25 * s, 0.003, 0.1))
def coin(seed=7, pitch=1.0):
    """one coin ping: two quick square-ish notes"""
    a = tone(988 * pitch, 0.06, 'square') * np.exp(-_t(0.06) * 6); b = tone(1319 * pitch, 0.34, 'square') * np.exp(-_t(0.34) * 9)
    return _norm(_att(np.concatenate([a, b]) * 0.8, 0.002, 0.03))
def coins(n=10, d=1.6, seed=8):
    """a shower of coins: pings + small metal clinks as they land"""
    r = _rng(seed); x = np.zeros(int(SR * d))
    for k in range(n):
        c = coin(seed + k, r.uniform(0.94, 1.08)) * r.uniform(0.3, 0.7); i = int((k * 0.03 + r.uniform(0, 0.04)) * SR); j = min(len(x), i + len(c)); x[i:j] += c[:j - i]
        cl = bandpass(r.normal(0, 1, 1200), 3000, 9000) * np.exp(-np.arange(1200) / 150) * np.minimum(1, np.arange(1200) / 96)
        i2 = int((0.55 + r.uniform(0, 0.5)) * SR); j2 = min(len(x), i2 + 1200); x[i2:j2] += 0.6 * cl[:j2 - i2] / np.abs(cl).max()
    return _norm(_att(x))
def level_up(d=1.6, seed=9):
    """LEVEL UP: rising arpeggio fanfare + shimmer"""
    t = _t(d); x = np.zeros(len(t))
    for k, f in enumerate((392.0, 523.25, 659.25, 783.99, 1046.5, 1318.5)):
        i = int(k * 0.07 * SR); dd = 0.9 if k == 5 else 0.18; tt = _t(dd); nn = min(len(tt), len(x) - i)
        x[i:i + nn] += (tone(f, dd, 'square')[:nn] * 0.5 + np.sin(2 * np.pi * f * tt[:nn])) * np.exp(-tt[:nn] * (2.5 if k == 5 else 9)) * np.minimum(1, tt[:nn] / 0.004)
    return _norm(_att(x + 0.3 * sparkle(d, 14, seed, 3000, 9000), 0.002, 0.2))
def magic(d=2.2, seed=10):
    """rune circle hum: shimmering chord with tremolo, fades in and out"""
    t = _t(d); x = sum(np.sin(2 * np.pi * f * t + k) for k, f in enumerate((110, 164.8, 220, 277.2, 440))) / 5
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 6 * t); e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)
    return _norm(_att(x * e + 0.15 * sparkle(d, 16, seed, 2500, 6000) * e))
def dissolve(d=1.3, seed=11):
    """breaking into pixels: falling granular blips + a thinning hiss"""
    r = _rng(seed); t = _t(d); x = np.zeros(len(t)); g = int(0.025 * SR); tg = np.arange(g) / SR; eg = np.sin(np.pi * tg / tg[-1]) ** 2
    for k in range(int(70 * d)):
        u = r.uniform(0, 1) ** 1.6; i = int(u * (d - 0.03) * SR); f = 2400 * (1 - 0.8 * u) * r.uniform(0.8, 1.25)
        x[i:i + g] += np.sign(np.sin(2 * np.pi * f * tg)) * eg * (1 - u) * r.uniform(0.3, 1)
    h = bandpass(r.normal(0, 1, len(t)), 4000, None) * np.exp(-t * 3)
    return _norm(_att(x + 0.25 * h / np.abs(h).max(), 0.003, 0.1))
def riser(d=1.5, seed=12):
    """tension riser into a hit (cut it off with impact())"""
    t = _t(d); u = t / d; f = 180 * (8 ** u); s = tone(f, d, 'saw') * 0.3 + tone(f * 1.5, d) * 0.3
    n = sweep_noise(d, 400, 7000, 0.9, seed); return _norm(_att((s + n / np.abs(n).max()) * u ** 2, 0.01, 0.01))

# ---------------------------------------------------------------------------------------------- weather / glitch / tape
def zap(d=0.9, seed=13):
    """lightning: sharp crack + sizzle + low rumble"""
    r = _rng(seed); t = _t(d); crack = bandpass(r.normal(0, 1, len(t)), 1500, None) * np.exp(-t * 40) * np.minimum(1, t / 0.001)
    am = np.repeat(r.uniform(0.2, 1, len(t) // 240 + 1), 240)[:len(t)]; am = np.convolve(am, np.ones(96) / 96, 'same')
    siz = bandpass(r.normal(0, 1, len(t)), 2500, 9000) * am * np.exp(-t * 6)
    rum = bandpass(r.normal(0, 1, len(t)), 30, 200) * np.exp(-t * 3)
    return _norm(_att(_sat(crack / np.abs(crack).max() + 0.5 * siz / np.abs(siz).max() + 0.8 * rum / np.abs(rum).max(), 1.5), 0.001, 0.1))
def rain_bed(d, seed=14, drops_per_s=30):
    """steady rain: soft hiss + small drop ticks (for a loop, build it with audio.Sound.filt instead)"""
    r = _rng(seed); n = int(SR * d); h = bandpass(r.normal(0, 1, n), 1200, 9000); h /= np.abs(h).max(); x = h * 0.4
    k = 240; tk = np.arange(k); tick = np.sin(2 * np.pi * 3200 * tk / SR) * np.exp(-tk / 40) * np.minimum(1, tk / 48)
    for i in (r.uniform(0, d - 0.01, int(d * drops_per_s)) * SR).astype(int): x[i:i + k] += tick[:n - i] * r.uniform(0.1, 0.4)
    return _norm(_att(x, 0.05, 0.05))
def glitch(d=0.5, seed=15):
    """digital glitch: stuttering square tones, bit-crushed noise, hard little gaps (each slice ramped, no clicks)"""
    r = _rng(seed); x = np.zeros(int(SR * d)); i = 0
    while i < len(x):
        k = int(r.uniform(0.02, 0.06) * SR); kind = r.integers(0, 3); tt = np.arange(k) / SR
        if kind == 0: s = np.sign(np.sin(2 * np.pi * r.uniform(200, 2000) * tt))
        elif kind == 1: s = np.repeat(r.uniform(-1, 1, k // 12 + 1), 12)[:k]
        else: s = np.zeros(k)
        ramp = np.minimum(1, np.minimum(np.arange(k), k - 1 - np.arange(k)) / 96); j = min(len(x), i + k); x[i:j] = (s * ramp)[:j - i] * r.uniform(0.4, 1); i += k
    return _norm(_att(x, 0.002, 0.005))
def rewind(d=0.8, seed=16):
    """VHS rewind: warbling high saw + tape hiss, pitch sliding up"""
    t = _t(d); f = 700 * (1 + 2.5 * t / d) * (1 + 0.04 * np.sin(2 * np.pi * 23 * t)); s = tone(f, d, 'saw') * 0.4
    n = bandpass(_rng(seed).normal(0, 1, len(t)), 3000, None); return _norm(_att(s + 0.5 * n / np.abs(n).max(), 0.01, 0.03))
def scratch(d=0.32, seed=17):
    """record scratch (the freeze-frame 'yep, that's me' moment)"""
    t = _t(d); u = t / d; f0 = 400 + 2600 * np.abs(np.sin(np.pi * u * 2.2)); x = np.zeros(len(t)); N, hop = 512, 128; r = _rng(seed)
    nz = r.normal(0, 1, len(t) + N); fr = np.fft.rfftfreq(N, 1 / SR); win = np.hanning(N)
    for k in range(0, len(t) - N, hop):
        m = np.exp(-((fr - f0[k]) / (f0[k] * 0.35)) ** 2); x[k:k + N] += np.fft.irfft(np.fft.rfft(nz[k:k + N] * win) * m, N) * win
    return _norm(_att(x * (1 - u * 0.5), 0.002, 0.03))
def heartbeat(bpm=80, beats=2):
    """lub-dub thumps (matches fx.heartbeat)"""
    per = 60.0 / bpm; x = np.zeros(int(SR * per * beats))
    for b in range(beats):
        for off, v in ((0.0, 1.0), (0.22 * per, 0.7)):
            th = impact(0.25, 70, 40, 18, 1.0) * v; i = int((b * per + off) * SR); j = min(len(x), i + len(th)); x[i:j] += th[:j - i]
    return _norm(x)
def shockwave(d=1.0, seed=19):
    """ground ring / ripple: thump + airy sweep down"""
    i = impact(0.6, 70, 35, seed, 0.8); w = sweep_noise(d, 2500, 200, 1.0, seed); w = w / np.abs(w).max() * np.exp(-_t(d) * 3)
    x = 0.6 * w; x[:len(i)] += i; return _norm(_att(x))
