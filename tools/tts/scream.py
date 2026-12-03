"""Stretch the vowel of a short shouted take into a long scream ('No!' -> 'Nooooo!', 'Worth it!' -> 'Worth iiiiit!').
Chatterbox cannot read stretched letters (it says 'Whoa!' / 'Where's Dave?'), so the vowel is time-stretched with ffmpeg atempo
(WSOLA, pitch kept), with a slow swell + a small pitch rise at the end. Enes 3 Dec (Lost and Found).
  python tools/tts/scream.py in.wav out.wav --seg 0.12 0.80 --factor 3.2 [--rise 1.0]"""
import sys, subprocess, tempfile, os, argparse
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--seg', nargs=2, type=float, required=True)
ap.add_argument('--factor', type=float, default=3.0); ap.add_argument('--rise', type=float, default=1.0, help='semitones of pitch rise over the held vowel')
a = ap.parse_args()
y, sr = sf.read(a.src); y = y if y.ndim == 1 else y.mean(1)
i0, i1 = int(a.seg[0] * sr), int(a.seg[1] * sr)
head, mid, tail = y[:i0], y[i0:i1], y[i1:]
tmp = tempfile.mkdtemp(); fi = os.path.join(tmp, 'm.wav'); fo = os.path.join(tmp, 'o.wav'); sf.write(fi, mid, sr)
chain = []; f = 1.0 / a.factor
while f < 0.5: chain.append('atempo=0.5'); f /= 0.5
chain.append(f'atempo={f:.4f}')
if a.rise: chain.append(f'rubberband=pitch={2 ** (a.rise / 12):.4f}') if False else None
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fi, '-af', ','.join(c for c in chain if c), fo], check=True)
m, _ = sf.read(fo); m = m if m.ndim == 1 else m.mean(1)
n = len(m); u = np.linspace(0, 1, n)
if a.rise:                                            # pitch rise by resampling the last half (small, keeps it a voice)
    k = 2 ** (a.rise / 12); h = n // 2; part = m[h:]; idx = np.cumsum(np.linspace(1.0, k, len(part))); idx = idx[idx < len(part) - 1]
    m = np.concatenate([m[:h], np.interp(idx, np.arange(len(part)), part)]); n = len(m); u = np.linspace(0, 1, n)
m = m * (0.85 + 0.3 * np.sin(np.pi * np.clip(u * 1.2, 0, 1)) ** 0.6)
xf = int(0.015 * sr)                                  # short crossfades at both joins
def join(a_, b_):
    if len(a_) < xf or len(b_) < xf: return np.concatenate([a_, b_])
    w = np.linspace(0, 1, xf); return np.concatenate([a_[:-xf], a_[-xf:] * (1 - w) + b_[:xf] * w, b_[xf:]])
z = join(join(head, m), tail); z = z / max(1e-9, np.abs(z).max()) * 0.95
sf.write(a.dst, z, sr); print(a.dst, round(len(z) / sr, 2), 's')
