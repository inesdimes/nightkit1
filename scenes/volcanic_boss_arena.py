"""VOLCANIC BOSS ARENA - modular set (Insert Disc 2, 21 Dec 2026; first used by examples/cheese_pause_dialogue.py).
Palette: CRIMSON / rust-red volcanic rock + bright orange-yellow lava (NOT the purple basalt of obsidian_lava_bridge): a round
fighting floor of cracked dark-red flagstones with glowing magma seams, ringed by a lava moat; a jagged crimson cliff wall behind it
with two lava falls, rock spires, hanging chains + braziers, and on the right a small glowing green STAFF EXIT door in the rock
(the boss's way out). Embers rise all the time. pause() gives the cool blue PAUSED grade used while the game is frozen.

World: floor y = 0, arena centre C = (0, 0, ZC), radius R_FLOOR; the moat ring R_FLOOR .. R_MOAT at y = LAVA_Y; back cliff ~ z = ZB.
    import scenes.volcanic_boss_arena as VA
    VA.static() / VA.dynamic(t) / VA.lights(t) / VA.FOG / VA.FOG_RANGE / VA.AMBIENT / VA.DECALS / VA.CAMS['9x16'][...]
    VA.EXIT_C / VA.EXIT_N (the STAFF EXIT door: centre on the floor + facing), VA.pause_grade(arr, k) (k 0..1 blue freeze tint)
Stills: python tools/scene_catalog.py volcanic_boss_arena"""
import math
import numpy as np
from nightkit import fx
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'volcanic_boss_arena'
PALETTE = 'crimson / rust-red volcanic rock + bright orange-yellow lava, glowing magma seams, green STAFF EXIT door'
FL_A = (92, 40, 34); FL_B = (78, 32, 28); FL_C = (104, 48, 38); SEAM = (255, 120, 30)
ROCK = (122, 46, 34); ROCK_D = (90, 32, 26); ROCK_L = (146, 62, 44); SPIRE = (70, 26, 22)
LAVA_HOT = (255, 214, 90); LAVA = (255, 136, 30); LAVA_D = (214, 70, 20); CRUST = (80, 24, 16)
IRON = (54, 40, 38); EXIT_G = (110, 255, 140); EXIT_F = (30, 70, 40)
FOG = (60, 14, 8); FOG_RANGE = (16.0, 44.0); AMBIENT = 0.34
ZC = 4.0; R_FLOOR = 6.2; R_MOAT = 8.4; LAVA_Y = -0.55; ZB = 12.5
EXIT_C = np.array([6.3, 0.0, 6.6]); EXIT_YAW = -PI / 2 - 0.45; EXIT_N = np.array([-math.cos(0.45), 0.0, -math.sin(0.45)])  # faces the arena
EXIT_W, EXIT_H = 1.5, 2.6

def _h(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def floor():
    """round floor of irregular flagstones (polar tiles) with bright seams between them"""
    Q = []; rings = [0.0, 1.4, 2.7, 3.9, 5.1, R_FLOOR]
    for i, (r0, r1) in enumerate(zip(rings[:-1], rings[1:])):
        n = max(6, int(2 * PI * r1 / 1.25)); off = _h(i, 3) * 2 * PI / n
        for j in range(n):
            a0 = off + 2 * PI * j / n; a1 = off + 2 * PI * (j + 1) / n; g = 0.035                               # gap -> the seam shows
            ra, rb = r0 + (g if r0 > 0 else 0), r1 - g; aa, ab = a0 + g / max(r1, 0.5), a1 - g / max(r1, 0.5)
            P = [(ra * math.sin(aa), 0.0, ZC + ra * math.cos(aa)), (rb * math.sin(aa), 0.0, ZC + rb * math.cos(aa)),
                 (rb * math.sin(ab), 0.0, ZC + rb * math.cos(ab)), (ra * math.sin(ab), 0.0, ZC + ra * math.cos(ab))]
            k = _h(i * 31 + j, 1); col = FL_C if k > 0.8 else (FL_A if (i + j) % 2 else FL_B)
            Q.append(q(P, col, mat='stone'))
    for k in range(8):                                                   # glow under the seams: 8 wedge quads (a single big quad clipped badly)
        a0, a1 = 2 * PI * k / 8, 2 * PI * (k + 1) / 8
        Q.append(q([(0.0, -0.02, ZC), (R_FLOOR * math.sin(a0), -0.02, ZC + R_FLOOR * math.cos(a0)), (R_FLOOR * math.sin(a1), -0.02, ZC + R_FLOOR * math.cos(a1)), (0.0, -0.02, ZC)], (200, 80, 22), emit=True))
    n = 28                                                                                   # the floor's rim wall down to the moat
    for j in range(n):
        a0, a1 = 2 * PI * j / n, 2 * PI * (j + 1) / n
        Q.append(q([(R_FLOOR * math.sin(a0), 0.0, ZC + R_FLOOR * math.cos(a0)), (R_FLOOR * math.sin(a1), 0.0, ZC + R_FLOOR * math.cos(a1)),
                    (R_FLOOR * math.sin(a1), LAVA_Y - 0.4, ZC + R_FLOOR * math.cos(a1)), (R_FLOOR * math.sin(a0), LAVA_Y - 0.4, ZC + R_FLOOR * math.cos(a0))], ROCK_D, mat='rock'))
    return Q
def cliff():
    """jagged crimson rock wall behind the arena (an arc), two lava-fall notches, spires"""
    Q = []; n = 22
    for j in range(n):
        a0 = -2.1 + 4.2 * j / n; a1 = -2.1 + 4.2 * (j + 1) / n; R = R_MOAT + 1.6
        for k, (y0, y1) in enumerate(((LAVA_Y - 0.5, 2.2), (2.2, 4.8), (4.8, 7.6), (7.6, 9.6 + 2.0 * _h(j, 7)))):
            d0 = 0.5 * (_h(j * 5 + k, 2) - 0.5); d1 = 0.5 * (_h(j * 5 + k + 1, 2) - 0.5)
            P = [(R * math.sin(a0), y0, ZC + R * math.cos(a0)), (R * math.sin(a1), y0, ZC + R * math.cos(a1)),
                 ((R + d1) * math.sin(a1), y1, ZC + (R + d1) * math.cos(a1)), ((R + d0) * math.sin(a0), y1, ZC + (R + d0) * math.cos(a0))]
            col = ROCK_L if _h(j + k * 3, 4) > 0.75 else (ROCK if (j + k) % 2 else ROCK_D)
            Q.append(q(P[::-1], col, mat='rock'))
    for x, z, h, r in ((-6.0, 12.0, 11.0, 0.9), (6.8, 11.0, 9.5, 0.8), (-9.5, 7.5, 8.0, 0.8), (9.6, 4.0, 7.0, 0.7), (-3.0, 13.6, 13.0, 1.0), (3.5, 13.8, 12.0, 0.9)):
        Q += kit.cyl((x, 0, z), r, LAVA_Y - 0.5, h, 5, SPIRE, top=ROCK_D, mat='rock')
        Q += kit.cyl((x, 0, z), r * 0.55, h, h + 1.4, 5, SPIRE, top=ROCK_D, mat='rock')
    return Q
def exit_door():
    """a little green-lit STAFF EXIT door set into a rock block on the right (decal text on the lintel plate)"""
    c = EXIT_C; R = np.array([[math.cos(EXIT_YAW), 0, math.sin(EXIT_YAW)], [0, 1, 0], [-math.sin(EXIT_YAW), 0, math.cos(EXIT_YAW)]])
    Q = kit.obox(c + np.array([0, 1.8, 0]) - EXIT_N * 0.55, -EXIT_YAW + PI / 2, (1.5, 1.8, 0.5), ROCK_D, top=ROCK, mat='rock')
    fr = c - EXIT_N * 0.04; side = np.cross(EXIT_N, [0, 1.0, 0]); side /= np.linalg.norm(side)
    def P(u, v, d=0.0): return tuple(fr + side * u + np.array([0, v, 0]) + EXIT_N * d)
    Q.append(q([P(-EXIT_W / 2, 0), P(EXIT_W / 2, 0), P(EXIT_W / 2, EXIT_H), P(-EXIT_W / 2, EXIT_H)], EXIT_F, emit=True))           # dark green glow inside
    Q.append(q([P(-EXIT_W / 2 + 0.2, 0.0, 0.01), P(EXIT_W / 2 - 0.2, 0.0, 0.01), P(EXIT_W / 2 - 0.2, EXIT_H - 0.25, 0.01), P(-EXIT_W / 2 + 0.2, EXIT_H - 0.25, 0.01)], (60, 150, 80), emit=True))
    for u0, u1, v0, v1 in ((-EXIT_W / 2 - 0.15, -EXIT_W / 2, 0, EXIT_H + 0.15), (EXIT_W / 2, EXIT_W / 2 + 0.15, 0, EXIT_H + 0.15), (-EXIT_W / 2 - 0.15, EXIT_W / 2 + 0.15, EXIT_H, EXIT_H + 0.15)):
        Q.append(q([P(u0, v0, 0.03), P(u1, v0, 0.03), P(u1, v1, 0.03), P(u0, v1, 0.03)], EXIT_G, emit=True))                      # bright frame
    Q.append(q([P(-0.95, EXIT_H + 0.25, 0.03), P(0.95, EXIT_H + 0.25, 0.03), P(0.95, EXIT_H + 0.75, 0.03), P(-0.95, EXIT_H + 0.75, 0.03)], (20, 40, 26)))  # sign plate
    return Q
def exit_sign_corners():
    fr = EXIT_C - EXIT_N * 0.04 + EXIT_N * 0.05; side = np.cross(EXIT_N, [0, 1.0, 0]); side /= np.linalg.norm(side)
    return kit.plate(fr + np.array([0, EXIT_H + 0.5, 0]), EXIT_N, 1.86, 0.46)
def braziers():
    Q = []
    for x, z in BRAZ:
        Q += kit.cyl((x, 0, z), 0.12, 0.0, 1.1, 6, IRON, mat='metal') + kit.cyl((x, 0, z), 0.42, 1.1, 1.4, 8, IRON, top=(30, 10, 8), mat='metal')
    return Q
BRAZ = [(-4.6, 8.6), (4.4, 9.0), (-5.6, 1.4)]
_ST = None
def static():
    global _ST
    if _ST is None:
        Q = floor() + cliff() + exit_door() + braziers()
        for k in range(6):                                                    # chains hanging from above (silhouettes)
            x = -5 + 2 * k + 0.4 * _h(k, 9); z = 10.5 - 0.3 * k % 2
            Q += box(x - 0.03, x + 0.03, 5.5, 12.0, z - 0.03, z + 0.03, IRON, mat='metal')
        Q += kit.sky_dome((0, 0, 4), 60, [(0.0, (120, 30, 14)), (0.3, (70, 16, 10)), (1.0, (26, 6, 6))], n=16, drop=4.0)
        _ST = Q
    return list(_ST)
def lava(t, frozen=None):
    """the moat ring + two lava falls; frozen = a time to hold (PAUSED: the lava stops)"""
    tt = t if frozen is None else frozen; Q = []; n = 36
    for j in range(n):
        a0, a1 = 2 * PI * j / n, 2 * PI * (j + 1) / n
        for i, (r0, r1) in enumerate(((R_FLOOR, R_FLOOR + 1.1), (R_FLOOR + 1.1, R_MOAT + 1.7))):
            ph = (tt * 0.35 + j * 0.13 + i * 0.4 + 0.3 * math.sin(j * 1.7)) % 1.0
            col = LAVA_HOT if ph < 0.12 else (LAVA if ph < 0.6 else (LAVA_D if ph < 0.9 else CRUST))
            Q.append(q([(r0 * math.sin(a0), LAVA_Y, ZC + r0 * math.cos(a0)), (r0 * math.sin(a1), LAVA_Y, ZC + r0 * math.cos(a1)),
                        (r1 * math.sin(a1), LAVA_Y, ZC + r1 * math.cos(a1)), (r1 * math.sin(a0), LAVA_Y, ZC + r1 * math.cos(a0))], col, emit=True))
    for xc in (-2.6, 2.9):                                                      # lava falls down the back cliff
        R = R_MOAT + 1.5; a = math.asin(xc / R); z = ZC + R * math.cos(a)
        for j in range(10):
            u0, u1 = j / 10, (j + 1) / 10; y0 = 9.0 - (9.0 - LAVA_Y) * u0; y1 = 9.0 - (9.0 - LAVA_Y) * u1
            for s in range(4):
                ph = (tt * 1.2 - u0 * 1.6 + s * 0.27) % 1.0; col = LAVA_HOT if ph < 0.2 else (LAVA if ph < 0.7 else LAVA_D)
                x0 = xc - 0.6 + s * 0.3
                Q.append(q([(x0, y0, z - 0.2), (x0 + 0.3, y0, z - 0.2), (x0 + 0.3, y1, z - 0.25), (x0, y1, z - 0.25)][::-1], col, emit=True))
    return Q
def dynamic(t, frozen=None):
    tt = t if frozen is None else frozen
    Q = lava(t, frozen)
    for i, (x, z) in enumerate(BRAZ): Q += fx.flames(tt + i * 0.7, np.array([x, 1.42, z]), w=0.45, k=1.0, n=5, h=0.7, seed=11 + i)
    Q += fx.embers(tt, np.array([0.0, 0.2, ZC + 1.0]), box=(13.0, 7.0, 10.0), n=46, period=3.2, seed=5)
    for k in range(10):                                                         # glowing seams that pulse in the floor (small bright dashes)
        a = _h(k, 12) * 2 * PI; r = 1.0 + 4.6 * _h(k, 13); c = np.array([r * math.sin(a), 0.012, ZC + r * math.cos(a)]); s = 0.12 + 0.12 * math.sin(tt * 2 + k)
        if s > 0.03: Q.append(q([c + (-s, 0, 0), c + (0, 0, s * 0.35), c + (s, 0, 0), c + (0, 0, -s * 0.35)], SEAM, emit=True))
    return Q
def lights(t, frozen=None):
    tt = t if frozen is None else frozen; fl = 1.0 + 0.08 * math.sin(tt * 9) + 0.05 * math.sin(tt * 23)
    L = [((0.0, 8.0, -3.0), (255, 180, 140), 5.0), ((0.0, LAVA_Y + 0.8, ZC - R_MOAT + 0.5), (255, 110, 40), 3.6 * fl),
         ((-6.5, 0.5, ZC + 2.0), (255, 120, 40), 2.8 * fl), ((6.5, 0.5, ZC + 1.0), (255, 120, 40), 2.6 * fl), ((0.0, 4.0, ZB - 1.5), (255, 150, 60), 3.0 * fl),
         ((EXIT_C[0] - 0.6, 1.4, EXIT_C[2] - 0.4), (110, 255, 140), 0.9)]
    for x, z in BRAZ: L.append(((x, 2.0, z), (255, 160, 70), 1.4 * fl))
    return L
def pause_grade(arr, k):
    """PAUSED look (k 0..1): half desaturated, cool blue multiply, whites held down a little (colours stay readable)"""
    if k <= 0: return arr
    g = (arr @ np.array([0.3, 0.59, 0.11], np.float32))[..., None]
    cool = (0.45 * arr + 0.55 * g) * np.array([0.7, 0.9, 1.22], np.float32) + np.array([0, 8, 26], np.float32)
    return arr * (1 - k) + np.clip(cool, 0, 255) * k
DECALS = [Decal(exit_sign_corners(), rows_centered(('STAFF EXIT',), (186, 46), (150, 255, 170), 3), (186, 46), bg=(16, 36, 22), border=(110, 255, 140), lit=False)]
CAMS = {
    '9x16': dict(hook=shot((1.2, 1.5, -0.6), (0.0, 1.8, 3.2), 58), wide=shot((0.0, 3.0, -4.5), (0.0, 2.4, 6.0), 62), exit=shot((2.0, 1.6, 2.0), (EXIT_C[0], 1.4, EXIT_C[2]), 56)),
    '16x9': dict(wide=shot((0.0, 3.5, -6.0), (0.0, 2.6, 6.0), 78)),
}
