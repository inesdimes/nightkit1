"""QA CHECK - automatic pre-QA of a rendered .mp4 (Insert Disc 2, 10 Dec 2026). Run it after every render, before Enes sees it.

  python scripts/qa_check.py <video.mp4> --mode short      # 9:16 Shorts: 1080x1920 @ 24 fps, 28-35 s (37 s hard limit)
  python scripts/qa_check.py <video.mp4> --mode long       # 16:9 long-form: 1920x1080 @ 24 fps

Checks (PASS / WARN / FAIL), printed as a table and written to <video>_qa.json:
  resolution + fps            exact match for the mode
  duration                    short: 28-35 s PASS, 35-37 s or < 28 s WARN, > 37 s FAIL;  long: reported
  audio stream                present
  loudness                    ffmpeg ebur128: integrated -14 LUFS (+-1 PASS, +-2 WARN), true peak <= -1.0 dBTP
  dead end silence            how long the audio is silent (< -50 dBFS) at the very end; the last 0.25 s must not be dead
                              (house rule: dead end <= 0.2 s, the loop line runs into frame 0)
  short only - frame 0        motion between 0.0 s and 0.5 s (mean pixel change) and title text on frame 0 (bright pixels with a
                              dark outline next to them = the pixel-font look); neither = a static / empty opening -> FAIL
  short only - bottom UI zone in the last 5 s: bright high-contrast text / HUD inside the bottom 15 % (covered by the YT / IG
                              buttons and caption) -> WARN with the times
Contact sheet: 16 evenly spaced frames, each stamped MM:SS, in a 4x4 grid -> <video>_qa_sheet.png (next to the video, or --out-dir).
Exit code 1 when any check FAILs (so a render script can stop on it). Claude still looks at the sheet: this is a pre-filter, not the QA."""
import os, sys, re, json, math, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw

try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); sys.path.insert(0, REPO)
from nightkit import font

MODES = {'short': dict(size=(1080, 1920), fps=24.0), 'long': dict(size=(1920, 1080), fps=24.0)}
AW = 540                                   # analysis frames are scaled to this width (aspect kept)

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
def probe(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate',
             '-of', 'json', path])
    if r.returncode: raise SystemExit(f'ffprobe could not read {path}: {r.stderr[-400:]}')
    return json.loads(r.stdout)
def frame(path, t, w, h):
    """one RGB frame at t seconds, scaled to w x h"""
    p = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{max(0.0, t):.3f}', '-i', path, '-frames:v', '1',
                        '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    if p.returncode or len(p.stdout) < w * h * 3: return None
    return np.frombuffer(p.stdout[:w * h * 3], np.uint8).reshape(h, w, 3)
def audio_mono(path, start=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error']
    if start is not None: cmd += ['-ss', f'{max(0.0, start):.3f}']
    cmd += ['-i', path, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-']
    p = subprocess.run(cmd, capture_output=True); return np.frombuffer(p.stdout, np.float32)
def ebur128(path):
    r = run(['ffmpeg', '-nostdin', '-hide_banner', '-i', path, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    tail = r.stderr[r.stderr.rfind('Summary:'):]
    I = re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', tail); P = re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', tail)
    f = lambda m: float(m.group(1)) if m and m.group(1) != '-inf' else -math.inf
    return f(I), f(P)
def text_mask(rgb, yellow=False):
    """pixels that look like on-screen text: bright (luma > 180) with a dark pixel (luma < 70) within 3 px - the pixel font's
    black outline / drop shadow. Smooth bright 3D surfaces (a lit wall, the moon) have no dark rim and do not count.
    Calibrated 10 Dec 2026 on Potion Hoarder v3 at 540 px wide: title on frame 0 = 3.8 % of the top quarter (HUD only 0.6 %);
    a busy bottom (lava, glowing potion pile) = 0.3-0.4 % of the bottom 15 %.
    yellow=True (frame-0 title only, 11 Dec 2026): the house highlight yellow (255, 210, 60) drops under luma 180 after the VHS pass, so a
    big white + yellow hook text measured 1.9 %; saturated yellow pixels count as bright too (escort FINAL 4.1 %, PH v3 5.0 %, old titles 3.1-6.9 %)."""
    f = rgb.astype(np.float32); L = f @ np.array([0.299, 0.587, 0.114], np.float32)
    bright = L > 180
    if yellow: bright |= (f[..., 0] > 190) & (f[..., 1] > 140) & (f[..., 2] < 120) & (f[..., 0] - f[..., 2] > 110)
    dark = L < 70; near = np.zeros_like(dark)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            near |= np.roll(np.roll(dark, dy, 0), dx, 1)
    return bright & near
def fps_of(st):
    for k in ('r_frame_rate', 'avg_frame_rate'):
        try:
            a, b = st[k].split('/'); return float(a) / float(b)
        except (KeyError, ValueError, ZeroDivisionError): pass
    return 0.0
def mmss(t): t = int(t); return f'{t // 60:02d}:{t % 60:02d}'

def contact_sheet(path, dur, vw, vh, out):
    tw = 270 if vh > vw else 480; th = int(round(tw * vh / vw / 2)) * 2; pad = 6; head = 40
    sheet = Image.new('RGB', (4 * tw + 5 * pad, 4 * th + 5 * pad + head), (16, 16, 20)); d = ImageDraw.Draw(sheet)
    font.text(d, os.path.basename(path)[:60].upper().replace('[', '(').replace(']', ')').replace('~', '-').replace('&', '+'),
              pad, 12, (255, 210, 60), 2, (0, 0, 0)) if _fontable(os.path.basename(path)) else d.text((pad, 12), os.path.basename(path), fill=(255, 210, 60))
    for i in range(16):
        t = (i + 0.5) * dur / 16; im = frame(path, t, tw, th)
        tile = Image.fromarray(im) if im is not None else Image.new('RGB', (tw, th), (60, 0, 0))
        td = ImageDraw.Draw(tile); s = mmss(t); sc = 3; y = th - 7 * sc - 12          # bottom-left: keeps the title / HUD visible
        td.rectangle([4, y - 4, 4 + font.width(s, sc) + 8, y + 7 * sc + 4], fill=(0, 0, 0))
        font.text(td, s, 8, y, (255, 255, 255), sc, None)
        x = pad + (i % 4) * (tw + pad); y = head + pad + (i // 4) * (th + pad); sheet.paste(tile, (x, y))
    sheet.save(out); return out
def _fontable(s):
    try: font.check(s.upper().replace('[', '(').replace(']', ')').replace('~', '-').replace('&', '+')); return True
    except ValueError: return False

def check(path, mode, out_dir=None, lufs=-14.0):
    R = []; add = lambda name, st, val, note='': R.append(dict(check=name, status=st, value=val, note=note))
    info = probe(path); fmt = info.get('format', {}); streams = info.get('streams', [])
    vs = [s for s in streams if s.get('codec_type') == 'video']; aus = [s for s in streams if s.get('codec_type') == 'audio']
    if not vs: raise SystemExit('no video stream')
    v = vs[0]; vw, vh = int(v['width']), int(v['height']); fps = fps_of(v); dur = float(fmt.get('duration', 0))
    M = MODES[mode]
    add('resolution', 'PASS' if (vw, vh) == M['size'] else 'FAIL', f'{vw}x{vh}', f'{mode} needs {M["size"][0]}x{M["size"][1]}')
    add('fps', 'PASS' if abs(fps - M['fps']) < 0.01 else 'FAIL', round(fps, 3), f'needs {M["fps"]:g}')
    if mode == 'short':
        st = 'FAIL' if dur > 37.0 else ('PASS' if 28.0 <= dur <= 35.0 else 'WARN')
        add('duration', st, round(dur, 2), 'target 28-35 s, > 37 s not approved')
    else: add('duration', 'PASS', round(dur, 2), f'{mmss(dur)}')
    # ---- audio
    if not aus:
        add('audio stream', 'FAIL', 'none', 'no audio track')
    else:
        add('audio stream', 'PASS', aus[0].get('codec_name', '?'))
        I, TP = ebur128(path)
        dI = abs(I - lufs) if I != -math.inf else 99
        add('loudness', 'PASS' if dI <= 1.0 else ('WARN' if dI <= 2.0 else 'FAIL'), f'{I:.1f} LUFS', f'target {lufs:g} LUFS')
        add('true peak', 'PASS' if TP <= -0.9 else ('WARN' if TP <= 0.0 else 'FAIL'), f'{TP:.1f} dBTP', 'limit -1.0 dBTP')
        y = audio_mono(path, start=max(0.0, dur - 4.0)); fr = 480
        if len(y) >= fr:
            n = len(y) // fr; db = 20 * np.log10(np.sqrt((y[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
            loud = np.where(db > -50)[0]; trail = (n - 1 - loud[-1]) * 0.01 if len(loud) else n * 0.01
            last = db[-25:]; dead = bool((last < -50).all())
            st = 'PASS' if (trail <= 0.2 and not dead) else ('FAIL' if mode == 'short' else 'WARN')
            add('dead end silence', st, f'{trail:.2f} s', 'silent tail (< -50 dBFS); last 0.25 s ' + ('DEAD' if dead else 'has sound') + ', rule <= 0.2 s')
    # ---- picture checks (short)
    ah = int(round(AW * vh / vw))
    if mode == 'short':
        f0 = frame(path, 0.0, AW, ah); f5 = frame(path, 0.5, AW, ah)
        if f0 is None or f5 is None: add('frame 0', 'FAIL', 'n/a', 'could not read frames 0.0 / 0.5 s')
        else:
            motion = float(np.abs(f0.astype(np.float32) - f5.astype(np.float32)).mean())
            txt = float(text_mask(f0, yellow=True)[:ah // 4].mean() * 100)
            moving, titled = motion >= 1.5, txt >= 2.0
            st = 'PASS' if (moving and titled) else ('WARN' if (moving or titled) else 'FAIL')
            add('frame 0 motion', 'PASS' if moving else 'WARN', f'{motion:.1f}', 'mean pixel change 0.0 -> 0.5 s (>= 1.5)')
            add('frame 0 title text', 'PASS' if titled else 'WARN', f'{txt:.2f} %', 'outlined bright pixels in the top quarter of frame 0 (>= 2 %)')
            add('frame 0 opening', st, 'moving + text' if st == 'PASS' else ('one of the two' if st == 'WARN' else 'static + no text'),
                'rule: 0.0 s starts moving, title on screen 0-2 s')
        hits = []; y0 = int(ah * 0.85)
        for k in range(11):
            t = max(0.0, dur - 5.0) + k * 0.5
            if t >= dur - 0.02: t = dur - 0.05
            fr_ = frame(path, t, AW, ah)
            if fr_ is None: continue
            z = text_mask(fr_)[y0:]; pct = float(z.mean() * 100)
            if pct >= 1.0: hits.append((round(t, 1), round(pct, 2)))
        add('bottom 15% UI zone (last 5 s)', 'WARN' if hits else 'PASS',
            ', '.join(f'{t}s:{p}%' for t, p in hits) if hits else 'clean', 'bright outlined text / HUD under the YT / IG buttons')
    # ---- contact sheet
    base = os.path.splitext(os.path.basename(path))[0]; od = out_dir or os.path.dirname(os.path.abspath(path))
    os.makedirs(od, exist_ok=True)
    sheet = contact_sheet(path, dur, vw, vh, os.path.join(od, base + '_qa_sheet.png'))
    worst = 'FAIL' if any(r['status'] == 'FAIL' for r in R) else ('WARN' if any(r['status'] == 'WARN' for r in R) else 'PASS')
    rep = dict(video=os.path.abspath(path), mode=mode, result=worst, checks=R, sheet=sheet)
    json.dump(rep, open(os.path.join(od, base + '_qa.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return rep

def main(argv=None):
    ap = argparse.ArgumentParser(prog='qa_check.py', description='Automatic pre-QA of a rendered mp4: format, length, loudness, '
                                 'dead end, frame-0 opening, bottom UI zone, + a 4x4 MM:SS contact sheet.')
    ap.add_argument('video'); ap.add_argument('--mode', choices=('short', 'long'), required=True)
    ap.add_argument('--out-dir', help='where the _qa.json and _qa_sheet.png go (default: next to the video)')
    ap.add_argument('--lufs', type=float, default=-14.0, help='loudness target (default -14; sleep / ambient long-form: -18)')
    a = ap.parse_args(argv)
    if not os.path.isfile(a.video): raise SystemExit(f'no such file: {a.video}')
    rep = check(a.video, a.mode, a.out_dir, a.lufs)
    col = {'PASS': '\x1b[32m', 'WARN': '\x1b[33m', 'FAIL': '\x1b[31m'}; rs = '\x1b[0m' if sys.stdout.isatty() else ''
    if not sys.stdout.isatty(): col = {k: '' for k in col}
    print(f'\nQA {os.path.basename(a.video)}  [{a.mode}]')
    for r in rep['checks']:
        print(f'  {col[r["status"]]}{r["status"]:<4}{rs}  {r["check"]:<30} {str(r["value"]):<22} {r["note"]}')
    print(f'\n  RESULT {col[rep["result"]]}{rep["result"]}{rs}\n  sheet  {rep["sheet"]}\n  json   {os.path.splitext(rep["sheet"])[0][:-9]}_qa.json')
    sys.exit(1 if rep['result'] == 'FAIL' else 0)

if __name__ == '__main__':
    main()
