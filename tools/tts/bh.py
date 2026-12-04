"""Voice for "Why do bosses wait while you heal?" (bh = boss heal, 1 Dec 2026). Brief: briefs/boss_waits.md.
English = Enes's CLONED voice: G goblin accountant (narrator) <- N pitched UP (small, sly), K hero <- K, B boss <- B way down + arena echo,
S the same boss as the shopkeeper <- B a little up (fake-friendly). No female lines. Steps:
  python tools/tts/bh.py refs
  <chatterbox python> tools/tts/clone_lines.py bh en --takes 4
  <chatterbox python> tools/tts/asr_check.py bh --pick
  python tools/tts/bh.py build own
  <chatterbox python> tools/tts/word_times.py bh"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('am_adam', 'en-us') for s in 'GKBS'}
D = [('00', 'G', [("Every boss waits while you heal.", 1.0, 0, 0, 0), ("Even mid-swing.", 1.0, 0, 0, 0.2)]),
     ('01', 'G', [("Heroes think it's honor.", 1.0, 0, 0, 0)]),
     ('02', 'G', [("It's business.", 1.0, 0, 0, 0)]),
     ('03', 'G', [("Every potion in this kingdom comes from one shop.", 1.0, 0, 0, 0)]),
     ('04', 'K', [("Ninety-nine, please.", 1.0, 0, 0, 0)]),
     ('05', 'S', [("Excellent choice, brave hero!", 1.0, 0, 0, 0)]),
     ('06', 'G', [("Guess who owns the shop.", 1.0, 0, 0, 0)]),
     ('07', 'G', [("But today, the hero ran out.", 1.0, 0, 0, 0)]),
     ('08', 'B', [("Oops.", 1.0, 0, 0, 0)]),
     ('09', 'G', [("That's two hundred gold.", 1.0, 0, 0, 0), ("He'll pay later.", 1.0, 0, 0, 0.2)]),
     ('10', 'B', [("Take your time.", 1.0, 0, 0, 0)])]
TR = {'00': ['Her boss sen iyileşirken bekler.', 'Kılıcı havadayken bile.'], '01': ['Kahramanlar bunu onur sanır.'], '02': ['Bu iş.'],
      '03': ['Bu krallıktaki her iksir tek bir dükkandan gelir.'], '04': ['Doksan dokuz tane lütfen.'], '05': ['Harika seçim, cesur kahraman!'],
      '06': ['Bil bakalım dükkan kimin.'], '07': ['Ama bugün kahramanın iksiri bitti.'], '08': ['Hay aksi.'],
      '09': ['O iki yüz altın.', 'Sonra öder.'], '10': ['Acele etme.']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {}
EXAG = {'00': 0.5, '01': 0.5, '02': 0.45, '03': 0.5, '04': 0.6, '05': 0.7, '06': 0.55, '07': 0.55, '08': 0.5, '09': 0.45, '10': 0.45}
PLAN = {'00': [1.7, 0.9], '01': [1.3], '02': [0.8], '03': [2.4], '04': [1.1], '05': [1.6], '06': [1.2], '07': [1.5], '08': [0.6],
        '09': [1.2, 0.9], '10': [1.0]}
REF = {'G': 'N', 'K': 'K', 'B': 'B', 'S': 'B'}
PITCH = {'G': 4.0, 'K': 0.0, 'B': -6.0, 'S': 1.5}
TEMPO = {'G': 1.08, 'K': 1.05, 'B': 0.92, 'S': 1.04}
LTEMPO = {'08': 0.85, '10': 0.88}
PAUSE = {'00': 0.15}
GAME = set()
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'bh_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF.items():
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        if k in DUP: continue                                                       # copies of 02 / 05 / 08 (nl.py dup)
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def dup():
    own = os.path.join(multi.TTS_DIR, 'bh_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 'bh'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 'bh_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 'bh_g_out.wav'); sf.write(p, z, sr)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', 'highpass=f=260,lowpass=f=5200,acrusher=bits=9:mix=0.22:mode=log',
                            '-ar', str(sr), '-ac', '1', q], check=True)
            z, _ = sf.read(q)
        if s in ('B',):                                                                 # cave: two dark echoes + a short tail
            n = len(z); tail = int(0.9 * sr); w = np.concatenate([z, np.zeros(tail)]); r = np.zeros_like(w)
            for dl, g in ((0.07, 0.35), (0.13, 0.25), (0.21, 0.18), (0.33, 0.12), (0.47, 0.07)):
                i = int(dl * sr); r[i:] += w[:len(w) - i] * g
            from scipy.signal import butter, lfilter
            b, a = butter(2, 1800 / (sr / 2)); z = w + lfilter(b, a, r)
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]
        if k in PAUSE and len(J['sent'][k]) > 1:                                              # breathe between the sentences
            m = 0.5 * (J['sent'][k][0][1] + J['sent'][k][1][0]); i = int(m * sr); ad = PAUSE[k]
            z = np.concatenate([z[:i], np.zeros(int(ad * sr)), z[i:]]); sf.write(f, z, sr)
            J['sent'][k] = [J['sent'][k][0]] + [[round(a_ + ad, 3), round(b_ + ad, 3), tx] for a_, b_, tx in J['sent'][k][1:]]
        J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, s, PITCH.get(s, 0.0), 'tempo', tp, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def tighten(max_gap=0.45, keep=0.3, name='bh', skip=()):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, name); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k in J['dur']:
        if k in skip: continue                                     # lines whose pauses are acted (panting)
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); fr = int(0.01 * sr); n = len(y) // fr
        db = 20 * np.log10(np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9); v = db > -40
        cuts = []; i = 0
        while i < n:
            if not v[i]:
                j = i
                while j < n and not v[j]: j += 1
                if i > 0 and j < n and (j - i) / 100 > max_gap: cuts.append((i, j))
                i = j
            else: i += 1
        if not cuts: continue
        parts = []; pos = 0; shift = []
        for a, b in cuts:
            m = (a + b) // 2; h = (b - a - int(keep * 100)) // 2
            parts.append(y[pos * fr:(m - h) * fr]); pos = m + h; shift.append(((m - h) / 100, (m + h) / 100))
        parts.append(y[pos * fr:]); z = np.concatenate(parts); sf.write(f, z, sr)
        def mv(t_):
            d = 0.0
            for a_, b_ in shift:
                if t_ >= b_: d += b_ - a_
                elif t_ > a_: d += t_ - a_
            return round(t_ - d, 3)
        J['sent'][k] = [[mv(a_), mv(b_), tx] for a_, b_, tx in J['sent'][k]]; J['dur'][k] = round(len(z) / sr, 2)
        print('tighten', k, len(cuts), '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
if __name__ == '__main__':
    if sys.argv[1] == 'refs': refs()
    elif sys.argv[1] == 'dup': dup()
    else:
        multi.main(D, VOICES, 'bh', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
