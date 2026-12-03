"""Voice for "Why do fights block fast travel?" (ft = fast travel, 3 Dec 2026). Brief: briefs/fast_travel_combat.md (Codex).
English only. Both voices are Enes's CLONE (brief: "Iki karakterin sesi Enes"):
  K knight (narrates in the first person + speaks line 07 in the scene) <- tts/sp_refs/K_en.wav
  T troll (06, 11)                                                      <- tts/sp_refs/B_en.wav, pitched down TROLL_ST (Bridge Troll recipe)
The master runs 1.2x, so the 1x plan below is ~1.2x the brief's final slots.
  python tools/tts/ft.py refs
  <chatterbox python> tools/tts/clone_lines.py ft en --takes 4
  <chatterbox python> tools/tts/asr_check.py ft --pick
  python tools/tts/ft.py build own
  <chatterbox python> tools/tts/word_times.py ft"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us'), 'T': ('bm_george', 'en-gb')}
D = [('00', 'K', [("Why do fights block fast travel?", 1.0, 0, 0, 0)]),
     ('01', 'K', [("Home in one jump.", 1.0, 0, 0, 0)]),
     ('02', 'K', [("The gate saw both of us.", 1.0, 0, 0, 0)]),
     ('03', 'K', [("That was the last stone back to shore.", 1.0, 0, 0, 0)]),
     ('04', 'K', [("I raised my shield.", 1.0, 0, 0, 0), ("He reached around it.", 1.0, 0, 0, 0.2)]),
     ('05', 'K', [("I took it from his toll post.", 1.0, 0, 0, 0)]),
     ('06', 'T', [("My son made that.", 1.0, 0, 0, 0)]),
     ('07', 'K', [("Take it.", 1.0, 0, 0, 0), ("We can still make it.", 1.0, 0, 0, 0.2)]),
     ('08', 'K', [("He lowered his club.", 1.0, 0, 0, 0), ("The gate opened.", 1.0, 0, 0, 0.2)]),
     ('09', 'K', [("It had room for both of us.", 1.0, 0, 0, 0)]),
     ('10', 'K', [("For once, he caught me before I hit the ground.", 1.0, 0, 0, 0)]),
     ('11', 'T', [("Next time, just ask for a ride.", 1.0, 0, 0, 0)])]
# delivery: the knight runs and is out of breath at first, then warm; the troll is short, low, direct
EXAG = {'00': 0.6, '01': 0.6, '02': 0.55, '03': 0.55, '04': 0.5, '05': 0.45, '06': 0.4, '07': 0.55, '08': 0.5, '09': 0.5, '10': 0.5, '11': 0.45}
PLAN = {'00': [2.2], '01': [1.3], '02': [1.6], '03': [2.2], '04': [1.3, 1.3], '05': [1.8], '06': [1.4], '07': [0.7, 1.3],
        '08': [1.3, 1.1], '09': [1.7], '10': [2.7], '11': [2.1]}
REF = {'K': 'K', 'T': 'B'}
TROLL_ST = -2.0
LTEMPO = {'00': 1.05}
PAUSE = {'04': 0.15, '08': 0.15}
def refs():
    src = os.path.join(REPO, 'tts', 'sp_refs'); out = os.path.join(REPO, 'tts', 'ft_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF.items():
        shutil.copy(os.path.join(src, f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s)
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def treat():
    """tempo per line, troll pitch, a breath between the two sentences of some lines"""
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, 'ft'); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, 1.0); st = TROLL_ST if s == 'T' else 0.0
        z = emph.shape(y, st, tp, 0.0) if (tp != 1.0 or st) else y
        z = z / max(1e-9, abs(z).max()) * 0.95; sf.write(f, z, sr)
        J['sent'][k] = [[round(a_ / tp, 3), round(b_ / tp, 3), tx] for a_, b_, tx in J['sent'][k]]
        if k in PAUSE and len(J['sent'][k]) > 1:
            m = 0.5 * (J['sent'][k][0][1] + J['sent'][k][1][0]); i = int(m * sr); ad = PAUSE[k]
            z = np.concatenate([z[:i], np.zeros(int(ad * sr)), z[i:]]); sf.write(f, z, sr)
            J['sent'][k] = [J['sent'][k][0]] + [[round(a_ + ad, 3), round(b_ + ad, 3), tx] for a_, b_, tx in J['sent'][k][1:]]
        J['dur'][k] = round(len(z) / sr, 2)
        print('treat', k, 'tempo', tp, 'st', st, '->', J['dur'][k])
    json.dump(J, open(jf, 'w'), indent=1)
def plan():
    """script.json from the planned lengths (no audio) so the picture can be staged before the voice exists"""
    out = os.path.join(multi.TTS_DIR, 'ft'); os.makedirs(out, exist_ok=True); dur = {}; txt = {}; sent = {}; spk = {}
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
        multi.main(D, VOICES, 'ft')
        if len(sys.argv) > 2 and sys.argv[2] == 'own':
            import bh
            bh.tighten(name='ft'); treat()
