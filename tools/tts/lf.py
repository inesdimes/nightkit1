"""Voice for "Why do you heal when you level up?" (lf = level-up fairy, 29 Nov 2026). Brief: briefs/levelup_fairy.md (v3).
English: N narrator, K knight, B boss = Enes's CLONED voice (refs from sp_refs; the boss is N pitched DOWN PITCH['B'] st + slowed);
L = Lumi the heal fairy = a CLONE of Betul's 5 existing takes (voice/betul_ref.wav) made on 29 Nov because Betul was not reachable:
the finished takes are tts/lf_own/<key>_all.wav (copied from tts/lumi_own, Whisper-checked), a STOPGAP until she records the real lines.
Steps:
  python tools/tts/lf.py refs
  <chatterbox python> tools/tts/clone_lines.py lf en --takes 4
  <chatterbox python> tools/tts/asr_check.py lf --pick
  python tools/tts/lf.py build own"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us'), 'B': ('am_adam', 'en-us'), 'L': ('af_heart', 'en-us')}
D = [('00', 'N', [("Why do you heal when you level up?", 1.0, 0, 0, 0)]),
     ('01', 'K', [("Heal me!", 1.0, 0, 0, 0)]),
     ('02', 'L', [("Three hundred level-up tickets.", 1.0, 0, 0, 0), ("One second each.", 1.0, 0, 0, 0.2), ("Again.", 1.0, 0, 0, 0.2)]),
     ('03', 'N', [("Because every heal is delivered by this tiny lady.", 1.0, 0, 0, 0)]),
     ('04', 'L', [("First come, first healed!", 1.0, 0, 0, 0), ("Out of my way, bird!", 1.0, 0, 0, 0.2)]),
     ('05', 'L', [("Sorry!", 1.0, 0, 0, 0), ("Coming through!", 1.0, 0, 0, 0.15), ("Two tickets?", 1.0, 0, 0, 0.3)]),
     ('06', 'L', [("Oh.", 1.0, 0, 0, 0), ("It's you.", 1.0, 0, 0, 0.25)]),
     ('07', 'B', [("Ahh.", 1.0, 0, 0, 0), ("Much better.", 1.0, 0, 0, 0.25)]),
     ('08', 'L', [("Everything goes!", 1.0, 0, 0, 0)]),
     ('09', 'K', [("Is this... legal?", 1.0, 0, 0, 0)]),
     ('10', 'L', [("I just deliver!", 1.0, 0, 0, 0)])]
TR = {'00': ['Seviye atlayınca neden canın dolar?'], '01': ['Beni iyileştir!'], '02': ['Üç yüz seviye fişi.', 'Her biri bir saniye.', 'Yine.'],
      '03': ['Çünkü her iyileştirme bu minik hanım tarafından teslim edilir.'], '04': ['Önce gelen önce iyileşir!', 'Çekil yolumdan, kuş!'],
      '05': ['Pardon!', 'Geçiyorum!', 'İki fiş mi?'], '06': ['Ah.', 'Sensin.'], '07': ['Ahh.', 'Çok daha iyi.'], '08': ['Hepsi gidiyor!'],
      '09': ['Bu... yasal mı?'], '10': ['Ben sadece teslim ediyorum!']}
# Japanese version (30 Nov 2026, Enes: "benim ve Betul'un sesini klonlayarak japonca versiyonu"): per sentence (subtitle with kanji, kana for the
# clone). Chatterbox Multilingual was trained on kanji->hiragana text (pykakasi is NOT installed in the server Python), so the clone gets kana.
# '|' in a subtitle = forced row break.
JA = {'00': [('レベルアップで、|なぜ全回復するのか？', 'レベルアップで、なぜぜんかいふくするのか？')],
      '01': [('回復してくれ！', 'かいふくしてくれ！')],
      '02': [('レベルアップ伝票、|三百枚。', 'レベルアップでんぴょう、さんびゃくまい。'), ('一枚一秒。', 'いちまい、いちびょう。'), ('またこれ…', 'また、これ…')],
      '03': [('回復は全部、|この小さな配達員が|届けているからだ。', 'かいふくはぜんぶ、このちいさな はいたついんが、とどけているからだ。')],
      '04': [('先着順で回復！', 'せんちゃくじゅんで、かいふく！'), ('どいて、鳥！', 'どいて、とり！')],
      '05': [('ごめん！', 'ごめん！'), ('通りまーす！', 'とおりまーす！'), ('伝票が二枚？', 'でんぴょうが、にまい？')],
      '06': [('あ。', 'あっ。'), ('あんたね。', 'あんたね。')],
      '07': [('ふぅ…', 'ふぅ…'), ('生き返る。', 'いきかえる。')],
      '08': [('全部いっちゃえ！', 'ぜんぶ、いっちゃえ！')],
      '09': [('これって…|アリなのか？', 'これって…アリなのか？')],
      '10': [('私は届けるだけ！', 'わたしは、とどけるだけ！')]}
JA_SUB = {k: [a for a, _ in v] for k, v in JA.items()}
JA_EXAG = {'00': 0.45, '01': 0.65, '02': 0.4, '03': 0.4, '04': 0.65, '05': 0.65, '06': 0.4, '07': 0.4, '08': 0.65, '09': 0.5, '10': 0.6}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').replace('—', '-').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
EXAG = {'00': 0.45, '01': 0.65, '03': 0.4, '07': 0.4, '09': 0.5, '11': 0.6, '12': 0.65, '14': 0.4}
PLAN = {'00': [2.2], '01': [0.7], '02': [1.3, 0.9, 0.5], '03': [2.6], '04': [1.2, 1.0], '05': [0.5, 1.2, 0.8], '06': [0.4, 0.7], '07': [0.4, 0.8],
        '08': [1.0], '09': [1.1], '10': [0.9]}
PITCH = {'B': -5.0, 'L': 1.0, 'N': 0.0, 'K': 0.0}                  # Lumi: a little higher (palm-sized)
TEMPO = {'B': 0.93, 'L': 1.15, 'N': 1.08, 'K': 1.08}              # the clones talk slowly: ~35 s of speech would not fit 32-40 s
def refs_ja():
    """Japanese: no Japanese takes exist -> cross-lingual clone from the English refs (Enes) and voice/betul_ref.wav (Betul)"""
    out = os.path.join(REPO, 'tts', 'lf_refs')
    for spk in ('N', 'K', 'B'): shutil.copy(os.path.join(out, f'{spk}_en.wav'), os.path.join(out, f'{spk}_ja.wav')); print(spk, 'ja <- en')
    shutil.copy(os.path.join(REPO, 'voice', 'betul_ref.wav'), os.path.join(out, 'L_ja.wav')); print('L ja <- voice/betul_ref.wav')
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'lf_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in (('N', 'N'), ('K', 'K'), ('B', 'N')):
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
    own = os.path.join(REPO, 'tts', 'lf_own'); os.makedirs(own, exist_ok=True)
    for f in os.listdir(os.path.join(REPO, 'tts', 'lumi_own')): shutil.copy(os.path.join(REPO, 'tts', 'lumi_own', f), os.path.join(own, f[:2] + '_all.wav')); print('Lumi take', f)
def lines_json(lang):
    out = {}
    if lang == 'ja': return {k: dict(text=''.join(b for _, b in JA[k]), spk=s, exag=JA_EXAG[k]) for k, s, _ in D}   # Lumi too (Betul clone)
    for k, s, ss in D:
        if s == 'L': continue                                                       # Lumi's takes come from the Betul clone, not from clone_lines
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def pitch():
    import soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'lf'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        if s not in PITCH: continue
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = TEMPO.get(s, 1.0)
        z = emph.shape(y, PITCH[s], tp, 0.0); z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a / tp, 3), round(b / tp, 3), tx] for a, b, tx in J['sent'][k]]; J['dur'][k] = round(len(z) / sr, 2)
        print('pitch', k, s, PITCH[s], 'tempo', tp, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def tighten(max_gap=0.45, keep=0.32):
    import numpy as np, soundfile as sf
    out = os.path.join(multi.TTS_DIR, 'lf'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
# Japanese: sentence breaks read off the voiced segments of the picked takes (picks in <TTS_DIR>/lf_own/picks.json; the automatic
# char-length guess put '通りまーす！' on a 0.18 s blip). Only valid for those takes: re-check after re-cloning.
JA_SENT = {'02': [(0.0, 1.95), (2.0, 3.04), (3.06, None)], '05': [(0.0, 0.55), (0.57, 1.66), (1.72, None)], '07': [(0.0, 0.45), (0.47, None)]}
def ja_sent():
    jf = os.path.join(multi.TTS_DIR, 'lf', 'script.json'); J = json.load(open(jf))
    for k, v in JA_SENT.items():
        J['sent'][k] = [[a, J['dur'][k] if b is None else b, x[2]] for (a, b), x in zip(v, J['sent'][k])]; print('ja sent', k, J['sent'][k])
    json.dump(J, open(jf, 'w'), indent=1)
if __name__ == '__main__':
    if sys.argv[1] == 'refs': refs()
    elif sys.argv[1] == 'refs_ja': refs_ja()
    else:
        multi.main(D, VOICES, 'lf', {k: [a.replace('|', '') for a in v] for k, v in JA_SUB.items()} if os.environ.get('SUB_LANG') == 'ja' else TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': pitch(); tighten()
        if os.environ.get('SUB_LANG') == 'ja': ja_sent()
