"""Sign pictures for OAKHAVEN (pixel font text + pixel icons), RGBA PIL images drawn on the boards as decals."""
import numpy as np
from PIL import Image, ImageDraw
from nightkit import font

def _weather(im, seed, k=0.08):
    """sun-bleached / chipped paint: a few pixels pulled towards the board colour"""
    a = np.asarray(im).astype(np.float32); r = np.random.default_rng(seed); m = r.random(a.shape[:2]) < k
    a[m, :3] = a[m, :3] * 0.55 + np.array([120, 86, 56]) * 0.45
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def text_board(lines, size, bg=(118, 82, 52), fg=(236, 214, 160), border=(70, 46, 30), seed=1):
    """lines = [(text, scale)] centred top to bottom"""
    im = Image.new('RGBA', size, bg + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size[0] - 1, size[1] - 1], outline=border + (255,), width=2)
    for y in range(4, size[1] - 2, 5): d.line([(2, y), (size[0] - 3, y)], fill=tuple(int(c * 0.9) for c in bg) + (255,))   # plank seams
    hs = [7 * sc for _, sc in lines]; gap = 4; tot = sum(hs) + gap * (len(lines) - 1); y = (size[1] - tot) // 2
    for (s, sc), h in zip(lines, hs):
        font.check(s); x = (size[0] - font.width(s, sc)) // 2
        font.text(d, s, x, y, fg + (255,), sc, shadow=(40, 26, 18, 255)); y += h + gap
    return _weather(im, seed)

def icon_board(kind, size=(40, 40), bg=(120, 84, 54), seed=2):
    """hanging shop sign: sword | potion | bread | slime"""
    im = Image.new('RGBA', size, bg + (255,)); d = ImageDraw.Draw(im); W, H = size
    d.rectangle([0, 0, W - 1, H - 1], outline=(66, 44, 28, 255), width=2)
    if kind == 'sword':
        d.line([(W // 2, 6), (W // 2, H - 14)], fill=(214, 220, 228, 255), width=3)
        d.line([(W // 2 - 7, H - 14), (W // 2 + 7, H - 14)], fill=(196, 150, 60, 255), width=3)
        d.line([(W // 2, H - 13), (W // 2, H - 6)], fill=(90, 60, 40, 255), width=3)
        d.point([(W // 2 - 1, 7)], fill=(255, 255, 255, 255))
    elif kind == 'potion':
        d.rectangle([W // 2 - 3, 6, W // 2 + 3, 12], fill=(160, 120, 80, 255))
        d.ellipse([W // 2 - 10, 12, W // 2 + 10, H - 6], fill=(70, 200, 120, 255), outline=(30, 60, 40, 255))
        d.ellipse([W // 2 - 6, 16, W // 2 - 2, 22], fill=(200, 255, 220, 255))
    elif kind == 'bread':
        d.ellipse([6, H // 2 - 8, W - 6, H // 2 + 8], fill=(212, 150, 76, 255), outline=(120, 74, 36, 255))
        for k in range(3): d.line([(12 + k * 7, H // 2 - 5), (16 + k * 7, H // 2 + 3)], fill=(244, 200, 130, 255), width=2)
    elif kind == 'slime':
        u = W / 40.0; P = lambda x, y: (int(round(x * u)), int(round(y * u)))
        d.ellipse([P(7, 12), P(33, 34)], fill=(90, 200, 230, 255), outline=(30, 70, 90, 255))
        d.rectangle([P(7, 27), P(33, 34)], fill=(90, 200, 230, 255))
        d.line([P(7, 34), P(33, 34)], fill=(30, 70, 90, 255))
        e = max(1, int(round(2 * u)))
        d.line([P(14, 22), P(17, 22)], fill=(20, 30, 40, 255), width=e); d.line([P(23, 22), P(26, 22)], fill=(20, 30, 40, 255), width=e)
        if W >= 32: font.text(d, 'Z', W - 12, 3, (240, 240, 255, 255), 1, shadow=None)
    return _weather(im, seed, 0.05)

def inn_board():
    im = text_board([('THE SLEEPY', 1), ('SLIME INN', 2)], (160, 36), bg=(60, 74, 96), fg=(240, 226, 170), border=(36, 40, 52), seed=5)
    ic = icon_board('slime', (22, 22), bg=(60, 74, 96), seed=6)
    im.alpha_composite(ic, (4, 7)); im.alpha_composite(ic, (134, 7)); return im
