"""CRT MONITOR STACK - three chunky retro CRTs (two side by side, one on top) with glowing green screens (Insert Disc 2,
10 Dec 2026; scenes/hud_control_room). The screens are emissive quads; what they show is a 2D decal per screen.
    from assets.crt_monitor_stack import crt_stack, screen_corners, decals, light, SCREENS
    crt_stack(c, yaw=0.0, t=0.0, s=1.0)        # c = floor/desk point under the stack; screens face local +z; ~1.1 m wide, 0.95 m tall
    screen_corners(c, yaw, s)                  # [TL, TR, BR, BL] x 3 (bottom-left, bottom-right, top)
    decals(c, yaw, s, texts=SCREENS)           # ready scenes.kit.Decals (green pixel text on the screens)"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
CASE = (178, 170, 150); CASE_D = (140, 134, 118); BEZEL = (46, 46, 44); SCR = (30, 120, 60); SCR_L = (60, 190, 90)
SCREENS = (('HERO HP', '1/100'), ('BOSS', 'PHASE 3'), ('SAVE?', 'NO SAVE'))
UNITS = [((-0.28, 0.0, 0.0), 0.27), ((0.28, 0.0, 0.0), 0.27), ((0.0, 0.5, -0.04), 0.25)]      # (offset, half width)
def _unit(L, R, o, hw, t, k, s):
    Q = []; hh = hw * 0.85; dep = hw * 1.1
    cx, cy, cz = o; base = np.array([cx, cy + hh, cz])
    Q += tag(hd.bx(L(base), R, (hw * s, hh * s, dep * 0.5 * s), CASE), None)
    Q += tag(hd.bx(L(base + np.array([0, -0.02, -dep * 0.85])), R, (hw * 0.7 * s, hh * 0.72 * s, dep * 0.45 * s), CASE_D), None)     # the tube's back
    Q += hd.bx(L(base + np.array([0, 0.02, dep * 0.5 + 0.004])), R, (hw * 0.86 * s, hh * 0.78 * s, 0.006 * s), BEZEL)
    f = 0.85 + 0.15 * math.sin(t * 9 + k * 2.3) * math.sin(t * 2.1 + k)
    col = tuple(int(v * f) for v in (SCR_L if k == 2 else SCR))
    Q += hd.bx(L(base + np.array([0, 0.02, dep * 0.5 + 0.012])), R, (hw * 0.76 * s, hh * 0.66 * s, 0.003 * s), col, emit=True)
    Q += hd.bx(L(base + np.array([hw * 0.7, -hh * 0.82, dep * 0.5 + 0.01])), R, (0.018 * s, 0.012 * s, 0.006 * s), (255, 60, 40), emit=True)   # power LED
    return Q
def crt_stack(c, yaw=0.0, t=0.0, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    for k, (o, hw) in enumerate(UNITS): Q += _unit(L, R, o, hw, t, k, s)
    return Q
def screen_corners(c, yaw=0.0, s=1.0):
    c = np.asarray(c, float); R = hd.Ry(yaw); L = lambda p: c + R @ (np.asarray(p, float) * s); out = []
    for o, hw in UNITS:
        hh = hw * 0.85; dep = hw * 1.1; m = np.array([o[0], o[1] + hh + 0.02, o[2] + dep * 0.5 + 0.017]); w, h = hw * 0.74, hh * 0.62
        out.append([L(m + (w, h, 0)), L(m + (-w, h, 0)), L(m + (-w, -h, 0)), L(m + (w, -h, 0))])   # reader's left = local +x
    return out
def _scan(size):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, size[1], 4): d.line([(0, y), (size[0], y)], fill=(0, 40, 10, 70))
    return im
def decals(c, yaw=0.0, s=1.0, texts=SCREENS):
    from scenes.kit import Decal, rows_centered
    return [Decal(cs, rows_centered(tx, (80, 56), (170, 255, 170), 2, gap=5), (80, 56), lit=False, image=_scan((80, 56)))
            for cs, tx in zip(screen_corners(c, yaw, s), texts)]
def light(c, yaw=0.0, s=1.0):
    c = np.asarray(c, float); return [(tuple(c + hd.Ry(yaw) @ np.array([0, 0.55 * s, 0.7 * s])), (80, 255, 120), 1.0)]
