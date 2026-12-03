"""Voice for "Why do games hide loot behind waterfalls?" (wf = waterfall chests, 3 Dec 2026). Brief: briefs/waterfall_chests.md (Claude).
English only. One voice: a deadpan nature-documentary narrator = Enes's CLONED voice (N narrator reference, calm, low).
The master runs 1.2x, so the 1x plan below is ~1.2x the brief's final slots.
  python tools/tts/wf.py refs
  <chatterbox python> tools/tts/clone_lines.py wf en --takes 4
  <chatterbox python> tools/tts/asr_check.py wf --pick
  python tools/tts/wf.py build own
  <chatterbox python> tools/tts/word_times.py wf"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'N': ('am_adam', 'en-us')}
D = [('00', 'N', [("Why do games hide loot behind waterfalls?", 1.0, 0, 0, 0)]),
     ('01', 'N', [("Every spring, treasure chests swim upstream to spawn.", 1.0, 0, 0, 0)]),
     ('02', 'N', [("This knight has not caught one in twelve years.", 1.0, 0, 0, 0)]),
     ('03', 'N', [("Only the strongest chests make it to the top.", 1.0, 0, 0, 0), ("Most do not.", 1.0, 0, 0, 0.35)]),
     ('04', 'N', [("Behind the water, they lay their gold.", 1.0, 0, 0, 0)]),
     ('05', 'N', [("Adventurers call this a secret area.", 1.0, 0, 0, 0)]),
     ('06', 'N', [("Never touch the eggs.", 1.0, 0, 0, 0)]),
     ('07', 'N', [("He finally caught one.", 1.0, 0, 0, 0), ("Or it caught him.", 1.0, 0, 0, 0.3)]),
     ('08', 'N', [("And the chests that never make it up the falls?", 1.0, 0, 0, 0)]),
     ('09', 'N', [("They become mimics.", 1.0, 0, 0, 0)])]
# deadpan documentary: calm, little exaggeration; the punchlines dry
EXAG = {'00': 0.5, '01': 0.4, '02': 0.4, '03': 0.4, '04': 0.4, '05': 0.35, '06': 0.45, '07': 0.4, '08': 0.4, '09': 0.45}
PLAN = {'00': [2.6], '01': [2.9], '02': [2.6], '03': [2.6, 0.9], '04': [2.3], '05': [2.2], '06': [1.4], '07': [1.3, 1.2],
        '08': [2.7], '09': [1.4]}
REF = {'N': 'N'}
LTEMPO = {'00': 1.05}
PAUSE = {'03': 0.3, '07': 0.25}
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'wf_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF.items():
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    """tempo per line + a beat before the second sentence (the punchline) of some lines"""
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'wf'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, 1.0)
        z = emph.shape(y, 0.0, tp, 0.0) if tp != 1.0 else y
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]
        if k in PAUSE and len(J['sent'][k]) > 1:
            m = 0.5 * (J['sent'][k][0][1] + J['sent'][k][1][0]); i = int(m * sr); ad = PAUSE[k]
            z = np.concatenate([z[:i], np.zeros(int(ad * sr)), z[i:]]); sf.write(f, z, sr)
            J['sent'][k] = [J['sent'][k][0]] + [[round(a_ + ad, 3), round(b_ + ad, 3), tx] for a_, b_, tx in J['sent'][k][1:]]
        J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, 'tempo', tp, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def plan():
    out = os.path.join(multi.TTS_DIR, 'wf'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, 'wf')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(name='wf'); treat()
