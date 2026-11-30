"""Voice for "Why can't NPCs say anything new?" (nl = npc line, 30 Nov 2026). Brief: briefs/npc_line.md.
English = Enes's CLONED voice: N narrator <- sp_refs N, T Tobin <- N a notch higher, H hero <- K, A baker <- N pitched UP,
G guard <- K pitched DOWN, D dragon <- B pitched way down + cave reverb, M Mom = CLONE of Betul's takes (voice/betul_ref.wav),
a stopgap like Lumi in levelup_fairy (Enes, 29 Nov night). NPC lines (A, G, M) get a thin, slightly crushed "game" EQ.
Lines 14, 15, 19 are COPIES of 02, 05, 08 (the joke: the NPCs repeat the identical take).
Steps:
  python tools/tts/nl.py refs
  <chatterbox python> tools/tts/clone_lines.py nl en --takes 4
  <chatterbox python> tools/tts/asr_check.py nl --pick
  python tools/tts/nl.py dup
  python tools/tts/nl.py build own"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('am_adam', 'en-us') for s in 'THAGDM'}
D = [('00', 'N', [("In this town, everyone says the same line forever.", 1.0, 0, 0, 0)]),
     ('01', 'N', [("You see, the baker has yelled the same thing for three hundred years.", 1.0, 0, 0, 0)]),
     ('02', 'A', [("Fresh bread!", 1.0, 0, 0, 0)]),
     ('03', 'N', [("The bread is not fresh.", 1.0, 0, 0, 0)]),
     ('04', 'N', [("The guard stops everyone.", 1.0, 0, 0, 0)]),
     ('05', 'G', [("Nobody passes!", 1.0, 0, 0, 0)]),
     ('06', 'N', [("Everyone passes.", 1.0, 0, 0, 0)]),
     ('07', 'N', [("My mom says this to me every morning.", 1.0, 0, 0, 0)]),
     ('08', 'M', [("Welcome, traveler!", 1.0, 0, 0, 0)]),
     ('09', 'N', [("And me?", 1.0, 0, 0, 0), ("I'm Tobin.", 1.0, 0, 0, 0.2), ("I never got a line.", 1.0, 0, 0, 0.2)]),
     ('10', 'T', [("Hi!", 1.0, 0, 0, 0), ("Over here!", 1.0, 0, 0, 0.2)]),
     ('11', 'N', [("So I can say anything.", 1.0, 0, 0, 0), ("Nobody ever hears it.", 1.0, 0, 0, 0.2)]),
     ('12', 'N', [("Then one day, the shadow came back.", 1.0, 0, 0, 0)]),
     ('13', 'D', [("Bring me your gold!", 1.0, 0, 0, 0)]),
     ('14', 'A', [("Fresh bread!", 1.0, 0, 0, 0)]),
     ('15', 'G', [("Nobody passes!", 1.0, 0, 0, 0)]),
     ('16', 'H', [("Stand back, villager!", 1.0, 0, 0, 0)]),
     ('17', 'N', [("The hero fell.", 1.0, 0, 0, 0), ("If the countdown hits zero, it's game over.", 1.0, 0, 0, 0.2), ("For all of us.", 1.0, 0, 0, 0.2)]),
     ('18', 'T', [("Mom!", 1.0, 0, 0, 0), ("Please!", 1.0, 0, 0, 0.2), ("Say something else!", 1.0, 0, 0, 0.2)]),
     ('19', 'M', [("Welcome, traveler!", 1.0, 0, 0, 0)]),
     ('20', 'N', [("Then the sign above my head changed.", 1.0, 0, 0, 0), ("I was never an NPC.", 1.0, 0, 0, 0.2)]),
     ('21', 'N', [("I was Player 2.", 1.0, 0, 0, 0), ("Nobody had pressed start.", 1.0, 0, 0, 0.2)]),
     ('22', 'T', [("Start.", 1.0, 0, 0, 0)]),
     ('23', 'N', [("I couldn't beat a dragon.", 1.0, 0, 0, 0), ("But Player 2 can do one thing.", 1.0, 0, 0, 0.2)]),
     ('24', 'T', [("Get up.", 1.0, 0, 0, 0)]),
     ('25', 'H', [("Who are you?", 1.0, 0, 0, 0)]),
     ('26', 'T', [("Player 2.", 1.0, 0, 0, 0)]),
     ('27', 'N', [("Player 1, or Player 2: who do you pick?", 1.0, 0, 0, 0)])]
TR = {'00': ['Bu kasabada herkes sonsuza dek aynı cümleyi söyler.'], '01': ['Bak, fırıncı üç yüz yıldır aynı şeyi bağırıyor.'],
      '02': ['Taze ekmek!'], '03': ['Ekmek taze değil.'], '04': ['Muhafız herkesi durdurur.'], '05': ['Kimse geçemez!'], '06': ['Herkes geçer.'],
      '07': ['Annem bunu bana her sabah söyler.'], '08': ['Hoş geldin, yolcu!'], '09': ['Ya ben?', 'Ben Tobin.', 'Bana hiç cümle verilmedi.'],
      '10': ['Selam!', 'Buradayım!'], '11': ['Yani her şeyi söyleyebilirim.', 'Ama kimse duymaz.'], '12': ['Sonra bir gün, o gölge geri geldi.'],
      '13': ['Bana altınlarınızı getirin!'], '14': ['Taze ekmek!'], '15': ['Kimse geçemez!'], '16': ['Geri çekil, köylü!'],
      '17': ['Kahraman düştü.', 'Sayaç sıfıra inerse oyun biter.', 'Hepimiz için.'], '18': ['Anne!', 'Lütfen!', 'Başka bir şey söyle!'],
      '19': ['Hoş geldin, yolcu!'], '20': ['Sonra başımın üstündeki yazı değişti.', 'Ben hiç NPC değilmişim.'],
      '21': ['İkinci oyuncuymuşum.', 'Kimse başlata basmamış.'], '22': ['Başlat.'], '23': ['Bir ejderhayı yenemezdim.', 'Ama ikinci oyuncu bir şey yapabilir.'],
      '24': ['Kalk.'], '25': ['Sen kimsin?'], '26': ['İkinci oyuncu.'], '27': ['Birinci oyuncu mu, ikinci oyuncu mu: hangisini seçerdin?']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {'14': '02', '15': '05', '19': '08'}
EXAG = {'00': 0.45, '01': 0.45, '02': 0.6, '05': 0.55, '08': 0.5, '10': 0.6, '12': 0.4, '13': 0.7, '16': 0.65, '17': 0.55, '18': 0.8,
        '20': 0.4, '21': 0.4, '22': 0.55, '23': 0.5, '24': 0.55, '25': 0.5, '26': 0.45, '27': 0.45}
PLAN = {'00': [3.0], '01': [3.9], '02': [1.0], '03': [1.4], '04': [1.5], '05': [1.1], '06': [1.1], '07': [2.2], '08': [1.3],
        '09': [0.7, 0.8, 1.2], '10': [0.4, 0.8], '11': [1.3, 1.3], '12': [2.2], '13': [1.4], '14': [1.0], '15': [1.1], '16': [1.4],
        '17': [1.0, 2.4, 1.0], '18': [0.5, 0.6, 1.2], '19': [1.3], '20': [2.1, 1.3], '21': [1.0, 1.5], '22': [0.5], '23': [1.5, 1.9],
        '24': [0.5], '25': [0.9], '26': [0.8], '27': [2.8]}
REF = {'N': 'N', 'T': 'N', 'H': 'K', 'A': 'N', 'G': 'K', 'D': 'B'}
PITCH = {'N': 0.0, 'T': 1.5, 'H': 0.0, 'A': 3.0, 'G': -3.0, 'D': -7.0, 'M': 0.0}
TEMPO = {'N': 1.08, 'T': 1.08, 'H': 1.06, 'A': 1.05, 'G': 0.98, 'D': 0.92, 'M': 1.05}
GAME = {'A', 'G', 'M'}                                         # canned NPC lines
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'nl_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF.items():
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
    shutil.copy(os.path.join(REPO, 'voice', 'betul_ref.wav'), os.path.join(out, 'M_en.wav')); print('M <- voice/betul_ref.wav (Betul clone stopgap)')
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        if k in DUP: continue                                                       # copies of 02 / 05 / 08 (nl.py dup)
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def dup():
    own = os.path.join(multi.TTS_DIR, 'nl_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 'nl'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = TEMPO.get(s, 1.0)
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 'nl_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 'nl_g_out.wav'); sf.write(p, z, sr)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', 'highpass=f=260,lowpass=f=5200,acrusher=bits=9:mix=0.22:mode=log',
                            '-ar', str(sr), '-ac', '1', q], check=True)
            z, _ = sf.read(q)
        if s == 'D':                                                                 # cave: two dark echoes + a short tail
            n = len(z); tail = int(0.9 * sr); w = np.concatenate([z, np.zeros(tail)]); r = np.zeros_like(w)
            for dl, g in ((0.07, 0.35), (0.13, 0.25), (0.21, 0.18), (0.33, 0.12), (0.47, 0.07)):
                i = int(dl * sr); r[i:] += w[:len(w) - i] * g
            from scipy.signal import butter, lfilter
            b, a = butter(2, 1800 / (sr / 2)); z = w + lfilter(b, a, r)
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]; J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, s, PITCH.get(s, 0.0), 'tempo', tp, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def tighten(max_gap=0.45, keep=0.3):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 'nl'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
        multi.main(D, VOICES, 'nl', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
