"""inn_sleep_cure (29 Dec 2026): the TWO in-world voices, no narrator. Same synthetic cast as overencumbered_401 / unpicked_loot_story (tools/tts/uls.py):
  KNIGHT (_k_) = Kokoro am_puck reference -> ORIGINAL Chatterbox acting (bright, drowsy, shameless)
  BOB    (_b_) = Kokoro am_fenrir reference -> Chatterbox (raspy, exhausted; the panicked lines get more exaggeration)
Steps: <chatterbox python> tools/tts/isc.py gen ; <chatterbox python> tools/tts/isc.py pick ; python tools/tts/isc.py build
-> projects/inn_sleep_cure/audio/voice_raw/<id>.wav, then scripts/voice_pipeline.py --project inn_sleep_cure + clip_words.py.
Line 03 is spoken from under the quilt: a soft low-pass mix (muffled, still readable)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uls
SLUG = 'inn_sleep_cure'
uls.RAW = os.path.join(uls.T, 'isc_raw'); uls.OUT = os.path.join(uls.REPO, 'projects', SLUG, 'audio', 'voice_raw')
for d in (uls.RAW, uls.OUT): os.makedirs(d, exist_ok=True)
uls.TAKES = int(os.environ.get('TAKES', '4')); uls.OVERRIDE = json.loads(os.environ.get('ISC_PICK', '{"02_b_fire": "t1", "03_k_nap": "t2", "04_b_surgery": "t2", "06_b_raise": "t2", "07_b_four": "t2"}'))
K, B, BP = 'KNIGHT', 'BOB', 'BOBP'
uls.CAST[BP] = dict(uls.CAST[B], ex=0.8, cfg=0.4, tempo=1.10)                      # Bob in a panic: same reference voice, more acting
if not os.path.exists(os.path.join(uls.REF, BP + '.wav')):
    import shutil; shutil.copy(os.path.join(uls.REF, B + '.wav'), os.path.join(uls.REF, BP + '.wav'))
# id: speaker, subtitle text (the brief), text the model reads, tempo factor
uls.LINES = {
 '01_k_bed': (K, "TEN GOLD for the bed! Wake me up at FULL HEALTH!", "Ten gold for the bed! Wake me up at full health!", 1.0),
 '02_b_fire': (BP, "Dude, you're literally ON FIRE with THREE ARROWS in your ribs! Go to a healer!", "Dude, you're literally on fire, with three arrows in your ribs! Go to a healer!", 1.0),
 '03_k_nap': (K, "Healers cost FIFTY gold, Bob. An inn nap cures EVERYTHING. Goodnight.", "Healers cost fifty gold, Bob. An inn nap cures everything. Good night.", 1.0),
 '04_b_surgery': (BP, "TWELVE THOUSAND gold in emergency surgery - every single night - for a TEN-GOLD room?!", "Twelve thousand gold in emergency surgery, every single night, for a ten gold room?!", 1.0),
 '05_k_morning': (K, "Ah! Nothing beats a good night's SLEEP. See ya, Bob!", "Ah! Nothing beats a good night's sleep. See ya, Bob!", 1.0),
 '06_b_raise': (B, "That's it... tomorrow I'm raising the room to FIFTY gold.", "That's it. Tomorrow, I'm raising the room to fifty gold.", 1.0),
 '07_b_four': (BP, "It's been FOUR SECONDS -", "It's been four seconds!", 1.0)}
def muffle():
    """the quilt goes over his helmet just before "An inn nap": from there on a soft 2nd-order low-pass mix"""
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfiltfilt
    scr = json.load(open(os.path.join(uls.OUT, 'script.json'), encoding='utf-8'))['03_k_nap']['words']
    t0 = next(w[0] for w in scr if 'nap' in w[2].lower()) - 0.30
    p = os.path.join(uls.OUT, '03_k_nap.wav'); y, sr = sf.read(p); lo = sosfiltfilt(butter(2, 1500, 'low', fs=sr, output='sos'), y)
    w = np.clip((np.arange(len(y)) / sr - t0) / 0.25, 0, 1) * 0.6; z = y * (1 - w) + lo * w * 1.3
    sf.write(p, z, sr, subtype='PCM_24'); print(f'03 muffled under the quilt from {t0:.2f} s (low-pass mix 60 %)')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'gen': uls.gen(sys.argv[2:])
    elif m == 'pick': uls.pick()
    else: uls.build(); muffle()
