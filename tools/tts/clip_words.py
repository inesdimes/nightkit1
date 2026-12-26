"""Word timings for the word-pop subtitles, measured on the CLEAN narrator clips of a project (scripts/voice_pipeline.py output),
so the subtitles follow exactly the audio that goes into the mix (11 Dec 2026, Shorts batch FINALs).
Whisper (small.en, word timestamps) per clip, aligned to the subtitle text (tools/tts/shv.py sub_text: Enes's wording) with difflib;
script words Whisper missed ("level one" heard as "level 1") are spread over the gap between their matched neighbours.
  <chatterbox python> tools/tts/clip_words.py prison_start
-> projects/<slug>/audio/voice_words.json  {id: {"clip": dur, "words": [[start, end, word], ...]}}  (seconds from the clip start)"""
import os, sys, re, json, difflib
import numpy as np, soundfile as sf, torch
from scipy.signal import resample_poly
from transformers import pipeline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shv import sub_text
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
slug = sys.argv[1]; pd = os.path.join(REPO, 'projects', slug)
rep = json.load(open(os.path.join(pd, 'audio', 'voice_report.json'), encoding='utf-8'))
text = dict(sub_text(slug))
asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=0 if torch.cuda.is_available() and os.environ.get('VC_DEVICE', 'cuda') == 'cuda' else -1)
def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower())
out = {}
for c in rep['clips']:
    sid = c['segment']; y, sr = sf.read(os.path.join(pd, c['clip'])); y = y if y.ndim == 1 else y.mean(1)
    res = asr({'raw': resample_poly(y, 16000, sr).astype(np.float32), 'sampling_rate': 16000}, return_timestamps='word')
    heard = [(ch['timestamp'][0], ch['timestamp'][1], ch['text'].strip()) for ch in res['chunks']]
    dur = len(y) / sr; pad = c.get('pad', 0.08)
    words = [[None, None, w] for w in text[sid].replace(' - ', ' ').split() if norm(w)]          # no lone dash / punctuation
    sm = difflib.SequenceMatcher(None, [norm(w[2]) for w in words], [norm(h[2]) for h in heard], autojunk=False)
    for blk in sm.get_matching_blocks():
        for i in range(blk.size):
            h = heard[blk.b + i]; w = words[blk.a + i]; w[0] = h[0]; w[1] = h[1] if h[1] is not None else h[0] + 0.25
    i = 0
    while i < len(words):
        if words[i][0] is not None: i += 1; continue
        j = i
        while j < len(words) and words[j][0] is None: j += 1
        lo = words[i - 1][1] if i > 0 else pad; hi = words[j][0] if j < len(words) else dur - pad
        hi = max(hi, lo + 0.18 * (j - i)); step = (hi - lo) / (j - i)
        for q in range(i, j): words[q][0] = lo + step * (q - i); words[q][1] = lo + step * (q - i + 1)
        i = j
    for w in words: w[1] = max(w[1], w[0] + 0.08)
    miss = len(words) - sum(b.size for b in sm.get_matching_blocks())
    out[sid] = dict(clip=round(dur, 3), words=[[round(a, 3), round(b, 3), w] for a, b, w in words], heard=res['text'].strip(), missed=miss)
    print(sid, '| missed', miss, '|', ' '.join(f'{w}@{a:.2f}' for a, b, w in out[sid]['words']))
json.dump(out, open(os.path.join(pd, 'audio', 'voice_words.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('written', os.path.join(pd, 'audio', 'voice_words.json'))
