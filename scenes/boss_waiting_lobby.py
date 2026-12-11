"""BOSS WAITING LOBBY - modular set (Insert Disc 2, 11 Dec 2026). Palette: hospital green + beige, flat fluorescent light.
The room outside the boss door: green tiled lower walls, beige upper walls, a checker linoleum floor, buzzing ceiling light panels,
three rows of joined plastic chairs, a red LED queue counter on the wall: NOW SERVING: HERO #409, a TAKE A NUMBER ticket dispenser,
a water cooler, a potted plant, the heavy BOSS ROOM door at the end with a red light over it. Easter egg on the notice board:
PHASE 2 IN PROGRESS - PLEASE WAIT.

World: floor y = 0, x in [-XW, XW], z in [0, ZD] (the boss door wall is z = ZD), ceiling CEIL.
    import scenes.boss_waiting_lobby as BL
    BL.static()  BL.dynamic(t, serving=409, flicker=True)  BL.lights(t)  BL.DECALS  BL.CAMS[...]
    BL.SEATS (seat centres, facing +z)  BL.COUNTER (LED panel quad)  BL.DOOR_C  BL.led_tex(n) (the counter texture for another number)
Stills: python tools/scene_catalog.py boss_waiting_lobby"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd, font
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered

PI = math.pi
NAME = 'boss_waiting_lobby'
PALETTE = 'hospital green + beige, flat fluorescent light'
XW, ZD, CEIL = 4.0, 9.0, 3.0
GREEN = (120, 168, 138); GREEN_D = (98, 146, 116); BEIGE = (214, 202, 170); BEIGE_D = (196, 184, 152); LINO_A = (176, 180, 160); LINO_B = (150, 156, 136)
CHAIR = (226, 120, 60); CHAIR_D = (196, 98, 46); STEEL = (150, 156, 164); DOOR = (92, 70, 58); RED_LED = (255, 40, 30)
FOG = (40, 46, 40); FOG_RANGE = (10.0, 26.0); AMBIENT = 0.36
SEATS = [np.array([x, 0.0, z]) for z in (2.2, 3.8, 5.4) for x in (-2.6, -1.9, -1.2, 1.2, 1.9, 2.6)]
COUNTER = kit.plate_z(-1.5, 1.5, 2.15, 2.75, ZD - 0.08, -1)              # the LED queue counter over the boss door wall
DOOR_C = np.array([0.0, 0.0, ZD])
NOTE = kit.plate_x(4.6, 6.0, 1.3, 2.1, -XW + 0.07, 1)                    # the notice board (left wall)

def led_tex(n=409, blink=True):
    """black LED panel: NOW SERVING: (small) + HERO #<n> (big), red dot-matrix look"""
    im = Image.new('RGBA', (240, 52), (12, 8, 8, 255)); d = ImageDraw.Draw(im)
    for s, sc, y in (('NOW SERVING:', 2, 4), (f'HERO #{n}', 3, 22)):
        x = (240 - font.width(s, sc)) // 2; font.text(d, s, x, y, RED_LED + (255,), sc, None)
    for yy in range(0, 52, 2): d.line([(0, yy), (239, yy)], fill=(0, 0, 0, 90))          # LED scanline gaps
    return im
def static():
    Q = []
    Q += kit.tiles_floor(-XW, XW, 0.0, ZD, 0.0, 0.6, lambda i, j: LINO_A if (i + j) % 2 else LINO_B, 'stone')
    Q += kit.tiles_ceiling(-XW, XW, 0.0, ZD, CEIL, 0.6, lambda i, j: (226, 222, 206), 'canvas')
    tile = lambda i, j: GREEN if (i + j) % 2 else GREEN_D
    for x in (-XW, XW):
        Q += kit.wall_x(x, 0.0, ZD, 0.0, 1.3, 0.3, 0.3, tile, 'stone')
        Q += kit.wall_x(x, 0.0, ZD, 1.3, CEIL, 1.5, 0.85, lambda i, j: BEIGE if j % 2 else BEIGE_D, 'canvas')
        Q += box(min(x, x * 0.99), max(x, x * 0.99), 1.28, 1.34, 0.0, ZD, (70, 110, 86))                # the stripe
    Q += kit.wall_z(ZD, -XW, XW, 0.0, 1.3, 0.3, 0.3, tile, 'stone', skip=lambda x, y: abs(x) < 0.85)
    Q += kit.wall_z(ZD, -XW, XW, 1.3, CEIL, 1.0, 0.85, lambda i, j: BEIGE if j % 2 else BEIGE_D, 'canvas', skip=lambda x, y: abs(x) < 0.85 and y < 2.05)
    Q += kit.wall_z(0.0, -XW, XW, 0.0, CEIL, 1.0, 0.75, lambda i, j: BEIGE_D, 'canvas')
    # the boss door: heavy double door, iron studs, a red light over it, BOSS ROOM plate
    for sx in (-1, 1):
        Q += box(sx * 0.02, sx * 0.82, 0.0, 2.05, ZD - 0.06, ZD - 0.02, DOOR, mat='wood')
        for y in (0.4, 1.0, 1.6):
            for xx in (0.2, 0.45, 0.7): Q += box(sx * xx - 0.025, sx * xx + 0.025, y - 0.025, y + 0.025, ZD - 0.09, ZD - 0.06, (60, 60, 66), mat='metal')
    Q += box(-0.95, 0.95, 2.05, 2.12, ZD - 0.1, ZD, (60, 50, 44), mat='wood')
    Q += box(-1.6, 1.6, 2.08, 2.82, ZD - 0.07, ZD - 0.03, (30, 26, 26), mat='metal')                     # the LED counter's case
    # rows of joined plastic chairs (seat + back + steel beam)
    for z in (2.2, 3.8, 5.4):
        for side in (-1, 1):
            xs = (-2.6, -1.9, -1.2) if side < 0 else (1.2, 1.9, 2.6)
            Q += box(min(xs) - 0.35, max(xs) + 0.35, 0.3, 0.36, z - 0.05, z + 0.05, STEEL, mat='metal')
            for x0 in (min(xs) - 0.2, max(xs) + 0.2): Q += box(x0 - 0.03, x0 + 0.03, 0.0, 0.33, z - 0.03, z + 0.03, STEEL, mat='metal')
            for x in xs:
                Q += box(x - 0.29, x + 0.29, 0.38, 0.45, z - 0.24, z + 0.22, CHAIR, mat=None)
                Q += box(x - 0.29, x + 0.29, 0.45, 0.95, z - 0.3, z - 0.24, CHAIR_D, mat=None)
    # ticket dispenser (red post + box), water cooler, potted plant, notice board
    tx, tz = 3.3, 7.6
    Q += box(tx - 0.04, tx + 0.04, 0.0, 1.0, tz - 0.04, tz + 0.04, STEEL, mat='metal'); Q += box(tx - 0.18, tx + 0.18, 1.0, 1.36, tz - 0.14, tz + 0.14, (210, 40, 40), mat=None)
    Q += box(tx - 0.06, tx + 0.06, 1.12, 1.2, tz - 0.16, tz - 0.14, (240, 236, 220))
    cx, cz = -3.35, 7.7
    Q += box(cx - 0.22, cx + 0.22, 0.0, 0.95, cz - 0.2, cz + 0.2, (226, 226, 220), mat=None)
    Q += kit.cyl((cx, 0.95, cz), 0.17, 0.0, 0.5, 8, (120, 180, 230), top=(150, 200, 240), emit=False)
    px, pz = 3.35, 0.6
    Q += kit.cyl((px, 0.0, pz), 0.22, 0.0, 0.45, 8, (170, 100, 70), top=(70, 50, 30), mat='stone')
    for k in range(7):
        a = 2 * PI * k / 7; Q += hd.ellip((px + 0.18 * math.cos(a), 0.75 + 0.1 * (k % 3), pz + 0.18 * math.sin(a)), hd.Ry(a) @ hd.Rz(0.6), (0.06, 0.32, 0.02), 4, 2, (70, 140, 70))
    Q += box(-XW + 0.02, -XW + 0.06, 1.2, 2.2, 4.5, 6.1, (150, 110, 70), mat='wood')                         # the notice board (cork)
    return Q
LIGHTS = [(x, z) for x in (-1.8, 1.8) for z in (1.8, 4.6, 7.4)]
def dynamic(t, serving=None, flicker=True):
    Q = []
    for i, (x, z) in enumerate(LIGHTS):                                                  # fluorescent panels (one flickers)
        on = 1.0
        if flicker and i == 4: on = 0.35 if (math.sin(t * 13.0) > 0.6 or math.sin(t * 2.1) > 0.92) else 1.0
        col = tuple(int(c * on) for c in (236, 248, 236))
        Q += box(x - 0.6, x + 0.6, CEIL - 0.04, CEIL - 0.01, z - 0.25, z + 0.25, col, emit=True)
    Q += box(-0.12, 0.12, 2.86, 2.96, ZD - 0.12, ZD - 0.04, (255, 40, 30) if int(t * 1.5) % 2 == 0 else (120, 20, 16), emit=True)   # BUSY light
    return Q
def lights(t):
    L = [((x, CEIL - 0.3, z), (220, 245, 225), 1.05) for x, z in LIGHTS]
    L.append(((0.0, 2.6, ZD - 0.8), (255, 70, 50), 0.6 + 0.3 * (int(t * 1.5) % 2 == 0)))
    return L

DECALS = [Decal(COUNTER, [], (240, 52), image=led_tex(409), lit=False),
          Decal(kit.plate_z(-0.75, 0.75, 1.62, 1.92, ZD - 0.075, -1), rows_centered(('BOSS ROOM',), (120, 24), (240, 220, 180), 2), (120, 24), bg=(40, 34, 30)),
          Decal(NOTE, rows_centered(('PHASE 2', 'IN PROGRESS', 'PLEASE WAIT'), (150, 86), (40, 36, 30), 2, gap=5), (150, 86), bg=(240, 236, 214)),
          Decal(kit.plate_x(7.45, 7.75, 1.39, 1.53, 3.3 - 0.185, -1), rows_centered(('TAKE A', 'NUMBER'), (60, 30), (255, 240, 220), 1, gap=3), (60, 30))]
CAMS = {
    '9x16': dict(hook=shot((0.0, 1.45, 0.7), (0.0, 1.95, ZD), 62),
                 chairs=shot((-3.3, 1.7, 1.2), (1.0, 0.7, 5.2), 62),
                 door=shot((0.8, 1.3, 5.6), (0.0, 1.6, ZD), 56)),
    '16x9': dict(wide=shot((-2.8, 2.3, 0.5), (0.8, 1.2, ZD), 78),
                 counter=shot((1.6, 1.6, 4.2), (0.0, 2.4, ZD), 62),
                 door=shot((-1.4, 1.4, 4.6), (0.0, 1.2, ZD), 66)),
}
