"""Voice for QUEST EGG v3/v4 (qe, 2 Dec 2026). Sheet: briefs/quest_egg_voice_sheet.md (approved by Enes 2 Dec).
N = narrator, Betul's clone <- 'nötr.m4a' (13.9 s). M = the merchant, Enes's clone <- K ref -1 st. The knight is silent.
Steps: python tools/tts/qe.py refs / <chatterbox python> tools/tts/clone_lines.py qe en --takes 4 /
       <chatterbox python> tools/tts/asr_check.py qe --pick / python tools/tts/qe.py build own
TR: Enes records the lines himself (TR clone too artificial, 26 Nov)."""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {s: ('af_heart', 'en-us') for s in 'NM'}
_L = [('N', "You can't drop a quest item. Every player knows that rule.", 'Görev eşyası atılamaz. Bunu her oyuncu bilir.', 0.5, 3.4),
      ('N', "But this one is an egg. And the city gate closes at sunset.", 'Ama bu bir yumurta. Ve şehir kapısı gün batımında kapanıyor.', 0.55, 3.4),
      ('N', "He found it on a bridge.", 'Onu bir köprüde buldu.', 0.5, 1.5),
      ('N', "So he set it down and walked away. It didn't take the hint.", 'O da yere bıraktı ve yürüdü gitti. Yumurta bunu kabul etmedi.', 0.55, 3.6),
      ('N', "...and it's knocking.", '...ve içeriden tıklıyor.', 0.55, 1.3),
      ('M', "Ah, there it is! My egg!", 'Aa, işte burada! Benim yumurtam!', 0.7, 1.8),
      ('M', "It rolled off my cart this morning.", 'Bu sabah arabamdan düşmüş.', 0.55, 2.0),
      ('M', "I'll take it from here, sir.", 'Gerisini ben hallederim, efendim.', 0.55, 1.6),
      ('N', "Quest items only stay with their real owner.", 'Görev eşyaları sadece gerçek sahibinde kalır.', 0.5, 2.6),
      ('M', "It's... a very loyal egg.", '...Çok sadık bir yumurta.', 0.55, 1.8),
      ('M', "Nope!", 'Yok, ben kaçtım!', 0.8, 0.6),
      ('N', "The real owner had come looking.", 'Gerçek sahibi onu aramaya gelmişti.', 0.5, 2.0),
      ('N', "She called twice. The egg answered twice.", 'İki kez seslendi. Yumurta iki kez cevap verdi.', 0.5, 2.8),
      ('N', "One step from finishing the quest... and then the sunset bell rang.", 'Görevi bitirmeye bir adım kalmıştı... ve gün batımı çanı çaldı.', 0.55, 4.0),
      ('N', "He could still make it inside. Alone.", 'Hâlâ içeri yetişebilirdi. Tek başına.', 0.5, 2.4),
      ('N', "Quest failed. But now he knew the owner.", 'Görev başarısız. Ama artık sahibini biliyordu.', 0.5, 2.6),
      ('N', "Her nest was across the old bridge. Half of it was gone.", 'Yuvası eski köprünün karşısındaydı. Köprünün yarısı yoktu.', 0.5, 3.4),
      ('N', "Good thing a knight's shield is basically a plank.", 'Neyse ki şövalye kalkanı aslında bir tahta.', 0.55, 2.8),
      ('N', "You can't drop a quest item...", 'Görev eşyası atılamaz...', 0.5, 1.8),
      ('N', "...but you can give it back.", '...ama sahibine geri verilebilir.', 0.55, 1.8),
      ('N', "Of course, in an RPG, every finished quest starts a new one.", "Tabii, RPG'de biten her görev yenisini başlatır.", 0.55, 3.6),
      # v4 (2 Dec, Enes's notes): the flashback / now cards spoken, the title spoken, the card lines apart, the merchant's two silent boxes voiced
      ('N', "Earlier that day.", 'Aynı günün sabahı.', 0.5, 1.2),
      ('N', "Back to now.", 'Şimdiye dönelim.', 0.5, 1.0),
      ('N', "Return to owner.", 'Sahibine geri ver.', 0.5, 1.1),
      ('N', "Owner... unknown.", 'Sahibi... bilinmiyor.', 0.5, 1.4),
      ('N', "Why can't you drop quest items?", 'Görev eşyaları neden atılamaz?', 0.55, 1.8),
      ('M', "Pleasure doing business!", 'Sizinle iş yapmak bir zevkti!', 0.7, 1.5),
      ('N', "The owner flew off... and the gate was closing.", 'Sahibi uçup gitti... ve kapı kapanıyordu.', 0.55, 2.8),
      ('M', "The gate opens at dawn, sir!", 'Kapı şafakta açılır, efendim!', 0.6, 1.7)]
D = [(f'{i:02d}', s, [(en, 1.0, 0, 0, 0)]) for i, (s, en, tr, ex, pl) in enumerate(_L)]
TR = {f'{i:02d}': [tr] for i, (s, en, tr, ex, pl) in enumerate(_L)}
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').replace('â', 'A').upper()
TR_SUB = {k: [tr_upper(x) for x in v] for k, v in TR.items()}
DUP = {}
EXAG = {f'{i:02d}': ex for i, (s, en, tr, ex, pl) in enumerate(_L)}
PLAN = {f'{i:02d}': [pl] for i, (s, en, tr, ex, pl) in enumerate(_L)}
REF_SRC = {'N': "nötr.m4a"}
PITCH = {'N': 0.0, 'M': -1.0}
TEMPO = {'N': 1.03, 'M': 1.0}
LTEMPO = {}
PAUSE = {}
GAME = set()
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 'qe_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1',
                        os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
    shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'K_en.wav'), os.path.join(out, 'M_en.wav')); print('M <- K (Enes)')
def lines_json(lang):
    out = {}
    for k, s, ss in D:
        if k in DUP: continue                                                       # copies of 02 / 05 / 08 (nl.py dup)
        txt = ' '.join(TR[k]) if lang == 'tr' else ' '.join(x[0] for x in ss)
        out[k] = dict(text=txt, spk=s, exag=EXAG.get(k, 0.5))
    return out
def dup():
    own = os.path.join(multi.TTS_DIR, 'qe_own')
    for k, src in DUP.items(): shutil.copy(os.path.join(own, src + '_all.wav'), os.path.join(own, k + '_all.wav')); print(k, '<-', src)
def treat():
    """pitch + tempo per speaker, game EQ on NPC lines, cave reverb on the dragon"""
    import numpy as np, soundfile as sf, emph, subprocess, tempfile
    out = os.path.join(multi.TTS_DIR, 'qe'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
        z = emph.shape(y, PITCH.get(s, 0.0), tp, 0.0)
        if s in GAME:
            p = os.path.join(tempfile.gettempdir(), 'qe_g_in.wav'); q = os.path.join(tempfile.gettempdir(), 'qe_g_out.wav'); sf.write(p, z, sr)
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
    out = os.path.join(multi.TTS_DIR, 'qe'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
        multi.main(D, VOICES, 'qe', TR)
        if len(sys.argv) > 2 and sys.argv[2] == 'own' and os.environ.get('SUB_LANG') != 'tr': tighten(); treat()
