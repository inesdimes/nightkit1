"""Voice for "Why do invisible walls exist?" - Marcel, Part 1 (iw, 6 Dec 2026). Brief: briefs/invisible_wall.md.
NARRATOR ONLY (CODEX_RULES s.8.7): N = Enes's clone (his narrator ref tts/sp_refs/N_en.wav, approved "2b" settings), calm documentary
tone, a little pitying towards Marcel. Characters make only wordless sounds (SFX from examples/invisiblewall_sfx.py). The narrator never
asks a question (the A/B card does).
  python tools/tts/iw.py refs
  <chatterbox python> tools/tts/clone_lines.py iw en --takes 4
  <chatterbox python> tools/tts/asr_check.py iw --pick
  python tools/tts/iw.py build own
  <chatterbox python> tools/tts/word_times.py iw"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAME = 'iw'
VOICES = {'N': ('am_adam', 'en-us')}
D = [('00', 'N', [("You run for that castle.", 1.0, 0, 0, 0), ("The air punches you back.", 1.0, 0, 0, 0.3)]),
     ('01', 'N', [("Turns out, that's not a wall.", 1.0, 0, 0, 0), ("That's Marcel.", 1.0, 0, 0, 0.3)]),
     ('02', 'N', [("Behind him, the map isn't finished.", 1.0, 0, 0, 0), ("His only job: you never find out.", 1.0, 0, 0, 0.3)]),
     ('03', 'N', [("So you look for a gap.", 1.0, 0, 0, 0), ("Marcel follows.", 1.0, 0, 0, 0.25)]),
     ('04', 'N', [("You jump forty times.", 1.0, 0, 0, 0), ("He holds the ceiling.", 1.0, 0, 0, 0.25)]),
     ('05', 'N', [("You try a glitch from a forum.", 1.0, 0, 0, 0), ("He shakes.", 1.0, 0, 0, 0.25)]),
     ('06', 'N', [("You throw a bomb.", 1.0, 0, 0, 0), ("He boxes it.", 1.0, 0, 0, 0.25)]),
     ('07', 'N', [("Two hundred and twelve bonks.", 1.0, 0, 0, 0), ("You give up.", 1.0, 0, 0, 0.35)]),
     ('08', 'N', [("You finally reach the castle.", 1.0, 0, 0, 0)]),
     ('09', 'N', [("The castle reaches you first.", 1.0, 0, 0, 0)])]
# v2 (6 Dec night, Enes: the "own wall" ending felt unfinished, he picked ending B): Marcel takes a break, the knight runs through,
# the cardboard castle falls on him. Old 08 ("Marcel finally relaxes. On his own wall.") dropped.
EXAG = {'00': 0.5, '01': 0.5, '02': 0.45, '03': 0.45, '04': 0.5, '05': 0.5, '06': 0.5, '07': 0.4, '08': 0.55, '09': 0.5}
PLAN = {'00': [1.3, 1.4], '01': [1.5, 0.9], '02': [1.9, 2.0], '03': [1.3, 0.9], '04': [1.2, 1.2], '05': [1.6, 0.7], '06': [1.0, 0.9],
        '07': [1.7, 0.9], '08': [1.7], '09': [1.7]}
TEMPO = {'N': 1.0}
def refs():
    out = os.path.join(REPO, 'tts', NAME + '_refs'); os.makedirs(out, exist_ok=True)
    shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', 'N_en.wav'), os.path.join(out, 'N_en.wav')); print('N <- sp N (Enes narrator)')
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
            bh.tighten(max_gap=0.28, keep=0.16, name=NAME, skip=('00', '01', '02', '07', '08', '09')); treat()
