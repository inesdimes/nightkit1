"""Voice for "Why do games hide loot behind waterfalls?" - Lost and Found (lof, 3 Dec 2026). Brief: briefs/waterfall_lost_found.md.
N narrator = Betul's clone (her neutral take, vocal/betül's vocals/nötr.m4a; Enes 3 Dec: the narrator is Betul).
K knight = Enes's clone (tts/sp_refs/K_en.wav). Vain, dramatic, clumsy: high exaggeration on his outbursts.
The laugh (03) and the monkey noises (14) may be replaced by Enes's own takes later (own_prep --lines).
  python tools/tts/lof.py refs
  <chatterbox python> tools/tts/clone_lines.py lof en --takes 4
  <chatterbox python> tools/tts/asr_check.py lof --pick
  python tools/tts/lof.py build own
  <chatterbox python> tools/tts/word_times.py lof"""
import os, sys, json, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'N': ('af_heart', 'en-us'), 'K': ('am_adam', 'en-us')}
D = [('00', 'K', [("And stay down!", 1.0, 0, 0, 0)]),
     ('01', 'K', [("Level ninety-nine.", 1.0, 0, 0, 0), ("Finally.", 1.0, 0, 0, 0.2), ("Mine.", 1.0, 0, 0, 0.25)]),
     ('02', 'N', [("Why do games hide loot behind waterfalls?", 1.0, 0, 0, 0)]),
     ('03', 'K', [("Who's a shiny sword? You are!", 1.0, 0, 0, 0), ("Ha ha ha!", 1.0, 0, 0, 0.1)]),
     ('04', 'K', [("Noooooooo!", 1.0, 0, 0, 0)]),                                    # Enes 3 Dec: one long scream, not 'no no no'
     ('05', 'N', [("A level ninety-nine sword.", 1.0, 0, 0, 0), ("Gone in four seconds.", 1.0, 0, 0, 0.2)]),
     ('06', 'K', [("Come back! I just got you!", 1.0, 0, 0, 0)]),
     ('07', 'N', [("Rivers only flow one way.", 1.0, 0, 0, 0), ("Toward the waterfall.", 1.0, 0, 0, 0.25)]),
     ('08', 'K', [("Nope. Not for a sword.", 1.0, 0, 0, 0)]),
     ('09', 'K', [("It's a level ninety-nine sword, though.", 1.0, 0, 0, 0)]),
     ('10', 'K', [("Worth it!", 1.0, 0, 0, 0)]),            # Enes's own shout (tools/tts/lof_own.py)                               # shouted all the way down
     ('11', 'K', [("God damn!", 1.0, 0, 0, 0)]),
     ('12', 'N', [("The current carries everything behind the falls.", 1.0, 0, 0, 0)]),
     ('13', 'K', [("A secret area! I'm rich!", 1.0, 0, 0, 0)]),
     ('15', 'K', [("Wait. That's my shield.", 1.0, 0, 0, 0), ("And my helmet.", 1.0, 0, 0, 0.15), ("And... my tutorial stick?", 1.0, 0, 0, 0.2)]),
     ('18', 'K', [("Never letting you go again.", 1.0, 0, 0, 0)]),                  # ending A (Enes 3 Dec): he keeps the tutorial stick
     ('16', 'N', [("Most of the loot in this kingdom was his.", 1.0, 0, 0, 0)]),
     ('17', 'N', [("Games call it a secret area.", 1.0, 0, 0, 0), ("He calls it lost and found.", 1.0, 0, 0, 0.25)])]
EXAG = {'00': 0.9, '01': 0.7, '02': 0.5, '03': 0.85, '04': 1.3, '05': 0.5, '06': 0.9, '07': 0.5, '08': 0.6, '09': 0.65, '10': 1.4,
        '11': 0.85, '12': 0.5, '13': 1.0, '14': 1.0, '15': 0.55, '16': 0.5, '17': 0.5, '18': 0.55}
PLAN = {'00': [1.0], '01': [1.1, 0.6, 0.5], '02': [2.6], '03': [1.8, 0.9], '04': [2.0], '05': [1.5, 1.2], '06': [1.6], '07': [1.4, 1.1],
        '08': [1.4], '09': [1.9], '10': [1.8], '11': [0.8], '12': [2.4], '13': [2.0], '14': [1.4], '15': [1.3, 0.8, 1.4], '16': [2.2], '17': [1.6, 1.5], '18': [1.9]}
REF_SRC = {'N': "nötr.m4a"}
LTEMPO = {k: (1.06 if s == 'N' else 1.1) for k, s, _ in D}           # the clone reads slowly; the brief's 40 s budget is tight
LTEMPO.update({'03': 1.0, '04': 1.0, '10': 1.0, '11': 1.0, '13': 1.0})          # 03 (laugh), 04, 10, 13 = Enes's own takes (tools/tts/lof_own.py)
PAUSE = {'17': 0.15}
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', 'lof_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2', '-ar', '24000', '-ac', '1',
                        os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
    shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'K_en.wav'), os.path.join(out, 'K_en.wav')); print('K <- K (Enes)')
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'lof'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, 1.0)
        z = emph.shape(y, 0.0, tp, 0.0) if tp != 1.0 else y
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]
        if k in PAUSE and len(J['sent'][k]) > 1:
            for si in range(1, len(J['sent'][k])):
                m = 0.5 * (J['sent'][k][si - 1][1] + J['sent'][k][si][0]); i = int(m * sr); ad = PAUSE[k]
                z = np.concatenate([z[:i], np.zeros(int(ad * sr)), z[i:]])
                J['sent'][k] = J['sent'][k][:si] + [[round(a_ + ad, 3), round(b_ + ad, 3), tx] for a_, b_, tx in J['sent'][k][si:]]
            sf.write(f, z, sr)
        J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def plan():
    out = os.path.join(multi.TTS_DIR, 'lof'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, 'lof')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(max_gap=0.28, keep=0.16, name='lof'); treat()
