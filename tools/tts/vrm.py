"""Voice for "Why can't NPCs leave their village?" RESPAWN (vrm, 1 Dec 2026). Brief: briefs/village_respawn.md.
Version B: Tam (narrator) = Enes's clone <- N ref +3 st (a kid).
B Baker Bram <- Enes's K ref -1 st; M Mom (off-screen 'Dinner!') <- Betul warm.m4a.
Steps: python tools/tts/vrm.py refs / <chatterbox python> tools/tts/clone_lines.py vrm en --takes 4 /
       <chatterbox python> tools/tts/asr_check.py vrm --pick / python tools/tts/vrm.py build own / <chatterbox python> tools/tts/word_times.py vrm"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('af_heart', 'en-us') for s in 'TBM'}
D = [('00', 'T', [("In my village, if you walk past the sign, you wake up in your bed.", 1.0, 0, 0, 0)]),
     ('01', 'B', [("Again.", 1.0, 0, 0, 0)]),
     ('02', 'T', [("Baker Bram has tried four thousand times.", 1.0, 0, 0, 0)]),
     ('03', 'T', [("I'm Tam. Everyone says I'm useless.", 1.0, 0, 0, 0)]),
     ('04', 'T', [("Then a dragon came. And our hero... was AFK.", 1.0, 0, 0, 0)]),
     ('05', 'B', [("We can't even run away!", 1.0, 0, 0, 0)]),
     ('06', 'T', [("But the dragon wasn't from here either.", 1.0, 0, 0, 0)]),
     ('07', 'T', [("Hey, lizard!", 1.0, 0, 0, 0)]),
     ('08', 'T', [("So I made it chase me.", 1.0, 0, 0, 0)]),
     ('09', 'T', [("I woke up in my bed. And the dragon woke up in his. Three mountains away.", 1.0, 0, 0, 0)]),
     ('10', 'T', [("When the player came back, he had a long walk.", 1.0, 0, 0, 0)]),
     ('11', 'B', [("Tam saved us!", 1.0, 0, 0, 0)]),
     ('12', 'T', [("Now when I'm late for dinner... I just take the shortcut.", 1.0, 0, 0, 0)]),
     ('13', 'M', [("Tam! Dinner!", 1.0, 0, 0, 0)])]
TR = {'00': ['Benim köyümde tabelayı geçersen, kendi yatağında uyanırsın.'], '01': ['Yine mi.'], '02': ['Fırıncı Bram bunu dört bin kere denedi.'],
      '03': ['Ben Tam. Herkes işe yaramaz olduğumu söyler.'], '04': ['Sonra bir ejderha geldi. Kahramanımız ise... klavyenin başında değildi.'],
      '05': ['Kaçamıyoruz bile!'], '06': ['Ama ejderha da buralı değildi.'], '07': ['Hey, kertenkele!'], '08': ['Ben de onu peşimden koşturdum.'],
      '09': ['Ben yatağımda uyandım. Ejderha da kendi yatağında. Üç dağ ötede.'], '10': ['Oyuncu döndüğünde onu uzun bir yürüyüş bekliyordu.'],
      '11': ['Tam bizi kurtardı!'], '12': ['Artık yemeğe geç kalınca... kestirmeden gidiyorum.'], '13': ['Tam! Yemek!']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {}
EXAG = {'00': 0.5, '01': 0.45, '02': 0.45, '03': 0.45, '04': 0.55, '05': 0.7, '06': 0.45, '07': 0.75, '08': 0.6, '09': 0.55, '10': 0.45, '11': 0.7, '12': 0.55, '13': 0.6}
PLAN = {'00': [3.6], '01': [0.7], '02': [2.2], '03': [2.3], '04': [3.2], '05': [1.4], '06': [2.0], '07': [0.9], '08': [1.3], '09': [4.4], '10': [2.6], '11': [1.0], '12': [3.0], '13': [1.0]}
REF_SRC = {'M': "warm.m4a"}
PITCH = {'T': 3.0, 'B': -1.0, 'M': 0.0}
TEMPO = {'T': 1.04, 'B': 1.0, 'M': 1.0}
LTEMPO = {}
PAUSE = {}
GAME = set()
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 'vrm_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1',
                        os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
    shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'K_en.wav'), os.path.join(out, 'B_en.wav')); print('B <- K (Enes)')
    if 'T' not in REF_SRC: shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'N_en.wav'), os.path.join(out, 'T_en.wav')); print('T <- N (Enes)')
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        if k in DUP: continue                                                       # copies of 02 / 05 / 08 (nl.py dup)
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def dup():
    own = os.path.join(multi.TTS_DIR, 'vrm_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 'vrm'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 'vrm_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 'vrm_g_out.wav'); sf.write(p, z, sr)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', 'highpass=f=260,lowpass=f=5200,acrusher=bits=9:mix=0.22:mode=log',
                            '-ar', str(sr), '-ac', '1', q], check=True)
            z, _ = sf.read(q)
        if s in ():                                                                 # cave: two dark echoes + a short tail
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
def tighten(max_gap=0.3, keep=0.2):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 'vrm'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k in J['dur']:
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
        multi.main(D, VOICES, 'vrm', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
