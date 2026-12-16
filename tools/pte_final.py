"""punch_true_ending: render + master + deliver (Insert Disc 2, 16 Dec 2026).
  python tools/pte_final.py                 # music stem, video parts (8 in parallel), film mix, two-pass -14 LUFS master, FINAL mp4, report
  python tools/pte_final.py --skip-video    # re-master the audio onto the existing video (out/pte_video.mp4)
Output: ../renders/punch_true_ending/punch_true_ending_16x9_FINAL_v2.mp4 (+ _report.json, music stem copy)."""
import os, sys, json, re, shutil, subprocess, argparse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
ap = argparse.ArgumentParser(); ap.add_argument('--skip-video', action='store_true'); ap.add_argument('--parts', type=int, default=8); a = ap.parse_args()
OUT = os.path.join(ROOT, 'out'); REN = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'punch_true_ending')); os.makedirs(REN, exist_ok=True)
FINAL = os.path.join(REN, 'punch_true_ending_16x9_FINAL_v2.mp4'); PY = sys.executable   # v2 (16 Dec): clean audio; v1 kept
def run(cmd, **kw): print('>', ' '.join(cmd)[:160]); return subprocess.run(cmd, check=True, **kw)
run([PY, os.path.join(ROOT, 'audio', 'home_sweet_home_ps1.py'), os.path.join(OUT, 'pte_music.wav')])
if not a.skip_video:
    run([PY, os.path.join(ROOT, 'tools', 'render_parts.py'), os.path.join(ROOT, 'examples', 'punch_true_ending.py'), '--prefix', 'pte', '--audio', 'pte.wav',
         '--out', os.path.join(OUT, 'pte_draft_mux.mp4'), '--parts', str(a.parts)], cwd=ROOT)
else:
    run([PY, os.path.join(ROOT, 'examples', 'pte_audio.py')], cwd=ROOT)
mix = os.path.join(OUT, 'pte.wav'); master = os.path.join(OUT, 'pte_master.wav')
# two-pass loudnorm: measure, then apply linearly (-14 LUFS integrated, -1.5 dBTP)
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', mix, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
js = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
flt = (f"loudnorm=I=-14:TP=-1.5:LRA=20:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
       f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true:print_format=summary")
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mix, '-af', flt + ',alimiter=limit=0.82:level=false', '-ar', '48000', '-c:a', 'pcm_s24le', master])
run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(OUT, 'pte_video.mp4'), '-i', master, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
     '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', FINAL])
shutil.copy(os.path.join(OUT, 'pte_music.wav'), os.path.join(REN, 'home_sweet_home_ps1_stem.wav'))
# report
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels',
                                '-show_entries', 'format=duration', '-of', 'json', FINAL], capture_output=True, text=True).stdout)
eb = subprocess.run(['ffmpeg', '-nostdin', '-i', FINAL, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', eb); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', eb); LRA = re.findall(r'LRA:\s+(-?[\d.]+) LU', eb)
import soundfile as sf, numpy as np
gain_db = -14.0 - float(js['input_i'])                                     # the linear loudnorm gain applied to out/pte.wav
w, _ = sf.read(os.path.join(OUT, 'pte_wind.wav')); act = np.abs(w) > 1e-6
wind_dbfs = 20 * np.log10(np.sqrt(np.mean(w[act] ** 2)) + 1e-12) + gain_db if act.any() else None
rep = dict(wind_dbfs=wind_dbfs, master_gain_db=gain_db, file=FINAL, probe=pr, lufs=float(I[-1]) if I else None, true_peak_dbfs=float(TP[-1]) if TP else None, lra=float(LRA[-1]) if LRA else None, loudnorm_pass1=js)
json.dump(rep, open(FINAL.replace('.mp4', '_report.json'), 'w'), indent=1)
print('wind (breeze) level in the master, while up:', round(wind_dbfs, 1) if wind_dbfs else None, 'dBFS')
print(json.dumps(dict(duration=pr['format']['duration'], streams=pr['streams'], lufs=rep['lufs'], tp=rep['true_peak_dbfs'], lra=rep['lra']), indent=1))
