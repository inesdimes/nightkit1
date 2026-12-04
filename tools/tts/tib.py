"""Voice for "Why do dungeons always have lit torches?" - Tibs the Lamplighter (tib, 4 Dec 2026). Brief: briefs/dungeon_torches.md (v2).
N narrator = Betul's clone (her neutral take, vocal/betül's vocals/nötr.m4a).
G Tibs (goblin) = Betul's clone (Enes 4 Dec: "Tibs'in sesinde Betül klonu olsun"), her CHILD take, pitched up G_ST + quick (small, breathless).
K knight = Enes's clone (tts/sp_refs/K_en.wav).
B boss = Enes's clone (tts/sp_refs/B_en.wav) pitched DOWN B_ST, a bit slower (big, grumpy manager).
The master runs 1.2x, so the 1x plan below is ~1.2x the brief's final slots.
  python tools/tts/tib.py refs
  <chatterbox python> tools/tts/clone_lines.py tib en --takes 4
  <chatterbox python> tools/tts/asr_check.py tib --pick
  python tools/tts/tib.py build own
  <chatterbox python> tools/tts/word_times.py tib"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'N': ('af_heart', 'en-us'), 'G': ('af_sky', 'en-us'), 'K': ('am_adam', 'en-us'), 'B': ('bm_george', 'en-gb')}
D = [('00', 'N', [("Why do dungeons always have lit torches?", 1.0, 0, 0, 0)]),
     ('01', 'K', [("Every torch lights up right when I get here.", 1.0, 0, 0, 0), ("He knows I'm coming.", 1.0, 0, 0, 0.3)]),   # whispered
     ('02', 'N', [("He doesn't.", 1.0, 0, 0, 0), ("Tibs does.", 1.0, 0, 0, 0.25)]),
     ('03', 'G', [("Light, run.", 1.0, 0, 0, 0), ("Light, run.", 1.0, 0, 0, 0.15)]),
     ('04', 'N', [("Heroes never bring a light.", 1.0, 0, 0, 0), ("So every dungeon hires a goblin to run ahead.", 1.0, 0, 0, 0.2)]),
     ('05', 'K', [("Boss room!", 1.0, 0, 0, 0), ("Let's go!", 1.0, 0, 0, 0.1)]),
     ('06', 'G', [("No no no!", 1.0, 0, 0, 0), ("Walk!", 1.0, 0, 0, 0.05), ("Walk!", 1.0, 0, 0, 0.05)]),
     ('07', 'N', [("Heroes never walk either.", 1.0, 0, 0, 0)]),
     ('08', 'B', [("Tibs?", 1.0, 0, 0, 0), ("Tibs!", 1.0, 0, 0, 0.35), ("I can't see!", 1.0, 0, 0, 0.1)]),
     ('09', 'G', [("Last match...", 1.0, 0, 0, 0)]),
     ('10', 'B', [("Tibs!", 1.0, 0, 0, 0), ("My entrance!", 1.0, 0, 0, 0.1)]),
     ('11', 'G', [("He... was... early.", 1.0, 0, 0, 0)]),                         # panting, points at the knight
     ('12', 'B', [("From the top.", 1.0, 0, 0, 0)]),
     ('13', 'G', [("And walk!", 1.0, 0, 0, 0)])]
EXAG = {'00': 0.5, '01': 0.35, '02': 0.5, '03': 0.7, '04': 0.5, '05': 1.1, '06': 1.2, '07': 0.55, '08': 0.9, '09': 0.6, '10': 1.0,
        '11': 0.7, '12': 0.5, '13': 0.9}
PLAN = {'00': [2.6], '01': [2.2, 1.1], '02': [0.8, 0.9], '03': [0.8, 0.8], '04': [1.6, 2.6], '05': [0.8, 0.8], '06': [0.9, 0.5, 0.6],
        '07': [1.5], '08': [0.6, 0.6, 0.9], '09': [1.1], '10': [0.6, 1.0], '11': [1.8], '12': [1.0], '13': [0.9]}
REF_SRC = {'N': "nötr.m4a", 'G': "child.m4a"}              # Betul's style takes
REF_SP = {'K': 'K', 'B': 'B'}                                # Enes's clone refs in tts/sp_refs
G_ST, B_ST = 1.5, -4.0
PITCH = {'G': G_ST, 'B': B_ST}
TEMPO = {'N': 1.06, 'K': 1.1, 'G': 1.12, 'B': 0.95}
LTEMPO = {}                                                  # per-line override
PAUSE = {'02': 0.15}
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 'tib_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1',
                        os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
    for spk, s in REF_SP.items():
        shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s, '(Enes)')
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    """tempo + pitch per speaker, an extra breath between the sentences of some lines"""
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'tib'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0)); st = PITCH.get(s, 0.0)
        z = emph.shape(y, st, tp, 0.0) if (tp != 1.0 or st) else y
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]
        if k in PAUSE and len(J['sent'][k]) > 1:
            for si in range(1, len(J['sent'][k])):
                m = 0.5 * (J['sent'][k][si - 1][1] + J['sent'][k][si][0]); i = int(m * sr); ad = PAUSE[k]
                z = np.concatenate([z[:i], np.zeros(int(ad * sr)), z[i:]])
                J['sent'][k] = J['sent'][k][:si] + [[round(a_ + ad, 3), round(b_ + ad, 3), tx] for a_, b_, tx in J['sent'][k][si:]]
            sf.write(f, z, sr)
        J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, s, 'tempo', tp, 'st', st, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def plan():
    """script.json from the planned lengths (no audio) so the picture can be staged before the voice exists"""
    out = os.path.join(multi.TTS_DIR, 'tib'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
    for k, s, ss in D:
        pos = 0.0; sent[k] = []
        for (tx, *_, pause), d in zip(ss, PLAN[k]): pos += pause; sent[k].append([round(pos, 3), round(pos + d, 3), tx]); pos += d
        dur[k] = round(pos, 2); txt[k] = ' '.join(x[0] for x in ss); spk[k] = s
    json.dump({'text': txt, 'dur': dur, 'sent': sent, 'spk': spk, 'planned': True}, open(os.path.join(out, 'script.json'), 'w'), indent=1)
    print('planned', dur)
if __name__ == '__main__':
    if sys.argv[1] == 'refs': refs()
    elif sys.argv[1] == 'plan': plan()
    else:
        multi.main(D, VOICES, 'tib')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(max_gap=0.28, keep=0.16, name='tib', skip=('11',)); treat()
