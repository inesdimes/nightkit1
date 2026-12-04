"""Voice for "Why do enemies give up chasing you?" - Not Past the Line (gorm, 4 Dec 2026). Brief: briefs/gorm_line.md.
K knight = Enes's clone (tts/sp_refs/K_en.wav): out of breath at 1 HP, then cocky, then small ("Oh no.").
G Gorm (young ogre) = Enes's clone (tts/sp_refs/B_en.wav) pitched DOWN G_ST: big but childish (sulky "So close!", tiny "Stay inside it, Mama.").
M Mama (4.6 m ogre mother) = Betul's clone, her WARM take, pitched down M_ST + slower: calm, heavy, loving, scary.
The master runs 1.2x, so the 1x plan below is ~1.2x the brief's final slots.
  python tools/tts/gorm.py refs
  <chatterbox python> tools/tts/clone_lines.py gorm en --takes 4
  <chatterbox python> tools/tts/asr_check.py gorm --pick
  python tools/tts/gorm.py build own
  <chatterbox python> tools/tts/word_times.py gorm"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us'), 'G': ('bm_george', 'en-gb'), 'M': ('af_sarah', 'en-us')}
D = [('00', 'K', [("Why do enemies give up chasing you?!", 1.0, 0, 0, 0)]),                     # running, out of breath
     ('01', 'K', [("This guy chased me across the whole map!", 1.0, 0, 0, 0)]),
     ('02', 'G', [("So close!", 1.0, 0, 0, 0)]),                                                # sulky
     ('03', 'K', [("Wait...", 1.0, 0, 0, 0), ("you were winning!", 1.0, 0, 0, 0.15)]),
     ('04', 'G', [("I can't.", 1.0, 0, 0, 0), ("Not past the line.", 1.0, 0, 0, 0.2)]),            # walking away, not looking back
     ('05', 'K', [("A curse?", 1.0, 0, 0, 0), ("Some kind of magic?", 1.0, 0, 0, 0.2)]),
     ('06', 'G', [("Worse.", 1.0, 0, 0, 0)]),                                                   # slurping
     ('07', 'G', [("Not.", 1.0, 0, 0, 0), ("Past.", 1.0, 0, 0, 0.2), ("The line.", 1.0, 0, 0, 0.2)]),   # through his teeth
     ('08', 'K', [("Says who?", 1.0, 0, 0, 0)]),                                                # cocky grin
     ('09', 'M', [("Gormy!", 1.0, 0, 0, 0), ("What did I say about the line?", 1.0, 0, 0, 0.2)]),
     ('10', 'G', [("Stay inside it, Mama.", 1.0, 0, 0, 0)]),                                    # tiny, ashamed
     ('11', 'M', [("Past the line, heroes come back.", 1.0, 0, 0, 0), ("With friends.", 1.0, 0, 0, 0.3)]),
     ('12', 'M', [("But this one...", 1.0, 0, 0, 0), ("is on our side.", 1.0, 0, 0, 0.3)]),
     ('13', 'G', [("Thanks, Mama!", 1.0, 0, 0, 0)]),                                            # happy grin
     ('14', 'K', [("Oh no.", 1.0, 0, 0, 0)])]
EXAG = {'00': 0.9, '01': 0.8, '02': 0.8, '03': 0.6, '04': 0.4, '05': 0.6, '06': 0.4, '07': 0.8, '08': 0.7, '09': 0.7, '10': 0.3,
        '11': 0.45, '12': 0.5, '13': 0.9, '14': 0.3}
PLAN = {'00': [2.8], '01': [2.2], '02': [0.9], '03': [0.6, 1.0], '04': [0.7, 1.2], '05': [0.8, 1.2], '06': [0.7], '07': [0.5, 0.5, 0.7],
        '08': [0.8], '09': [0.7, 1.6], '10': [1.4], '11': [2.0, 0.9], '12': [1.0, 1.1], '13': [1.0], '14': [0.8]}
REF_SRC = {'M': "warm.m4a"}                                  # Betul's style take
REF_SP = {'K': 'K', 'G': 'B'}                                # Enes's clone refs in tts/sp_refs
G_ST, M_ST = -3.0, -2.5
PITCH = {'G': G_ST, 'M': M_ST}
TEMPO = {'K': 1.1, 'G': 1.0, 'M': 0.95}
LTEMPO = {'10': 1.1, '14': 1.0}                              # per-line override
PAUSE = {'07': 0.15}
NAME = 'gorm'
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', NAME + '_refs'); os.makedirs(out, exist_ok=True)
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
    out = os.path.join(multi.TTS_DIR, NAME); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
    out = os.path.join(multi.TTS_DIR, NAME); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, NAME)
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(max_gap=0.28, keep=0.16, name=NAME, skip=('07',)); treat()
