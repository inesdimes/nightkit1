"""Word-level timings for one-word "pop" subtitles (Roblox-style captions, Enes 30 Nov 2026).
Whisper (small.en, word timestamps) listens to every BUILT line tts/<name>/<key>.wav and aligns its words to the script
words (difflib). Script words Whisper missed (e.g. "three hundred" heard as "300") are spread over the gap between
their matched neighbours. Writes script['words'][key] = [[start, end, word], ...] (seconds from the wav start) back
into tts/<name>/script.json, so the render reads it with the rest of the script.
Run with the Chatterbox Python (it has torch + transformers):
  D:\\chatter\\Chatterbox-TTS-Server-2.0.0\\python_embedded\\python.exe tools/tts/word_times.py nl"""
import os, sys, re, json, difflib
import numpy as np, soundfile as sf, torch
from transformers import pipeline
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
name = sys.argv[1]
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(REPO, 'tts')); D = os.path.join(TTS_DIR, name)
P = os.path.join(D, 'script.json'); scr = json.load(open(P, encoding='utf-8'))
asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=0 if torch.cuda.is_available() else -1)
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
out = {}
for k in sorted(scr['text']):
    y, sr = sf.read(os.path.join(D, k + '.wav')); y = (y if y.ndim == 1 else y.mean(1)).astype(np.float32)
    if sr != 16000:
        n = int(len(y) * 16000 / sr); y = np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32); sr = 16000
    res = asr({'raw': y, 'sampling_rate': sr}, return_timestamps='word')
    heard = [(c['timestamp'][0], c['timestamp'][1], c['text'].strip()) for c in res['chunks']]
    words = []                                                  # script words, sentence by sentence, with the sentence span
    for a, b, tx in scr['sent'][k]:
        for w in tx.split(): words.append([None, None, w, a, b])
    sm = difflib.SequenceMatcher(None, [norm(w[2]) for w in words], [norm(h[2]) for h in heard], autojunk=False)
    for blk in sm.get_matching_blocks():
        for i in range(blk.size):
            h = heard[blk.b + i]; w = words[blk.a + i]; w[0] = h[0]; w[1] = h[1] if h[1] is not None else h[0] + 0.25
    # fill the gaps: spread unmatched words evenly between their neighbours (clamped to the sentence span)
    i = 0
    while i < len(words):
        if words[i][0] is not None: i += 1; continue
        j = i
        while j < len(words) and words[j][0] is None: j += 1
        lo = words[i - 1][1] if i > 0 else words[i][3]; hi = words[j][0] if j < len(words) else words[j - 1][4]
        lo = max(lo, words[i][3]) if i == 0 or words[i - 1][4] != words[i][4] else lo
        hi = max(hi, lo + 0.18 * (j - i)); step = (hi - lo) / (j - i)
        for q in range(i, j): words[q][0] = lo + step * (q - i); words[q][1] = lo + step * (q - i + 1)
        i = j
    for w in words:                                             # Whisper sometimes returns end < start or overlaps
        w[1] = max(w[1], w[0] + 0.08)
    out[k] = [[round(w[0], 3), round(w[1], 3), w[2]] for w in words]
    miss = len(words) - sum(b.size for b in sm.get_matching_blocks())
    print(k, '|', ' '.join(f"{w[2]}@{w[0]:.2f}" for w in out[k]), '| missed', miss)
scr['words'] = out
json.dump(scr, open(P, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('written', P)
