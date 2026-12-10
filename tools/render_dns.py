"""Render Dungeon Night Shift (16:9 long-form): every act in parallel parts, then the no-voice preview + an ffprobe report.
  python tools/render_dns.py                    # all 5 acts + preview + report
  python tools/render_dns.py --acts 0,3         # only these acts (then the preview is rebuilt from what is on disk)
  python tools/render_dns.py --preview-only     # just concat + report
Outputs: ../renders/dungeon_night_shift/act0_cold_open.mp4 .. act4_new_game.mp4, preview_full_no_voice.mp4, report.json
Audio: each act is mastered to -16 LUFS / -1.5 dBTP (no narrator yet; Stage 3 remixes the stems out/dns<k>_<stem>.wav with the voice)."""
import os, sys, json, subprocess, argparse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
import dns_common as C
ap = argparse.ArgumentParser(); ap.add_argument('--acts', default='0,1,2,3,4'); ap.add_argument('--parts', type=int, default=8); ap.add_argument('--preview-only', action='store_true'); ap.add_argument('--alt', default='', help='acts written to / previewed from <name>_soft.mp4 (approved originals untouched)')
a = ap.parse_args()
os.makedirs(C.RENDERS, exist_ok=True)
TIM = C.load_timings()
ALT = [int(x) for x in a.alt.split(',') if x.strip()]
FILES = [TIM[k]['file'].replace('.mp4', '_soft.mp4') if i in ALT else TIM[k]['file'] for i, k in enumerate(C.ACTS)]
def render_act(i):
    out = os.path.join(C.RENDERS, FILES[i]); script = os.path.join(ROOT, 'examples', f'dns_act{i}.py')
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'render_parts.py'), script, '--prefix', f'dns{i}', '--audio', f'dns{i}.wav', '--out', out + '.tmp.mp4',
                        '--parts', str(a.parts)], cwd=ROOT)
    if r.returncode: sys.exit(f'act {i} failed')
    # render_parts masters at -14 LUFS; re-master the no-voice preview at -16 LUFS (two-pass not needed for a draft) and keep the video stream
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', out + '.tmp.mp4', '-i', os.path.join(ROOT, 'out', f'dns{i}.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], check=True)
    os.remove(out + '.tmp.mp4'); print('act', i, '->', out)
def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels',
                        '-show_entries', 'format=duration', '-of', 'json', p], capture_output=True, text=True)
    return json.loads(r.stdout)
def decode_ok(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'null', '-'], capture_output=True, text=True); return r.stderr.strip() == '', r.stderr.strip()[:300]
def loud(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True); s = r.stderr
    import re
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', s); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', s)
    return (float(I[-1]) if I else None), (float(P[-1]) if P else None)
if not a.preview_only:
    for i in [int(x) for x in a.acts.split(',')]: render_act(i)
lst = os.path.join(ROOT, 'out', 'dns_preview_list.txt')
open(lst, 'w').write(''.join(f"file '{os.path.join(C.RENDERS, f).replace(chr(92), '/')}'\n" for f in FILES))
prev = os.path.join(C.RENDERS, 'preview_full_no_voice.mp4')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', prev], check=True)
rep = []
for k, f in zip(C.ACTS + ['preview'], FILES + ['preview_full_no_voice.mp4']):
    p = os.path.join(C.RENDERS, f); pr = probe(p); v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]; au = [s for s in pr['streams'] if s['codec_type'] == 'audio']
    exp = TIM[k]['duration'] if k in TIM else sum(TIM[x]['duration'] for x in C.ACTS)
    ok, err = decode_ok(p); I, P = loud(p)
    rep.append(dict(name=k, file=p, width=v['width'], height=v['height'], fps=v['r_frame_rate'], frames=int(v.get('nb_frames', 0)), duration=round(float(pr['format']['duration']), 3),
                    expected=exp, audio=(au[0]['codec_name'] + ' ' + au[0]['sample_rate'] + ' Hz ' + str(au[0]['channels']) + 'ch') if au else None, decode_clean=ok, decode_err=err, lufs=I, peak_dbfs=P,
                    pass_=bool(v['width'] == 1920 and v['height'] == 1080 and v['r_frame_rate'] == '24/1' and au and ok and abs(float(pr['format']['duration']) - exp) < 0.15)))
json.dump(rep, open(os.path.join(C.RENDERS, 'report.json'), 'w'), indent=1)
for r in rep: print(f"{r['name']:16s} {r['width']}x{r['height']} {r['fps']} {r['duration']:7.2f}s (exp {r['expected']:.2f}) frames {r['frames']} audio {r['audio']} LUFS {r['lufs']} peak {r['peak_dbfs']} decode {'OK' if r['decode_clean'] else 'ERR'} -> {'PASS' if r['pass_'] else 'FAIL'}")
