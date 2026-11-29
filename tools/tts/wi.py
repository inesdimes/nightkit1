"""Voice for "Why do heroes equip the wrong item?" (wi = wrong item, 29 Nov 2026). Brief: briefs/wrong_item.md.
English = Enes's CLONED voice: N narrator <- sp_refs N, K knight <- sp_refs K, B boss <- sp_refs B pitched DOWN + slowed (big, polite).
Turkish = Enes records the lines himself (one m4a per line).
Steps:
  python tools/tts/wi.py refs
  <chatterbox python> tools/tts/clone_lines.py wi en --takes 4
  <chatterbox python> tools/tts/asr_check.py wi --pick
  python tools/tts/wi.py build own"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us'), 'B': ('bm_george', 'en-gb')}
D = [('00', 'N', [("Why do heroes equip the wrong item?", 1.0, 0, 0, 0)]),
     ('01', 'K', [("That's not my sword!", 1.0, 0, 0, 0)]),
     ('02', 'B', [("Is that... bread?", 1.0, 0, 0, 0)]),
     ('03', 'K', [("It's my sword.", 1.0, 0, 0, 0), ("Very sharp bread.", 1.0, 0, 0, 0.2)]),
     ('04', 'B', [("Is it... fresh?", 1.0, 0, 0, 0)]),
     ('05', 'B', [("Thanks.", 1.0, 0, 0, 0), ("Healing item.", 1.0, 0, 0, 0.2)]),
     ('06', 'K', [("Oh no.", 1.0, 0, 0, 0)]),
     ('07', 'N', [("The menu is alphabetical.", 1.0, 0, 0, 0), ("Bread comes first.", 1.0, 0, 0, 0.2)]),
     ('08', 'N', [("Feed him, or fight him?", 1.0, 0, 0, 0)])]
TR = {'00': ['Kahramanlar neden yanlış eşyayı kuşanır?'], '01': ['Bu benim kılıcım değil!'], '02': ['Bu... ekmek mi?'],
      '03': ['Kılıcım bu.', 'Çok keskin ekmek.'], '04': ['Taze mi... peki?'], '05': ['Sağ ol.', 'İyileştirici eşya.'], '06': ['Eyvah.'],
      '07': ['Menü alfabetik.', 'Ekmek hep başta.'], '08': ['Besler misin, dövüşür müsün?']}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
EXAG = {'00': 0.45, '01': 0.65, '02': 0.45, '03': 0.6, '04': 0.4, '05': 0.45, '06': 0.4, '07': 0.45, '08': 0.45}
PLAN = {'00': [2.1], '01': [1.1], '02': [1.3], '03': [0.9, 1.1], '04': [1.1], '05': [0.6, 0.9], '06': [0.6], '07': [1.5, 1.0], '08': [1.4]}
PITCH = {'B': -4.0, 'N': 0.0, 'K': 0.0}
TEMPO = {'B': 0.95, 'N': 1.06, 'K': 1.08}
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'wi_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in (('N', 'N'), ('K', 'K'), ('B', 'B')):
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def pitch():
    import soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'wi'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = TEMPO.get(s, 1.0)
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0); z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a / tp, 3), round(b / tp, 3), tx] for a, b, tx in J['sent'][k]]; J['dur'][k] = round(len(z) / sr, 2)
        print('pitch', k, s, PITCH.get(s, 0.0), 'tempo', tp, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def tighten(max_gap=0.45, keep=0.32):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 'wi'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
    else:
        multi.main(D, VOICES, 'wi', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': pitch(); tighten()
