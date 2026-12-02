"""Voice for "Why Do Skeleton Archers Never Run Out of Arrows?" (sa = skeleton archer, 2 Dec 2026). Brief: briefs/skeleton_archer.md.
English only. One voice: the knight tells what happened to him = Enes's CLONED voice (K reference). The master runs 1.2x (v3; v1/v2 were 1.1x).
  python tools/tts/sa.py refs
  <chatterbox python> tools/tts/clone_lines.py sa en --takes 4
  <chatterbox python> tools/tts/asr_check.py sa --pick
  python tools/tts/sa.py build own
  <chatterbox python> tools/tts/word_times.py sa"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us')}
D = [('q', 'K', [("Why do skeleton archers never run out of arrows?", 1.0, 0, 0, 0)]),      # v2 (Enes 2 Dec): the title question first
     ('00', 'K', [("His quiver was empty.", 1.0, 0, 0, 0), ("So what just hit my shield?", 1.0, 0, 0, 0.2)]),
     ('01', 'K', [("I was halfway across with one hit point left.", 1.0, 0, 0, 0), ("Surely he'd stop shooting now.", 1.0, 0, 0, 0.2)]),
     ('02', 'K', [("He didn't need a quiver.", 1.0, 0, 0, 0), ("He was making arrows out of his own ribs.", 1.0, 0, 0, 0.2)]),
     ('03', 'K', [("I still had to cross that bridge.", 1.0, 0, 0, 0), ("So I let the shield take every shot.", 1.0, 0, 0, 0.2)]),
     ('04', 'K', [("The next arrow would go through.", 1.0, 0, 0, 0), ("I saw him reach for his last one.", 1.0, 0, 0, 0.2)]),
     ('05', 'K', [("He had one last shot.", 1.0, 0, 0, 0)]),
     ('06', 'K', [("It was load-bearing.", 1.0, 0, 0, 0)])]
EXAG = {'q': 0.5, '00': 0.55, '01': 0.5, '02': 0.55, '03': 0.5, '04': 0.5, '05': 0.45, '06': 0.4}
# planned sentence lengths in seconds at 1x (~2.7 words/s calm, dry read; the master is 1.2x)
PLAN = {'q': [2.6], '00': [1.4, 1.5], '01': [2.4, 1.7], '02': [1.5, 2.3], '03': [1.6, 2.0], '04': [1.6, 1.9], '05': [1.3], '06': [1.4]}
REF = {'K': 'K'}
TEMPO = {'K': 1.0}
LTEMPO = {'q': 1.08, '06': 0.92}                       # the punchline a touch slower
PAUSE = {'00': 0.2, '02': 0.25}
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'sa_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF.items():
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    """tempo per line + a breath between the two sentences of some lines"""
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'sa'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0))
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
    """script.json from the planned lengths (no audio) so the picture can be staged before the voice exists"""
    out = os.path.join(multi.TTS_DIR, 'sa'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, 'sa')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(name='sa'); treat()
