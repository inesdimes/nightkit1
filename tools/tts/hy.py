"""Voice for "Why do villagers let you loot their houses?" - Help Yourself (hy, 4 Dec 2026). Brief: briefs/village_loot.md (v2).
N narrator = Betul's clone (her neutral take, vocal/betül's vocals/nötr.m4a).
W old woman = Betul's clone, her ELDER WOMAN take: sick + feeble in 01, warm + healthy in 08 (exaggeration does the change).
K knight = Enes's clone (tts/sp_refs/K_en.wav): greedy and loud first, then drained (05, 07, 10 slower + flat).
Hiccups, sneezes and the child's laugh are SFX, not voice.
The master runs 1.2x, so the 1x plan below is ~1.2x the brief's final slots.
  python tools/tts/hy.py refs
  <chatterbox python> tools/tts/clone_lines.py hy en --takes 4
  <chatterbox python> tools/tts/asr_check.py hy --pick
  python tools/tts/hy.py build own
  <chatterbox python> tools/tts/word_times.py hy"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'N': ('af_heart', 'en-us'), 'W': ('af_sarah', 'en-us'), 'K': ('am_adam', 'en-us')}
D = [('00', 'N', [("Why do villagers let you loot their houses?", 1.0, 0, 0, 0)]),
     ('01', 'W', [("Help yourself, dear!", 1.0, 0, 0, 0)]),                              # sick, feeble
     ('02', 'K', [("Free stuff!", 1.0, 0, 0, 0), ("Best village ever!", 1.0, 0, 0, 0.1)]),
     ('03', 'N', [("Everything in this village is cursed.", 1.0, 0, 0, 0), ("And cursed items can't be thrown away.", 1.0, 0, 0, 0.2),
                  ("But they can be stolen.", 1.0, 0, 0, 0.3)]),
     ('04', 'K', [("Mine.", 1.0, 0, 0, 0), ("Mine.", 1.0, 0, 0, 0.15), ("Also mine!", 1.0, 0, 0, 0.15)]),
     ('05', 'K', [("I feel... great!", 1.0, 0, 0, 0)]),                                  # drained, says the opposite
     ('06', 'K', [("Oh, so cute!", 1.0, 0, 0, 0)]),
     ('07', 'K', [("Oh no.", 1.0, 0, 0, 0)]),
     ('08', 'W', [("Your turn, dear.", 1.0, 0, 0, 0)]),                                  # healthy, warm, a hero again
     ('09', 'N', [("Every villager here was a hero once.", 1.0, 0, 0, 0)]),
     ('10', 'K', [("Help yourself!", 1.0, 0, 0, 0)])]                                    # sick in her chair, weak smile
EXAG = {'00': 0.5, '01': 0.4, '02': 0.9, '03': 0.5, '04': 0.8, '05': 0.35, '06': 0.7, '07': 0.3, '08': 0.55, '09': 0.55, '10': 0.3}
PLAN = {'00': [2.7], '01': [1.6], '02': [1.0, 1.3], '03': [2.0, 2.2, 1.4], '04': [0.5, 0.5, 0.9], '05': [1.6], '06': [1.0], '07': [0.9],
        '08': [1.4], '09': [2.2], '10': [1.3]}
REF_SRC = {'N': "nötr.m4a", 'W': "elder woman.m4a"}         # Betul's style takes
REF_SP = {'K': 'K'}                                          # Enes's clone ref in tts/sp_refs
PITCH = {}
TEMPO = {'N': 1.06, 'K': 1.1, 'W': 1.0}
LTEMPO = {'05': 1.0, '07': 1.0, '10': 1.0}                   # the drained knight: no speed-up
PAUSE = {}
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 'hy_refs'); os.makedirs(out, exist_ok=True)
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
    out = os.path.join(multi.TTS_DIR, 'hy'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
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
    out = os.path.join(multi.TTS_DIR, 'hy'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, 'hy')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(max_gap=0.28, keep=0.16, name='hy', skip=('05',)); treat()
