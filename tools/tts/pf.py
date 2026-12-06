"""Voice for "Why do enemies freeze when you pause?" - Hold Still, Part 1 (pf, 6 Dec 2026). Brief: briefs/pause_freeze.md.
NARRATOR ONLY (CODEX_RULES s.8.7): N = Betul's clone (her neutral take, vocal/betül's vocals/nötr.m4a), calm documentary tone, a little
pitying. Characters make only wordless sounds (SFX from examples/pausefreeze_sfx.py). The narrator never asks a question (the A/B card does).
  python tools/tts/pf.py refs
  <chatterbox python> tools/tts/clone_lines.py pf en --takes 4
  <chatterbox python> tools/tts/asr_check.py pf --pick
  python tools/tts/pf.py build own
  <chatterbox python> tools/tts/word_times.py pf"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAME = 'pf'
VOICES = {'N': ('af_heart', 'en-us')}
D = [('00', 'N', [("You hit pause.", 1.0, 0, 0, 0), ("If this goblin moves now, he's deleted.", 1.0, 0, 0, 0.3)]),
     ('01', 'N', [("Enemies don't freeze.", 1.0, 0, 0, 0), ("They hold still.", 1.0, 0, 0, 0.3)]),
     ('02', 'N', [("Move during pause, and you're gone.", 1.0, 0, 0, 0)]),
     ('03', 'N', [("Except the fly.", 1.0, 0, 0, 0), ("The fly isn't a monster.", 1.0, 0, 0, 0.3)]),
     ('04', 'N', [("So Grik holds his jump, while you sort your potions,", 1.0, 0, 0, 0)]),
     ('05', 'N', [("read every setting,", 1.0, 0, 0, 0)]),
     ('06', 'N', [("and go get a snack.", 1.0, 0, 0, 0)]),
     ('07', 'N', [("Thirty-eight minutes.", 1.0, 0, 0, 0), ("His arms are gone.", 1.0, 0, 0, 0.35)]),
     ('08', 'N', [("And the fly just landed.", 1.0, 0, 0, 0)]),
     ('09', 'N', [("Unpause, and he falls.", 1.0, 0, 0, 0), ("Keep him paused, and, well.", 1.0, 0, 0, 0.35)])]
EXAG = {'00': 0.5, '01': 0.45, '02': 0.5, '03': 0.45, '04': 0.45, '05': 0.4, '06': 0.45, '07': 0.5, '08': 0.55, '09': 0.5}
PLAN = {'00': [1.1, 2.3], '01': [1.3, 1.1], '02': [2.2], '03': [1.0, 1.5], '04': [3.0], '05': [1.1], '06': [1.2], '07': [1.6, 1.3],
        '08': [1.5], '09': [1.5, 1.8]}
REF_SRC = {'N': "nötr.m4a"}
TEMPO = {'N': 1.04}
def refs():
    src = os.path.join(REPO, 'vocal', "betül's vocals"); out = os.path.join(REPO, 'tts', NAME + '_refs'); os.makedirs(out, exist_ok=True)
    for spk, f in REF_SRC.items():
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(src, f), '-af', 'highpass=f=70,loudnorm=I=-20:TP=-2',
                        '-ar', '24000', '-ac', '1', os.path.join(out, f'{spk}_en.wav')], check=True); print(spk, '<-', f)
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    """tempo per speaker (the clone talks slowly)"""
    import soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, NAME); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = TEMPO.get(s, 1.0)
        z = emph.shape(y, 0.0, tp, 0.0) if tp != 1.0 else y
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]; J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, s, 'tempo', tp, '->', J['dur'][k])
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
            bh.tighten(max_gap=0.28, keep=0.16, name=NAME, skip=('00', '01', '03', '07', '09')); treat()
