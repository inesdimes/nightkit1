"""UNPICKED LOOT STORY - parallel render + final mix (28 Dec 2026).
  python tools/uls_final.py render [workers=6]     all video chunks (skips finished ones; delete out/uls/chunks to redo) + act stems
  python tools/uls_final.py mix                    voices + stems, duck, line report, loudnorm -14 LUFS / -1 dBTP, mux, .srt -> renders/unpicked_loot_story/
  python tools/uls_final.py sanity                 first 10 s only (video 0-240 of act 1 + mix) -> ..._SANITY_10s.mp4"""
import os, sys, json, subprocess, time, shutil
import numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path[:0] = [os.path.join(ROOT, 'examples'), ROOT, os.path.join(ROOT, 'tools')]
ACTS = ['uls_act1', 'uls_act2', 'uls_act3', 'uls_act4', 'uls_outro']; OUT = os.path.join(ROOT, 'out'); CH = os.path.join(OUT, 'uls', 'chunks'); REN = os.path.join(ROOT, '..', 'renders', 'unpicked_loot_story'); SR = 48000; STEP = 180
SLUG = 'unpicked_loot_story_16x9_FINAL'; DUCK = -9.0; FXD = -5.0
def ff(*a): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True)
def info():
    """act lengths + absolute line starts"""
    import importlib; res = []; t0 = 0.0
    for i, a in enumerate(ACTS): m = importlib.import_module(a); res.append(dict(act=a, k=i + 1, N=m.N, dur=m.N / 24, t0=t0, at=dict(m.LN.at) if hasattr(m, 'LN') and i < 4 else {})); t0 += m.N / 24
    return res
def job(a):
    act, k, lo, hi = a; dst = os.path.join(CH, f'uls{k}_{lo:05d}.mp4')
    if os.path.exists(dst): return 0
    env = dict(os.environ, PART=f'{lo}:{hi}', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1'); r = subprocess.run([sys.executable, os.path.join(ROOT, 'examples', act + '.py')], env=env, cwd=ROOT, capture_output=True, text=True)
    if r.returncode: print(act, lo, r.stderr[-900:], flush=True); return 1
    shutil.move(os.path.join(OUT, f'uls{k}_{lo:05d}.mp4'), dst); print('ok', act, lo, hi, flush=True); return 0
def stems(acts=ACTS):
    P = [subprocess.Popen([sys.executable, os.path.join(ROOT, 'examples', a + '.py')], env=dict(os.environ, PART='audio'), cwd=ROOT) for a in acts]
    if any([p.wait() for p in P]): sys.exit('audio failed')
def render(workers):
    os.makedirs(CH, exist_ok=True); t = time.time(); stems(); J = [(i['act'], i['k'], lo, min(i['N'], lo + STEP)) for i in info() for lo in range(0, i['N'], STEP)]
    with ThreadPoolExecutor(workers) as ex: bad = sum(ex.map(job, J))
    print('chunks', len(J), 'failed', bad, f'{time.time() - t:.0f} s', flush=True); sys.exit(1 if bad else 0)
def env_(n, wins, db, att=0.10, rel=0.35):
    g = np.ones(n); lo = 10 ** (db / 20)
    for a, b in wins: g[max(0, int((a - att) * SR)):min(n, int((b + 0.08) * SR))] = lo
    k = int(rel * SR); x = np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]); c = np.cumsum(np.concatenate([[0.0], x])); y = (c[k:] - c[:-k]) / k; return y[k // 2:k // 2 + n]
def cavern(v):
    """slight stone-hall tail for the boss: sparse decaying echoes, dark"""
    from scipy.signal import butter, sosfilt, fftconvolve
    r = np.random.default_rng(3); n = int(0.7 * SR); h = np.zeros(n)
    for i in range(90): t = 0.03 + 0.64 * r.random(); h[int(t * SR)] += r.choice([-1, 1]) * np.exp(-t * 6.5)
    h /= np.sqrt((h ** 2).sum()); w = sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), fftconvolve(v, h)); return np.concatenate([v, np.zeros(n - 1)]) + 0.16 * w
def mixdown(I, end=None):
    S = json.load(open(os.path.join(ROOT, 'tts', 'uls', 'script.json'), encoding='utf-8')); mus = []; fx = []
    for i in I:
        n = int(round(i['dur'] * SR))
        for nm, L in (('mus', mus), ('fx', fx)): y = np.load(os.path.join(OUT, f"uls{i['k']}_{nm}.npy")).astype(np.float64)[:n]; L.append(np.pad(y, ((0, n - len(y)), (0, 0))))
    mus = np.concatenate(mus); fx = np.concatenate(fx); N = len(mus); vo = np.zeros((N, 2)); LN = []
    lines = [(k, i['t0'] + t) for i in I for k, t in i['at'].items()]
    for k, t in sorted(lines, key=lambda x: x[1]):
        if t >= N / SR: continue
        v, sr = sf.read(os.path.join(ROOT, 'tts', 'uls', k + '.wav')); assert sr == SR; d = len(v) / SR; act = np.abs(v) > 0.02 * np.abs(v).max(); v = v * (0.1 / np.sqrt((v[act] ** 2).mean()))
        ch = k.startswith('L18'); v = v * (0.55 if ch else 1.0); p = {'L18s': -0.6, 'L18g': 0.3, 'L18h': 0.6, 'L18a': -0.3}.get(k, 0.0); w = cavern(v) if S[k]['spk'] == 'BOSS' else v; a = int(t * SR); b = min(N, a + len(w))
        vo[a:b, 0] += w[:b - a] * np.sqrt((1 - p) / 2) * 1.414; vo[a:b, 1] += w[:b - a] * np.sqrt((1 + p) / 2) * 1.414; LN.append((k, t, t + d, S[k]['spk'], S[k]['text']))
    wins = [(a, b) for _, a, b, _, _ in LN]; bg = mus * env_(N, wins, DUCK)[:, None] + fx * env_(N, wins, FXD)[:, None]; rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); low = []
    for k, a, b, s, _ in LN:                                                          # every line >= +12 dB over the ducked background: turn the bed under that line down if it is not
        i, j = int(a * SR), int(b * SR); r = rms(vo[i:j]) - rms(bg[i:j])
        if r < 12.5: bg *= env_(N, [(a, b)], r - 12.7, 0.05, 0.12)[:, None]
        low.append((k, s, a, r, rms(vo[i:j]) - rms(bg[i:j])))
    for i, (k, s, a, r0, r) in enumerate(low): nx = LN[i + 1][1] - LN[i][2] if i + 1 < len(LN) else 9; print(f'{k:5s} {s:7s} @ {a:7.2f}  voice/bg {r0:+5.1f} -> {r:+5.1f} dB   gap to next {nx:+.2f} s' + ('' if r >= 12 else '   LOW'))
    return bg + vo, LN
def master(mix, dst):
    from scipy.signal import butter, sosfilt
    mix = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), mix, axis=0); mix = mix / np.abs(mix).max() * 0.89; raw = os.path.join(OUT, 'uls', 'raw.wav'); sf.write(raw, mix.astype(np.float32), SR, subtype='PCM_24')
    pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:makeup=2'
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', raw, '-af', pre + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True); m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    gain = -14.0 - float(m['input_i'])                                               # fixed gain + oversampled limiter: no pumping
    for _ in range(3):
        ff('-i', raw, '-af', f'{pre},volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60,aresample=48000', '-ar', '48000', '-c:a', 'pcm_s24le', dst); e = subprocess.run(['ffmpeg', '-nostdin', '-i', dst, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; e = e[e.rindex('Summary:'):]; I_ = float(e.split('I:')[1].split('LUFS')[0]); gain += -14.0 - I_
    print('master', I_, 'LUFS, peak', e.split('Peak:')[1].split('dBFS')[0].strip(), 'dBTP')
def srt(LN, path):
    from dns_final import ts
    S = json.load(open(os.path.join(ROOT, 'tts', 'uls', 'script.json'), encoding='utf-8')); cues = []; ho = False
    for k, a, b, s, text in LN:
        if k.startswith('L18'):
            if not ho: cues.append([a, a + 1.2, 'ALL: ' + text]); ho = True
            continue
        toks = text.split(); W = S[k]['words']; n = len(toks); tm = [a + (W[min(len(W) - 1, int(round(j * (len(W) - 1) / max(1, n - 1))))][0]) for j in range(n)]; cur = []
        for j, w in enumerate(toks):
            if not cur: st = tm[j]
            cur.append(w); tx = ' '.join(cur); last = j == n - 1
            if last or (w[-1] in '.?!' and len(tx) > 16) or len(tx) > 62: cues.append([st, b if last else tm[j + 1], tx]); cur = []
    for i, c in enumerate(cues): c[1] = min(max(c[1] + 0.15, c[0] + 0.9), cues[i + 1][0] - 0.04 if i + 1 < len(cues) else 1e9)
    def two(s):
        if len(s) <= 40: return s
        w = s.split(); return min((' '.join(w[:i]) + '\n' + ' '.join(w[i:]) for i in range(1, len(w))), key=lambda x: max(map(len, x.split('\n'))))
    open(path, 'w', encoding='utf-8').write(''.join(f'{i + 1}\n{ts(a)} --> {ts(b)}\n{two(t)}\n\n' for i, (a, b, t) in enumerate(cues)))
def concat(files, dst): p = os.path.join(OUT, 'uls', 'list.txt'); open(p, 'w').write(''.join(f"file '{f.replace(chr(92), '/')}'\n" for f in files)); ff('-f', 'concat', '-safe', '0', '-i', p, '-c', 'copy', dst)
def main():
    os.makedirs(REN, exist_ok=True); os.makedirs(CH, exist_ok=True); cmd = sys.argv[1]
    if cmd == 'render': render(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    I = info(); wav = os.path.join(OUT, 'uls', 'master.wav')
    if cmd == 'sanity':
        stems(ACTS[:1]); P = [subprocess.Popen([sys.executable, os.path.join(ROOT, 'examples', 'uls_act1.py')], env=dict(os.environ, PART=f'{a}:{a + 40}'), cwd=ROOT) for a in range(0, 240, 40)]; assert not any([p.wait() for p in P]); mix, LN = mixdown(I[:1]); master(mix[:10 * SR], wav)
        v = os.path.join(OUT, 'uls', 'v.mp4'); concat([os.path.join(OUT, f'uls1_{a:05d}.mp4') for a in range(0, 240, 40)], v); ff('-i', v, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', os.path.join(REN, 'unpicked_loot_story_SANITY_10s.mp4')); return
    mix, LN = mixdown(I); master(mix, wav); srt(LN, os.path.join(REN, SLUG + '.srt')); v = os.path.join(OUT, 'uls', 'v.mp4'); concat([os.path.join(CH, f"uls{i['k']}_{lo:05d}.mp4") for i in I for lo in range(0, i['N'], STEP)], v)
    ff('-i', v, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', os.path.join(REN, SLUG + '.mp4')); print('wrote', os.path.join(REN, SLUG + '.mp4'), 'frames', sum(i['N'] for i in I), 'dur', sum(i['dur'] for i in I))
if __name__ == '__main__': main()
