"""BARNABY'S POTION STALL (THE UNRENDERED VOID, Insert Disc 2, 30 Dec 2026): a colourful wooden market stall: plank counter, red / cream scalloped awning on
four posts, a back shelf, rows of glowing red potions, two clay pots on the counter's left end.
    from assets.void_series.potion_stall import stall, W, TOP
    Q = stall(c, sag=0.0)      # c = floor centre; it faces -z (the camera side); W = width, TOP = counter height. Cut it with void_effect.corrupt(Q, n, d)"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
from scenes.kit import box, q, cyl
from assets.clay_pot import clay_pot
PI = math.pi; V = np.array
W, D, TOP, H = 2.10, 0.62, 0.92, 2.34
WOOD_A = (206, 142, 74); WOOD_B = (182, 120, 60); POST = (134, 82, 44); RED = (224, 48, 46); CREAM = (255, 238, 200); TEAL = (44, 160, 150); GOLD = (250, 204, 78)
def stall(c, pots=True):
    x, _, z = (float(v) for v in c); Q = []; x0, x1 = x - W / 2, x + W / 2; z0, z1 = z - D / 2, z + D / 2; n = 10
    for i in range(n): a, b = x0 + W * i / n, x0 + W * (i + 1) / n; Q += box(a + 0.004, b - 0.004, 0.05, TOP - 0.05, z0, z0 + 0.03, WOOD_A if i % 2 else WOOD_B, mat='wood') + box(a, b, TOP - 0.05, TOP, z0 - 0.06, z1, (226, 166, 94), top=(238, 182, 108), mat='wood')
    for i in range(8): a = x0 + W * (i + 0.5) / 8; Q += box(a - 0.095, a + 0.095, TOP - 0.34, TOP - 0.16, z0 - 0.012, z0, TEAL if i % 2 else GOLD)                                                      # painted lozenges
    for px in (x0 + 0.04, x1 - 0.04): Q += box(px - 0.035, px + 0.035, 0, H - 0.10, z0 - 0.02, z0 + 0.05, POST, mat='wood') + box(px - 0.035, px + 0.035, 0, H + 0.18, z1 + 0.28, z1 + 0.35, POST, mat='wood')
    Q += box(x0, x1, 1.40, 1.44, z1 + 0.12, z1 + 0.34, WOOD_B, mat='wood') + box(x0, x1, 0.05, H, z1 + 0.35, z1 + 0.38, (150, 98, 54), mat='wood')
    m = 12
    for i in range(m):                                                                                                                            # striped awning + scalloped valance
        a, b = x0 - 0.10 + (W + 0.2) * i / m, x0 - 0.10 + (W + 0.2) * (i + 1) / m; col = RED if i % 2 else CREAM; zf, zb = z0 - 0.30, z1 + 0.36; yf, yb = H - 0.10, H + 0.26
        for k in range(3): u, v = k / 3, (k + 1) / 3; Q.append(q([(a, yf + (yb - yf) * u, zf + (zb - zf) * u), (b, yf + (yb - yf) * u, zf + (zb - zf) * u), (b, yf + (yb - yf) * v, zf + (zb - zf) * v), (a, yf + (yb - yf) * v, zf + (zb - zf) * v)], col, mat='canvas'))
        xm = (a + b) / 2; Q.append(q([(a, yf, zf), (b, yf, zf), (b, yf - 0.13, zf), (a, yf - 0.13, zf)], col, mat='canvas')); Q.append(q([(a, yf - 0.13, zf), (b, yf - 0.13, zf), (xm, yf - 0.20, zf), (xm, yf - 0.20, zf)], hd.shade(col, 0.9), mat='canvas'))
    for i in range(9):                                                                                                                             # big glowing potions: counter + shelf
        px = x0 + 0.62 + (W - 0.76) * i / 8; Q += hd.potion((px, TOP, z0 + 0.16 + 0.13 * (i % 2)), liquid=(255, 40, 46), scale=2.05 if i % 2 else 1.75)
        if i < 8: Q += hd.potion((x0 + 0.20 + (W - 0.36) * i / 7, 1.44, z1 + 0.23), liquid=(255, 52, 60) if i % 3 else (255, 120, 40), scale=1.85)
    if pots: Q += clay_pot((x0 + 0.19, TOP, z0 + 0.20), 0.52, 0.3) + clay_pot((x0 + 0.42, TOP, z0 + 0.34), 0.44, 1.2)
    return Q
