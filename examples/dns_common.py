"""DUNGEON NIGHT SHIFT - shared engine for the first 16:9 long-form episode (Insert Disc 2, 10 Dec 2026).
"What Happens Inside an RPG Dungeon When You Quit the Game?"  5 acts: examples/dns_act0.py .. dns_act4.py.

Format: internal 320x180 -> 6x nearest -> 1920x1080, 24 fps, nightkit.ps1.render_textured (clean look + material textures),
post.ps1 dither at low res, light VHS at full res. No narrator voice yet: every act leaves the narrator slots of
projects/dungeon_night_shift/timings.json free (music sits lower there), characters talk in blue PS1 dialog boxes with 8-bit blips.

Timing: each act is a list of segments (scene / narrator) in timings.json. The act scripts read the segment LENGTHS from the json and
place every beat relative to its segment (narrator-slot beats as fractions), so Stage 3 only edits the narrator 'dur' values and re-renders.
    python examples/dns_common.py timings        # (re)write timings.json: absolute start/end of every segment + dialog box

Shared here: timeline, camera paths, the cast (series knight, the tired boss incl. sitting, Goblin Bob + crew, Skeleton Steve rig),
the dialog box / pause menu / big pixel text (2x canvas), world-space text decals (2D warp with z occlusion), the audio mixer
(beds, music, sfx, dialog blips, stems), the PART runner and the QA helpers (dialog box vs faces, near-plane)."""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, quad
from nightkit import motion, post, font, hd, body
from nightkit.ps1 import render_textured
from nightkit.textures import tag, tag_nearest

# LOOK (11 Dec, Enes: "too much eye strain"): ps1 = the first render (320x180 x6, dither, scanlines, grain, full-contrast textures)
#   soft = 480x270 x4, no dither, no scanlines, softened textures, pixels kept but edges smoothed;  hd = 640x360 x3, same + finer
LOOK = os.environ.get('DNS_LOOK', 'soft')                          # Enes 11 Dec: B (soft) is the episode look; DNS_LOOK=ps1 = the first render
FPS = 24; W, H, S = {'ps1': (320, 180, 6), 'soft': (480, 270, 4), 'hd': (640, 360, 3)}[LOOK]; F = 1.0 / FPS; FW, FH = W * S, H * S
TEX_SOFT = {'ps1': 1.0, 'soft': 0.45, 'hd': 0.55}[LOOK]
if TEX_SOFT < 1.0:
    import nightkit.textures as _tx
    for _k, (_m, _s) in list(_tx.LIB.items()): _tx.LIB[_k] = ((1.0 + (_m - 1.0) * TEX_SOFT).astype(np.float32), _s)
PI = math.pi; V = np.array; sm = motion.smooth
PROJ = os.path.join(ROOT, 'projects', 'dungeon_night_shift'); TIMINGS = os.path.join(PROJ, 'timings.json')
RENDERS = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'dungeon_night_shift'))
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)

def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
def win(t, a, b, r=0.2): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def back(u, s=1.7): u = min(1.0, max(0.0, u)); u -= 1; return u * u * ((s + 1) * u + s) + 1
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def angl(a, b, u):
    d = (b - a + PI) % (2 * PI) - PI; return a + d * u
WHT = (242, 238, 226); YEL = (255, 210, 60); RED = (240, 50, 40); GRN = (80, 230, 90); GOLD = (255, 206, 84); GRAY = (150, 150, 160)

# ======================= timings.json =======================
# kind: scene (picture + dialog, fixed) | narrator (free slot for the voice: 'target' = the brief's planned voice length)
# dialog: offsets inside the segment (s). Narrator slot lengths are what Stage 3 edits.
DEFAULT = {
    'act0_cold_open': dict(file='act0_cold_open.mp4', set='obsidian_lava_bridge', segments=[
        dict(id='fight_and_quit', kind='scene', dur=5.0, note='frozen mid-jump, QUIT TO TITLE SCREEN? > YES, music tape-stops'),
        dict(id='boss_logged_off', kind='scene', dur=6.0, note='2 s silence, sword down, back crack, looks up',
             dialog=[dict(speaker='FINAL BOSS', text='Bob... he logged off again.', start=3.15, end=5.95)]),
        dict(id='01_cold_open', kind='narrator', dur=19.0, target=17.0, note='orbit round the frozen knight, the secret door opens')]),
    'act1_reset_crew': dict(file='act1_reset_crew.mp4', set='obsidian_lava_bridge', segments=[
        dict(id='bob_arrives', kind='scene', dur=8.0, note='Bob + 2 workers walk out of the door, Bob shakes his head',
             dialog=[dict(speaker='GOBLIN BOB', text='Left himself mid-jump. Classic. Sweep the pots, boys.', start=3.0, end=7.95)]),
        dict(id='02_meet_bob', kind='narrator', dur=15.0, target=15.0, note='Bob ticks the clipboard, workers start tidying'),
        dict(id='03_pots_and_crates', kind='narrator', dur=15.0, target=15.0, note='pot glued shard by shard, crate hammered back'),
        dict(id='04_wall_chicken', kind='narrator', dur=17.0, target=17.0, note='roast chicken bricked into the wall, Bob shrugs')]),
    'act2_breakroom': dict(file='act2_breakroom.mp4', set='backstage_breakroom', segments=[
        dict(id='through_the_wall', kind='scene', dur=7.0, note='Bob + Boss walk through STAFF ONLY - NO COLLISION, chalkboard'),
        dict(id='05_breakroom_intro', kind='narrator', dur=14.0, target=14.0, note='tiny chair, ice pack, PHASE 3 SURVIVOR mug'),
        dict(id='boss_cheese_line', kind='scene', dur=7.0, note='boss looks at Bob, tired',
             dialog=[dict(speaker='FINAL BOSS', text='He paused mid-fight and ate fourteen wheels of cheese. Fourteen.', start=0.6, end=6.95)]),
        dict(id='06_cheese_wheels', kind='narrator', dur=16.0, target=16.0, note='replay on the breakroom TV: 14 cheese wheels'),
        dict(id='07_steve_skeleton', kind='narrator', dur=21.0, target=21.0, note='Skeleton Steve tapes his ribs, one falls')]),
    'act3_the_void': dict(file='act3_the_void.mp4', set='dev_void', segments=[
        dict(id='08_void_intro', kind='narrator', dur=13.0, target=13.0, note='flashlight click, out of the back door into the void'),
        dict(id='09_forgotten_loot', kind='narrator', dur=21.0, target=21.0, note='400 daggers, T-pose villager, NEVER USED x99 crate'),
        dict(id='tpose_line', kind='scene', dur=7.0, note='push in on the T-pose villager',
             dialog=[dict(speaker='T-POSE NPC', text='Still waiting on those five wolf pelts... any day now...', start=0.5, end=6.95)]),
        dict(id='10_memory_card', kind='narrator', dur=17.0, target=17.0, note='tilt up: the giant PS1 memory card in the sky')]),
    'act4_new_game': dict(file='act4_new_game.mp4', set='backstage_breakroom + obsidian_lava_bridge', segments=[
        dict(id='alarm', kind='scene', dur=10.0, note='red lights, LOADING SAVE FILE..., whistle, panic'),
        dict(id='11_rush_back', kind='narrator', dur=15.0, target=15.0, note='boss sprints to his spot, phase-3 pose, boss music back'),
        dict(id='new_game', kind='scene', dur=9.0, note='knight lands, 2 s still, CONTINUE -> NEW GAME -> OVERWRITE SAVE? > YES'),
        dict(id='12_new_game_twist', kind='narrator', dur=8.0, target=8.0, note='music cut, lights click off one by one'),
        dict(id='13_outro', kind='narrator', dur=9.0, target=9.0, note='Bob alone under one light, crosses RESET EVERYTHING'),
        dict(id='logo', kind='scene', dur=3.0, note='black, INSERT DISC 2 logo 1.8 s, chime')]),
}
ACTS = list(DEFAULT.keys())
def load_timings():
    if os.path.exists(TIMINGS):
        try: return json.load(open(TIMINGS, encoding='utf-8'))['acts']
        except Exception: pass
    return DEFAULT
def write_timings():
    os.makedirs(PROJ, exist_ok=True)
    cur = load_timings(); acts = {}; total = 0.0; chapters = []
    for a in ACTS:
        src = cur.get(a, DEFAULT[a]); t = 0.0; segs = []
        for sg in src['segments']:
            d = dict(sg); d['start'] = round(t, 3); d['end'] = round(t + sg['dur'], 3)
            if 'dialog' in d: d['dialog'] = [dict(x, abs_start=round(t + x['start'], 3), abs_end=round(t + x['end'], 3)) for x in d['dialog']]
            segs.append(d); t += sg['dur']
        acts[a] = dict(file=src.get('file', DEFAULT[a]['file']), set=src.get('set', DEFAULT[a]['set']), duration=round(t, 3),
                       preview_start=round(total, 3), segments=segs)
        chapters.append((round(total, 3), a)); total += t
    doc = dict(episode='dungeon_night_shift', title='What Happens Inside an RPG Dungeon When You Quit the Game?', fps=FPS,
               resolution='1920x1080 (320x180 x6 nearest)', total=round(total, 3),
               how_to_update=('Stage 3: set each narrator segment "dur" to the recorded line length (+ ~0.4 s air), run '
                              '"python examples/dns_common.py timings", re-render the touched acts (tools/render_dns.py --acts ...). '
                              'Beats inside a narrator slot are placed as fractions of the slot, so they stretch with it.'),
               acts=acts)
    json.dump(doc, open(TIMINGS, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); return doc

class Timeline:
    def __init__(self, act):
        self.act = act; self.segs = load_timings()[act]['segments']; t = 0.0; self.t = {}
        for sg in self.segs: self.t[sg['id']] = (t, t + sg['dur']); t += sg['dur']
        self.DUR = round(t, 3); self.N = int(round(self.DUR * FPS))
    def __getitem__(self, k): return self.t[k]
    def at(self, k, u): a, b = self.t[k]; return a + (b - a) * u          # fraction of the segment
    def off(self, k, s): a, b = self.t[k]; return a + s                    # seconds from the segment start
    def narr(self): return [(a, b) for sg in self.segs if sg['kind'] == 'narrator' for a, b in [self.t[sg['id']]]]
    def dialogs(self):
        out = []
        for sg in self.segs:
            for d in sg.get('dialog', []): a = self.t[sg['id']][0]; out.append(DialogBox(d['speaker'], d['text'], a + d['start'], a + d['end']))
        return out

# ======================= camera =======================
def shot(cam, tgt, fov=50, rate=0.01, drift=0.04): return dict(cam=tuple(map(float, cam)), tgt=tuple(map(float, tgt)), fov=float(fov), rate=rate, drift=drift)
def _resolve(sh, t, t0):
    if callable(sh): return sh(t)
    c = np.asarray(sh['cam'], float); g = np.asarray(sh['tgt'], float); e = max(0.0, t - t0)
    k = 1 - sh.get('rate', 0.01) * e; side = nz(np.cross(g - c, [0, 1.0, 0]))
    c = g + (c - g) * k + side * sh.get('drift', 0.04) * math.sin(0.5 * e)
    return dict(cam=tuple(c), tgt=sh['tgt'], fov=sh['fov'])
class CamPath:
    """keys = [(a, b, shot, opts)]: glide from the previous shot to this one between a and b, then hold (slow push-in + drift).
    opts: orbit=(cx, cz) -> glide on a circle round that point; arc=metres up in the middle of the glide."""
    def __init__(self, keys): self.k = [(a, b, sh, (o[0] if o else {})) for a, b, sh, *o in keys]
    def __call__(self, t):
        i = 0
        for j, kk in enumerate(self.k):
            if kk[0] <= t: i = j
        a, b, sh, o = self.k[i]
        if i == 0 or t >= b: return _resolve(sh, t, b)
        pa, pb, psh, _ = self.k[i - 1]
        A = _resolve(psh, t, pb); B = _resolve(sh, t, b); u = motion.glide(seg01(t, a, b))
        if 'orbit' in o:
            cx, cz = o['orbit']; pa_, pb_ = A['cam'], B['cam']
            aa = math.atan2(pa_[0] - cx, pa_[2] - cz); ab = math.atan2(pb_[0] - cx, pb_[2] - cz)
            ab = aa + ((ab - aa + PI) % (2 * PI) - PI) if not o.get('long') else ab
            ra = math.hypot(pa_[0] - cx, pa_[2] - cz); rb = math.hypot(pb_[0] - cx, pb_[2] - cz); an = lerp(aa, ab, u); r = lerp(ra, rb, u)
            cam = (cx + r * math.sin(an), lerp(pa_[1], pb_[1], u) + o.get('arc', 0.0) * math.sin(PI * u), cz + r * math.cos(an))
        else:
            cam = tuple(np.array(lerp3(A['cam'], B['cam'], u)) + np.array([0, o.get('arc', 0.0) * math.sin(PI * u), 0]))
        return dict(cam=cam, tgt=lerp3(A['tgt'], B['tgt'], u), fov=lerp(A['fov'], B['fov'], u))
CAM_OVR = os.environ.get('CAM_OVR')
def cam_override(sh):
    if not CAM_OVR: return sh
    v = [float(x) for x in CAM_OVR.split(',')]; return dict(cam=tuple(v[0:3]), tgt=tuple(v[3:6]), fov=v[6])

# ======================= render =======================
class Frame3D:
    """one rendered low-res frame + what the overlays need (view, z-buffer, renderer)"""
    def __init__(self, RND, sh, layers, lights, fog=(12, 40), ambient=0.2, shake=(0, 0), world_uv=(0,)):
        sh = cam_override(sh); self.sh = sh; self.RND = RND
        cam = Camera.look(sh['cam'], sh['tgt'])
        self.img, self.vi, self.zb = render_textured(RND, cam, layers, lights, fov=sh['fov'], fog_start=fog[0], fog_end=fog[1], ambient=ambient,
                                                     shake=shake, return_z=True, world_uv=world_uv)
        self.low = self.img.copy()
    def proj(self, p):
        q = self.RND.project(tuple(map(float, p)), self.vi); return None if q is None else (q[0], q[1], q[2])
    def depth_ok(self, p, slack=1.04):
        """is world point p visible (not behind something in the z-buffer)?"""
        q = self.proj(p)
        if q is None: return False
        x, y = int(q[0]), int(q[1])
        if not (0 <= x < W and 0 <= y < H): return False
        return self.zb[y, x] <= (1.0 / q[2]) * slack
def final_rgb(img):
    if LOOK == 'ps1': return post.upscale(post.ps1(img), S).astype(np.float32)
    # soft / hd: no colour dither; 'sharp bilinear' = nearest to 2x, then a smooth scale -> pixels stay visible, edges stop buzzing
    im = img.resize((W * 2, H * 2), Image.NEAREST).resize((FW, FH), Image.BILINEAR)
    return np.asarray(im).astype(np.float32)
VHS = None
def vhs(arr, f, t):
    global VHS
    if VHS is None:
        VHS = post.VHS(FW, FH, S, grade='none', chroma=1, scan_dark=0.96, vignette=0.22, grain=1.5, band_period=1e9) if LOOK == 'ps1' else               post.VHS(FW, FH, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.16, grain=0.5, band_period=1e9)
    return VHS(arr, f, t)

# ======================= text: decals in the world =======================
def _persp_coeffs(dst, src):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u); A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))
def text_tex(rows, size, bg=None, border=None, pad=0):
    """rows = [(text, colour, scale, y)] centred; returns an RGBA image (pixel font, dark drop shadow)"""
    im = Image.new('RGBA', size, (0, 0, 0, 0) if bg is None else bg + (255,)); d = ImageDraw.Draw(im)
    if border is not None: d.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=border + (255,), width=max(1, pad))
    for s, col, sc, y in rows:
        x = (size[0] - font.width(s, sc)) // 2
        font.text(d, s, x + max(1, sc // 2), y + max(1, sc // 2), (20, 12, 10, 255), sc, None); font.text(d, s, x, y, col + (255,), sc, None)
    return im
def quad_corners(c, n, up, w, h):
    """TL, TR, BR, BL of a w x h rectangle centred at c facing n (as seen from the front)"""
    n = nz(n); up = nz(np.asarray(up, float) - n * float(np.dot(up, n))); r = nz(np.cross(n, up))      # reader's right (see scenes/obsidian_lava_bridge.sign_corners)
    c = np.asarray(c, float); return [c - r * w / 2 + up * h / 2, c + r * w / 2 + up * h / 2, c + r * w / 2 - up * h / 2, c - r * w / 2 - up * h / 2]
def decal(arr, fr, corners, tex, light=True, occl=True, front=None, alpha=1.0, kmin=0.55, kmax=1.25, plane=None):
    """warp tex (RGBA) onto the world quad `corners` (TL, TR, BR, BL); hidden where the z-buffer shows something nearer
    plane=0.012: exact per-pixel depth test against the quad's own plane (a hand that touches a flat map stays in front of it); None = one depth for all"""
    if front is not None and float(np.dot(nz(front), np.asarray(fr.sh['cam'], float) - np.mean(corners, 0))) <= 0: return arr
    pr = [fr.proj(c) for c in corners]
    if any(p is None for p in pr): return arr
    xs = [p[0] for p in pr]; ys = [p[1] for p in pr]
    if max(xs) < 0 or min(xs) > W or max(ys) < 0 or min(ys) > H or (max(xs) - min(xs)) < 3: return arr
    dst = [(p[0] * S, p[1] * S) for p in pr]; tw, th = tex.size; src = [(0, 0), (tw, 0), (tw, th), (0, th)]
    x0 = int(max(0, min(p[0] for p in dst))); x1 = int(min(FW, max(p[0] for p in dst) + 1)); y0 = int(max(0, min(p[1] for p in dst))); y1 = int(min(FH, max(p[1] for p in dst) + 1))
    if x1 - x0 < 4 or y1 - y0 < 4: return arr
    co = _persp_coeffs([(x - x0, y - y0) for x, y in dst], src)
    wim = np.asarray(tex.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(co), Image.NEAREST)).astype(np.float32)
    if occl:
        iz = max(1.0 / p[2] for p in pr) * 1.05; m = (fr.zb <= iz).astype(np.float32)
        if plane is not None:
            ab = np.linalg.lstsq(np.array([[p[0], p[1], 1.0] for p in pr]), np.array([1.0 / p[2] for p in pr]), rcond=None)[0]; yy, xx = np.mgrid[0:fr.zb.shape[0], 0:fr.zb.shape[1]]; m = (fr.zb <= (ab[0] * (xx + 0.5) + ab[1] * (yy + 0.5) + ab[2]) * (1 + plane)).astype(np.float32)
        m = np.kron(m, np.ones((S, S), np.float32))[y0:y1, x0:x1]
    else: m = np.ones((y1 - y0, x1 - x0), np.float32)
    k = 1.0
    if light:
        lo = np.asarray(fr.low).astype(np.float32); xa, xb = int(max(0, min(xs))), int(min(W, max(xs) + 1)); ya, yb = int(max(0, min(ys))), int(min(H, max(ys) + 1))
        if xb > xa and yb > ya: k = float(np.clip(lo[ya:yb, xa:xb].mean() / 85.0, kmin, kmax))
    al = wim[..., 3:4] / 255.0 * m[..., None] * alpha
    arr[y0:y1, x0:x1] = arr[y0:y1, x0:x1] * (1 - al) + np.clip(wim[..., :3] * k, 0, 255) * al
    return arr

# ======================= 2D UI on a 2x canvas (640x360 -> x3) =======================
CW, CH = 640, 360; CS = FW // CW                                  # UI canvas: fixed 640x360 (x3), whatever the 3D resolution
class Canvas:
    def __init__(self): self.im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.used = False; self.boxes = []
    def ot(self, s, x, y, col, sc, o=None, outline=(0, 0, 0)):
        o = max(1, sc // 2) if o is None else o
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1), (0, 2), (1, 2), (-1, 2)):
            font.text(self.d, s, x + ox * o, y + oy * o, outline + (255,), sc, None)
        font.text(self.d, s, x, y, tuple(col) + (255,), sc, None); self.used = True
    def ct(self, s, y, col, sc, cx=None):
        cx = CW // 2 if cx is None else cx; x = cx - font.width(s, sc) // 2; self.ot(s, x, y, col, sc)
        self.boxes.append(('text', (x / CW, y / CH, (x + font.width(s, sc)) / CW, (y + 7 * sc) / CH)))
    def apply(self, arr):
        if not self.used: return arr
        b = np.asarray(self.im.resize((FW, FH), Image.NEAREST)).astype(np.float32); al = b[..., 3:4] / 255.0
        return arr * (1 - al) + b[..., :3] * al
def wrap(s, n):
    out = []; cur = ''
    for w_ in s.split(' '):
        if cur and len(cur) + 1 + len(w_) > n: out.append(cur); cur = w_
        else: cur = (cur + ' ' + w_).strip()
    if cur: out.append(cur)
    return out
BOX_X0, BOX_X1, BOX_Y0, BOX_Y1 = 0.17, 0.83, 0.70, 0.93           # the dialog box (fractions of the frame): bottom centre
BLUE0, BLUE1 = (28, 44, 150), (8, 14, 70)
def ps1_panel(d, x0, y0, x1, y1, alpha=235):
    """classic PS1 RPG window: vertical blue gradient, white + grey double border, rounded-ish corners"""
    if y1 - y0 < 16 or x1 - x0 < 16:                                     # opening / closing: a thin bar only
        d.rectangle([x0, y0, x1, max(y0, y1)], fill=BLUE0 + (alpha,), outline=(236, 236, 248, 255)); return
    for y in range(y0, y1 + 1):
        u = (y - y0) / max(1, y1 - y0); c = tuple(int(lerp(BLUE0[i], BLUE1[i], u)) for i in range(3))
        d.line([(x0 + 2, y), (x1 - 2, y)], fill=c + (alpha,))
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=(0, 0, 0, 255), width=1)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=(236, 236, 248, 255), width=2)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=(120, 130, 190, 255), width=1)
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): d.point((cx, cy), fill=(0, 0, 0, 0))
class DialogBox:
    """blue PS1 dialog window: speaker name (yellow), typewriter text with an 8-bit blip every 2nd letter, blinking arrow when done"""
    CPS = 30.0
    def __init__(self, speaker, text, t0, t1):
        self.sp, self.tx, self.t0, self.t1 = speaker, text, t0, t1
        font.check(speaker); font.check(text)
        self.lines = wrap(text.upper(), 32); self.n = sum(len(l) for l in self.lines)
        self.t_done = t0 + 0.25 + self.n / self.CPS
    def box(self): return (BOX_X0, BOX_Y1 - max(BOX_Y1 - BOX_Y0, (44 + 19 * len(self.lines)) / CH), BOX_X1, BOX_Y1)
    def on(self, t): return self.t0 <= t < self.t1
    def blips(self):
        out = []; k = 0
        for li in self.lines:
            for ch in li:
                if ch != ' ' and k % 2 == 0: out.append(self.t0 + 0.25 + k / self.CPS)
                k += 1
        return out
    def draw(self, cv, t):
        if not self.on(t): return
        a = sm(seg01(t, self.t0, self.t0 + 0.12)) * (1 - sm(seg01(t, self.t1 - 0.1, self.t1)))
        x0, x1 = int(CW * BOX_X0), int(CW * BOX_X1); y1 = int(CH * BOX_Y1); hfull = max(y1 - int(CH * BOX_Y0), 44 + 19 * len(self.lines)); y0 = y1 - max(8, int(hfull * a))
        ps1_panel(cv.d, x0, y0, x1, y1); cv.used = True; cv.boxes.append(('dialog', (x0 / CW, y0 / CH, x1 / CW, y1 / CH)))
        if a < 0.95: return
        cv.ot(self.sp, x0 + 14, y0 + 12, YEL, 2, o=1)
        shown = int(max(0.0, t - self.t0 - 0.25) * self.CPS); k = 0
        for i, li in enumerate(self.lines):
            s = li[:max(0, shown - k)]; k += len(li)
            if s: cv.ot(s, x0 + 14, y0 + 33 + i * 19, WHT, 2, o=1)
        if t >= self.t_done and int(t * 3) % 2 == 0:
            ax, ay = x1 - 20, y1 - 14; cv.d.polygon([(ax, ay), (ax + 8, ay), (ax + 4, ay + 5)], fill=(255, 255, 255, 255))
class Menu:
    """PS1 pause / confirm menu: keys = [(t, dict(title=..., items=[...], sel=i, sub=None|(question, items, sel)))]"""
    def __init__(self, keys, t1, cx=0.5, cy=0.42): self.k = keys; self.t1 = t1; self.cx, self.cy = cx, cy
    def state(self, t):
        if not self.k or t < self.k[0][0] or t >= self.t1: return None
        st = None
        for tt, s in self.k:
            if t >= tt: st = s
        return st
    def ticks(self): return [tt for tt, s in self.k[1:]]
    def draw(self, cv, t):
        st = self.state(t)
        if st is None: return
        a = sm(seg01(t, self.k[0][0], self.k[0][0] + 0.12)) * (1 - sm(seg01(t, self.t1 - 0.08, self.t1)))
        items = st['items']; wmax = max([font.width(s, 2) for s in items] + [font.width(st['title'], 2)]) + 56
        hh = 40 + 22 * len(items); cx, cy = int(CW * self.cx), int(CH * self.cy)
        x0, x1 = cx - wmax // 2, cx + wmax // 2; y0, y1 = cy - int(hh / 2 * a), cy + int(hh / 2 * a)
        ps1_panel(cv.d, x0, y0, x1, y1); cv.used = True; cv.boxes.append(('menu', (x0 / CW, y0 / CH, x1 / CW, y1 / CH)))
        if a < 0.95: return
        cv.ot(st['title'], cx - font.width(st['title'], 2) // 2, y0 + 12, YEL, 2, o=1)
        for i, s in enumerate(items):
            y = y0 + 36 + 22 * i; col = WHT if i == st['sel'] else (150, 156, 190)
            cv.ot(s, x0 + 30, y, col, 2, o=1)
            if i == st['sel'] and int(t * 4) % 2 == 0: cv.ot('>', x0 + 14, y, WHT, 2, o=1)
        sub = st.get('sub')
        if sub:
            q, its, sel = sub; w2 = max(font.width(q, 2), sum(font.width(s, 2) + 40 for s in its)) + 40
            sx0, sx1 = cx - w2 // 2, cx + w2 // 2; sy0 = y1 + 8; sy1 = sy0 + 62
            ps1_panel(cv.d, sx0, sy0, sx1, sy1); cv.boxes.append(('menu', (sx0 / CW, sy0 / CH, sx1 / CW, sy1 / CH)))
            cv.ot(q, cx - font.width(q, 2) // 2, sy0 + 12, WHT, 2, o=1)
            xx = cx - sum(font.width(s, 2) + 40 for s in its) // 2 + 20
            for i, s in enumerate(its):
                col = YEL if i == sel else (150, 156, 190); cv.ot(s, xx, sy0 + 36, col, 2, o=1)
                if i == sel and int(t * 4) % 2 == 0: cv.ot('>', xx - 14, sy0 + 36, YEL, 2, o=1)
                xx += font.width(s, 2) + 40
def hp_hud(cv, t, hp=1, boss=True, boss_name='FINAL BOSS', boss_frac=0.62, alpha=1.0):
    """gameplay HUD: hero HP (top left, red blinking at 1 HP), boss bar (top centre) - only while the game runs"""
    if alpha <= 0: return
    blink = int(t * 4) % 2 == 0; col = RED if blink else (140, 30, 30)
    cv.ot(f'HP {hp}/100', 18, 14, col, 2); d = cv.d
    d.rectangle([18, 34, 18 + 120, 41], fill=(0, 0, 0, 255)); d.rectangle([19, 35, 19 + max(1, int(118 * hp / 100)), 40], fill=col + (255,))
    cv.boxes.append(('hud', (18 / CW, 14 / CH, 140 / CW, 42 / CH)))
    if boss:
        x0, x1 = int(CW * 0.3), int(CW * 0.7); cv.ot(boss_name, CW // 2 - font.width(boss_name, 2) // 2, 12, WHT, 2)
        d.rectangle([x0 - 1, 30, x1 + 1, 38], fill=(0, 0, 0, 255)); d.rectangle([x0, 31, x1, 37], fill=(50, 40, 46, 255))
        d.rectangle([x0, 31, x0 + int((x1 - x0) * boss_frac), 37], fill=(230, 40, 40, 255) if blink else (255, 110, 90, 255))
        cv.boxes.append(('hud', (x0 / CW, 12 / CH, x1 / CW, 39 / CH)))
def fade(arr, k, col=(0, 0, 0)):
    if k <= 0: return arr
    return arr * (1 - k) + np.array(col, np.float32) * k

# ======================= the cast =======================
import dragon_taxes as DT
import quest_egg_assets as QEA
import final_boss as FB
import skip_speech_v2_31s as SS
import boss_heal as BH
import loading_tips as LT
import skeleton_archer_assets as SKA
KS = DT.KNIGHT; KK = KS['h'] / 1.78
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
def knight_q(P, sword=None, cool=0.0):
    """series knight; sword = world blade direction (in the right hand) or None. cool: steel tint under lava light"""
    Q = QEA.knight(P)
    if cool > 0:
        for q in Q:
            if q.get('mat') == 'metal': q['col'] = tuple(int(min(255, c * lerp(1.0, k, cool))) for c, k in zip(q['col'], (0.74, 0.88, 1.22)))
    if sword is not None:
        g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float)
        sw = hd.sword(tuple(g), tuple(nz(sword)), P['_rpalm'], length=0.85)
        for q in sw: q['mat'] = 'metal'
        Q += sw
    return Q
# ---- the boss (Boss Heal's tired final boss), now optionally SITTING and without the sword in hand
BOSS_REFS = [(FB.DARK, 'metal'), (FB.DARK2, 'metal'), (FB.DARK3, 'metal'), (BH.HELM, 'metal'), (FB.BSWORD, 'metal'), (FB.TRIM, 'cloth'),
             (SS.CAPE_B, 'cloth'), (SS.CAPE_BD, 'cloth'), ((128, 112, 92), 'bone'), ((100, 88, 74), 'bone')]
def boss_q(base, yaw, rh=None, lh=None, tip=None, lean=0.0, head=0.0, walk=0.0, eyes=1.0, sword='hand', sit=0.0, flip=0.0, floor=0.0, walk_w=1.0):
    """rh / lh / tip are boss-local (as final_boss.boss); with sit > 0 they are local to the LOWERED body (hips drop by sit m)"""
    b = (base[0], base[1] - sit, base[2]); st = dict(base=b, yaw=yaw, lean=lean, head=head)
    Q = FB.boss(base, yaw, walk=walk, rh=rh, lh=lh, lean=lean, head=head, sword=sword, tip=tip, eyes=eyes, sit=sit, walk_w=walk_w)
    hc = np.array(SS.bH(st, (0.0, 3.18, 0.0)))
    for q in Q:
        c = BH.HORN_COL.get(tuple(q['col']))
        if c: q['col'] = c
        elif tuple(q['col']) == FB.DARK2 and np.linalg.norm(np.array(q['c']) - hc) < 0.42: q['col'] = BH.HELM
    cape = SS.boss_cape(st, flip)
    if sit > 0:                                                         # sitting: the hem pools on the floor behind him
        R = hd.Ry(yaw)
        for q in cape:
            pts = []
            for p in q['p']:
                p = np.array(p, float)
                if p[1] < floor + 0.03: dz = floor + 0.03 - p[1]; p = p + R @ np.array([0, 0, -dz * 0.9]); p[1] = floor + 0.03
                pts.append(tuple(p))
            q['p'] = pts; FB.xform([q], lambda p: p)
    Q += cape
    tag_nearest(Q, BOSS_REFS, max_dist=40, force=True)
    return Q
def boss_head(base, yaw, lean=0.0, head=0.0, sit=0.0, p=(0.0, 3.18, 0.25)):
    b = (base[0], base[1] - sit, base[2]); return np.array(SS.bH(dict(base=b, yaw=yaw, lean=lean, head=head), p))
def boss_local(base, yaw, p, sit=0.0):
    """world point -> boss-local (no lean), for hand targets"""
    b = np.array([base[0], base[1] - sit, base[2]]); return tuple(hd.Ry(yaw).T @ (np.asarray(p, float) - b))
def boss_world(base, yaw, p, lean=0.0, sit=0.0):
    b = (base[0], base[1] - sit, base[2]); return np.array(SS.bT(dict(base=b, yaw=yaw, lean=lean, head=0.0), p))
def big_sword(hand_w, tip_w):
    """the boss's sword on its own (planted in the floor / lying), same look as final_boss.boss"""
    hp = np.asarray(hand_w, float); tp = np.asarray(tip_w, float); dr = nz(tp - hp); start = hp + dr * 0.18
    Q = FB.seg(start, hp + dr * 3.0, 0.3, FB.BSWORD, 0.06) + FB.seg(start + dr * 0.05, hp + dr * 2.9, 0.07, FB.BEDGE, 0.075, emit=True)
    cr = nz(np.cross(dr, np.array([1.0, 0, 0]) if abs(dr[0]) < 0.9 else np.array([0, 1.0, 0])))
    Q += FB.seg(start - cr * 0.42, start + cr * 0.42, 0.12, FB.TRIM) + FB.seg(hp - dr * 0.5, hp + dr * 0.1, 0.09, FB.LEATH)
    tag_nearest(Q, BOSS_REFS, max_dist=40, force=True); return Q
# ---- goblins (loading_tips: Bob the foreman = orange vest + yellow hard hat; the crew = white hats)
BOB, G1, G2 = LT.BOB, LT.G1, LT.G2
def goblin_q(spec, P, hat=None):
    P['head_scale'] = LT.HS; Q = hd.human(spec, P); Q += LT.goblin_parts(spec, P, hat=hat)
    return Q
def clip_in_hand(P, side='l', tilt=0.25, out=0.08):
    RW = P['_RW']; g = grip_pt(P, side, 0.03, 0.0); n_ = RW @ nz(V((0.0, tilt, 1.0))); up = RW @ V((0, 1.0, 0.0)); rt = RW @ V((1.0, 0, 0))
    c = g + rt * (out if side == 'l' else -out) + n_ * 0.02
    return LT.clipboard_quad(c, n_, up, 0.15, 0.2), n_
class Walker:
    """a path [(t, (x, z))] -> base, yaw, walk phase. Between moves the character stands; faces = [(t, yaw)] turns it (0.45 s)
    when it is standing. While walking it faces along the path (turns over 0.3 s at each corner)."""
    def __init__(self, path, stride=0.26, y=0.0, faces=(), yaw0=0.0):
        self.p = path; self.stride = stride; self.y = y; self.faces = sorted(faces); self.yaw0 = yaw0
        self.segs = []; c = 0.0
        for (ta, a), (tb, b) in zip(path, path[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); self.segs.append((ta, tb, a, b, L, c, ang_to((a[0], 0, a[1]), (b[0], 0, b[1])) if L > 1e-3 else None)); c += L
    def _e(self, u): return u * u * (3 - 2 * u) * 0.35 + u * 0.65
    def state(self, t):
        x, z = self.p[0][1]; dist = 0.0; mv = None; head = self.yaw0; prev = self.yaw0; seg_t0 = -99; tend = -99
        for ta, tb, a, b, L, c, hdg in self.segs:
            if t < ta: break
            if L <= 1e-3: x, z = b; continue
            if hdg is not None: prev, head, seg_t0 = head, hdg, ta
            if t < tb:
                u = seg01(t, ta, tb); e = self._e(u); x, z = lerp(a[0], b[0], e), lerp(a[1], b[1], e); dist = c + L * e; mv = u; break
            x, z = b; dist = c + L; tend = tb
        yaw = angl(prev, head, sm(seg01(t, seg_t0, seg_t0 + 0.3)))
        if mv is None:
            for tf, yf in self.faces:
                if tf <= t and tf >= tend - 0.01: yaw = angl(yaw, yf, sm(seg01(t, tf, tf + 0.45)))
        ww = 0.0 if mv is None else min(1.0, mv * 6, (1 - mv) * 6)
        return (x, self.y, z), yaw, (dist * PI / (2 * self.stride) if mv is not None else None), ww
def chest_frame(Sp, P):
    """chest point + chest rotation of a pose BEFORE hd.human runs (the same maths as hd.human; ignores pitch/roll)"""
    k = Sp['h'] / 1.78; Rb = hd.Ry(P.get('yaw', 0.0)); crouch = P.get('crouch', 0.0); pel_l = np.array([0, 0.93 * k - crouch, 0]) + np.asarray(P.get('pel', (0, 0, 0)), float)
    lean, twist, side = P.get('lean', 0.0), P.get('twist', 0.0), P.get('side', 0.0)
    Rsp = hd.Ry(twist * 0.5) @ hd.Rx(lean * 0.5) @ hd.Rz(side * 0.5); Rch = hd.Ry(twist) @ hd.Rx(lean) @ hd.Rz(side)
    pel = np.asarray(P['base'], float) + Rb @ pel_l; ch = pel + Rb @ Rsp @ np.array([0, 0.2 * k, 0]) + Rb @ Rch @ np.array([0, 0.2 * k, 0])
    return ch, Rb @ Rch
def hand_w(Sp, P, key): ch, RW = chest_frame(Sp, P); return ch + RW @ np.asarray(P[key + 'hc'], float)
def set_hand(Sp, P, key, tgt, w, fingers=None):
    if w <= 0: return
    a = hand_w(Sp, P, key); P[key + 'h_w'] = tuple(a + (np.asarray(tgt, float) - a) * min(1.0, w))
    if fingers is not None and w > 0.5: P[key + 'fingers'] = body.hands.pose(fingers) if isinstance(fingers, str) else fingers
class Actor:
    """a performer + a walker: P(t) = the pose dict ready for hd.human (base, yaw, walk)"""
    def __init__(self, spec, keys, path, faces=(), stride=0.22, seed=0, yaw0=0.0, y=0.0):
        self.S = spec; self.perf = body.Performer(spec, keys, seed=seed); self.walk = Walker(path, stride, y, faces, yaw0)
    def P(self, t):
        base, yaw, ph, ww = self.walk.state(t); P = self.perf.at(t, walk=ph, stride=self.walk.stride, walk_w=ww)
        P['base'] = base; P['yaw'] = yaw; return P
# ---- skeleton Steve (skeleton_archer rig, no quiver / pauldron; ribs come off)
def steve_q(rig, removed=(), jaw=0.06):
    parts = SKA.archer_parts(rig, removed=tuple(removed) + ('quiver', 'pauldron'), jaw=jaw)
    Q = [q for v in parts.values() for q in v]; tag(Q, 'bone'); return Q

# ======================= audio =======================
SR = 48000
class Mix:
    """stems: bed (ambience), mus (music), fx (sound effects), ui (dialog blips, menu ticks). Music + bed sit lower in narrator slots."""
    def __init__(self, dur, narr=(), seed=1):
        self.dur = dur; self.n = int(SR * dur) + 1; self.t = np.arange(self.n) / SR; self.narr = list(narr)
        for k in ('bed', 'mus', 'fx', 'ui'): setattr(self, k, np.zeros(self.n))
        self.rng = np.random.default_rng(seed)
    def T(self, d): return np.arange(int(SR * d)) / SR
    def noise(self, d, seed): return np.random.default_rng(seed).normal(0, 1, int(SR * d))
    def put(self, buf, x, t0, v=1.0):
        b = getattr(self, buf) if isinstance(buf, str) else buf; i = int(round(t0 * SR))
        if i >= self.n: return
        if i < 0: x = x[-i:]; i = 0
        j = min(self.n, i + len(x)); b[i:j] += (np.asarray(x) * v)[:j - i]
    def bp(self, x, lo, hi):
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); X[(fr < lo) | (fr > hi)] = 0; return np.fft.irfft(X, len(x))
    def lowpass_long(self, x, lo=None, hi=None):
        X = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(fr)
        if lo: m *= 1 / (1 + (lo / np.maximum(fr, 1e-3)) ** 4)
        if hi: m *= 1 / (1 + (fr / hi) ** 4)
        return np.fft.irfft(X * m, len(x))
    def nb(self, t0, d, lo, hi, v, seed, shape=2, buf='fx'):
        tt = self.T(d); self.put(buf, self.bp(self.noise(d, seed), lo, hi) * np.sin(np.pi * tt / d) ** shape, t0, v)
    def tone(self, t0, m, d, v, wave='sq', duty=0.5, dec=3.0, att=0.005, buf='fx', glide=0.0):
        f = 440 * 2 ** ((m - 69) / 12); tt = self.T(d); fr = f * (1 + glide * tt / d); ph = np.cumsum(fr) / SR % 1
        x = np.where(ph < duty, 1.0, -1.0) if wave == 'sq' else (4 * np.abs(ph - 0.5) - 1 if wave == 'tri' else (2 * ph - 1 if wave == 'saw' else np.sin(2 * np.pi * ph)))
        self.put(buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def thud(self, t0, f=55, v=0.3, d=0.6, seed=0):
        tt = self.T(d); self.put('fx', np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 8) + self.bp(self.noise(d, seed + int(t0 * 13)), 60, 700) * np.exp(-tt * 12) * 0.6, t0, v)
    def clank(self, t0, v=0.15, seed=0, k=1.0):
        tt = self.T(0.5); self.put('fx', sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * kk) for f, kk in ((310, 6), (820, 9), (1490, 14))) * 0.4 + self.bp(self.noise(0.5, seed), 1200, 6000) * np.exp(-tt * 30), t0, v)
    def whoosh(self, t0, d=0.35, v=0.08, seed=0, lo=300, hi=3000): self.nb(t0, d, lo, hi, v, seed, shape=3)
    def clink(self, t0, v=0.05, seed=0, f=2630):
        tt = self.T(0.25); self.put('fx', (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.49 * tt)) * np.exp(-tt * 28) + 0.3 * self.bp(self.noise(0.25, seed), 3000, 9000) * np.exp(-tt * 60), t0, v)
    def tick(self, t0, v=0.06, f=1800): tt = self.T(0.03); self.put('fx', np.sin(2 * np.pi * f * tt) * np.exp(-tt * 140) + 0.4 * self.bp(self.noise(0.03, int(t0 * 97)), 2000, 8000) * np.exp(-tt * 300), t0, v)
    def crunch(self, t0, v=0.35, seed=0, k=9):
        r_ = np.random.default_rng(seed)
        for j in range(k):
            d = 0.018; tt = self.T(d); self.put('fx', self.bp(self.noise(d, seed * 11 + j), 1200, 8000) * np.exp(-tt * 240), t0 + j * r_.uniform(0.006, 0.018), v * r_.uniform(0.6, 1.0))
        tt = self.T(0.12); self.put('fx', self.bp(self.noise(0.12, seed + 5), 300, 2500) * np.exp(-tt * 30), t0, v * 0.6)
    def creak(self, t0, d=0.6, v=0.05, f0=420, seed=0):
        """wooden / plastic creak: a rough sawtooth whose pitch wanders"""
        tt = self.T(d); r = np.random.default_rng(seed); f = f0 * (1 + 0.25 * np.sin(2 * np.pi * r.uniform(2, 5) * tt) + 0.1 * r.standard_normal(len(tt)).cumsum() / np.sqrt(len(tt)))
        ph = np.cumsum(f) / SR % 1; x = (2 * ph - 1) * (0.6 + 0.4 * (np.sin(2 * np.pi * 37 * tt) > 0))
        self.put('fx', self.bp(x, 200, 3000) * np.sin(np.pi * tt / d) ** 1.5, t0, v)
    def crack(self, t0, v=0.25, seed=0, n=3):
        """bone / back crack: 2-3 sharp dry clicks"""
        r = np.random.default_rng(seed)
        for j in range(n):
            d = 0.025; tt = self.T(d); self.put('fx', self.bp(self.noise(d, seed + j), 800, 6000) * np.exp(-tt * 380) + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 200) * 0.5, t0 + j * r.uniform(0.05, 0.09), v)
    def blip(self, t0, v=0.05, m=81):
        self.tone(t0, m, 0.035, v, 'sq', duty=0.25, dec=40, buf='ui')
    def menu_tick(self, t0, v=0.06): self.tone(t0, 88, 0.05, v, 'sq', dec=50, buf='ui'); self.tone(t0 + 0.04, 93, 0.05, v * 0.7, 'sq', dec=50, buf='ui')
    def menu_ok(self, t0, v=0.07):
        for k, m in enumerate((84, 91, 96)): self.tone(t0 + k * 0.045, m, 0.1, v, 'sq', duty=0.25, dec=18, buf='ui')
    def dialog(self, box, m=81, v=0.045):
        for i, tb in enumerate(box.blips()): self.blip(tb, v, m + (2 if i % 3 == 0 else 0))
    def chime(self, t0, v=0.1):
        """soft PS1-style confirm chime: a gentle sine/triangle arpeggio with a long tail"""
        for k, m in enumerate((72, 79, 84, 88)):
            self.tone(t0 + k * 0.07, m, 1.6, v * (1 - 0.12 * k), 'sin', dec=2.4, buf='ui'); self.tone(t0 + k * 0.07, m + 12, 0.8, v * 0.25, 'tri', dec=4, buf='ui')
    def boss_ostinato(self, a, b, v=0.05, bpm=132):
        st_ = 60 / bpm / 2; seq = [40, 40, 43, 40, 45, 40, 43, 38]; k = int(math.floor(a / st_))
        while k * st_ < b:
            tt = k * st_
            if tt >= a:
                self.tone(tt, seq[k % 8], st_ * 0.9, v, 'sq', duty=0.25, dec=6, buf='mus'); self.tone(tt, seq[k % 8] + 12, st_ * 0.5, v * 0.3, 'tri', dec=10, buf='mus')
                if k % 8 in (0, 4): self.tone(tt, [64, 67, 69, 67][(k // 8) % 4], st_ * 3.6, v * 0.55, 'saw', dec=1.4, buf='mus')
                if k % 4 == 0: self.nb(tt, 0.07, 50, 260, v * 1.8, 700 + k, buf='mus')
                if k % 4 == 2: self.nb(tt, 0.05, 2000, 8000, v * 0.5, 900 + k, buf='mus')
            k += 1
    def pad(self, a, b, notes, v=0.02, buf='mus', wob=0.3):
        """soft chord pad (detuned triangles), slow fade in/out"""
        i0, i1 = int(a * SR), min(self.n, int(b * SR)); tt = np.arange(i1 - i0) / SR; env = np.minimum(1, tt / 1.5) * np.minimum(1, (tt[-1] - tt) / 1.5)
        x = np.zeros(len(tt))
        for m in notes:
            f = 440 * 2 ** ((m - 69) / 12)
            for dt in (-0.004, 0.004):
                ph = (f * (1 + dt) * tt + wob * np.sin(2 * np.pi * 0.2 * tt) / 10) % 1; x += 4 * np.abs(ph - 0.5) - 1
        getattr(self, buf)[i0:i1] += x / len(notes) * env * v
    def tape_stop(self, buf, t0, d=0.8):
        """slow a stem down to a stop like a disc spinning down (resample with decreasing rate), then silence"""
        x = getattr(self, buf); i0 = int(t0 * SR); n = int(d * SR)
        if i0 + n * 2 >= self.n: n = (self.n - i0) // 2
        rate = np.linspace(1.0, 0.0, n) ** 1.2; pos = i0 + np.cumsum(rate)
        seg_ = np.interp(pos, np.arange(self.n), x) * np.linspace(1, 0, n) ** 0.5
        x[i0:i0 + n] = seg_; x[i0 + n:] = 0.0
    def cut(self, buf, t0, t1=None):
        x = getattr(self, buf); i0 = int(t0 * SR); i1 = self.n if t1 is None else int(t1 * SR); r = int(0.01 * SR)
        x[i0:i1] = 0.0; x[max(0, i0 - r):i0] *= np.linspace(1, 0, min(r, i0))[-len(x[max(0, i0 - r):i0]):]
    def save(self, path, mus_duck_db=-6.0, bed_duck_db=-3.0, fade_in=0.0, fade_out=0.05):
        """mix -> stereo wav; stems -> <path>_<stem>.wav (unducked, for Stage 3); music/bed pre-ducked inside narrator slots"""
        import wave
        def env(db):
            g = np.ones(self.n); lo = 10 ** (db / 20)
            for a, b in self.narr: g[int(a * SR):int(b * SR)] = lo
            k = int(0.4 * SR); x = np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]); c = np.cumsum(np.concatenate([[0.0], x]))
            y = (c[k:] - c[:-k]) / k; return y[k // 2:k // 2 + self.n]
        gm, gb = env(mus_duck_db), env(bed_duck_db)
        L = self.bed * gb + self.mus * gm + self.fx + self.ui; R = np.roll(self.bed, 700) * gb + np.roll(self.mus, 90) * gm + np.roll(self.fx, 150) + self.ui
        e = np.ones(self.n)
        if fade_in: e *= np.clip(self.t / fade_in, 0, 1)
        if fade_out: e *= np.clip((self.dur - self.t) / fade_out, 0, 1)
        L *= e; R *= e
        pk = max(np.abs(L).max(), np.abs(R).max(), 1e-9); g = 0.9 / pk
        def wr(p, a, b):
            w_ = wave.open(p, 'wb'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR)
            w_.writeframes((np.clip(np.stack([a, b], 1), -1, 1) * 32767).astype(np.int16).tobytes()); w_.close()
        wr(path, L * g, R * g)
        for k in ('bed', 'mus', 'fx', 'ui'): x = getattr(self, k) * g * e; wr(path.replace('.wav', f'_{k}.wav'), x, x)
        return path

# ======================= runner =======================
def run(mod, prefix):
    """TEST=t1,t2 (sheet of full-res frames, scaled) | PART=a:b (frames -> out/<prefix>_a.mp4) | PART=audio | PART=qa"""
    TEST = os.environ.get('TEST'); PART = os.environ.get('PART')
    if TEST:
        ts = [float(x) for x in TEST.split(',')]; sc = float(os.environ.get('TEST_SCALE', '0.25'))
        ims = [Image.fromarray(np.clip(mod.frame_final(t), 0, 255).astype(np.uint8)).resize((int(FW * sc), int(FH * sc)), Image.BOX) for t in ts]
        cols = int(os.environ.get('TEST_COLS', '3')); rows = -(-len(ims) // cols); w_, h_ = ims[0].size
        sheet = Image.new('RGB', (cols * (w_ + 4), rows * (h_ + 4)), (20, 20, 20))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * (w_ + 4), (i // cols) * (h_ + 4)))
        out = os.environ.get('TEST_OUT', f'test_{prefix}.png'); sheet.save(out); print('wrote', out); sys.exit()
    if PART == 'audio':
        print(mod.build_audio(os.path.join(OUT, f'{prefix}.wav'))); sys.exit()
    if PART == 'qa':
        qa_run(mod, int(os.environ.get('STEP', '6'))); sys.exit()
    if PART:
        import subprocess
        a, b = map(int, PART.split(':'))
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f'{prefix}_{a:05d}.mp4')], stdin=subprocess.PIPE)
        for f in range(a, min(b, mod.N)): p.stdin.write(vhs(mod.frame_final(f / FPS), f, f / FPS).tobytes())
        p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()

# ======================= QA =======================
def face_box(fr, centre, r):
    """screen box (fractions) of a head sphere, or None when it is off screen / behind the lens"""
    c = np.asarray(centre, float); pts = [c + np.array([x, y, z]) for x in (-r, r) for y in (-r, r) for z in (-r, r)]
    P = [fr.proj(p) for p in pts]
    if any(p is None for p in P): return None
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    b = (max(0, min(xs)) / W, max(0, min(ys)) / H, min(W, max(xs)) / W, min(H, max(ys)) / H)
    return b if b[2] > b[0] and b[3] > b[1] else None
def _hit(a, b, m=0.004): return not (a[2] <= b[0] + m or b[2] <= a[0] + m or a[3] <= b[1] + m or b[3] <= a[1] + m)
def near_dist(fr, Q):
    cx, cy, cz, ca, sa, cp, sp, fpx = fr.vi; V_ = np.array([v for q in Q for v in q['p']], float)
    if len(V_) == 0: return 99.0
    px, py, pz = V_[:, 0] - cx, V_[:, 1] - cy, V_[:, 2] - cz
    X = ca * px - sa * pz; Z = sa * px + ca * pz; Y = cp * py - sp * Z; Z2 = sp * py + cp * Z
    inside = (Z2 > -0.5) & (np.abs(fpx * X / np.maximum(Z2, 0.05)) < W * 0.6) & (np.abs(fpx * Y / np.maximum(Z2, 0.05)) < H * 0.6)
    return float(Z2[inside].min()) if inside.any() else 99.0
def qa_run(mod, step=6):
    """per frame (every `step`): 2D boxes (dialog / menu / hud / text) vs the visible faces; near-plane distance of the cast"""
    issues = []
    a0, a1 = float(os.environ.get('QA_T0', 0)), float(os.environ.get('QA_T1', 1e9))
    for f in range(0, mod.N, step):
        t = f / FPS
        if not (a0 <= t <= a1): continue
        fr, info = mod.qa_frame(t)
        heads = info.get('heads', []); boxes = info.get('boxes', [])
        for nm, b in boxes:
            for who, c, r in heads:
                if not fr.depth_ok(c, 1.15): continue
                fb = face_box(fr, c, r)
                if fb is not None and _hit(b, fb): issues.append((t, 'face', f'{nm} over {who}'))
        for who, Q in info.get('near', []):
            d = near_dist(fr, Q)
            if d < info.get('near_min', 0.6): issues.append((t, 'near', f'{who} {d:.2f} m from the lens'))
    win_ = {}
    for t, k, m in issues:
        w = win_.setdefault((k, m.split(' m from')[0].rsplit(' ', 1)[0] if k == 'near' else m), [t, t, 0, m]); w[1] = t; w[2] += 1
    for (k, _), (a, b, n_, m) in sorted(win_.items(), key=lambda kv: kv[1][0]): print(f'{k:6s} {a:6.2f}-{b:6.2f}s {n_:4d} checks  {m}')
    print('QA issue windows:', len(win_)); return win_

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'timings':
    d = write_timings(); print('wrote', TIMINGS, 'total', d['total'])
