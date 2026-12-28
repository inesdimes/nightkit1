"""overencumbered_401 (28 Dec 2026): the TWO in-world voices, no narrator. Same synthetic cast as unpicked_loot_story (tools/tts/uls.py):
  KNIGHT (_k_) = Kokoro am_puck reference -> ORIGINAL Chatterbox acting (exaggerated, bright, straining)
  BOB    (_b_) = Kokoro am_fenrir reference -> Chatterbox (flat, raspy, drive)
Steps: <chatterbox python> tools/tts/ovr.py gen ; <chatterbox python> tools/tts/ovr.py pick ; python tools/tts/ovr.py build
-> projects/overencumbered_401/audio/voice_raw/<id>.wav, then scripts/voice_pipeline.py --project overencumbered_401 + clip_words.py.
Line 07 is spoken inside the dodge-roll: a soft low-pass that opens and closes with the tumble (muffled, still readable)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uls
SLUG = 'overencumbered_401'
uls.RAW = os.path.join(uls.T, 'ovr_raw'); uls.OUT = os.path.join(uls.REPO, 'projects', SLUG, 'audio', 'voice_raw')
for d in (uls.RAW, uls.OUT): os.makedirs(d, exist_ok=True)
uls.TAKES = int(os.environ.get('TAKES', '4')); uls.OVERRIDE = json.loads(os.environ.get('OVR_PICK', '{"01_k_hook": "t2", "04_b_sword": "t0"}'))   # the takes that rise like a question
K, B = 'KNIGHT', 'BOB'
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
uls.LINES = {
 '01_k_hook': (K, "Four hundred and ONE pounds?! I literally cannot MOVE!", "Four hundred and one pounds?! I literally cannot move!", 1.0),
 '02_b_spoon': (B, "Bro, just drop ONE wooden spoon. You're carrying forty-seven of them.", "Bro, just drop one wooden spoon. You're carrying forty seven of them.", 1.0),
 '03_k_mythic': (K, "DROP them?! What if I need forty-seven spoons to craft a MYTHIC spoon later?!", "Drop them?! What if I need forty seven spoons, to craft a mythic spoon later?!", 1.0),
 '04_b_sword': (B, "You literally threw a Legendary Godslayer Sword on the floor to keep forty-six burnt brooms?!", "You literally threw a legendary god slayer sword on the floor, to keep forty six burnt brooms?!", 1.0),
 '05_k_crit': (K, "That sword had BAD CRIT ROLLS! These spoons sell for two gold each!", "That sword had bad crit rolls! These spoons sell for two gold each!", 1.0),
 '06_b_town': (B, "The nearest town is four miles away, dude.", None, 1.0),
 '07_k_roll': (K, "I will dodge-roll all FOUR MILES before I drop a single spoon!", "I will dodge roll all four miles, before I drop a single spoon!", 1.0),
 '08_k_feather': (K, "Wait - did I just pick up a FEATHER?!", "Wait. Did I just pick up a feather?!", 1.0)}
def muffle():
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    p = os.path.join(uls.OUT, '07_k_roll.wav'); y, sr = sf.read(p); lo = sosfiltfilt(butter(2, 1500, 'low', fs=sr, output='sos'), y)
    t = np.arange(len(y)) / sr; w = 0.42 + 0.3 * np.sin(2 * np.pi * 0.95 * t); z = y * (1 - w) + lo * w * 1.25
    sf.write(p, z, sr, subtype='PCM_24'); print('07 muffled (low-pass mix 12-72 %)')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'gen': uls.gen(sys.argv[2:])
    elif m == 'pick': uls.pick()
    else: uls.build(); muffle()
