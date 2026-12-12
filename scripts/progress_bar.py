"""BOTTOM SCRUBBER RUNNER (12 Dec 2026, Enes; replaces the top XP rail of the same day) - no drawn bar: only the series knight
(blue cape, steel helmet, tiny sword) as a chibi 8-bit sprite with a thick black outline, running left -> right along the very bottom
edge of a 9:16 Short, so he looks like he runs on the YouTube Shorts / Reels player's own red progress line.

Layout (CLAUDE.md s.11): sprite drawn on the 180x320 base grid and blown up x6 nearest. Feet at y = 98.8 % (1897 px of 1920, ~23 px
above the bottom edge). x: the sprite's left edge is at 2.5 % at t = 0 and its right edge reaches 94 % at the end (linear, sub-pixel
smooth at full res). ~16 base px tall (96 px) incl. the 1 px outline. 4-frame run at 9 fps (1 px hop, waving cape, tiny sword).
Optional goal: --goal chest puts a treasure chest at the bottom right (right edge 94 %); the knight arrives 0.4 s before the end
and the chest opens with a 3-frame sparkle. Default --goal none (just the knight). Top hook / HUD layout is untouched.

In a render (full-res HxWx3 array, float 0..255 or uint8):
    import progress_bar as PB;  RUNNER = PB.Runner(DUR)            # or PB.Runner(DUR, goal='chest')
    arr = RUNNER.apply(arr, t)                                     # last step of frame_final(t)
On a finished video (picture re-encoded, audio copied):
    python scripts/progress_bar.py --input in.mp4 --output out.mp4 [--goal none|chest]
Check frames (0 / 50 / 98 %):  python scripts/progress_bar.py --preview out.mp4 --sheet sheet.png
Sprite sheet (art check):      python scripts/progress_bar.py --sprites sprites.png
"""
import os, json, argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw

BW = 180                          # base grid width of the Shorts (x6 -> 1080)
FEET_Y = 0.988                    # feet line (fraction of the height)
X_START, X_END = 0.025, 0.94      # left edge at t = 0 / right edge at the end
RUN_FPS = 9
ARRIVE = 0.4                      # with a goal: arrival this long before the end
FX_STEP = 0.1                     # chest pop frame length
OUTLINE = (0, 0, 0)

PAL = {
    'H': (204, 212, 224), 'h': (138, 146, 164), 'V': (28, 28, 40), 'b': (70, 140, 240), 'B': (40, 96, 210),
    'C': (44, 92, 200), 'c': (26, 54, 132), 'A': (170, 178, 194), 'a': (116, 124, 142), 'g': (150, 156, 168),
    'S': (240, 242, 250), 'G': (236, 190, 70), 'D': (64, 66, 80), 'd': (40, 42, 54), 'K': (16, 14, 24),
    'W': (156, 100, 54), 'w': (110, 68, 34), 'Y': (255, 222, 80), 'y': (255, 250, 200), 'E': (255, 255, 255),
}
# ---- chibi knight facing right, WITHOUT outline (added automatically): plume + big helmet + body; 2 capes; 4 leg states
UPPER = [
    "......bbB......",
    ".....HHHHH...S.",
    "....HHHHHHH..S.",
    "....HHHHVVV..S.",
    "....HHHHHHH..S.",
    "....hHHHHHh.GGG",
    ".....hhhhh...g.",
    "....AAAAAAAgg..",
    "....AAAAAAa....",
    "....aGGGGGa....",
    "....aAAAAAa....",
]
CAPE = [
    ["....", "....", "....", "....", "....", "....", "....", "...C", "..CC", ".CCc", "CCcc", ".Ccc"],
    ["....", "....", "....", "....", "....", "....", "...C", "..CC", ".CCc", "CCcc", ".ccc", "..cc"],
]
LEGS = [   # 3 rows under the body
    ["....DD..DD.....", "...DD....DD....", "..dd......dd..."],
    [".....DDdd......", ".....DDdd......", ".....dddd......"],
    ["....dd..DD.....", "...dd....DD....", "..dd......dd..."],
    [".....ddDD......", ".....ddDD......", ".....dddd......"],
]
CHEST = [
    ".WWWWWWWWWWWW.",
    "WWGWWWWWWWWGWW",
    "wwwwwwwwwwwwww",
    "KKKKKKGGKKKKKK",
    "WWWWWWYYWWWWWW",
    "WWwWWWWWWWWwWW",
    "WWWWWWWWWWWWWW",
    "WGWWWWWWWWWWGW",
    "wwwwwwwwwwwwww",
]
CHEST_OPEN = [     # lid lifted, gold glowing in the gap
    ".WWWWWWWWWWWW.",
    "WWGWWWWWWWWGWW",
    "KKKKKKKKKKKKKK",
    ".yYyYEYyYEYyY.",
    "YYYYYYYYYYYYYY",
    "WWWWWWYYWWWWWW",
    "WWwWWWWWWWWwWW",
    "WWWWWWWWWWWWWW",
    "WGWWWWWWWWWWGW",
    "wwwwwwwwwwwwww",
]
SPARK = [   # (dx, dy) from the chest's top centre, colour
    [(0, -3, 'y'), (-6, -1, 'Y'), (6, -1, 'Y')],
    [(0, -4, 'E'), (0, -5, 'y'), (-1, -4, 'y'), (1, -4, 'y'), (-7, -2, 'E'), (7, -2, 'E'), (-5, 2, 'Y'), (5, 2, 'Y')],
    [(-2, -5, 'y'), (2, -5, 'y'), (0, -7, 'E'), (-8, -3, 'y'), (8, -3, 'y'), (-9, 1, 'E'), (9, 1, 'E'), (-4, -4, 'Y'), (4, -4, 'Y')],
]

def grid(rows):
    h, w = len(rows), max(len(r) for r in rows); im = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': im[y, x, :3] = PAL[ch]; im[y, x, 3] = 255
    return im
def paste(dst, src, x, y):
    """alpha-over src (RGBA) onto dst (RGBA) at integer x, y (clipped)"""
    h, w = src.shape[:2]; H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); d = dst[y0:y1, x0:x1].astype(np.float32)
    a = s[..., 3:4] / 255.0; d[..., :3] = s[..., :3] * a + d[..., :3] * (1 - a); d[..., 3:4] = np.maximum(d[..., 3:4], s[..., 3:4])
    dst[y0:y1, x0:x1] = d.astype(np.uint8); return dst
def outlined(im):
    """1 px black outline (8-neighbour) around the silhouette; the result is 2 px wider and taller"""
    h, w = im.shape[:2]; out = np.zeros((h + 2, w + 2, 4), np.uint8); m = im[..., 3] > 0; ring = np.zeros((h + 2, w + 2), bool)
    for dy in (0, 1, 2):
        for dx in (0, 1, 2): ring[dy:dy + h, dx:dx + w] |= m
    out[ring, :3] = OUTLINE; out[ring, 3] = 255; paste(out, im, 1, 1); return out
def knight_frame(i):
    """run frame i (0..3): inner 15 x 15 (1 spare row on top for the hop) -> outlined 17 x 17"""
    im = np.zeros((15, 15, 4), np.uint8); y0 = 1 - (i % 2)                     # frames 1 / 3 hop 1 px up
    paste(im, grid(CAPE[(i // 2) % 2]), 0, y0); paste(im, grid(UPPER), 0, y0); paste(im, grid(LEGS[i]), 0, y0 + 11)
    return outlined(im)
KNIGHT = [knight_frame(i) for i in range(4)]
def up(im, s): return np.repeat(np.repeat(im, s, 0), s, 1)
def _trim_bottom(im):
    """empty rows under the lowest opaque pixel"""
    rows = np.where(im[..., 3].max(1) > 0)[0]; return im.shape[0] - 1 - rows[-1]

class Runner:
    """dur = video length (s); goal = 'none' | 'chest'; fw, fh = output frame size (9:16)"""
    def __init__(self, dur, goal='none', fw=1080, fh=1920):
        if goal not in ('none', 'chest'): raise SystemExit("goal must be 'none' or 'chest'")
        self.dur, self.goal, self.fw, self.fh = float(dur), goal, fw, fh
        self.s = s = max(1, fw // BW)
        self._k = [up(k, s) for k in KNIGHT]; self.kw = self._k[0].shape[1]
        self.feet = int(round(fh * FEET_Y))                                     # full-res row just below the feet
        self.kbot = [_trim_bottom(k) for k in self._k]
        self.x_end = int(round(fw * X_END))
        if goal == 'chest':
            self._c = up(outlined(grid(CHEST)), s); self._co = up(outlined(grid(CHEST_OPEN)), s)
            self.cx = self.x_end - self._c.shape[1]; self.kx1 = self.cx - self.kw + 2 * s   # his sword tip just touches the chest
        else:
            self.kx1 = self.x_end - self.kw
        self.kx0 = int(round(fw * X_START))
        self.band0 = max(0, self.feet - max(k.shape[0] for k in self._k) - 12 * s); self.band1 = fh
        self._cache = {}
    def progress(self, t):
        end = self.dur - (ARRIVE if self.goal == 'chest' else 1.0 / 24)
        return min(1.0, max(0.0, t / max(0.01, end)))
    def fx_frame(self, t):
        if self.goal != 'chest': return -1
        dt = t - (self.dur - ARRIVE); return -1 if dt < 0 else min(2, int(dt / FX_STEP))
    def layer(self, t):
        """RGBA band (rows band0..fh) for time t"""
        s = self.s; fx = self.fx_frame(t); i = int(t * RUN_FPS) % 4
        kx = int(round(self.kx0 + (self.kx1 - self.kx0) * self.progress(t)))
        key = (kx, i, fx)
        if key in self._cache: return self._cache[key]
        L = np.zeros((self.band1 - self.band0, self.fw, 4), np.uint8)
        if self.goal == 'chest':
            c = self._co if fx >= 1 else self._c
            if fx == 0:                                                        # flash frame
                c = c.copy(); m = c[..., 3] > 0; c[m, :3] = (c[m, :3].astype(np.int32) * 0.5 + 127).astype(np.uint8)
            cy = self.feet - c.shape[0] - (s if fx == 1 else 0)               # 1 px hop on the pop
            paste(L, c, self.cx, cy - self.band0)
            if fx >= 0:
                tx = self.cx // s + c.shape[1] // s // 2; ty = cy // s; sp = np.zeros((s, s, 4), np.uint8)
                for dx, dy, ch in SPARK[fx]:
                    sp[..., :3] = PAL[ch]; sp[..., 3] = 255; paste(L, sp, (tx + dx) * s, (ty + dy) * s - self.band0)
        k = self._k[i]; ky = self.feet - (k.shape[0] - self.kbot[i])
        paste(L, k, kx, ky - self.band0)
        if len(self._cache) > 4000: self._cache.clear()
        self._cache[key] = L; return L
    def apply(self, arr, t):
        """composite onto a full-res HxWx3 frame (float 0..255 or uint8); returns the same dtype"""
        L = self.layer(t); a = L[..., 3:4].astype(np.float32) / 255.0
        out = arr.astype(np.float32, copy=True)
        out[self.band0:self.band1] = L[..., :3] * a + out[self.band0:self.band1] * (1 - a)
        return out.astype(np.uint8) if arr.dtype == np.uint8 else out
    def box(self):
        """(x0, y0, x1, y1) fractions of everything the runner can draw (for QA overlap checks)"""
        return (X_START, self.band0 / self.fh, X_END, self.feet / self.fh)

# ---- post mode: overlay a finished mp4
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration',
                        '-of', 'json', path], capture_output=True, text=True)
    js = json.loads(r.stdout); st = js['streams'][0]; n, d = st['r_frame_rate'].split('/')
    return st['width'], st['height'], float(n) / float(d), float(js['format']['duration'])
def overlay_video(src, dst, goal='none', crf=16):
    W, H, fps, dur = probe(src)
    if abs(W / H - 9 / 16) > 0.01: raise SystemExit(f'{src}: {W}x{H} is not 9:16')
    run = Runner(dur, goal, W, H)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-',
                            '-i', src, '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf),
                            '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-shortest', dst], stdin=subprocess.PIPE)
    fs = W * H * 3; i = 0
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        L = run.layer(i / fps); a = L[..., 3:4].astype(np.float32) / 255.0      # composite the bottom band only (fast)
        fr[run.band0:] = (L[..., :3] * a + fr[run.band0:].astype(np.float32) * (1 - a)).astype(np.uint8)
        enc.stdin.write(fr.tobytes()); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode: raise SystemExit('encode failed')
    print(f'{dst}: {i} frames, {dur:.2f} s, goal={goal}, runner rows {run.band0}-{run.feet} px, box {tuple(round(v, 3) for v in run.box())}')
def preview_sheet(video, out, at=(0.0, 0.5, 0.98), crop=0.12):
    """frames at the given fractions side by side: whole frame at 1/2 (cyan tick = 98.8 % feet line), below it the bottom band at 1/2"""
    W, H, fps, dur = probe(video); tw, th, bh = W // 2, H // 2, int(H * crop)
    sheet = Image.new('RGB', (len(at) * (tw + 12) + 12, 34 + th + 12 + bh // 2 + 12), (30, 30, 36)); d = ImageDraw.Draw(sheet)
    for k, f in enumerate(at):
        t = min(dur - 1.0 / fps, f * dur)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           capture_output=True)
        im = Image.fromarray(np.frombuffer(r.stdout[:W * H * 3], np.uint8).reshape(H, W, 3))
        x = 12 + k * (tw + 12); small = im.resize((tw, th), Image.LANCZOS); sd = ImageDraw.Draw(small); yy = int(th * FEET_Y)
        sd.line([(0, yy), (10, yy)], fill=(0, 255, 255), width=2); sd.line([(tw - 10, yy), (tw, yy)], fill=(0, 255, 255), width=2)
        sheet.paste(small, (x, 34)); d.text((x, 10), f'{round(f * 100)} %   t = {t:.2f} s', fill=(255, 255, 255))
        sheet.paste(im.crop((0, H - bh, W, H)).resize((tw, bh // 2), Image.NEAREST), (x, 34 + th + 12))
    sheet.save(out); print(out)
def sprite_sheet(out, z=10):
    items = list(KNIGHT) + [outlined(grid(CHEST)), outlined(grid(CHEST_OPEN))]
    w = sum(i.shape[1] + 3 for i in items) + 3; h = max(i.shape[0] for i in items) + 6
    sh = np.zeros((h, w, 4), np.uint8); sh[..., :3] = (60, 70, 96); sh[..., 3] = 255; x = 3
    for i in items: paste(sh, i, x, h - 3 - i.shape[0]); x += i.shape[1] + 3
    Image.fromarray(up(sh, z)[..., :3]).save(out); print(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--input'); ap.add_argument('--output'); ap.add_argument('--goal', default='none', choices=('none', 'chest'))
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--preview', help='video to sample (0 / 50 / 98 %%)'); ap.add_argument('--sheet', help='output png for --preview')
    ap.add_argument('--sprites', help='write the sprite sheet png')
    a = ap.parse_args()
    if a.sprites: sprite_sheet(a.sprites)
    if a.input:
        if not a.output: ap.error('--output is required with --input')
        if os.path.abspath(a.input) == os.path.abspath(a.output): ap.error('--output must differ from --input')
        overlay_video(a.input, a.output, a.goal, a.crf)
    if a.preview: preview_sheet(a.preview, a.sheet or os.path.splitext(a.preview)[0] + '_runner_preview.png')
