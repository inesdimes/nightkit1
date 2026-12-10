"""GOBLIN CLIPBOARD + HARD HAT - Goblin Bob's foreman kit (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift).
Reuses the approved Loading Tips pieces (examples/loading_tips.py: clipboard, clipboard_quad, the hat inside goblin_parts) and adds:
    checklist_tex(items, marks, crossed=None)   # RGBA paper texture of the night-shift checklist (for a 2D decal on the board)
    hard_hat(P, col, R=None, c=None)            # a hard hat on its own (any colour), on the head or at (R, c) when it flies off
    pencil(grip, d)                             # Bob's yellow pencil"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, font
import loading_tips as LT
PI = math.pi
clipboard = LT.clipboard; clipboard_quad = LT.clipboard_quad
HAT_Y = LT.HAT_Y; HAT_W = LT.HAT_W
NIGHT_LIST = ('SWEEP POTS', 'FIX CRATES', 'WALL CHICKEN', 'TAPE STEVE', 'RESET EVERYTHING')
def checklist_tex(items=NIGHT_LIST, marks=(), crossed=None, cross_u=1.0, size=(120, 160)):
    """marks = indices with a tick; crossed = index whose box gets an X drawn (cross_u 0..1 = how much of the X is drawn)"""
    im = Image.new('RGBA', size, (236, 230, 206, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size[0] - 1, 15], fill=(200, 60, 40, 255)); font.text(d, 'NIGHT SHIFT', (size[0] - font.width('NIGHT SHIFT')) // 2, 4, (255, 240, 220), 1, None)
    for i, s in enumerate(items):
        y = 26 + i * 26; d.rectangle([6, y, 16, y + 10], outline=(40, 30, 30, 255), width=1)
        for k, line in enumerate(_wrap(s, 15)): font.text(d, line, 22, y + 2 + k * 9, (40, 34, 40), 1, None)
        if i in marks: d.line([(7, y + 5), (10, y + 9), (16, y - 2)], fill=(30, 120, 50, 255), width=2)
        if crossed == i and cross_u > 0:
            u1 = min(1.0, cross_u * 2); u2 = max(0.0, cross_u * 2 - 1)
            d.line([(5, y - 1), (5 + 13 * u1, y - 1 + 13 * u1)], fill=(200, 30, 30, 255), width=2)
            if u2 > 0: d.line([(18, y - 1), (18 - 13 * u2, y - 1 + 13 * u2)], fill=(200, 30, 30, 255), width=2)
    return im
def _wrap(s, n):
    out = []; cur = ''
    for w in s.split(' '):
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + ([cur] if cur else [])
def hard_hat(P, col=HAT_Y, R=None, c=None):
    Rh = P['_RH'] if R is None else R; hc = P['_head'] if c is None else np.asarray(c, float); k = P['_hk']; Q = []
    def Lh(x, y, z): return hc + Rh @ np.array((x * k, y * k, z * k))
    Q += hd.ellip(tuple(Lh(0, 0.058, -0.004)), Rh, (0.1 * k, 0.088 * k, 0.112 * k), 12, 5, col, v1=PI * 0.5, colfn=lambda i, j, cl: hd.shade(col, 0.86) if i % 6 == 0 else col)
    Q += hd.lathe(tuple(Lh(0, 0.052, 0.0)), Rh, [(0.122 * k, 0.0), (0.118 * k, 0.012 * k)], 14, hd.shade(col, 0.92))
    Q += hd.limb(tuple(Lh(0, 0.146, -0.07)), tuple(Lh(0, 0.146, 0.07)), 0.012 * k, 0.012 * k, hd.shade(col, 0.82), n=5, m=1)
    return [q for q in Q if q]
def pencil(grip, d):
    g = np.asarray(grip, float); d = hd.nz(d)
    return hd.limb(tuple(g - d * 0.04), tuple(g + d * 0.08), 0.008, 0.008, (240, 200, 60), n=5, m=1) + hd.limb(tuple(g + d * 0.08), tuple(g + d * 0.1), 0.008, 0.001, (60, 50, 40), n=5, m=1)
