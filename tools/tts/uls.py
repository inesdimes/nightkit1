"""UNPICKED LOOT STORY - the 7-voice cast (28 Dec 2026). No real person's voice: every character is a synthetic Kokoro voice that is used as the
reference for ORIGINAL Chatterbox (acting: exaggeration / cfg per character), then a small character FX (pitch, tempo, drive).
  python tools/tts/uls.py refs                       # Kokoro references -> tts/uls_refs/<spk>.wav
  <chatterbox python> tools/tts/uls.py gen [L01 ...]  # TAKES takes per line -> tts/uls_raw/<line>_<spk>_t<k>.wav
  <chatterbox python> tools/tts/uls.py pick           # Whisper: best take per line + word timings -> tts/uls_raw/pick.json
  python tools/tts/uls.py build                      # trim + FX + level -> tts/uls/<line>.wav + script.json (dur, words, spk)
<chatterbox python> = D:\\chatter\\Chatterbox-TTS-Server-2.0.0\\python_embedded\\python.exe"""
import os, sys, json, glob, re, difflib, subprocess, tempfile
import numpy as np, soundfile as sf
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); T = os.path.join(REPO, 'tts')
REF, RAW, OUT = (os.path.join(T, d) for d in ('uls_refs', 'uls_raw', 'uls')); TAKES = int(os.environ.get('TAKES', '3')); SR = 48000
for d in (REF, RAW, OUT): os.makedirs(d, exist_ok=True)
# spk: Kokoro voice, lang, ref speed, ref pitch (st) | Chatterbox exaggeration, cfg | final pitch (st), tempo, drive
CAST = {
 'KNIGHT': dict(v='am_puck', sp=1.15, st=1.5, ex=0.85, cfg=0.35, pitch=0.5, tempo=1.12, drive=0.0),
 'BOB':    dict(v='am_fenrir', sp=0.92, st=-1.5, ex=0.4, cfg=0.5, pitch=-0.8, tempo=1.06, drive=0.35),
 'BOSS':   dict(v='am_onyx', sp=0.9, st=-1.5, ex=0.6, cfg=0.45, pitch=-2.2, tempo=1.06, drive=0.1),
 'GARY':   dict(v='am_liam', sp=1.0, st=2.0, ex=0.95, cfg=0.4, pitch=5.0, tempo=1.06, drive=0.0),
 'GREG':   dict(v='am_echo', sp=1.2, st=1.5, ex=1.0, cfg=0.3, pitch=2.6, tempo=1.16, drive=0.0),
 'STAFF':  dict(v='bm_fable', sp=0.95, st=0.0, ex=0.85, cfg=0.45, pitch=0.0, tempo=1.04, drive=0.0),
 'SHOP':   dict(v='am_michael', sp=1.12, st=0.5, ex=0.85, cfg=0.35, pitch=0.0, tempo=1.08, drive=0.0),
 'SHIELD': dict(v='am_adam', sp=0.95, st=-1.0, ex=0.5, cfg=0.5, pitch=-1.0, tempo=1.0, drive=0.0),
 'ARROWS': dict(v='af_nicole', sp=1.0, st=3.0, ex=0.6, cfg=0.5, pitch=3.0, tempo=1.0, drive=0.0),
}
REF_TEXT = {
 'KNIGHT': "Oh wow, okay, this is awesome! I can't believe that actually worked. Come on, let's go, let's go! What's over there? Is that a chest? I'm totally taking that. Best day ever!",
 'BOB': "Yeah, okay. Another day, another dungeon. I have been doing this job for twenty two years, and nobody has ever said thank you. Just put it over there with the rest of it.",
 'BOSS': "I am very tired. Every single day they come in here, they hit me with a stick, and then they leave. My back hurts. I never even got to finish my speech.",
 'GARY': "Oh no. Oh please, not again. I tried so hard this time, I really did! Nobody ever picks me. I just want somebody to hold on to. Is that so much to ask?",
 'GREG': "Okay, okay, okay, I'm fine, everything is fine! Is it hot in here? Did you hear that? I don't like this, I don't like this at all, somebody please do something right now!",
 'STAFF': "How utterly disgraceful! In all my centuries I have never been treated with such appalling disrespect. I was forged by the finest craftsmen in the kingdom, and I demand an explanation!",
 'SHOP': "Come on in, my friend, come on in! Have I got a deal for you today! This beauty right here, one of a kind, practically brand new. And for you? Special price!",
 'SHIELD': "Well, I suppose we all have our bad days. I got a crack right down the middle, and that was the end of my career. But I keep showing up, every week.",
 'ARROWS': "Hello everybody, it's so nice to see you all again. We were a set of twenty once. Now there are only three of us left, but we stick together.",
}
# line: speaker, text for the subtitle, text the model reads (None = same), final tempo factor
LINES = {
 'L01': ('KNIGHT', "Ooh, boss down! Loot explosion! Let's see... garbage, garbage, wrong stats, ew, grey item - ooh, twelve gold! Bye!", "Ooh, boss down! Loot explosion! Let's see, garbage, garbage, wrong stats, ew, grey item, ooh, twelve gold! Bye!", 1.0),
 'L02': ('BOSS', "He... he didn't even hover over my legendary staff. I farmed three phases for that drop.", "He... he didn't even hover over my legendary staff. I farmed three phases for that drop.", 1.0),
 'L03': ('GARY', "He stepped on my handle. Didn't even check my crit roll.", None, 1.0),
 'L04': ('BOB', "Alright, everybody stay calm. Player left the chunk. Five-minute despawn timer is live.", "Alright, everybody stay calm. Player left the chunk. Five minute dee-spawn timer is live.", 1.0),
 'L05': ('BOSS', "Wait - you guys don't actually delete them?", "Wait. You guys don't actually delete them?", 1.0),
 'L06': ('BOB', "In THIS economy? Follow me.", "In this economy? Follow me.", 1.0),
 'L07': ('BOB', "Gamers think unpicked loot vanishes into thin air. Nope. Every single wooden club, every 'plus one stamina' shoe - all of it drops straight down the chute to us.", "Gamers think unpicked loot vanishes into thin air. Nope. Every single wooden club, every plus one stamina shoe, all of it drops straight down the chute to us.", 1.0),
 'L08': ('BOSS', "How many cracked leather boots are in here?!", None, 1.0),
 'L09': ('BOB', "Enough to outfit three armies. Players won't touch 'em unless they shoot a laser beam into the sky.", "Enough to outfit three armies. Players won't touch them unless they shoot a laser beam into the sky.", 1.0),
 'L10': ('STAFF', "Outrageous! I am an Ancient Relic of the Seventh Dawn! Why am I in the trash chute?!", None, 1.0),
 'L11': ('BOB', "Let's see... says here you rolled 'plus four percent mana regen' instead of 'plus five percent crit damage'.", "Let's see. Says here you rolled plus four percent manna ree-jen, instead of plus five percent crit damage.", 1.0),
 'L12': ('STAFF', "ONE PERCENT?! He dropped me in a puddle for ONE PERCENT?!", "One percent?! He dropped me in a puddle for one percent?!", 1.0),
 'L13': ('BOB', "Yeah, tough break, pal. Take a number - you're heading to Room 4B.", "Yeah, tough break, pal. Take a number. You're heading to room four B.", 1.0),
 'L14': ('BOSS', "What's in Room 4B?", "What's in room four B?", 1.0),
 'L15': ('BOB', "The ones who took it personally.", None, 0.94),
 'L16': ('BOB', "Welcome back, everyone. Gary, you're new here. Want to tell the circle what happened?", None, 0.96),
 'L17': ('GARY', "I spawned in the tutorial chest... I gave him plus three attack... and twenty minutes later he threw me into a swamp to make room for a cabbage.", "I spawned in the tutorial chest. I gave him plus three attack. And twenty minutes later, he threw me into a swamp, to make room for a cabbage.", 1.0),
 'L19': ('BOB', "Wait a second - Greg? Why are YOU here? You aren't even unpicked loot.", "Wait a second. Greg? Why are you here? You aren't even unpicked loot.", 1.0),
 'L20a': ('GREG', "He DID pick me up! Eighty-four hours ago! I've been sitting in slot nine through SIXTEEN boss fights!", "He did pick me up! Eighty four hours ago! I've been sitting in slot nine, through sixteen boss fights!", 1.0),
 'L20b': ('GREG', "He died at TWO HP yesterday saying 'I might need this later'! JUST DRINK ME ALREADY!", "He died at two H P yesterday, saying, I might need this later! Just drink me already!", 1.0),
 'L21': ('STAFF', "There, there, Greg. At least he put you in his pocket.", None, 0.96),
 'L22': ('GARY', "He came back! He realized he needs us!", None, 1.0),
 'L23': ('KNIGHT', "Nice.", "Oh, nice.", 1.0),
 'L24': ('STAFF', "...Just send me to the shredder, Bob.", "Just send me to the shredder, Bob.", 0.92),
 'L25': ('BOSS', "Wait... THAT'S where our unpicked loot goes?!", "Wait. That's where our unpicked loot goes?!", 1.0),
 'L26': ('BOB', "You think village shopkeepers forge ten thousand swords a week? We hose off whatever the hero left on the dungeon floor, slap a coat of purple paint on it, and double the price.", None, 1.04),
 'L27': ('SHOP', "Boom! 'Rusty Dagger' is now 'VOID-TOUCHED SHADOW BLADE'! Four thousand gold!", "Boom! Rusty dagger is now, void touched shadow blade! Four thousand gold!", 1.0),
 'L28': ('KNIGHT', "WHOA! A purple shadow blade?! Take all my gold!", "Whoa! A purple shadow blade?! Take all my gold!", 1.0),
 'L29': ('GARY', "I'm finally equipped, baby!", None, 1.0),
 'L30': ('BOSS', "He just paid four thousand gold... for the exact starter dagger he threw in a swamp.", "He just paid four thousand gold, for the exact starter dagger he threw in a swamp.", 1.0),
 'L31': ('BOB', "Never underestimate the power of a purple glow, big guy.", None, 0.97),
 'L18s': ('STAFF', "Hi, Gary.", None, 1.0), 'L18g': ('GREG', "Hi, Gary.", None, 0.9), 'L18h': ('SHIELD', "Hi, Gary.", None, 1.0), 'L18a': ('ARROWS', "Hi, Gary.", None, 1.0), 'L18b': ('BOB', "Hi, Gary.", None, 1.0),
}
def norm(s):
    s = s.lower().replace('-', ' ').replace('dee spawn', 'despawn').replace('manna', 'mana').replace('ree jen', 'regen')
    for a, b in (('84', 'eighty four'), ('16', 'sixteen'), ('10,000', 'ten thousand'), ('4,000', 'four thousand'), ('4000', 'four thousand'), ('4b', 'four b'), ('hp', 'h p'), ('1%', 'one percent'),
                 ('4%', 'four percent'), ('5%', 'five percent'), ('+', 'plus '), ('gray', 'grey'), ('12', 'twelve'), ('20', 'twenty'), ('two hp', 'two h p'), ('3', 'three'), ('9', 'nine'), ('whoa', 'whoa'), ('ooo', 'ooh')): s = s.replace(a, b)
    return re.sub(r"[^a-z' ]", ' ', s).replace("'", '').split()
def shape(x, st, tempo):
    if abs(st) < 0.01 and abs(tempo - 1) < 0.005: return x
    p = os.path.join(tempfile.gettempdir(), 'uls_in.wav'); q = os.path.join(tempfile.gettempdir(), 'uls_out.wav'); sf.write(p, x, SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', p, '-af', f'rubberband=pitch={2 ** (st / 12):.5f}:tempo={tempo:.4f}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_f32le', q], check=True)
    return sf.read(q)[0]
def refs():
    import emph; from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(T, 'kokoro-v1.0.int8.onnx'), os.path.join(T, 'voices-v1.0.bin'))
    for s, c in CAST.items():
        a, sr = k.create(REF_TEXT[s], voice=c['v'], speed=c['sp'], lang='en-us'); y = emph.resample_poly(a, SR, sr); y = shape(y, c['st'], 1.0)
        sf.write(os.path.join(REF, s + '.wav'), y / np.abs(y).max() * 0.9, SR); print(s, c['v'], round(len(y) / SR, 2))
def gen(only):
    import torch, torchaudio; from chatterbox.tts import ChatterboxTTS
    tts = ChatterboxTTS.from_pretrained('cuda')
    sh, ns = map(int, os.environ.get('SHARD', '0/1').split('/'))                     # keep 0/1 on the 4060: two shards spill out of its 8 GB and run slower than one
    for i, (k, (s, sub, rd, tp)) in enumerate(LINES.items()):
        if (only and k not in only) or i % ns != sh: continue
        c = CAST[s]
        for j in range(TAKES):
            f = os.path.join(RAW, f'{k}_{s}_t{j}.wav')
            if os.path.exists(f) and not only: continue
            torch.manual_seed(1000 * j + 7 + (int(os.environ.get('SEED', '0'))))
            w = tts.generate(rd or sub, audio_prompt_path=os.path.join(REF, s + '.wav'), exaggeration=c['ex'], cfg_weight=c['cfg'])
            torchaudio.save(f, w.reshape(1, -1).cpu(), tts.sr); print(k, s, j, round(w.shape[-1] / tts.sr, 2), flush=True)
def pick():
    import torch; from transformers import pipeline
    asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=0); res = {}
    pj = os.path.join(RAW, 'pick.json')
    for k, (s, sub, rd, tp) in LINES.items():
        want = norm(rd or sub); C = []
        for f in sorted(glob.glob(os.path.join(RAW, f'{k}_{s}_t*.wav'))):
            y, sr = sf.read(f); y = y.astype(np.float32); y16 = np.interp(np.arange(int(len(y) * 16000 / sr)) * sr / 16000, np.arange(len(y)), y).astype(np.float32)
            r = asr({'raw': y16, 'sampling_rate': 16000}, return_timestamps='word', chunk_length_s=30); m = difflib.SequenceMatcher(None, want, norm(r['text'])).ratio()
            fr = int(0.02 * sr); n = len(y) // fr; e = 20 * np.log10(np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9); v = np.where(e > e.max() - 38)[0]
            words = [[round(c['timestamp'][0], 3), round(c['timestamp'][1] if c['timestamp'][1] is not None else c['timestamp'][0] + 0.3, 3), c['text'].strip()] for c in r['chunks']]
            C.append(dict(file=os.path.basename(f), match=round(m, 3), speech=round((v[-1] - v[0] + 1) * 0.02, 2), dyn=round(float(np.std(e[v])), 1), heard=r['text'].strip(), words=words))
        med = np.median([c['speech'] for c in C]); C.sort(key=lambda c: (-round(c['match'], 2), abs(c['speech'] - med)))
        res[k] = dict(best=C[0], all=C); print(k, s, 'WANT', ' '.join(want)); [print('   ', '*' if i == 0 else ' ', c['file'], c['match'], c['speech'], '|', c['heard']) for i, c in enumerate(C)]
    json.dump(res, open(pj, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
PAUSE = 34                                          # longest pause kept inside a line, in 10 ms frames (an episode may set less)
OVERRIDE = {'L14': 't2', 'L27': 't1'}                # L14 t0 has a stray syllable at the end; L27 t0 is too slow for a salesman
def build():
    P = json.load(open(os.path.join(RAW, 'pick.json'), encoding='utf-8')); scr = {}
    for k, j in OVERRIDE.items(): P[k]['best'] = next(c for c in P[k]['all'] if c['file'].endswith(j + '.wav'))
    from scipy.signal import resample_poly, butter, sosfiltfilt
    for k, (s, sub, rd, tp) in LINES.items():
        c = CAST[s]; b = P[k]['best']; y, sr = sf.read(os.path.join(RAW, b['file'])); y = resample_poly(y, SR, sr)
        fr = int(0.01 * SR); n = len(y) // fr; e = 20 * np.log10(np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9); v = np.where(e > e.max() - 40)[0]
        a0 = max(0, v[0] * fr - int(0.03 * SR)); a1 = min(len(y), (v[-1] + 1) * fr + int(0.06 * SR)); y = y[a0:a1]
        # shorten pauses inside the line to max 0.34 s
        e = 20 * np.log10(np.sqrt((y[:len(y) // fr * fr].reshape(-1, fr) ** 2).mean(1)) + 1e-9); q = e < e.max() - 40; cuts = []; i = 0
        while i < len(q):
            if q[i]:
                j = i
                while j < len(q) and q[j]: j += 1
                if (j - i) > PAUSE: cuts.append(((i + PAUSE // 2) * fr, (j - PAUSE // 2) * fr))
                i = j
            else: i += 1
        words = [[w[0] - a0 / SR, w[1] - a0 / SR, w[2]] for w in b['words']]
        for ca, cb in reversed(cuts):
            xf = int(0.01 * SR); y = np.concatenate([y[:ca - xf], y[ca - xf:ca] * np.linspace(1, 0, xf) + y[cb - xf:cb] * np.linspace(0, 1, xf), y[cb:]])
            for w in words:
                for z in (0, 1): w[z] = w[z] - (cb - ca) / SR if w[z] >= cb / SR else min(w[z], ca / SR)
        tempo = c['tempo'] * tp; y = shape(y, c['pitch'], tempo); words = [[round(max(0, w[0] / tempo), 3), round(max(0, w[1] / tempo), 3), w[2]] for w in words]
        y = sosfiltfilt(butter(2, 75 if s in ('BOSS', 'BOB') else 110, 'hp', fs=SR, output='sos'), y)
        if c['drive']: d = 1 + 5 * c['drive']; g = np.abs(y).max(); y = (1 - c['drive']) * y + c['drive'] * np.tanh(y / g * d) * g / np.tanh(d)
        act = np.abs(y) > 0.02 * np.abs(y).max(); y = y * (0.11 / np.sqrt((y[act] ** 2).mean())); pk = np.abs(y).max()
        if pk > 0.9: y = np.where(np.abs(y) > 0.6, np.sign(y) * (0.6 + 0.35 * np.tanh((np.abs(y) - 0.6) / 0.35)), y)
        f = int(0.006 * SR); y[:f] *= np.linspace(0, 1, f); f = int(0.03 * SR); y[-f:] *= np.linspace(1, 0, f)
        sf.write(os.path.join(OUT, k + '.wav'), y, SR, subtype='PCM_24'); scr[k] = dict(spk=s, text=sub, dur=round(len(y) / SR, 3), match=b['match'], words=words); print(k, s, scr[k]['dur'], b['match'])
    json.dump(scr, open(os.path.join(OUT, 'script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('TOTAL', round(sum(v['dur'] for v in scr.values()), 1))
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); m = sys.argv[1]
    refs() if m == 'refs' else gen(sys.argv[2:]) if m == 'gen' else pick() if m == 'pick' else build()
