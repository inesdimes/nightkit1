"""Dungeon Night Shift - Enes's narrator recordings (Stage 3, 11 Dec 2026).
renders/dungeon_night_shift/vocals/<n>.ogg (n = 1..13 = narrator slots 01_..13_ of projects/dungeon_night_shift/timings.json)
  python tools/tts/dns_voice.py prep        # chain + trim -> out/dns_voice/<n>.wav, prints length vs slot, writes out/dns_voice/lengths.json
  python tools/tts/dns_voice.py fit         # updates the narrator 'dur' in timings.json where a line is > 1 s off (or would not fit) -> lists acts to re-render
Chain (Enes's spec): highpass=f=90, lowpass=f=7500, acompressor, dynaudnorm. Trim: speech found on the filtered-only signal (-34 dB under the peak,
runs >= 50 ms), at least 0.10 s of air kept before / after (>= 0.06 s asked), 12 ms fades. Pauses inside a line are kept as read."""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'examples')); sys.path.insert(0, REPO)
import dns_common as C
SRC = os.path.join(C.RENDERS, 'vocals'); OUTD = os.path.join(REPO, 'out', 'dns_voice'); os.makedirs(OUTD, exist_ok=True)
SR = 48000; AIR = 0.10; FADE = 0.012; LEAD = 0.15; TAIL = 0.30
FILT = 'highpass=f=90,lowpass=f=7500'
CHAIN = FILT + ',acompressor=threshold=-21dB:ratio=3:attack=8:release=180:makeup=2:knee=4,dynaudnorm=f=200:g=15:p=0.9:m=6:s=8'
def ff(src, af):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-af', af, '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)
def slots():
    out = []
    for a in C.ACTS:
        for sg in C.load_timings()[a]['segments']:
            if sg['kind'] == 'narrator': out.append((a, sg['id'], sg['dur']))
    return out
def prep():
    S = slots(); res = []
    for n, (act, sid, dur) in enumerate(S, 1):
        src = os.path.join(SRC, f'{n}.ogg'); y = ff(src, CHAIN); ref = ff(src, FILT); m = min(len(y), len(ref)); y, ref = y[:m], ref[:m]
        fr = int(0.01 * SR); k = len(ref) // fr; db = 20 * np.log10(np.sqrt((ref[:k * fr].reshape(k, fr) ** 2).mean(1)) + 1e-9); db -= db.max()
        sp = db > -34; idx = np.where(sp)[0]
        runs = []; i = 0
        while i < len(idx):
            j = i
            while j + 1 < len(idx) and idx[j + 1] == idx[j] + 1: j += 1
            if idx[j] - idx[i] + 1 >= 5: runs.append((idx[i], idx[j]))
            i = j + 1
        a = max(0, runs[0][0] * fr - int(AIR * SR)); b = min(len(y), (runs[-1][1] + 1) * fr + int(AIR * SR))
        y = y[a:b]; f = int(FADE * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        sf.write(os.path.join(OUTD, f'{n}.wav'), y.astype(np.float32), SR, subtype='PCM_16')
        L = len(y) / SR; res.append(dict(n=n, act=act, slot=sid, slot_dur=dur, voice=round(L, 3), need=round(L + LEAD + TAIL, 3), diff=round(L - dur, 3)))
        print(f'{n:2d} {sid:22s} slot {dur:5.2f}  voice {L:5.2f}  diff {L - dur:+5.2f}')
    json.dump(res, open(os.path.join(OUTD, 'lengths.json'), 'w'), indent=1)
def fit():
    res = json.load(open(os.path.join(OUTD, 'lengths.json'))); doc = json.load(open(C.TIMINGS, encoding='utf-8')); touched = set()
    for r in res:
        segs = doc['acts'][r['act']]['segments']; sg = [s for s in segs if s['id'] == r['slot']][0]
        if abs(r['voice'] - sg['dur']) > 1.0 or r['need'] > sg['dur']:
            new = round(r['need'] + 0.2, 2); print(f"{r['slot']}: {sg['dur']} -> {new}"); sg['dur'] = new; touched.add(r['act'])
    json.dump(doc, open(C.TIMINGS, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); C.write_timings()
    print('acts to re-render:', ','.join(str(C.ACTS.index(a)) for a in C.ACTS if a in touched))
if __name__ == '__main__':
    {'prep': prep, 'fit': fit}[sys.argv[1]]()
