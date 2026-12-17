"""ps1_rainy_town_walk_1h: pre-check, render, assemble, deliver (Insert Disc 2, 16 Dec 2026).

  python tools/rtw_final.py test            # 15 s test clip 00:00-00:15 (look B + the brief's 320x180 look for comparison) + 10 s tavern audio check
  python tools/rtw_final.py all             # audio (background) + 6 passes in parallel chunks + 1.5 s crossfades + mux -> FINAL
  python tools/rtw_final.py assemble        # only the crossfade / upscale / encode / mux step (pass files already rendered)
  python tools/rtw_final.py pass 3          # re-render one 10-minute pass (then: assemble)
Low-res lossless pass files live in out/rtw/ (libx264rgb qp 0); FINAL: ../renders/ps1_rainy_town_walk_1h/ps1_rainy_town_walk_1h_FINAL.mp4
(1920x1080, 24 fps, H.264 CRF 18, yuv420p, AAC 48 kHz stereo). Each pass file covers its 10 minutes plus 0.75 s handles on each side;
all parameters are functions of global time, so the 1.5 s xfades join identical frames."""
import os, sys, json, re, time, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); PY = sys.executable
EP = os.path.join(ROOT, 'examples', 'ps1_rainy_town_walk_1h.py'); AU = os.path.join(ROOT, 'audio', 'rainy_town_ambience_1h.py')
SLUG = 'ps1_rainy_town_walk_1h'; OUT = os.path.join(ROOT, 'out', 'rtw'); os.makedirs(OUT, exist_ok=True)
REN = os.path.abspath(os.path.join(ROOT, '..', 'renders', SLUG)); os.makedirs(REN, exist_ok=True)
FINAL = os.path.join(REN, f'{SLUG}_FINAL.mp4'); AUDIO = os.path.join(OUT, 'rtw_ambience_1h.wav')
NPASS, PLEN, HANDLE, XF, FPS = 6, 600.0, 0.75, 1.5, 24
WORKERS = int(os.environ.get('RTW_WORKERS', '7')); CHUNK = float(os.environ.get('RTW_CHUNK', '150'))
LOOK = os.environ.get('RTW_LOOK', 'soft')
def run(cmd, **kw): print('>', ' '.join(str(c) for c in cmd)[:200], flush=True); return subprocess.run(cmd, check=True, **kw)
def upscale_vf(look):
    return 'scale=iw*2:ih*2:flags=neighbor,scale=1920:1080:flags=bilinear' if look == 'soft' else 'scale=1920:1080:flags=neighbor'

def pass_range(k):
    return max(0.0, k * PLEN - HANDLE), min(NPASS * PLEN, (k + 1) * PLEN + HANDLE)

def seg_jobs(passes):
    jobs = []
    for k in passes:
        a, b = pass_range(k); t = a; i = 0
        while t < b - 1e-6:
            e = min(b, t + CHUNK); jobs.append((k, i, t, e, os.path.join(OUT, f'p{k}_{i:02d}.mkv'))); t = e; i += 1
    return jobs

def render_passes(passes):
    jobs = seg_jobs(passes); t0 = time.time()
    def one(j):
        k, i, a, b, out = j
        if os.path.exists(out) and os.path.getsize(out) > 1000 and os.path.exists(out + '.ok'): return out
        log = open(out + '.log', 'w')
        subprocess.run([PY, EP, 'seg', f'{a:.4f}', f'{b:.4f}', out], cwd=ROOT, check=True, stdout=log, stderr=subprocess.STDOUT)
        open(out + '.ok', 'w').write('ok'); print(f'  chunk p{k}_{i:02d} done ({time.time() - t0:.0f} s)', flush=True); return out
    with ThreadPoolExecutor(WORKERS) as ex: list(ex.map(one, jobs))
    for k in passes:
        parts = [j[4] for j in jobs if j[0] == k]; lst = os.path.join(OUT, f'p{k}_list.txt')
        open(lst, 'w').write(''.join(f"file '{p.replace(chr(92), '/')}'\n" for p in parts))
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', os.path.join(OUT, f'pass{k}.mkv')])
    print('passes rendered in', round(time.time() - t0), 's')

def assemble():
    ins = []; fc = []
    for k in range(NPASS): ins += ['-i', os.path.join(OUT, f'pass{k}.mkv')]
    prev = '[0:v]'
    for k in range(1, NPASS):
        off = k * PLEN - HANDLE; lab = f'[x{k}]'
        fc.append(f'{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab}'); prev = lab
    fc.append(f'{prev}{upscale_vf(LOOK)},format=yuv420p[v]')
    video = os.path.join(OUT, 'rtw_video_1080p.mp4')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-stats', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-r', str(FPS),
         '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', video])
    mux()

def mux():
    # this ffmpeg build has no soxr: built-in swr with a long filter (high quality 44.1 -> 48 kHz)
    video = os.path.join(OUT, 'rtw_video_1080p.mp4')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', video, '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-af', 'aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
         '-shortest', '-movflags', '+faststart', FINAL])
    report()

def report():
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,pix_fmt',
                                    '-show_entries', 'format=duration,size', '-of', 'json', FINAL], capture_output=True, text=True).stdout)
    eb = subprocess.run(['ffmpeg', '-nostdin', '-i', FINAL, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', eb); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', eb); LRA = re.findall(r'LRA:\s+(-?[\d.]+) LU', eb)
    rep = dict(file=FINAL, probe=pr, lufs=float(I[-1]) if I else None, true_peak_dbfs=float(TP[-1]) if TP else None, lra=float(LRA[-1]) if LRA else None)
    au = AUDIO.replace('.wav', '_report.json')
    if os.path.exists(au): rep['audio_master'] = json.load(open(au))
    json.dump(rep, open(FINAL.replace('.mp4', '_report.json'), 'w'), indent=1)
    print(json.dumps(dict(duration=pr['format']['duration'], size_mb=round(int(pr['format']['size']) / 1e6), streams=pr['streams'], lufs=rep['lufs'], tp=rep['true_peak_dbfs']), indent=1))

def test():
    """brief self-check: 15 s clip 00:00-00:15 in look B (the delivery look) and in the brief's 320x180 nearest look, + the tavern audio check"""
    au = os.path.join(OUT, 'rtw_audio_check_tavern.wav')
    pa = subprocess.Popen([PY, AU, au, '--check', 'tavern'], cwd=ROOT)
    a15 = os.path.join(OUT, 'rtw_audio_00-15.wav')
    pb = subprocess.Popen([PY, AU, a15, '--dur', '15', '--t0', '0'], cwd=ROOT)
    for look in ('soft', 'ps1'):
        seg = os.path.join(OUT, f'test15_{look}.mkv')
        run([PY, EP, 'seg', '0', '15', seg], cwd=ROOT, env=dict(os.environ, RTW_LOOK=look))
    pa.wait(); pb.wait()
    for look in ('soft', 'ps1'):
        seg = os.path.join(OUT, f'test15_{look}.mkv'); out = os.path.join(REN, f'{SLUG}_TEST_00-15_{"lookB_480x270" if look == "soft" else "brief_320x180_nearest"}.mp4')
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', seg, '-i', a15, '-map', '0:v', '-map', '1:a', '-vf', upscale_vf(look) + ',format=yuv420p',
             '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-af', 'aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', out])
    shutil.copy(au, os.path.join(REN, f'{SLUG}_TEST_audio_tavern_10s.wav'))

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode == 'test': test()
    elif mode == 'pass': render_passes([int(x) for x in sys.argv[2].split(',')])
    elif mode == 'assemble': assemble()
    elif mode == 'mux': mux()
    elif mode == 'report': report()
    elif mode == 'audio': run([PY, AU, AUDIO], cwd=ROOT)
    elif mode == 'all':
        pa = subprocess.Popen([PY, AU, AUDIO], cwd=ROOT, stdout=open(os.path.join(OUT, 'audio.log'), 'w'), stderr=subprocess.STDOUT)
        render_passes(list(range(NPASS)))
        if pa.wait(): sys.exit('audio failed (see out/rtw/audio.log)')
        assemble()
