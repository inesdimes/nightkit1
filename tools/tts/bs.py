"""Voice for "Why do dungeons have a shop before the boss?" - Ten Potions (bs, 5 Dec 2026). Brief: briefs/boss_shop.md.
K knight   = Enes's clone (tts/sp_refs/K_en.wav): weak at HP 12, cocky after the potion, deadpan "Nice mustache", outraged at the end.
M merchant = Enes's clone (tts/sp_refs/B_en.wav) pitched UP M_ST: the boss's fake, sweet, nasal shop voice; more out of breath each loop.
B boss     = the same clone pitched DOWN B_ST: his real voice (panting on the throne, a low whisper to the camera).
M and B are the same actor on purpose (that is the joke).
The plan below is 1x build seconds (the brief's final seconds x 1.2).
  python tools/tts/bs.py refs
  python tools/tts/bs.py plan                    # script.json from PLAN, so the picture can be staged before the voice exists
  <chatterbox python> tools/tts/clone_lines.py bs en --takes 4
  <chatterbox python> tools/tts/asr_check.py bs --pick
  python tools/tts/bs.py build own
  <chatterbox python> tools/tts/word_times.py bs"""
import os, sys, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICES = {'K': ('am_adam', 'en-us'), 'M': ('bm_george', 'en-gb'), 'B': ('bm_george', 'en-gb')}
D = [('00', 'K', [("Why do dungeons have a shop right before the boss?", 1.0, 0, 0, 0)]),        # staggering in, HP 12
     ('01', 'M', [("Welcome, hero!", 1.0, 0, 0, 0), ("Potion?", 1.0, 0, 0, 0.22), ("Only one hundred gold!", 1.0, 0, 0, 0.22)]),  # sweet seller
     ('02', 'K', [("Best shop ever.", 1.0, 0, 0, 0)]),                                          # HP 100, cocky
     ('03', 'B', [("You dare...", 1.0, 0, 0, 0), ("challenge...", 1.0, 0, 0, 0.2), ("me?", 1.0, 0, 0, 0.2)]),   # panting on the throne
     ('04', 'K', [("Nice mustache.", 1.0, 0, 0, 0)]),                                        # deadpan, squinting
     ('05', 'M', [("Welcome back, hero!", 1.0, 0, 0, 0), ("Potion?", 1.0, 0, 0, 0.45)]),        # out of breath, moustache crooked
     ('06', 'B', [("Every hero dies here ten times.", 1.0, 0, 0, 0), ("That's ten potions.", 1.0, 0, 0, 0.3)]),  # whisper to the camera
     ('07', 'M', [("Welcome back!", 1.0, 0, 0, 0)]),                                            # tired
     ('08', 'M', [("Welcome back.", 1.0, 0, 0, 0)]),                                       # exhausted
     ('09', 'K', [("Hey!", 1.0, 0, 0, 0), ("That's MY gold!", 1.0, 0, 0, 0.1)]),                 # outraged
     ('10', 'M', [("Only one hundred gold!", 1.0, 0, 0, 0)])]                                   # sweet again (the loop line)
EXAG = {'00': 0.7, '01': 0.8, '02': 0.7, '03': 0.8, '04': 0.35, '05': 0.6, '06': 0.35, '07': 0.6, '08': 0.45, '09': 0.9, '10': 0.9}
PLAN = {'00': [2.7], '01': [1.0, 0.6, 1.4], '02': [1.0], '03': [0.8, 0.8, 0.4], '04': [1.2], '05': [1.8, 0.6], '06': [1.9, 1.3],
        '07': [0.8], '08': [1.4], '09': [0.4, 1.0], '10': [1.4]}
REF_SP = {'K': 'K', 'M': 'K', 'B': 'B'}                      # Enes's clone refs in tts/sp_refs
# v2 (5 Dec, Enes: "the merchant lines sound very artificial"): the merchant is now cloned from Enes's brighter K reference (~200 Hz),
# one sentence per take (tts/bs_own/<key>_<i>.wav, no "..." in the text) and lifted only +2 st with the FORMANTS PRESERVED
# (v1 = B ref + 5 st formant-shifted rubberband = chipmunk timbre). Line 04 lost its leading "..." (Chatterbox said "Nis").
M_ST, B_ST = 2.0, -4.0
FORMANT = {'M'}                                              # speakers pitched with rubberband formant=preserved
PITCH = {'M': M_ST, 'B': B_ST}
TEMPO = {'K': 1.05, 'M': 1.05, 'B': 0.97}
LTEMPO = {'06': 0.95, '08': 0.95}                            # per-line override (the whisper, the exhausted one)
PAUSE = {'03': 0.15}
NAME = 'bs'
def refs():
    out = os.path.join(REPO, 'tts', NAME + '_refs'); os.makedirs(out, exist_ok=True)
    for spk, s in REF_SP.items():
        shutil.copy(os.path.join(REPO, 'tts', 'sp_refs', f'{s}_en.wav'), os.path.join(out, f'{spk}_en.wav')); print(spk, '<-', s, '(Enes)')
def lines_json(lang):
    return {k: dict(text=' '.join(x[0] for x in ss), spk=s, exag=EXAG.get(k, 0.5)) for k, s, ss in D}
def shape_fp(y, sr, st, tp):
    """pitch + tempo with the formants preserved (a lifted voice without the chipmunk timbre)"""
    import subprocess, tempfile, soundfile as sf
    p = os.path.join(tempfile.gettempdir(), 'bs_fp_in.wav'); q = os.path.join(tempfile.gettempdir(), 'bs_fp_out.wav'); sf.write(p, y, sr)
    af = f"rubberband=pitch={2 ** (st / 12):.4f}:tempo={tp:.4f}:formant=preserved:transients=smooth:window=long"
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', af, '-ar', str(sr), '-ac', '1', q], check=True)
    return sf.read(q)[0]
def treat():
    """tempo + pitch per speaker, an extra breath between the sentences of some lines"""
    import numpy as np, soundfile as sf, emph
    out = os.path.join(multi.TTS_DIR, NAME); jf = os.path.join(out, 'script.json'); J = json.load(open(jf))
    for k, s, _ in D:
        f = os.path.join(out, k + '.wav'); y, sr = sf.read(f); tp = LTEMPO.get(k, TEMPO.get(s, 1.0)); st = PITCH.get(s, 0.0)
        z = (shape_fp(y, sr, st, tp) if s in FORMANT else emph.shape(y, st, tp, 0.0)) if (tp != 1.0 or st) else y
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
            bh.tighten(max_gap=0.28, keep=0.16, name=NAME, skip=('03', '01', '05', '08')); treat()
