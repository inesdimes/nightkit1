"""Put Enes's own takes (vocal/scream-no-haha, 3 Dec 2026) into the Lost and Found voice in place of the clone:
  nooo.m4a -> 04, worth it.m4a -> 10, secret area.m4a -> 13 ("A secret area! I'm rich!"), hahaha.m4a -> the laugh at the end of 03
  (the clone's "Who's a shiny sword? You are!" + his laugh). Cleans like own_prep: high-pass 80 Hz, drops the record-button click,
  trims silence, levels to the clone lines. Then: python tools/tts/lof.py build own"""
import os, sys, subprocess, numpy as np, soundfile as sf
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, 'vocal', 'scream-no-haha'); OWN = os.path.join(REPO, 'tts', 'lof_own')
def load(name, sr=24000):
    tmp = os.path.join(OWN, '_tmp.wav')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(SRC, name), '-ac', '1', '-ar', str(sr), '-af', 'highpass=f=80', tmp], check=True)
    y, _ = sf.read(tmp); os.remove(tmp)
    fr = int(0.01 * sr); n = len(y) // fr; db = 20 * np.log10(np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
    i = 0
    while i < n and (db[i] > -70 and i < 12): i += 1                          # the record-button click in the first ~0.1 s
    while i < n and db[i] < -50: i += 1                                       # silence before the voice
    j = max(k for k in range(n) if db[k] > -52)
    y = y[max(0, (i - 4) * fr):min(len(y), (j + 12) * fr)].copy()
    f = int(0.01 * sr); y[:f] *= np.linspace(0, 1, f); y[-4 * f:] *= np.linspace(1, 0, 4 * f)
    return y / np.abs(y).max() * 0.95, sr
def put(key, y, sr): sf.write(os.path.join(OWN, key + '_all.wav'), y, sr); print(key, round(len(y) / sr, 2), 's')
if "--post" not in sys.argv:
  for key, name in (('04', 'nooo.m4a'), ('10', 'worth it.m4a'), ('13', 'secret area.m4a')):
    y, sr = load(name); put(key, y, sr)
if "--post" not in sys.argv:
  # 03: clone up to the end of "You are!" (Whisper 4.44 s in the clone take) + Enes's laugh
  c, csr = sf.read(os.path.join(OWN, '03_take3.wav')); c = c if c.ndim == 1 else c.mean(1)
  c = c[:int(4.40 * csr)]
  fr = int(0.01 * csr); n = len(c) // fr; db = 20 * np.log10(np.sqrt((c[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
  keep = []; i = 0                                                     # shorten the clone's long pauses (> 0.22 s -> 0.14 s) and its trailing silence
  while i < n:
      j = i
      if db[i] < -42:
          while j < n and db[j] < -42: j += 1
          L = j - i; keep += list(range(i, i + min(L, 14))) if j < n else list(range(i, i + min(L, 6))); i = j
      else: keep.append(i); i += 1
  c = np.concatenate([c[k * fr:(k + 1) * fr] for k in keep]); f = int(0.03 * csr); c[-f:] *= np.linspace(1, 0, f)
  h, _ = load('hahaha.m4a', csr)
  y = np.concatenate([c / np.abs(c).max() * 0.95, np.zeros(int(0.12 * csr)), h]); put('03', y, csr)
# --post (after `lof.py build own`): bh.tighten() cut the quiet dips inside his screams; put his cleaned takes back untouched
import sys, json
if '--post' in sys.argv:
    out = os.path.join(REPO, 'tts', 'lof'); J = json.load(open(os.path.join(out, 'script.json')))
    for key in ('03', '04', '10', '13'):
        y, sr = sf.read(os.path.join(OWN, key + '_all.wav')); sf.write(os.path.join(out, key + '.wav'), y / np.abs(y).max() * 0.95, sr)
        d = round(len(y) / sr, 2); old = J['dur'][key]; k = d / old if old else 1.0
        J['sent'][key] = [[round(a * k, 3), round(b * k, 3), tx] for a, b, tx in J['sent'][key]]; J['dur'][key] = d; print('post', key, old, '->', d)
    json.dump(J, open(os.path.join(out, 'script.json'), 'w'), indent=1)
