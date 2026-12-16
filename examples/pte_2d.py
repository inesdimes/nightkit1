"""PUNCH - TRUE ENDING: the two 2D acts (Insert Disc 2, 16 Dec 2026).
boot (0-10 s): dark blue-black PS1 screen, a pulsing memory card icon, MEMORY CARD (SLOT 1) / LOADING SAVE FILE: "PUNCH" / PLAYTIME: TOO SHORT.
disc2 (165-182 s): velvet black, a warm golden spark grows into a shimmering disc ring, WAIT... -> PLEASE INSERT DISC 2 /
[ TRUE ENDING UNLOCKED ], then a golden-white bloom that the meadow fades in from."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
from pte_common import _gauss

_BG = {}
def _grad(top, bot):
    k = (top, bot)
    if k not in _BG:
        y = np.linspace(0, 1, FH)[:, None, None]; _BG[k] = (np.asarray(top, np.float32) * (1 - y) + np.asarray(bot, np.float32) * y) * np.ones((1, FW, 1), np.float32)
    return _BG[k].copy()
def _halo(arr, cx, cy, r, col, k):
    g = _gauss(r); h = g.shape[0] // 2; x0, y0 = int(cx) - h, int(cy) - h
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(FW, x0 + g.shape[1]), min(FH, y0 + g.shape[0])
    if xb <= xa or yb <= ya: return arr
    arr[ya:yb, xa:xb] += g[ya - y0:yb - y0, xa - x0:xb - x0, None] * np.asarray(col, np.float32) * k
    return arr
# ---- the memory card icon (pixel art, 30 x 38 px, drawn x6)
CARD = ["..XXXXXXXXXXXXXXXXXXXXXXX.....",
        ".XggggggggggggggggggggggggX....",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGgX...",
        "XgGdGdGdGdGdGdGdGdGdGdGdGGGgX..",
        "XgGdGdGdGdGdGdGdGdGdGdGdGGGGgX.",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGwwwwwwwwwwwwwwwwwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwwwwwwwwwwwwwGGgX",
        "XgGGwwwbbbbbbbbbbbbbbbbbwwwGGgX",
        "XgGGwwwwwwwwwwwwwwwwwwwwwwwGGgX",
        "XgGGwwwbbbbbbbbbbbbbwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwwwwwwwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwhhwhhwwwwwwwGGgX",
        "XgGGwwwwwwwwwwhhhhhhhwwwwwwGGgX",
        "XgGGwwwwwwwwwwhhhhhhhwwwwwwGGgX",
        "XgGGwwwwwwwwwwwhhhhhwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwwhhhwwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwwwhwwwwwwwwwGGgX",
        "XgGGwwwwwwwwwwwwwwwwwwwwwwwGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGGGGGGGGGGGGGGGGGGGGGGGgX",
        "XgGGGGGddddddddddddddddddGGGGgX",
        "XgGGGGGdGGGGGGGGGGGGGGGGdGGGgX.",
        "XgGGGGGdGGGGGGGGGGGGGGGGdGGgX..",
        "XggggggggggggggggggggggggggX...",
        ".XXXXXXXXXXXXXXXXXXXXXXXXXX...."]
PAL = {'X': (20, 22, 34), 'g': (118, 120, 134), 'G': (168, 170, 182), 'd': (98, 100, 114), 'w': (236, 234, 226), 'b': (150, 160, 200), 'h': (236, 120, 110)}
_CARD = None
def card_img():
    global _CARD
    if _CARD is None:
        h = len(CARD); w = max(len(r) for r in CARD); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); px = im.load()
        for y, r in enumerate(CARD):
            for x, c in enumerate(r):
                if c in PAL: px[x, y] = PAL[c] + (255,)
        _CARD = im.resize((w * 7, h * 7), Image.NEAREST)
    return _CARD
def paste(arr, im, cx, cy, alpha=1.0, lift=1.0):
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    al = a[..., 3:4] / 255.0 * alpha; arr[y0:y0 + h, x0:x0 + w] = arr[y0:y0 + h, x0:x0 + w] * (1 - al) + a[..., :3] * lift * al
    return arr
# ======================= BOOT (0-10 s) =======================
T_L1, T_L2, T_BAR, T_L3 = 0.9, 2.3, 3.7, 5.6
L2 = 'LOADING SAVE FILE: "PUNCH"'
def boot(t):
    arr = _grad((10, 13, 34), (2, 3, 12))
    a_in = sm(seg01(t, 0.0, 1.0)); pulse = 0.5 + 0.5 * math.sin(t * 2 * PI / 2.4)
    cx, cy = FW / 2, FH * 0.36
    arr = _halo(arr, cx, cy, 120, (60, 80, 160), 0.5 * a_in * (0.6 + 0.4 * pulse))
    arr = _halo(arr, cx, cy, 70, (255, 214, 150), 0.22 * a_in * pulse)
    arr = paste(arr, card_img(), cx, cy + 3 * math.sin(t * 1.4), a_in, 0.9 + 0.15 * pulse)
    cv = Canvas()
    card(cv, [('MEMORY CARD (SLOT 1)', (236, 236, 246), 2, 196)], sm(seg01(t, T_L1, T_L1 + 0.5)))
    n = int(max(0.0, t - T_L2) * 20); s = L2[:n]
    if s: x = CW // 2 - font.width(L2, 2) // 2; cv.ot(s, x, 218, (180, 196, 255), 2, o=1)
    u = seg01(t, T_BAR, T_L3 - 0.2)
    if t >= T_BAR:
        x0, x1 = CW // 2 - 90, CW // 2 + 90; y = 242; d = cv.d; cv.used = True
        d.rectangle([x0 - 2, y - 2, x1 + 2, y + 6], fill=(0, 0, 0, 255), outline=(150, 160, 210, 255))
        d.rectangle([x0, y, x0 + int((x1 - x0) * u), y + 4], fill=(120, 170, 255, 255))
    if t >= T_L3:
        a = sm(seg01(t, T_L3, T_L3 + 0.9)); card(cv, [('PLAYTIME: TOO SHORT', (255, 214, 140), 2, 262)], a)
    arr = cv.apply(arr)
    return arr
# ======================= DISC 2 (165-182 s, local 0-17) =======================
D0 = 165.0
T_SPARK, T_RING, T_WAIT, T_INS, T_BLOOM, T_WHITE = 1.5, 2.3, 3.0, 8.0, 13.6, 16.0
WARM = (255, 246, 222)
def ring_layer(r, th, t, bright):
    """a disc seen face-on: soft gold annulus with a slowly turning rainbow sheen + two bright highlight arcs"""
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32); cx, cy = FW / 2, FH * 0.42
    dx, dy = xx - cx, yy - cy; rr = np.sqrt(dx * dx + dy * dy); ang = np.arctan2(dy, dx)
    inner = max(4.0, r * 0.2); m = np.clip((rr - inner) / 3.0, 0, 1) * np.clip((r - rr) / 3.0, 0, 1)
    edge = np.exp(-((rr - r) / (th * 0.25)) ** 2) + 0.6 * np.exp(-((rr - inner) / 3.0) ** 2)
    sheen = 0.5 + 0.5 * np.cos(2 * (ang - t * 0.6)); hue = (ang / (2 * PI) + t * 0.05) % 1.0
    rain_ = np.stack([0.5 + 0.5 * np.cos(2 * PI * (hue + k / 3)) for k in range(3)], -1)
    base = np.asarray((255, 210, 120), np.float32) * 0.55 + rain_ * 90 * sheen[..., None]
    col = base * (0.35 + 0.65 * sheen[..., None] ** 3) * m[..., None] * 0.75 + np.asarray((255, 236, 190), np.float32) * edge[..., None] * 0.9
    return col * bright
def disc2(t):
    lt = t - D0; arr = np.zeros((FH, FW, 3), np.float32) + np.asarray((3, 2, 7), np.float32)
    cx, cy = FW / 2, FH * 0.42
    if lt >= T_SPARK:
        a = sm(seg01(lt, T_SPARK, T_SPARK + 0.5)); tw = 0.75 + 0.25 * math.sin(lt * 9)
        r_sp = 8 + 30 * sm(seg01(lt, T_SPARK, T_RING + 1.0))
        arr = _halo(arr, cx, cy, r_sp, (255, 214, 130), 2.2 * a * tw)
        arr = _halo(arr, cx, cy, 4, (255, 250, 230), 3.0 * a)
    if lt >= T_RING:
        g = sm(seg01(lt, T_RING, T_RING + 3.2)); r = 20 + 160 * g + 900 * sm(seg01(lt, T_BLOOM, T_WHITE)) ** 2
        bright = (0.4 + 0.6 * g) * (1.0 + 1.5 * sm(seg01(lt, T_BLOOM, T_WHITE)))
        arr += ring_layer(r, 26, lt, bright)
        arr = _halo(arr, cx, cy, 110 + 140 * g, (255, 200, 120), 0.35 * g)
    cv = Canvas()
    card(cv, [('WAIT...', (255, 236, 196), 4, 236)], sm(seg01(lt, T_WAIT, T_WAIT + 0.6)) * (1 - sm(seg01(lt, T_INS - 0.6, T_INS - 0.1))))
    a = sm(seg01(lt, T_INS, T_INS + 0.6)) * (1 - sm(seg01(lt, T_BLOOM + 0.4, T_BLOOM + 1.4)))
    if a > 0:
        card(cv, [('PLEASE INSERT DISC 2', (250, 250, 255), 3, 228)], a)
        a2 = sm(seg01(lt, T_INS + 1.0, T_INS + 1.6)) * (1 - sm(seg01(lt, T_BLOOM + 0.4, T_BLOOM + 1.4)))
        card(cv, [('[ TRUE ENDING UNLOCKED ]', (255, 206, 96), 2, 262)], a2)
    arr = cv.apply(arr)
    w = sm(seg01(lt, T_BLOOM + 0.6, T_WHITE))
    if w > 0: arr = arr * (1 - w) + np.asarray(WARM, np.float32) * w
    return arr
