"""Narrator for the FINALs of the 11 Dec Shorts batch (prison_start, tavern_rats, escort_speed) - Enes 11 Dec 2026, "0:00 hook" rewrite.
ONE voice for every line of all three videos (Enes: tone / thickness must never change between lines):
  Kokoro bm_george, the SAME speed + pitch + gain for every line, no per-word stress
  -> ChatterboxVC (Enes timbre) in ONE pass per video (tools/tts/vc_whole.py --seeds 1 = seed 3000 only, the approved "2b" seed),
     ONE reference (voice/enes_ref_main.wav)
  -> ONE pitch shift shared by all three videos (no per-line pitch pulls)
  -> projects/<slug>/audio/voice_raw/NN_<id>.wav, then scripts/voice_pipeline.py does the pad / trim / mix.
Steps (name = psv | trv | esv):
  python tools/tts/shv.py clean                                 # delete the old tts/<name>_* caches + voice_raw / voice_clean folders
  python tools/tts/shv.py src psv trv esv                       # Kokoro lines -> tts/<name>_src/<k>_0.wav
  <chatterbox python> tools/tts/vc_whole.py psv --seeds 1       # (same for trv, esv) -> tts/<name>_vc/<k>_0.wav
  python tools/tts/shv.py pitch psv trv esv                     # one shared shift -> projects/<slug>/audio/voice_raw/
"""
import os, sys, json, shutil, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(REPO, 'tts'))
SPEED = float(os.environ.get('SHV_SPEED', '1.20')); PITCH = -0.6; GAIN = 0.5          # the same for every line (ph.py trim: -0.6 st)
SLUG = {'psv': 'prison_start', 'trv': 'tavern_rats', 'esv': 'escort_speed'}
# (id, text Kokoro reads, subtitle text = Enes's wording)
LINES = {
 'prison_start': [
  ('01_hook', "You're already in jail. You didn't even pick a hairstyle yet.", None),
  ('02_setup', "No trial, no crime, just a welcome banner and a gift box.", "No trial, no crime - just a welcome banner and a gift box."),
  ('03_bob_arrives', "Two seconds later, a guard strolls right up to your cell...", "Two seconds later, a guard strolls right up to your cell."),
  ('04_mid_beat', "Hands you a rusty spoon... and opens a door that was never even locked.", None),
  ('05_twist', "Turns out you aren't a criminal. The kingdom just cut the budget for a tutorial tavern.", None),
  ('06_payoff', "So they dump every level-one hero in cell block A, and tell them to go kill god.", "So they dump every level-one hero in cell block A and tell them to go kill god."),
  ('07_loop', "Press New Game. Wake up. And somehow...", "Press New Game, wake up, and somehow...")],
 'tavern_rats': [
  ('01_hook', "You came to slay dragons... and they locked you in a basement with five rats.", None),
  ('02_setup', "The innkeeper acts panicked, begging for a hero to save his tavern.", None),
  ('03_rat_faceoff', "So, you march downstairs to fight five slightly angry rodents.", "So you march downstairs to fight five slightly angry rodents."),
  ('04_mid_beat', "Except it's not an infestation. Backstage crew drops off a fresh crate of rats every Tuesday.", None),
  ('05_twist', "Because if a level-one hero walks straight into the forest, a wolf deletes them in four seconds.", None),
  ('06_payoff', "These aren't monsters. They're unionized tutorial interns taking hits so you can level up.", None),
  ('07_loop', "Next time you enter a tavern, remember...", None)],
 'escort_speed': [
  ('01_hook', "This is the most evil speed in gaming history.", None),
  ('02_setup', "If you walk, the N.P.C. leaves you behind. If you sprint, you blow right past them.", "If you walk, the NPC leaves you behind. If you sprint, you blow right past them."),
  ('03_npc_stops', "Three steps ahead, and they freeze dead and stare at a wall.", None),
  ('04_mid_beat', "Your walk is two. Your run is five. They're locked at three point one, on purpose.", "Your walk is two. Your run is five. They're locked at three point one - on purpose."),
  ('05_twist', "It's not bad coding. The quest guild pays these guys by the hour.", None),
  ('06_payoff', "And two feet from the exit, they'll happily walk into a single pebble for twenty minutes.", None),
  ('07_loop', "Next time an escort quest hurts, look closely...", "Next time an escort quest hurts, look closely -")]}
def D_of(name):
    """the ss.py / vc_whole.py shape: [(key, [(text, speed, pitch, gain, pause)])], one sentence item per line"""
    return [(lid, [(tx, SPEED, PITCH, GAIN, 0)]) for lid, tx, _ in LINES[SLUG[name]]]
def sub_text(slug): return [(lid, sub or tx) for lid, tx, sub in LINES[slug]]

def clean():
    for name, slug in SLUG.items():
        for p in glob.glob(os.path.join(TTS_DIR, name + '*')):
            (shutil.rmtree if os.path.isdir(p) else os.remove)(p); print('removed', p)
        for sub in ('voice_raw', 'voice_clean'):
            p = os.path.join(REPO, 'projects', slug, 'audio', sub)
            if os.path.isdir(p): shutil.rmtree(p); print('removed', p)
def src(names):
    import ss
    for name in names: ss.src(D_of(name), name)
def pitch(names):
    import numpy as np, soundfile as sf, emph, ss2, fp_check_lib as C
    from scipy.signal import resample_poly
    Y = {}; P = []
    for name in names:
        d = os.path.join(TTS_DIR, f'{name}_vc')
        for lid, _ in D_of(name):
            y, sr = sf.read(os.path.join(d, f'{lid}_0.wav')); y = y if y.ndim == 1 else y.mean(1)
            y = resample_poly(ss2.squeeze(y, sr), emph.SR, sr); Y[(name, lid)] = y; P += list(C.f0(y, emph.SR))
    med = float(np.median(P)); st_ = float(np.clip(12 * np.log2(C.REF * 1.05 / med), -2.5, 2.5))
    print(f'pooled median f0 {med:.1f} Hz, reference {C.REF:.1f} Hz -> ONE shift {st_:+.2f} st for every line of {", ".join(names)}')
    rep = {}
    for (name, lid), y in Y.items():
        z = emph.shape(y, st_, 1.0, 0.0) if abs(st_) > 0.15 else y
        p_ = C.f0(z, emph.SR); dv = float(12 * np.log2(np.median(p_) / (C.REF * 1.05))) if len(p_) >= 15 else float('nan')
        slug = SLUG[name]; od = os.path.join(REPO, 'projects', slug, 'audio', 'voice_raw'); os.makedirs(od, exist_ok=True)
        sf.write(os.path.join(od, f'{lid}.wav'), z.astype(np.float32), emph.SR, subtype='PCM_24')
        rep.setdefault(slug, {})[lid] = dict(dur=round(len(z) / emph.SR, 2), f0_median=round(float(np.median(p_)), 1) if len(p_) else None, st_from_target=round(dv, 2))
        print(f'  {slug:13s} {lid:16s} {len(z) / emph.SR:5.2f} s  f0 {rep[slug][lid]["f0_median"]} Hz ({dv:+.2f} st from the target)')
    json.dump(dict(shift_st=round(st_, 3), pooled_f0=round(med, 1), lines=rep), open(os.path.join(TTS_DIR, 'shv_pitch.json'), 'w'), indent=1)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'clean': clean()
    elif cmd == 'src': src(sys.argv[2:])
    elif cmd == 'pitch': pitch(sys.argv[2:])
