"""PIXEL KNIGHT PROGRESS BAR (12 Dec 2026, Enes) - a thin RPG XP rail at the top of every 9:16 Short with the series knight
(blue cape, steel helmet, tiny sword) as an 8-bit sprite running left -> right from 0.0 s to the end, and a goal icon at the right end
(chest | boss | potion | rat) that pops (3-frame open / sparkle) when he arrives in the last 0.5 s.

Layout (CLAUDE.md s.11): drawn on the 180x320 base grid and blown up x6 nearest (1080x1920). Rail centre at y = 8.5 % of the height,
6 % side margins, 2 px gold inner rail + 1 px dark frame, ~12 px knight standing on the rail. The whole bar lives in y ~4-10 %;
hook texts and the closing choice box start at y >= 14 % so they never touch it. Never at the bottom (YT / IG UI).

In a render (sh_common frame, float or uint8 HxWx3 full-res array):
    import progress_bar as PB;  BAR = PB.ProgressBar(DUR, goal='chest')
    arr = BAR.apply(arr, t)                       # last step of frame_final(t), after the UI / big texts
On a finished video (picture re-encoded, audio copied):
    python scripts/progress_bar.py --input in.mp4 --output out.mp4 [--goal chest|boss|potion|rat] [--fill gold|blue]
Check frames (0 %, 50 %, 99 %) side by side:
    python scripts/progress_bar.py --preview out.mp4 --sheet sheet.png
Sprite sheet only (art check, x12):
    python scripts/progress_bar.py --sprites sprites.png
"""
import os, sys, json, argparse, subprocess
import numpy as np
from PIL import Image

BW, BH = 180, 320                 # base grid of the Shorts (x6 -> 1080x1920)
Y_FRAC, SIDE_FRAC = 0.085, 0.06   # rail centre / side margins
SAFE_TOP = 0.14                   # hook text + closing box start here (CLAUDE.md s.11)
RUN_FPS = 9                       # 4-frame run cycle
ARRIVE = 0.5                      # the knight reaches the goal this long before the end
FX_STEP = 0.1                     # goal effect frame length

PAL = {
    'K': (18, 16, 28), 'H': (196, 204, 216), 'h': (124, 132, 150), 'V': (34, 34, 48), 'b': (70, 140, 240),
    'C': (40, 86, 190), 'c': (24, 50, 122), 'A': (160, 168, 184), 'a': (112, 120, 138), 'g': (150, 156, 168),
    'B': (84, 88, 102), 'd': (52, 54, 66), 'S': (236, 238, 246), 'G': (230, 186, 70),
    'W': (150, 96, 52), 'w': (108, 66, 34), 'Y': (255, 222, 80), 'y': (255, 250, 200), 'R': (220, 40, 40), 'r': (140, 20, 30),
    'P': (226, 60, 90), 'p': (255, 150, 170), 'L': (186, 220, 236), 'X': (140, 136, 146), 'x': (98, 94, 106), 'n': (240, 150, 160),
    'O': (236, 232, 220), 'E': (255, 255, 255),
}

# ---- the series knight, facing right (13 x 12): upper body + 2 cape states + 4 leg states; frames 1 / 3 bob 1 px up (helmet hop)
UPPER = [
    ".......bb....",
    "......KKKK..S",
    ".....KHHHHK.S",
    ".....KHHVVK.S",
    ".....KhHHhKGGG",
    "....KKKAAKKgK.",
    "....KAAAAAKK..",
    "....KAaAAAK...",
    "....KKGKKKK...",
]
CAPE = [
    ["....", "....", "....", "....", "...C", "..CC", ".CCc", "CCcc", ".Ccc"],
    ["....", "....", "....", "...C", ".CCC", "CCCc", ".CCc", "..cc", "...c"],
]
LEGS = [
    ["....KBK.KBK..", "...KBK...KBK.", "..KKK.....KKK"],
    [".....KBdK....", ".....KBdK....", ".....KKKK...."],
    ["....KdK.KBK..", "...KdK...KBK.", "..KKK.....KKK"],
    [".....KdBK....", ".....KdBK....", ".....KKKK...."],
]
GOALS = {
    'chest': [
        ".KKKKKKKKK.",
        "KWGWWWWWGWK",
        "KwwwwwwwwwK",
        "KKKKKGKKKKK",
        "KWWWWYWWWWK",
        "KWwWWWWWwWK",
        "KGWWWWWWWGK",
        "KKKKKKKKKKK",
    ],
    'boss': [
        "K.........K",
        "KXK.....KXK",
        ".KXKKKKKXK.",
        "..KOOOOOK..",
        ".KOOOOOOOK.",
        ".KORROROOK.",
        ".KOrROrROK.",
        "..KOOOOOK..",
        "..KOKOKOK..",
        "...KKKKK...",
    ],
    'potion': [
        "...KKKKK...",
        "....KWK....",
        "....KLK....",
        "..KKLLLKK..",
        ".KLPPPPPLK.",
        "KLPpPPPPPLK",
        "KLPPPPPPPLK",
        "KLPPPPPPPLK",
        ".KLPPPPPLK.",
        "..KKKKKKK..",
    ],
    'rat': [
        "...........",
        "......KK...",
        ".....KnXK..",
        "..KKKXXXXK.",
        ".KXXXXXXVXK",
        "KXXXXXXXXXK",
        "nKxxxxxxxK.",
        "n.KK...KK..",
        "...........",
    ],
}
CHEST_OPEN = [     # lid lifted 2 px, gold glowing in the gap (one row taller than the closed chest)
    ".KKKKKKKKK.",
    "KWGWWWWWGWK",
    "KKKKKKKKKKK",
    ".KYyYEYyYK.",
    "KYYYYYYYYYK",
    "KWWWWYWWWWK",
    "KWwWWWWWwWK",
    "KGWWWWWWWGK",
    "KKKKKKKKKKK",
]
SPARK = [   # (dx, dy, colour) offsets around the goal centre per effect frame
    [(0, -7, 'y'), (-6, -2, 'Y'), (6, -2, 'Y')],
    [(0, -8, 'E'), (0, -9, 'y'), (-1, -8, 'y'), (1, -8, 'y'), (-7, -4, 'E'), (7, -4, 'E'), (-5, 3, 'Y'), (5, 3, 'Y')],
    [(-2, -9, 'y'), (2, -9, 'y'), (0, -11, 'E'), (-8, -5, 'y'), (8, -5, 'y'), (-8, 1, 'E'), (8, 1, 'E'), (-4, -7, 'Y'), (4, -7, 'Y')],
]
FILLS = {'gold': ((255, 226, 120), (238, 182, 52)), 'blue': ((170, 226, 255), (72, 160, 236))}
RAIL_BG = (66, 70, 102); RAIL_BG_A = 190; FRAME = (12, 10, 20)   # empty track: slate, readable on night-blue sets

def grid(rows):
    """char rows -> RGBA uint8 (transparent '.')"""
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
def knight_frame(i):
    """run frame i (0..3) -> RGBA 14 x 13 (one spare row on top for the hop)"""
    im = np.zeros((13, 14, 4), np.uint8); bob = 0 if i % 2 == 0 else -1; y0 = 1 + bob
    paste(im, grid(CAPE[(i // 2) % 2]), 0, y0); paste(im, grid(UPPER), 0, y0); paste(im, grid(LEGS[i]), 0, y0 + 9)
    return im
KNIGHT = [knight_frame(i) for i in range(4)]
def up(im, s):
    return np.repeat(np.repeat(im, s, 0), s, 1)

class ProgressBar:
    """dur = video length (s); goal = chest | boss | potion | rat; fill = gold | blue; fw, fh = output frame size (9:16)"""
    def __init__(self, dur, goal='chest', fill='gold', fw=1080, fh=1920):
        if goal not in GOALS: raise SystemExit(f'goal must be one of {sorted(GOALS)}')
        self.dur, self.goal, self.fw, self.fh = float(dur), goal, fw, fh
        self.s = s = max(1, fw // BW)
        self.cy = int(round(BH * Y_FRAC))                         # rail centre row (base grid) = 27
        self.x0 = int(round(BW * SIDE_FRAC)); self.x1 = BW - self.x0  # 11 .. 169
        self.ry0, self.ry1 = self.cy - 2, self.cy + 2             # frame rows cy-2 and cy+1, inner cy-1 .. cy (2 px)
        self.goal_im = grid(GOALS[goal]); gh, gw = self.goal_im.shape[:2]
        self.gx = self.x1 - gw; self.gy = self.ry0 + 2 - gh + 1   # goal sits on the rail end, its bottom over the rail
        self.band0 = 0; self.band1 = (self.ry1 + 2) * s           # rows touched in the full-res frame
        self.hi, self.lo = FILLS[fill]
        # static rail at full res (RGBA)
        base = np.zeros((self.ry1 + 2, BW, 4), np.uint8)
        base[self.ry0:self.ry1, self.x0:self.x1, :3] = FRAME; base[self.ry0:self.ry1, self.x0:self.x1, 3] = 235
        base[self.ry0 + 1:self.ry1 - 1, self.x0 + 1:self.x1 - 1, :3] = RAIL_BG; base[self.ry0 + 1:self.ry1 - 1, self.x0 + 1:self.x1 - 1, 3] = RAIL_BG_A
        self.rail = up(base, s)
        self.kw = KNIGHT[0].shape[1] * s; self.kh = KNIGHT[0].shape[0] * s
        self.kx0 = self.x0 * s - 2 * s                            # knight start (left edge, full-res px)
        self.kx1 = (self.gx - 13) * s                             # knight end: his crossguard (col 13) just touches the goal
        self._k = [up(k, s) for k in KNIGHT]
        self._cache = {}
    def progress(self, t):
        return min(1.0, max(0.0, t / max(0.01, self.dur - ARRIVE)))
    def fx_frame(self, t):
        """-1 before the arrival, then 0, 1, 2 (held)"""
        dt = t - (self.dur - ARRIVE)
        return -1 if dt < 0 else min(2, int(dt / FX_STEP))
    def layer(self, t):
        """RGBA uint8 band (band1 x fw) for time t"""
        s = self.s; p = self.progress(t); fx = self.fx_frame(t)
        run_i = int(t * RUN_FPS) % 4
        kx = int(round(self.kx0 + (self.kx1 - self.kx0) * p))
        key = (kx, run_i, fx)
        if key in self._cache: return self._cache[key]
        L = np.zeros((self.band1, self.fw, 4), np.uint8)
        L[:self.rail.shape[0], :self.rail.shape[1]] = self.rail
        # fill: inner rail from the left edge to the knight's middle (full-res precision), 1 px highlight row on top
        fx0 = (self.x0 + 1) * s; fx1 = (self.x1 - 1) * s if fx >= 0 else min((self.x1 - 1) * s, kx + self.kw // 2)   # full on arrival
        if fx1 > fx0:
            L[(self.ry0 + 1) * s:(self.ry0 + 2) * s, fx0:fx1, :3] = self.hi
            L[(self.ry0 + 2) * s:(self.ry1 - 1) * s, fx0:fx1, :3] = self.lo
            L[(self.ry0 + 1) * s:(self.ry1 - 1) * s, fx0:fx1, 3] = 255
        # goal (+ its 3-frame pop)
        g = self.goal_im
        if fx >= 0 and self.goal == 'chest' and fx >= 1: g = grid(CHEST_OPEN)
        if fx == 0:                                                # flash frame: goal lit up
            g = g.copy(); m = g[..., 3] > 0; g[m, :3] = (g[m, :3].astype(np.int32) * 0.5 + 127).astype(np.uint8)
        gy = self.gy - (g.shape[0] - self.goal_im.shape[0]) - (1 if fx == 1 else 0)   # same bottom line; a 1 px hop on the pop
        paste(L, up(g, s), self.gx * s, gy * s)
        if fx >= 0:
            cx = self.gx + g.shape[1] // 2; cy = gy + g.shape[0] // 2
            sp = np.zeros((1, 1, 4), np.uint8)
            for dx, dy, ch in SPARK[fx]:
                sp[0, 0, :3] = PAL[ch]; sp[0, 0, 3] = 255; paste(L, up(sp, s), (cx + dx) * s, (cy + dy) * s)
        # knight: feet on the rail top
        ky = (self.ry0 + 1) * s - self.kh + s
        paste(L, self._k[run_i if fx < 1 else (2 * (int(t * RUN_FPS) % 2))], kx, ky)
        if len(self._cache) > 4000: self._cache.clear()
        self._cache[key] = L; return L
    def apply(self, arr, t):
        """composite onto a full-res HxWx3 frame (float 0..255 or uint8); returns the same dtype"""
        L = self.layer(t); h = min(L.shape[0], arr.shape[0])
        a = L[:h, ..., 3:4].astype(np.float32) / 255.0
        out = arr.copy() if arr.dtype != np.uint8 else arr.astype(np.float32)
        out[:h] = L[:h, ..., :3].astype(np.float32) * a + out[:h].astype(np.float32) * (1 - a)
        return out.astype(arr.dtype) if arr.dtype == np.uint8 else out
    def box(self):
        """(x0, y0, x1, y1) fractions of everything the bar can draw (for QA overlap checks)"""
        top = min(self.gy - 12, self.ry0 + 1 - KNIGHT[0].shape[0])
        return (self.x0 / BW - 2 / BW, max(0, top) / BH, self.x1 / BW, (self.ry1 + 1) / BH)

# ---- post mode: overlay a finished mp4
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration',
                        '-of', 'json', path], capture_output=True, text=True)
    js = json.loads(r.stdout); st = js['streams'][0]; n, d = st['r_frame_rate'].split('/')
    return st['width'], st['height'], float(n) / float(d), float(js['format']['duration'])
def overlay_video(src, dst, goal='chest', fill='gold', crf=16):
    W, H, fps, dur = probe(src)
    if abs(W / H - 9 / 16) > 0.01: raise SystemExit(f'{src}: {W}x{H} is not 9:16')
    bar = ProgressBar(dur, goal, fill, W, H)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-',
                            '-i', src, '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf),
                            '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-shortest', dst], stdin=subprocess.PIPE)
    fs = W * H * 3; i = 0
    while True:
        buf = dec.stdout.read(fs)
        if len(buf) < fs: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        fr[:bar.band1] = bar.apply(fr[:bar.band1], i / fps)
        enc.stdin.write(fr.tobytes()); i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    if enc.returncode: raise SystemExit('encode failed')
    print(f'{dst}: {i} frames, {dur:.2f} s, goal={goal}, bar band y 0-{bar.band1} px, box {tuple(round(v, 3) for v in bar.box())}')
def preview_sheet(video, out, at=(0.0, 0.5, 0.99), crop=0.2):
    """frames at the given fractions side by side; top: whole frame (with the 8.5 % and 14 % guide ticks), bottom: the top band x2"""
    W, H, fps, dur = probe(video); tiles = []
    for f in at:
        t = min(dur - 1.0 / fps, f * dur)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           capture_output=True)
        im = Image.fromarray(np.frombuffer(r.stdout[:W * H * 3], np.uint8).reshape(H, W, 3))
        tiles.append((f, t, im))
    from PIL import ImageDraw
    tw = W // 2; th = H // 2; bh = int(H * crop)                     # whole frame at 1/2, below it the top band at 1/2 (nearest)
    sheet = Image.new('RGB', (len(tiles) * (tw + 12) + 12, 34 + th + 12 + bh // 2 + 12), (30, 30, 36)); d = ImageDraw.Draw(sheet)
    for k, (f, t, im) in enumerate(tiles):
        x = 12 + k * (tw + 12); small = im.resize((tw, th), Image.LANCZOS); sd = ImageDraw.Draw(small)
        for yf, col in ((Y_FRAC, (0, 255, 255)), (SAFE_TOP, (255, 0, 255))):   # guide ticks: cyan 8.5 % (bar), magenta 14 % (texts start)
            yy = int(th * yf); sd.line([(0, yy), (14, yy)], fill=col, width=3); sd.line([(tw - 14, yy), (tw, yy)], fill=col, width=3)
        sheet.paste(small, (x, 34)); d.text((x, 10), f'{round(f * 100)} %   t = {t:.2f} s', fill=(255, 255, 255))
        sheet.paste(im.crop((0, 0, W, bh)).resize((tw, bh // 2), Image.NEAREST), (x, 34 + th + 12))
    sheet.save(out); print(out)
def sprite_sheet(out, z=12):
    items = [k for k in KNIGHT] + [grid(GOALS[g]) for g in GOALS] + [grid(CHEST_OPEN)]
    w = sum(i.shape[1] + 3 for i in items) + 3; h = max(i.shape[0] for i in items) + 6
    sh = np.zeros((h, w, 4), np.uint8); sh[..., :3] = (60, 70, 96); sh[..., 3] = 255; x = 3
    for i in items: paste(sh, i, x, 3); x += i.shape[1] + 3
    Image.fromarray(up(sh, z)[..., :3]).save(out); print(out)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--input'); ap.add_argument('--output'); ap.add_argument('--goal', default='chest', choices=sorted(GOALS))
    ap.add_argument('--fill', default='gold', choices=sorted(FILLS)); ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--preview', help='video to sample (0 / 50 / 99 %%)'); ap.add_argument('--sheet', help='output png for --preview')
    ap.add_argument('--sprites', help='write the sprite sheet png')
    a = ap.parse_args()
    if a.sprites: sprite_sheet(a.sprites)
    if a.input:
        if not a.output: ap.error('--output is required with --input')
        if os.path.abspath(a.input) == os.path.abspath(a.output): ap.error('--output must differ from --input')
        overlay_video(a.input, a.output, a.goal, a.fill, a.crf)
    if a.preview: preview_sheet(a.preview, a.sheet or os.path.splitext(a.preview)[0] + '_bar_preview.png')
