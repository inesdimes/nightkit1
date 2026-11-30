"""Voice for "Why do monsters level up with you?" (ml = monsters level, 30 Nov 2026). Brief: briefs/monsters_level.md (v2).
English = Enes's CLONED voice: N narrator <- sp_refs N, P Pip <- N a notch higher, K knight <- K, Y bully <- N a bit higher,
D Demon King <- B way down + reverb, S tiny Demon King <- B pitched way UP (dry), W the last whisper <- B down + a short dark echo.
No female lines. Steps:
  python tools/tts/ml.py refs
  <chatterbox python> tools/tts/clone_lines.py ml en --takes 4
  <chatterbox python> tools/tts/asr_check.py ml --pick
  python tools/tts/ml.py build own
  <chatterbox python> tools/tts/word_times.py ml"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('am_adam', 'en-us') for s in 'PKYDSW'}
D = [('00', 'N', [("In this world, every monster is exactly as strong as whoever it's looking at.", 1.0, 0, 0, 0)]),
     ('01', 'N', [("That's how a level one kid with a soup ladle beat the Demon King.", 1.0, 0, 0, 0)]),
     ('02', 'N', [("You see, our best knight has been fighting this rat for three days.", 1.0, 0, 0, 0)]),
     ('03', 'K', [("Yield, foul beast!", 1.0, 0, 0, 0)]),
     ('04', 'N', [("Last spring, a dragon looked at a baby.", 1.0, 0, 0, 0)]),
     ('05', 'N', [("The baby won.", 1.0, 0, 0, 0)]),
     ('06', 'N', [("I'm Pip.", 1.0, 0, 0, 0), ("Level one.", 1.0, 0, 0, 0.15), ("Nothing has ever looked at me.", 1.0, 0, 0, 0.2)]),
     ('07', 'Y', [("Out of the way, level one!", 1.0, 0, 0, 0)]),
     ('08', 'N', [("Then one day, the Demon King came.", 1.0, 0, 0, 0)]),
     ('09', 'D', [("Who is the strongest here?", 1.0, 0, 0, 0)]),
     ('10', 'K', [("I am!", 1.0, 0, 0, 0)]),
     ('11', 'N', [("He looked at the knight.", 1.0, 0, 0, 0), ("Now he was level ninety-nine too.", 1.0, 0, 0, 0.2)]),
     ('12', 'N', [("Every hit, a perfect tie.", 1.0, 0, 0, 0), ("And the town kept burning.", 1.0, 0, 0, 0.2)]),
     ('13', 'Y', [("Ha!", 1.0, 0, 0, 0), ("Level one wants to fight!", 1.0, 0, 0, 0.1)]),
     ('14', 'N', [("I couldn't hit him.", 1.0, 0, 0, 0), ("But I could make him look.", 1.0, 0, 0, 0.2)]),
     ('15', 'P', [("Hey!", 1.0, 0, 0, 0), ("Down here!", 1.0, 0, 0, 0.1)]),
     ('16', 'S', [("Who said that?", 1.0, 0, 0, 0)]),
     ('17', 'K', [("I've got him!", 1.0, 0, 0, 0)]),
     ('18', 'N', [("But the moment he looked at the knight, he started growing again.", 1.0, 0, 0, 0)]),
     ('19', 'P', [("Eyes on me!", 1.0, 0, 0, 0)]),
     ('20', 'N', [("In the dark, he can't look at anyone.", 1.0, 0, 0, 0)]),
     ('21', 'K', [("Three days.", 1.0, 0, 0, 0), ("Thanks, kid.", 1.0, 0, 0, 0.3)]),
     ('22', 'N', [("That day, for the first time, everyone looked at me.", 1.0, 0, 0, 0)]),
     ('23', 'N', [("Now the Demon King lives in our soup pot.", 1.0, 0, 0, 0)]),
     ('24', 'W', [("I see you.", 1.0, 0, 0, 0)])]
TR = {'00': ['Bu dünyada her canavar, baktığı kişi kadar güçlüdür.'], '01': ["Bir kepçeli, birinci seviye çocuk Şeytan Kral'ı böyle yendi."],
      '02': ['Bak, en iyi şövalyemiz üç gündür bu fareyle dövüşüyor.'], '03': ['Teslim ol, iğrenç yaratık!'],
      '04': ['Geçen bahar bir ejderha bir bebeğe baktı.'], '05': ['Bebek kazandı.'],
      '06': ['Ben Pip.', 'Birinci seviye.', 'Bana hiçbir şey bakmadı.'], '07': ['Çekil yolumdan, birinci seviye!'],
      '08': ['Sonra bir gün Şeytan Kral geldi.'], '09': ['Buradaki en güçlü kim?'], '10': ['Benim!'],
      '11': ['Şövalyeye baktı.', 'Artık o da doksan dokuzuncu seviyeydi.'], '12': ['Her vuruş berabere.', 'Kasaba ise yanmaya devam etti.'],
      '13': ['Ha!', 'Birinci seviye dövüşecekmiş!'], '14': ['Ona vuramazdım.', 'Ama bana baktırabilirdim.'], '15': ['Hey!', 'Aşağıdayım!'],
      '16': ['Kim dedi onu?'], '17': ['Yakaladım onu!'], '18': ['Ama şövalyeye baktığı an yeniden büyümeye başladı.'], '19': ['Bana bak!'],
      '20': ['Karanlıkta kimseye bakamaz.'], '21': ['Üç gün.', 'Sağ ol, evlat.'], '22': ['O gün ilk kez herkes bana baktı.'],
      '23': ['Şeytan Kral artık bizim çorba tenceremizde yaşıyor.'], '24': ['Seni görüyorum.']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {}
EXAG = {'00': 0.45, '01': 0.5, '02': 0.45, '03': 0.65, '05': 0.4, '07': 0.6, '08': 0.45, '09': 0.7, '10': 0.65, '11': 0.5, '12': 0.55,
        '13': 0.7, '14': 0.5, '15': 0.7, '16': 0.55, '17': 0.65, '18': 0.6, '19': 0.75, '20': 0.45, '21': 0.45, '22': 0.4, '23': 0.4, '24': 0.35}
PLAN = {'00': [3.6], '01': [3.2], '02': [3.2], '03': [1.2], '04': [2.0], '05': [0.8], '06': [0.6, 0.7, 1.6], '07': [1.4], '08': [1.8],
        '09': [1.4], '10': [0.5], '11': [1.2, 1.9], '12': [1.3, 1.4], '13': [0.4, 1.2], '14': [1.1, 1.4], '15': [0.4, 0.6], '16': [0.8],
        '17': [0.8], '18': [3.0], '19': [0.7], '20': [1.9], '21': [0.8, 0.8], '22': [2.6], '23': [2.2], '24': [0.9]}
REF = {'N': 'N', 'P': 'N', 'K': 'K', 'Y': 'N', 'D': 'B', 'S': 'B', 'W': 'B'}
PITCH = {'N': 0.0, 'P': 2.0, 'K': 0.0, 'Y': 1.0, 'D': -7.0, 'S': 9.0, 'W': -5.0}
TEMPO = {'N': 1.08, 'P': 1.08, 'K': 1.04, 'Y': 1.08, 'D': 0.92, 'S': 1.15, 'W': 0.9}
LTEMPO = {'02': 1.0, '07': 0.9, '13': 0.9, '21': 0.92}           # v2 (Enes): bully lines + 'three days' were too fast to follow
PAUSE = {'13': 0.3, '21': 0.5}                                    # v2: extra silence between the two sentences of these lines
GAME = set()
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'ml_refs'); os.makedirs(out, exist_ok=True)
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
    own = os.path.join(multi.TTS_DIR, 'ml_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 'ml'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 'ml_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 'ml_g_out.wav'); sf.write(p, z, sr)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', 'highpass=f=260,lowpass=f=5200,acrusher=bits=9:mix=0.22:mode=log',
                            '-ar', str(sr), '-ac', '1', q], check=True)
            z, _ = sf.read(q)
        if s in ('D', 'W'):                                                                 # cave: two dark echoes + a short tail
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
def tighten(max_gap=0.45, keep=0.3):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 'ml'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
        multi.main(D, VOICES, 'ml', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
