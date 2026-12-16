"""HOME, SWEET HOME - an original PS1 SPU-style arrangement for punch_true_ending (Insert Disc 2, 16 Dec 2026).

Melody + harmony: "Home! Sweet Home!", Henry Rowley Bishop (1823), public domain. Notes taken from the public-domain Mutopia edition
(Mutopia-2014/09/07-435, typeset by Stan Sanderson, placed in the public domain); F major, 4/4. Nothing is sampled: every sound below
is synthesised from scratch here (music box, celesta, soft upright piano, airy pan flute, warm synth strings, FM bells, the boot swell).
v2 (16 Dec 2026, Enes: 'background static'): every instrument is rendered directly at 44,100 Hz float32 - no decimation, no
resampling, no quantisation, no dither; the PS1 warmth comes only from a smooth 2nd-order Butterworth low-pass (4,800 Hz) per bus and
the synthetic hall. Noise only exists band-limited inside note attacks / breath (no broadband hiss). Notes, chords, tempo maps and the
per-note humanisation (micro-timing + velocity, recorded from v1 in audio/home_sweet_home_v1_timing.json) are exactly v1's.

Arc (film seconds, fixed by the brief):
  act 1  11.0-50   lone music box (verse A, bars 1-8) over the rain; a little celesta arpeggio for the firefly
  act 2  50-115    soft upright piano arpeggios + airy pan flute melody (bars 9-24: B, B', chorus, B'')
  act 3  115-165   verse A again, slower; strings, then flute peel away, piano alone, slow chords, 4 lone music-box notes
                   (C Bb G F - the "home, home, sweet home" motif) -> 1.8 s of quiet before 165
  act 4  165-182   (lid click / spin-up are SFX in the film mix) warm boot swell -> major chord chime in G (the key lifts a tone) + shimmer
  act 5  182-235   G major: strings + flute + piano + bells; bars 9-12, chorus 17-20, 21-24 (music box doubles the last phrase);
                   the final chord rings out and fades naturally under the birdsong
    python audio/home_sweet_home_ps1.py [out.wav]     (default out/pte_music.wav, 44.1 kHz stereo)"""
import os, sys, math
import numpy as np
from scipy import signal
import soundfile as sf

SR = 44100; OUT_SR = 44100; DUR = 235.0; LP_HZ = 4800.0
RNG = np.random.default_rng(1823)                                    # phases / noise inside the instruments only
V1_TIMING = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'home_sweet_home_v1_timing.json')
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12.0)

# ======================= the tune (F major), (midi or None, beats) =======================
PICK = [(65, .75), (67, .25)]
BARS = {1: [(69, 1.5), (70, .5), (70, 1.5), (72, .5)], 2: [(72, 1.5), (69, .5), (69, 1), (72, 1)], 3: [(70, 1.5), (69, .5), (70, 1), (67, 1)],
        4: [(69, 3), (65, .75), (67, .25)], 5: [(69, 1.5), (70, .5), (70, 1.5), (72, .5)], 6: [(72, 2), (69, 1), (72, 1)],
        7: [(70, 1.5), (69, .5), (70, 1), (67, 1)], 8: [(65, 2), (None, 1), (72, .5), (72, .5)], 9: [(77, 1.5), (76, .5), (74, 1.5), (72, .5)],
        10: [(72, 2), (69, 1), (72, 1)], 11: [(70, 1.5), (69, .5), (70, 1), (67, 1)], 12: [(69, 3), (72, .5), (72, .5)],
        13: [(77, 1.5), (76, .5), (74, 1.5), (72, .5)], 14: [(72, 2), (69, 1), (72, 1)], 15: [(72, 1), (70, 2), (67, 1)], 16: [(65, 3), (None, 1)],
        17: [(72, 4)], 18: [(70, 2), (67, 2)], 19: [(65, 1), (None, 1), (67, 1), (None, 1)], 20: [(69, 2), (None, 1), (72, 1)],
        21: [(77, 1.5), (76, .5), (74, 1.5), (72, .5)], 22: [(72, 2), (69, 1), (72, 1)], 23: [(70, 1.5), (69, .5), (70, 1), (67, 1)], 24: [(65, 3)]}
F, C7, BB, GM = (53, 57, 60), (48, 52, 55, 58), (46, 50, 53), (43, 46, 50)
FC = (48, 53, 57)
CHORDS = {1: [F, F, C7, C7], 2: [F] * 4, 3: [C7] * 4, 4: [F] * 4, 5: [F, F, C7, C7], 6: [F] * 4, 7: [C7] * 4, 8: [F] * 4,
          9: [F, F, BB, BB], 10: [F] * 4, 11: [C7] * 4, 12: [F] * 4, 13: [F, F, BB, BB], 14: [F] * 4, 15: [C7] * 4, 16: [F] * 4,
          17: [F] * 4, 18: [GM] * 4, 19: [FC, FC, C7, C7], 20: [F] * 4, 21: [F, F, BB, BB], 22: [F] * 4, 23: [C7] * 4, 24: [F] * 4}
def notes_of(bars, pickup=None, tail_bar=None, tail_beats=None):
    """-> list of (beat, midi|None, beats, bar) and the chord per beat"""
    out = []; b = 0.0; chords = []
    if pickup:
        for m, d in pickup: out.append((b, m, d, 0)); b += d
        chords.append((0.0, F))
    for bar in bars:
        seq = BARS[bar]
        if bar == tail_bar and tail_beats is not None:
            acc = 0; s2 = []
            for m, d in seq:
                if acc >= tail_beats: break
                s2.append((m, min(d, tail_beats - acc))); acc += d
            seq = s2
        for k, ch in enumerate(CHORDS[bar]): chords.append((b + k, ch))
        for m, d in seq: out.append((b, m, d, bar)); b += d
    return out, chords, b
def time_map(nbeats, ta, tb, phrase=4 * 4, pick=1.0, rit_end=0.22, wob=0.025, seed=0):
    """beat -> seconds: phrase-end ritardandos, a gentle push mid-phrase, a final rit; scaled to fit [ta, tb] exactly"""
    r = np.random.default_rng(seed); nb = int(math.ceil(nbeats * 8)) + 1; db = nbeats / (nb - 1)
    bs = np.linspace(0, nbeats, nb); w = np.ones(nb)
    for i, bb in enumerate(bs):
        x = (bb - pick) % phrase
        if x > phrase - 1.6: w[i] += 0.14 * ((x - (phrase - 1.6)) / 1.6)
        w[i] += -0.03 * math.sin(math.pi * x / phrase)
        if bb > nbeats - 3.0: w[i] += rit_end * ((bb - (nbeats - 3.0)) / 3.0) ** 1.5
    w += np.convolve(r.normal(0, wob, nb), np.ones(9) / 9, 'same')
    c = np.concatenate([[0.0], np.cumsum((w[:-1] + w[1:]) / 2 * db)]); c = ta + (tb - ta) * c / c[-1]
    return lambda b: float(np.interp(b, bs, c))

# ======================= instruments (mono, SR = 44,100, float) =======================
def band(x, lo, hi, order=2):
    sos = signal.butter(order, [max(20.0, lo) / (SR / 2), min(SR / 2 - 200, hi) / (SR / 2)], 'band', output='sos'); return signal.sosfilt(sos, x)
def env_adsr(n, a, d, s, r, hold):
    t = np.arange(n) / SR; e = np.ones(n)
    e = np.where(t < a, t / max(a, 1e-4), e)
    dd = (t >= a) & (t < a + d); e[dd] = 1 - (1 - s) * (t[dd] - a) / max(d, 1e-4)
    e[(t >= a + d)] = s
    rr = t >= hold; e[rr] = e[rr] * np.exp(-(t[rr] - hold) / max(r, 1e-3) * 3.0)
    return e
def music_box(f, vel=0.8, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.4), (2.0, 0.38, 2.4), (3.01, 0.1, 3.6), (4.17, 0.16, 5.5), (5.43, 0.07, 8.0), (6.79, 0.04, 11.0)):
        if f * ratio > SR / 2 - 500: continue
        x += amp * np.sin(2 * np.pi * f * ratio * t + RNG.uniform(0, 6)) * np.exp(-t * dec)
    click = band(RNG.normal(0, 1, n), 900, 3200) * np.exp(-t * 700) * 0.12; x += click          # soft tine 'tick', band-limited
    return x * vel * np.minimum(1, t / 0.0015)
def celesta(f, vel=0.7, dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.9), (2.0, 0.22, 3.2), (4.0, 0.06, 6.0), (2.76, 0.05, 7.0)):
        if f * ratio > SR / 2 - 500: continue
        x += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * dec)
    return x * vel * np.minimum(1, t / 0.003)
def piano(f, vel=0.6, dur=1.0, rel=0.9):
    n = int((dur + rel * 1.6) * SR); t = np.arange(n) / SR; x = np.zeros(n); B = 0.00025
    bright = 0.6 + 0.8 * vel; fk = (f / 262.0) ** 0.45
    for k in range(1, 13):
        fk_ = f * k * math.sqrt(1 + B * k * k)
        if fk_ > SR / 2 - 800: break
        amp = (1.0 / k ** (1.9 - 0.7 * bright)) * (0.92 if k % 7 == 0 else 1.0)
        dec = (0.55 + 0.38 * k) * fk
        for det in (-0.0007, 0.0007):
            x += 0.5 * amp * np.sin(2 * np.pi * fk_ * (1 + det) * t + RNG.uniform(0, 6)) * np.exp(-t * dec)
    x += signal.lfilter([0.08], [1, -0.92], RNG.normal(0, 1, n)) * np.exp(-t * 120) * 0.6 * vel     # felt hammer thump
    off = t >= dur; x[off] *= np.exp(-(t[off] - dur) / rel * 3.0)
    return x * vel * np.minimum(1, t / 0.004)
def flute(f, vel=0.6, dur=1.0, vib=1.0):
    n = int((dur + 0.35) * SR); t = np.arange(n) / SR
    scoop = 1 - 0.012 * np.exp(-t / 0.05); vd = vib * 0.004 * np.clip((t - 0.35) / 0.5, 0, 1) * (dur > 0.6)
    fr = f * scoop * (1 + vd * np.sin(2 * np.pi * 5.1 * t + RNG.uniform(0, 6))); ph = 2 * np.pi * np.cumsum(fr) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph + 0.3) + 0.07 * np.sin(3 * ph + 1.1)
    nz = RNG.normal(0, 1, n); breath = band(nz, f * 0.8, f * 3.2)                       # breath stays round the tone (no broadband hiss)
    hiss = 0.0
    chiff = band(nz, f * 1.5, f * 4.0) * np.exp(-t * 60) * 0.12
    e = env_adsr(n, 0.07, 0.15, 0.85, 0.16, dur) * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * t))
    return (tone + breath * 0.1 + hiss + chiff) * e * vel
def saw_band(ph):
    return 2 * (ph % 1.0) - 1
def strings(notes, dur, vel=0.5, att=0.7, rel=1.4):
    n = int((dur + rel * 1.5) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.004, 0.0, 0.0045):
            x += saw_band(f * (1 + det) * t + RNG.uniform(0, 1)) * (1 + 0.003 * np.sin(2 * np.pi * 4.6 * t + RNG.uniform(0, 6)))
    b, a = signal.butter(2, 2200 / (SR / 2)); x = signal.lfilter(b, a, x) / (3 * len(notes))
    return x * env_adsr(n, att, 0.4, 0.85, rel, dur) * vel
def pad(notes, dur, vel=0.4, att=1.2, rel=1.6):
    n = int((dur + rel * 1.5) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.003, 0.003): ph = (f * (1 + det) * t) % 1; x += 4 * np.abs(ph - 0.5) - 1
    b, a = signal.butter(2, 1500 / (SR / 2)); x = signal.lfilter(b, a, x) / (2 * len(notes))
    return x * env_adsr(n, att, 0.5, 0.9, rel, dur) * vel
def bell(f, vel=0.4, dur=3.0, ratio=3.5, idx=2.2):
    n = int(dur * SR); t = np.arange(n) / SR; I = idx * np.exp(-t * 2.2)
    x = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t * 1.5)
    x += 0.3 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 3.0)
    return x * vel * np.minimum(1, t / 0.002)

# ======================= arrangement =======================
import json
class Bus:
    """note events are placed with v1's recorded humanisation (same order, checked), so timing + velocity match v1 exactly"""
    def __init__(self):
        self.x = {k: np.zeros(int(DUR * SR) + SR * 4) for k in ('box', 'pno', 'flt', 'str', 'bel', 'fx')}
        self.log = json.load(open(V1_TIMING)); self.i = 0
    def add(self, k, t0, y, g=1.0, jitter=0.010):
        k1, t_in, t1, gm = self.log[self.i]; self.i += 1
        assert k1 == k and abs(t_in - t0) < 1e-4, f'event {self.i} differs from v1: {k1} {t_in} vs {k} {t0}'
        i = max(0, int(t1 * SR)); b = self.x[k]; j = min(len(b), i + len(y)); b[i:j] += y[:j - i] * g * gm
B = Bus()
def melody(seq, tm, inst, k, trans=0, g=1.0, octave=0, vel=0.7, legato=1.0, accent=None):
    for i, (b, m, d, bar) in enumerate(seq):
        if m is None: continue
        t0 = tm(b); t1 = tm(b + d); dur = (t1 - t0) * legato; f = mtof(m + trans + 12 * octave)
        v = vel * (1.08 if (accent and accent(b, bar)) else 1.0) * (0.95 + 0.1 * (m - 65) / 12)
        if inst == 'box': y = music_box(f, v, max(2.0, dur + 1.6))
        elif inst == 'cel': y = celesta(f, v)
        elif inst == 'pno': y = piano(f, v, dur)
        elif inst == 'flt': y = flute(f, v, dur)
        elif inst == 'bel': y = bell(f, v)
        B.add(k, t0, y, g)
def arpeggios(chords, tm, nbeats, trans=0, g=1.0, vel=0.45, pattern=(0, 1, 2, 1), sub=2, start=0.0, stop=None, bass=True, low=-12):
    """piano left hand: a root on the beat + broken chord eighths (like the Mutopia accompaniment)"""
    stop = nbeats if stop is None else stop
    for b0, ch in chords:
        if b0 < start or b0 >= stop: continue
        notes = sorted(ch); root = notes[0] + low
        for s in range(sub):
            b = b0 + s / sub
            if b >= stop: break
            idx = pattern[(int(round(b * sub))) % len(pattern)]; m = notes[idx % len(notes)] + (12 if idx >= len(notes) else 0)
            t0 = tm(b); d = tm(b + 1.0 / sub) - t0
            B.add('pno', t0, piano(mtof(m + trans), vel * (0.85 + 0.15 * (s == 0)), d * 1.6), g)
        if bass and abs(b0 - round(b0)) < 1e-6 and int(round(b0)) % 2 == 0:
            B.add('pno', tm(b0), piano(mtof(root + trans), vel * 1.05, tm(b0 + 2) - tm(b0)), g * 0.9)
def chord_pads(chords, tm, nbeats, trans=0, inst='str', g=1.0, vel=0.5, start=0.0, stop=None, att=0.7, octave=12):
    stop = nbeats if stop is None else stop; prev = None; seg = []
    for b0, ch in chords:
        if b0 < start or b0 >= stop or abs(b0 - round(b0)) > 1e-6: continue
        if ch != prev: seg.append([b0, ch, b0 + 1]); prev = ch
        else: seg[-1][2] = b0 + 1
    for b0, ch, b1 in seg:
        t0, t1 = tm(b0), tm(min(b1, stop)); notes = [m + trans + octave for m in ch]
        y = strings(notes, t1 - t0, vel, att) if inst == 'str' else pad(notes, t1 - t0, vel, att)
        B.add('str', t0 - 0.05, y, g, jitter=0.0)

def act1():
    seq, ch, nb = notes_of(range(1, 9), pickup=PICK, tail_bar=8, tail_beats=2)
    tm = time_map(nb, 11.0, 11.0 + 31.0, seed=1)
    melody(seq, tm, 'box', 'box', octave=1, vel=0.62, g=0.9)
    for b0, c in ch:                                                     # a lone low music-box root on each bar's downbeat
        if abs((b0 - 1) % 4) < 1e-6 and b0 < nb - 0.5: B.add('box', tm(b0), music_box(mtof(sorted(c)[0] + 12), 0.28, 2.6), 0.8)
    t_end = tm(nb - 2.0)
    B.add('box', t_end + 0.02, music_box(mtof(60 + 12), 0.22, 3.0), 0.8); B.add('box', t_end + 0.04, music_box(mtof(57 + 12), 0.2, 3.0), 0.8)
    for k, m in enumerate((77, 81, 84, 89)): B.add('box', 43.7 + 0.32 * k, celesta(mtof(m), 0.42), 0.9)      # the firefly lands (~44 s)
    for k, m in enumerate((84, 81)): B.add('box', 46.4 + 0.7 * k, celesta(mtof(m), 0.25), 0.9)
    B.add('str', 46.2, pad([65, 69, 72], 4.4, 0.2, 2.2), 1.0, jitter=0)
def act2():
    for k, m in enumerate((41, 48, 53, 57, 60, 57, 53, 48)):              # one bar of soft F arpeggio: the piano enters
        B.add('pno', 50.0 + 0.47 * k, piano(mtof(m), 0.42 + 0.05 * (k == 0), 0.9), 1.0, jitter=0.012)
    seq, ch, nb = notes_of(range(9, 25), pickup=[(72, .5), (72, .5)])
    tm = time_map(nb, 53.75, 113.4, seed=2)
    melody(seq, tm, 'flt', 'flt', vel=0.55, g=1.0, legato=0.96)
    arpeggios(ch, tm, nb, vel=0.38, g=0.95)
    chord_pads(ch, tm, nb, inst='pad', vel=0.18, start=33, stop=nb, att=2.0)   # a whisper of warmth under the chorus
def act3():
    seq, ch, nb = notes_of(range(1, 9), pickup=PICK, tail_bar=8, tail_beats=2)
    tm = time_map(nb, 115.6, 115.6 + 33.6, rit_end=0.35, seed=3)
    s_flute = [n for n in seq if n[0] < 1 + 16]; s_pno = [n for n in seq if n[0] >= 1 + 16]
    melody(s_flute, tm, 'flt', 'flt', vel=0.45, g=0.85, legato=0.95)
    melody(s_pno, tm, 'pno', 'pno', octave=0, vel=0.42, g=1.0)
    arpeggios(ch, tm, nb, vel=0.3, g=0.85, sub=1, pattern=(0, 1, 2, 1), stop=nb - 2)
    chord_pads(ch, tm, nb, inst='str', vel=0.26, stop=9, att=1.2)          # strings leave after bar 2
    # slow, tender chords, then four lone music-box notes, then quiet
    for t0, notes, v in ((149.6, (46, 53, 58, 62), 0.34), (152.0, (45, 53, 57, 60), 0.3), (154.4, (43, 50, 53, 58), 0.27), (156.7, (48, 53, 55, 58), 0.24)):
        for k, m in enumerate(notes): B.add('pno', t0 + 0.05 * k, piano(mtof(m), v * (1.0 if k else 1.1), 2.1, rel=1.2), 0.95, jitter=0.006)
    for t0, m in ((157.9, 84), (159.2, 82), (160.4, 79), (161.75, 77)): B.add('box', t0, music_box(mtof(m), 0.42, 2.6 if m != 77 else 3.2), 0.9, jitter=0.0)
def act4():
    # the boot swell: a low warm drone that rises with a filtered-noise sweep, then a big G major chime + shimmer that grows into the bloom
    t0, t1 = 169.8, 173.0; n = int((t1 - t0) * SR); t = np.arange(n) / SR; u = t / (t1 - t0)
    drone = sum(np.sin(2 * np.pi * mtof(m) * t) for m in (31, 38, 43)) / 3 * u ** 1.6
    nz = RNG.normal(0, 1, n); sweep = np.zeros(n); seg = 2048; zi = None
    for i in range(0, n, seg):                                          # a filtered-noise riser (state carried across blocks: no block clicks)
        fc = 200 * (12 ** u[i]); sos = signal.butter(2, [max(20, fc * 0.7) / (SR / 2), min(SR / 2 - 100, fc * 1.4) / (SR / 2)], 'band', output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        sweep[i:i + seg], zi = signal.sosfilt(sos, nz[i:i + seg], zi=zi)
    B.add('fx', t0, drone * 0.5 + sweep * u ** 2 * 0.35, 1.0, jitter=0)
    for k, m in enumerate((43, 50, 55, 59, 62, 67, 71, 74)):                # the chime (G major), bright bell partials
        B.add('bel', 173.0 + 0.012 * k, bell(mtof(m), 0.32 if m < 60 else 0.24, 5.0, ratio=2.0, idx=1.2), 1.0, jitter=0)
        B.add('str', 173.0, pad([m], 8.0, 0.12, 0.05, 3.0), 1.0, jitter=0)
    for k, m in enumerate((79, 83, 86, 91)): B.add('bel', 174.1 + 0.16 * k, bell(mtof(m), 0.2, 3.0), 1.0, jitter=0)   # TRUE ENDING UNLOCKED sparkle
    B.add('str', 175.5, strings([55, 59, 62, 66, 69], 7.2, 0.32, 3.5, 2.5), 1.0, jitter=0)                         # G maj9 rising warmth
    for k in range(18):                                                   # shimmering harmonics, thicker towards the bloom
        tt = 176.0 + k * 0.32; m = (74, 79, 83, 86, 91, 95)[k % 6]; B.add('bel', tt, celesta(mtof(m), 0.08 + 0.012 * k), 1.0, jitter=0.02)
def act5():
    TR5 = 2                                                                # the key lifts F -> G
    seq_a, ch_a, nb_a = notes_of([9, 10, 11, 12], pickup=[(72, .5), (72, .5)])
    seq_b, ch_b, nb_b = notes_of([17, 18, 19, 20, 21, 22, 23, 24])
    seq = seq_a + [(b + nb_a, m, d, bar) for b, m, d, bar in seq_b]; ch = ch_a + [(b + nb_a, c) for b, c in ch_b]; nb = nb_a + nb_b
    tm = time_map(nb, 185.4, 185.4 + 44.0, rit_end=0.5, seed=5)
    # intro out of the bloom: strings G chord + a rising piano arpeggio + bells
    B.add('str', 181.6, strings([43 + 12, 50 + 12, 55 + 12, 59 + 12], 4.2, 0.36, 1.6), 1.0, jitter=0)
    for k, m in enumerate((43, 50, 55, 59, 62, 67, 71, 74)): B.add('pno', 182.2 + 0.4 * k, piano(mtof(m), 0.36, 1.2), 1.0)
    B.add('bel', 182.0, bell(mtof(79), 0.22), 1.0); B.add('bel', 184.2, bell(mtof(83), 0.18), 1.0)
    melody(seq, tm, 'flt', 'flt', trans=TR5, vel=0.6, g=1.05, legato=0.97)
    late = [n for n in seq if n[0] >= nb_a + 16]                            # the music box from act 1 comes back for the last phrase
    melody(late, tm, 'box', 'box', trans=TR5, octave=1, vel=0.32, g=0.8)
    arpeggios(ch, tm, nb - 3, trans=TR5, vel=0.36, g=0.9)
    chord_pads(ch, tm, nb - 3, trans=TR5, inst='str', vel=0.5, att=0.9)
    for b0, c in ch:                                                       # bells on each phrase start + every bar downbeat, soft
        if abs(b0 - round(b0)) < 1e-6 and (int(round(b0)) - 1) % 4 == 0 and b0 < nb - 3: B.add('bel', tm(b0), bell(mtof(sorted(c)[-1] + 24 + TR5), 0.12), 1.0)
    # the final chord: G major, everything, ringing out to the fade
    tf = tm(nb - 3)
    B.add('str', tf, strings([43 + 12, 50 + 12, 55 + 12, 59 + 12, 62 + 12], 7.4, 1.1, 0.8, 3.0), 1.0, jitter=0)
    B.add('str', tf + 0.3, pad([55, 59, 62, 67], 7.0, 0.5, 1.5, 3.0), 1.0, jitter=0)
    for k, m in enumerate((31, 43, 50, 55, 59, 62)): B.add('pno', tf + 0.02 * k, piano(mtof(m), 0.4, 5.0, rel=2.0), 1.0, jitter=0.004)
    for k, m in enumerate((79, 83, 86, 91, 95)): B.add('bel', tf + 0.9 + 0.22 * k, bell(mtof(m), 0.12, 4.0), 1.0)
    return tm(nb_a + 1), tm(nb_a + 17), tf
# ======================= mix, reverb, master =======================
def lowpass(x, fc, order=2): return signal.sosfilt(signal.butter(order, fc / (SR / 2), output='sos'), x)
def hall_ir(sr, rt60=2.7, length=3.4, pre=0.024, seed=7):
    r = np.random.default_rng(seed); n = int(length * sr); t = np.arange(n) / sr; irs = []
    for ch in range(2):
        nz = r.normal(0, 1, n); dec = np.exp(-t * 6.9 / rt60)
        lo = signal.lfilter(*signal.butter(1, 3500 / (sr / 2)), nz); hi = nz - lo
        ir = lo * dec + hi * np.exp(-t * 6.9 / (rt60 * 0.45))                # high frequencies die sooner (warm hall)
        ir = np.concatenate([np.zeros(int(pre * sr)), ir])
        for d, g in ((0.011, 0.5), (0.019, 0.35), (0.027, 0.28), (0.041, 0.2)):   # a few early reflections
            k = int((pre + d + 0.003 * ch) * sr); ir[k] += g * (1 if ch == 0 else -1)
        irs.append(ir / np.sqrt(np.sum(ir ** 2)))
    return irs
def render(path):
    act1(); act2(); act3(); act4(); marks = act5()
    pan = dict(box=0.15, pno=-0.12, flt=0.08, str=0.0, bel=0.2, fx=0.0)
    gain = dict(box=0.55, pno=0.5, flt=0.42, str=1.2, bel=0.3, fx=0.45)
    n = len(B.x['box']); L = np.zeros(n); R = np.zeros(n)
    for k, x in B.x.items():
        x = lowpass(x, LP_HZ) * gain[k]; p = pan[k]                    # the only 'retro' processing: a smooth 2nd-order Butterworth
        L += x * math.cos((p + 1) * math.pi / 4); R += x * math.sin((p + 1) * math.pi / 4)
    assert B.i == len(B.log), f'{len(B.log) - B.i} v1 note events not used'
    sr = OUT_SR
    irL, irR = hall_ir(sr)
    wl = signal.fftconvolve(L, irL)[:len(L)]; wr = signal.fftconvolve(R, irR)[:len(R)]
    wet = 0.34; L2 = L * (1 - wet * 0.5) + wl * wet; R2 = R * (1 - wet * 0.5) + wr * wet
    m = int(DUR * sr); L2, R2 = L2[:m], R2[:m]
    t = np.arange(m) / sr; fade = np.clip((DUR - t) / 5.5, 0, 1) ** 1.3 * np.clip(t / 0.05, 0, 1)
    L2 *= fade; R2 *= fade
    # hard quiet before act 4 (the 1.8 s of silence after the last music-box note): fade the tail out 162.9-163.3
    q = (t >= 163.2) & (t < 165.0); g = np.ones(m); g[(t >= 162.6) & (t < 163.2)] = np.linspace(1, 0, int(((t >= 162.6) & (t < 163.2)).sum())); g[q] = 0.0
    L2 *= g; R2 *= g
    pk = max(np.abs(L2).max(), np.abs(R2).max()); L2 /= pk / 0.89; R2 /= pk / 0.89
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sf.write(path, np.stack([L2, R2], 1).astype(np.float32), sr, subtype='FLOAT')
    print('music ->', path, f'{m / sr:.2f} s', 'act-5 marks (bar 9, chorus, final chord):', [round(x, 2) for x in marks])
    return path
if __name__ == '__main__':
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    render(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'pte_music.wav'))
