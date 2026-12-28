"""SHORT ENGINE (11 Dec 2026) - shared 9:16 engine for the no-voice Shorts batch (prison_start, tavern_rats, escort_speed, ...).

Reuses the Dungeon Night Shift engine (examples/dns_common.py, imported read-only, never edited): camera paths, Frame3D, world decals,
the cast (series knight, Goblin Bob + crew), Actor / Walker, the Mix. Here it is re-targeted to the Shorts format:
180x320 x6 nearest -> 1080x1920, 24 fps, post.ps1 dither + light VHS (the approved Potion Hoarder look), UI canvas 360x640 (x3).

No narrator: the picture, SFX, music, HUD texts, the opening title and the closing question are all in; the narrator is recorded later and
added with scripts/voice_pipeline.py (--project <slug> --mix --video renders/<slug>/<slug>_no_voice.mp4). projects/<slug>/timings.json holds
the beat slots (id, start, end, dur, a suggested narrator line).

Per episode module: DUR, N, BEATS, POPUPS, frame_final(t), frame_clean(t) (no UI, for the thumbnail), qa_frame(t), build_audio(path).
    python examples/<ep>.py timings | TEST=0,3.2,12 python examples/<ep>.py | PART=qa python examples/<ep>.py
    python tools/render_short.py examples/<ep>.py --slug <slug>        (parts in parallel + audio + two-pass loudnorm + qa_check + thumbnail)
"""
import os, sys, math, json, re
os.environ['DNS_LOOK'] = 'ps1'                                   # full-contrast textures, ps1 dither (the Shorts look)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
import dns_common as D
W, H, S = 180, 320, 6; FW, FH = W * S, H * S; CW, CH = 360, 640; FPS = 24; F = 1.0 / FPS
D.W, D.H, D.S, D.FW, D.FH, D.CW, D.CH, D.CS = W, H, S, FW, FH, CW, CH, FW // CW
from dns_common import (seg01, lerp, lerp3, win, nz, hsh, back, ang_to, angl, shot, CamPath, Frame3D, final_rgb, vhs, text_tex,
                        quad_corners, decal, Canvas, fade, knight_q, KS, KK, BOB, G1, G2, goblin_q, clip_in_hand, Walker, Actor,
                        set_hand, hand_w, chest_frame, grip_pt, Mix, SR, face_box, near_dist, _hit, WHT, YEL, RED, GRN, GOLD, GRAY)
from nightkit.engine import Renderer, Camera, quad
from nightkit import motion, post, font, hd, body
from nightkit.textures import tag, tag_nearest
import loading_tips as LT
import quest_egg_assets as QEA
PI = math.pi; V = np.array; sm = motion.smooth
RENDERS = os.path.abspath(os.path.join(ROOT, '..', 'renders'))
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
HAT_Y, HAT_W = LT.HAT_Y, LT.HAT_W

# ======================= timings.json =======================
def write_timings(slug, title, dur, beats, extra=None):
    """beats = [(id, start, end, note, suggested narrator line)] -> projects/<slug>/timings.json (scripts/voice_pipeline.py reads 'lines')"""
    d = os.path.join(ROOT, 'projects', slug); os.makedirs(d, exist_ok=True)
    doc = dict(episode=slug, title=title, fps=FPS, resolution='1080x1920 (180x320 x6 nearest)', total=round(dur, 3), narrator='not recorded yet',
               how_to_update=('Record one take per line (audio/voice_raw or projects/<slug>/audio/voice_raw, numbered 01_..07_), then '
                              f'python scripts/voice_pipeline.py --project {slug}  and  python scripts/voice_pipeline.py --project {slug} --mix '
                              f'--video ../renders/{slug}/{slug}_no_voice.mp4. Each line must fit its slot (start..end).'),
               lines=[dict(id=i, start=round(a, 3), end=round(b, 3), dur=round(b - a, 3), note=n, text=tx) for i, a, b, n, tx in beats])
    if extra: doc.update(extra)
    p = os.path.join(d, 'timings.json'); json.dump(doc, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); return p

# ======================= big pixel texts (full-res, thick outline) =======================
def big_text_layer(rows, sc, y0, gap=None, outline=None):
    """rows = [[(text, colour), ...], ...] centred lines at full res; returns (rgb, alpha float 0..1, box fractions)"""
    gap = int(7 * sc * 0.45) if gap is None else gap; o = max(2, sc + 1) if outline is None else outline
    ov = Image.new('RGB', (FW, FH), (0, 0, 0)); m = Image.new('L', (FW, FH), 0); do = ImageDraw.Draw(ov); dm = ImageDraw.Draw(m)
    xs = []; y = y0
    for row in rows:
        tx = ''.join(s for s, _ in row); w = font.width(tx, sc); x0 = (FW - w) // 2; xs.append((x0, x0 + w))
        for ox in range(-o, o + 1, max(1, o // 3)):
            for oy in range(-o, o + 3, max(1, o // 3)): font.text(dm, tx, x0 + ox, y + oy, 255, sc, None)
        x = x0
        for s_, col in row: font.text(do, s_, x, y, col, sc, None); x += len(s_) * 6 * sc
        y += 7 * sc + gap
    a = np.asarray(m).astype(np.float32) / 255.0
    box = (min(x for x, _ in xs) / FW, y0 / FH, max(x for _, x in xs) / FW, (y - gap) / FH)
    return np.asarray(ov).astype(np.float32), a, box
class BigText:
    """a big pixel text block shown t0..t1 (pop-in 0.1 s); y = top as a fraction of the height; gap = px between rows (None = auto)"""
    def __init__(self, rows, t0, t1, y, sc=5, pop=True, gap=None):
        self.t0, self.t1, self.pop = t0, t1, pop
        self.rgb, self.a, self.box = big_text_layer(rows, sc, int(FH * y), gap=gap)
    def on(self, t): return self.t0 <= t < self.t1
    def apply(self, arr, t):
        if not self.on(t): return arr
        k = min(1.0, (t - self.t0) / 0.1) if self.pop else 1.0
        k *= 1 - seg01(t, self.t1 - 0.08, self.t1) if self.t1 < 1e8 else 1.0
        al = self.a[..., None] * k; return arr * (1 - al) + self.rgb * al

class ChoiceBox:
    """classic blue PS1 RPG choice box (CLAUDE.md s.9.3, 12 Dec 2026): a title row + '> OPTION' rows, centred at (0.5, cy), full res.
    Opens in 0.12 s (grows from its middle row), the '>' cursors bob 1 px-step at 3 Hz. box = (x0, y0, x1, y1) fractions."""
    def __init__(self, title, options, t0, t1, cy=0.20, sc_title=4, sc_opt=5, pad=18, cursor_only=None):
        """cursor_only = index of the one option with the blinking '>' (16 Dec 2026, wrong_class_loot); None = every option (old look)"""
        from PIL import ImageDraw as _ID
        self.t0, self.t1 = t0, t1
        rows = [(title, (255, 226, 120), sc_title)] + [(('> ' if cursor_only is None or k == cursor_only else '  ') + o, WHT, sc_opt) for k, o in enumerate(options)]
        gaps = [10] + [8] * (len(options) - 1) + [0]
        tw = max(font.width(s, sc) for s, _, sc in rows); th = sum(7 * sc for _, _, sc in rows) + sum(gaps[:-1])
        w, h = tw + 2 * (pad + 14), th + 2 * pad; x0 = (FW - w) // 2; y0 = int(FH * cy - h / 2)
        self.box = (x0 / FW, y0 / FH, (x0 + w) / FW, (y0 + h) / FH); self.geo = (x0, y0, w, h)
        def layer(cur):
            ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = _ID.Draw(ov)
            d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 10, fill=(0, 0, 0, 255))                           # dark rim
            d.rounded_rectangle([x0 + 3, y0 + 3, x0 + w - 3, y0 + h - 3], 8, fill=(214, 218, 232, 255))      # light bevel
            g = np.linspace(0, 1, h - 14)[:, None, None]                                                       # blue gradient fill
            grad = (np.array([52, 74, 210]) * (1 - g) + np.array([12, 18, 96]) * g).repeat(w - 14, 1).astype(np.uint8)
            ov.paste(Image.fromarray(np.dstack([grad, np.full(grad.shape[:2], 245, np.uint8)]), 'RGBA'), (x0 + 7, y0 + 7))
            y = y0 + pad; lx = x0 + pad + 14
            for k, (s, col, sc) in enumerate(rows):
                xs = lx + (cur * 2 if (s.startswith('> ') and cursor_only is None) else 0)
                if cursor_only is not None and s.startswith('> ') and cur: s_draw_cursor = False
                else: s_draw_cursor = True
                if k == 0: xs = x0 + (w - font.width(s, sc)) // 2                                             # title centred
                font.text(d, s, xs + 3, y + 3, (4, 6, 40, 255), sc, None); font.text(d, s, xs, y, col + (255,), sc, None)
                if s.startswith('> ') and s_draw_cursor: font.text(d, '>', xs, y, (255, 210, 60, 255), sc, None)
                elif s.startswith('> '): font.text(d, '>', xs, y, (8, 12, 60, 255), sc, None); font.text(d, '>', xs, y, (60, 80, 200, 255), sc, None)
                y += 7 * sc + gaps[k]
            a = np.asarray(ov).astype(np.float32); return a[..., :3], a[..., 3] / 255.0
        self.layers = [layer(0), layer(1)]
    def on(self, t): return self.t0 <= t < self.t1
    def apply(self, arr, t):
        if not self.on(t): return arr
        rgb, a = self.layers[int((t - self.t0) * 6) % 2]
        k = min(1.0, (t - self.t0) / 0.12)
        if k < 1.0:                                                                                           # opening: a horizontal slit grows
            x0, y0, w, h = self.geo; cyp = y0 + h / 2; half = max(4, h / 2 * k); a = a.copy()
            a[:int(cyp - half)] = 0; a[int(cyp + half):] = 0
        al = a[..., None]; return arr * (1 - al) + rgb * al

class ChoiceRow:
    """18 Dec 2026: the blue PS1 choice box that fits STRICTLY inside a 4 %-high band (the closing box must sit in the top 18-22 %):
    a centred title row + ONE row with both options side by side ('> A   B', the blinking '>' only on option cursor_only).
    A 3-row box at a readable size is ~6 % of the height, so the options share a row. y0 = top edge as a fraction; box = fractions."""
    def __init__(self, title, options, t0, t1, y0=0.18, y1=0.22, sc_title=3, sc_opt=4, gap=5, border=6, pad=3, cursor_only=0, margin=0.08, spaces=1):
        from PIL import ImageDraw as _ID
        self.t0, self.t1 = t0, t1
        while True:
            row = ''.join((('> ' if k == cursor_only else '  ') + o + (' ' * spaces if k < len(options) - 1 else '')) for k, o in enumerate(options))
            tw = max(font.width(title, sc_title), font.width(row, sc_opt)); w = tw + 2 * (border + 14); h = 7 * sc_title + gap + 7 * sc_opt + 2 * (border + pad)
            if (w <= FW * (1 - 2 * margin) and h <= FH * (y1 - y0)) or sc_opt <= 3: break
            sc_opt -= 1
        x0 = (FW - w) // 2; y0p = int(math.ceil(FH * y0)); assert y0p + h <= FH * y1 + 1e-6, f'choice row too tall: {h}px'
        self.box = (x0 / FW, y0p / FH, (x0 + w) / FW, (y0p + h) / FH); self.geo = (x0, y0p, w, h); self.sc_opt = sc_opt
        def layer(cur):
            ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = _ID.Draw(ov)
            d.rectangle([x0, y0p, x0 + w - 1, y0p + h - 1], fill=(0, 0, 0, 255))                                    # dark rim
            d.rectangle([x0 + 2, y0p + 2, x0 + w - 3, y0p + h - 3], fill=(214, 218, 232, 255))                       # light bevel
            ih = h - 2 * (border - 2) - 4; g = np.linspace(0, 1, ih)[:, None, None]
            grad = (np.array([52, 74, 210]) * (1 - g) + np.array([12, 18, 96]) * g).repeat(w - 2 * border, 1).astype(np.uint8)
            ov.paste(Image.fromarray(np.dstack([grad, np.full(grad.shape[:2], 245, np.uint8)]), 'RGBA'), (x0 + border, y0p + border - 2 + 2))
            y = y0p + border + pad; tx = x0 + (w - font.width(title, sc_title)) // 2
            font.text(d, title, tx + 2, y + 2, (4, 6, 40, 255), sc_title, None); font.text(d, title, tx, y, (255, 226, 120, 255), sc_title, None)
            y += 7 * sc_title + gap; rx = x0 + (w - font.width(row, sc_opt)) // 2
            font.text(d, row, rx + 2, y + 2, (4, 6, 40, 255), sc_opt, None); font.text(d, row, rx, y, WHT + (255,), sc_opt, None)
            cx = rx + font.width(''.join((('> ' if k == cursor_only else '  ') + o + ' ' * spaces) for k, o in enumerate(options[:cursor_only])), sc_opt)
            font.text(d, '>', cx, y, ((255, 210, 60) if not cur else (60, 80, 200)) + (255,), sc_opt, None)
            a = np.asarray(ov).astype(np.float32); return a[..., :3], a[..., 3] / 255.0
        self.layers = [layer(0), layer(1)]
    def on(self, t): return self.t0 <= t < self.t1
    def apply(self, arr, t):
        if not self.on(t): return arr
        rgb, a = self.layers[int((t - self.t0) * 6) % 2]
        k = min(1.0, (t - self.t0) / 0.12)
        if k < 1.0:
            x0, y0, w, h = self.geo; cyp = y0 + h / 2; half = max(4, h / 2 * k); a = a.copy()
            a[:int(cyp - half)] = 0; a[int(cyp + half):] = 0
        al = a[..., None]; return arr * (1 - al) + rgb * al

class ChoiceStack(ChoiceRow):
    """19 Dec 2026 (Gemini fix list on the 18 Dec batch): ChoiceRow's look (sharp rim, bevel, blue gradient), but readable on a phone:
    3 rows stacked (centred title, then '> OPTION A' / '  OPTION B' left-aligned as one block) at ~1.6-1.8x ChoiceRow's font,
    top edge at y0 (fraction); asserts the bottom edge stays above y1. The blink + opening slit come from ChoiceRow.apply."""
    def __init__(self, title, options, t0, t1, y0=0.10, y1=0.25, sc_title=5, sc_opt=7, gap=10, ogap=8, border=6, pad=10, cursor_only=0, margin=0.08, side=18, tight=0):
        from PIL import ImageDraw as _ID
        self.t0, self.t1 = t0, t1
        rows = [('> ' if k == cursor_only else '  ') + o for k, o in enumerate(options)]
        tw = max(font.width(title, sc_title), max(font.width(r, sc_opt) for r in rows) - tight); w = tw + 2 * (border + side)
        h = 7 * sc_title + gap + len(rows) * 7 * sc_opt + (len(rows) - 1) * ogap + 2 * (border + pad)
        assert w <= FW * (1 - 2 * margin), f'choice stack too wide: {w}px'
        x0 = (FW - w) // 2; y0p = int(math.ceil(FH * y0)); assert y0p + h <= FH * y1, f'choice stack too tall: {h}px'
        self.box = (x0 / FW, y0p / FH, (x0 + w) / FW, (y0p + h) / FH); self.geo = (x0, y0p, w, h); self.sc_opt = sc_opt
        def layer(cur):
            ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = _ID.Draw(ov)
            d.rectangle([x0, y0p, x0 + w - 1, y0p + h - 1], fill=(0, 0, 0, 255))                                    # dark rim
            d.rectangle([x0 + 2, y0p + 2, x0 + w - 3, y0p + h - 3], fill=(214, 218, 232, 255))                       # light bevel
            ih = h - 2 * border; g = np.linspace(0, 1, ih)[:, None, None]
            grad = (np.array([52, 74, 210]) * (1 - g) + np.array([12, 18, 96]) * g).repeat(w - 2 * border, 1).astype(np.uint8)
            ov.paste(Image.fromarray(np.dstack([grad, np.full(grad.shape[:2], 245, np.uint8)]), 'RGBA'), (x0 + border, y0p + border))
            y = y0p + border + pad; tx = x0 + (w - font.width(title, sc_title)) // 2
            font.text(d, title, tx + 3, y + 3, (4, 6, 40, 255), sc_title, None); font.text(d, title, tx, y, (255, 226, 120, 255), sc_title, None)
            y += 7 * sc_title + gap; rx = x0 + (w - max(font.width(r, sc_opt) for r in rows) + tight) // 2
            for k, r in enumerate(rows):
                font.text(d, '  ' + r[2:], rx - tight + 3, y + 3, (4, 6, 40, 255), sc_opt, None); font.text(d, '  ' + r[2:], rx - tight, y, WHT + (255,), sc_opt, None)
                if k == cursor_only: font.text(d, '>', rx + 3, y + 3, (4, 6, 40, 255), sc_opt, None); font.text(d, '>', rx, y, ((255, 210, 60) if not cur else (60, 80, 200)) + (255,), sc_opt, None)
                y += 7 * sc_opt + ogap
            a = np.asarray(ov).astype(np.float32); return a[..., :3], a[..., 3] / 255.0
        self.layers = [layer(0), layer(1)]

class ListPanel(ChoiceRow):
    """21 Dec 2026 (fall_damage_crisis): a blue PS1 list window at FULL resolution (the 360x640 UI canvas is too coarse for 28-char rows):
    rows = [(text, rgb)], title row centred, the rest left-aligned; anchored at its top-right corner (x1, y0 fractions). rows_at(t) may
    swap a row's text/colour over time (a ticked box). Opens with ChoiceRow's slit; no cursor blink."""
    def __init__(self, rows, t0, t1, x1=0.96, y0=0.075, sc=4, gap=10, border=6, pad=12, rows_at=None):
        from PIL import ImageDraw as _ID
        self.t0, self.t1, self.rows_at = t0, t1, rows_at
        w = max(font.width(s, sc) for s, _ in rows) + 2 * (border + 16); h = len(rows) * 7 * sc + (len(rows) - 1) * gap + 2 * (border + pad)
        x0 = int(FW * x1) - w; y0p = int(FH * y0); assert x0 >= FW * 0.03, f'list panel too wide: {w}px'
        self.box = (x0 / FW, y0p / FH, (x0 + w) / FW, (y0p + h) / FH); self.geo = (x0, y0p, w, h)
        def layer(rs):
            ov = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); d = _ID.Draw(ov)
            d.rectangle([x0, y0p, x0 + w - 1, y0p + h - 1], fill=(0, 0, 0, 255)); d.rectangle([x0 + 2, y0p + 2, x0 + w - 3, y0p + h - 3], fill=(214, 218, 232, 255))
            ih = h - 2 * border; g = np.linspace(0, 1, ih)[:, None, None]
            grad = (np.array([52, 74, 210]) * (1 - g) + np.array([12, 18, 96]) * g).repeat(w - 2 * border, 1).astype(np.uint8)
            ov.paste(Image.fromarray(np.dstack([grad, np.full(grad.shape[:2], 245, np.uint8)]), 'RGBA'), (x0 + border, y0p + border))
            y = y0p + border + pad
            for k, (s, col) in enumerate(rs):
                x = x0 + (w - font.width(s, sc)) // 2 if k == 0 else x0 + border + 16
                font.text(d, s, x + 3, y + 3, (4, 6, 40, 255), sc, None); font.text(d, s, x, y, tuple(col) + (255,), sc, None); y += 7 * sc + gap
            a = np.asarray(ov).astype(np.float32); return a[..., :3], a[..., 3] / 255.0
        self._layer = layer; self._cache = {}; self.rows = rows
    def apply(self, arr, t):
        if not self.on(t): return arr
        rs = tuple(self.rows_at(t) if self.rows_at else self.rows)
        if rs not in self._cache: self._cache[rs] = self._layer(rs)
        rgb, a = self._cache[rs]; k = min(1.0, (t - self.t0) / 0.12)
        if k < 1.0:
            x0, y0, w, h = self.geo; cyp = y0 + h / 2; half = max(4, h / 2 * k); a = a.copy(); a[:int(cyp - half)] = 0; a[int(cyp + half):] = 0
        if t > self.t1 - 0.1: a = a * max(0.0, (self.t1 - t) / 0.1)
        al = a[..., None]; return arr * (1 - al) + rgb * al

# ======================= HUD cards (UI canvas 360x640) =======================
def panel(d, x0, y0, x1, y1, fill=(14, 10, 20, 225), edge=(255, 206, 84), w=2):
    d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 255)); d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], fill=fill)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=edge + (255,), width=w)
class Card:
    """a HUD card: rows = [(text, colour, scale)], centred at cx (fraction), top y (fraction); slides in 0.12 s"""
    def __init__(self, name, rows, t0, t1, cx=0.5, y=0.27, edge=GOLD, fill=(14, 10, 20, 225)):
        self.name, self.rows, self.t0, self.t1, self.cx, self.y, self.edge, self.fill = name, rows, t0, t1, cx, y, edge, fill
    def on(self, t): return self.t0 <= t < self.t1
    def draw(self, cv, t):
        if not self.on(t): return
        a = sm(seg01(t, self.t0, self.t0 + 0.12)) * (1 - sm(seg01(t, self.t1 - 0.1, self.t1)))
        w = max(font.width(s, sc) for s, _, sc in self.rows) + 24; h = sum(7 * sc + 6 for _, _, sc in self.rows) + 16
        cx = int(CW * self.cx); y0 = int(CH * self.y) - int((1 - a) * 18); x0, x1 = cx - w // 2, cx + w // 2
        if a < 0.05: return
        panel(cv.d, x0, y0, x1, y0 + h, self.fill, self.edge); y = y0 + 10
        for s, col, sc in self.rows: cv.ot(s, cx - font.width(s, sc) // 2, y, col, sc, o=1); y += 7 * sc + 6
        cv.used = True; cv.boxes.append((self.name, (x0 / CW, y0 / CH, x1 / CW, (y0 + h) / CH)))
def label_at(cv, fr, p3, s, col, sc=2, dy=0, name='label', clamp=(0.06, 0.94), ymin=0.06):
    """a floating label centred above the projected world point p3 (kept inside the frame); returns the box"""
    pr = fr.proj(p3)
    if pr is None: return None
    w = font.width(s, sc); x = int(pr[0] * CW / W - w / 2); y = int(pr[1] * CH / H) - 7 * sc + dy
    x = int(min(CW * clamp[1] - w, max(CW * clamp[0], x))); y = max(int(CH * ymin), y)
    cv.ot(s, x, y, col, sc, o=1); b = (x / CW, y / CH, (x + w) / CW, (y + 7 * sc) / CH); cv.boxes.append((name, b)); return b
def head_c(P, up=0.0):
    """centre of a pose's head (hd.human writes P['_head'])"""
    return np.asarray(P['_head'], float) + np.array([0, up, 0])

# ======================= cast helpers =======================
def cape_recolor(Q, tint):
    """the series knight with another cape colour (hero clones): every blue face -> tint (keeps the shading)"""
    tr, tg, tb = tint
    for q in Q:
        r, g, b = q['col']
        if b > r + 25 and b > g + 10:
            k = (r + g + b) / 3.0 / 110.0; q['col'] = (int(min(255, tr * k)), int(min(255, tg * k)), int(min(255, tb * k)))
    return Q
def bob_q(P, clip=True, hat=HAT_Y):
    Q = goblin_q(LT.BOB, P, hat=hat)
    if clip:
        cq = clip_in_hand(P, 'l')
        if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    return Q

# ======================= frame-level helpers =======================
def compose(fr, t, decals=(), ui=None, bigs=(), post_fx=None):
    arr = final_rgb(fr.img)
    for corners, tex, kw in decals: arr = decal(arr, fr, corners, tex, **kw)
    if post_fx is not None: arr = post_fx(arr, fr, t)
    if ui is not None: arr = ui.apply(arr)
    for b in bigs: arr = b.apply(arr, t)
    return arr
def kit_decal(dcl):
    """scenes.kit.Decal -> (corners, tex, kwargs) for decal()"""
    return (dcl.corners, dcl.tex(), dict(light=dcl.lit, front=None))

# ======================= narrator (FINAL versions, 11 Dec 2026): placement on the beats + word-pop subtitles =======================
def place_voice(slug, anchors, dur, gap=0.15, end_air=0.12, lead=0.10):
    """the clean narrator clips (projects/<slug>/audio/voice_report.json, scripts/voice_pipeline.py) placed on the picture's beats.
    anchors = {id: wanted speech start}. The first line speaks at `lead`; every next line at max(anchor, previous speech end + gap);
    the LAST line ends `end_air` before the end (it runs into frame 0 on the loop); lines that do not fit are pulled earlier, never
    closer than `gap` (house rule >= 0.08 s). Returns [(id, clip_start, clip_end, speech_start, speech_end)], or None without a voice."""
    rp = os.path.join(ROOT, 'projects', slug, 'audio', 'voice_report.json')
    if not os.path.exists(rp): return None
    clips = json.load(open(rp, encoding='utf-8'))['clips']
    ids = [os.path.splitext(os.path.basename(c['clip']))[0][3:] for c in clips]          # voice_clean/NN_<id>.wav (raw takes are named <id>.wav)
    pads = [c.get('pad', 0.08) for c in clips]; S_ = [c['dur'] - 2 * p for c, p in zip(clips, pads)]
    st = []
    for i in range(len(clips)):
        if i == 0: st.append(lead); continue
        st.append(max(anchors.get(ids[i], 0.0), st[i - 1] + S_[i - 1] + gap))
    st[-1] = max(st[-2] + S_[-2] + gap if len(st) > 1 else lead, dur - end_air - S_[-1])
    lim = dur - end_air                                                     # pull back what does not fit
    for i in range(len(st) - 1, -1, -1): st[i] = min(st[i], lim - S_[i]); lim = st[i] - gap
    if st[0] < lead - 1e-6: raise SystemExit(f'{slug}: the narration ({sum(S_):.2f} s + gaps) does not fit in {dur:.2f} s')
    return [(ids[i], round(st[i] - pads[i], 3), round(st[i] - pads[i] + clips[i]['dur'], 3), round(st[i], 3), round(st[i] + S_[i], 3))
            for i in range(len(clips))]
def _speech_edges(path, floor_db=40.0):
    """(first, last) time in a clean clip where the 10 ms RMS is within floor_db of its peak = the real first / last word edge"""
    import soundfile as sf
    x, sr = sf.read(path); x = x if x.ndim == 1 else x.mean(1); w = int(sr * 0.01)
    e = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)]); db = 20 * np.log10(e + 1e-9)
    on = np.where(db > db.max() - floor_db)[0]; return on[0] * 0.01, (on[-1] + 1) * 0.01
def place_voice_tight(slug, anchors, gap=0.15, lead=0.10, last_gap=0.35, end_air=0.12, max_air=0.15, dur0=31.0, measure=False):
    """like place_voice, but the video length follows the voice (Enes, 11 Dec 2026 evening: no padding to 31.0 s).
    Lines 1..n-1 as place_voice (anchors, >= gap apart); the LAST line starts `last_gap` after the speech end of the line before;
    the video ends `end_air` (<= max_air, frame-rounded) after the last word, so the loop runs straight into frame 0.
    Returns (placed, dur); (None, dur0) without a voice."""
    rp = os.path.join(ROOT, 'projects', slug, 'audio', 'voice_report.json')
    if not os.path.exists(rp): return None, dur0
    clips = json.load(open(rp, encoding='utf-8'))['clips']
    ids = [os.path.splitext(os.path.basename(c['clip']))[0][3:] for c in clips]
    pads = [c.get('pad', 0.08) for c in clips]; S_ = [c['dur'] - 2 * p for c, p in zip(clips, pads)]
    if measure:                                                             # the last two lines: measured word edges, not the nominal pad
        for i in (len(clips) - 2, len(clips) - 1):
            a_, b_ = _speech_edges(os.path.join(ROOT, 'projects', slug, clips[i]['clip'].replace(chr(92), '/'))); pads[i] = a_; S_[i] = b_ - a_
    st = [lead]
    for i in range(1, len(clips) - 1): st.append(max(anchors.get(ids[i], 0.0), st[i - 1] + S_[i - 1] + gap))
    st.append(st[-1] + S_[-2] + last_gap)
    e = st[-1] + S_[-1]; n = math.ceil((e + end_air) * FPS - 1e-6); dur = n / FPS
    if dur - e > max_air: st[-1] += dur - e - (end_air + 0.01)               # frame rounding: move the last line a hair later, not the end
    placed = [(ids[i], round(st[i] - pads[i], 3), round(st[i] - pads[i] + clips[i]['dur'], 3), round(st[i], 3), round(st[i] + S_[i], 3))
              for i in range(len(clips))]
    return placed, round(dur, 4)
def voice_beats(beats, placed, slug):
    """BEATS (id, start, end, note, text) -> the same with the clip start / end of the placed voice (timings.json for voice_pipeline --mix)"""
    if not placed: return beats
    pl = {p[0]: p for p in placed}; txt = voice_texts(slug); out = []
    for i, a, b, n, tx in beats:
        p = pl.get(i)
        out.append((i, p[1], p[2], n, txt.get(i, tx)) if p else (i, a, b, n, tx))
    return out
_TXT = {}
def voice_texts(slug):
    """subtitle text per line id (tools/tts/shv.py, Enes's wording)"""
    if slug not in _TXT:
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'tts')); import shv; _TXT[slug] = dict(shv.sub_text(slug))
    return _TXT[slug]
class LineY:
    """a WordPop whose height changes per narrator line (line_y = {id: y}): lines whose shots have faces low in the frame go lower"""
    def __init__(self, wp, placed, line_y):
        self.wp, self.y0 = wp, wp.y; st = [p[1] - 0.15 for p in placed] + [1e9]          # a line owns the time up to the next line's clip
        self.win = []                                                                   # y, or [(from t, y), ...] inside one line (camera moves)
        for k, p in enumerate(placed):
            if p[0] not in line_y: continue
            v = line_y[p[0]]; v = [(st[k], v)] if isinstance(v, (int, float)) else [(st[k], v[0][1])] + list(v[1:])
            for j, (a, y) in enumerate(v): self.win.append((a, v[j + 1][0] if j + 1 < len(v) else st[k + 1], y))
    def _set(self, t):
        self.wp.y = next((y for a, b, y in self.win if a <= t < b), self.y0)
    def at(self, t): self._set(t); return self.wp.at(t)
    def apply(self, arr, t): self._set(t); return self.wp.apply(arr, t)
def voice_subs(slug, placed, hil=(), sub_y=0.62, size=78, line_y=None):
    """WordPop (one word at a time, yellow + thick black outline, no box) from projects/<slug>/audio/voice_words.json
    (tools/tts/clip_words.py, word times measured on the clean clips) at the placed clip starts; None without a voice.
    line_y = {line id: y} moves single lines (faces low in those shots)"""
    wp = os.path.join(ROOT, 'projects', slug, 'audio', 'voice_words.json')
    if not placed or not os.path.exists(wp): return None
    from nightkit import look
    words = json.load(open(wp, encoding='utf-8'))
    # 19 Dec 2026: quoting marks around a phrase ('plus four percent damage') are not shown, apostrophes inside words (We'll) stay
    unq = lambda w: re.sub(r"'(?=[.,:;!?\"]*$)", '', re.sub(r"^'", '', w))
    scr = {'words': {i: [[a, b, unq(w)] + list(r) for a, b, w, *r in words[i]['words']] for i, *_ in placed if i in words}}
    wp = look.WordPop(scr, [(i, a) for i, a, *_ in placed if i in words], W, H, S, hil=tuple(w.upper() for w in hil), sub_y=sub_y, size=size)
    return LineY(wp, placed, line_y) if line_y else wp
def sub_box(subs, t):
    """screen box (fractions) of the word-pop subtitle at t, or None"""
    if subs is None: return None
    so = subs.at(t)
    if not so: return None
    im, (x0, y0) = so; return (x0 / FW, y0 / FH, (x0 + im.width) / FW, (y0 + im.height) / FH)

# ======================= thumbnail =======================
def make_thumb(mod, t, rows, out, sc=11, y=0.42, cam=None):
    """frame_clean(t) (optionally with a camera override) + a big hook text centred in the 4:5-safe middle 60 % band"""
    arr = mod.frame_clean(t, cam=cam) if cam is not None else mod.frame_clean(t)
    rgb, a, box = big_text_layer(rows, sc, int(FH * y), outline=sc + 3)
    assert 0.2 <= box[1] and box[3] <= 0.8, f'thumbnail text outside the middle 60 % band: {box}'
    arr = arr * (1 - a[..., None]) + rgb * a[..., None]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(out); return out, box

# ======================= QA =======================
def popup_gaps(popups, min_gap=0.8):
    """popups = [(name, t0, t1)]: report pairs closer than min_gap (Enes's rule: >= 0.8 s between two popups)"""
    bad = []; P_ = sorted(popups, key=lambda p: p[1])
    for a, b in zip(P_, P_[1:]):
        if b[1] - a[2] < min_gap - 1e-6: bad.append(f'{a[0]} ends {a[2]:.2f} s, {b[0]} starts {b[1]:.2f} s (gap {b[1] - a[2]:.2f} s)')
    return bad
def qa_run(mod, step=4):
    """face boxes vs every 2D box, near-plane distance, popup gaps, question band, bottom UI zone"""
    issues = []
    for p in popup_gaps(mod.POPUPS): issues.append((0.0, 'popup', p))
    a_, b_ = (int(x) for x in os.environ.get('FRAMES', f'0:{mod.N}').split(':'))        # 26 Dec 2026: FRAMES=a:b -> ranges in parallel
    for f in range(a_, min(b_, mod.N), step):
        t = f / FPS; fr, info = mod.qa_frame(t)
        bx = [(nm, b) for nm, b in info.get('boxes', []) if b is not None]
        for nm, b in bx:
            if nm == 'subtitle':
                for nm2, b2 in bx:
                    if nm2 != 'subtitle' and _hit(b, b2): issues.append((t, 'overlap', f'subtitle over {nm2}'))
        for nm, b in info.get('boxes', []):
            if b is None: continue
            if nm.startswith('3D '): continue                                     # a 3D decal's screen box: only for the subtitle check
            if b[3] > 0.85 and nm != 'thumb': issues.append((t, 'bottom', f'{nm} in the bottom 15 % UI zone'))
            for who, c, r in info.get('heads', []):
                if not fr.depth_ok(c, 1.15): continue
                fb = face_box(fr, c, r)
                if fb is not None and _hit(b, fb): issues.append((t, 'face', f'{nm} over the {who} face'))
        for who, Q in info.get('near', []):
            d_ = near_dist(fr, Q)
            if d_ < info.get('near_min', 0.5): issues.append((t, 'near', f'{who} {d_:.2f} m from the lens'))
    qb = getattr(mod, 'QUESTION', None)
    if qb is not None:
        lo, hi = (0.10, 0.25) if isinstance(qb, ChoiceStack) else (0.18, 0.22)       # 19 Dec 2026: the stacked box lives in 10-25 % (Gemini fix list)
        y0, y1 = qb.box[1], qb.box[3]; print(f'closing question box y {y0:.3f}-{y1:.3f} (band {lo:.2f}-{hi:.2f})')
        if not (lo <= y0 and y1 <= hi): issues.append((qb.t0, 'question', f'closing question outside {lo:.0%}-{hi:.0%} ({y0:.3f}-{y1:.3f})'))
    win_ = {}
    for t, k, m in issues:
        key = (k, m.split(' m from')[0].rsplit(' ', 1)[0] if k == 'near' else m); w = win_.setdefault(key, [t, t, 0, m]); w[1] = t; w[2] += 1
    for (k, _), (a, b, n_, m) in sorted(win_.items(), key=lambda kv: kv[1][0]): print(f'{k:8s} {a:6.2f}-{b:6.2f}s {n_:4d} checks  {m}')
    print('QA issue windows:', len(win_)); return win_

# ======================= runner =======================
def run(mod, prefix, slug):
    if len(sys.argv) > 1 and sys.argv[1] == 'timings':
        print('wrote', mod.write_timings_file()); sys.exit()
    if os.environ.get('PART') == 'qa':
        qa_run(mod, int(os.environ.get('STEP', '4'))); sys.exit()
    if os.environ.get('PART') == 'sting':                     # 12 Dec 2026: the 0.0 s hard SFX (voice_pipeline --sting, not ducked)
        print(mod.build_sting(os.path.join(OUT, f'{prefix}_sting.wav'))); sys.exit()
    if os.environ.get('PART') == 'thumb':
        print(mod.thumbnail(os.path.join(RENDERS, slug, 'thumbnail.png'))); sys.exit()
    D.run(mod, prefix)
