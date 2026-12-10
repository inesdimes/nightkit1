"""Dungeon Night Shift - FINAL: Enes's narrator over the 5 rendered acts (Stage 3, 11 Dec 2026).
  python tools/dns_final.py
Needs: renders/dungeon_night_shift/act*.mp4 (tools/render_dns.py with the voice-fitted timings.json), out/dns<k>.wav (act mixes),
out/dns_voice/<n>.wav + lengths.json (tools/tts/dns_voice.py prep) and words.json (tools/tts/dns_words.py).
- every line starts 0.15 s into its narrator slot; music + SFX + beds duck -6 dB under the voice (80 ms down / 300 ms up)
- the voice gain is set so every line sits >= +12 dB over the ducked background (printed per line)
- master: two-pass loudnorm -14 LUFS, true peak -1 dBTP -> dungeon_night_shift_FINAL_1080p.mp4 (video streams copied)
- dungeon_night_shift.srt: narrator words only (the PS1 character boxes stay burned in), corrected Whisper mishearings (FIX)"""
import os, sys, json, re, subprocess
import numpy as np, soundfile as sf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
import dns_common as C
SR = 48000; LEAD = 0.15; DUCK_DB = -6.0; VD = os.path.join(ROOT, 'out', 'dns_voice')
OUTV = os.path.join(C.RENDERS, 'dungeon_night_shift_FINAL_1080p.mp4'); OUTS = os.path.join(C.RENDERS, 'dungeon_night_shift.srt')
# Whisper mishearings, corrected from the context of the episode: (line, heard) -> written
FIX = {('4', 'say'): 'says', ('6', 'Poused'): 'Paused', ('6', 'bad'): 'bedtime.', ('7', 'animal.'): 'anymore.', ('7', 'tap'): 'tape', ('7', 'rips.'): 'ribs.',
       ('9', 'Ivan'): 'iron', ('9', 'pets'): 'pelts', ('10', 'Rob'): 'Bob', ('11', 'mocks.'): 'marks.', ('11', 'pulse.'): 'poses.', ('12', 'again'): 'again.'}
DROP = {('6', 'time.')}                                                       # "bad time." -> "bedtime."
TIM = C.load_timings()
def words():
    W = json.load(open(os.path.join(VD, 'words.json'), encoding='utf-8')); out = {}
    for n, ws in W.items():
        res = []
        for a, b, w in ws:
            if (n, w) in DROP and res: res[-1][1] = b; continue
            res.append([a, b, FIX.get((n, w), FIX.get((n, w.rstrip('.,')), w)) if (n, w) in FIX or (n, w.rstrip('.,')) in FIX else w])
        out[n] = res
    return out
def lines():
    """[(n, act index, absolute start in the episode, wav)]"""
    out = []; n = 0; t_act = 0.0
    for k, a in enumerate(C.ACTS):
        t = 0.0
        for sg in TIM[a]['segments']:
            if sg['kind'] == 'narrator':
                n += 1; out.append((n, k, t_act + t + LEAD, t + LEAD))
            t += sg['dur']
        t_act += TIM[a]['duration']
    return out
def env(n_, wins, db, att=0.08, rel=0.3):
    g = np.ones(n_); lo = 10 ** (db / 20)
    for a, b in wins: g[max(0, int((a - att) * SR)):min(n_, int((b + 0.05) * SR))] = lo
    k = int(rel * SR); x = np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]); c = np.cumsum(np.concatenate([[0.0], x])); y = (c[k:] - c[:-k]) / k
    return y[k // 2:k // 2 + n_]
def main():
    L = lines(); bgs = []; vo = []
    for k, a in enumerate(C.ACTS):
        y, sr = sf.read(os.path.join(ROOT, 'out', f'dns{k}.wav')); assert sr == SR
        n_ = int(round(TIM[a]['duration'] * SR)); y = y[:n_] if len(y) >= n_ else np.pad(y, ((0, n_ - len(y)), (0, 0)))
        bgs.append(y)
    bg = np.concatenate(bgs, 0); N = len(bg); voice = np.zeros(N); wins = []
    for n, k, t0, _ in L:
        v, sr = sf.read(os.path.join(VD, f'{n}.wav')); i = int(t0 * SR); j = min(N, i + len(v)); voice[i:j] += v[:j - i]; wins.append((t0, t0 + len(v) / SR))
    bg = bg * env(N, wins, DUCK_DB)[:, None]
    # voice gain: every line >= +12 dB over the ducked background (A-weighting skipped: plain RMS, as the earlier MIXREPORTs)
    need = []
    for (a, b) in wins:
        i, j = int(a * SR), int(b * SR); vr = np.sqrt((voice[i:j] ** 2).mean()); br = np.sqrt((bg[i:j].mean(1) ** 2).mean()) + 1e-9; need.append(12.5 - 20 * np.log10(vr / br))
    g = 10 ** (max(0.0, max(need)) / 20); voice *= g
    for (n, k, t0, _), (a, b) in zip(L, wins):
        i, j = int(a * SR), int(b * SR); print(f'line {n:2d} @ {t0:7.2f}s  voice/background {20 * np.log10(np.sqrt((voice[i:j] ** 2).mean()) / (np.sqrt((bg[i:j].mean(1) ** 2).mean()) + 1e-9)):+5.1f} dB')
    mix = bg + voice[:, None]; mix /= max(1e-9, np.abs(mix).max()) / 0.9
    raw = os.path.join(ROOT, 'out', 'dns_final_raw.wav'); sf.write(raw, mix.astype(np.float32), SR, subtype='PCM_24')
    # two-pass loudnorm -14 LUFS / -1 dBTP
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.88:level=false")
    master = os.path.join(ROOT, 'out', 'dns_final_master.wav')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', str(SR), master], check=True)
    lst = os.path.join(ROOT, 'out', 'dns_final_list.txt'); open(lst, 'w').write(''.join(f"file '{os.path.join(C.RENDERS, TIM[a]['file']).replace(chr(92), '/')}'\n" for a in C.ACTS))
    vid = os.path.join(ROOT, 'out', 'dns_final_video.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-map', '0:v', '-c', 'copy', vid], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', vid, '-i', master, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
                    '-shortest', '-movflags', '+faststart', OUTV], check=True)
    srt(L)
    print('wrote', OUTV, OUTS)
def ts(t):
    t = max(0.0, t); h = int(t // 3600); mi = int(t % 3600 // 60); s = int(t % 60); ms = int(round((t - int(t)) * 1000))
    if ms == 1000: s += 1; ms = 0
    return f'{h:02d}:{mi:02d}:{s:02d},{ms:03d}'
def srt(L):
    W = words(); cues = []
    for n, k, t0, _ in L:
        cur = []
        for i, (a, b, w) in enumerate(W[str(n)]):
            cur.append((t0 + a, t0 + b, w)); text = ' '.join(x[2] for x in cur)
            nxt = W[str(n)][i + 1] if i + 1 < len(W[str(n)]) else None
            end_sent = w[-1:] in '.?!'; gap = (nxt[0] - b) if nxt else 9
            if (end_sent and len(text) > 18) or len(text) > 70 or gap > 0.7 or nxt is None:
                cues.append([cur[0][0], cur[-1][1], text]); cur = []
    for i, c in enumerate(cues):                                                  # hold each cue a little, never into the next one
        nxt = cues[i + 1][0] if i + 1 < len(cues) else c[1] + 1.0; c[1] = min(max(c[1] + 0.25, c[0] + 1.0), nxt - 0.04)
    def two(s):
        if len(s) <= 42: return s
        ws = s.split(' '); best = None
        for i in range(1, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:]); sc = max(len(a), len(b))
            if best is None or sc < best[0]: best = (sc, a + '\n' + b)
        return best[1]
    open(OUTS, 'w', encoding='utf-8').write(''.join(f'{i + 1}\n{ts(a)} --> {ts(b)}\n{two(t)}\n\n' for i, (a, b, t) in enumerate(cues)))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'srt': srt(lines()); print(open(OUTS, encoding='utf-8').read()[:1500])
    else: main()
