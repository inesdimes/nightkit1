"""Dungeon Night Shift - word timings of Enes's narrator lines for the .srt (Whisper small.en, word timestamps).
Run with the Chatterbox Python (torch + transformers):
  D:\\chatter\\Chatterbox-TTS-Server-2.0.0\\python_embedded\\python.exe tools/tts/dns_words.py
Reads out/dns_voice/<n>.wav (dns_voice.py prep), writes out/dns_voice/words.json = {n: [[start, end, word], ...]} (seconds from the wav start)."""
import os, json, glob
import numpy as np, soundfile as sf, torch
from transformers import pipeline
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); D = os.path.join(REPO, 'out', 'dns_voice')
asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device=0 if torch.cuda.is_available() else -1)
out = {}
for p in sorted(glob.glob(os.path.join(D, '*.wav')), key=lambda s: int(os.path.basename(s)[:-4])):
    n = os.path.basename(p)[:-4]; y, sr = sf.read(p); y = (y if y.ndim == 1 else y.mean(1)).astype(np.float32)
    y16 = np.interp(np.arange(int(len(y) * 16000 / sr)) * sr / 16000, np.arange(len(y)), y).astype(np.float32)
    r = asr({'raw': y16, 'sampling_rate': 16000}, return_timestamps='word', chunk_length_s=30)
    out[n] = [[round(c['timestamp'][0], 3), round(c['timestamp'][1] if c['timestamp'][1] is not None else c['timestamp'][0] + 0.3, 3), c['text'].strip()] for c in r['chunks']]
    print(n, r['text'].strip())
json.dump(out, open(os.path.join(D, 'words.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
