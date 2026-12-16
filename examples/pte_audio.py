"""PUNCH - TRUE ENDING: the film mix (Insert Disc 2, 16 Dec 2026). No voice, no TTS: music + ambience + small SFX + soft text blips.
music  = out/pte_music.wav (audio/home_sweet_home_ps1.py, 44.1 kHz -> 48 kHz), the lead
beds   = memory-card hum (boot) | rain: hiss, drops, roof patter, puddle plinks (act 1) | birds + breeze (act 2, 5) | evening breeze,
         leaves, crickets (act 3, out before the 1.8 s quiet) | stream babble (act 5)
fx     = shiver rustle, hand on wood, firefly twinkles, hop + landing, apple crunches, bark scrapes, branch creak, plush pats,
         soft macaque coo calls (Punch + friends; animal sounds, never words), footsteps in grass, PS1 lid click + disc spin-up, bloom swell
ui     = soft sine blips while the PS1 boxes type, the boot chime, loading ticks
Writes a 48 kHz stereo wav (unmastered, peak 0.9); the final master (-14 LUFS, two-pass) is done by tools/pte_final.py."""
import os, sys, math
import numpy as np
from scipy import signal
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
from dns_common import Mix, SR
import pte_act1 as A1, pte_act2 as A2, pte_act3 as A3, pte_act5 as A5
DUR = 235.0

def music():
    p = os.path.join(ROOT, 'out', 'pte_music.wav')
    if not os.path.exists(p):
        sys.path.insert(0, os.path.join(ROOT, 'audio')); import home_sweet_home_ps1 as H; H.render(p)
    x, sr = sf.read(p); x = signal.resample_poly(x, 160, 147, axis=0) if sr == 44100 else x
    n = int(DUR * SR) + 1; out = np.zeros((n, 2)); k = min(n, len(x)); out[:k] = x[:k]; return out
def bandf(x, lo, hi, order=2):
    """smooth Butterworth band-pass (v2: soft roll-off, no brick-wall FFT edges, no broadband noise left)"""
    return signal.sosfilt(signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band', output='sos'), x)
def lowf(x, fc, order=4): return signal.sosfilt(signal.butter(order, fc / (SR / 2), output='sos'), x)
def rms(x): return float(np.sqrt(np.mean(np.square(x))) + 1e-12)
WIND_DBFS = -28.0          # breeze level while it is up, in the final master (tools/pte_final.py prints 'wind (breeze) level')
WIND_CAL = 0.92            # trims the pre-master level so WIND_DBFS holds after peak-normalising + loudnorm
RAIN_DB = -10.0            # v2: the whole rain sits 10 dB under v1
def env(m, pts):
    """piecewise-linear gain envelope over the whole film: pts = [(t, g)]"""
    ts, gs = zip(*pts); return np.interp(m.t, ts, gs)
def coo(m, t0, f0=520, v=0.03, d=0.32, up=1.45, seed=0):
    """a soft macaque 'coo': a breathy tonal whistle that rises then falls a little"""
    tt = m.T(d); u = tt / d; f = f0 * (1 + (up - 1) * np.sin(np.pi * u * 0.8)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.sin(np.pi * u) ** 0.8
    x += m.bp(m.noise(d, seed), f0 * 0.8, f0 * 3) * 0.25 * np.sin(np.pi * u)
    m.put('fx', x, t0, v)
def bird(m, t0, v=0.012, seed=0):
    r = np.random.default_rng(seed); k = r.integers(2, 6); f0 = r.uniform(2600, 4600); t = t0
    for j in range(k):
        d = r.uniform(0.04, 0.11); tt = m.T(d); f = f0 * (1 + r.uniform(-0.25, 0.35) * tt / d) * (1 + 0.03 * np.sin(2 * np.pi * 60 * tt))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 1.5; m.put('bed', x, t, v * r.uniform(0.6, 1.0)); t += d + r.uniform(0.02, 0.08)
def cricket(m, t0, v=0.006, seed=0):
    r = np.random.default_rng(seed); f = r.uniform(4200, 5200); t = t0
    for j in range(r.integers(3, 6)):
        d = 0.018; tt = m.T(d); m.put('bed', np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / d), t, v); t += 0.045
def steps(m, a, b, rate, v=0.01, lo=200, hi=1800, seed=0):
    r = np.random.default_rng(seed); t = a
    while t < b:
        d = 0.06; tt = m.T(d); m.put('fx', m.bp(m.noise(d, seed + int(t * 100)), lo, hi) * np.exp(-tt * 45), t, v * r.uniform(0.7, 1.0)); t += 1.0 / rate * r.uniform(0.9, 1.1)
def twinkle(m, t0, v=0.02, seed=0):
    r = np.random.default_rng(seed)
    for j in range(4): m.tone(t0 + j * 0.06 + r.uniform(0, 0.02), int(r.integers(96, 104)), 0.5, v * (1 - 0.15 * j), 'sin', dec=7, buf='fx')
def build(path):
    m = Mix(DUR, seed=11); rng = np.random.default_rng(7); n = m.n; t = m.t
    # ---------------- boot ----------------
    hum = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 110 * t) * 0.25) * (1 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
    hum += bandf(np.random.default_rng(3).normal(0, 1, n), 300, 1200) * 0.5
    m.bed += hum * 0.028 * env(m, [(0, 0), (0.6, 1), (8.4, 1), (10.2, 0), (DUR, 0)])
    m.chime(0.35, 0.09)
    for k in range(0, 26, 2): m.tone(2.3 + k / 20, 86 if k % 4 else 88, 0.03, 0.016, 'sin', dec=40, buf='ui')
    for k in range(10): m.tick(3.7 + k * 0.19, 0.012, 2400)
    m.tone(5.6, 74, 0.9, 0.035, 'sin', dec=2.2, buf='ui'); m.tone(5.82, 69, 1.4, 0.03, 'sin', dec=1.6, buf='ui')
    # ---------------- act 1: rain ----------------
    re_ = env(m, [(0, 0), (8.6, 0), (10.5, 1), (24, 1), (25.5, 0.75), (38, 0.75), (40, 0.9), (48.6, 0.9), (51.2, 0), (DUR, 0)])
    old = m.lowpass_long(np.random.default_rng(21).normal(0, 1, n), 500, 7000) * 0.05 + m.lowpass_long(np.random.default_rng(22).normal(0, 1, n), 120, 700) * 0.04
    hiss = bandf(np.random.default_rng(21).normal(0, 1, n), 250, 1600)                 # v2: warm distant rain, 250-1600 Hz, soft roll-off
    hiss *= rms(old) / rms(hiss) * 10 ** (RAIN_DB / 20); del old
    m.bed += hiss * re_
    rk = 10 ** (RAIN_DB / 20)
    for k in range(int(42 * 40)):
        t0 = rng.uniform(8.6, 51.0); d = 0.012; tt = m.T(d)
        m.put('bed', bandf(m.noise(d, 100 + k), 600, 1600) * np.exp(-tt * 250), t0, 0.02 * rk * rng.uniform(0.3, 1.0) * float(np.interp(t0, t, re_)))
    for k in range(int(42 * 9)):                                              # patter on the shelter roof (wood)
        t0 = rng.uniform(8.6, 51.0); d = 0.03; tt = m.T(d)
        m.put('bed', bandf(m.noise(d, 900 + k), 300, 1400) * np.exp(-tt * 160), t0, 0.022 * rk * rng.uniform(0.4, 1.0) * float(np.interp(t0, t, re_)))
    for k in range(70):                                                       # puddle plinks
        t0 = rng.uniform(8.6, 51.0); m.tone(t0, int(rng.integers(79, 90)), 0.12, 0.008 * rk * float(np.interp(t0, t, re_)), 'sin', dec=30, buf='bed')
    m.nb(A1.T0 + A1.T_SHIVER, 0.55, 1200, 5000, 0.02, 31, 1.5)               # the shiver: a little fur rustle
    m.thud(A1.T0 + 19.6, 240, 0.035, 0.18, 32); m.tick(A1.T0 + 19.62, 0.012, 900)   # small hand on the cold wooden floor
    twinkle(m, A1.T0 + 27.6, 0.01, 1); twinkle(m, A1.T0 + 31.0, 0.008, 2); twinkle(m, A1.T0 + 34.0, 0.016, 3); twinkle(m, A1.T0 + 37.3, 0.01, 4)
    # ---------------- act 2: birds, breeze, small life ----------------
    day = env(m, [(0, 0), (48.6, 0), (51.2, 1), (101.5, 1), (103.0, 0.7), (113.5, 0.7), (116.0, 0), (180.8, 0), (183.6, 1), (231.0, 1), (DUR, 0)])
    wind = lowf(np.random.default_rng(41).normal(0, 1, n), 450); wind *= 10 ** (WIND_DBFS / 20) * WIND_CAL / rms(wind)   # v2: deep low-pass, very low
    wind *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t) ** 2)
    WIND = wind * day; m.bed += WIND
    for k in range(70):
        t0 = rng.uniform(49.5, 115.0); bird(m, t0, 0.03 * rng.uniform(0.5, 1.0), 200 + k)
    for k in range(85):
        t0 = rng.uniform(181.5, 233.5); bird(m, t0, 0.032 * rng.uniform(0.5, 1.0), 400 + k)
    T = A2.T0
    steps(m, T + 1.3, T + 6.2, 5.2, 0.008, seed=50); m.whoosh(T + 6.9, 0.3, 0.02, 51, 300, 2500); m.thud(T + 7.7, 180, 0.05, 0.25, 52)
    m.thud(T + 9.55, 140, 0.03, 0.2, 53); m.nb(T + 9.5, 0.2, 400, 2500, 0.01, 54)                  # the plush set down
    m.tick(T + 10.6, 0.012, 700); m.crunch(T + 12.0, 0.11, 55, 10); m.crunch(T + 17.0, 0.1, 56, 9)
    for k in range(9): m.crunch(T + 12.35 + k * 0.2, 0.025, 60 + k, 3)
    for k in range(6): m.crunch(T + 17.3 + k * 0.2, 0.022, 70 + k, 3)
    coo(m, T + 13.2, 560, 0.018, 0.25, 1.3, 1)
    for k in range(7): m.nb(T + 18.2 + k * 0.37, 0.12, 1500, 6000, 0.016, 80 + k, 2)           # claws on bark
    steps(m, T + 21.4, T + 24.4, 4.5, 0.006, 600, 3000, 81)
    m.creak(T + 18.0 + 9.9, 1.1, 0.03, 300, 82); m.nb(T + 18.0 + 9.9, 1.3, 1500, 7000, 0.02, 83)   # the wobble: branch creak + leaves
    coo(m, T + 18.0 + 10.0, 620, 0.02, 0.22, 1.6, 2); coo(m, T + 18.0 + 13.0, 540, 0.022, 0.3, 1.4, 3)   # a startled coo, then a happy one
    m.nb(T + 36.0 + 2.4, 0.25, 400, 2500, 0.01, 84); m.nb(T + 36.0 + 7.4, 0.3, 400, 2500, 0.012, 85)
    for k, dt in enumerate((4.0, 5.1, 6.3)): coo(m, T + 36.0 + dt, 600 + 40 * k, 0.02, 0.26, 1.5, 4 + k)
    coo(m, T + 36.0 + 9.0, 650, 0.022, 0.3, 1.5, 8)
    bees = (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 440 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t)) * 0.004
    m.bed += bees * env(m, [(0, 0), (101.5, 0), (103.5, 1), (113, 1), (115.5, 0), (DUR, 0)])
    # ---------------- act 3: evening ----------------
    eve = env(m, [(0, 0), (113.8, 0), (116.0, 1), (152.0, 1), (158.0, 0.5), (162.4, 0), (DUR, 0)])
    ew = lowf(np.random.default_rng(61).normal(0, 1, n), 450); ew *= 10 ** (WIND_DBFS / 20) * WIND_CAL / rms(ew) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t) ** 2)
    WIND = WIND + ew * eve; m.bed += ew * eve
    for k in range(40):
        t0 = rng.uniform(116, 160); d_ = rng.uniform(0.6, 1.4); tt = m.T(d_); m.put('bed', bandf(m.noise(d_, 600 + k), 500, 2000) * np.sin(np.pi * tt / d_) ** 2, t0, 0.016 * float(np.interp(t0, t, eve)))
    for k in range(150):
        t0 = rng.uniform(126, 161.5); g = float(np.interp(t0, t, eve)) * min(1.0, (t0 - 126) / 14)
        cricket(m, t0, 0.014 * g * rng.uniform(0.5, 1.0), 700 + k)
    T = A3.T0
    steps(m, T + 1.4, T + 12.5, 3.6, 0.007, 500, 3500, 90); steps(m, T + 16.3, T + 19.3, 3.6, 0.007, 500, 3500, 91)
    m.nb(T + 19.8, 0.6, 600, 3500, 0.01, 92); m.nb(T + 23.4, 1.2, 500, 3000, 0.01, 93)               # sitting down, lying down in the moss
    # ---------------- act 4: insert disc 2 ----------------
    m.tick(165.3, 0.07, 1500); m.tick(165.306, 0.05, 2600); m.thud(165.3, 120, 0.06, 0.18, 101)    # lid click
    a, b = 165.6, 168.8; d = b - a; tt = m.T(d); u = tt / d
    f = 70 + 150 * u ** 0.8; ph = np.cumsum(f) / SR % 1.0; motor = m.lowpass_long((2 * ph - 1), None, 900) * 0.6
    whine = np.sin(2 * np.pi * np.cumsum(1800 + 2200 * u ** 1.3) / SR) * 0.15
    m.put('fx', (motor + whine) * np.sin(np.pi * np.minimum(1, u * 1.4) / 2) * (1 - 0.6 * u ** 3), a, 0.05)
    d2 = 4.0; tt = m.T(d2); m.put('fx', np.sin(2 * np.pi * 220 * tt) * 0.3 * np.exp(-tt * 0.6) * np.minimum(1, tt / 0.3), b - 0.1, 0.02)
    twinkle(m, 166.5, 0.012, 9)
    d3 = 2.6; tt = m.T(d3); m.put('fx', bandf(m.noise(d3, 111), 300, 3000) * (tt / d3) ** 2.2, 178.6, 0.06)      # the bloom swell
    # ---------------- act 5: the meadow ----------------
    stream = bandf(np.random.default_rng(121).normal(0, 1, n), 300, 1400) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 3.1 * t + np.sin(2 * np.pi * 0.37 * t) * 4))) * 0.045
    m.bed += stream * env(m, [(0, 0), (181.5, 0), (184, 1), (230, 1), (DUR, 0)])
    T = A5.T0
    coo(m, T + 2.6, 520, 0.012, 0.3, 1.25, 20)                                                        # a small sleepy coo on waking
    for k, dt in enumerate((12.7, 13.4, 14.1)): coo(m, T + dt, 640 + 50 * k, 0.012, 0.28, 1.5, 21 + k)   # friends over the crest (far)
    coo(m, T + 13.6, 600, 0.024, 0.34, 1.6, 25)                                                        # Punch, lit up
    steps(m, T + 15.7, T + 18.9, 6.0, 0.01, 200, 1500, 120)
    for k in range(3): steps(m, T + 13.0 + 0.3 * k, T + 17.6 + 0.35 * k, 6.5, 0.006, 200, 1500, 130 + k)
    for k, dt in enumerate((17.8, 18.3, 18.8)): coo(m, T + dt, 660 + 40 * k, 0.02, 0.24, 1.55, 26 + k)
    for k in range(14): coo(m, T + 19.6 + k * 0.42 + 0.1 * math.sin(k), 700 + 60 * (k % 4), 0.014, 0.14, 1.7, 30 + k)   # giggly tumbling
    for k in range(8): m.nb(T + 19.5 + k * 0.7, 0.4, 600, 4000, 0.008, 150 + k)
    steps(m, T + 25.7, T + 30.2, 6.5, 0.01, 200, 1500, 160)
    coo(m, T + 32.0, 640, 0.026, 0.36, 1.6, 50)                                                        # the bright wave
    m.whoosh(T + 36.6, 0.45, 0.02, 161, 300, 3000); coo(m, T + 36.7, 720, 0.018, 0.22, 1.7, 51)
    for k in range(3): coo(m, T + 37.2 + 0.25 * k, 700 + 50 * k, 0.01, 0.2, 1.6, 52 + k)
    twinkle(m, T + 38.2, 0.008, 61); twinkle(m, T + 40.1, 0.007, 62)
    # ---------------- the text boxes ----------------
    for mod in (A1, A2, A3, A5):
        for bx in mod.POEMS:
            for k, tb in enumerate(bx.blips()): m.tone(tb, 84 + (2 if k % 4 == 0 else 0), 0.05, 0.012, 'sin', dec=30, buf='ui')
            m.tone(bx.t0 + 0.02, 79, 0.25, 0.012, 'sin', dec=12, buf='ui')
    # ---------------- stereo assembly ----------------
    mus = music(); L = mus[:n, 0] * 1.0; R = mus[:n, 1] * 1.0
    bedL = m.bed; bedR = np.roll(m.bed, 900) * 0.96
    L = L + bedL * 1.0 + m.fx * 2.5 + m.ui * 2.8; R = R + bedR * 1.0 + np.roll(m.fx, 120) * 2.5 + m.ui * 2.8
    fade = np.clip((DUR - t) / 2.5, 0, 1) ** 1.2 * np.clip(t / 0.03, 0, 1); L *= fade; R *= fade
    qg = np.clip((163.2 - t) / 0.25, 0, 1) + np.clip((t - 165.0) / 0.01, 0, 1); qg = np.clip(qg, 0, 1)   # the brief's 1.8 s of quiet (soft edges)
    L *= qg; R *= qg
    pk = max(np.abs(L).max(), np.abs(R).max()); g = 0.9 / pk
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sf.write(path, np.stack([L * g, R * g], 1).astype(np.float32), SR, subtype='PCM_24')
    for k, x in (('mus', mus[:n].mean(1)), ('bed', m.bed), ('fx', m.fx), ('ui', m.ui), ('wind', WIND)): sf.write(path.replace('.wav', f'_{k}.wav'), (x * g).astype(np.float32), SR)
    return path
if __name__ == '__main__':
    print(build(os.path.join(ROOT, 'out', 'pte.wav')))
