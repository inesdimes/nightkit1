"""VOICE PIPELINE - real human narrator recordings -> clean clips -> (optional) the final mix + .srt  (Insert Disc 2, 10 Dec 2026)

One command per stage, every format FFmpeg reads (.wav .m4a .mp3 .ogg .opus .flac ...):

  python scripts/voice_pipeline.py --project <slug>
      1. reads the raw takes (one file per line, ordered by the first number in the name: 1.m4a, Kayit (2).ogg, 03_hook.wav ...)
         from --raw, else projects/<slug>/audio/voice_raw/, else audio/voice_raw/
      2. per clip, the light PS1 narrator polish (speech stays clear, no robot effects):
            highpass=f=90, lowpass=f=7500  ->  acompressor  ->  dynaudnorm
      3. head / tail silence trimmed (speech found on the filtered take BEFORE the compressor lifts the pauses), but the speech
         keeps >= 0.06 s of clean tail pad at each end + a 0.015 s micro fade, so a soft last consonant is never cut
         (the end is followed down to -50 dB under the peak, not only to the -34 dB speech threshold);
         long pauses inside a take are squeezed to --max-pause, never below 0.08 s (a breath stays)
      4. every clip measured with ffprobe and compared with projects/<slug>/timings.json: a narrator slot that differs from its
         clip by more than 1.0 s is reported with the 'dur' it should get
      -> projects/<slug>/audio/voice_clean/NN_<name>.wav + projects/<slug>/audio/voice_report.json

  python scripts/voice_pipeline.py --project <slug> --mix --video render.mp4 [--bed music.wav --bed sfx.wav] [--out final.mp4]
      5. places the clean clips at their timings.json starts (else one after another from 0.1 s with --gap between them),
         ducks the bed (the video's own audio + every --bed) by -9 dB while the narrator speaks (soft attack / release),
         reports voice-over-bed per line (house rule >= +12 dB), two-pass loudnorm to -14 LUFS / true peak -1.0 dBTP,
         muxes it onto the video (video stream copied) and writes a YouTube-ready <out>.srt from the clips' real timing.
         The .srt is never burned into the picture (16:9 long-form: upload it as a subtitle file).
         Subtitle text: --text FILE (one line per clip), else projects/<slug>/lines.txt, else 'text' in timings.json.

timings.json shapes understood: {"lines": [{"id", "dur", "start"?, "text"?}, ...]} or any nesting of segments with
"kind": "narrator" (dungeon_night_shift: acts -> segments; pick one act with --act). A clip matches a segment by id in its
file name, else by order. Run with --help for every option."""
import os, sys, re, glob, json, math, argparse, subprocess, shutil, tempfile
import numpy as np
import soundfile as sf

try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
SR = 48000; FR = 0.01
CHAIN_EQ = 'highpass=f=90,lowpass=f=7500'
CHAIN = CHAIN_EQ + (',acompressor=threshold=-21dB:ratio=3:attack=8:release=180:makeup=2:knee=4'
                    ',dynaudnorm=f=200:g=15:p=0.9:m=6:s=8')
AUDIO_EXT = ('.wav', '.m4a', '.mp3', '.ogg', '.opus', '.flac', '.aac', '.wma', '.webm', '.mp4')
MIN_PAD, MIN_BREATH, FADE = 0.06, 0.08, 0.015

# ----------------------------------------------------------------------------------------------------------- ffmpeg helpers
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
def ff_decode(src, af=None, ch=1):
    """any file -> float32 numpy at 48 kHz (mono or stereo), optional filter chain"""
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-vn', '-ac', str(ch), '-ar', str(SR)]
    if af: cmd += ['-af', af]
    cmd += ['-f', 'f32le', '-']
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode: raise SystemExit(f'ffmpeg could not read {src}:\n{p.stderr.decode(errors="replace")[-600:]}')
    y = np.frombuffer(p.stdout, np.float32)
    return y.reshape(-1, ch) if ch > 1 else y.copy()
def ffprobe_dur(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path])
    try: return float(r.stdout.strip())
    except ValueError: raise SystemExit(f'ffprobe could not measure {path}: {r.stderr[-300:]}')
def has_audio(path):
    r = run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', path])
    return bool(r.stdout.strip())
def ebur128(path):
    """integrated loudness (LUFS) and true peak (dBTP) of a file, measured by ffmpeg's ebur128"""
    r = run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    tail = r.stderr[r.stderr.rfind('Summary:'):]
    I = re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', tail); P = re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', tail)
    f = lambda m: float(m.group(1)) if m and m.group(1) != '-inf' else -math.inf
    return f(I), f(P)

# ----------------------------------------------------------------------------------------------------------- speech / trim
def frame_db(y):
    """level of each 10 ms frame in dB under the take's peak"""
    fr = int(FR * SR); n = max(1, len(y) // fr)
    rms = np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms) - 20 * np.log10(np.abs(y).max() + 1e-9), fr
def speech_runs(db, thr=-34.0, min_frames=5, join=30):
    """runs of frames over thr, at least min_frames long (a click is shorter); a short run right after speech is kept"""
    idx = np.where(db > thr)[0]; runs = []; i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and idx[j + 1] == idx[j] + 1: j += 1
        if j - i + 1 >= min_frames or (runs and idx[i] - runs[-1][1] < join): runs.append([int(idx[i]), int(idx[j])])
        i = j + 1
    return runs
def process_take(y, ref, pad=0.08, max_pause=0.40, tail_db=-50.0):
    """y = the take after the full chain, ref = after EQ only (same length). Returns (clip, info)."""
    n_ = min(len(y), len(ref)); y = y[:n_].astype(np.float64); ref = ref[:n_].astype(np.float64)
    db, fr = frame_db(ref); runs = speech_runs(db)
    if not runs: raise ValueError('no speech found (everything under -34 dB of the peak)')
    a, b = runs[0][0], runs[-1][1] + 1
    # follow the soft edges (an 'h' before, an 's' / 't' / breathy vowel after) down to tail_db, at most 0.15 s / 0.30 s
    k = 0
    while a > 0 and db[a - 1] > tail_db and k < 15: a -= 1; k += 1
    k = 0
    while b < len(db) and db[b] > tail_db and k < 30: b += 1; k += 1
    # squeeze long pauses inside the speech (on ref, before the compressor lifted them)
    keep = np.ones(n_, bool); cut = 0.0; mp = max(MIN_BREATH, max_pause); cuts = []
    if max_pause > 0:
        q = db < -34.0; i = a
        while i < b:
            if q[i]:
                j = i
                while j < b and q[j]: j += 1
                L = (j - i) * FR
                if L > mp:
                    c0 = i * fr + int(mp / 2 * SR); c1 = j * fr - int(mp / 2 * SR)
                    keep[c0:c1] = False; cut += (c1 - c0) / SR; cuts.append(c0)
                i = j
            else: i += 1
    s0, s1 = a * fr, min(n_, b * fr)
    body = y[s0:s1][keep[s0:s1]]
    # 6 ms crossfade-ish smoothing at each squeeze join (no click)
    if cuts:
        pos = np.cumsum(keep[s0:s1]) - 1; xf = int(0.006 * SR)
        for c0 in cuts:
            if c0 < s0 or c0 >= s1: continue
            p = int(pos[c0 - s0]);
            if xf < p < len(body) - xf: body[p - xf:p + xf] *= np.concatenate([np.linspace(1, 0.6, xf), np.linspace(0.6, 1, xf)])
    # the pad: real room tone where it exists, digital silence where the take started / ended too tight
    P = int(max(MIN_PAD, pad) * SR)
    pre = y[max(0, s0 - P):s0]; post = y[s1:min(n_, s1 + P)]
    pre = np.concatenate([np.zeros(P - len(pre)), pre]); post = np.concatenate([post, np.zeros(P - len(post))])
    clip = np.concatenate([pre, body, post])
    fl = int(FADE * SR); ramp = np.linspace(0, 1, fl)
    clip[:fl] *= ramp; clip[-fl:] *= ramp[::-1]
    clip = clip / (np.abs(clip).max() + 1e-9) * 10 ** (-1.0 / 20)          # peak -1 dBFS, the mix sets the loudness
    info = dict(raw=round(n_ / SR, 3), speech=round(len(body) / SR, 3), pad=round(P / SR, 3), squeezed=round(cut, 3),
                head_trim=round(max(0, s0 - P) / SR, 3), tail_trim=round(max(0, n_ - s1 - P) / SR, 3))
    return clip.astype(np.float32), info

# ----------------------------------------------------------------------------------------------------------- project files
def project_dir(a): return os.path.join(a.projects_root, a.project)
def raw_dir(a):
    for d in (a.raw, os.path.join(project_dir(a), 'audio', 'voice_raw'), os.path.join(REPO, 'audio', 'voice_raw')):
        if d and os.path.isdir(d): return d
    raise SystemExit('no raw folder: give --raw, or put the takes in projects/<slug>/audio/voice_raw/')
def list_takes(d):
    out = []
    for f in glob.glob(os.path.join(d, '*')):
        if not (os.path.isfile(f) and f.lower().endswith(AUDIO_EXT)): continue
        m = re.search(r'(\d+)', os.path.basename(f)); out.append((int(m.group(1)) if m else 10 ** 6, os.path.basename(f).lower(), f))
    return [f for *_, f in sorted(out)]
def narrator_segments(tj, act=None):
    """flat list of narrator slots from timings.json: dicts with id, dur, start (absolute if known), text"""
    if tj is None: return []
    if isinstance(tj.get('lines'), list):
        return [dict(id=str(s.get('id', i + 1)), dur=s.get('dur'), start=s.get('start'), text=s.get('text') or s.get('line'))
                for i, s in enumerate(tj['lines'])]
    out = []
    def walk(o, act_name):
        if isinstance(o, dict):
            if o.get('kind') == 'narrator' and 'dur' in o and (act is None or act_name == act):
                out.append(dict(id=str(o.get('id', len(out) + 1)), dur=o.get('dur'), start=o.get('abs_start', o.get('start')),
                                text=o.get('text') or o.get('line'), act=act_name))
            for k, v in o.items(): walk(v, k if (act_name is None and isinstance(v, dict) and 'segments' in v) else act_name)
        elif isinstance(o, list):
            for v in o: walk(v, act_name)
    walk(tj, None); return out
def match_segments(files, segs):
    """file -> segment: by id inside the file name first, the rest by order"""
    by = {}; used = set()
    for f in files:
        stem = os.path.splitext(os.path.basename(f))[0].lower()
        for s in segs:
            if s['id'] not in used and len(s['id']) > 2 and s['id'].lower() in stem: by[f] = s; used.add(s['id']); break
    rest = [s for s in segs if s['id'] not in used]
    for f in files:
        if f not in by and rest: by[f] = rest.pop(0)
    return by

# ----------------------------------------------------------------------------------------------------------- stage 1: clean
def stage_clean(a):
    pd = project_dir(a); rd = raw_dir(a); od = os.path.join(pd, 'audio', 'voice_clean'); os.makedirs(od, exist_ok=True)
    files = list_takes(rd)
    if not files: raise SystemExit(f'no audio files in {rd}')
    tj_path = os.path.join(pd, 'timings.json'); tj = json.load(open(tj_path, encoding='utf-8')) if os.path.exists(tj_path) else None
    segs = narrator_segments(tj, a.act); seg_of = match_segments(files, segs)
    for old in glob.glob(os.path.join(od, '*.wav')): os.remove(old)
    print(f'raw takes: {rd}  ({len(files)} files)   timings: {"timings.json, %d narrator slots" % len(segs) if tj else "none"}')
    rows = []; warn = []
    for i, f in enumerate(files, 1):
        y = ff_decode(f, CHAIN); ref = ff_decode(f, CHAIN_EQ)
        try: clip, info = process_take(y, ref, a.pad, a.max_pause)
        except ValueError as e: warn.append(f'{os.path.basename(f)}: {e}'); continue
        stem = re.sub(r'[^A-Za-z0-9_-]+', '_', os.path.splitext(os.path.basename(f))[0]).strip('_')[:40] or 'line'
        dst = os.path.join(od, f'{i:02d}_{stem}.wav'); sf.write(dst, clip, SR, subtype='PCM_24')
        dur = ffprobe_dur(dst); s = seg_of.get(f)
        row = dict(n=i, src=os.path.basename(f), clip=os.path.relpath(dst, pd), dur=round(dur, 3), **info)
        if s:
            row['segment'] = s['id']; row['slot'] = s['dur']; row['start'] = s.get('start'); row['text'] = s.get('text')
            if s['dur'] is not None:
                d = dur - float(s['dur']); row['diff'] = round(d, 2)
                if abs(d) > 1.0:
                    row['update'] = round(dur + a.slot_air, 2)
                    warn.append(f'segment "{s["id"]}"{" (" + s["act"] + ")" if s.get("act") else ""}: slot {s["dur"]:.2f} s, '
                                f'voice {dur:.2f} s ({d:+.2f}) -> set "dur": {row["update"]} in timings.json and re-render that scene')
        rows.append(row)
    if segs and len(segs) != len(files): warn.append(f'{len(files)} takes but {len(segs)} narrator slots in timings.json')
    print(f'\n {"#":>2}  {"source":<26} {"raw":>6} {"clip":>6} {"squeeze":>7}  {"slot":>6} {"diff":>6}  segment')
    for r in rows:
        print(f' {r["n"]:>2}  {r["src"][:26]:<26} {r["raw"]:>6.2f} {r["dur"]:>6.2f} {r["squeezed"]:>7.2f}  '
              f'{(r.get("slot") or 0):>6.2f} {r.get("diff", 0):>+6.2f}  {r.get("segment", "-")}')
    tot = sum(r['dur'] for r in rows)
    print(f'\n total voice {tot:.2f} s in {len(rows)} clips (pad {max(MIN_PAD, a.pad):.3f} s + {FADE} s fade at each end) -> {od}')
    rep = dict(project=a.project, raw_dir=rd, settings=dict(chain=CHAIN, pad=max(MIN_PAD, a.pad), fade=FADE, max_pause=a.max_pause,
               min_breath=MIN_BREATH, slot_air=a.slot_air, act=a.act), clips=rows, total=round(tot, 3), warnings=warn)
    json.dump(rep, open(os.path.join(pd, 'audio', 'voice_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for w in warn: print(' WARN', w)
    if not warn: print(' every clip is within 1.0 s of its slot' if segs else ' (no timings.json: nothing to compare)')
    return rep

# ----------------------------------------------------------------------------------------------------------- stage 2: mix
def smooth(x, n):
    """moving average via cumsum (a long np.convolve kernel takes minutes on a whole episode)"""
    if n <= 1: return x
    c = np.cumsum(np.concatenate([np.zeros(1), x])); h = n // 2
    i0 = np.clip(np.arange(len(x)) - h, 0, len(x)); i1 = np.clip(np.arange(len(x)) + h + 1, 0, len(x))
    return (c[i1] - c[i0]) / (i1 - i0)
def srt_time(t):
    ms = int(round(max(0.0, t) * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
def cue_split(text, maxc=84):
    """a line -> cues of <= maxc characters (sentence / comma boundaries first), each wrapped into <= 2 rows of ~42"""
    parts = [p.strip() for p in re.split(r'(?<=[.!?…])\s+', text.strip()) if p.strip()]; cues = []
    for p in parts:
        while len(p) > maxc:
            cut = max(p.rfind(', ', 0, maxc), p.rfind(' ', 0, maxc)); cut = cut if cut > 20 else maxc
            cues.append(p[:cut + (1 if p[cut:cut + 1] == ',' else 0)].strip()); p = p[cut + 1:].strip()
        if p: cues.append(p)
    def two(s):
        if len(s) <= 42: return s
        m = len(s) // 2; l = s.rfind(' ', 0, m + 8); r = s.find(' ', m - 8); k = l if l > 0 and (r < 0 or m - l <= r - m) else r
        return s if k <= 0 else s[:k] + '\n' + s[k + 1:]
    return [two(c) for c in cues]
def stage_mix(a):
    pd = project_dir(a); rp = os.path.join(pd, 'audio', 'voice_report.json')
    rep = json.load(open(rp, encoding='utf-8')) if (os.path.exists(rp) and not a.reclean) else stage_clean(a)
    clips = rep['clips']
    if not clips: raise SystemExit('no clean clips')
    # length of the programme
    vid = a.video; dur_v = ffprobe_dur(vid) if vid else None
    # placement: timings.json start, else back to back from --lead
    t = a.lead; place = []
    for c in clips:
        st = c.get('start') if (c.get('start') is not None and not a.sequential) else t
        place.append(float(st)); t = float(st) + c['dur'] + a.gap
    total = dur_v or (place[-1] + clips[-1]['dur'] + a.tail)
    N = int(round(total * SR)); voice = np.zeros(N, np.float32); active = np.zeros(N, np.float32)
    texts = None
    tf = a.text or (os.path.join(pd, 'lines.txt') if os.path.exists(os.path.join(pd, 'lines.txt')) else None)
    if tf: texts = [l.strip() for l in open(tf, encoding='utf-8') if l.strip()]
    spans = []
    for k, (c, st) in enumerate(zip(clips, place)):
        y, sr = sf.read(os.path.join(pd, c['clip']), dtype='float32'); assert sr == SR
        i0 = int(round(st * SR)); i1 = min(N, i0 + len(y))
        if i0 >= N: print(f' WARN clip {c["n"]} starts at {st:.2f} s, after the end ({total:.2f} s): skipped'); continue
        voice[i0:i1] += y[:i1 - i0] * 10 ** (a.voice_gain / 20)
        s0, s1 = st + c.get('pad', MIN_PAD), st + c['dur'] - c.get('pad', MIN_PAD)
        active[int(s0 * SR):min(N, int(s1 * SR))] = 1.0; spans.append((k, s0, min(s1, total)))
    # the bed: the video's own audio + every --bed file
    bed = np.zeros((N, 2), np.float32); beds = []
    if vid and has_audio(vid): beds.append((vid, 0.0))
    for b in a.bed or []: beds.append((b, a.bed_gain))
    for path, g in beds:
        x = ff_decode(path, ch=2)[:N]; bed[:len(x)] += x * 10 ** (g / 20)
    # ducking: -9 dB while the narrator talks, 80 ms in, 300 ms out
    att, rel = int(0.08 * SR), int(0.30 * SR)
    win = active.copy()
    on = np.flatnonzero(np.diff(np.concatenate([[0], active])) > 0); off = np.flatnonzero(np.diff(np.concatenate([active, [0]])) < 0)
    for i in on: win[max(0, i - att):i] = 1.0
    for i in off: win[i:min(N, i + rel)] = 1.0
    g = 1.0 - (1.0 - 10 ** (a.duck / 20)) * smooth(win, int(0.12 * SR))
    mix = bed * g[:, None] + voice[:, None]
    # stings (12 Dec 2026, CLAUDE.md s.8): hard one-shot SFX laid AFTER the ducking (the 0.0 s CLANG would else be ducked -9 dB by the
    # narrator who starts at 0.1 s); level: peak = the narrator's loudest peak + --sting-db
    vpk = float(np.abs(voice).max()) or 1.0
    for spec in a.sting or []:
        path, _, at = spec.partition('@'); at = float(at or 0.0); x = ff_decode(path, ch=2)
        x = x / max(1e-9, float(np.abs(x).max())) * vpk * 10 ** (a.sting_db / 20); i0 = int(round(at * SR)); i1 = min(N, i0 + len(x))
        mix[i0:i1] += x[:i1 - i0]; print(f' sting {os.path.basename(path)} @ {at:.2f} s, peak {20 * math.log10(vpk) + a.sting_db:+.1f} dBFS (narrator peak {a.sting_db:+.1f} dB), not ducked')
    # voice over bed, per line (house rule >= +12 dB)
    print(f'\n voice over bed per line (ducking {a.duck:+.0f} dB; house rule >= +12 dB):')
    lines_rep = []
    for k, s0, s1 in spans:
        i0, i1 = int(s0 * SR), int(s1 * SR); v = voice[i0:i1]; bd = (bed[i0:i1] * g[i0:i1, None]).mean(1)
        rv = 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9); rb = 20 * np.log10(np.sqrt((bd ** 2).mean()) + 1e-9)
        d = rv - rb if np.abs(bd).max() > 1e-6 else math.inf; ok = d >= 12
        lines_rep.append(dict(clip=clips[k]['n'], start=round(s0, 2), voice_db=round(float(rv), 1), bed_db=round(float(rb), 1), over=None if d == math.inf else round(float(d), 1)))
        print(f'  clip {clips[k]["n"]:>2} @ {s0:6.2f} s   voice {rv:6.1f} dB   bed {rb:6.1f} dB   {("+%.1f dB" % d) if d != math.inf else "no bed":>9}  {"ok" if ok else "LOW - lower the bed (--bed-gain) or raise --voice-gain"}')
    # loudness: two passes of loudnorm (-14 LUFS, -1 dBTP), re-checked after the AAC encode
    out = a.out or (os.path.splitext(vid)[0] + '_mix.mp4' if vid else os.path.join(pd, 'audio', 'final_mix.wav'))
    tmpd = tempfile.mkdtemp(prefix='vp_'); raw = os.path.join(tmpd, 'mix.wav'); sf.write(raw, mix, SR, subtype='FLOAT')
    tp_target = a.tp
    for attempt in range(3):
        m = run(['ffmpeg', '-nostdin', '-hide_banner', '-i', raw, '-af', f'loudnorm=I={a.lufs}:TP={tp_target}:LRA=11:print_format=json', '-f', 'null', '-'])
        js = json.loads(m.stderr[m.stderr.rfind('{'):m.stderr.rfind('}') + 1])
        af = (f'loudnorm=I={a.lufs}:TP={tp_target}:LRA=11:measured_I={js["input_i"]}:measured_TP={js["input_tp"]}:'
              f'measured_LRA={js["input_lra"]}:measured_thresh={js["input_thresh"]}:offset={js["target_offset"]}:linear=true,aresample={SR}')
        if vid:
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', vid, '-i', raw, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                   '-af', af, '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-t', f'{total:.3f}', '-movflags', '+faststart', out]
        else:
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af', af, '-c:a', 'pcm_s24le', out]
        r = run(cmd)
        if r.returncode: raise SystemExit('ffmpeg mux failed: ' + r.stderr[-800:])
        I, TP = ebur128(out)
        if TP <= a.tp + 0.05 or attempt == 2: break
        tp_target = round(tp_target - (TP - a.tp) - 0.1, 2)          # AAC overshoot: aim lower and encode again
    shutil.rmtree(tmpd, ignore_errors=True)
    # subtitles from the clips' real timing
    srt = os.path.splitext(out)[0] + '.srt'; cues = []; missing = 0
    for k, s0, s1 in spans:
        tx = (texts[k] if texts and k < len(texts) else None) or clips[k].get('text')
        if not tx: tx = f'[line {clips[k]["n"]}]'; missing += 1
        parts = cue_split(tx); L = sum(len(p) for p in parts); t0 = s0
        for p in parts:
            t1 = t0 + (s1 - s0) * len(p) / max(1, L); cues.append([t0, t1, p]); t0 = t1
    for i, c in enumerate(cues):                     # >= 0.7 s on screen when there is room, never overlapping the next cue
        nxt = cues[i + 1][0] if i + 1 < len(cues) else total
        c[1] = min(max(c[1], c[0] + 0.7), nxt - 0.02)
    with open(srt, 'w', encoding='utf-8') as fh:
        for i, (t0, t1, p) in enumerate(cues, 1): fh.write(f'{i}\n{srt_time(t0)} --> {srt_time(t1)}\n{p}\n\n')
    print(f'\n final: {out}\n   {I:.1f} LUFS (target {a.lufs}), true peak {TP:.1f} dBTP (limit {a.tp}), {total:.2f} s')
    print(f'   subtitles: {srt} ({len(cues)} cues{", %d lines without text - add --text or lines.txt" % missing if missing else ""}; not burned in)')
    res = dict(out=out, srt=srt, lufs=I, true_peak=TP, duration=round(total, 3), duck_db=a.duck, lines=lines_rep)
    json.dump(res, open(os.path.join(pd, 'audio', 'mix_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return res

def main(argv=None):
    ap = argparse.ArgumentParser(prog='voice_pipeline.py', formatter_class=argparse.RawDescriptionHelpFormatter,
        description='Real narrator takes -> clean clips (+ timings check) -> optional final mix with ducking, -14 LUFS / -1 dBTP and .srt.',
        epilog='examples:\n'
               '  python scripts/voice_pipeline.py --project dungeon_night_shift --act act1_reset_crew\n'
               '  python scripts/voice_pipeline.py --project my_short --raw ../hoarder\n'
               '  python scripts/voice_pipeline.py --project my_short --mix --video ../renders/my_short/v1.mp4 --bed music.wav --bed-gain -6\n')
    ap.add_argument('--project', required=True, help='project slug: works in projects/<slug>/ (timings.json, audio/)')
    ap.add_argument('--projects-root', default=os.path.join(REPO, 'projects'), help='folder that holds the projects (default: repo/projects)')
    ap.add_argument('--raw', help='folder of raw takes (default: projects/<slug>/audio/voice_raw, else audio/voice_raw)')
    ap.add_argument('--act', help='timings.json with acts: only the narrator slots of this act')
    ap.add_argument('--pad', type=float, default=0.08, help=f'clean pad kept before / after the speech, s (never under {MIN_PAD})')
    ap.add_argument('--max-pause', type=float, default=0.40, help=f'longest pause kept inside a take, s (0 = keep all; never under {MIN_BREATH})')
    ap.add_argument('--slot-air', type=float, default=0.4, help='air added to a clip when suggesting a new slot "dur", s')
    g = ap.add_argument_group('mix (--mix)')
    g.add_argument('--mix', action='store_true', help='mix the clean clips onto a video / bed and write the final + .srt')
    g.add_argument('--reclean', action='store_true', help='run the cleaning stage again before mixing')
    g.add_argument('--video', help='the render (its own audio = music / sfx bed; video stream is copied)')
    g.add_argument('--bed', action='append', help='extra bed file (music, sfx stem); repeatable')
    g.add_argument('--bed-gain', type=float, default=0.0, help='gain for every --bed file, dB')
    g.add_argument('--voice-gain', type=float, default=0.0, help='gain for the narrator before the master, dB')
    g.add_argument('--duck', type=float, default=-9.0, help='bed level while the narrator speaks, dB (default -9)')
    g.add_argument('--sting', action='append', help='one-shot SFX laid on top AFTER the ducking: path[@seconds] (default @0); repeatable')
    g.add_argument('--sting-db', type=float, default=0.0, help="sting peak relative to the narrator's loudest peak, dB (default 0)")
    g.add_argument('--lufs', type=float, default=-14.0, help='integrated loudness target (default -14)')
    g.add_argument('--tp', type=float, default=-1.0, help='true peak ceiling, dBTP (default -1.0)')
    g.add_argument('--text', help='subtitle text, one line per clip (default projects/<slug>/lines.txt, else timings.json text)')
    g.add_argument('--sequential', action='store_true', help='ignore timings.json starts: clips back to back')
    g.add_argument('--lead', type=float, default=0.1, help='first clip start when placing back to back, s (house rule 0.1)')
    g.add_argument('--gap', type=float, default=0.08, help='gap between clips placed back to back, s (house rule >= 0.08)')
    g.add_argument('--tail', type=float, default=0.2, help='audio-only mix: tail after the last clip, s')
    g.add_argument('--out', help='output file (default <video>_mix.mp4, or projects/<slug>/audio/final_mix.wav)')
    a = ap.parse_args(argv)
    a.gap = max(MIN_BREATH, a.gap)
    if a.mix: return stage_mix(a)
    return stage_clean(a)

if __name__ == '__main__':
    main()
