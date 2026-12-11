"""HUD CONTROL ROOM - modular set (Insert Disc 2, 10 Dec 2026). Palette: near-black smoky room + bright red emergency lights + green CRTs.
Goblin Bob's backstage control room (Dungeon Night Shift crew): a big sloped console desk full of tiny lit buttons faces a wide
window that looks out onto the bright game world (green hills, a castle, blue sky) - and the HUD itself hangs outside the glass:
a giant red HP bar frame seen from behind. Red rotating beacons in the ceiling corners, Bob's swivel chair, the boss's
PHASE 3 SURVIVOR mug on the desk (assets/coffee_mug_boss, a cross-episode egg).
Props: assets/big_red_button (1 HP BEEP), assets/crt_monitor_stack (3 CRTs), assets/shift_board (SHIFT ENDS AT GAME OVER).
Easter egg frame on the right wall: EMPLOYEE OF THE MONTH - GOBLIN BOB (a pixel goblin portrait).

World: floor y = 0, room x in [-XW, XW], z in [0, ZD] (the window wall is z = ZD), ceiling CEIL.
    import scenes.hud_control_room as HC
    HC.static()  HC.dynamic(t, alarm=1.0, press=0.0)  HC.lights(t, alarm=1.0)  HC.DECALS  HC.CAMS[...]
    HC.BUTTON_AT  HC.CRT_AT  HC.CHAIR_C  HC.DESK_TOP  HC.WINDOW (x0, x1, y0, y1)
Stills: python tools/scene_catalog.py hud_control_room"""
import math
import numpy as np
from PIL import Image, ImageDraw
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.big_red_button import big_red_button, decal as button_decal, light as button_light
from assets.crt_monitor_stack import crt_stack, decals as crt_decals, light as crt_light
from assets.shift_board import shift_board, decal as board_decal
from assets.coffee_mug_boss import mug, label_corners as mug_label, LABEL as MUG_LABEL

PI = math.pi
NAME = 'hud_control_room'
PALETTE = 'near-black smoky room + bright red emergency lights + green CRTs'
XW, ZD, CEIL = 4.2, 8.0, 3.6
PANEL = (40, 40, 46); PANEL_D = (30, 30, 36); PANEL_L = (54, 54, 62); GRATE_A = (44, 44, 48); GRATE_B = (34, 34, 38)
DESK = (58, 60, 68); DESK_TOP = 0.95; DESK_Z0, DESK_Z1 = 5.2, 6.3
PIPE = (70, 66, 64); HAZ = (220, 180, 30)
FOG = (8, 8, 11); FOG_RANGE = (8.0, 22.0); AMBIENT = 0.12
WINDOW = (-3.2, 3.2, 1.25, 3.15)
BUTTON_AT = np.array([1.0, DESK_TOP + 0.13, 5.55]); BUTTON_YAW = PI                     # plate faces the operator (-z)
CRT_AT = np.array([-2.1, DESK_TOP + 0.13, 5.85]); CRT_YAW = PI
MUG_AT = np.array([2.1, DESK_TOP + 0.13, 5.5]); MUG_R = hd.Ry(PI + 0.4)
CHAIR_C = np.array([1.75, 0.0, 4.35])
BOARD_C = np.array([-XW + 0.02, 1.85, 3.2]); BOARD_N = np.array([1.0, 0, 0])
EGG_C = kit.plate_x(2.5, 3.5, 1.3, 2.73, XW - 0.06, -1)
BEACONS = [(-XW + 0.4, 0.5), (XW - 0.4, 0.5), (-XW + 0.4, ZD - 0.5), (XW - 0.4, ZD - 0.5)]

def _desk():
    Q = []
    Q += box(-3.0, 3.0, 0, DESK_TOP - 0.05, DESK_Z0, DESK_Z1, DESK, side=PANEL_D, mat='metal')
    # the sloped control surface (rises towards the window), front lip
    y0, y1 = DESK_TOP, DESK_TOP + 0.28
    Q += [q([(-3.0, y0, DESK_Z0), (3.0, y0, DESK_Z0), (3.0, y1, DESK_Z1), (-3.0, y1, DESK_Z1)], PANEL_L, mat='metal')]
    Q += box(-3.0, 3.0, DESK_TOP - 0.05, DESK_TOP + 0.02, DESK_Z0 - 0.12, DESK_Z0, (80, 82, 90), mat='metal')
    Q += box(-3.05, 3.05, 0.0, 0.12, DESK_Z0 - 0.02, DESK_Z1, HAZ)                               # hazard kick strip
    return Q
def _buttons(t):
    """rows of tiny lit buttons / LEDs on the sloped surface (some blink)"""
    Q = []; cols = ((60, 230, 90), (240, 200, 60), (80, 160, 255), (240, 70, 60))
    for r in range(4):
        u = 0.2 + r * 0.2; z = DESK_Z0 + (DESK_Z1 - DESK_Z0) * u; y = DESK_TOP + 0.28 * u + 0.012
        for k in range(26):
            x = -2.75 + k * 0.21
            if -2.6 < x < -1.5 or 0.75 < x < 1.3 or 1.8 < x < 2.45: continue                 # room for the CRTs, the button, the mug
            on = math.sin(t * (1.3 + 0.37 * ((k * 7 + r * 3) % 5)) + k) > -0.3
            c = cols[(k + r * 2) % 4] if on else (30, 34, 30)
            Q += [q([(x - 0.045, y, z - 0.03), (x + 0.045, y, z - 0.03), (x + 0.045, y + 0.016, z + 0.03), (x - 0.045, y + 0.016, z + 0.03)], c, emit=on)]
    for k in range(3):                                                                         # three sliders
        x = 0.1 + k * 0.18; Q += box(x - 0.015, x + 0.015, DESK_TOP + 0.06, DESK_TOP + 0.08, 5.35, 5.75, (20, 20, 24))
        z = 5.4 + 0.3 * (0.5 + 0.5 * math.sin(t * 0.7 + k)); Q += box(x - 0.05, x + 0.05, DESK_TOP + 0.07, DESK_TOP + 0.12, z - 0.03, z + 0.03, (220, 220, 230))
    return Q
def _chair():
    c = CHAIR_C; Q = []
    Q += kit.cyl(c, 0.04, 0.12, 0.5, 6, (60, 60, 66), mat='metal')
    for k in range(5):
        a = 2 * PI * k / 5; Q += kit.retag(hd.limb((c[0], 0.12, c[2]), (c[0] + 0.34 * math.cos(a), 0.05, c[2] + 0.34 * math.sin(a)), 0.025, 0.025, (50, 50, 56), n=4, m=1), {}, 'metal')
    Q += box(c[0] - 0.26, c[0] + 0.26, 0.5, 0.6, c[2] - 0.26, c[2] + 0.26, (120, 30, 30), mat='leather')
    Q += kit.obox((c[0], 0.98, c[2] - 0.3), 0.0, (0.25, 0.32, 0.05), (120, 30, 30), mat='leather')
    return Q
def _outside():
    """the bright game world beyond the glass (emissive, so it reads as daylight against the dark room) + the HUD from behind"""
    Q = []; z = ZD + 6.0
    for k, (y0, y1, c) in enumerate(((1.0, 2.4, (120, 190, 250)), (2.4, 4.0, (90, 160, 240)), (4.0, 7.0, (70, 130, 230)))):
        Q += [q([(-12, y0, z + 8), (12, y0, z + 8), (12, y1, z + 8), (-12, y1, z + 8)], c, emit=True)]
    for k, (x, r, h) in enumerate(((-6.0, 5.0, 2.3), (0.5, 6.0, 2.0), (6.5, 5.0, 2.6))):        # hills
        P = [(x + r * math.cos(a), 0.6 + h * math.sin(a), z + 6 - k) for a in np.linspace(0, PI, 9)]
        for i in range(8): Q += [q([(x, 0.6, z + 6 - k), P[i], P[i + 1], (x, 0.6, z + 6 - k)], (90 + 20 * k, 190, 80), emit=True)]
    Q += [q([(-12, 0.6, z - 6), (12, 0.6, z - 6), (12, 0.6, z + 8), (-12, 0.6, z + 8)], (100, 180, 80), emit=True)]
    for x, h in ((1.6, 3.3), (2.4, 2.8), (3.1, 3.4)):                                         # a little castle on the right hill
        Q += box(x - 0.25, x + 0.25, 2.0, h, z + 4.6, z + 5.0, (200, 200, 210), emit=True)
        Q += box(x - 0.3, x + 0.3, h, h + 0.12, z + 4.55, z + 5.05, (230, 80, 70), emit=True)
    # the HUD outside the window: a giant HP bar frame (from behind) + its heart
    hx0, hx1, hy0, hy1, hz = -2.6, 0.6, 2.55, 2.85, ZD + 1.2
    Q += box(hx0 - 0.06, hx1 + 0.06, hy0 - 0.06, hy1 + 0.06, hz, hz + 0.05, (20, 20, 24))
    Q += box(hx0, hx0 + (hx1 - hx0) * 0.08, hy0, hy1, hz - 0.01, hz, (240, 40, 40), emit=True)
    Q += box(hx0 + (hx1 - hx0) * 0.08, hx1, hy0, hy1, hz - 0.01, hz, (60, 16, 16), emit=True)
    Q += box(hx1 + 0.15, hx1 + 0.45, hy0 - 0.05, hy1 + 0.05, hz - 0.01, hz, (240, 60, 80), emit=True)
    return Q
def static():
    Q = []
    Q += kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.6, lambda i, j: GRATE_A if (i + j) % 2 else GRATE_B, 'metal')
    Q += kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 1.0, lambda i, j: PANEL_D, 'metal')
    pan = lambda i, j: (PANEL, PANEL_D, PANEL_L)[(i + j) % 3 if j else 0]
    for x in (-XW, XW): Q += kit.wall_x(x, 0, ZD, 0, CEIL, 1.0, 1.2, pan, 'metal')
    x0, x1, y0, y1 = WINDOW
    for a, b, c, d in ((-XW, x0, 0, CEIL), (x1, XW, 0, CEIL), (x0, x1, 0, y0), (x0, x1, y1, CEIL)):
        Q += kit.wall_z(ZD, a, b, c, d, 1.0, 1.2, pan, 'metal')
    Q += kit.wall_z(0.0, -XW, XW, 0, CEIL, 1.0, 1.2, pan, 'metal')
    for xm in (x0, -1.07, 1.07, x1): Q += box(xm - 0.07, xm + 0.07, y0, y1, ZD - 0.1, ZD + 0.05, (20, 20, 24), mat='metal')   # mullions
    for ym in (y0, y1): Q += box(x0, x1, ym - 0.07, ym + 0.07, ZD - 0.1, ZD + 0.05, (20, 20, 24), mat='metal')
    Q += box(x0, x1, y0 - 0.12, y0 - 0.06, ZD - 0.4, ZD, PANEL_L, mat='metal')                                               # sill
    for z in (1.5, 4.5):                                                                         # ceiling pipes
        Q += kit.retag(hd.limb((-XW, CEIL - 0.25, z), (XW, CEIL - 0.25, z), 0.09, 0.09, PIPE, n=6, m=1), {}, 'metal')
    Q += _desk() + _chair() + _outside()
    Q += crt_stack(CRT_AT, CRT_YAW)
    Q += shift_board(BOARD_C, BOARD_N)
    Q += box(XW - 0.05, XW - 0.01, 1.22, 2.81, 2.42, 3.58, (170, 140, 60), mat='metal')        # the employee frame
    Q += mug(MUG_AT, MUG_R, 0.6)
    return Q
def dynamic(t, alarm=1.0, press=0.0):
    Q = _buttons(t) + big_red_button(BUTTON_AT, BUTTON_YAW, press, t)
    p = 0.5 + 0.5 * math.sin(t * 6.0)
    for i, (x, z) in enumerate(BEACONS):                                                         # rotating red beacons (a lit side sweeps round)
        a = t * 5.0 + i; Q += kit.cyl((x, 0, z), 0.2, CEIL - 0.36, CEIL - 0.02, 6, (60, 14, 14), top=None)
        if alarm > 0.01:
            for k in range(6):
                b0 = a + 2 * PI * k / 6; lit = math.cos(b0) > 0.2
                c = (255, 40, 30) if lit else (110, 16, 14)
                r = 0.205
                Q += [q([(x + r * math.cos(b0), CEIL - 0.34, z + r * math.sin(b0)), (x + r * math.cos(b0 + PI / 3), CEIL - 0.34, z + r * math.sin(b0 + PI / 3)),
                         (x + r * math.cos(b0 + PI / 3), CEIL - 0.05, z + r * math.sin(b0 + PI / 3)), (x + r * math.cos(b0), CEIL - 0.05, z + r * math.sin(b0))], c, emit=True)]
    return Q
def lights(t, alarm=1.0):
    p = 0.55 + 0.45 * math.sin(t * 6.0)
    L = [((0.0, 2.2, ZD + 0.5), (200, 225, 255), 1.6)]                                            # daylight through the window
    L += [((x * 0.85, CEIL - 0.6, z), (255, 40, 30), 2.8 * alarm * p) for x, z in BEACONS]
    L += crt_light(CRT_AT, CRT_YAW) + button_light(BUTTON_AT, t)
    return L
def employee_image(size=(120, 120)):
    """pixel portrait of Goblin Bob: green face, pointy ears, a hard hat"""
    im = Image.new('RGBA', size, (60, 70, 90, 255)); d = ImageDraw.Draw(im); w, h = size
    d.polygon([(w * 0.18, h * 0.45), (w * 0.02, h * 0.3), (w * 0.3, h * 0.38)], fill=(90, 170, 70)); d.polygon([(w * 0.82, h * 0.45), (w * 0.98, h * 0.3), (w * 0.7, h * 0.38)], fill=(90, 170, 70))
    d.ellipse([w * 0.25, h * 0.25, w * 0.75, h * 0.8], fill=(100, 185, 80)); d.pieslice([w * 0.24, h * 0.12, w * 0.76, h * 0.5], 180, 360, fill=(240, 200, 40))
    for ex in (0.4, 0.6): d.rectangle([w * ex - 3, h * 0.48, w * ex + 3, h * 0.55], fill=(20, 20, 20))
    d.line([(w * 0.4, h * 0.68), (w * 0.6, h * 0.66)], fill=(40, 60, 30), width=3)
    return im
_EMP = Image.new('RGBA', (120, 172), (0, 0, 0, 0)); _EMP.paste(employee_image(), (0, 30))
DECALS = [button_decal(BUTTON_AT, BUTTON_YAW), board_decal(BOARD_C, BOARD_N)] + crt_decals(CRT_AT, CRT_YAW) + [
    Decal(mug_label(MUG_AT, MUG_R, 0.6), rows_centered(MUG_LABEL, (60, 40), (196, 52, 40), 1, gap=3), (60, 40)),
    Decal(EGG_C, [('EMPLOYEE', (240, 210, 90), 1, 4), ('OF THE MONTH', (240, 210, 90), 1, 14), ('GOBLIN BOB', (255, 255, 255), 1, 158)], (120, 172), bg=(30, 28, 36), image=_EMP)]
CAMS = {
    '16x9': dict(wide=shot((0.4, 2.0, 1.0), (-0.1, 1.55, 8.0), 76),
                 desk=shot((2.4, 1.7, 3.6), (-0.6, 1.1, 6.0), 66),
                 board=shot((-1.4, 1.7, 4.4), (-4.2, 1.8, 3.0), 62),
                 employee=shot((1.4, 1.7, 4.6), (4.2, 1.9, 3.0), 60)),
    '9x16': dict(hook=shot((0.7, 2.0, 3.6), (-0.35, 1.2, 6.4), 62),
                 button=shot((1.35, 1.45, 4.6), (1.0, 1.05, 5.6), 52),
                 board=shot((-1.6, 1.7, 4.6), (-4.2, 1.85, 3.0), 54)),
}
