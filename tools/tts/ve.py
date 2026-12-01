"""Voice for "Why can't NPCs leave their village?" (ve = village edge, 1 Dec 2026). Brief: briefs/village_edge.md.
Enes 1 Dec: the NARRATOR is Betul's clone. Refs from her style takes in `vocal/betül's vocals/` (30 Nov):
T Tam, the kid narrator <- child.m4a, M Mom <- warm.m4a, X Mom tense <- scared.m4a, G old guard <- Enes's K ref pitched down.
Steps:
  python tools/tts/ve.py refs
  <chatterbox python> tools/tts/clone_lines.py ve en --takes 4
  <chatterbox python> tools/tts/asr_check.py ve --pick
  python tools/tts/ve.py build own
  <chatterbox python> tools/tts/word_times.py ve"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('af_heart', 'en-us') for s in 'TMXG'}
D = [('00', 'T', [("In my village, anything that walks past the sign...", 1.0, 0, 0, 0), ("disappears.", 1.0, 0, 0, 0.3)]),
     ('01', 'T', [("Bread.", 1.0, 0, 0, 0), ("Chickens.", 1.0, 0, 0, 0.25), ("Uncle Bram, once.", 1.0, 0, 0, 0.3)]),
     ('02', 'G', [("Forty years I've guarded this sign.", 1.0, 0, 0, 0), ("Never once looked behind it.", 1.0, 0, 0, 0.2)]),
     ('03', 'T', [("Only one thing ever came in from out there.", 1.0, 0, 0, 0)]),
     ('04', 'T', [("The hero.", 1.0, 0, 0, 0)]),
     ('05', 'T', [("Where he walked, the world was there.", 1.0, 0, 0, 0), ("Where he'd been, it wasn't.", 1.0, 0, 0, 0.2)]),
     ('06', 'T', [("Then he stopped coming.", 1.0, 0, 0, 0)]),
     ('07', 'T', [("And every night, the sign moved one step closer.", 1.0, 0, 0, 0)]),
     ('08', 'X', [("Tam, inside.", 1.0, 0, 0, 0), ("Don't look at the edge.", 1.0, 0, 0, 0.2)]),
     ('09', 'T', [("Tonight, it reached our door.", 1.0, 0, 0, 0)]),
     ('10', 'T', [("Then...", 1.0, 0, 0, 0), ("a new hero.", 1.0, 0, 0, 0.3)]),
     ('11', 'M', [("Stay close to him.", 1.0, 0, 0, 0), ("Whatever happens, don't fall behind.", 1.0, 0, 0, 0.25)]),
     ('12', 'T', [("So when he walked out...", 1.0, 0, 0, 0), ("I walked with him.", 1.0, 0, 0, 0.3)]),
     ('13', 'T', [("The first of us to ever leave.", 1.0, 0, 0, 0)]),
     ('14', 'T', [("I didn't look back again.", 1.0, 0, 0, 0)]),
     ('15', 'T', [("Then the hero...", 1.0, 0, 0, 0), ("quit.", 1.0, 0, 0, 0.35)]),
     ('16', 'T', [("But the ground stayed.", 1.0, 0, 0, 0), ("Under me.", 1.0, 0, 0, 0.3)]),
     ('17', 'T', [("Now I'm the one who walks.", 1.0, 0, 0, 0)])]
TR = {'00': ['Benim köyümde tabelayı geçen her şey...', 'yok olur.'], '01': ['Ekmek.', 'Tavuklar.', 'Bir keresinde Bram Amca.'],
      '02': ['Kırk yıldır bu tabelayı bekliyorum.', 'Arkasına bir kez bile bakmadım.'], '03': ['Oradan içeri sadece tek bir şey geldi.'],
      '04': ['Kahraman.'], '05': ['Yürüdüğü yerde dünya vardı.', 'Geçtiği yerde yoktu.'], '06': ['Sonra gelmeyi bıraktı.'],
      '07': ['Ve her gece tabela bir adım daha yaklaştı.'], '08': ['Tam, içeri.', 'Kenara bakma.'], '09': ['Bu gece kapımıza dayandı.'],
      '10': ['Sonra...', 'yeni bir kahraman.'], '11': ['Ona yakın dur.', 'Ne olursa olsun geride kalma.'],
      '12': ['O dışarı yürüdüğünde...', 'ben de onunla yürüdüm.'], '13': ['Bizden çıkan ilk kişi.'], '14': ['Bir daha arkama bakmadım.'],
      '15': ['Sonra kahraman...', 'oyundan çıktı.'], '16': ['Ama zemin kaldı.', 'Ayaklarımın altında.'], '17': ['Artık yürüyen benim.']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {}
EXAG = {'00': 0.45, '01': 0.45, '02': 0.55, '03': 0.4, '04': 0.45, '05': 0.5, '06': 0.4, '07': 0.5, '08': 0.6, '09': 0.4, '10': 0.5,
        '11': 0.6, '12': 0.5, '13': 0.45, '14': 0.35, '15': 0.4, '16': 0.35, '17': 0.4}
PLAN = {'00': [2.6, 0.9], '01': [0.5, 0.7, 1.3], '02': [2.0, 1.7], '03': [2.4], '04': [0.8], '05': [1.9, 1.5], '06': [1.4], '07': [2.6],
        '08': [0.9, 1.3], '09': [1.6], '10': [0.6, 1.0], '11': [1.1, 2.0], '12': [1.4, 1.2], '13': [1.7], '14': [1.4], '15': [1.0, 0.6],
        '16': [1.3, 0.8], '17': [1.6]}
REF_SRC = {'T': "child.m4a", 'M': "warm.m4a", 'X': "scared.m4a"}
PITCH = {'T': 0.0, 'M': 0.0, 'X': 0.0, 'G': -2.5}
TEMPO = {'T': 1.0, 'M': 1.0, 'X': 1.04, 'G': 0.95}
LTEMPO = {}
PAUSE = {'00': 0.25, '15': 0.3, '16': 0.25}
GAME = set()
def refs():
    """Betul's style takes (m4a) -> mono 24 kHz wav refs, loudness-matched; the guard = Enes's K ref"""
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 've_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1',
                        os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
    shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'K_en.wav'), os.path.join(out, 'G_en.wav')); print('G <- K (Enes)')
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        if k in DUP: continue                                                       # copies of 02 / 05 / 08 (nl.py dup)
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def dup():
    own = os.path.join(multi.TTS_DIR, 've_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 've'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 've_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 've_g_out.wav'); sf.write(p, z, sr)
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
def tighten(max_gap=0.45, keep=0.3):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 've'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
        multi.main(D, VOICES, 've', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
