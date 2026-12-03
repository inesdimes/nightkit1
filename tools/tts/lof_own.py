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
    # 3 Dec (Enes: 'extra pops'): the phone's record / stop button clicks were still in the clip -> find short high-frequency bursts
    # in the first 0.15 s and the last 0.4 s and cut them off (with fades)
    def bursts(z):
        fr_ = int(0.003 * sr); m_ = len(z) // fr_; hp = np.diff(z, prepend=z[0]); e_ = np.sqrt((hp[:m_ * fr_].reshape(m_, fr_) ** 2).mean(1))
        med = np.convolve(e_, np.ones(15) / 15, 'same'); return np.where((e_ > 3.5 * med) & (e_ > 0.01))[0] * fr_
    b_ = bursts(y / max(1e-9, np.abs(y).max()) * 0.95); head = [x for x in b_ if x < 0.15 * sr]; tail = [x for x in b_ if x > len(y) - 0.4 * sr]
    if head: y = y[int(max(head) + 0.02 * sr):]
    for _ in range(3):                                                        # the stop-button click can come in a little cluster
        b_ = bursts(y / max(1e-9, np.abs(y).max()) * 0.95); tail = [x for x in b_ if x > len(y) - 0.4 * sr]
        if not tail: break
        y = y[:int(min(tail) - 0.03 * sr)]
    f = int(0.012 * sr); y = y.copy(); y[:f] *= np.linspace(0, 1, f); y[-4 * f:] *= np.linspace(1, 0, 4 * f)
    return y / np.abs(y).max() * 0.95, sr
def _spec(ys, N=2048):
    acc = None; cnt = 0; w = np.hanning(N)
    for y in ys:
        for i in range(0, len(y) - N, 512):
            fr = y[i:i + N]; e = np.sqrt((fr ** 2).mean())
            if e < 0.03 * np.abs(y).max(): continue
            P = np.abs(np.fft.rfft(fr * w)) ** 2 / (e ** 2 + 1e-12); acc = P if acc is None else acc + P; cnt += 1
    return acc / max(1, cnt)
_REF = []
def ref_spec():
    """average tone of the knight's CLONE lines (the voice everything else is in)"""
    if not _REF:
        ys = []
        for k in ('00', '01', '06', '08', '09', '11', '15'):
            y, sr = sf.read(os.path.join(OWN, k + '_all.wav')); ys.append(y if y.ndim == 1 else y.mean(1))
        _REF.append(_spec(ys))
    return _REF[0]
def match(y, sr, max_up=3.0, max_down=-8.0):
    """3 Dec (Enes: 'my takes sound different from the other voices'): EQ his phone takes to the clone's tone (fuller lows, less boxy
    300-600 Hz, brighter top; +8 dB at most so the phone codec's hiss is not pumped up), then a gentle compressor (screams vs lines)."""
    N = 2048; f = np.fft.rfftfreq(N, 1 / sr); g = 10 * np.log10(ref_spec() / _spec([y]))
    oct_ = np.log2(np.maximum(f, 20) / 1000.0); sm = np.array([g[np.abs(oct_ - o) < 1 / 6].mean() for o in oct_])     # 1/3-octave smoothing
    sm = np.clip(sm - np.median(sm[(f > 300) & (f < 3000)]), max_down, max_up); sm[f < 70] = max_down
    G = np.interp(np.fft.rfftfreq(len(y), 1 / sr), f, 10 ** (sm / 20))
    z = np.fft.irfft(np.fft.rfft(y) * G, len(y))
    # 3 Dec (Enes: 'extra pops in my takes'): the old 10 ms stepped gain clicked. Now a smooth per-sample envelope (5 ms attack,
    # 150 ms release) and a softer 2:1 ratio; highs only +3 dB (more pumped up the phone codec's crackle).
    a_att = np.exp(-1 / (0.005 * sr)); a_rel = np.exp(-1 / (0.150 * sr)); x = np.abs(z); env = np.empty_like(x); e = 0.0
    for i, v in enumerate(x):
        e = a_att * e + (1 - a_att) * v if v > e else a_rel * e + (1 - a_rel) * v; env[i] = e
    th = 0.4 * env.max(); gain = np.where(env > th, (th / np.maximum(env, 1e-9)) ** (1 - 1 / 2.0), 1.0)
    z = z * gain; return z / np.abs(z).max() * 0.95
def vc_or(key, y, sr):
    """Enes 3 Dec: his take re-voiced in the knight clone's timbre (tools/tts/lof_vc.py) where ChatterboxVC kept the words
    ('Noooo', the laugh); 'Worth it' and 'A secret area' came out garbled ('Walter it', 'too great, Zoriel') -> they stay his own (EQ-matched).
    Same length as his take, so the picture timing does not move."""
    f = os.path.join(OWN, f'vc_{key}.wav')
    if key not in ('04', '03laugh') or not os.path.exists(f): return None
    v, vsr = sf.read(f); v = v if v.ndim == 1 else v.mean(1)
    if vsr != sr: v = np.interp(np.linspace(0, len(v) - 1, int(len(v) * sr / vsr)), np.arange(len(v)), v)
    v = v[:len(y)] if len(v) >= len(y) else np.concatenate([v, np.zeros(len(y) - len(v))])
    k = int(0.03 * sr); v[-k:] *= np.linspace(1, 0, k); v[:int(0.008 * sr)] *= np.linspace(0, 1, int(0.008 * sr))
    return v / np.abs(v).max() * 0.95
def put(key, y, sr): sf.write(os.path.join(OWN, key + '_all.wav'), y, sr); print(key, round(len(y) / sr, 2), 's')
if "--post" not in sys.argv:
  for key, name in (('04', 'nooo.m4a'), ('10', 'worth it.m4a'), ('13', 'secret area.m4a')):
    y, sr = load(name); v = vc_or(key, y, sr); put(key, v if v is not None else match(y, sr), sr)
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
  h, _ = load('hahaha.m4a', csr); hv = vc_or('03laugh', h, csr); h = hv if hv is not None else match(h, csr)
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
