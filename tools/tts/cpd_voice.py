"""cheese_pause_dialogue (21 Dec 2026): the TWO in-scene voices -> projects/cheese_pause_dialogue/audio/voice_raw/<id>.wav (no narrator).
  KNIGHT (_k_ ids): Kokoro am_michael 1.25 -> ChatterboxVC Enes clone (tools/tts/vc_whole.py cpk, seed 3000) -> the shared narrator target
                    pitch + BRIGHT_ST semitones (casual, slightly fast, brighter than the boss and the usual narrator).
  FINAL BOSS (_b_): Kokoro am_onyx (deep US male), NOT cloned (a different person), pitch BOSS_ST, slower, a little gravel (soft
                    saturation + low-mid body) and a dark arena reverb (synthetic IR: decaying low-passed noise, RT ~0.9 s, wet 0.2).
Steps:  python tools/tts/shv.py src cpk ; <chatterbox python> tools/tts/vc_whole.py cpk --seeds 3 --lead 0.4 ; python tools/tts/cpd_voice.py"""
import os, sys, json
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve, butter, sosfiltfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emph, ss2, fp_check_lib as C
from shv import LINES, TTS_DIR, REPO
SLUG = 'cheese_pause_dialogue'; BRIGHT_ST = 1.5
BOSS_VOICE, BOSS_SPEED, BOSS_ST = 'am_onyx', float(os.environ.get('BOSS_SPEED', '1.02')), -2.2
OUT = os.path.join(REPO, 'projects', SLUG, 'audio', 'voice_raw'); os.makedirs(OUT, exist_ok=True)
SR = emph.SR

def reverb(y, rt=0.9, wet=0.2, lp=2800, seed=4):
    n = int(rt * SR); t = np.arange(n) / SR; rng = np.random.default_rng(seed)
    ir = rng.normal(0, 1, n) * np.exp(-6.9 * t / rt); ir = sosfiltfilt(butter(4, lp, 'low', fs=SR, output='sos'), ir)
    ir[:int(0.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()) + 1e-9                       # 12 ms pre-delay, unit energy
    d = np.concatenate([y, np.zeros(n)]); w = fftconvolve(y, ir); w = np.pad(w, (0, max(0, len(d) - len(w))))[:len(d)]
    w *= np.sqrt((d ** 2).mean() / ((w ** 2).mean() + 1e-12))
    out = d * (1 - wet) + w * wet
    k = int(0.35 * SR); act = np.where(np.abs(out) > 0.004 * np.abs(out).max())[0]          # keep a short tail only
    return out[:min(len(out), act[-1] + 1)] if len(act) else out
def gravel(y):
    body = sosfiltfilt(butter(2, [140, 420], 'band', fs=SR, output='sos'), y)              # chest
    x = y + 0.35 * body; x = np.tanh(2.2 * x / (np.abs(x).max() + 1e-9)) / np.tanh(2.2)        # soft saturation (grit)
    return sosfiltfilt(butter(2, 6500, 'low', fs=SR, output='sos'), x)

def knight():
    d = os.path.join(TTS_DIR, 'cpk_vc'); Y = {}; P = []
    for lid, tx, _ in LINES[SLUG]:
        if '_k_' not in lid: continue
        y, sr = sf.read(os.path.join(d, f'{lid}_0.wav')); y = y if y.ndim == 1 else y.mean(1)
        y = resample_poly(ss2.squeeze(y, sr), SR, sr); Y[lid] = y; P += list(C.f0(y, SR))
    med = float(np.median(P)); st_ = float(np.clip(12 * np.log2(C.REF * 1.05 / med), -2.5, 2.5)) + BRIGHT_ST
    print(f'knight: pooled f0 {med:.1f} Hz -> shift {st_:+.2f} st (narrator target + {BRIGHT_ST})')
    for lid, y in Y.items():
        z = emph.shape(y, st_, 1.0, 0.0); sf.write(os.path.join(OUT, f'{lid}.wav'), z.astype(np.float32), SR, subtype='PCM_24')
        p_ = C.f0(z, SR); print(f'  {lid:12s} {len(z) / SR:5.2f} s  f0 {np.median(p_):.0f} Hz')
    return st_
def boss():
    from kokoro_onnx import Kokoro
    k = Kokoro(f'{TTS_DIR}/kokoro-dur.onnx', f'{TTS_DIR}/voices-v1.0.bin')
    for lid, tx, _ in LINES[SLUG]:
        if '_b_' not in lid: continue
        y = emph.render(k, BOSS_VOICE, BOSS_SPEED, 'en-us', tx, pitch=BOSS_ST, gain=0.0); y = emph.trim(y, 0.01, 120, 360)
        z = reverb(gravel(y)); z = z / (np.abs(z).max() + 1e-9) * 0.7
        sf.write(os.path.join(OUT, f'{lid}.wav'), z.astype(np.float32), SR, subtype='PCM_24')
        p_ = C.f0(z, SR); print(f'  {lid:12s} {len(z) / SR:5.2f} s  f0 {np.median(p_):.0f} Hz  | {tx}')
if __name__ == '__main__':
    what = sys.argv[1:] or ['boss', 'knight']
    if 'boss' in what: boss()
    if 'knight' in what: knight()
