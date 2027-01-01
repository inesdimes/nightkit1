"""THE UNRENDERED VOID (10-part series, from 30 Dec 2026): the recurring synthetic voice cast + the build steps, shared by every episode.
  KNIGHT   = the series' synthetic knight (Kokoro am_puck reference -> ORIGINAL Chatterbox acting), same as npc_house_robbery
  BARNABY  = village shopkeeper: Kokoro am_eric reference pushed up -> fast, greedy, shrill, always annoyed (US English)
  VEX      = Lord Vex, the exhausted final boss: Kokoro am_onyx reference -> deep, bruised, gravel + a small low room (subtle reverb)
  MARROW   = the skeleton archer (from part 2): Kokoro am_adam reference -> dry, bitter; no chest (thin skull resonance) + quiet jaw-bone clicks on the syllables
No real person's voice. An episode module (tools/tts/ve01.py) only holds SLUG, LINES and its picked takes:
    import void_series as VS ; VS.main(SLUG, LINES, picks, sys.argv)
Steps: python tools/tts/ve01.py refs ; <chatterbox python> tools/tts/ve01.py gen [ids] ; <chatterbox python> tools/tts/ve01.py pick ; python tools/tts/ve01.py build
-> projects/<slug>/audio/voice_raw/<id>.wav, then scripts/voice_pipeline.py --project <slug> + clip_words.py."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uls
K, B, X, M = 'KNIGHT', 'BARNABY', 'VEX', 'MARROW'
uls.CAST[B] = dict(v='am_eric', sp=1.22, st=2.0, ex=1.0, cfg=0.32, pitch=2.4, tempo=1.14, drive=0.08)
uls.CAST[X] = dict(v='am_onyx', sp=0.88, st=-2.0, ex=0.62, cfg=0.42, pitch=-4.6, tempo=1.10, drive=0.30)
uls.CAST[M] = dict(v='am_adam', sp=1.06, st=1.0, ex=0.85, cfg=0.38, pitch=1.2, tempo=1.10, drive=0.22)
uls.REF_TEXT[B] = "Hey! Hey, hands off the merchandise! You break it, you buy it! Do you have any idea what these cost me? No refunds, no discounts, and no, I do not take silver! Unbelievable!"
uls.REF_TEXT[X] = "Listen to me. I have stood in that throne room for a thousand years, and I have never been afraid of anything. But I saw it. I saw it, and I ran."
uls.REF_TEXT[M] = "Oh, fantastic. Another day, another tower. Do you know what they pay me? Nothing! Zero! I do not even have a stomach, and I am still sick of this job. Unbelievable."
def bone(y, sr, seed=6):
    """a voice from an empty skull: chest gone (high-pass), a hard 1.5 kHz bone resonance, and a dry jaw click on each syllable onset"""
    import numpy as np; from scipy.signal import butter, sosfiltfilt
    bp = lambda x, a, b: sosfiltfilt(butter(2, [a, b], 'band', fs=sr, output='sos'), x); r0 = np.sqrt((y ** 2).mean()); z = sosfiltfilt(butter(2, 170, 'hp', fs=sr, output='sos'), y); z = z + 0.55 * bp(z, 1200, 1900) - 0.25 * bp(z, 250, 420)
    w = int(0.01 * sr); e = np.sqrt((y[:len(y) // w * w].reshape(-1, w) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, 'same'); d = np.r_[0, np.diff(e)]; rng = np.random.default_rng(seed); last = -99; n = 0
    for i in range(2, len(e) - 2):
        if d[i] > 0.10 * e.max() / 3 and d[i] >= d[i - 1] and d[i] >= d[i + 1] and i - last >= 11:
            last = i; n += 1; k = int(0.020 * sr); t = np.arange(k) / sr; f = rng.uniform(1150, 1750); c = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.32 * t)) * np.exp(-t * 330) * np.minimum(1, t / 0.0006); a = max(0, i * w - int(0.012 * sr)); m = min(k, len(z) - a); z[a:a + m] += c[:m] * 0.13 * e.max()
    z *= r0 / (np.sqrt((z ** 2).mean()) + 1e-9); pk = np.abs(z).max(); print('bone clicks', n); return z * min(1.0, 0.92 / pk)
def room(y, sr, rt=0.50, wet=0.13, lp=1500, tail=0.12, seed=4):
    """a small dark room under the voice; the tail is cut shortly after the last word (the picture cuts hard on it)"""
    import numpy as np; from scipy.signal import butter, sosfiltfilt, fftconvolve
    n = int(rt * sr); t = np.arange(n) / sr; ir = np.random.default_rng(seed).normal(0, 1, n) * np.exp(-6.9 * t / rt); ir = sosfiltfilt(butter(2, [90, lp], 'band', fs=sr, output='sos'), ir)
    ir[:int(0.014 * sr)] = 0; ir /= np.sqrt((ir ** 2).sum()) + 1e-9; k = int(tail * sr); d = np.concatenate([y, np.zeros(k)]); w = fftconvolve(y, ir)[:len(d)]; w = np.pad(w, (0, len(d) - len(w)))
    w *= np.sqrt((y ** 2).mean() / ((w ** 2).mean() + 1e-12)); out = d * (1 - wet) + w * wet; f = int(0.08 * sr); out[-f:] *= np.linspace(1, 0, f) ** 2; return out
def main(slug, lines, picks, argv, takes=4, pause=34):
    uls.PAUSE = pause
    uls.RAW = os.path.join(uls.T, slug + '_raw'); uls.OUT = os.path.join(uls.REPO, 'projects', slug, 'audio', 'voice_raw')
    for d in (uls.RAW, uls.OUT): os.makedirs(d, exist_ok=True)
    uls.TAKES = int(os.environ.get('TAKES', str(takes))); uls.OVERRIDE = json.loads(os.environ.get('PICKS', json.dumps(picks))); uls.LINES = lines; m = argv[1]
    if m == 'refs': c = uls.CAST; uls.CAST = {k: c[k] for k in (B, X, M) if not os.path.exists(os.path.join(uls.REF, k + '.wav'))}; uls.refs(); uls.CAST = c
    elif m == 'gen': uls.gen(argv[2:])
    elif m == 'pick': uls.pick()
    else:
        uls.build(); import soundfile as sf
        for k, v in lines.items():
            if v[0] == M: p = os.path.join(uls.OUT, k + '.wav'); y, sr = sf.read(p); sf.write(p, bone(y, sr), sr, subtype='PCM_24')
            if v[0] == X: p = os.path.join(uls.OUT, k + '.wav'); y, sr = sf.read(p); sf.write(p, room(y, sr), sr, subtype='PCM_24'); print('room', k)
        j = os.path.join(uls.OUT, 'script.json')
        if os.path.exists(j): os.replace(j, os.path.join(uls.RAW, 'script.json'))
