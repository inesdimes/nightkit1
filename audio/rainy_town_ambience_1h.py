"""rainy_town_ambience_1h - the 60-minute sleep soundscape for ps1_rainy_town_walk_1h (Insert Disc 2, 16 Dec 2026).

Fully procedural, no music, non-looping noise (every block draws fresh random numbers), 44.1 kHz stereo float32, mastered to
-18 LUFS integrated (two passes: render, measure with ffmpeg ebur128, scale). Anti-static lock: white noise is NEVER written out -
every noise source is coloured (pink / brown) and then filtered (2nd-order Butterworth band-pass 220-1450 Hz for the rain bed,
low-passes on everything else), and the master gets a final 2nd-order 5 kHz low-pass. The report prints the >6 kHz energy share.

Layers (all follow the walk: camera position from the episode script, the same loop / steps / zones):
  rain bed (pink -> BP 220-1450 Hz) + droplet impulses (sparse impulse train convolved with soft drop kernels), intensity per pass
  footsteps at the head-bob heel strikes (< 1200 Hz): wet cobble | hollow plank bridge | soft gravel / stepping stones | dry porch wood
  zone beds crossfaded by distance: fountain trickle (plaza), canal flow (bridge), muffled hearth crackle + indoor murmur (tavern
  door), night breeze < 400 Hz (hill overlook, and the 3 AM pass), canvas drumming near the market stalls, roof patter + eave drips
  under the porch (the walk is dry there: the open rain bed is muffled)
  fade in 3.0 s, fade out over the last 6.0 s (the breeze fades with the picture at 59:50-60:00)

    python audio/rainy_town_ambience_1h.py out/rtw_ambience.wav [--dur 3600] [--t0 0] [--check tavern]
    --check tavern   renders a 10 s excerpt around the tavern porch in pass 2 (hearth + murmur + porch roof) for the pre-check"""
import os, sys, math, argparse, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'examples'))
import numpy as np
from scipy import signal
import soundfile as sf

SR = 44100; BLK = 10.0
BREEZE_GAIN = float(os.environ.get('RTW_BREEZE', '0.14'))    # band-limited breeze bus (17 Dec: hill wind ~2 LU under the rain bed, K-weighted)
def bw(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')
SOS = dict(rain=bw('bandpass', (220, 1450)), rain_lo=bw('bandpass', (220, 1450)), drop=bw('lowpass', 2400), step=bw('lowpass', 1200),
           step_hp=bw('highpass', 60), fount=bw('bandpass', (300, 2200)), fount_lo=bw('bandpass', (90, 400)), stream=bw('bandpass', (140, 900)),
           crack=bw('lowpass', 2600), murmur=bw('bandpass', (180, 700)), indoor=bw('lowpass', 520), breeze=bw('bandpass', (80, 400)),
           canvas=bw('lowpass', 320), roof=bw('bandpass', (260, 1100)), master=bw('lowpass', 5000), muffle=bw('lowpass', 650),
           master_hp=bw('highpass', 35))
# 17 Dec: the first hour had brown noise with only a low-pass (breeze, rain_lo): almost all its energy sat < 35 Hz, which the
# K-weighted LUFS meter barely counts -> -18 LUFS on paper but a +7.6 dBFS sub-bass swell on the hill every 10 min.
# Every brown source is band-passed now, the master bus has a 35 Hz high-pass, and master() refuses a true peak > -1 dBTP.

def _kw_sos():
    """ITU-R BS.1770 K-weighting (shelf + RLB high-pass) for SR, RBJ biquads as in pyloudnorm"""
    def shelf(G, Q, fc):
        A = 10 ** (G / 40); w = 2 * math.pi * fc / SR; al = math.sin(w) / (2 * Q); c = math.cos(w); sA = math.sqrt(A)
        b = [A * ((A + 1) + (A - 1) * c + 2 * sA * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - 2 * sA * al)]
        a = [(A + 1) - (A - 1) * c + 2 * sA * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * sA * al]
        return np.array(b + a) / a[0]
    def hp(Q, fc):
        w = 2 * math.pi * fc / SR; al = math.sin(w) / (2 * Q); c = math.cos(w)
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
        return np.array(b + a) / a[0]
    return np.stack([shelf(4.0, 1 / math.sqrt(2), 1500.0), hp(0.5, 38.0)])
KW = _kw_sos()
def k_ms(x):
    """K-weighted mean square summed over channels (ungated; -0.691 + 10 log10 of it = LUFS)"""
    return float(sum(np.mean(signal.sosfilt(KW, x[:, ch].astype(np.float64)) ** 2) for ch in range(x.shape[1])))
PINK_B = [0.049922035, -0.095993537, 0.050612699, -0.004408786]; PINK_A = [1.0, -2.494956002, 2.017265875, -0.522189400]

class Src:
    """a coloured noise source with persistent filter states (stereo, decorrelated channels)"""
    def __init__(self, rng, colour, sos):
        self.r = rng; self.colour = colour; self.sos = sos
        self.zc = [None, None]; self.zf = [None, None]
    def block(self, n):
        out = np.zeros((n, 2), np.float32)
        for ch in range(2):
            w = self.r.standard_normal(n)
            if self.colour == 'pink':
                if self.zc[ch] is None: self.zc[ch] = signal.lfilter_zi(PINK_B, PINK_A) * 0
                x, self.zc[ch] = signal.lfilter(PINK_B, PINK_A, w, zi=self.zc[ch])
            else:                                                     # brown (leaky integrator)
                if self.zc[ch] is None: self.zc[ch] = np.zeros(1)
                x, self.zc[ch] = signal.lfilter([0.05], [1, -0.995], w, zi=self.zc[ch])
            if self.zf[ch] is None: self.zf[ch] = np.zeros((self.sos.shape[0], 2))
            y, self.zf[ch] = signal.sosfilt(self.sos, x, zi=self.zf[ch]); out[:, ch] = y
        return out

class Filt:
    """stateful stereo sosfilt for a bus"""
    def __init__(self, sos): self.sos = sos; self.z = [np.zeros((sos.shape[0], 2)), np.zeros((sos.shape[0], 2))]
    def __call__(self, x):
        y = np.empty_like(x)
        for ch in range(2): y[:, ch], self.z[ch] = signal.sosfilt(self.sos, x[:, ch], zi=self.z[ch])
        return y

def kernel_drop(f, dec, n=900, rng=None):
    t = np.arange(n) / SR; k = np.sin(2 * math.pi * f * t * (1 - 0.25 * t / (n / SR))) * np.exp(-t / dec) * (1 - np.exp(-t / 0.0007))
    return (k / np.abs(k).max()).astype(np.float32)

class Timeline:
    """camera-derived control signals for one loop at 100 Hz + the heel-strike times (from the episode's World)"""
    def __init__(self):
        import ps1_rainy_town_walk_1h as E
        from scenes.rainy_rpg_town import town as TOWN
        self.E = E; Wd = E.world(); self.Wd = Wd; r = Wd.route; a = Wd.anchors
        self.cr = 100; tt = np.arange(0, E.LOOP, 1.0 / self.cr); self.tt = tt
        P = np.zeros((len(tt), 3)); ns = np.zeros(len(tt)); zone = []
        for i, t in enumerate(tt):
            p, yaw, pitch, info = Wd.cam(t); P[i] = p; ns[i] = info['steps']; zone.append(info['zone'])
        self.P = P; self.zone = np.array(zone)
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        def near(c, r0, r1): d = np.hypot(x - c[0], z - c[2]); return np.clip((r1 - d) / (r1 - r0), 0, 1) ** 1.5
        self.w_fount = near(a['fountain'], 7.0, 34.0)
        cz = (TOWN.CANAL['z0'] + TOWN.CANAL['z1']) / 2
        dcan = np.where((x > TOWN.CANAL['x0'] - 4) & (x < TOWN.CANAL['x1']), np.abs(z - cz), 99.0)
        self.w_stream = np.clip((26.0 - dcan) / 20.0, 0, 1) ** 1.4
        self.w_tavern = near(a['tavern_door'], 5.0, 30.0)
        pr = a['porch']; inside = (x > pr['x0']) & (x < pr['x1']) & (z > pr['z0']) & (z < pr['z1'])
        self.w_porch = np.convolve(inside.astype(float), np.hanning(81) / np.hanning(81).sum(), 'same')
        self.w_hill = np.clip((P[:, 1] - 1.62 - 1.5) / 5.0, 0, 1) * (np.isin(self.zone, ['overlook', 'tower']))
        stalls = np.array([[1.6, 106.0], [19.6, 107.0], [37.0, 113.0]])
        self.w_canvas = np.clip(1 - np.min(np.hypot(x[:, None] - stalls[:, 0], z[:, None] - stalls[:, 1]), 1) / 16.0, 0, 1) * (self.zone == 'plaza')
        # heel strikes: where the step count crosses an integer
        k = np.floor(ns); idx = np.nonzero(np.diff(k) != 0)[0]
        self.steps = []
        for i in idx:
            f = (k[i + 1] - ns[i]) / max(1e-9, ns[i + 1] - ns[i]); t = tt[i] + f / self.cr
            px, pz = x[i], z[i]
            if float(TOWN.bridge_y(px, pz)) > 0.05: surf = 'plank'
            elif inside[i]: surf = 'porch'
            elif zone[i] in ('tower', 'overlook') or pz < 0.5: surf = 'gravel'
            else: surf = 'cobble'
            self.steps.append((t, surf, int(k[i + 1]) % 2))
    def ctrl(self, arr, T):
        return np.interp(np.mod(T, self.E.LOOP), self.tt, arr)

def footstep(surf, rng, side):
    """one soft step (< 1200 Hz after the bus low-pass), 0.35 s long"""
    n = int(0.35 * SR); t = np.arange(n) / SR; out = np.zeros(n)
    nz = signal.sosfilt(bw('bandpass', (250, 1100)), rng.standard_normal(n))
    if surf == 'cobble':
        out += 0.9 * np.sin(2 * math.pi * (105 + 10 * rng.random()) * t) * np.exp(-t / 0.035)
        out += 0.55 * nz * np.exp(-t / 0.022) + 0.25 * signal.sosfilt(bw('bandpass', (400, 1100)), rng.standard_normal(n)) * np.exp(-((t - 0.06) / 0.05) ** 2)   # wet scuff
    elif surf == 'plank':
        for f, a, d in ((165 + 8 * rng.random(), 1.0, 0.11), (318, 0.5, 0.07), (520, 0.22, 0.04)):
            out += a * np.sin(2 * math.pi * f * t) * np.exp(-t / d)
        out += 0.35 * nz * np.exp(-t / 0.015)
    elif surf == 'porch':
        for f, a, d in ((210 + 10 * rng.random(), 0.8, 0.06), (420, 0.35, 0.035)):
            out += a * np.sin(2 * math.pi * f * t) * np.exp(-t / d)
        out += 0.3 * nz * np.exp(-t / 0.012)
    else:                                                             # gravel / stepping stones: soft granular crunch
        g = np.zeros(n); m = rng.integers(25, 45)
        pos = (np.abs(rng.normal(0.045, 0.035, m)) * SR).astype(int); pos = pos[pos < n - 1]
        g[pos] = rng.uniform(0.3, 1.0, len(pos)) * rng.choice([-1, 1], len(pos))
        out += signal.sosfilt(bw('bandpass', (300, 1150)), g) * 2.2 + 0.4 * np.sin(2 * math.pi * 90 * t) * np.exp(-t / 0.03)
    out *= (1 - np.exp(-t / 0.002))
    out = out / (np.abs(out).max() + 1e-9)
    pan = 0.12 if side else -0.12
    return np.stack([out * (1 - pan), out * (1 + pan)], 1).astype(np.float32)

def render(path, dur=3600.0, t0=0.0, seed=20261216, quiet=False, stems=None):
    TL = Timeline(); E = TL.E
    rng = np.random.default_rng(seed)
    rain_src = Src(rng, 'pink', SOS['rain']); rain_lo = Src(rng, 'brown', SOS['rain_lo'])
    fount_src = Src(rng, 'pink', SOS['fount']); fount_lo = Src(rng, 'brown', SOS['fount_lo']); stream_src = Src(rng, 'brown', SOS['stream'])
    murmur_src = Src(rng, 'pink', SOS['murmur']); breeze_src = Src(rng, 'brown', SOS['breeze']); roof_src = Src(rng, 'pink', SOS['roof'])
    f_drop = Filt(SOS['drop']); f_step = Filt(SOS['step']); f_step_hp = Filt(SOS['step_hp']); f_crack = Filt(SOS['crack']); f_ind = Filt(SOS['indoor'])
    f_can = Filt(SOS['canvas']); f_mast = Filt(SOS['master']); f_mhp = Filt(SOS['master_hp']); f_muff = Filt(SOS['muffle'])
    DK = [kernel_drop(f, d) for f, d in ((900, 0.012), (1300, 0.009), (650, 0.016), (1700, 0.006))]
    CK = [kernel_drop(f, d, 1400) for f, d in ((140, 0.03), (190, 0.025))]
    # footstep events for the whole render
    st_ev = []
    for k in range(int(t0 // E.LOOP), int((t0 + dur) // E.LOOP) + 1):
        for (t, surf, side) in TL.steps:
            T = k * E.LOOP + t
            if t0 <= T < t0 + dur: st_ev.append((T, surf, side))
    sf_out = sf.SoundFile(path, 'w', SR, 2, 'FLOAT')
    n_blk = int(math.ceil(dur / BLK)); tail = np.zeros((int(0.5 * SR), 2), np.float32); t_start = time.time()
    for b in range(n_blk):
        Tb = t0 + b * BLK; n = int(round(min(BLK, t0 + dur - Tb) * SR)); T = Tb + np.arange(n) / SR
        # control signals (100 Hz -> audio rate)
        Tc = Tb + np.arange(0, n / SR + 0.02, 0.01)
        prm = [E.params(float(x)) for x in Tc]
        def C(key): return np.interp(T, Tc, np.array([p[key] for p in prm], float)).astype(np.float32)
        rain = C('rain'); hearth = C('hearth'); mist = C('canal_mist'); fade_breeze = 1 - np.clip((T - 3590.0) / 10.0, 0, 1)
        wp = np.interp(T, Tc, TL.ctrl(TL.w_porch, Tc)).astype(np.float32)
        wf = np.interp(T, Tc, TL.ctrl(TL.w_fount, Tc)).astype(np.float32); ws = np.interp(T, Tc, TL.ctrl(TL.w_stream, Tc)).astype(np.float32)
        wt = np.interp(T, Tc, TL.ctrl(TL.w_tavern, Tc)).astype(np.float32); wh = np.interp(T, Tc, TL.ctrl(TL.w_hill, Tc)).astype(np.float32)
        wc = np.interp(T, Tc, TL.ctrl(TL.w_canvas, Tc)).astype(np.float32)
        # slow organic swell of the rain (minutes) so the hour never feels static
        swell = (1 + 0.12 * np.sin(2 * math.pi * T / 97.0) + 0.07 * np.sin(2 * math.pi * T / 31.0 + 1.0)).astype(np.float32)
        # 17 Dec: sqrt curve - the passes differ by ~6.6 LU in the bed (was 17 LU), 'rain eases' still reads through the drop density
        ri = (0.30 + 0.70 * np.sqrt(np.clip(rain, 0, None))) * swell
        # --- rain bed (open air, muffled under the porch roof)
        bed = rain_src.block(n) * 1.0 + rain_lo.block(n) * 0.9
        bed = bed * ri[:, None]
        muff = f_muff(bed)
        bed = bed * (1 - 0.75 * wp[:, None]) + muff * (0.75 * wp[:, None])
        # --- droplets: sparse impulse trains convolved with soft drop kernels (near = louder, panned)
        drops = np.zeros((n, 2), np.float32)
        rate = 18 + 140 * rain                                              # drops per second
        for kk in DK:
            m = rng.random(n) < (rate / len(DK) / SR); idx = np.nonzero(m)[0]
            if len(idx) == 0: continue
            imp = np.zeros((n, 2), np.float32); amp = rng.uniform(0.05, 1.0, len(idx)) ** 2.2; pan = rng.uniform(-0.8, 0.8, len(idx))
            imp[idx, 0] = amp * (1 - pan) / 2; imp[idx, 1] = amp * (1 + pan) / 2
            for ch in range(2): drops[:, ch] += signal.fftconvolve(imp[:, ch], kk)[:n]
        drops = f_drop(drops) * 0.55 * (1 - 0.6 * wp[:, None])
        # --- porch roof patter + eave drips (only near / under the porch)
        roof = roof_src.block(n) * (0.4 + 0.6 * rain)[:, None] * 1.65 * wp[:, None]
        # --- canvas drumming near the stalls (soft low thumps)
        can = np.zeros((n, 2), np.float32)
        if wc.max() > 0.01:
            for kk in CK:
                m = rng.random(n) < ((4 + 30 * rain) * wc / len(CK) / SR); idx = np.nonzero(m)[0]
                imp = np.zeros(n, np.float32); imp[idx] = rng.uniform(0.2, 1.0, len(idx))
                y = signal.fftconvolve(imp, kk)[:n]; can[:, 0] += y * 0.9; can[:, 1] += y * 1.1
            can = f_can(can) * 0.8
        # --- fountain trickle (bubbly amplitude) + low gurgle
        fo = np.zeros((n, 2), np.float32)
        if wf.max() > 0.005:
            bub = signal.sosfilt(bw('lowpass', 18), rng.standard_normal(n)); bub = (0.55 + 2.2 * np.abs(bub)).astype(np.float32)
            fo = (fount_src.block(n) * bub[:, None] * 0.55 + fount_lo.block(n) * 1.4) * wf[:, None]
        else: fount_src.block(n); fount_lo.block(n)
        # --- canal flow
        sm_ = np.zeros((n, 2), np.float32)
        if ws.max() > 0.005:
            g = signal.sosfilt(bw('lowpass', 0.6), rng.standard_normal(n)); g = (1 + 0.25 * g / (np.abs(g).max() + 1e-9)).astype(np.float32)
            sm_ = stream_src.block(n) * 1.6 * g[:, None] * ws[:, None] * (1 + 0.3 * mist)[:, None]
        else: stream_src.block(n)
        # --- tavern: hearth crackle (sparse clicks, low-passed) + muffled murmur (syllable-rate envelope), through the wall
        tv = np.zeros((n, 2), np.float32)
        if wt.max() > 0.005:
            m = rng.random(n) < (9.0 / SR); idx = np.nonzero(m)[0]; imp = np.zeros((n, 2), np.float32)
            imp[idx, 0] = rng.uniform(0.1, 1.0, len(idx)) ** 2; imp[idx, 1] = imp[idx, 0] * rng.uniform(0.6, 1.0, len(idx))
            ck = kernel_drop(700, 0.004, 400)
            for ch in range(2): tv[:, ch] += signal.fftconvolve(imp[:, ch], ck)[:n] * 0.9
            tv = f_crack(tv)
            env = signal.sosfilt(bw('lowpass', 4.0), rng.standard_normal(n)); env = np.clip(env / (np.abs(env).max() + 1e-9), 0, 1).astype(np.float32)
            mur = murmur_src.block(n) * (0.25 + 1.2 * env)[:, None] * 0.9
            tv = f_ind(tv * 0.22 + mur) * (wt * (0.4 + 0.6 * hearth))[:, None] * 1.6     # crackle kept at its old level (clicks: crest ~30 dB), murmur +11 dB
        else: murmur_src.block(n)
        # --- night breeze on the hill (and the whole 3 AM pass), slow gusts, < 400 Hz
        gust = (0.6 + 0.4 * np.sin(2 * math.pi * T / 23.0) * np.sin(2 * math.pi * T / 7.3 + 0.7)).astype(np.float32)
        p6 = np.clip((T - 3000.0) / 60.0, 0, 1).astype(np.float32)
        wb = np.clip(wh + 0.35 * p6 + 0.12, 0, 1) * fade_breeze
        br = breeze_src.block(n) * 2.6 * (gust * wb)[:, None]
        # --- footsteps (this block)
        fs_ = np.zeros((n + int(0.4 * SR), 2), np.float32)
        for (Tst, surf, side) in st_ev:
            if Tb <= Tst < Tb + n / SR:
                i0 = int((Tst - Tb) * SR); fx = footstep(surf, rng, side) * (0.55 if surf in ('plank', 'porch') else 0.5) * rng.uniform(0.85, 1.05)
                fs_[i0:i0 + len(fx)] += fx[:len(fs_) - i0]
        fs_[:len(tail)] += tail; tail = fs_[n:n + len(tail)].copy(); fs_ = fs_[:n]
        fs_ = f_step(f_step_hp(fs_)) * 0.32
        # levels set 17 Dec from K-weighted stems (out of the first hour): features ~ bed level, tavern audible, no sub-bass
        parts = dict(bed=bed * 0.55, drops=drops * 0.31, roof=roof, canvas=can * 0.25, fountain=fo * 0.30, stream=sm_ * 0.29,
                     tavern=tv * 1.8, breeze=br * BREEZE_GAIN, steps=fs_ * 1.4)
        mix = sum(parts.values())
        mix = f_mhp(f_mast(mix))
        if stems is not None:
            stems.append(dict(T=Tb, mix=k_ms(mix), peak=float(np.abs(mix).max()), **{k: k_ms(v) for k, v in parts.items()},
                              **{'pk_' + k: float(np.abs(v).max()) for k, v in parts.items()}))
        # fades: 3 s in, 6 s out (global time)
        g = np.clip(T / 3.0, 0, 1) ** 2 * np.clip((3600.0 - T) / 6.0, 0, 1) ** 1.5
        mix *= g[:, None].astype(np.float32)
        sf_out.write(mix.astype(np.float32))
        if not quiet and b % 30 == 0: print(f'audio block {b}/{n_blk} ({time.time() - t_start:.0f} s)', flush=True)
    sf_out.close()
    return path

def measure(path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    import re
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr); LRA = re.findall(r'LRA:\s+(-?[\d.]+) LU', r.stderr)
    return float(I[-1]), float(TP[-1]) if TP else None, float(LRA[-1]) if LRA else None

def hf_share(path, seconds=120.0):
    """share of the energy above 6 kHz (and 10 kHz) in a few excerpts: the hiss / static check"""
    info = sf.info(path); out = []
    for s0 in np.linspace(0, max(0, info.duration - 30), 6):
        x, _ = sf.read(path, start=int(s0 * SR), frames=int(20 * SR)); x = x.mean(1)
        f, P = signal.welch(x, SR, nperseg=8192); tot = P.sum() + 1e-20
        out.append((round(float(s0)), float(P[f > 6000].sum() / tot), float(P[f > 10000].sum() / tot)))
    return out

def master(raw, out, target=-18.0):
    I, TP, LRA = measure(raw); gain = 10 ** ((target - I) / 20.0)
    x, sr = sf.read(raw, dtype='float32')
    x *= gain; pk = float(np.abs(x).max())
    # safety only: soft knee above -3 dBFS (never reaches 1.0); with sane levels it touches nothing - the count is reported
    knee = 10 ** (-3 / 20); room = 10 ** (-1.2 / 20) - knee; a = np.abs(x); over = a > knee; n_knee = int(over.sum())
    if n_knee: x[over] = np.sign(x[over]) * (knee + room * np.tanh((a[over] - knee) / room))
    sf.write(out, x, sr, subtype='FLOAT')
    I2, TP2, LRA2 = measure(out)
    rep = dict(raw_lufs=I, gain_db=20 * math.log10(gain), lufs=I2, true_peak_dbfs=TP2, lra=LRA2, sample_peak_before_knee=pk, knee_samples=n_knee)
    if TP2 is not None and TP2 > -1.0: raise SystemExit(f'master: true peak {TP2} dBTP > -1 dBTP - fix the levels, do not ship ({rep})')
    return rep

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--dur', type=float, default=3600.0); ap.add_argument('--t0', type=float, default=0.0)
    ap.add_argument('--check', default=None); a = ap.parse_args()
    if a.check == 'tavern':
        # pass 2 (steady rain, hearths up), the 10 s around the walk under the porch: loop seconds 375-385 -> global 975-985
        a.t0, a.dur = 975.0, 10.0
    raw = a.out.replace('.wav', '_raw.wav')
    render(raw, a.dur, a.t0)
    if a.dur >= 600:
        rep = master(raw, a.out); rep['hf'] = hf_share(a.out); os.remove(raw)
    else:
        # short checks: master with the gain the full hour would get (approx: measure the excerpt, report only)
        I, TP, LRA = measure(raw); x, sr = sf.read(raw, dtype='float32'); g = 10 ** ((-18.0 - I) / 20.0); sf.write(a.out, x * g, sr, subtype='FLOAT'); os.remove(raw)
        rep = dict(excerpt_lufs_before=I, lufs=-18.0, hf=hf_share(a.out))
    json.dump(rep, open(a.out.replace('.wav', '_report.json'), 'w'), indent=1); print(json.dumps(rep, indent=1))
