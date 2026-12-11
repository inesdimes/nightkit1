"""PRISON TALLY WALL - a pale scratched plaster patch on the cell wall: rows of tally marks + DAY 999 (Insert Disc 2, 10 Dec 2026;
scenes/dungeon_prison). The marks and the text are ONE 2D decal (thin 3D scratches vanish at 180x320); the patch is geometry.
    from assets.prison_tally_wall import tally_patch, tally_corners, decal, LABEL
    tally_patch(c, n, w=1.5, h=1.1)        # c = patch centre ON the wall, n = wall normal (towards the viewer)
    tally_corners(c, n, w, h)              # TL, TR, BR, BL (world)
    decal(c, n, w, h, groups=26)           # a ready scenes.kit.Decal: `groups` bundles of 4 + 1 strike, then DAY 999"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd
from nightkit.textures import tag
LABEL = ('DAY 999',)
PLASTER = (124, 128, 120); PLASTER_D = (100, 104, 98); SCRATCH = (34, 38, 34)
def tally_patch(c, n, w=1.5, h=1.1):
    c = np.asarray(c, float); n = hd.nz(np.asarray(n, float)); Q = []
    for k, (dx, dy, sw, sh, col) in enumerate(((0, 0, 1.0, 1.0, PLASTER), (-0.38, 0.32, 0.3, 0.22, PLASTER_D), (0.4, -0.35, 0.28, 0.2, PLASTER_D))):
        up = np.array([0, 1.0, 0]); r = hd.nz(np.cross(up, n))
        Q += hd.decal(c + r * dx * w + up * dy * h, n, up, w * sw, h * sh, col, lift=0.004 + 0.002 * k)
    return tag(Q, 'canvas')
def tally_corners(c, n, w=1.5, h=1.1):
    from scenes.kit import plate
    return plate(np.asarray(c, float) + hd.nz(np.asarray(n, float)) * 0.012, n, w * 0.94, h * 0.9)
def tally_image(groups=26, size=(300, 220)):
    """the scratches: bundles of IIII + a diagonal strike, slightly wobbly, rows that get messier lower down"""
    im = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(9)
    gx, gy, x0, y0, per_row = 44, 38, 14, 16, 6
    for g in range(groups):
        cx = x0 + (g % per_row) * gx; cy = y0 + (g // per_row) * gy
        if cy + 30 > size[1] - 66: break
        for k in range(4):
            x = cx + k * 7 + r.integers(-1, 2); d.line([(x, cy + r.integers(0, 3)), (x + r.integers(-2, 3), cy + 26)], fill=SCRATCH + (255,), width=3)
        d.line([(cx - 4, cy + 22), (cx + 28, cy + 4)], fill=SCRATCH + (255,), width=3)
    return im
def decal(c, n, w=1.5, h=1.1, groups=26):
    from scenes.kit import Decal
    sz = (300, 220)
    return Decal(tally_corners(c, n, w, h), [(LABEL[0], (150, 20, 16), 5, sz[1] - 50)], sz, image=lambda: tally_image(groups, sz))
