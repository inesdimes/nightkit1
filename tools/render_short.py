"""Render a no-voice Short built on examples/sh_common.py: parallel parts + audio, concat, two-pass loudnorm (-14 LUFS / -1 dBTP,
re-measured after the AAC encode), then scripts/qa_check.py --mode short and the thumbnail.
    python tools/render_short.py examples/prison_start.py --slug prison_start [--prefix ps] [--parts 7] [--no-thumb]
Output: ../renders/<slug>/<slug>_no_voice.mp4 or --name (+ _qa.json, _qa_sheet.png, thumbnail.png); the silent picture stays in out/<prefix>_video.mp4
and the music + sfx bed in out/<prefix>.wav (FINAL with a narrator: scripts/voice_pipeline.py --mix --video out/<prefix>_video.mp4 --bed out/<prefix>.wav)"""
import os, sys, json, subprocess, argparse, importlib.util, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
def run(cmd, **kw): return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
def ebur(path):
    r = run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    tail = r.stderr[r.stderr.rfind('Summary:'):]; I = TP = None
    for ln in tail.splitlines():
        ln = ln.strip()
        if ln.startswith('I:'): I = float(ln.split()[1])
        if ln.startswith('Peak:'): TP = float(ln.split()[1])
    return I, TP
def mux(video, wav, out, lufs=-14.0, tp=-1.0, dur=None):
    tgt = tp
    for attempt in range(3):
        m = run(['ffmpeg', '-nostdin', '-hide_banner', '-i', wav, '-af', f'loudnorm=I={lufs}:TP={tgt}:LRA=11:print_format=json', '-f', 'null', '-'])
        js = json.loads(m.stderr[m.stderr.rfind('{'):m.stderr.rfind('}') + 1])
        af = (f'loudnorm=I={lufs}:TP={tgt}:LRA=11:measured_I={js["input_i"]}:measured_TP={js["input_tp"]}:measured_LRA={js["input_lra"]}:'
              f'measured_thresh={js["input_thresh"]}:offset={js["target_offset"]}:linear=true,aresample=48000')
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-af', af,
               '-c:a', 'aac', '-b:a', '192k', '-ar', '48000'] + (['-t', f'{dur:.3f}'] if dur else ['-shortest']) + ['-movflags', '+faststart', out]
        r = run(cmd)
        if r.returncode: sys.exit('mux failed: ' + r.stderr[-600:])
        I, TP = ebur(out)
        if TP is not None and TP <= tp + 0.05 or attempt == 2: break
        tgt = round(tgt - (TP - tp) - 0.1, 2)
    return I, TP
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--slug', required=True); ap.add_argument('--prefix')
    ap.add_argument('--name', help='output file name without .mp4 (default <slug>_no_voice)')
    ap.add_argument('--parts', type=int, default=7); ap.add_argument('--no-thumb', action='store_true'); ap.add_argument('--reuse', action='store_true',
                    help='skip rendering, only concat + mux + QA (parts already in out/)')
    a = ap.parse_args(); prefix = a.prefix or a.slug
    sys.path.insert(0, os.path.dirname(os.path.abspath(a.script))); sys.path.insert(0, ROOT)
    spec = importlib.util.spec_from_file_location('m', a.script); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); N = m.N
    rd = os.path.abspath(os.path.join(ROOT, '..', 'renders', a.slug)); os.makedirs(rd, exist_ok=True); OUT = os.path.join(ROOT, 'out')
    step = -(-N // a.parts); bounds = [(i, min(N, i + step)) for i in range(0, N, step)]; t0 = time.time()
    if not a.reuse:
        procs = [subprocess.Popen([sys.executable, a.script], env=dict(os.environ, PART=f'{lo}:{hi}'), cwd=ROOT) for lo, hi in bounds]
        procs.append(subprocess.Popen([sys.executable, a.script], env=dict(os.environ, PART='audio'), cwd=ROOT))
        if not a.no_thumb: procs.append(subprocess.Popen([sys.executable, a.script], env=dict(os.environ, PART='thumb'), cwd=ROOT))
        for p in procs:
            if p.wait(): sys.exit('a part failed')
    print(f'rendered {N} frames in {time.time() - t0:.0f} s')
    lst = os.path.join(OUT, f'{prefix}_list.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.join(OUT, f'{prefix}_{lo:05d}.mp4').replace(chr(92), '/')}'\n" for lo, _ in bounds))
    video = os.path.join(OUT, f'{prefix}_video.mp4')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video], check=True)
    out = os.path.join(rd, f'{a.name or a.slug + "_no_voice"}.mp4')
    I, TP = mux(video, os.path.join(OUT, f'{prefix}.wav'), out, dur=N / 24.0)
    print(f'wrote {out}  {I} LUFS  TP {TP} dBTP')
    r = run([sys.executable, os.path.join(ROOT, 'scripts', 'qa_check.py'), out, '--mode', 'short']); print(r.stdout[-2500:])
    return out
if __name__ == '__main__': main()
